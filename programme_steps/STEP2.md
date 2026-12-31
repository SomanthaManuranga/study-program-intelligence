# Step 2: what is new to OTH and in EMI's field

Rule: `RULES.md`, section 7, committed before the run. Code: `step2.py`. Tables: `results/step2_cases.csv` (every case and where it
left), `results/step2_kinds.csv`, `step2_marks.csv` (AI marks of reading R1).

**Result: 60 kinds are left (25 bachelor, 35 master).** The earlier analyses had 66; six leave because fewer than two universities
offer them full-time.

## From 824 groups to 60 kinds

A case is one group at one level that at least two universities offer. Similar cases are joined to one kind.

| No. | Point | Left out | Remaining |
|---|---|---|---|
| - | Groups split into bachelor and master | - | 1,285 cases |
| 1 | Teacher training | 244 | 1,041 |
| 2 | Far from EMI, by computer | 647 | 394 |
| 3 | Already at OTH, by computer | 50 | 344 |
| 4 | Mixed group | 99 | 245 |
| - | Same subject joined | - | 175 kinds |
| 5 | Not EMI's field, by reading | 101 | 74 |
| 6 | Same subject at OTH, by reading | 8 | 66 |
| 7 | Not full-time at two universities | 6 | **60** |

Left at point 7: Quantum Engineering BA, Computational Science BA, Statistik und Data Science MA, Design Management MA, Games
Engineering MA, and the small second group of Elektrotechnik MA (another Elektrotechnik MA stays).

## Checks

| No. | Check | Result |
|---|---|---|
| A | Cases counted again from the programme file | passed, 1,285 |
| B | The numbers add up | passed |
| C | The old trend filter makes no difference | passed: its 17 cases had already left at point 1 or 2 |
| D | No OTH programme of the same level in a kind that is left | passed, 0 |

## Readings by AI (not blind, not a check by a person)

**R1, do the programmes belong together?** 45 of 60 kinds are good, 15 are mixed (below 80 %). The earlier marks looked at 10 titles
per group; here all full-time titles of the kind were read, so more was found.

| Mixed kind | Programmes that fit |
|---|---|
| Elektrische Energiesysteme BA (mostly building technology) | 30 % |
| Computational Engineering BA (half is software engineering) | 40 % |
| Game Design MA | 43 % |
| Mathematics in Data Science MA; Smart Systems MA (two programmes each) | 50 % |
| Computational Engineering MA | 55 % |
| Game Design BA | 56 % |
| Robotik MA | 58 % |
| Elektrische Energiesysteme MA | 60 % |
| Bioinformatik BA; Umweltinformatik MA; Elektromobilität BA | 67 % |
| Film BA | 71 % |
| Technische Informatik BA | 77 % |
| Medizinische Informatik MA | 78 % |

**R2, is it really new to OTH?** No kind has the same name as an OTH programme of its level. Three are close to one:

| Kind | OTH programme | Why close |
|---|---|---|
| Data Science BA | Künstliche Intelligenz BA | the catalogue lists it under Data Science too; many Data Science programmes have AI in the title |
| Film BA | Medienproduktion und Medientechnik BA | the kind holds "Medienproduktion" programmes |
| Robotik MA | IT und Automation MA | automation is part of both |

A general Informatik BA is new, but OTH has four special ones close to it (Medieninformatik, Künstliche Intelligenz,
Industrie-4.0-Informatik, Angewandte Wirtschaftsinformatik).

**R3 and R4, is something missing?** Yes. These subjects are in EMI's field or close to it, are not at OTH under this name, and left
only because their group was mixed or the computer filter was too strict:

| Missing subject | Universities, full-time | Why it left |
|---|---|---|
| Technische Informatik / Computer Engineering MA | about 13 | mixed group (231) |
| Bioinformatik MA | 13 | computer filter; its bachelor stayed |
| Kommunikationsdesign MA | 12 | mixed group (195) |
| Technische Kybernetik BA, Digitale Forensik BA, KI in der Medizin MA | 2 each | mixed group or computer filter |

Technische Informatik MA is close to OTH's IT und Automation MA, which the catalogue lists under Technische Informatik.

**R5, same title in another group.** Informatik BA: 153 programmes are in the kind, 31 with the same main title are elsewhere. 18 of the 31
are in groups of teacher training, 3 have no group, the other 10 are spread over eight groups. For the other kinds it is
at most 4, except Elektrotechnik MA (22, of which 12 are in the other Elektrotechnik kind) and Informatik MA (46, of which 30 are in groups of
teacher training).

## What this means

- The list is a list of ideas. No students, jobs or modules were looked at, and nothing is ranked.
- The names of the 15 mixed kinds describe only a part of their programmes. Their student numbers in step 3 are less certain.
- Some kinds are near each other: Elektrotechnik MA is there three times, and Data Science BA is near Business Analytics & Data
  Science BA.
- The readings changed nothing. Soma decides about the missing subjects.
- **After this step** Soma decided: Technische Informatik MA, Bioinformatik MA and Kommunikationsdesign MA are added, and two of the
  Elektrotechnik MA kinds are joined. Step 3 starts with 62 kinds (RULES.md, section 8).
