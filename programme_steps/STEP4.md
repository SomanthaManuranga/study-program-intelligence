# Step 4: what does EMI already teach?

Rule: [RULES.md](RULES.md), section 12, written before the reading, and section 13 for the check by a person. Code: `python -m programme_steps.step4_handbooks`,
`python -m programme_steps.step4 sheets`, `python -m programme_steps.step4_result before`, then the check, then `python -m programme_steps.step4_result`.
Files: [the 20 programmes](results/step4_programmes.csv), [all 906 courses](results/step4_courses.csv), [answers of the new readers](results/step4_answers.csv),
[answers of Soma](results/step4_person_check.csv), [what if](results/step4_what_if.csv), [summary and checks](results/step4_result.json). The result before the check is in
[step4_before_check](results/step4_before_check/).

**Result: 10 of the 20 programmes keep all three rules ("yes") and 10 break a rule ("no").** This is not a ranking. The 10 programmes with "yes" go on to step 5.

Before the check by a person it was 8 yes, 6 open and 6 no. Soma checked 39 courses. All 6 open programmes got an answer: 2 yes and 4 no. The other 14 did not change.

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
- The limit is 40 %. One reading is above it and one is below. So the answer was **open**, and one single course decided: Data and Web Mining.
- **Soma's answer:** EMI teaches only about 56 % of this course, less than two thirds. So it is not "taught today". The programme has 28.6 % and is a **no**.

## The 20 programmes

The answers of Soma replace both readings of the 39 checked courses. "All mixes" is the lowest and the highest value if the two readings of the other courses are mixed in
every possible way. Two numbers under "reading 1" or "reading 2" mean two handbooks.
A star means that the number of students rests on thin data (step 3). The number of Film BA is not usable as it is.

### Yes: the three rules hold with every mix

| Programme | Students new to OTH | Taught today %: reading 1 | reading 2 | all mixes | Credits for a new professor |
|---|---|---|---|---|---|
| Film BA * | 50.5 | 55.2 | 68.0 | 55.2 to 68.0 | 0 |
| Online-Medien BA * | 34.6 | 59.9 | 50.6 | 47.8 to 62.7 | 15 |
| Medienmanagement BA | 30.0 | 54.5 | 54.5 | 51.5 to 57.6 | 40 |
| Digital Engineering MA * | 28.8 | 44.6 | 46.7 | 44.6 to 46.7 | 0 |
| IT-Sicherheit BA | 26.9 | 57.6 to 79.9 | 66.7 to 79.9 | 57.6 to 79.9 | 5 |
| Elektrische Energiesysteme BA | 25.4 | 49.8 | 46.8 | 46.8 to 49.8 | 30 to 45 |
| Systems Engineering BA * | 23.6 | 42.2 | 54.3 | 41.2 to 55.4 | 5 |
| Embedded Systems BA * | 23.5 | 62.4 to 78.1 | 67.9 to 78.1 | 58.8 to 78.1 | 0 |
| Visual Computing MA * | 22.4 | 56.7 | 53.3 | 48.3 to 61.7 | 0 |
| Medien und Kommunikation BA | 21.7 | 42.4 to 46.7 | 47.7 to 64.0 | 40.9 to 64.0 | 5 to 36 |

Close to a limit:

- **IT-Sicherheit BA** has 79.92 % in the handbook of Mannheim. The limit is 80 %. The distance is about a tenth of one credit. In the handbook of Deggendorf it has 57.6 to 66.7 %.
- **Elektrische Energiesysteme BA** needs up to 45.0 credits of a new professor, which is exactly the limit.
- **Systems Engineering BA** and **Medien und Kommunikation BA** can go down to about 41 %.

### No: one rule is broken with every mix

