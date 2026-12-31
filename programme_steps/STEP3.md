# Step 3: how many students would come today?

Rule: [RULES.md](RULES.md), sections 8 and 10, written before the run. Code: `python -m programme_steps.step3`, then `python -m programme_steps.step3_whatif`.
Files: [all 62 numbers](results/step3_kinds.csv), [summary](results/step3.json), [three examples in detail](results/step3_example.json),
[what if](results/step3_whatif.csv), [first run](results/step3_first_run/).

**Result: 26 of the 62 programmes bring at least 20 students new to OTH today (16 bachelor, 10 master). 36 leave.** This is not a ranking:
modules and jobs have not been looked at.

**Informatik BA leaves with 17.2 students.** It was first in the earlier version (`programme_decision/`).

## What was corrected

| | First run | Now | Why |
|---|---|---|---|
| Place of a new bachelor | Amberg or Weiden, whichever is nearer | only Amberg | all 12 EMI programmes in the catalogue are in Amberg |
| OTH programmes whose students are not new | only the closest one | all related ones | the goal is students who do not come from OTH |

The first run kept 31 programmes. Five of them leave now, and none comes in:

| Programme | First run | Only the place changed | Only the OTH programmes changed | Both (now) |
|---|---|---|---|---|
| Informatik BA | 23.6 | 21.6 | 19.4 | **17.2** |
| Data Science BA | 23.0 | 19.5 | 18.2 | **17.7** |
| Robotik und Automatisierung BA | 22.3 | 18.1 | 22.3 | **18.1** |
| Computational Engineering BA | 23.8 | 19.3 | 18.5 | **17.8** |
| Smart Systems BA | 25.3 | 25.8 | 16.9 | **17.2** |

## How one number is made

The question for every programme: **if OTH starts it in Amberg, how many first-year students come who would not be at OTH without it?**

| Part | IT-Sicherheit BA | Informatik BA |
|---|---|---|
| 1. German beginners of an average Bavarian programme | 30.4 | 30.8 |
| 2. times the place factor of Amberg | x 0.87 | x 0.47 |
| = German students in Amberg | 26.5 | 14.5 |
| 3. plus international students | + 6.6 | + 6.6 |
| = all students | 33.1 | 21.1 |
| 4. minus students who would be at OTH anyway | - 18.6 % | - 18.4 % |
| **= new to OTH today** | **26.9** (stays) | **17.2** (leaves) |

Counted again from the official files with separate, simple code, the numbers are 27.1 and 17.2. The small gap comes from programmes with a
second subject.

### Part 1: German students

In winter 2024/25, 2,257 Germans started Informatik in Bavaria (Destatis, table 21311-0015; the Bavarian statistics office has the same number). The
catalogue has 73.7 Bavarian bachelor programmes of this subject. A programme with two subjects counts half for each, so this is not a whole number.
**2,257 / 73.7 = 30.6 beginners per programme.** The table shows 30.4 and 30.8, because a few programmes also have a second subject.

IT-Sicherheit has no own line in the official statistics. It is counted inside Informatik, so it starts with nearly the same number.

### Part 2: is Amberg a good place?

The place factor compares Amberg with the average Bavarian place that has a similar programme. 1 means as good, 0.5 means half as good.

1. Take the young people who finished school in 2024 and may study: 54,698 in the 96 districts of Bavaria.
2. In every district, share them among all places with this programme. Near places get more: twice as far means about one third. A related OTH programme is
   also a place, but only half as attractive.
3. Count how many choose Amberg, and compare with the other Bavarian places.

| District | Young people | Distance to Amberg | Choose Amberg for IT-Sicherheit | Choose Amberg for Informatik |
|---|---|---|---|---|
| Amberg | 377 | 0 km | 63 % = 237 | 51 % = 193 |
| Schwandorf | 500 | 27 km | 37 % = 183 | 12 % = 61 |
| Regensburg | 1,409 | 51 km | 20 % = 288 | 1.0 % = 14 |
| Nürnberg | 2,585 | 56 km | 18 % = 461 | 1.3 % = 33 |
| München | 7,512 | 147 km | 6 % = 484 | 0.2 % = 12 |
| **All 96 districts** | 54,698 | | **4,801** | **805** |
| Average of the other Bavarian places | | | 5,507 (4 places) | 1,704 (22 places) |
| **Place factor** | | | **0.87** | **0.47** |

