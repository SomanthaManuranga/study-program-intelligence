# Step 4: what does EMI already teach?

Rule: [RULES.md](RULES.md), section 12, written before the reading. Code: `python -m programme_steps.step4_handbooks`, `python -m programme_steps.step4 sheets`, then `python -m programme_steps.step4_result`.
Files: [the 20 programmes](results/step4_programmes.csv), [all 906 courses](results/step4_courses.csv), [answers of the new readers](results/step4_answers.csv),
[courses to decide](results/step4_to_decide.csv), [what if](results/step4_what_if.csv), [summary and checks](results/step4_result.json).

**Result: 8 of the 20 programmes keep all three rules ("yes"), 6 depend on single courses ("open"), 6 break a rule ("no").** This is not a ranking. 14 programmes
go on to step 5.

## The question

Could EMI really teach this programme with what it has? Three rules, the same for every programme:

1. EMI already teaches **40 to 80 %** of it. Less is too much new work. More is only a new name for an old programme.
2. At most **45 credits a year** need a new professor. This is one professorship.
3. **No laboratory** is missing.

"Already teaches" means: the course is in EMI's timetable of summer 2026 or winter 2026/27.

## How one programme is judged

For every programme we took the official module handbook of a real programme at another German university. Then two AI readers looked at every course
and compared it with EMI's courses. They worked apart from each other, and the new readers saw no name of a programme, no university and no earlier answer.

**Example: Business Analytics & AI MA**, handbook of Hochschule Albstadt-Sigmaringen, 7 courses with 6 credits each:

| Course | Reading 1 | Reading 2 |
|---|---|---|
| Large-Scale Data Analysis and Parallelization | taught today | taught today |
| Advanced Statistics | taught today | taught today |
| **Data and Web Mining** | **taught today** | **not taught, an existing lecturer could teach it** |
| Security Analytics | an existing lecturer could teach it | the same |
| Open Source Intelligence | an existing lecturer could teach it | the same |
| Business Process Management and Data Compliance | needs a new professor | the same |
| Strategic IT Management | needs a new professor | the same |

- **Taught today:** reading 1 has 3 of 7 courses, 18 / 42 credits = **42.9 %**. Reading 2 has 2 of 7, 12 / 42 = **28.6 %**.
- **New professor:** 2 of 7 courses, 12 / 42. An OTH master has about 60 credits without the thesis, so 12 / 42 x 60 = **17.1 credits**. The limit is 45.
- **Laboratory:** nothing is missing.
- The limit is 40 %. One reading is above it and one is below. So the answer is **open**, and one single course decides: Data and Web Mining.

## The 20 programmes

"All mixes" is the lowest and the highest value if the two readings are mixed in every possible way. Two numbers under "reading 1" or "reading 2" mean two handbooks.
A star means that the number of students rests on thin data (step 3). The number of Film BA is not usable as it is.

### Yes: the three rules hold with every mix

| Programme | Students new to OTH | Taught today %: reading 1 | reading 2 | all mixes | Credits for a new professor |
|---|---|---|---|---|---|
| Film BA * | 50.5 | 55.2 | 68.0 | 55.2 to 68.0 | 0 |
| Online-Medien BA * | 34.6 | 59.9 | 50.6 | 47.8 to 62.7 | 15 |
| Medienmanagement BA | 30.0 | 54.5 | 54.5 | 51.5 to 57.6 | 40 |
| Digital Engineering MA * | 28.8 | 44.6 | 46.7 | 44.6 to 46.7 | 0 |
| Elektrische Energiesysteme BA | 25.4 | 49.8 | 46.8 | 46.8 to 49.8 | 30 to 45 |
| Systems Engineering BA * | 23.6 | 42.2 | 54.3 | 41.2 to 55.4 | 5 |
| Visual Computing MA * | 22.4 | 56.7 | 53.3 | 48.3 to 61.7 | 0 |
| Medien und Kommunikation BA | 21.7 | 42.4 to 46.7 | 47.7 to 64.0 | 40.9 to 64.0 | 5 to 36 |

Close to a limit: **Elektrische Energiesysteme BA** needs up to 45.0 credits of a new professor, which is exactly the limit. **Systems Engineering BA** and **Medien und
Kommunikation BA** can go down to about 41 %.

