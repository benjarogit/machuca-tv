# Reporting useful evidence

Open a research issue with a single question or reproducible finding. Use the template to state the public build, source revision, method and limits. Negative results are welcome. Mark a result as static analysis or a hardware observation.

For kernel release requests, use the existing [MiCode discussion](https://github.com/MiCode/MiTV_OpenSource/issues/9) only when you have additional technical information. Avoid duplicate requests.

Before posting or committing, read the entire text, file names and Git author metadata. Use a GitHub [no-reply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) if you want to keep your email private.

Keep device serials, MAC and IP addresses, network names, local paths, account details, keys, photos, screenshots, dumps, logs, firmware, vendor binaries and decompiled code out of the repository, issues, pull requests and comments. Share public references and concise summaries. A device model and public build number are enough. Keep your inputs outside the checkout. Contributions can use simulated tests without a device. No flashing is required.

For package changes, include a public source, the affected feature, a recovery path and tests. Do not add a bulk removal option. Run `python3 -B -m unittest -v test_debloat` before submitting. Submit only code you can share under GPL-3.0-only.
