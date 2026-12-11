# Local practice review — NOT ready for deployment

Source: supplied learn angreji.docx. The 94-page Word rendering is the stable page reference. The module index and printed footers differ; index ranges are retained in the raw inventory.

The automated inventory maps all 1,809 workbook entries to source text or table rows. Entries include instructions and reference cells, not just questions. The 237 source-context paragraphs are classified in `source_context_checklist.json`; 36 instructional directions are restored beside practice. This textual crosswalk and visual page audit are not a completed answer-key or editorial sign-off.

## Answer provenance

The source does not supply a complete answer key. Automatically checked answers are **proposed grammar keys reviewed by AI**, not human teacher verification. No response key is labelled “from module” or “teacher verified” without evidence of that provenance. Open work is labelled **open-ended review**. The internal `verified` status means the app has a reviewed proposed key; it does not imply a human teacher signed it off.

| Chapter | Sections | Response controls | Proposed grammar keys (AI reviewed) | Open-ended review | Unresolved keys |
|---|---:|---:|---:|---:|---:|
| Noun | 7 | 35 | 18 | 17 | 0 |
| Pronoun | 7 | 73 | 49 | 24 | 0 |
| Adjective | 6 | 58 | 17 | 41 | 0 |
| Conjunction | 2 | 55 | 25 | 30 | 0 |
| Verbs | 1 | 172 | 0 | 0 | 172 |
| Preposition of Time | 5 | 45 | 26 | 19 | 0 |
| Preposition of Place | 11 | 87 | 8 | 79 | 0 |
| Simple Present Tense | 9 | 114 | 104 | 10 | 0 |
| Present Continuous Tense | 8 | 91 | 81 | 10 | 0 |
| Present Perfect Tense | 8 | 88 | 78 | 10 | 0 |
| Present Perfect Continuous Tense | 4 | 40 | 30 | 10 | 0 |
| Simple Past Tense | 8 | 113 | 100 | 13 | 0 |
| Past Continuous Tense | 6 | 75 | 65 | 10 | 0 |
| Past Perfect Tense | 7 | 78 | 68 | 10 | 0 |
| Past Perfect Continuous Tense | 4 | 40 | 30 | 10 | 0 |
| Simple Future Tense | 7 | 72 | 62 | 10 | 0 |
| Future Continuous Tense | 7 | 70 | 49 | 21 | 0 |
| Future Perfect Tense | 8 | 70 | 50 | 20 | 0 |
| Future Perfect Continuous Tense | 4 | 40 | 30 | 10 | 0 |
| WH Questions | 4 | 63 | 20 | 43 | 0 |
| Modal Verb | 5 | 82 | 58 | 24 | 0 |
| Active Passive Voice | 12 | 102 | 19 | 83 | 0 |
| Word Forms | 1 | 1 | 0 | 1 | 0 |
| Idioms & Phrases | 30 | 30 | 0 | 30 | 0 |

## Review findings

- Verbs: 86 source rows contain two missing forms. The old coverage report incorrectly described the entire chapter as reference-only. The local UI now provides 172 distinct response fields for those rows; keys remain pending.
- Pronoun “I wonder if there / their are going to the party tonight”: neither offered option is correct. An explicitly labelled app correction now asks “I wonder if ___ going…” and adds “they’re”. The original question remains visible in source details and in the checklist.
- Place prepositions often need a picture or intended spatial relationship. These items use labelled self-review rather than a fabricated single answer.
- Conjunction and noun-form choices sometimes permit more than one natural meaning; these are explicitly self-reviewed instead of labelled objectively correct.
- Future Continuous section 4 is titled “Multiple Choice” in the source but supplies verb cues, not choices. Do not invent options and attribute them to the module.
- Present Continuous “Preparing for a Party” was merged into the preceding paragraph. Its heading is now separated, and story blanks have independent response fields.
- Modal Verbs theory was incorrectly attached to WH Questions; Active/Passive theory was incorrectly attached to Modal Verbs. Both now appear as optional references in the appropriate chapter and earn no exercise credit.
- Duplicate stories, source section headings, form artifacts and word banks are not counted as response tasks. Original entries remain in the crosswalk.
- Word Forms contains questionable word-family relationships (for example Happiness / Happy / Happen) and uncommon forms; retain as supplied but obtain editorial review before teaching them as authoritative.
- Tense stories can require different tenses for background actions and completed events. Do not automatically apply the chapter tense to every gap without reviewing the narrative.
- Story keys now include contextual alternatives and shared-auxiliary forms. British/American spellings, contractions and first-person shall alternatives are accepted where appropriate. WH repairs accept formal whom constructions.
- Future Continuous’s “yesterday” error has no unique future-date repair. It uses an explicit self-review rubric. The source’s imagined 2025 timeline is labelled in Future Perfect Continuous.
- Modal extra-word exercises contain additional source typos (“at him”, “person question”) and a dangling “to”. These are disclosed beside the affected item. The extra-word instruction is no longer miscounted as a question.

## Completion and data

Old set-level responses remain stored. They do not automatically earn question-level credit. Each response now has saved attempts and an explicit correct, incorrect, self-assessed or review-pending status. Chapter credit requires every question to be correct or explicitly self-reviewed on an approved open task. Pending keys cannot earn completion.

## Rights

The supplied module credits Pankaj Mittal and Vipin Kumar; its cover carries Angreji Club branding. No license or commercial reuse permission was supplied. Exercise wording, stories, reference tables, idiom explanations and branding need permission or replacement before commercial distribution. The audit files are source-derived working material; do not publish them without rights review.

## Outstanding before approval

The 172 blank Verb-form cells remain unresolved. Bulk verb-answer-table generation was blocked by a content filter and was not retried; a teacher-supplied verified key can be integrated through practice_keys.json. Human teacher verification and review of the flagged source issues remain outstanding. No new release was built or deployed for this local change.

## Accounting totals

24 chapters; 171 source sections; 1,809 source entries accounted for; 1,694 response controls (1,663 source-derived and 31 explicitly app-added reference applications). 987 proposed grammar-key controls, 535 open-ended review controls, 172 unresolved controls. These numbers count controls, not distinct textbook questions: multi-gap stories and table rows create several controls.

The checklist covers every original source entry, including retained instructions, references, duplicate text and moved theory. See ANSWER_KEY_REVIEW.md for every control’s answer provenance, accepted alternatives and rubric.
