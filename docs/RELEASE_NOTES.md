# v0.1.0-beta — Bol Angreji portfolio beta

Interactive English and interview communication practice for engineering students.

## Included

- Two paths: English Only and English + Interview Communication.
- Three-task diagnostic and five familiar starting-lesson settings.
- Teaching before practice, highlighted examples and optional narration with saved speed preferences.
- All 24 English chapters with 171 source sections, individual answer controls, accepted-answer feedback, retries and mistake review.
- Introductions, project explanations, 25 open-ended HR questions and mock interviews with follow-ups for software/IT and core roles.
- Private browser recording/replay, typing fallback and explicit self-assessment.
- Saved learner progress in SQLite, invite-only free beta access and disabled payments.
- Runtime lesson data and 74 audio clips, deployment scripts, tests, source accounting and desktop/mobile screenshots.

## Setup

Requires Python 3.10 or newer. Clone the repository, create and activate a virtual environment, run `python -m pip install -r requirements.txt`, then `python app.py`. Run `python tools/local_invite.py` in a second terminal to issue a local-only registration link. Visit `http://127.0.0.1:5050`.

Run tests with `python -m pip install -r requirements-dev.txt` followed by `python -m pytest -q`. Build a PythonAnywhere bundle with `python deploy/package.py`; follow `deploy/README.md` for persistent storage and deployment.

Live homepage: https://avirajvirape.pythonanywhere.com/

The live invite is intentionally not published. Request private-beta access from the founder. Repository publishing does not automatically deploy the hosted site.

## Known limitations

- **172 Verbs answer cells are unresolved and cannot earn completion.** The syllabus is not marked complete.
- **987 objective controls use AI-reviewed proposed keys; no human teacher sign-off is claimed.** 535 controls use open-ended self-review.
- Spoken replies are not transcribed or automatically graded. Recordings stay in the current browser page; only progress/self-review markers are saved.
- Source editorial issues and media/content permissions remain under review. No open-source license is assigned to third-party course content.
- Browser checks use emulation and a simulated microphone, not a physical phone. SQLite/free hosting have small-beta operational limits.
- Old set-level attempts remain stored but do not automatically count toward question-level completion.

See `docs/VERIFICATION.md`, `docs/CONTENT_PROVENANCE.md` and `SYLLABUS_COVERAGE.md` for evidence and limitations.

The repository already had an initial commit; this release preserves that history and adds the complete portfolio beta as a new commit on main.
