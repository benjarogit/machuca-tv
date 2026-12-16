# Xiaomi Mi TV 4S · machuca

Can a newer Android TV framework keep the original display, HDMI inputs and CEC working on the European 55-inch Mi TV 4S? This independent project tracks what can be verified from public sources and the stock update for **machuca**.

**Research stage.** We have tested the kernel configuration offline. No custom build has been booted. There is no flashable image here.

| Target | Reference |
| --- | --- |
| TV | Mi TV 4S 55″ EU · L55M5-5ASP · MiTV-MSSP3 |
| Platform | MStar M7322 · ARM64 kernel · 32-bit ARM Android libraries |
| Stock software | Android TV 11 · RTT2.211214.001.1065 · Linux 4.9.243+-ab1065 |
| First comparison | Android 13 r1 · framework compatibility matrix level 3 |

## Remove or restore one optional app

[Debloat guide · English and German](DEBLOAT.md) · [Python tool](debloat.py)

Start with `python3 -IB debloat.py` to see the ten available features offline. For a supported TV you can inspect its current state, preview a single change and confirm it interactively. The tool leaves launchers, HDMI input, Cast, Play Store and firmware updates alone. Read the guide before changing voice or accessibility features.

## Where help would make a difference

1. **Kernel sources.** Can anyone identify a public source revision for 4.9.243+-ab1065, including the board configuration and build files? The published [MiCode tree](https://github.com/MiCode/MiTV_OpenSource/tree/machuca-p-oss) has Linux 4.9.118. Follow the existing [55-inch source request](https://github.com/MiCode/MiTV_OpenSource/issues/9) and the [related M7322 request](https://github.com/MiCode/MiTV_OpenSource/issues/11). Please keep reports for the nino variant separate.
2. **Android TV integration.** Has anyone checked a specific Android TV system build against the full vendor manifest and linker configuration? A documented mismatch would help as much as a match.
3. **Linux display support.** Can you point to upstream work on this SoC's display pipeline, HDMI receiver or CEC? Please include a public source revision and the hardware it actually supports.

[Read the findings and limitations](FINDINGS.md) · [Report a finding](CONTRIBUTING.md)

## Reproduce the kernel comparison offline

Use Python 3.11 or later. Keep inputs outside the checkout. Supply a local, uncompressed kernel configuration and the three original files from [AOSP Android 13 r1, P kernel 4.9](https://android.googlesource.com/kernel/configs/+/refs/tags/android-13.0.0_r1/p/android-4.9/).

- `android-base.config`
- `android-base-arm64.config`
- `android-base-conditional.xml`

```sh
python3 -IB check_baseline.py /path/to/kernel.config /path/to/aosp-files
```

The check reads local files, verifies the three reference hashes and reports counts only. The stock reference matched 189 options and satisfied both conditional groups. This checks one prerequisite. It cannot establish that Android boots, that the TV functions work, or that the old vendor stack receives security updates.

**Privacy.** Share aggregate results and public source links only. Keep raw logs, identifiers, labels, firmware, binaries and credentials off GitHub.


## License

The project's original Python code is released under the [GNU General Public License version 3 only](LICENSE.md) (GPL-3.0-only). Firmware, vendor components and external materials are outside this grant.