### Open: it depends on courses where the two readings differ

| Programme | Students new to OTH | Taught today %: reading 1 | reading 2 | all mixes | Credits for a new professor |
|---|---|---|---|---|---|
| Game Design BA * | 36.7 | 25.3 | 48.8 | 25.3 to 48.8 | 0 to 5 |
| IT-Sicherheit BA | 26.9 | 57.6 to 61.1 | 66.7 to 79.9 | 57.6 to 80.2 | 5 |
| Elektromobilität und autonomes Fahren BA | 25.7 | 69.1 | 87.9 | 66.1 to 90.9 | 5 |
| Technische Informatik BA | 24.5 | 75.8 to 79.7 | 81.6 to 85.8 | 75.5 to 85.8 | 0 |
| Embedded Systems BA * | 23.5 | 62.4 to 78.1 | 67.9 to 81.2 | 58.8 to 84.4 | 0 |
| Business Analytics & AI MA * | 23.1 | 42.9 | 28.6 | 28.6 to 42.9 | 17 |

What decides them:

| Programme | The answer is "yes" if |
|---|---|
| Game Design BA | both big projects (Projekt A and Projekt B, 15 credits each) count as taught today |
| IT-Sicherheit BA | at least one of six courses does not count as taught today. Only 3 of 256 mixes break the rule, with at most 80.2 % |
| Elektromobilität und autonomes Fahren BA | at most 22 of 41 credits in six courses count as taught today |
| Technische Informatik BA | neither "Digitaltechnik 2" nor "Sensoren und Aktoren" counts as taught today, and not both "Grundlagen der Informatik" and one of two AI courses |
| Embedded Systems BA | at most one of three courses counts as taught today |
| Business Analytics & AI MA | "Data and Web Mining" counts as taught today |

In four of the six, the question is not if EMI can teach the programme. The question is if it is **too close** to what EMI already has (more than 80 %).

### No: one rule is broken with every mix

| Programme | Students new to OTH | Taught today %: reading 1 | reading 2 | all mixes | Credits for a new professor | Broken rule |
|---|---|---|---|---|---|---|
| Business Analytics & Data Science BA * | 56.7 | 42.4 | 42.4 | 42.4 | 50 to 55 | more than one new professor |
| Digital Engineering BA * | 48.4 | 61.6 to 75.8 | 69.4 to 72.7 | 55.6 to 78.8 | 15 to 20 | laboratory missing |
| Quantum Engineering MA * | 35.3 | 10.2 | 15.2 | 10.2 to 15.2 | 0 | less than 40 % taught |
| Elektromobilität BA | 24.4 | 66.7 | 67.3 | 63.6 to 70.3 | 0 to 4 | laboratory missing |
| Medizinische Informatik BA | 23.1 | 67.3 | 69.1 | 67.3 to 69.1 | 29 | laboratory missing |
| Games Engineering BA | 21.6 | 58.6 | 81.8 | 58.6 to 81.8 | 0 | laboratory missing |

**Four of the six fail because of one single course that needs a laboratory:**

| Programme | Course | What is missing |
|---|---|---|
| Digital Engineering BA | Werkstoffkunde, 5 credits (Ostfalia; the second handbook, Esslingen, has no such course) | materials laboratory |
| Elektromobilität BA | Grundlagen der Elektrochemie, 7 credits (Ingolstadt) | chemistry laboratory |
| Medizinische Informatik BA | Medizinisches Praktikum, 5 credits (Regensburg) | a clinic |
| Games Engineering BA | Character Animation, 5 credits (Kempten) | optical motion capture |

If EMI may use the materials laboratory of mechanical engineering, Digital Engineering BA is a "yes". This is a question for the faculty, not for the data.

## What changed against the earlier comparison

16 of the 20 programmes were compared before. Of the 10 that passed, 5 are "yes" and 5 are "open" now. Of the 6 that failed, 5 are still "no", and Game Design BA is
"open". The four programmes that were never compared: Online-Medien BA, Medienmanagement BA and Elektrische Energiesysteme BA are "yes", Elektromobilität BA is "no".

The two readings give the same result for 797 of 906 courses (88.0 %). Where they differ (109 courses), the new reading is better for EMI in 78 and worse in 31. One reason: the
new readers saw the contents of EMI's courses first. The earlier list often showed only the learning goals.

