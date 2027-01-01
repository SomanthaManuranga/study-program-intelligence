# Step 6: which programme is first?

Rule: [RULES.md](RULES.md), section 16, saved in Git before the ranking was calculated (commits `473a35e` and `2331432`). Code: `python -m programme_steps.step6`. Files: [all five tables](results/step6_ranking.csv), [summary](results/step6.json).

**Result: Embedded Systems BA is the leading option, not a clear winner. It is too close to call against Visual Computing MA (0.07 points).** It is first with 30/70, 40/60 and 50/50. If the students count 58 % or more, Online-Medien BA is first.

## Places in the five tables (students/jobs)

| Programme | Students new to OTH | Job growth | 30/70 | 40/60 | **50/50** | 60/40 | 70/30 |
|---|---|---|---|---|---|---|---|
| Embedded Systems BA * | 23.5 | +8.6 % | 1 | 1 | **1** | 2 | 2 |
| Visual Computing MA * | 22.4 | +8.3 % | 2 | 2 | **2** | 3 | 3 |
| Online-Medien BA * | 34.6 | +2.9 % | 4 | 3 | **3** | 1 | 1 |
| IT-Sicherheit BA | 26.9 | +4.2 % | 3 | 4 | **4** | 4 | 4 |
| Digital Engineering MA * | 28.8 | +2.2 % | 5 | 5 | **5** | 5 | 5 |
| Medienmanagement BA | 30.0 | −1.1 % | 7 | 7 | **6** | 6 | 6 |
| Medien und Kommunikation BA | 21.7 | +1.1 % | 6 | 6 | **7** | 7 | 7 |
| Systems Engineering BA * | 23.6 | −1.4 % | 8 | 8 | **8** | 8 | 8 |
| Elektrische Energiesysteme BA | 25.4 | −3.1 % | 9 | 9 | **9** | 9 | 9 |
| Film BA * | 50.5 | −0.8 % | – | – | – | – | – |

\* thin student data: the number of students is less safe (step 3). Six of the ten programmes have it, also the first three.

## What the result means

- **Embedded Systems BA** is first because of its jobs (+8.6 %, the best of the ten). Its number of students is rather low: 23.5, just above the limit of 20. No new professor and no new laboratory is needed (step 4).
- **Visual Computing MA** is nearly the same: 22.4 students, +8.3 %, no new professor.
- **Online-Medien BA** brings more students (34.6), its jobs grow less (+2.9 %), and it needs 15 credits from a new professor (the limit is 45).
- **IT-Sicherheit BA is the best programme with safer student data**, place 4. It is never first, but always third or fourth.

## The five tables

Score = weight x student points + weight x job points. Points: 1 is the lowest and 5 the highest of all 62 programmes of step 3.

### Students 30 %, jobs 70 %

| Place | Programme | Student points | Job points | Score |
|---|---|---|---|---|
| 1 | Embedded Systems BA * | 2.50 | 3.63 | **3.29** |
| 2 | Visual Computing MA * | 2.41 | 3.57 | **3.22** |
| 3 | IT-Sicherheit BA | 2.76 | 2.72 | **2.73** |
| 4 | Online-Medien BA * | 3.34 | 2.46 | **2.73** |
| no place | Film BA * | 4.53 | 1.70 | **2.55** |
| 5 | Digital Engineering MA * | 2.90 | 2.33 | **2.50** |
| 6 | Medien und Kommunikation BA | 2.37 | 2.10 | **2.18** |
| 7 | Medienmanagement BA | 2.99 | 1.65 | **2.05** |
| 8 | Systems Engineering BA * | 2.51 | 1.59 | **1.87** |
| 9 | Elektrische Energiesysteme BA | 2.65 | 1.25 | **1.67** |

### Students 40 %, jobs 60 %

| Place | Programme | Student points | Job points | Score |
|---|---|---|---|---|
| 1 | Embedded Systems BA * | 2.50 | 3.63 | **3.18** |
| 2 | Visual Computing MA * | 2.41 | 3.57 | **3.11** |
| no place | Film BA * | 4.53 | 1.70 | **2.83** |
| 3 | Online-Medien BA * | 3.34 | 2.46 | **2.81** |
| 4 | IT-Sicherheit BA | 2.76 | 2.72 | **2.74** |
| 5 | Digital Engineering MA * | 2.90 | 2.33 | **2.55** |
| 6 | Medien und Kommunikation BA | 2.37 | 2.10 | **2.21** |
| 7 | Medienmanagement BA | 2.99 | 1.65 | **2.18** |
| 8 | Systems Engineering BA * | 2.51 | 1.59 | **1.96** |
| 9 | Elektrische Energiesysteme BA | 2.65 | 1.25 | **1.81** |

### Students 50 %, jobs 50 % (main table)

