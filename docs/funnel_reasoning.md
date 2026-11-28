---
title: "Which new study programme should EMI start?"
subtitle: "The reasoning behind every step, for the supervisor"
---

# The question and the conditions

**Question.** Which new degree programme would bring more students to the faculty EMI (electrical engineering,
media and computer science) at OTH Amberg-Weiden?

**Conditions** (from the supervisor, as the team applied them):

| # | Condition | How we applied it |
|---|---|---|
| 1 | A whole new programme that attracts students new to OTH | only programmes OTH does not offer; first-years new to OTH estimated |
| 2 | Existing resources only: no new lecturers, no hired lecturers | every module of the new programme needs an existing EMI lecturer suitable for it; no lab EMI does not have |
| 3 | At least 40 % already taught at EMI | at least 40 % of the programme's credits covered by existing EMI modules |
| 4 | Above 80 % overlap is not a new programme | at most 80 % overlap with existing EMI modules |
| 5 | At least 20 first-years | our own assumption, agreed in the team |
| 6 | Public data only | official statistics, the national programme catalogue, the job board of the employment agency, published module handbooks |

**Short answer.** Under these conditions one programme passes among the 20 best-ranked candidates: a **data science
bachelor**. It passes narrowly (details in part 4).

# The steps, one by one

Each step was fixed in written rules before it ran, checked by an independent reviewer afterwards, and every later
change of a rule is logged with its reason (`docs/decision_log.md`).

## Step 1. Collect every programme in Germany

- **What:** all 19,872 bachelor and master offers of the national catalogue, with their titles and subject areas.
- **Why:** the answer should come from the data, not from our own ideas. Our first analysis started from ideas
  (cybersecurity, robotics); that limits the answer to what we already thought of.

## Step 2. Sort them into kinds of programme

- **What:** a language model turned every title and focus area into numbers; programmes with similar content were
  grouped. Result: 824 kinds of programme.
- **Why:** "Informatik", "Computer Science" and "Angewandte Informatik" are the same field under different names; a
  title list would miss that.
- **How sure:** a reader's check of 30 groups found 22 that hold one kind of programme (our bar was 24). The grouping
  is useful but not perfect.

## Step 3. Remove what does not fit

- **What:** each kind of programme at bachelor and master level (1,285 in all) went through four screens: already at OTH
  (44 removed), state teacher training (244), shrinking with a reliable trend (17), outside EMI's field (859; a unit
  can fail several). 365 remained.
- **Why:** the programme must be new to OTH, within EMI's field, and not in a field that is losing students.

## Step 4. Are students coming?

- **What:** the number of German first-years in Bavaria for each field, 2019 to 2024, from the Federal Statistical
  Office.
- **Why:** a new programme needs a growing or at least stable pool of students.
- **How sure:** weak. When we tested forecasting methods on past years, "next year like this year" was the most
  reliable on average. We use the trend only as one part of the score.

## Step 5. Are there jobs?

- **What:** job ads within 100 km of Amberg, in Bavaria and in Germany, counted for keywords taken from the
  programme titles.
- **How sure:** weak. The count shows how often a word appears in ads, not how many jobs wait for graduates.

## Step 6. How many first-years, and how many new to OTH?

- **What:** a standard location model (the Huff model). Students choose among the universities near them, weighted
  by distance. It gives first-years for a programme in Amberg and Weiden, and the share that would otherwise have
  studied at OTH anyway.
- **How sure:** rough. The range runs from a third to three times the middle value. "New to OTH" is modelled, not
  measured.

## Step 7. Can EMI teach it?

The decisive step, and the one that was redone after an independent re-check.

- **One candidate per field.** Programmes with the same title count as one candidate (Informatik was split into
  several small groups before, which made it look rare).
- **Which candidates were checked.** The 20 candidates with the best score on demand, jobs, competition and region.
  Of these, every candidate within EMI's field that has a complete public module handbook and expects at least 20 first-years
  was checked: 7 bachelors.
  Three masters publish no complete handbook. A plain Informatik bachelor (25th) was checked as a control.
- **How.** Every module of two real module handbooks per candidate (14 handbooks, 642 modules) was compared with
  all 199 modules of EMI's bachelor handbooks. For each module, readers decided: does an EMI module already cover it
  by content (two 5-credit EMI modules may together cover one larger module)? If not, is there an EMI lecturer
  suitable for it, meaning an EMI module or timetable subject on the topic, or the same field?
