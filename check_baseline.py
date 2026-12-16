# SPDX-License-Identifier: GPL-3.0-only
"""Offline count-only comparison against AOSP android-13.0.0_r1 P/4.9 ARM64."""
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

BASE = "android-base.config"
ARM = "android-base-arm64.config"
RULES = "android-base-conditional.xml"
REFERENCES = {
    BASE: "4060ce3beeb85ce69fb1b6904efba0c02cd00817fadfe9656be279761e58f874",
    ARM: "6ba4f4bb1e496e0444b9b10fd352e0a73ea3bc0ed7d84cb24b0b17b052dfab95",
    RULES: "722cf4fa5201f876d2879e1e179d79b973c11b5b7d66d824898456e8ec56f7a2",
}


def read(path):
    if not path.is_file() or path.stat().st_size > 4_000_000:
        raise ValueError
    return path.read_bytes()


def config(text):
    options = {}
    for raw in text.splitlines():
        line = raw.strip()
        assignment = re.fullmatch(r"(CONFIG_\w+)=(.+)", line)
        disabled = re.fullmatch(r"# (CONFIG_\w+) is not set", line)
        if assignment:
            name, value = assignment.groups()
        elif disabled:
            name, value = disabled[1], "n"
        elif not line or line.startswith("#"):
            continue
        else:
            raise ValueError
        if name in options:
            raise ValueError
        options[name] = value
    if not options:
        raise ValueError
    return options


def compare(kernel, directory):
    refs = {}
    for name, digest in REFERENCES.items():
        data = read(directory / name)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError
        refs[name] = data.decode()
    actual = config(read(kernel).decode())
    if actual.get("CONFIG_ARM64") != "y":
        raise ValueError
    expected = config(refs[BASE]) | config(refs[ARM])
    count = sum(actual.get(k, "n") == v for k, v in expected.items())

    def satisfied(nodes):
        return all(actual.get(e.findtext("key"), "n") == e.findtext("value") for e in nodes)

    rules = ET.fromstring("<rules>" + refs[RULES] + "</rules>").findall("group")
    passed = sum(
        not satisfied(rule.findall("conditions/config")) or satisfied(rule.findall("config"))
        for rule in rules
    )
    print(f"Options matched {count}/{len(expected)}. Conditional groups satisfied {passed}/{len(rules)}.")
    return 0 if count == len(expected) and passed == len(rules) else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Provide an ARM64 kernel configuration and a reference directory.")
    try:
        sys.exit(compare(Path(sys.argv[1]), Path(sys.argv[2])))
    except (OSError, ValueError, ET.ParseError):
        print("Invalid input or reference hash mismatch. Check the files locally.", file=sys.stderr)
        sys.exit(2)