| Place | Programme | Student points | Job points | Score |
|---|---|---|---|---|
| no place | Film BA * | 4.53 | 1.70 | **3.12** |
| 1 | Embedded Systems BA * | 2.50 | 3.63 | **3.06** |
| 2 | Visual Computing MA * | 2.41 | 3.57 | **2.99** |
| 3 | Online-Medien BA * | 3.34 | 2.46 | **2.90** |
| 4 | IT-Sicherheit BA | 2.76 | 2.72 | **2.74** |
| 5 | Digital Engineering MA * | 2.90 | 2.33 | **2.61** |
| 6 | Medienmanagement BA | 2.99 | 1.65 | **2.32** |
| 7 | Medien und Kommunikation BA | 2.37 | 2.10 | **2.24** |
| 8 | Systems Engineering BA * | 2.51 | 1.59 | **2.05** |
| 9 | Elektrische Energiesysteme BA | 2.65 | 1.25 | **1.95** |

### Students 60 %, jobs 40 %

| Place | Programme | Student points | Job points | Score |
|---|---|---|---|---|
| no place | Film BA * | 4.53 | 1.70 | **3.40** |
| 1 | Online-Medien BA * | 3.34 | 2.46 | **2.99** |
| 2 | Embedded Systems BA * | 2.50 | 3.63 | **2.95** |
| 3 | Visual Computing MA * | 2.41 | 3.57 | **2.88** |
| 4 | IT-Sicherheit BA | 2.76 | 2.72 | **2.74** |
| 5 | Digital Engineering MA * | 2.90 | 2.33 | **2.67** |
| 6 | Medienmanagement BA | 2.99 | 1.65 | **2.45** |
| 7 | Medien und Kommunikation BA | 2.37 | 2.10 | **2.26** |
| 8 | Systems Engineering BA * | 2.51 | 1.59 | **2.14** |
| 9 | Elektrische Energiesysteme BA | 2.65 | 1.25 | **2.09** |

### Students 70 %, jobs 30 %

| Place | Programme | Student points | Job points | Score |
|---|---|---|---|---|
| no place | Film BA * | 4.53 | 1.70 | **3.68** |
| 1 | Online-Medien BA * | 3.34 | 2.46 | **3.08** |
| 2 | Embedded Systems BA * | 2.50 | 3.63 | **2.84** |
| 3 | Visual Computing MA * | 2.41 | 3.57 | **2.76** |
| 4 | IT-Sicherheit BA | 2.76 | 2.72 | **2.75** |
| 5 | Digital Engineering MA * | 2.90 | 2.33 | **2.73** |
| 6 | Medienmanagement BA | 2.99 | 1.65 | **2.59** |
| 7 | Medien und Kommunikation BA | 2.37 | 2.10 | **2.29** |
| 8 | Systems Engineering BA * | 2.51 | 1.59 | **2.23** |
| 9 | Elektrische Energiesysteme BA | 2.65 | 1.25 | **2.23** |

## What we must say openly

1. **Film BA has no place, and this decides the first place.** With its number of 50.5 students it would be first with 50/50, 60/40 and 70/30. The number is not usable: it rests on 1.4 Bavarian programmes, and its main subject has only OTH's own Digital Design. Counted as a whole programme, the
   number is 40.1, and Film BA would be fifth in the main table and first only with 70/30. With the data of all of Germany it is 16.1, below the limit of 20.
2. **Correction:** in the plan for this step I said that Film BA would have about 18 students if Digital Design is counted as a whole programme. This was wrong, the right number is 40.1. It was corrected before the ranking was calculated. Soma then saw the right number and the ranking, and decided that
   Film BA stays without a place.
3. **The check of the links changed the word.** With the links before the check, Embedded Systems BA would be first in all five tables, a "clear winner". Now it is a "leading option", because Online-Medien BA got more job points.
4. **The number of students of Embedded Systems BA is not safe.** There is no similar programme in Bavaria to compare with. In 4 of the 16 tests of step 3, where one assumption is changed, it falls below 20 (the lowest is 13.5). Visual Computing MA also falls in 4 of 16,
   Online-Medien BA in none, IT-Sicherheit BA in one.
5. **About half of the students of Embedded Systems BA would come to OTH anyway** (50 %, for example to Elektro- und Informationstechnik). They are already taken out of the 23.5.
6. **Not blind.** All numbers were known before the rule of step 6 was written.
7. **The links from programme to jobs** were filled by an AI and then confirmed by Soma, see [STEP5.md](STEP5.md).

## Checks

| Check | Result |
|---|---|
| All 50 scores calculated a second time from the raw numbers, without the functions of the steps 5 and 6 | the same |
| Rule and code saved before the calculation | yes; one line of the code had an error and was repaired after it, the rule did not change |
| Automatic tests | passed |