**Why the two are so different:** a similar IT-Sicherheit bachelor exists at only four other places in Bavaria (Ingolstadt, Deggendorf, Würzburg and Neu-Ulm; the one of FAU
Erlangen-Nürnberg is distance learning and does not count). Informatik exists at 22, also in Nürnberg and Regensburg. So nearly everybody in Nürnberg can study Informatik at home.

4,801 and 805 are not real students. In this calculation every young person in Bavaria has to choose one place with this programme, in Bavaria or
elsewhere in Germany, or a related OTH programme. Only the comparison is used.

### Part 3: international students

"International" means people with a foreign passport, also if they grew up in Germany. In winter 2024/25, 8,937 of them started Informatik in Germany (Destatis,
table 21311-0012), in 817.8 programmes: 10.9 per programme. Germany is used and not Bavaria, because people from abroad choose from the whole country.

Amberg has fewer than the average: 316 foreign students in 21 programmes = 15.0 per programme. Germany has 492,087 in 19,872 = 24.8. 15.0 / 24.8 = 0.61, and
10.9 x 0.61 = **6.6**.

### Part 4: who would be at OTH anyway?

OTH already has related programmes. Some of the new students would take one of them if the new programme did not exist, so they are not new to OTH.

- **Related** is the programme with the closest text, and every programme with the same main subject in the official catalogue. For IT-Sicherheit these are
  Künstliche Intelligenz and Industrie-4.0-Informatik in Amberg and Digital Technology and Management in Weiden. For Informatik it is also Angewandte Wirtschaftsinformatik in Weiden.
- **How many:** the calculation takes the new programme away and looks where its students go. For IT-Sicherheit, 894 of the 4,801 go to a related OTH
  programme: **18.6 %**. The same share is taken off the international students.
- **Near and far are very different:** from the town of Amberg, 212 of the 237 who choose IT-Sicherheit would be at OTH anyway. From München it is only 29 of 484.

### The limit of 20

German and international students are added first. A programme stays with 20.0 or more. The number is our own choice.

## Masters

Two things are different for a master.

| | Bachelor | Master |
|---|---|---|
| German students (part 1) | beginners in winter 2024/25 | 50 for every 100 final exams of Germans in the subject in Bavaria in 2025 |
| People who choose a place (part 2) | school leavers in 96 districts | students at the 17 Bavarian universities of applied sciences |

The official number of beginners counts a person only once in life. A German who starts a master was counted years before, so another number is needed. Example Informatik
MA: 3,246 final exams, half of them is 1,623, spread over 69 master programmes = 23.5.

**The 50 is our own choice, and it is too high.** The table counts all final exams, so also people who have just finished a master or a doctorate. The Bavarian statistics office shows
what these exams are (exam year 2024, Germans only). Of 100 final exams in the technical subjects with Informatik, 58 are bachelor exams, 37 are master exams and 5 are others. About 7 % stop a
master before the end, so about **40** people start one. Other subjects have fewer master exams: 29 of 100 in business, law and social sciences, 31 in mathematics and science, 12 in art and
design. Sources: exams in Bavaria 2024 (B3320C 202400, table 3); people who stop: Wissenschaft weltoffen 2026, page 52.
With 40 instead of 50 for every master, 23 programmes stay, and three masters leave: Medienmanagement MA, Business Analytics & Data Science MA, Computational Science MA. **Open: Soma decides if this is corrected before step 4.**

## The 26 programmes that stay

