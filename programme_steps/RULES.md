# Rules of the programme steps

A simpler version of `programme_decision/`, built in six steps. After each step the result is shown, and the next step
starts only after a yes from Soma. `programme_decision/` stays as it is: it is the closed earlier version.

**Question:** which new full-time programme should OTH Amberg-Weiden (faculty EMI) start now, so that it brings enough new
students and its graduates find good jobs in the future?

## 1. This is not a blind test

These things were known before the rules were written:

- `programme_decision/` put Informatik BA first (3.72), without a clear winner. Older analyses in this project had other
  first places (IT-Sicherheit BA, Embedded Systems BA, Technische Informatik BA).
- A quick calculation with today's students and weights 50/50, over programmes that were already compared by module:

| Programme | Score | Students new to OTH today |
|---|---|---|
| Informatik BA | 3.48 | 24 |
| Technische Informatik BA | 3.24 | 26 |
| Business Analytics & AI MA | 3.24 | 29 |
| Embedded Systems BA | 3.22 | 28 |
| Film BA | 3.09 | 52 |
| Visual Computing MA | 3.08 | 25 |
| Data Science BA | 3.03 | 23 |
| IT-Sicherheit BA | 2.92 | 32 |

- Film BA would be first with the weights 60/40 and 70/30, although its jobs shrink by 1.7 %. Embedded Systems MA falls just
  below 20 students. So a "clear winner" is already unlikely.
- 29 of the 66 kinds have been compared by module.
- The number of groups (824), of kinds after step 2 (66) and the weak points of the grouping were known too.

Not known: how many of the 66 kinds have at least 20 students today, and what the second reading of the marks changes.

## 2. Four rules (yes or no)

| No. | Rule |
|---|---|
| 1 | New to OTH, and in EMI's field |
| 2 | EMI already teaches 40 to 80 % of it, judged by the two timetables (the handbooks alone are not up to date) |
| 3 | At most one new professor (45 credits a year), and no laboratory EMI lacks |
| 4 | At least 20 students new to OTH today (newest data: 2024), German and international counted together from the start |

## 3. Two scores (1 to 5 points)

The lowest value of the 66 kinds gets 1 point, the highest gets 5.

| Score | Weight in the main table |
|---|---|
| Students new to OTH today | 50 % |
| Job growth from 2025 to 2035 | 50 % |

## 4. Six steps

1. Group all programmes in Germany by content.
2. Keep what is new to OTH and in EMI's field. Show what was removed and why.
3. Count today's students, German and international. Keep kinds with at least 20.
4. Compare the modules with EMI's timetables: overlap, new staff, laboratories. A second, independent reading of the existing
   marks is made for the eight programmes in section 1. Soma and Poovallal decide the rows where the two readings differ. A kind
   that was not compared, has at least 20 students and could come first is shown to Soma.
5. Add the job growth to 2035.
6. Ranking: five separate tables with the weights students/jobs 30/70, 40/60, **50/50**, 60/40 and 70/30, each with student points,
   job points, total and place, and a short summary of who is first in each. The 50/50 table gives the first place. First in all
   five tables = "clear winner". Otherwise "leading option", and we say which weights change the result.

**Left out on purpose:** student numbers for 2032 and any student trend, jobs in 2045, days to fill a job, a top-20 cut with a
first score, and a rule that jobs must not decline.

## 5. Honesty rules

- The exact rule of a step is written here and committed before its result is looked at.
- Something is changed only if it is wrong or unclear, never because of which programme wins.
- Every change and its reason go into `docs/decision_log.md`.
- A mark made by an AI reader is called an AI mark. It is never recorded as a check by a person.

## 6. Exact rule of step 1

**Reused:** the grouping of 14 November 2026 (`funnel_types.py`; `data/interim/funnel2_offer_types.csv` and `funnel2_types.csv`).
The language model is not run again, unless a real error is found.

**Counted again** by `programme_steps/step1.py`, from the saved replies of the study catalogue (19 October 2026):

| Count | Meaning |
|---|---|
| Entries in the catalogue | different entry numbers in the saved replies |
| All offers | bachelor and master in Germany; the same university, title and degree count once, and the full-time variant is kept |
| Full-time offers | of these, the study form is "Vollzeitstudium" |
| Groups | groups of full-time offers with similar content, each at two or more universities. A bachelor and a master can be in the same group; they are separated in step 2 |
| Offers without a group | full-time offers that fit no group |

**Step 1 is good if:**

| No. | Check | Target |
|---|---|---|
| A | The offers counted again are the offers in the group file | the same entry numbers, 19,872 and 14,902 |
| B | No offer is counted twice | 0 double entry numbers; 0 times the same university, title and degree |
| C | The groups agree in both files | 824 in both, the same size for each group, each full-time offer in at most one group |
| D | The files are unchanged since the grouping was made | the same file fingerprints as in `funnel2_step2.json` |

If a check fails, the difference is explained before step 2. Also reported, without a target:

- **Possible hidden doubles:** the same university, level and title after degree words, upper and lower case are removed. They are
  counted and not removed.
- **Split kinds:** how many groups hold full-time offers whose title without degree words is exactly "Informatik" or "Computer Science".

**Examples:** an AI reader judged 273 groups by their titles (`docs/funnel_type_coherence.csv`). Shown are the three largest good
groups and the three largest mixed groups, each with the five titles closest to its centre and the two farthest away. Added are the
three largest groups of the split check, because they matter for EMI.
