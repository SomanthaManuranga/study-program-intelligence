---
title: "Our project, explained from zero"
subtitle: "What we did, why, and what came out, in simple English"
---

# 1. The question in one sentence

Which **new** study programme should the faculty EMI (electrical engineering, media and computer science) at OTH
Amberg-Weiden start, so that **more students** come to OTH, using only the **teachers and labs EMI already has**?

**Our answer:** a **data science bachelor**. Of the 20 most promising candidates, 7 could be checked in full, and only
this one passes every condition. But it passes only just, so we explain below how sure we are.

# 2. The rules we had to follow

| Rule | In plain words |
|---|---|
| New programme | It must not exist at OTH already. |
| More students | It should bring students who would not have come to OTH otherwise. |
| Existing resources only | No new teachers and no hired teachers. Every course must be taught by a teacher EMI already has, in that teacher's own field. No new lab. |
| 40 % to 80 % | At least 40 % of the programme must already be taught at EMI today (otherwise it costs too much new work). More than 80 % means it is just an old programme with a new name. |
| At least 20 students | At least 20 first-year students a year are expected (our own assumption; the professor gave no number). |
| Public data only | Official statistics, the national list of study programmes, the job board of the employment agency, and course descriptions that universities publish online; plus the subject names from EMI's timetables, which the professor gave us (teachers shown only as anonymous labels). |

The exact way we read these rules is our team's; the professor has not yet confirmed it in writing.

# 3. Words you will meet

| Word | Meaning |
|---|---|
| **Programme** | A degree course, for example "Informatik, Bachelor". |
| **Module** | One course inside a programme, for example "Databases". |
| **Credits (ECTS)** | A measure of study work. A typical module is 5 credits; one semester is 30 credits; a bachelor here has 210. |
| **Module handbook** | The official document that describes every module of a programme. Universities publish them online. |
| **First-years** | Students who start a programme in a given year. |
| **New to OTH** | First-years who would otherwise have studied somewhere else, not at OTH. |
| **Overlap** | How much of a new programme EMI already teaches today, as a share of its credits. |
| **Candidate** | A kind of programme we consider, for example "data science bachelor". |

# 4. The big idea: a funnel

A **funnel** is wide at the top and narrow at the bottom. We started with **every** programme in Germany and removed
the ones that do not fit, step by step, until only a few remained. Then we looked at those few very closely.

**Why a funnel?** In our first attempt we started from our own ideas (cybersecurity, robotics). That is risky: the
answer can only be one of our own guesses. A funnel lets the **data** suggest the candidates.

![The funnel of this project](figures/study_guide_funnel.png){ width=100% }

# 5. The steps, one by one