| Programme | German | International | New to OTH | First run | Size | Flags |
|---|---|---|---|---|---|---|
| Business Analytics & Data Science BA | 54.2 | 2.5 | **56.7** | 57.3 | clearly above | thin data |
| Film BA | 49.0 | 1.5 | **50.5** | 52.4 | clearly above | thin data, mixed, close to OTH |
| Digital Engineering BA | 43.8 | 4.5 | **48.4** | 50.0 | clearly above | thin data |
| Quantum Engineering MA | 36.7 | 4.0 | **40.7** | 40.7 | clearly above | thin data |
| Game Design BA | 34.9 | 1.7 | **36.7** | 38.4 | clearly above | thin data, mixed |
| Kommunikationsdesign MA | 30.3 | 5.0 | **35.3** | 35.3 | clearly above | thin data |
| Game Design MA | 33.6 | 1.3 | **35.0** | 35.0 | clearly above | mixed |
| Online-Medien BA | 32.8 | 1.8 | **34.6** | 40.0 | clearly above | thin data |
| Digital Engineering MA | 27.4 | 4.7 | **32.1** | 32.1 | clearly above | thin data, close to OTH |
| Medienmanagement BA | 27.5 | 2.5 | **30.0** | 31.7 | clearly above |  |
| IT-Sicherheit BA | 21.6 | 5.3 | **26.9** | 31.8 | clearly above |  |
| Elektromobilität und autonomes Fahren BA | 21.3 | 4.3 | **25.7** | 30.3 | clearly above |  |
| Elektrische Energiesysteme BA | 22.1 | 3.3 | **25.4** | 29.1 | clearly above | mixed |
| Wirtschaftsinformatik MA | 20.8 | 4.3 | **25.1** | 25.1 | clearly above | close to OTH |
| Business Analytics & AI MA | 21.0 | 4.0 | **25.0** | 28.7 | clearly above | thin data |
| Visual Computing MA | 21.2 | 3.5 | **24.7** | 24.7 | just above | thin data |
| Technische Informatik BA | 18.7 | 5.9 | **24.5** | 26.2 | just above | mixed |
| Elektromobilität BA | 19.1 | 5.3 | **24.4** | 25.3 | just above | mixed |
| Medienmanagement MA | 21.0 | 2.7 | **23.7** | 23.7 | just above |  |
| Systems Engineering BA | 20.0 | 3.6 | **23.6** | 30.0 | just above | thin data |
| Embedded Systems BA | 20.4 | 3.1 | **23.5** | 27.9 | just above | thin data |
| Medizinische Informatik BA | 18.5 | 4.7 | **23.1** | 23.5 | just above |  |
| Medien und Kommunikation BA | 19.6 | 2.1 | **21.7** | 23.4 | just above |  |
| Business Analytics & Data Science MA | 18.5 | 3.1 | **21.6** | 21.6 | just above | thin data |
| Games Engineering BA | 18.1 | 3.5 | **21.6** | 30.1 | just above |  |
| Computational Science MA | 15.2 | 5.0 | **20.2** | 20.2 | just above |  |

## The 36 programmes that leave

| Programme | German | International | New to OTH | First run | Size | Flags |
|---|---|---|---|---|---|---|
| Mathematics in Data Science MA | 15.6 | 4.2 | **19.8** | 19.8 | just below | mixed |
| Advanced Information Technology MA | 16.0 | 3.8 | **19.7** | 19.7 | just below | thin data |
| Embedded Systems MA | 15.5 | 4.2 | **19.7** | 19.7 | just below | thin data |
| AI Engineering of Autonomous Systems MA | 14.5 | 5.1 | **19.6** | 19.6 | just below | close to OTH |
| Microelectronics MA | 14.0 | 5.5 | **19.5** | 19.5 | just below |  |
| Bioinformatik BA | 14.8 | 4.5 | **19.3** | 19.9 | just below | mixed |
| Electrical Systems Engineering MA | 13.7 | 5.2 | **18.9** | 18.9 | just below |  |
| Systems Engineering MA | 14.7 | 3.9 | **18.6** | 18.6 | just below | thin data |
| IT-Sicherheit MA | 13.2 | 5.0 | **18.2** | 18.2 | just below |  |
| Robotik und Automatisierung BA | 13.3 | 4.8 | **18.1** | 22.3 | just below |  |
| Computational Engineering BA | 12.6 | 5.2 | **17.8** | 23.8 | just below | mixed |
| Data Science BA | 12.3 | 5.3 | **17.7** | 23.0 | just below | close to OTH |
| Elektromobilität MA | 12.4 | 5.2 | **17.7** | 17.7 | just below |  |
| Informatik BA | 11.9 | 5.4 | **17.2** | 23.6 | just below | close to OTH |
| Smart Systems BA | 15.1 | 2.1 | **17.2** | 25.3 | just below | thin data |
| Robotik und Automatisierung MA | 12.3 | 4.4 | **16.7** | 16.7 | just below | mixed, close to OTH |
| Umweltinformatik MA | 13.1 | 3.6 | **16.7** | 16.7 | just below | thin data, mixed |
| Mechatronische Systeme MA | 12.2 | 4.3 | **16.4** | 16.4 | just below |  |
| Elektrische Energiesysteme MA | 11.3 | 3.9 | **15.2** | 15.2 | clearly below | thin data, mixed |
| Umweltinformatik BA | 12.2 | 2.6 | **14.8** | 18.9 | clearly below | thin data |
| Mechatronik MA | 11.2 | 3.4 | **14.6** | 14.6 | clearly below |  |
| Medizinische Informatik MA | 9.9 | 4.7 | **14.6** | 14.6 | clearly below | mixed |
| Bioinformatik MA | 10.7 | 3.9 | **14.6** | 14.6 | clearly below | thin data |
| Informatik MA | 8.9 | 4.1 | **13.0** | 13.0 | clearly below |  |
| Visual Computing BA | 11.2 | 1.7 | **12.9** | 13.2 | clearly below | thin data |
| Smart Systems MA | 10.3 | 2.6 | **12.9** | 12.9 | clearly below | thin data, mixed |
| Animation and Game MA | 12.2 | 0.6 | **12.8** | 12.8 | clearly below | thin data |
| Computational Engineering MA | 8.9 | 3.9 | **12.7** | 12.7 | clearly below | mixed |
| Dezentrale Energiesysteme MA | 11.3 | 0.8 | **12.1** | 12.1 | clearly below | thin data |
| Technische Informatik MA | 8.2 | 3.8 | **12.0** | 12.0 | clearly below | close to OTH |
| Elektrotechnik MA | 7.6 | 3.7 | **11.3** | 11.3 | clearly below | close to OTH |
| Film MA | 9.0 | 1.5 | **10.5** | 10.5 | clearly below | thin data |
| Geoinformatik MA | 7.9 | 1.7 | **9.7** | 9.7 | clearly below |  |
| Medieninformatik MA | 5.7 | 2.8 | **8.6** | 8.6 | clearly below | close to OTH |
| User Experience Design BA | 5.6 | 1.9 | **7.4** | 7.5 | clearly below | thin data, close to OTH |
| Communication and Information Technology MA | 1.2 | 2.1 | **3.3** | 3.3 | clearly below | thin data |

