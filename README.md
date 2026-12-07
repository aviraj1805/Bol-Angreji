# Bol Angreji

**Clear English for engineering students, from campus conversations to graduate interviews.**

Bol Angreji is a mobile-first English speaking practice platform for third- and fourth-year engineering students. Students choose one of two learning paths, complete a three-part speaking diagnostic, and get a suggested starting lesson. The app combines plain-English teaching, worked examples, audio, private speaking practice, feedback and saved progress.

## Live beta and evidence

- **Public homepage:** [avirajvirape.pythonanywhere.com](https://avirajvirape.pythonanywhere.com/)
- **Recruiter voice-practice walkthrough:** [Watch the MP4](demo/voice-only-recruiter.mp4)
- **Campus event lesson walkthrough:** [Watch the MP4](demo/campus-event-phone.mp4)
- **Latest hosted homepage capture:** [View mobile screenshot](demo/screens/live-homepage-final.png)
- **Earlier path and lesson captures:** [English lesson before and after](demo/screens/english-before.png) · [Interview lesson before and after](demo/screens/interview-before.png)

The videos demonstrate browser-based microphone simulation and saved progress in the test flow. They are product walkthroughs, not recordings from a physical phone. The hosted homepage and lesson-demo checks use Chrome phone and desktop viewports.

The beta uses invitation-only registration. The live invitation is intentionally shared privately and is not published in this repository.

## Learning paths

| Path | What students practise |
| --- | --- |
| **English Only** | 24 original English topics, everyday conversation, clear sentences, questions, descriptions and workplace communication. |
| **English + Interview Communication** | The English topics plus introductions, project explanations, 25 open-ended HR questions, and mock interviews with follow-ups for software / IT and core engineering roles. |

Both paths begin with the same three-task speaking diagnostic. Students introduce themselves and ask a question back, request an event’s time and place and confirm the details, then explain a familiar task’s goal, action and result. The result suggests a starting lesson within the learner’s selected path.

Every chapter starts with a short plain-English teaching point and a worked example. Optional audio narration starts at 1.15× and remembers the learner’s speed setting. Students can revisit the explanation while practising. Speaking turns support recording and private playback, with typing as a fallback. Self-assessed progress is labelled as such. Recruiter project examples are open-ended and do not require typing or selecting a preset contribution.

Technical subject coaching is outside the course scope. Lessons practise communication about work students already understand.

## Product walkthrough

The recruiter sample on the homepage asks students to distinguish a team-level statement from a specific personal action. Choose an answer to see immediate feedback. The full app includes guided lessons, the diagnostic, path-specific chapters, speaking controls, revision and saved progress.

## Run locally

Requirements are Python 3.10 or newer and pip.

Create an environment with `python -m venv .venv`, activate it, and install dependencies:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

On macOS or Linux, activate with `source .venv/bin/activate` before installing. Open [http://127.0.0.1:5050](http://127.0.0.1:5050). Registration requires an invitation. See [deployment and invite management](deploy/README.md) for founder commands.

On `localhost` and HTTPS, supported browsers can request microphone access for recording. If microphone access is unavailable or declined, students can use the typing fallback. Recordings play privately in the browser and are not uploaded to the server. Student accounts and learning progress are stored in SQLite.

## Run the tests

```powershell
python -m pip install pytest
python -m pytest -q
```

The suite covers placement, teaching content, practice scenarios, account access, saved progress and isolated legacy commerce tests. The production private-beta configuration disables checkout and payment routes.

Additional browser checks are in `demo/`. Some scripts require Chrome and Playwright. The voice walkthrough uses simulated microphone input for repeatability.

## Deploy the private beta

The production release is packaged from a source allowlist. It contains application code, templates, styles, scripts, dialogue and lesson audio. It excludes local accounts, keys, databases, generated archives and the `instance` directory.

For the complete PythonAnywhere setup, release, persistent storage, HTTPS, private invite, disabling registration and renewal steps, see the [deployment manual](deploy/README.md).

The hosted deployment stores its database and session signing key in the account’s private `~/.bol-angreji/data` directory. Releases live separately under `~/.bol-angreji/releases`. Installing a new release and reloading the worker keeps learner accounts and saved progress in place.

**Never commit private invitation URLs or tokens, session keys, database files, credentials, or recordings of real learners.** The current beta is free with a private invitation. Payments remain disabled.

## Repository layout

```text
app.py                 Flask routes, authentication, storage and lesson flow
curriculum.py          English and interview chapter definitions
scenarios.py           Original conversation and role-play scenarios
teaching.py            Explanations, examples and teaching presentation data
templates/             Server-rendered pages
static/                Styles, JavaScript and lesson audio
deploy/                Allowlisted release packaging and host administration
demo/                  Browser checks and product walkthrough evidence
test_*.py              Automated test suite
```

## Project status

The private beta is deployed at the hosted link above. The main app, lesson content, deployment helpers and browser evidence are in this repository. Hosting availability and free-plan limits depend on the provider and account. Check the PythonAnywhere dashboard for current renewal and storage status.

## License

No open-source license has been added yet. Until the repository owner adds one, please contact the owner before reusing or redistributing this project.
