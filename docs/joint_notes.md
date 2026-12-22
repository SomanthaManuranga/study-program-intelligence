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
| N8 | Class size: every candidate gets the funnel's distance model. A cross-check kind takes the funnel unit (type x level) with the most full-time offers carrying its subject (at least 3 offers and a quarter of the unit); where none exists, the cross-check measure is scaled by the median ratio funnel / cross-check of the same level | found after the first frame run [K]: the two measures differ by about a factor of two for the same programme (Informatik BA: 23 against 50 German first-years per programme), so mixing them favoured candidates that only had the cross-check measure (the first run put Medien-, Multimediatechnik BA first with 50 first-years; with the funnel model it has 21). The first run's decision is reported as a sensitivity |

## Things found on the way

- TH Deggendorf's Cyber Security bachelor was marked by both teams: 58 % already taught by the funnel's marks, 74 % by
  the cross-check's (a "partly" counts half there).
- Calibration (40 rows of the earlier marking, new packet format): 85 % give the same status as the earlier final facts (target 85 %).
- First run of the frame on the first readers' marks, before N8: decision Medien-, Multimediatechnik BA (first in 98 % of weight draws). After N8: Informatik BA (94 %). Neither is final: second readers and second references are open.
- Part-time by study model: 728 of 12,069 full-time-labelled bachelor and master offers (6.0 %). IT-Sicherheit MA: 5
  of 12 offers; of its 3 offers within 150 km none is full-time.

## State when the session stopped (usage limit), 30 Nov

Done: branch `soma/joint` (cross-check merged), criteria, the walk (12 candidates already checked, 9 more nominated),
8 of 10 new reference handbooks found (Sensortechnik BA and Mikrosystemtechnik BA still searching), marking sheets
(`joint.mark`: round r1 = 6 cross-check handbooks, round r2 = 8 new handbooks, 40 calibration rows), demand with
international students and the northern-Germany tables (`joint.demand`).

Running when it stopped (their files land on disk by themselves): first readers for blocks cal_01, r1_m01, r1_m02 and
all six r2 blocks (`docs/joint_marks_1_<block>.csv`; r1_b01, r1_b02, r1_m03 are finished); the web research on
northern Germany (`data/interim/joint/north_research.md`); the two handbook searches.

Left to do, in order:
1. `python -m study_program_intelligence.joint.mark check 1`, then `second` (blocks for the blind second reader),
   readers, then `third`, readers. Rows for Sensortechnik and Mikrosystemtechnik once their handbooks exist (round r3).
2. Second references for candidates that pass or nearly pass their first one (sequential rule).
3. `joint/frame.py` (not written yet): the final-frame conditions for every candidate from `funnel_mark4.final_facts`
   (the funnel's 642 rows) plus `joint.mark.final_facts`, class size from `data/interim/joint/demand.csv`, decision,
   one-rule-at-a-time table, the sweep, the cross-check's own marks side by side, calibration agreement.
4. Fresh-context reviewer, `results/joint/`, write-up `docs/joint_analysis.md`, PDF, tests, push.

Northern Germany, first numbers (official statistics; not yet reviewed):
- First-years per full-time bachelor offer in EMI's subjects, 2024: north 49, south 47, west 52, east 57 (German
  only: 33, 31, 33, 29). German first-years 2019-2024: north -20 %, south -10 %; foreign: north +10 %, south +46 %.
- State universities of applied sciences with 1,000+ students: 3 of 21 northern sites grew 2019-2024 (median -11 %),
  17 of 41 southern sites (median -1 %). The fastest growers are in Bavaria and grow through foreign students (OTH
  Weiden +73 % with 46 % foreign; TH Ingolstadt +35 %; THWS Schweinfurt +11 % with German students -31 %).
- By subject the north is clearly ahead per programme only in a few: Medieninformatik (66 against 24), Vermessung
  (50 against 27), Mikrosystemtechnik (one programme).
- So the data do not show that the north attracts more students in general; they show fewer, larger programmes in
  some subjects, and that growth comes from international students at English-taught sites.

## State when the session stopped again (usage limit), 30 Nov

Done since the first stop: all 10 new handbooks plus two second handbooks (TH Augsburg and Hochschule Esslingen for
Technische Informatik BA; Heilbronn and Esslingen for Softwaretechnik BA); first readers for rounds 1-5 and the
calibration (85 %, target 85 %); second readers for rounds 1-3 (390 rows, 83 differ); the frame code
(`joint/frame.py`: conditions, decision, variants, sweep); class size from the funnel model for every candidate (N8);
northern-Germany research (`docs/joint_north_sources.md`) and draft text (`docs/joint_analysis_draft_parts.md`).

Running when it stopped (files land in docs/ by themselves): third readers t1b_01, t1m_01 (t1m_02 done); second
readers s11b_01-03, s11m_01-02 (s11b_04 done; round 4) and s17b_01-02 (round 5).

Interim result (second readers in, third readers still open, so NOT final): passers Informatik BA, Technische
Informatik BA, Datenwissenschaft BA, Softwaretechnik BA; decision Informatik BA (first in 88 % of weight draws). OTH
has no plain Informatik bachelor (checked against the catalogue), so it counts as new; its largest share from one
OTH programme is 57 % (Medieninformatik).

Left to do:
1. When all marks are in: `python -m study_program_intelligence.joint.mark third` (rounds 4-5 disagreements), readers,
   then `joint.walk`, `joint.demand`, `joint.frame`.
2. Fresh-context reviewer of the frame figures and the write-up (Q7).
3. Write `docs/joint_analysis.md` from the draft parts and `results/joint/`, build the PDF (pypandoc, xelatex), tests,
   commit, push.