| Programme | Students new to OTH | Taught today %: reading 1 | reading 2 | all mixes | Credits for a new professor | Broken rule |
|---|---|---|---|---|---|---|
| Business Analytics & Data Science BA * | 56.7 | 42.4 | 42.4 | 42.4 | 50 to 55 | more than one new professor |
| Digital Engineering BA * | 48.4 | 61.6 to 75.8 | 69.4 to 72.7 | 55.6 to 78.8 | 15 to 20 | laboratory missing |
| Game Design BA * | 36.7 | 25.3 | 30.6 | 25.3 to 30.6 | 0 to 5 | less than 40 % taught |
| Quantum Engineering MA * | 35.3 | 10.2 | 15.2 | 10.2 to 15.2 | 0 | less than 40 % taught |
| Elektromobilität und autonomes Fahren BA | 25.7 | 82.4 | 82.4 | 82.4 | 5 | more than 80 % taught |
| Technische Informatik BA | 24.5 | 80.4 to 85.8 | 80.1 to 85.8 | 80.1 to 85.8 | 0 | more than 80 % taught |
| Elektromobilität BA | 24.4 | 66.7 | 67.3 | 63.6 to 70.3 | 0 to 4 | laboratory missing |
| Business Analytics & AI MA * | 23.1 | 28.6 | 28.6 | 28.6 | 17 | less than 40 % taught |
| Medizinische Informatik BA | 23.1 | 67.3 | 69.1 | 67.3 to 69.1 | 29 | laboratory missing |
| Games Engineering BA | 21.6 | 58.6 | 81.8 | 58.6 to 81.8 | 0 | laboratory missing |

**Two are too close to what EMI already has** (more than 80 %): Technische Informatik BA and Elektromobilität und autonomes Fahren BA. EMI could teach them. But they would be
mostly a new name for courses that exist.

**Four of the ten fail because of one single course that needs a laboratory:**

| Programme | Course | What is missing |
|---|---|---|
| Digital Engineering BA | Werkstoffkunde, 5 credits (Ostfalia; the second handbook, Esslingen, has no such course) | materials laboratory |
| Elektromobilität BA | Grundlagen der Elektrochemie, 7 credits (Ingolstadt) | chemistry laboratory |
| Medizinische Informatik BA | Medizinisches Praktikum, 5 credits (Regensburg) | a clinic |
| Games Engineering BA | Character Animation, 5 credits (Kempten) | optical motion capture |

If EMI may use the materials laboratory of mechanical engineering, Digital Engineering BA is a "yes". This is a question for the faculty, not for the data.

## What changed against the earlier comparison

16 of the 20 programmes were compared before. Of the 10 that passed, 7 are "yes" and 3 are "no" now: Technische Informatik BA, Elektromobilität und autonomes Fahren BA and
Business Analytics & AI MA. The 6 that failed are still "no". The four programmes that were never compared: Online-Medien BA, Medienmanagement BA and Elektrische
Energiesysteme BA are "yes", Elektromobilität BA is "no".

The two readings give the same result for 797 of 906 courses (88.0 %). Where they differ (109 courses), the new reading is better for EMI in 78 and worse in 31. One reason: the
new readers saw the contents of EMI's courses first. The earlier list often showed only the learning goals.

## What if an assumption is different?

Information only, one change at a time.

| Assumption | yes | open | no |
|---|---|---|---|
| the rule | 10 | 0 | 10 |
| taught today: 30 to 80 % | 10 | 1 | 9 |
| taught today: 50 to 80 % | 4 | 3 | 13 |
| taught today: 40 to 70 % | 8 | 0 | 12 |
| taught today: 40 to 90 % | 12 | 0 | 8 |
| new professors: none | 4 | 0 | 16 |
| new professors: half a professor | 7 | 1 | 12 |
| new professors: two | 11 | 0 | 9 |
| a missing laboratory is allowed | 13 | 1 | 6 |
| an existing lecturer only if EMI has a course with this topic | 7 | 0 | 13 |
| all electives in the same proportion | 5 | 2 | 13 |
| EMI's courses must have as many credits | 7 | 5 | 8 |

- **The laboratory rule has the biggest effect:** without it, Digital Engineering BA, Elektromobilität BA and Medizinische Informatik BA are "yes".
- **With at most 90 % instead of 80 %**, Technische Informatik BA and Elektromobilität und autonomes Fahren BA are "yes".
- **Without any new professor**, only Film BA, Digital Engineering MA, Embedded Systems BA and Visual Computing MA are left as "yes".
- **If an existing lecturer may only teach topics that EMI already has**, IT-Sicherheit BA is a "no".

