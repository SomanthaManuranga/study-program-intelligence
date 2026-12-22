---
title: "Which new study programme should EMI start?"
subtitle: "The reasoning behind every step, for the supervisor"
---

# The question and the conditions

**Question.** Which new degree programme would bring more students to the faculty EMI (electrical engineering,
media and computer science) at OTH Amberg-Weiden?

**Conditions.** The supervisor set the frame; the exact readings below are the team's and are **not yet confirmed by
the supervisor in writing**.

| # | Condition | How we applied it |
|--|----------------|------------------------------------|
| 1 | A whole new programme that attracts students new to OTH | only programmes OTH does not offer; first-years new to OTH estimated |
| 2 | Existing resources only | no new and no hired lecturers: every module needs an existing EMI lecturer suitable for it (same field); no lab EMI does not have (team's reading) |
| 3 | At least 40 % already taught at EMI | at least 40 % of the programme's credits covered by existing EMI modules; content counts, two 5-credit EMI modules may together cover one module (team's reading) |
| 4 | Above 80 % is not a new programme | at most 80 % overlap with all existing EMI modules (team's reading; earlier we applied 80 % to one existing programme) |
| 5 | Enough students | at least 20 first-years (the team's assumption; the supervisor gave no number) |
| 6 | Public data | official statistics, the national programme catalogue, the employment agency's job board, published module handbooks; plus the subject names from the EMI timetables the supervisor provided (lecturers only as anonymous labels) |

**Short answer.** Of the 20 best-ranked candidates, 7 could be checked in full. Under the conditions above one of
them passes: a **data science bachelor**. It passes narrowly, it is the smallest of the checked candidates, and it
passes only under rule choices we made after seeing earlier results (part 4).

# The steps, one by one

Rules were written down before each step ran, and an independent AI reviewer re-checked every step afterwards.
Several rules were changed after a result was seen. Each change is logged with its reason, and the result without the
change is reported next to it (`docs/decision_log.md`, `configs/funnel.yaml`).

## Step 1. Collect every programme in Germany

- **What:** all 19,872 bachelor and master offers of the national catalogue, with titles and subject areas.
- **Why:** the answer should come from the data, not from our ideas. Our first analysis started from ideas
  (cybersecurity, robotics), which limits the answer to what we already thought of.
- **How sure:** the catalogue is the official national list; only full-time offers were used later.

## Step 2. Sort them into kinds of programme

- **What:** a language model turned every title and focus area into numbers; programmes with similar content were
  grouped. Result: 824 kinds of programme.
- **Why:** "Informatik", "Computer Science" and "Angewandte Informatik" are the same field under different names; a
  title list would miss that.
- **How sure:** a check of 30 groups found 22 that hold one kind of programme (our bar was 24). Useful, not perfect.

## Step 3. Remove what does not fit

- **What:** each kind of programme at bachelor and master level (1,285 in all) went through four screens: already at OTH
  (44 removed), state teacher training (244), a reliably falling trend (17), outside EMI's field (859; one can fail
  several). 365 remained.
- **Why:** the programme must be new to OTH, within EMI's field, and not in a field with a reliably falling number of
  students.
- **How sure:** the field screen is generous on purpose: 9 of the 20 best-ranked candidates later turned out to be
  outside EMI's field. Many remaining fields shrink slowly (the median is -2 % a year); only reliable steep falls were
  removed.

## Step 4. Are students coming?

- **What:** German first-years in Bavaria for each field, 2019 to 2024 (Federal Statistical Office).
- **Why:** a new programme needs a growing or at least stable pool of students.
- **Result:** most fields shrink slowly; foreign students grow. Data science grows by about 2.3 % a year, and the
  trend passed our reliability test.
- **How sure:** weak. When we tested forecasting methods on past years, "next year like this year" was the most
  reliable on average, so the trend is only one part of the score.

## Step 5. Are there jobs?

- **What:** job ads within 100 km of Amberg, in Bavaria and in Germany, for keywords taken from the programme titles.
- **Why:** graduates must find work, ideally in the region.
- **Result:** data science 67 ads within 100 km for its middle keyword, cybersecurity 79.
- **How sure:** weak. The count shows how often a word appears in ads, not how many jobs wait for graduates.

## Step 6. How many first-years, and how many new to OTH?

- **What:** start from the average number of German first-years per existing programme of the field in Bavaria; then
  a standard location model (the Huff model: students choose by distance) scales it for a programme in Amberg and
  Weiden and estimates the share that would otherwise have studied at OTH.
- **Why:** the supervisor's measure of success is students new to OTH.
- **How sure:** rough. The range runs from a third to three times the middle value. "New to OTH" rests on distance to
  OTH's nearest programme, not on content, and is modelled, not measured.

## Step 7. Rank the candidates and check whether EMI can teach them

- **Ranking:** every candidate got a score from 1 to 5 on student demand (35 %), jobs (24 %), a rough fit to EMI's
  module titles (24 %), competition nearby (12 %) and regional effect (6 %): the project's agreed weights without
  feasibility. The 20 best were taken; a candidate that drops out is not replaced.
- **One candidate per field:** programmes with the same title count as one candidate (Informatik had been split into
  small groups, which made it look rare; counted as one field it ranks 25th).
- **Which were checked:** of the 20 best, 9 are outside EMI's field, 1 master expects fewer than 20 first-years, and 3
  masters publish no complete module handbook. The remaining 7 bachelors were checked, plus a plain Informatik bachelor
  (25th) as a control.
- **How:** every module of the public module handbooks of real programmes (two per candidate; one for business
  analytics and for systems engineering; 14 handbooks, 642 modules) was compared with all 199 modules of EMI's
  bachelor handbooks. For each module the readers decided: does an EMI module already cover it by content? If not, is
  an EMI lecturer suitable for it (an EMI module or timetable subject on the topic, or the same field)?
- **Checks:** two readers marked every module without seeing each other's answers and agreed on 570 of 642 (89 %); a
  third reader settled the other 72. Then 120 pairs of similar modules were read side by side, so that the same topic
  gets the same answer, or a stated reason for a difference.
- **How sure:** the readers are AI models working to written rules. A check of 40 deciding modules by the two team
  members was planned and then dropped; no person checked a module.

## Step 8. The decision under the conditions

| Candidate (rank) | Already taught at EMI | A suitable EMI lecturer for every module? | First-years | Result |
|---|---|---|---|---|
| Cybersecurity bachelor (2) | 58-77 % | no: one compulsory IT-security law module (5 credits) in each handbook | 31 | fails |
| Business analytics and data science bachelor (3) | 42 % | no: economics, law and business modules (55 credits) | 78 | fails |
| Elektrotechnik bachelor (5) | 77-80 % | no: one compulsory law module (5 credits) | 29 | fails (also just above 80 %) |
| Systems engineering bachelor (10) | 46 % | no: "Systementwicklungsmethodik 1" (5 credits) | 40 | fails |
| **Data science bachelor (18)** | **55-79 %** | **yes** | **20** | **passes** |
| Computational / software engineering bachelor (19) | 33-43 % | no (15 credits), labs EMI lacks, and below 40 % | 21 | fails |
| Communication and social media bachelor (20) | 47-53 % | no: journalism and communication-science modules (36 credits) | 26 | fails |
| Informatik bachelor (control, 25) | 77-78 % | yes | 22 | passes, but outside the 20 best |

Electives are counted as a new programme would choose them: those EMI can teach first. A compulsory module that no
EMI lecturer can teach cannot be avoided.

**Decision rule (fixed in advance):** with exactly one candidate passing, it is recommended if at least 15 of its
first-years are new to OTH.

# The result

**Recommendation under the conditions: a data science bachelor**, modelled on the programmes of Hochschule Karlsruhe
and Hochschule Darmstadt.

- **About 20 first-years a year** (20.3, just above the minimum of 20), **about 17 new to OTH** (rough range 5 to 55).
  It is the smallest of the eight checked candidates; it is chosen because it is the only one of the first 20 that
  passes.
- **EMI already teaches 55-79 %** of it (by content).
- **New teaching:** 35 to 75 credits, about 0.8 to 1.7 professors' teaching a year. Up to 21 of these credits are on
  topics EMI does not teach today (for example optimisation, environmental monitoring, biostatistics); lecturers of
  the same field would have to write them. **No new lab.**
- **For it:** student numbers in the field grow (about 2.3 % a year, a reliable trend); it combines mathematics,
  statistics, programming, databases and machine learning, which EMI teaches in its computer science and AI
  programmes.
- **Against it:** competition is high (11 similar programmes within 150 km, 5 within 100 km, against 1 within 100 km
  for cybersecurity).

# How sure we are

**It passes only narrowly, and under choices made after earlier results were seen.**

- **Rule choices.** Under the rules as first written, no candidate passes. Data science entered the check list only
  after a rule change (it had been dropped because two small linked groups were mixed). It passes only because
  electives are counted as a new programme would choose them (with electives counted as listed, 3 of its credits have
  no suitable lecturer). Both changes are logged, with the results without them.

| If we change ... | Result in the first 20 |
|---|---|
| minimum class size 25 instead of 20 | no programme passes (data science expects about 20) |
| credits must match, not only content | no programme passes (the Informatik control still passes) |
| a module counts only if an EMI module already has its exact topic | no programme passes |
| electives taken as listed, not chosen | no programme passes |
| hired lecturers allowed for up to 10 credits | data science, cybersecurity and systems engineering pass; in our ranking cybersecurity leads |
| the 80 % limit applied to one existing programme | data science still passes |

**Other risks:**

- **Overlap with OTH's own programmes.** Up to 54 % of the data science programme is taught in OTH's AI programmes
  today (on one of the two model handbooks). The model expects 14 % of its students to come from OTH programmes; if
  more than 26 % did, fewer than 15 would be new to OTH (at 35 %, 13).
- **Upper limit.** One handbook (Karlsruhe) reaches 79 % overlap, close to the 80 % limit. That figure depends on
  which electives are offered (77 % to 81 %), and it rests partly on two large elective blocks whose handbook lists
  only intended topics.

**What would change the answer.** Cybersecurity fails only on one 5-credit IT-security law module in each handbook.
With one hired lecturer for that module it would pass, and in our ranking it leads data science (first in 92 % of
random draws): about 31 first-years, 26 new to OTH, less competition and more job ads nearby. That would need an
exception to the rule "no hired lecturers".

# Limits we state openly

- All module judgements come from AI readers following written rules, with independent second and third readers; the
  planned check by the team was dropped.
- The conditions' exact readings are the team's and are not yet confirmed by the supervisor.
- Student numbers are rough model sizes; "new to OTH" is modelled, not measured.
- The job measure counts words in ads; competition counts are not validated.
- Three masters could not be checked because no complete handbook is published.
- Whether EMI's lecturers have the hours for the new teaching is not tested; the timetables are incomplete for this.

# Where to find everything

| What | Where |
|---|---|
| Every step with all numbers | `docs/funnel_run2_notes.md` |
| Every decision with date and reason | `docs/decision_log.md` |
| The rules and their changes | `configs/funnel.yaml`, `docs/funnel_rules_v4.md` |
| The result tables | `results/` |
