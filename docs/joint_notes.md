# Joint analysis: working notes

Rules and criteria: `docs/criteria_joint.md`. Code: `src/study_program_intelligence/joint/`. Working tables:
`data/interim/joint/` (git-ignored). The cross-check's data (`data/interim/crosscheck/`, `data/raw/handbook_test/`) was
copied from Poovallal's data folder; his engine runs unchanged.

## Inputs read

- Soma's four comments on the study guide: (1) and (2) international students are missing from the student numbers
  and from the distance model; (3) programmes are joined by name although modules can differ, and only full-time
  programmes should count; (4) the professor's point about northern Germany, and at least 20 candidates.
- The cross-check on `poovallal/dev` (merged into `soma/joint`): engine, 12 marked handbooks, sweep.
- Soma's message of 30 Nov: the professor's key idea is that northern universities attract more students; find out
  why and whether OTH can use the same.

## Decisions taken while building (each before its result was seen, unless stated)

| # | Decision | Why |
|---|---|---|
| N1 | Crosswalk funnel candidate -> cross-check kind: the subject must be carried by more than half of at least 3 full-time offers, or be part of the candidate's name | with 1 or 2 offers the "most frequent subject" is chance (systems engineering was matched to Automatisierungstechnik, design management to Mediendesign); fixed after the first walk printed, before any handbook was fetched |
| N2 | Reference offers of a kind: title names the subject first, then universities of applied sciences before universities, nearest OTH first, one per institution (`walk.TITLE_STEMS`) | the subject tag alone gave references such as "Angewandte Naturwissenschaften" for Sensortechnik: Soma's comment 3 in practice |
| N3 | Route A nominates from its first 20 gate positions only | the reader's EMI-field marks exist for those |
| N4 | Marking blocks hold one level; a new reference with more than 20 listed electives has 20 drawn at random (seed 2026) | reading load; electives only fill the missing credits and are weighted by share. The funnel's and the cross-check's tables are marked in full |
| N5 | Cross-check handbooks in the funnel's table form: thesis and practical modules left out; a general-education slot stays as a compulsory row; a subject elective slot is dropped where the handbook lists its electives | the funnel's module kinds |
| N6 | The cross-check's handbooks are marked one at a time per candidate (first: OTH Regensburg Informatik BA and MA, both IT-Sicherheit MA, TH Deggendorf Medientechnik BA, BHT Technische Informatik MA); THWS Informationssicherheit is not marked again | sequential rule; IT-Sicherheit BA already fails on the funnel's two references |
| N7 | k of the international part: Amberg campus (EMI's campus) against the Bavarian state universities of applied sciences, students of all subjects, winter 2024/25; central value capped at 1 | the rule's range ends at k = 1; measured 0.98 |

## Things found on the way

- TH Deggendorf's Cyber Security bachelor was marked by both teams: 58 % already taught by the funnel's marks, 74 % by
  the cross-check's (a "partly" counts half there).
- Part-time by study model: 728 of 12,069 full-time-labelled bachelor and master offers (6.0 %). IT-Sicherheit MA: 5
  of 12 offers; of its 3 offers within 150 km none is full-time.
