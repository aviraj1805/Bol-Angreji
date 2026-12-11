# Bol Angreji

### Explain your ideas clearly, from the classroom to your first interview.

A mobile-first practice studio for third- and fourth-year engineering students preparing for software, IT and core engineering roles. Learn a small rule, see a worked example, try your own answer and return to saved progress.

**[Live demo](https://avirajvirape.pythonanywhere.com/) · [Beta release](https://github.com/aviraj1805/bol-angreji/releases/tag/v0.1.0-beta) · [Syllabus](SYLLABUS_COVERAGE.md) · [Deployment manual](deploy/README.md)**

> **Private beta · Free with an invite.** The public homepage includes an interactive recruiter sample. Registration requires a private invite from the founder. No live invite, learner account or production credential is included here. Payments are disabled in private-beta mode.
>
> **Content status:** 172 Verbs answer cells remain unresolved and cannot earn completion. Available objective keys are AI-reviewed proposals, not human teacher verification. This is a working beta, not a certified or fully completed English course.

## A look inside

Current public homepage, captured on 10 December 2026. These are real browser screenshots, not design mockups. The live deployment is managed separately from repository tags.

![Bol Angreji desktop homepage with project communication preview](docs/screenshots/home-desktop.jpg)

<p align="center">
  <img src="docs/screenshots/home-mobile.jpg" width="300" alt="Bol Angreji homepage on a 390-pixel mobile viewport">
  <img src="docs/screenshots/practice-mobile.png" width="300" alt="Question-level noun practice with selectable answers and feedback in the repository build">
</p>

The practice screenshot shows the repository build using synthetic test data. Mobile captures use browser emulation; they are not physical-phone test evidence.

## Two learning paths

| Path | Practice |
| --- | --- |
| **English Only** | 24 English chapters in the supplied module's order: word classes, prepositions, tense forms, WH questions, modals, voice, word families and idioms. |
| **English + Interview Communication** | Everything in English Only, plus introductions, project explanations, 25 open-ended HR questions and mock interviews with follow-ups for software/IT and core roles. |

An invite provides access to both paths. The selected path controls the learning journey: interview chapters remain locked while English Only is selected. Technical subject coaching is outside scope.

### From first login to a useful reply

1. Choose a path and complete the three-task speaking diagnostic: introduce yourself and ask a question back; ask for an event's time and place and confirm them; explain a familiar task's goal, action and result.
2. Review the suggested starting lesson, then choose **Start here** or **Try again**.
3. Read a brief explanation and worked example before practice. Revisit either whenever needed.
4. Answer individual questions, check feedback, retry mistakes and complete sections independently.
5. Sign back in to resume saved work.

Five familiar starting settings cover meeting a classmate, finding a campus event, explaining a task, ordering at a canteen and meeting a recruiter. Recruiter speaking practice accepts original project examples and asks whether the learner described a personal action and a specific detail.

### Practice that fits the activity

- Individual answer fields, multiple-choice options and matching controls.
- Identification, forms, gap fills, conversions, error correction, rearrangement, story completion and original responses.
- Accepted-answer feedback and mistake review for constrained questions; explicit self-review for open writing and speaking.
- Guided explanations and audio. Teacher narration defaults to **1.15×**, with **1× / 1.15× / 1.3×** choices saved per learner.
- Private recording and replay at original speed, with typing fallback. Audio stays in the browser and is not uploaded or retained after leaving the page; a self-assessed progress marker is saved.
- Reduced-motion support, responsive layouts and instructions usable with sound off.

## Syllabus accounting

| Measure | Repository build |
| --- | ---: |
| English chapters | 24 |
| Source practice sections | 171 |
| Source entries accounted for, including instructions and references | 1,809 |
| Interactive response controls | 1,694 |
| AI-reviewed proposed-key controls | 987 |
| Open-ended self-review controls | 535 |
| Unresolved Verbs controls, blocked from completion | 172 |

Multi-gap activities create several controls; 31 controls are explicitly app-added applications for reference-only material. These counts are not claims that the book contains 1,694 distinct questions.

See the [chapter-by-chapter table](SYLLABUS_COVERAGE.md), [source checklist](audit/SOURCE_CHECKLIST.md), [answer-key register](audit/ANSWER_KEY_REVIEW.md) and [review findings](audit/PRACTICE_REVIEW.md).

## Technology

**Python 3.10+ · Flask · Jinja templates · SQLite · HTML/CSS · vanilla JavaScript · browser MediaRecorder · pytest**

The app is server-rendered and needs no Node build step, cloud AI API key or external database service. Optional browser checks use Playwright and Chrome. The PythonAnywhere deployment keeps code releases separate from persistent SQLite storage.

## Run locally

```sh
git clone https://github.com/aviraj1805/bol-angreji.git
cd bol-angreji
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```sh
# macOS / Linux
source .venv/bin/activate
```

Install and start:

```sh
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5050**. In a second terminal, using the same environment and project directory, create an invite for your local database:

```sh
python tools/local_invite.py
```

Open the printed loopback URL to register. Each run replaces the previous **local** invite. It does not contact the hosted site. Do not publish the generated URL. The default `instance/` directory is created automatically and is ignored by Git.

### Configuration

Set environment variables in your shell or host configuration; `.env` files are not automatically loaded.

| Variable | Default | Purpose |
| --- | --- | --- |
| `BOL_DATA_DIR` | Flask's local `instance/` directory | Private database and generated session-signing key. Use the same value for the app and local invite command. |
| `HOST` | `127.0.0.1` | Local development bind address. |
| `PORT` | `5050` | Local development port; also used by the local invite command. |
| `BOL_HOST_DIR` | `~/.bol-angreji` | Deployment release pointer and persistent host directory. |
| `COURSE_PRICE` | `600` | Whole-rupee setting for the isolated legacy commerce simulator. |
| `REFERRAL_COMMISSION` | `200` | Simulator commission; must be between zero and price. |

`PRIVATE_BETA` is a Flask configuration setting, enabled by default and enforced by the hosted WSGI entry point. Beta access costs ₹0 and commerce routes are disabled. Price/commission settings do not enable real payments. No live payment integration is configured. The session key is generated on first use; preserve it and the database when deploying updates.

## Test and verify

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover placement outcomes, teaching gates, both paths and access restrictions, every chapter's response controls, answer alternatives, retries, self-assessment, separate learner progress, sign-out/sign-in persistence, pending-key locks, package contents and data preservation across installations. Legacy commerce tests use an isolated simulator.

Optional phone-sized browser checks (Google Chrome required):

```sh
python -m pip install -r requirements-browser.txt
python tools/check_mobile_practice.py
```

This uses a temporary database, a 390 × 844 viewport and a simulated microphone. It checks all 171 sections, private replay, typing fallback and completion/persistence for Noun and the longer Simple Present lesson. Generated evidence is local test output. See [verification notes](docs/VERIFICATION.md) for the release's actual results and limits.

## Deploy to PythonAnywhere

```sh
python deploy/package.py
```

Upload the generated `dist/bol-angreji-beta.zip` through your hosting account. The archive includes runtime code, lesson data, templates, scripts, styles and audio; it excludes local learner storage and credentials.

Run the archive using the host's configured Python version, install dependencies in its virtual environment, and reload the web application. The installer creates a new release directory while preserving `~/.bol-angreji/data`. Keep previous releases for rollback. See [the complete setup, update and invite-management manual](deploy/README.md).

The free hosting plan has limited disk/CPU resources, one web worker and a renewal requirement. Check the [current PythonAnywhere free-account limits](https://help.pythonanywhere.com/pages/FreeAccountsFeatures) and your dashboard before deployment. Use HTTPS for hosted sign-in and microphone access. Do not use Flask's development server as the production server.

## Project structure

```text
app.py                        Authentication, routes and persistence
curriculum.py / teaching.py    Chapter definitions, explanations and examples
scenarios.py                  Five interactive conversation settings
workbook_data.json            Source practice content in module order
practice_engine.py            Question construction, grading and alternatives
practice_routes.py            Individual attempts and completion rules
practice_keys.json            Reviewed proposed keys and review decisions
practice_context.json         Source instructions restored beside exercises
practice_review_decisions.json Editorial decisions used to build the keys
templates/                    Server-rendered learning and account pages
static/                       CSS, JavaScript and 74 narration/dialogue clips
deploy/                       Release packager, installer and host administration
tools/                        Local invite, mobile checks and publication scan
test_*.py                     Automated tests
.github/workflows/tests.yml   CI on Python 3.10 and 3.12
docs/                         Screenshots, provenance, verification and release notes
audit/                        Curated source-to-app and answer-review reports
```

## Known limitations

- **172 unresolved Verbs answers:** drafts may be saved, but those items and the chapter cannot earn completion.
- **AI-reviewed answer keys:** proposed answers have not received human teacher sign-off. Multiple accepted alternatives are included, but review may identify more.
- **Self-assessment is not automatic speech evaluation.** The app does not transcribe, score pronunciation or certify fluency. Open replies are not marked objectively correct or incorrect.
- **Source editorial issues remain**, including questionable Word Forms relationships and disclosed typos. The syllabus is not certified complete or error-free.
- Existing set-level attempts remain stored but do not automatically earn the newer question-level completion credit.
- SQLite and free hosting suit a small beta; backups, broader accessibility/device testing and production-scale operations need further work. No physical-phone verification is claimed by the browser tests.
- The hosted demo may differ from a repository tag. Public homepage screenshots show the deployed homepage on the capture date, not proof that every tagged feature is deployed.

## Attribution, content provenance and rights

The English practice content was supplied in **learn angreji.docx**, whose cover uses Angreji Club branding and whose metadata credits Pankaj Mittal and Vipin Kumar. These credits are provenance information, not verification of ownership or a reuse license. Source wording and learning progression are retained in the lesson data; application-specific explanations, scenarios, interfaces and code were developed for Bol Angreji with AI assistance.

**No open-source license is granted to the third-party course content.** Commercial reuse permission has not been supplied. The original DOCX, rendered source PDF, production data and private invites are excluded. Public availability of this portfolio does not establish a right to redistribute the course material or media. Review [CONTENT_PROVENANCE.md](docs/CONTENT_PROVENANCE.md) before reuse. No blanket project license is assigned in this beta.
