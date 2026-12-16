# SPDX-License-Identifier: GPL-3.0-only
"""Inspect or change a single optional system package on a supported Mi TV."""
import argparse
from dataclasses import dataclass
import re
import subprocess
import sys


@dataclass(frozen=True)
class App:
    package: str
    effect: str


APPS = {
    "demo": App("fusion.android.tv.demo", "Store demonstration features"),
    "print": App("com.android.printspooler", "Printing from Android apps"),
    "calendar": App("com.google.android.syncadapters.calendar", "Google Calendar sync"),
    "colors": App("com.android.dreams.basic", "Android Colors screensaver"),
    "backdrop": App("com.google.android.backdrop", "Google ambient backgrounds"),
    "mi-dream": App("com.mitv.dream", "Xiaomi wallpaper / screensaver"),
    "partners": App("android.autoinstalls.config.xiaomi.amelie", "Partner app setup defaults"),
    "voice": App("com.google.android.katniss", "Assistant, mic button and Google voice search"),
    "talkback": App("com.google.android.marvin.talkback", "TalkBack screen reader"),
    "speech": App("com.google.android.tts", "Speech output and apps that read aloud"),
}
TARGET = {
    "ro.product.device": "machuca",
    "ro.product.model": "MiTV-MSSP3",
    "ro.board.platform": "m7322",
    "ro.boot.mi.panel_size": "55",
    "ro.build.version.sdk": "30",
    "ro.build.display.id": "RTT2.211214.001.1065 release-keys",
}


class Stop(Exception):
    """Report only fixed messages, never raw ADB output."""


def shell_for(transport):
    if not re.fullmatch(r"[1-9][0-9]{0,9}", transport):
        raise Stop("Use the numeric transport_id from adb devices -l.")

    def shell(*args):
        try:
            result = subprocess.run(
                ["adb", "-t", transport, "shell", *args], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20, check=True,
            )
            return result.stdout.decode().strip()
        except (OSError, UnicodeError, subprocess.SubprocessError):
            raise Stop("ADB failed. Check the selected transport and recheck status.") from None
    return shell


def identity(shell):
    for prop, expected in TARGET.items():
        if shell("getprop", prop) != expected:
            raise Stop("Unsupported TV or firmware. Expected 55-inch machuca build 1065.")
    if shell("am", "get-current-user") != "0":
        raise Stop("The active profile must be the primary user.")


def packages(shell, *flags):
    lines = shell("pm", "list", "packages", *flags, "--user", "0").splitlines()
    if "package:android" not in lines or not all(s.startswith("package:") for s in lines):
        raise Stop("Incomplete package inventory.")
    return {s.removeprefix("package:") for s in lines}


def inventory(shell):
    identity(shell)
    system = packages(shell, "-s", "-u")
    active = packages(shell)
    return {key: ("unavailable" if app.package not in system else
                  "installed" if app.package in active else "absent")
            for key, app in APPS.items()}


def setting(shell, key, area="secure"):
    value = shell("settings", "get", area, key)
    if "\n" in value or value.startswith(("Error", "Exception", "Failure")):
        raise Stop("Could not verify a required setting.")
    return value


def removal_checks(shell, key):
    package = APPS[key].package
    if key in {"colors", "backdrop", "mi-dream"}:
        selected = setting(shell, "screensaver_components")
        fallback = setting(shell, "screensaver_default_component")
        services = shell("cmd", "package", "query-services", "--brief", "--components",
                         "--user", "0", "-a", "android.service.dreams.DreamService").splitlines()
        for component in selected.split(",") + [fallback]:
            if component not in services or component.split("/")[0] == package:
                raise Stop("Select a working alternative and check the fallback screensaver first.")
    if key in {"talkback", "speech"}:
        if (setting(shell, "accessibility_enabled") != "0"
                or setting(shell, "enabled_accessibility_services") not in ("", "null")
                or setting(shell, "touch_exploration_enabled") not in ("0", "null")):
            raise Stop("Accessibility features may depend on this app. Keep it installed.")
    if key == "voice":
        keyboard = setting(shell, "default_input_method")
        if ("/" not in keyboard or keyboard.startswith(package + "/")
                or keyboard not in shell("ime", "list", "-s").splitlines()):
            raise Stop("Select a working keyboard first.")
    if key == "demo" and any(setting(shell, k, "global") not in {"0", "null"}
                              for k in ("device_demo_mode", "retail_demo_mode")):
        raise Stop("The device may be running a retail demo.")


def show(states=None):
    for key, app in APPS.items():
        state = states[key] if states else "offline"
        print(f"{key:10} {state:12} {app.effect}\n{'':24}{app.package}")


def change(shell, action, key, apply=False, confirm=input):
    if action not in {"remove", "restore"} or key not in APPS:
        raise Stop("Choose one listed app and one action.")
    app = APPS[key]
    before, after = ("installed", "absent") if action == "remove" else ("absent", "installed")

    def preflight():
        if inventory(shell)[key] != before:
            raise Stop("Package is unavailable or already in the requested state.")
        if action == "remove":
            removal_checks(shell, key)

    preflight()
    print(f"User 0 · {action} {key} · {app.package}\nAffected feature: {app.effect}")
    if action == "remove":
        print("Requests data retention. Settings and service defaults may still change.")
    if not apply:
        print("Preview only. Use --apply to request an interactive confirmation.")
        return
    phrase = f"{action} {key}"
    if confirm(f"Type '{phrase}' to continue: ").strip() != phrase:
        raise Stop("Cancelled.")
    preflight()
    if action == "remove":
        answer = shell("pm", "uninstall", "-k", "--user", "0", app.package)
        ok = answer == "Success"
    else:
        # --wait conveys completion via exit status. Its wording varies across builds.
        shell("cmd", "package", "install-existing", "--user", "0", "--wait", app.package)
        ok = True
    if inventory(shell)[key] != after or not ok:
        raise Stop("Change could not be verified. Inspect status before taking further action.")
    print(f"Verified: {key} is {after} for user 0.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--transport", metavar="ID", help="numeric transport_id from adb devices -l")
    parser.add_argument("action", choices=("list", "remove", "restore"), nargs="?", default="list")
    parser.add_argument("app", nargs="?", choices=tuple(APPS))
    parser.add_argument("--apply", action="store_true", help="prompt before making one change")
    args = parser.parse_args()
    if args.action == "list":
        if args.app or args.apply:
            parser.error("list cannot change packages")
        show(inventory(shell_for(args.transport)) if args.transport else None)
        return
    if not args.transport or not args.app:
        parser.error("select --transport ID and one app")
    if args.apply and not sys.stdin.isatty():
        raise Stop("An interactive terminal is required for changes.")
    change(shell_for(args.transport), args.action, args.app, args.apply)


if __name__ == "__main__":
    try:
        main()
    except Stop as exc:
        sys.exit(str(exc))
    except (KeyboardInterrupt, EOFError):
        sys.exit("Interrupted. Inspect status before proceeding.")