## Checks

| No. | Check | Target | Result |
|---|---|---|---|
| A | The new code gives the earlier numbers of the 16 programmes | at most 0.05 | 0.0005, passed |
| B | Every course has one answer, and every EMI course that is named is in the timetables | no error | 0 errors in 1,064 answers, passed |
| C | The new handbooks add up, at least 80 % described | all | 210 credits each, 94 to 100 %, passed |
| D | The two readings agree | at least 80 % | 88.0 %, passed |
| E | Names of universities in the readers' sheets | 0 | 0, passed |
| F | Calculated again with separate, simple code | at most 0.05 | all 20 programmes, no difference, passed |

**One fault was found after the first calculation and repaired** (RULES.md, end of section 12). The rule says "every mix", but the code tried only two mixes. Then all 3,286 were
tried. One answer changed: IT-Sicherheit BA from "yes" to "open".

Five of the nine new readers ended before their own last look at their answers. All their answers were already saved, and check B covers them.

## How sure are we?

- **A person has checked 39 of 906 courses.** They decide the programmes that were open. The other 867 courses rest on two readings of the same kind of AI.
- **Soma had help of an AI for the check, and it was not blind** (see below).
- **Most programmes rest on one handbook** (15 of 20). Another university can have other courses. This matters most where one course decides.
- **Only two semesters of timetables** are known. A course that EMI teaches every second year can be missing.
- **40 and 80 % are the supervisor's rule of thumb.** IT-Sicherheit BA has 79.9 % in one handbook and is a "yes". Technische Informatik BA has 80.1 to 80.4 % in one
  handbook, but 85.8 % in the other, and is a "no". The limit was not changed after the result was seen.
- **Elektrische Energiesysteme BA is a mixed kind.** Only about 30 % of the titles in its group belong to it (step 2).
- **The readers saw at most 1,000 letters of every EMI course.** For EMI's course Physik this cut off everything after mechanics, so some answers about heat and waves rest on the title.
  Soma saw the full texts.
- In Stuttgart, Würzburg and Aschaffenburg, students choose a track or a minimum of projects. We use all electives together.

## Check by a person

The rule is in RULES.md, section 13. It was written before the page for the check was built. The check came before step 5, because nobody knows the ranking yet.

| Part | Courses | Why | Soma's answers |
|---|---|---|---|
| 1 | 25 | they decided the 6 open programmes | 20 times the same as reading 2, 5 times the same as reading 1 |
| 2 | 4 | one missing laboratory alone makes the programme a "no" | all four laboratories are missing |
| 3 | 10 | drawn by chance from the courses where both AI readings agree | 10 of 10 the same as the AI readings (target: at least 8), passed |

**How firm are the six new answers?**

| Programme | Answer | What would turn it |
|---|---|---|
| IT-Sicherheit BA | yes | one answer: "Cyber Security Consulting" or "Suchmaschinenoptimierung und Social Media Marketing" needs a new professor. Then it has 80.04 % |
| Embedded Systems BA | yes | one answer: "Technologie Seminar Embedded Systems" or "Sensorik und Aktorik" counts as taught today. Then it has 81.2 % |
| Elektromobilität und autonomes Fahren BA | no | one answer: one of five checked courses (5 to 10 credits) is not taught today. Then it has at most 79.4 % |
| Business Analytics & AI MA | no | one answer: "Data and Web Mining" counts as taught today. Then it has 42.9 % |
| Game Design BA | no | two answers: both big projects count as taught today |
| Technische Informatik BA | no | three answers |

**To be said openly:**

- The notes in Soma's file were written with the help of an AI. Soma confirmed that every answer was checked by Soma and compared with a second AI model. So the 10 of 10 is weaker
  than it looks: the answers are not fully independent of an AI.
- Before this confirmation, Soma knew what the answers would change. No answer was changed after that.
- Poovallal has not answered.