**Thin data:** fewer than two Bavarian programmes in the subject, or at most one Bavarian place with a similar programme. **Mixed:** the group holds several subjects (step 2). **Close to
OTH:** OTH has a programme that is nearly the same (read by an AI). The flags do not decide anything.

## What if an assumption is different?

One assumption is changed at a time. The list above does not change. The rule gives 26 programmes, 26.9 for IT-Sicherheit BA and 17.2 for Informatik BA.

| Assumption | Our choice | Where it comes from | Tried instead | Programmes that stay | IT-Sicherheit BA | Informatik BA |
|---|---|---|---|---|---|---|
| Place of the new programme | Amberg | all 12 EMI programmes in the catalogue are there | Amberg or Weiden | 27 | 27.4 | 19.4 |
| OTH programmes whose students are not new | all related ones | the goal: students who do not come from OTH; what "related" means is our own rule | only the closest one | 28 | 29.7 | 21.6 |
| | | | each one on its own | 18 | 24.7 | 15.6 |
| | | | related ones of the other universities too | 27 | 25.5 | 17.6 |
| How attractive a related OTH programme is | half as attractive | **our own choice**: it is not the same programme | a quarter | 37 | 29.5 | 19.0 |
| | | | the same | 17 | 23.4 | 15.6 |
| How much distance matters | 1.6 | fits best to where the students of the 17 Bavarian universities of applied sciences come from (Bavarian statistics office, winter 2024/25, table 5); 1.3 and 1.95 fit almost as well | 1.3 (less) | 38 | 29.0 | 21.4 |
| | | | 1.95 (more) | 25 | 24.8 | 13.5 |
| Shortest distance | 5 km | **our own choice**: inside a town the distance does not matter | 2 km | 25 | 26.6 | 13.5 |
| | | | 10 km | 33 | 27.7 | 21.5 |
| Region of the German students | Bavaria | about 86 % of OTH's German students come from Bavaria | Germany | 17 | 27.7 | 17.6 |
| German students of a master | 50 per 100 final exams | **our own choice, and too high** (see "Masters") | 30 | 20 | 26.9 | 17.2 |
| | | | 70 | 38 | 26.9 | 17.2 |
| International students | as at the campus Amberg | Destatis, table 21311-0002 | as in Germany on average | 40 | 30.4 | 20.7 |
| German numbers | as calculated | a check says that they are probably too high (see "How sure are we?") | 1.6 times lower | 9 | 18.8 | 12.8 |
| Limit | 20 | **our own choice**: the supervisor gave no number, and we found no Bavarian rule | 15 | 45 | 26.9 | 17.2 |
| | | | 25 | 15 | 26.9 | 17.2 |

