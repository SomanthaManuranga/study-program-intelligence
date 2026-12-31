# Step 3: how many students would come today?

Rule: [RULES.md](RULES.md), section 8, committed before the run. Code: `python -m programme_steps.step3`. Files:
[results/step3.json](results/step3.json), [results/step3_kinds.csv](results/step3_kinds.csv), list and marks:
[step3_list.csv](step3_list.csv).

**Result: 31 of the 62 kinds bring at least 20 students new to OTH (21 bachelor, 10 master). 31 leave.** This is not a ranking: modules
and jobs have not been looked at.

**Four of the 31 stay with a warning:** Informatik BA, Data Science BA, Computational Engineering BA and Smart Systems BA. They fall below 20 when all
related OTH programmes count (see the extra test below).

## How one number is made: Informatik BA

| Part | Number | Where it comes from |
|---|---|---|
| German beginners per Bavarian programme | 30.8 | 2,257 German beginners of Informatik in Bavaria, spread over about 74 bachelor programmes |
| x place factor | 0.71 | fewer people live near, and other universities with Informatik are near |
| + international beginners per programme | 6.6 | 8,937 in Germany, spread over about 820 programmes, times 0.61 for the campus Amberg |
| - would come from the closest OTH programme | 17 % | by the distance model |
| = **new to OTH today** | **23.6** | 18.1 German and 5.5 international |

Calculated by hand from the official files, the number is 23.5. The small gap comes from a few programmes with a second subject.

## The 31 kinds that stay

| Kind | German | International | New to OTH | Size | Flags |
|---|---|---|---|---|---|
| Business Analytics & Data Science BA | 54.8 | 2.5 | **57.3** | clearly above | thin data |
| Film BA | 51.0 | 1.5 | **52.4** | clearly above | thin data, mixed, close to OTH |
| Digital Engineering BA | 45.5 | 4.5 | **50.0** | clearly above | thin data |
| Quantum Engineering MA | 36.7 | 4.0 | **40.7** | clearly above | thin data |
| Online-Medien BA | 37.9 | 2.1 | **40.0** | clearly above | thin data |
| Game Design BA | 36.7 | 1.7 | **38.4** | clearly above | thin data, mixed |
| Kommunikationsdesign MA | 30.3 | 5.0 | **35.3** | clearly above | thin data |
| Game Design MA | 33.6 | 1.3 | **35.0** | clearly above | mixed |
| Digital Engineering MA | 27.4 | 4.7 | **32.1** | clearly above | thin data, close to OTH |
| IT-Sicherheit BA | 26.2 | 5.6 | **31.8** | clearly above |  |
| Medienmanagement BA | 29.3 | 2.4 | **31.7** | clearly above |  |
| Elektromobilität und autonomes Fahren BA | 25.7 | 4.6 | **30.3** | clearly above |  |
| Games Engineering BA | 25.7 | 4.4 | **30.1** | clearly above |  |
| Systems Engineering BA | 25.7 | 4.3 | **30.0** | clearly above | thin data |
| Elektrische Energiesysteme BA | 25.8 | 3.3 | **29.1** | clearly above | mixed |
| Business Analytics & AI MA | 24.1 | 4.6 | **28.7** | clearly above | thin data |
| Embedded Systems BA | 24.2 | 3.7 | **27.9** | clearly above | thin data |
| Technische Informatik BA | 20.4 | 5.8 | **26.2** | clearly above | mixed |
| Smart Systems BA | 22.2 | 3.1 | **25.3** | clearly above | thin data, **warning** |
| Elektromobilität BA | 20.1 | 5.2 | **25.3** | clearly above | mixed |
| Wirtschaftsinformatik MA | 20.8 | 4.3 | **25.1** | clearly above | close to OTH |
| Visual Computing MA | 21.2 | 3.5 | **24.7** | just above | thin data |
| Computational Engineering BA | 18.3 | 5.5 | **23.8** | just above | mixed, **warning** |
| Medienmanagement MA | 21.0 | 2.7 | **23.7** | just above |  |
| Informatik BA | 18.1 | 5.5 | **23.6** | just above | close to OTH, **warning** |
| Medizinische Informatik BA | 19.1 | 4.4 | **23.5** | just above |  |
| Medien und Kommunikation BA | 21.2 | 2.1 | **23.4** | just above |  |
| Data Science BA | 17.4 | 5.6 | **23.0** | just above | close to OTH, **warning** |
| Robotik und Automatisierung BA | 17.4 | 4.9 | **22.3** | just above |  |
| Business Analytics & Data Science MA | 18.5 | 3.1 | **21.6** | just above | thin data |
| Computational Science MA | 15.2 | 5.0 | **20.2** | just above |  |