- **Checks.** Two readers marked every module without seeing each other's answers. They agreed on 570 of 642
  (89 %), and a third reader settled the other 72. Then 120 pairs of similar modules were compared side by side, so
  that the same topic gets the same answer in every handbook.
- **Limit:** the readers are AI models working to written rules; no person checked the modules.

## Step 8. The decision under the conditions

| Candidate (rank) | Already taught at EMI | A suitable EMI lecturer for every module? | First-years | Result |
|---|---|---|---|---|
| Cybersecurity bachelor (2) | 58-77 % | no: a compulsory module on IT-security law (5 credits) in each handbook | 31 | fails |
| Business analytics and data science bachelor (3) | 42 % | no: economics, law and business modules (55 credits) | 78 | fails |
| Elektrotechnik bachelor (5) | 77-80 % | no: a compulsory law module (5 credits) | 29 | fails (also just above 80 %) |
| Systems engineering bachelor (10) | 46 % | no: one compulsory module (5 credits) | 40 | fails |
| **Data science bachelor (18)** | **55-79 %** | **yes** | **20** | **passes** |
| Computational / software engineering bachelor (19) | 33-43 % | no (15 credits), and labs EMI lacks | 21 | fails |
| Communication and social media bachelor (20) | 47-53 % | no: journalism and marketing (36 credits) | 26 | fails |
| Informatik bachelor (control, 25) | 77-78 % | yes | 22 | passes, but outside the 20 best |

Electives are counted as a new programme would choose them: from those EMI can teach. A compulsory module that no
EMI lecturer can teach cannot be avoided.

# The result

**Recommendation under the conditions: a data science bachelor**, modelled on the programmes of Hochschule Karlsruhe
and Hochschule Darmstadt.

- **About 20 first-years a year** (the middle estimate is 20.3, just above the minimum of 20), **about 17 of them new
  to OTH** (rough range 5 to 55).
- **EMI already teaches 55-79 %** of such a programme (by content).
- **New teaching:** 35 to 75 credits, all by existing EMI lecturers in their own fields, about 0.8 to 1.7
  professors' teaching a year. **No new lab.**
- **Why it fits EMI:** the programme combines mathematics, statistics, programming, databases and machine learning,
  which EMI teaches across its computer science and AI programmes.

# How sure we are

**It passes only narrowly.**

| If we change ... | Result |
|---|---|
| minimum class size 25 instead of 20 | no programme passes (data science expects about 20) |
| credits must match, not only content | no programme passes |
| a module counts only if an EMI module already has its exact topic | no programme passes |
| electives taken as listed, not chosen | no programme passes |
| hired lecturers allowed for up to 10 credits | data science, cybersecurity and systems engineering pass |
| the 80 % limit applied to one existing programme | data science still passes |

**Other risks:**

- **Overlap with OTH's own programmes.** Up to 54 % of the data science programme is taught in OTH's AI programmes
  today (on one of the two model handbooks). If more than about 26 % of its students would otherwise have chosen an OTH programme, fewer than 15 would be
  new to OTH.
- **Upper limit.** One of the two model handbooks (Karlsruhe) reaches 79 % overlap, close to the 80 % limit. That
  figure depends on which electives the new programme would offer: with the electives EMI already covers taken first
  it would be 81 % and fail the limit; with all teachable electives in proportion it is 79 %; with only those that
  need a new module first, 77 %.

**What would change the answer:** one IT-security law module. Cybersecurity fails only on a 5-credit law module in
each handbook. If the faculty can cover that one module, cybersecurity becomes the stronger candidate: about 31
first-years, 26 new to OTH, and more job ads nearby.

# Limits we state openly

- All module judgements come from AI readers following written rules, with independent second and third readers;
  no person checked them.
- Student numbers are rough model sizes; "new to OTH" is modelled, not measured.
- The job measure counts words in ads, not jobs for graduates; competition counts are not validated.
- Three masters could not be checked because no complete handbook is published.
- Whether EMI's lecturers have the hours for the new teaching is not tested; the timetables are incomplete for this.

# Where to find everything

| What | Where |
|---|---|
| Every step with all numbers | `docs/funnel_run2_notes.md` |
| Every decision with date and reason | `docs/decision_log.md` |
| The rules | `configs/funnel.yaml`, `docs/funnel_rules_v4.md` |
| The result tables | `results/` |