## What if an assumption is different?

Information only, one change at a time.

| Assumption | yes | open | no |
|---|---|---|---|
| the rule | 8 | 6 | 6 |
| taught today: 30 to 80 % | 8 | 6 | 6 |
| taught today: 50 to 80 % | 2 | 7 | 11 |
| taught today: 40 to 70 % | 8 | 4 | 8 |
| taught today: 40 to 90 % | 11 | 3 | 6 |
| new professors: none | 3 | 3 | 14 |
| new professors: half a professor | 5 | 7 | 8 |
| new professors: two | 9 | 6 | 5 |
| a missing laboratory is allowed | 11 | 7 | 2 |
| an existing lecturer only if EMI has a course with this topic | 6 | 5 | 9 |
| all electives in the same proportion | 5 | 6 | 9 |
| EMI's courses must have as many credits | 6 | 8 | 6 |

- **The laboratory rule has the biggest effect:** without it, Digital Engineering BA, Elektromobilität BA and Medizinische Informatik BA are "yes".
- **With at most 90 % instead of 80 %**, IT-Sicherheit BA, Technische Informatik BA and Embedded Systems BA are "yes".
- **Without any new professor**, only Film BA, Digital Engineering MA and Visual Computing MA are left as "yes".

## Checks

| No. | Check | Target | Result |
|---|---|---|---|
| A | The new code gives the earlier numbers of the 16 programmes | at most 0.05 | 0.0005, passed |
| B | Every course has one answer, and every EMI course that is named is in the timetables | no error | 0 errors in 1,064 answers, passed |
| C | The new handbooks add up, at least 80 % described | all | 210 credits each, 94 to 100 %, passed |
| D | The two readings agree | at least 80 % | 88.0 %, passed |
| E | Names of universities in the readers' sheets | 0 | 0, passed |
| F | Calculated again with separate, simple code | at most 0.05 | all 20 programmes, no difference, passed |

**One fault was found after the first calculation and repaired** (RULES.md, end of section 12). The rule says "every mix", but the code tried only two mixes. Now all 3,286 are
tried. One answer changed: IT-Sicherheit BA from "yes" to "open".

Five of the nine new readers ended before their own last look at their answers. All their answers were already saved, and check B covers them.

## How sure are we?

- **No person has checked a course.** Both readings are made by the same kind of AI. They can make the same mistake.
- **Most programmes rest on one handbook** (15 of 20). Another university can have other courses. This matters most where one course decides.
- **Only two semesters of timetables** are known. A course that EMI teaches every second year can be missing.
- **40 and 80 % are the supervisor's rule of thumb.** Technische Informatik BA has at most 79.7 % in one reading and at least 81.6 % in the other. There the limit decides, not a real difference.
- **Elektrische Energiesysteme BA is a mixed kind.** Only about 30 % of the titles in its group belong to it (step 2).
- **The readers saw at most 1,000 letters of every EMI course.** For EMI's course Physik this cut off everything after mechanics, so some answers about heat and waves rest on the title.
  Soma and Poovallal get the full texts.
- In Stuttgart, Würzburg and Aschaffenburg, students choose a track or a minimum of projects. We use all electives together.

## Check by a person (runs now, before step 5)

Soma wanted the check before step 5. This is the better order: nobody knows the ranking yet, so it cannot influence an answer. The rule is in RULES.md, section 13. It was written
before the page was built. 39 courses are on the list ([step4_check_courses.csv](results/step4_check_courses.csv)):

| part | courses | why |
|---|---|---|
| 1 | 25 | they decide the 6 open programmes |
| 2 | 4 | one missing laboratory alone makes the programme a "no" |
| 3 | 10 | drawn by chance from the courses where both AI readings agree. Person and AI must agree on at least 8 |

The page `data/interim/programme_steps_reading/check/check.html` shows the topics of every course next to the closest lines of EMI's courses. It stays on our computers, because it has
texts of other universities. An AI wrote the short English lists. For 13 courses they use the full text of the handbook, which the two AI readings had seen only in part.
The page does not show the AI answers or what an answer changes. After the check, step 4 is calculated once more. Until then the results above do not change.