## The 31 kinds that leave

| Kind | German | International | New to OTH | Size | Flags |
|---|---|---|---|---|---|
| Bioinformatik BA | 15.5 | 4.5 | **19.9** | just below | mixed |
| Mathematics in Data Science MA | 15.6 | 4.2 | **19.8** | just below | mixed |
| Advanced Information Technology MA | 16.0 | 3.8 | **19.7** | just below | thin data |
| Embedded Systems MA | 15.5 | 4.2 | **19.7** | just below | thin data |
| AI Engineering of Autonomous Systems MA | 14.5 | 5.1 | **19.6** | just below | close to OTH |
| Microelectronics MA | 14.0 | 5.5 | **19.5** | just below |  |
| Umweltinformatik BA | 15.5 | 3.4 | **18.9** | just below | thin data |
| Electrical Systems Engineering MA | 13.7 | 5.2 | **18.9** | just below |  |
| Systems Engineering MA | 14.7 | 3.9 | **18.6** | just below | thin data |
| IT-Sicherheit MA | 13.2 | 5.0 | **18.2** | just below |  |
| Elektromobilität MA | 12.4 | 5.2 | **17.7** | just below |  |
| Robotik und Automatisierung MA | 12.3 | 4.4 | **16.7** | just below | mixed, close to OTH |
| Umweltinformatik MA | 13.1 | 3.6 | **16.7** | just below | thin data, mixed |
| Mechatronische Systeme MA | 12.2 | 4.3 | **16.4** | just below |  |
| Elektrische Energiesysteme MA | 11.3 | 3.9 | **15.2** | clearly below | thin data, mixed |
| Mechatronik MA | 11.2 | 3.4 | **14.6** | clearly below |  |
| Medizinische Informatik MA | 9.9 | 4.7 | **14.6** | clearly below | mixed |
| Bioinformatik MA | 10.7 | 3.9 | **14.6** | clearly below | thin data |
| Visual Computing BA | 11.5 | 1.7 | **13.2** | clearly below | thin data |
| Informatik MA | 8.9 | 4.1 | **13.0** | clearly below |  |
| Smart Systems MA | 10.3 | 2.6 | **12.9** | clearly below | thin data, mixed |
| Animation and Game MA | 12.2 | 0.6 | **12.8** | clearly below | thin data |
| Computational Engineering MA | 8.9 | 3.9 | **12.7** | clearly below | mixed |
| Dezentrale Energiesysteme MA | 11.3 | 0.8 | **12.1** | clearly below | thin data |
| Technische Informatik MA | 8.2 | 3.8 | **12.0** | clearly below | close to OTH |
| Elektrotechnik MA | 7.6 | 3.7 | **11.3** | clearly below | close to OTH |
| Film MA | 9.0 | 1.5 | **10.5** | clearly below | thin data |
| Geoinformatik MA | 7.9 | 1.7 | **9.7** | clearly below |  |
| Medieninformatik MA | 5.7 | 2.8 | **8.6** | clearly below | close to OTH |
| User Experience Design BA | 5.7 | 1.8 | **7.5** | clearly below | thin data, close to OTH |
| Communication and Information Technology MA | 1.2 | 2.1 | **3.3** | clearly below | thin data |

Six kinds miss the limit by half a student or less: Bioinformatik BA, Mathematics in Data Science MA, Advanced Information Technology MA,
Embedded Systems MA, AI Engineering of Autonomous Systems MA and Microelectronics MA. The rule is applied as written, so they leave.
The numbers are not exact enough to say that they are really different from 20.

## Checks

| No. | Check | Result |
|---|---|---|
| A | The 58 unchanged kinds have the numbers of the earlier version | passed, largest difference 0.0005 |
| B | German and international number above 0 | passed, 62 of 62 |
| C | The numbers add up | passed, 31 + 31 |
| D | No OTH programme in a changed kind | passed, 0 |
| E | Realistic size | passed, but high: German 32.5 per bachelor programme against 17.9 at OTH (factor 1.82); international 5.9 against 6.2 (factor 0.95) |

## How sure are we?

- **The German numbers are probably too high.** If they are 1.6 times too high, only 14 of the 31 kinds stay. Informatik BA, Technische
  Informatik BA and Data Science BA would then be below 20; IT-Sicherheit BA would stay.
- **The highest numbers are the least certain.** Eight of the first nine kinds have thin data, and 14 of the 31 have thin data. There are two
  reasons for high numbers. A rare programme has few similar places in Bavaria, so its location counts as very good. And a special programme is
  counted inside a big official subject: Business Analytics & Data Science BA is listed mostly under Betriebswirtschaft, so it already starts with
  52 German beginners per programme. The model does not know if so many people want the special programme.
