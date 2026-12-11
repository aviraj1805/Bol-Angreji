# v0.1.0-beta verification

## Automated checks

- Clean-checkout test run: `python -m pytest -q` — **89 passed** (Python 3.10 virtual environment, 11 December 2026).
- Release-install checks include repeated installation and verify that a synthetic learner row, invitation digest and session key survive an upgrade. The test uses temporary data; it does not access production storage.
- Publication scanner checked the Git index for excluded paths and common credential patterns. Repository history was scanned with Gitleaks before this release; no findings were reported.

## Browser and live-site checks

- The live homepage was opened on 10 December 2026 in a desktop browser and a 390 × 844 mobile viewport. Screenshots are `screenshots/home-desktop.jpg` and `screenshots/home-mobile.jpg`.
- The live recruiter sample accepted the specific personal-action reply and showed feedback identifying the action and detail.
- The mobile practice capture (`screenshots/practice-mobile.png`) is from the local repository build with synthetic learner data. Browser-emulated recording, private replay, retries and saved progress are not physical-device test evidence.
- The desktop/mobile captures show the public homepage as it appeared on the capture date. They do not prove that the current hosted deployment contains every feature in this repository tag. Repository publication does not deploy code.

## Limits and outstanding review

- The 172 unresolved Verbs answer cells remain locked against completion.
- The 987 proposed objective answer controls have AI-reviewed keys without human teacher sign-off. Open writing and speaking controls use self-review rather than objective grading.
- Source wording and media are not cleared for commercial redistribution; see [content provenance](CONTENT_PROVENANCE.md).
- The checks use browser emulation and a simulated microphone. No physical phone, production account, production invite, or production learner data was used in these release checks.
