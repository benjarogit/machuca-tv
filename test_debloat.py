# SPDX-License-Identifier: GPL-3.0-only
"""Offline tests. No real device or ADB process is needed."""
import io
import subprocess
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import debloat as d


class FakeTV:
    def __init__(self):
        self.target = dict(d.TARGET)
        self.user = "0"
        self.packages = {"android"} | {a.package for a in d.APPS.values()}
        self.installed = set(self.packages)
        self.writes = []
        self.settings = {"accessibility_enabled": "0", "touch_exploration_enabled": "0",
                         "screensaver_components": "other/.Saver",
                         "screensaver_default_component": "other/.Saver",
                         "default_input_method": "keyboard/.Input"}

    def __call__(self, *cmd):
        if cmd[0] == "getprop":
            return self.target[cmd[1]]
        if cmd == ("am", "get-current-user"):
            return self.user
        if cmd[:3] == ("pm", "list", "packages"):
            apps = self.packages if "-u" in cmd else self.installed
            return "\n".join(f"package:{name}" for name in sorted(apps))
        if cmd[:2] == ("settings", "get"):
            return self.settings.get(cmd[-1], "null")
        if cmd[:3] == ("cmd", "package", "query-services"):
            return "other/.Saver\ncom.google.android.backdrop/.Backdrop"
        if cmd == ("ime", "list", "-s"):
            return "keyboard/.Input"
        if cmd[:-1] == ("pm", "uninstall", "-k", "--user", "0"):
            self.writes.append(cmd)
            self.installed.remove(cmd[-1])
            return "Success"
        if cmd[:-1] == ("cmd", "package", "install-existing", "--user", "0", "--wait"):
            self.writes.append(cmd)
            self.installed.add(cmd[-1])
            return "Received intent for package install"
        raise AssertionError(cmd)


class Tests(unittest.TestCase):
    def setUp(self):
        self.tv = FakeTV()
        output = redirect_stdout(io.StringIO())
        self.out = output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_preview_and_cancel(self):
        d.change(self.tv, "remove", "print", False, lambda _: self.fail())
        self.assertIn("Preview only", self.out.getvalue())
        with self.assertRaises(d.Stop):
            d.change(self.tv, "remove", "print", True, lambda _: "remove demo")
        self.assertFalse(self.tv.writes)

    def test_each_app_round_trip(self):
        for key, app in d.APPS.items():
            with self.subTest(key=key):
                before = set(self.tv.installed)
                d.change(self.tv, "remove", key, True, lambda _: f"remove {key}")
                self.assertEqual(self.tv.installed, before - {app.package})
                d.change(self.tv, "restore", key, True, lambda _: f"restore {key}")
                self.assertEqual(self.tv.installed, before)
        self.assertEqual(len(self.tv.writes), 2 * len(d.APPS))

    def test_no_bulk_or_arbitrary_package(self):
        for key in ("all", "android", "com.android.tv.settings", "demo print"):
            with self.assertRaises(d.Stop):
                d.change(self.tv, "remove", key, True, lambda _: self.fail())
        self.assertEqual(len({a.package for a in d.APPS.values()}), 10)

    def test_identity_user_and_system_only(self):
        for prop in d.TARGET:
            self.tv.target[prop] = "unknown"
            with self.assertRaises(d.Stop):
                d.inventory(self.tv)
            self.tv.target[prop] = d.TARGET[prop]
        self.tv.user = "10"
        with self.assertRaises(d.Stop):
            d.inventory(self.tv)
        self.tv.user = "0"
        self.tv.packages.remove(d.APPS["print"].package)
        with self.assertRaises(d.Stop):
            d.change(self.tv, "remove", "print", True, lambda _: self.fail())
        self.tv.packages.clear()
        with self.assertRaises(d.Stop):
            d.inventory(self.tv)

    def test_recheck_after_confirmation(self):
        def switch(_):
            self.tv.user = "10"
            return "remove demo"
        with self.assertRaises(d.Stop):
            d.change(self.tv, "remove", "demo", True, switch)
        self.assertFalse(self.tv.writes)

    def test_protected_features(self):
        for app, field, value in [
            ("speech", "accessibility_enabled", "1"),
            ("talkback", "enabled_accessibility_services", "reader/.Service"),
            ("speech", "touch_exploration_enabled", "1"),
            ("demo", "retail_demo_mode", "1"),
            ("voice", "default_input_method", "missing/.Ime"),
            ("backdrop", "screensaver_default_component", "com.google.android.backdrop/.Backdrop"),
            ("backdrop", "screensaver_components", "com.google.android.backdrop/.Backdrop"),
            ("colors", "screensaver_default_component", "null"),
        ]:
            with self.subTest(app=app, field=field):
                tv = FakeTV()
                tv.settings[field] = value
                with self.assertRaises(d.Stop):
                    d.change(tv, "remove", app, True, lambda _: self.fail())
                self.assertFalse(tv.writes)

    def test_idempotence_and_missing_postcondition(self):
        def ineffective(*args):
            if args[:2] == ("pm", "uninstall"):
                return "Success"
            return self.tv(*args)
        with self.assertRaises(d.Stop):
            d.change(ineffective, "remove", "demo", True, lambda _: "remove demo")
        with self.assertRaises(d.Stop):
            d.change(self.tv, "restore", "print", True, lambda _: self.fail())

    def test_transport_and_redaction(self):
        for value in ("0", "-1", "1; whoami", "", "2 3"):
            with self.assertRaises(d.Stop):
                d.shell_for(value)
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("sensitive", 20)) as run:
            with self.assertRaises(d.Stop) as exc:
                d.shell_for("7")("am", "get-current-user")
            self.assertNotIn("sensitive", str(exc.exception))
            self.assertEqual(run.call_args.args[0][:4], ["adb", "-t", "7", "shell"])

    def test_default_and_noninteractive(self):
        with patch.object(d, "shell_for") as runner:
            with patch.object(d.sys, "argv", ["debloat.py"]):
                d.main()
            with patch.object(d.sys, "argv", ["debloat.py", "--transport", "7", "remove",
                                             "demo", "--apply"]), patch.object(d.sys.stdin, "isatty", return_value=False):
                with self.assertRaises(d.Stop):
                    d.main()
            runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