- **Seven of the 31 are mixed** (step 2). Their number describes a mixture of subjects.
- **Five of the 31 are close to an OTH programme:** Film BA, Digital Engineering MA, Wirtschaftsinformatik MA, Informatik BA, Data Science BA. More
  students than calculated could come from OTH itself.
- **Full-time is not separated** in the official tables. Students and programmes are counted with all study forms.
- For a master, the German number is an assumption (half of the graduates of the subject).

## Extra test: all related OTH programmes

Rule: [RULES.md](RULES.md), section 9, committed before the run. Code: `python -m programme_steps.step3_related`. All numbers:
[results/step3_related.csv](results/step3_related.csv).

Step 3 counts only the closest OTH programme as a source of students who would come to OTH anyway. This test counts all related ones.
The list of step 3 is not changed by it.

| Version | What counts | Kinds with at least 20 |
|---|---|---|
| Step 3 | the closest OTH programme | 31 |
| A (main) | all related OTH programmes, one place per city | 27 |
| B (strictest) | every related OTH programme on its own | 18 |
| C (both sides) | as A, and the related programmes of the other universities too | 31, but not the same ones: 4 fall below 20 and 4 rise above it |

In version A 50 of the 62 kinds keep their number. These 12 change:

| Kind | Step 3 | A | B | C | In version A |
|---|---|---|---|---|---|
| Online-Medien BA | 40.0 | 33.7 | 26.8 | 40.8 | stays |
| IT-Sicherheit BA | 31.8 | 27.4 | 25.0 | 28.1 | stays |
| Elektromobilität und autonomes Fahren BA | 30.3 | 25.9 | 18.8 | 26.1 | stays |
| Games Engineering BA | 30.1 | 21.7 | 13.1 | 26.7 | stays |
| Systems Engineering BA | 30.0 | 23.8 | 12.2 | 28.9 | stays |
| Business Analytics & AI MA | 28.7 | 25.0 | 25.0 | 24.7 | stays |
| Embedded Systems BA | 27.9 | 22.8 | 12.9 | 33.9 | stays |
| Smart Systems BA | 25.3 | 16.9 | 10.6 | 31.5 | **falls below 20** |
| Computational Engineering BA | 23.8 | 18.5 | 16.7 | 20.0 | **falls below 20** |
| Informatik BA | 23.6 | 19.4 | 16.4 | 20.1 | **falls below 20** |
| Data Science BA | 23.0 | 18.2 | 17.1 | 19.1 | **falls below 20** |
| Umweltinformatik BA | 18.9 | 14.5 | 9.3 | 25.0 | was already below |

**Four kinds get the flag "below 20 with all related OTH programmes":** Informatik BA, Data Science BA, Computational Engineering BA and Smart Systems BA.

- **Informatik BA is right at the limit:** 23.6 in step 3, 19.4 in A, 16.4 in B, 20.1 in C.
- Version A is stricter for OTH than for the other universities, because only OTH's related programmes count. Version C treats both sides the
  same.
- "Related" comes from the official subjects in the catalogue. Some programmes are related only on paper: Steuerrecht und Steuerlehre MA counts for
  Business Analytics & AI MA. Data Science BA falls only because Digital Technology and Management in Weiden is listed under Data Science.
- Checks: 3 of 3 passed. With only the closest programme the code gives the numbers of step 3 for all 62 kinds; A is never above step 3 and B never above
  A; the closest programme is always among the related ones.

**Decision (Soma):** the list and the numbers of step 3 stay, and the four kinds carry a warning. Step 6 shows the ranking with and without them
([RULES.md](RULES.md), section 9).

## The changed kinds

| Kind | Programmes, full-time | New to OTH | |
|---|---|---|---|
| Kommunikationsdesign MA (added) | 12 | 35.3 | stays |
| Bioinformatik MA (added) | 11 | 14.6 | leaves |
| Technische Informatik MA (added) | 10 | 12.0 | leaves |
| Elektrotechnik MA (joined) | 69 | 11.3 | leaves; apart they had 11.8 and 14.2 |

By the exact title rule, Technische Informatik MA has 10 and Bioinformatik MA 11 full-time programmes. STEP2.md said about 13 for both.

## For step 4

22 of the 31 kinds were already compared with EMI's modules. Nine were not: Online-Medien BA, Kommunikationsdesign MA, Medienmanagement BA,
Elektrische Energiesysteme BA, Smart Systems BA, Elektromobilität BA, Medienmanagement MA, Business Analytics & Data Science MA and
Computational Science MA. If one of them could come first, Soma sees it in step 4.