(The step numbers are this guide's own; the reasoning document for the professor counts slightly differently.)

## Step 1. Collect every programme in Germany

- **What we did:** we downloaded the official national list: 19,872 bachelor and master programmes.
- **Why:** so that no idea is left out.

## Step 2. Group programmes that are really the same

- **What we did:** a computer program read every programme title and its focus areas and turned the text into numbers
  that describe the meaning. Programmes with similar meaning got similar numbers and were put in one group. This gave
  824 kinds of programme.
- **Why:** the same subject has many names. "Informatik", "Computer Science" and "Angewandte Informatik" are one field.
- **Simple picture:** like sorting thousands of books into shelves by topic, not by their exact title.
- **How good:** in a check of 30 groups, 22 held one kind of programme (our bar was 24). Useful, not perfect.

## Step 3. Remove what does not fit

- **What we did:** each kind of programme, at bachelor and at master level, was tested (1,285 in all). We removed
  those OTH already offers, teacher-training programmes, fields that are clearly losing students, and fields that have
  nothing to do with EMI. 365 remained.
- **Why:** these can never be the answer, so there is no need to study them further.

## Step 4. Are students coming? (student trend)

- **What we did:** for each field we looked at how many German students started it in Bavaria each year from 2019 to
  2024 (official statistics).
- **Why:** a new programme needs a field that students want.
- **How we checked it:** we tested whether the past trend could predict later years. Often the best guess was simply
  "next year will be like this year", so the trend counts only a little.

## Step 5. Are there jobs?

- **What we did:** we counted job ads near Amberg (within 100 km), in Bavaria and in Germany, for words from the
  programme titles, using the job board of the Federal Employment Agency.
- **Why:** students choose programmes that lead to jobs.
- **Weakness:** this counts words in ads, not real jobs for graduates. It is only a rough signal.

## Step 6. How many students would come to OTH? (the Huff model)

- **What we did:** we used a standard model from geography, the **Huff model**.
- **How it works, simply:** students usually choose a university that is close and attractive. The model looks at
  where young people live in Bavaria and where the similar programmes are. A new programme in Amberg and Weiden gets
  more of the students who live near it and fewer of those who live near a competitor.
- **What it gives:** an estimate of first-years, and how many of them would otherwise have gone to an OTH programme.
  The rest are **new to OTH**. "New to OTH" is judged by distance to OTH's nearest programme, not by content.
- **Weakness:** we are not sure of the size, so we treat anything from a third to three times the estimate as
  possible.

## Step 7. Give every candidate a score and take the best 20

- **What we did:** programmes with the same name were joined into one candidate (175 candidates). Every candidate got
  a score from 1 (bad) to 5 (good) on five things: students (35 %), jobs (24 %), fit to EMI (24 %), little competition
  nearby (12 %), and young people from the region studying here instead of moving away (6 %). The percentages are the
  weights our team agreed on. The total gives a ranking; we took the best 20.
- **This is called MCDA** ("multi-criteria decision analysis"): a standard way to combine several different measures
  into one score with agreed weights.
- **Note:** "fit to EMI" here is only a rough check on module titles. The real check is the next step.

## Step 8. Can EMI really teach it? (the most important step)

- **Which candidates:** of the best 20, 9 lie outside EMI's field, 1 expects fewer than 20 students, and 3 masters
  publish no complete module handbook. That leaves 7 bachelors. We added a plain Informatik bachelor (ranked 25th) for
  comparison.
- **What we did:** for each of them we collected the published module handbooks of real programmes at other
  universities: two per candidate, one for business analytics and one for systems engineering (14 handbooks, 642
  modules). We compared **every module** with all 199 modules EMI teaches today.
- **For each module the question was:**
  1. Does EMI already teach this? (Two of EMI's 5-credit modules may together cover one bigger module.)
  2. If not, is there an EMI teacher in the same field who could teach it?
  3. Does it need a lab EMI does not have?
- **Who decided:** AI readers (computer language models) that followed written rules. Two readers judged every module
  without seeing each other's answers; they agreed 89 % of the time. A third reader decided the 72 disagreements.
  Then 120 pairs of modules with the same or a related title were read side by side, so that the same topic gets the
  same answer, or a written reason why not.
- **Why so careful:** in an earlier attempt the same topic got different answers in different handbooks. That made
  the result unfair.

## Step 9. The decision

| Candidate | Already taught at EMI | Can EMI's teachers teach every module? | First-years | Result |
|---|---|---|---|---|
| Cybersecurity | 58-77 % | no: one law module | 31 | fails |
| Business analytics and data science | 42 % | no: many business and economics modules | 78 | fails |
| Elektrotechnik | 77-80 % | no: one law module; also just above 80 % | 29 | fails |
| Systems engineering | 46 % | no: one module | 40 | fails |
| **Data science** | **55-79 %** | **yes** | **20** | **passes** |
| Computational engineering | 33-43 % | no, labs EMI lacks, and below 40 % | 21 | fails |
| Communication and social media | 47-53 % | no: journalism modules | 26 | fails |
| Informatik (for comparison, ranked 25th) | 77-78 % | yes | 22 | passes, but not in the best 20 |

**Rule fixed in advance:** if exactly one candidate passes, we recommend it if at least 15 of its students are new to
OTH. Data science expects about 17, so it is recommended.

# 6. How sure are we? The checks explained

**Important:** the "what if" table below belongs to the final decision. The Monte Carlo, PROMETHEE and stress-test
results come from an **earlier run** with looser rules, where cybersecurity and data science both passed on
conditions. They show that cybersecurity is the stronger programme whenever it is allowed. They are **not** evidence
for data science.

## The "what if" test (sensitivity test, final decision)

We changed one rule at a time and looked whether the answer stays the same.

| If we change ... | Does data science still pass? |
|---|---|
| at least 25 students instead of 20 | no |
| an EMI module counts only for as many credits as it has (a 5-credit module cannot cover a 7.5-credit one) | no |
| a teacher counts as suitable only if EMI already teaches that exact topic | no |
| electives counted as listed, not chosen | no |
| hired teachers allowed for up to 10 credits | yes, but cybersecurity and systems engineering pass too, and cybersecurity ranks ahead |
| the 80 % limit applied to one existing programme, not to all of EMI | yes |

**What it means:** data science passes only just. Small changes in the rules can remove it.

## The Monte Carlo method (earlier run)

- **The problem:** every number we use is uncertain (students, jobs, weights).
- **The idea:** the computer draws 10,000 versions of all scores and weights, each within its low-to-high range, and
  counts how often each candidate comes first. It is like rolling dice many times to see what usually happens.
- **Result:** in the earlier run, where cybersecurity and data science both passed on conditions, cybersecurity came
  first in 92 % of the draws. The final decision did not need this test, because only data science passes there.

## PROMETHEE (a second ranking method, earlier run)

- A different way to rank: it compares the candidates two by two on each criterion. If it agrees with the main
  ranking, we trust the ranking more.
- In the earlier run it also put cybersecurity first, as the main ranking did. In the final decision only one
  programme passes, so no ranking was needed.

## The stress test (earlier run)

- In the earlier run we tried 248,832 combinations of stricter and looser rules. Cybersecurity came first in 13.9 % of
  them; in all the others nothing passed. Data science came first in none. Under the strict reading of the rules,
  nothing passed in any combination.
- **What it means:** the answer depends strongly on how strictly "existing resources" is read.

## Independent reviewers

- After every step, a separate AI reviewer that had not seen our work re-checked the numbers and the text. Errors it
  found were fixed. Some checks failed and could not be fixed (for example, the count of similar programmes is not
  validated); they are reported as weaknesses.

# 7. The result

**Recommendation: start a data science bachelor at EMI**, built like the programmes at Hochschule Karlsruhe and
Hochschule Darmstadt.

- **Students:** about 20 first-years a year, about 17 of them new to OTH (a rough estimate).
- **Fits EMI:** EMI already teaches 55-79 % of it (mathematics, statistics, programming, databases, machine
  learning).
- **New teaching:** 35 to 75 credits of new courses, written by EMI's own teachers in their fields; about 0.8 to 1.7
  professors' teaching a year. Up to 21 of these credits are on topics EMI does not teach today (for example
  optimisation, biostatistics). **No new lab.**
- **Good:** the number of students in the field is growing (about 2.3 % a year).
- **Not so good:** many similar programmes nearby (11 within 150 km); it is the smallest of the checked candidates;
  part of it (up to 54 %) is already taught in OTH's AI programmes, so some students might move from there.

**The interesting alternative:** cybersecurity fails only on **one law module** (5 credits). If the faculty could
cover that one module with a hired teacher, cybersecurity would pass and would be the stronger choice (about 31
first-years).

# 8. Limits, honestly

- The module judgements were made by AI readers following rules, not checked by a person.
- Student numbers are rough estimates from a model.
- The job count measures words in ads, not real jobs.
- The count of similar programmes nearby is not validated.
- Three masters could not be checked because no complete handbook is published.
- Whether EMI's teachers have the free hours for the new teaching is not tested.
- Under the rules as first written, no programme passes. Data science entered the check only after a rule change, and
  it passes only because electives are counted as a new programme would choose them. Both choices were made after
  earlier results were seen; both are logged, with the results without them.
- Our reading of the professor's conditions is not yet confirmed by him in writing.

# 9. Where to read more

| If you want ... | Read |
|---|---|
| the reasoning for the professor (5 pages) | `docs/funnel_reasoning.md` |
| every number of every step | `docs/funnel_run2_notes.md` |
| every decision with date and reason | `docs/decision_log.md` |
| the result tables | `results/` |
