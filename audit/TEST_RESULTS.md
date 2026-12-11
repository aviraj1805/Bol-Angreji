# Local practice verification — 9 December 2026

## Functional checks

`python -m pytest -q`: **86 passed** (139.08 seconds).

After the final normalization refinement for optional commas, time abbreviations and contractions, the three targeted provenance, source-correction and equivalent-answer tests also passed: **3 passed, 54 deselected** (1.90 seconds).

- All 24 English chapters open with teaching and expose their source practice sections.
- Every original workbook entry has a retained source disposition; instructions and references are not silently dropped.
- Question answers, attempts, incorrect-answer retries, CSRF checks, access restrictions and account isolation are exercised.
- Contractions and unordered noun identification are accepted where the reviewed key permits them.
- Pending keys cannot earn completion. Updated grading policies are considered when calculating completion.
- Every response control was submitted through the application routes. All 23 chapters with resolved practice policies completed and retained progress after sign-out/sign-in. Verbs saved drafts but could not earn completion.
- The malformed Pronoun choice has an explicit app correction while retaining the original source question. Learner account isolation passed.
- Existing diagnostic, interview, referral and access tests continue to pass.

## Mobile checks

`python tools/check_mobile_practice.py`: **passed**, using a fresh headless Chrome profile and a temporary local database.

- Viewport: **390 × 844**, reduced motion enabled.
- All **24 chapters / 171 sections** checked for horizontal overflow and expected response controls.
- Wrong-answer feedback and successful retry exercised through the UI.
- Microphone-unavailable typing fallback checked.
- Simulated microphone recording, private playback at 1× and saving without typing passed. Save remained disabled until playback ended. Exactly one self-review checkbox was available. **Zero audio uploads.**
- Full Noun (35 responses) and Simple Present (114 responses) chapters completed using proposed objective keys and explicitly self-assessed writing. Both retained completion after sign-out/sign-in.
- **Zero JavaScript page errors.**

Evidence: [machine-readable results](mobile/results.json), [question and feedback](mobile/question-mobile-viewport.png), [Noun retry](mobile/noun-mobile.png), [matching controls](mobile/matching-mobile.png), [private voice response](mobile/private-voice-mobile.png), [long-lesson completion](mobile/long-lesson-complete-mobile.png).

The first mobile run completed its assertions but exposed an unclosed test database connection during Windows cleanup. That connection was closed explicitly and the full mobile run passed again with exit code 0. This was Chrome emulation, not a physical phone; the simulated recording verifies mechanics, not spoken-answer quality.

## Source accounting

The supplied DOCX hash still matches the extraction snapshot. All **94 rendered pages**, **2,434 lesson-source paragraphs**, **1,809 workbook entries** and **171 sections** have a source disposition. Entries include questions, instructions, reference rows and duplicates; they are not 1,809 distinct questions. The app exposes **1,694 response controls**: 1,663 source-derived controls and 31 explicitly app-added applications for reference-only material.

## Limits and release status

These tests verify behavior, not human teacher approval of the language content. There are **987 proposed grammar-key controls**, **535 open-ended review controls**, and **172 unresolved controls**, all in Verbs. A chapter with unresolved keys cannot earn completion. This is **not a completed syllabus or deployment approval**. See [the chapter table](PRACTICE_REVIEW.md) and [per-control answer register](ANSWER_KEY_REVIEW.md).

Objective keys are AI-derived grammar proposals, not human teacher verification. No key is falsely labelled “from module” or “teacher verified”. Open work is labelled “open-ended review”. Human review of the proposals remains unverified. Questionable Word Forms reference relationships and additional source typos remain flagged in PRACTICE_REVIEW.md. Commercial reuse permission for the supplied wording, stories, tables, idioms and branding has not been supplied.

No release archive was rebuilt, uploaded or deployed for this local redesign. The hosted beta remains on the earlier set-level release.

Bulk verb-answer-table generation was blocked by a content filter and was not retried or worked around. The 172 cells across 86 source rows remain unresolved. A supplied, verified key can be integrated separately.

The existing `dist/bol-angreji-beta.zip` remains **8,000,783 bytes**, unchanged from 8 December. SHA-256: `44e15dc2f46f8d01187bb840af552b0feb2f35caf3eb3a1c6510a35e9b5a5735`. Tests used temporary local databases, not hosted learner storage. Nothing was pushed or deployed.