- **IT-Sicherheit BA stays in 16 of the 17 tests.** It leaves only if the German numbers are 1.6 times lower (18.8).
- **Informatik BA would come back in five of the 17 tests.** It is not far from the limit.
- Six programmes stay in all 17: Digital Engineering BA, Business Analytics & Data Science BA, Online-Medien BA, Digital Engineering MA, Quantum Engineering MA, Kommunikationsdesign MA. All six have thin data, so this does not mean that their numbers are safe.
- **Bavaria or Germany** changes the order of the programmes most. Film BA has 50.5 students with Bavaria and 16.1 with Germany.

## Checks

| No. | Check | Result |
|---|---|---|
| A | With the settings of the first run the new code gives its numbers and those of the three versions of the extra test | passed, 248 numbers, largest difference 0.0005 |
| B | The old and the new distance model give the same numbers | passed, 62 of 62 |
| C | Masters have the numbers of version A of the extra test | passed, 37 of 37 |
| D | German and international numbers above 0, and the lists add up | passed, 26 + 36 = 62 |
| E | Realistic size, within a factor of 2 | passed, but close: German 34.1 per bachelor programme against 17.9 at OTH (factor 1.91); international 5.8 against 6.2 (factor 0.94) |
| F | No OTH programme in one of the four changed kinds | passed, 0 |

## How sure are we?

- **The German numbers are probably too high.** The bachelors that stay have 34.1 German beginners before part 4 (the middle one), and OTH has 17.9 per bachelor programme in Amberg. All 25 bachelors
  have 26.5. If all German numbers are 1.6 times too high, only 9 programmes stay. The order of the programmes stays nearly the same.
- **The highest numbers are the least safe.** Eight of the first nine programmes have thin data, and 13 of the 26. A rare programme has few similar places in Bavaria, so Amberg looks
  like a very good place. And a special programme takes the average of its big official subject: Business Analytics & Data Science BA is listed mostly under Betriebswirtschaft and starts
  with 52 German beginners per programme. Nobody knows if so many want the special programme.
- **Film BA is an example of thin data.** In Bavaria 34 Germans started a film subject. The catalogue has only one Bavarian bachelor with this subject, OTH's own Digital Design, and it
  counts one third because it has three subjects. So the number per programme is much too high. Proposal for step 6: if a programme with thin data comes first, its number is
  checked by hand before it is called the winner.
- **The limit is not a sharp line.** Five masters miss it by half a student or less: Mathematics in Data Science MA, Advanced Information Technology MA, Embedded Systems MA, AI Engineering of Autonomous Systems MA, Microelectronics MA. Computational Science
  MA is just above it (20.2).
- **"Related" comes from the catalogue.** Some OTH programmes are related only on paper: Steuerrecht und Steuerlehre MA counts for Business Analytics & AI MA.
- **Full-time is not separated** in the official tables. Students and programmes are both counted with all study forms.
- **People who change their subject are not counted.** The official number has only people who study for the first time.
- No person has checked the list of the 62 or the flags.

## The changed kinds

| Kind | Programmes, full-time | New to OTH | |
|---|---|---|---|
| Kommunikationsdesign MA (added) | 12 | 35.3 | stays |
| Bioinformatik MA (added) | 11 | 14.6 | leaves |
| Technische Informatik MA (added) | 10 | 12.0 | leaves |
| Elektrotechnik MA (joined) | 69 | 11.3 | leaves |

By the exact title rule, Technische Informatik MA has 10 and Bioinformatik MA 11 full-time programmes. STEP2.md said about 13 for both.

## For step 4

18 of the 26 programmes were already compared with EMI's modules. Eight were not: Online-Medien BA, Kommunikationsdesign MA, Medienmanagement BA, Elektrische Energiesysteme BA,
Elektromobilität BA, Medienmanagement MA, Business Analytics & Data Science MA and Computational Science MA. If one of them could come first, Soma sees it in step 4.

A second, independent reading was planned for eight programmes. Two of them have left: Informatik BA and Data Science BA. Six are left.
