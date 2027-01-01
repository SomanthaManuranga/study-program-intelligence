# Step 3: how many students would come today?

Rule: [RULES.md](RULES.md), sections 8, 10 and 11, each written before its run. Code: `python -m programme_steps.step3`, then `python -m programme_steps.step3_whatif`.
Files: [all 62 numbers](results/step3_kinds.csv), [summary](results/step3.json), [four examples in detail](results/step3_example.json),
[what if](results/step3_whatif.csv), [first run](results/step3_first_run/), [second run](results/step3_second_run/).

**Result: 20 of the 62 programmes bring at least 20 students new to OTH today (16 bachelor, 4 master). 42 leave.** This is not a ranking:
modules and jobs have not been looked at.

**Informatik BA leaves with 17.2 students.** It was first in the earlier version (`programme_decision/`).

## What was corrected

| Run | What was changed, and why | Programmes that stay |
|---|---|---|
| First | | 31 |
| Second | A new bachelor is only in Amberg, because all 12 EMI programmes in the catalogue are there. And all related OTH programmes count, not only the closest one, because the goal is students who do not come from OTH | 26 |
| **Third (now)** | Masters: every official subject has its own number of Germans who start a master. Before, it was 50 per 100 exams in every subject. That was our own guess, and it was too high | **20** |

**Second run: five bachelors left.** No programme came in.

| Programme | First run | Only the place changed | Only the OTH programmes changed | Both |
|---|---|---|---|---|
| Informatik BA | 23.6 | 21.6 | 19.4 | **17.2** |
| Data Science BA | 23.0 | 19.5 | 18.2 | **17.7** |
| Robotik und Automatisierung BA | 22.3 | 18.1 | 22.3 | **18.1** |
| Computational Engineering BA | 23.8 | 19.3 | 18.5 | **17.8** |
| Smart Systems BA | 25.3 | 25.8 | 16.9 | **17.2** |

**Third run: six masters left.** No programme came in, and no bachelor changed. 36 of the 37 masters have a lower number than before, one has a slightly higher one.

| Programme | Start a master, per 100 exams: before | now | Germans per programme: before | now | New to OTH: before | now |
|---|---|---|---|---|---|---|
| Wirtschaftsinformatik MA | 50 | 27.7 | 28.9 | 16.0 | 25.1 | **15.9** |
| Business Analytics & Data Science MA | 50 | 37.4 | 29.1 | 21.7 | 21.6 | **16.9** |
| Game Design MA | 50 | 17.1 | 34.8 | 11.9 | 35.0 | **12.8** |
| Medienmanagement MA | 50 | 34.4 | 32.0 | 22.0 | 23.7 | **17.1** |
| Computational Science MA | 50 | 43.3 | 23.6 | 20.5 | 20.2 | **18.1** |
| Kommunikationsdesign MA | 50 | 18.1 | 57.8 | 21.0 | 35.3 | **16.0** |

**Kommunikationsdesign MA shows why the 50 was wrong.** Its main subject is Grafikdesign. The 50 said that about 218 Germans start a master in this subject in Bavaria every year (half of 437
exams). But in 2024 only 69 people finished anything after a first degree there, German and foreign together.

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

**Why winter 2024/25 and not 2025/26?** Winter 2025/26 is already published, but it is not a normal year. The Gymnasium in Bavaria went back from 8 to 9 years, so almost no class
finished there in 2025. The number of people who finished school and may study was 55,017 in 2024 and only 27,575 in 2025; 50,110 are expected for 2026 (KMK, Dokumentation 251). The
German beginners in Bavaria fell from 49,527 to 37,400. A new programme will start in normal years again.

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

**Every subject has its own number.** Both examples are mostly Informatik, so both have 6.6. Others: Elektromobilität BA 6.7, Medizinische Informatik BA 5.1, Business Analytics & Data Science BA 3.5, Medienmanagement BA 3.1, Game Design BA 2.1.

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
| German students (part 1) | beginners in winter 2024/25 | German final exams of the subject in Bavaria in 2025, times the part that starts a master |
| People who choose a place (part 2) | school leavers in 96 districts | students at the 17 Bavarian universities of applied sciences |

**Why not the official number of beginners?** It counts a person only once in life. A German who starts a master was already counted in the bachelor. People who come from abroad for a
master are in the number, because they are new in Germany.

**How many Germans start a master?** We found no public table with the subject, the degree and only Germans. So it is calculated from the official exam report for Bavaria:

| | Informatik | Wirtschaftsinformatik |
|---|---|---|
| All final exams in Bavaria in 2024 | 4,075 | 1,613 |
| Exams after a first degree (master or doctorate) | 2,210 = 54.2 of 100 | 460 = 28.5 of 100 |
| 1. Only German master exams: 77 % of these | 41.7 | 21.9 |
| 2. About 7 of 100 stop a master, so more people start than finish: divided by 0.93 | **44.8** | **23.6** |
| German final exams in 2025 | 3,246 | 1,362 |
| Germans who start a master | 3,246 x 44.8 / 100 = 1,454 | 1,362 x 23.6 / 100 = 321 |
| Bavarian master programmes of the subject | 69.0 | 23.7 |
| **Germans per programme** | **21.1** (before: 23.5) | **13.6** (before: 28.7) |

- **Why 77 %?** The exams after a first degree are also from foreign students, and some are doctorates. We need only Germans who finish a master. The report shows this only for a whole
  group of subjects. In the technical subjects with Informatik, 47.8 of 100 exams are after a first degree, but only 36.7 of 100 German exams are master exams. 36.7 / 47.8 = 77 %.
  Business has 80 %, science 60 %, art and design 87 %, humanities 53 %.
- **The subjects are very different.** Germans who start a master, per 100 German final exams: Wirtschaftswissenschaften 51, Informatik 45, Elektrotechnik 44, Betriebswirtschaft 36, Wirtschaftsinformatik 24, Grafikdesign 16, Neue Medien 12. Before, all had 50.
- **Why one number per subject and not per group?** In Wirtschaftsinformatik at most 33 of 100 German exams can be master exams, but its group has 37. With one number per group also
  20 programmes would stay, but Wirtschaftsinformatik MA instead of Business Analytics & AI MA.
- **It counts people who really did a master in this subject in Bavaria**, also if their bachelor was in another subject or at another place.

After this, a master is calculated like a bachelor:

| Part | Informatik MA | Wirtschaftsinformatik MA |
|---|---|---|
| 1. Germans per Bavarian programme, with the second subjects | 21.0 | 16.0 |
| 2. times the place factor | x 0.61 | x 0.75 |
| 3. plus international students | + 6.6 | + 4.5 |
| 4. minus students who would be at OTH anyway | - 38.4 % | - 4.3 % |
| **= new to OTH today** | **12.0** (leaves) | **15.9** (leaves) |

Sources: exams in Bavaria in 2024 (Bavarian statistics office, B3320C 202400, tables 3 and 5); German exams in 2025 (Destatis, table 21321-0006); people who stop: Wissenschaft weltoffen
2026, page 52.

## The 20 programmes that stay

| Programme | German | International | New to OTH | Before | Size | Flags |
|---|---|---|---|---|---|---|
| Business Analytics & Data Science BA | 54.2 | 2.5 | **56.7** | 56.7 | clearly above | thin data |
| Film BA | 49.0 | 1.5 | **50.5** | 50.5 | clearly above | thin data, mixed, close to OTH |
| Digital Engineering BA | 43.8 | 4.5 | **48.4** | 48.4 | clearly above | thin data |
| Game Design BA | 34.9 | 1.7 | **36.7** | 36.7 | clearly above | thin data, mixed |
| Quantum Engineering MA | 31.2 | 4.0 | **35.3** | 40.7 | clearly above | thin data |
| Online-Medien BA | 32.8 | 1.8 | **34.6** | 34.6 | clearly above | thin data |
| Medienmanagement BA | 27.5 | 2.5 | **30.0** | 30.0 | clearly above |  |
| Digital Engineering MA | 24.1 | 4.7 | **28.8** | 32.1 | clearly above | thin data, close to OTH |
| IT-Sicherheit BA | 21.6 | 5.3 | **26.9** | 26.9 | clearly above |  |
| Elektromobilität und autonomes Fahren BA | 21.3 | 4.3 | **25.7** | 25.7 | clearly above |  |
| Elektrische Energiesysteme BA | 22.1 | 3.3 | **25.4** | 25.4 | clearly above | mixed |
| Technische Informatik BA | 18.7 | 5.9 | **24.5** | 24.5 | just above | mixed |
| Elektromobilität BA | 19.1 | 5.3 | **24.4** | 24.4 | just above | mixed |
| Systems Engineering BA | 20.0 | 3.6 | **23.6** | 23.6 | just above | thin data |
| Embedded Systems BA | 20.4 | 3.1 | **23.5** | 23.5 | just above | thin data |
| Business Analytics & AI MA | 19.1 | 4.0 | **23.1** | 25.0 | just above | thin data |
| Medizinische Informatik BA | 18.5 | 4.7 | **23.1** | 23.1 | just above |  |
| Visual Computing MA | 18.9 | 3.5 | **22.4** | 24.7 | just above | thin data |
| Medien und Kommunikation BA | 19.6 | 2.1 | **21.7** | 21.7 | just above |  |
| Games Engineering BA | 18.1 | 3.5 | **21.6** | 21.6 | just above |  |

## The 42 programmes that leave

| Programme | German | International | New to OTH | Before | Size | Flags |
|---|---|---|---|---|---|---|
| Bioinformatik BA | 14.8 | 4.5 | **19.3** | 19.3 | just below | mixed |
| AI Engineering of Autonomous Systems MA | 13.5 | 5.1 | **18.6** | 19.6 | just below | close to OTH |
| Robotik und Automatisierung BA | 13.3 | 4.8 | **18.1** | 18.1 | just below |  |
| Computational Science MA | 13.1 | 5.0 | **18.1** | 20.2 | just below |  |
| Embedded Systems MA | 13.8 | 4.2 | **18.0** | 19.7 | just below | thin data |
| Microelectronics MA | 12.4 | 5.5 | **17.9** | 19.5 | just below |  |
| Computational Engineering BA | 12.6 | 5.2 | **17.8** | 17.8 | just below | mixed |
| Data Science BA | 12.3 | 5.3 | **17.7** | 17.7 | just below | close to OTH |
| Informatik BA | 11.9 | 5.4 | **17.2** | 17.2 | just below | close to OTH |
| Smart Systems BA | 15.1 | 2.1 | **17.2** | 17.2 | just below | thin data |
| Electrical Systems Engineering MA | 12.0 | 5.2 | **17.1** | 18.9 | just below |  |
| Medienmanagement MA | 14.4 | 2.7 | **17.1** | 23.7 | just below |  |
| Business Analytics & Data Science MA | 13.8 | 3.1 | **16.9** | 21.6 | just below | thin data |
| Mathematics in Data Science MA | 12.6 | 4.2 | **16.8** | 19.8 | just below | mixed |
| IT-Sicherheit MA | 11.8 | 5.0 | **16.7** | 18.2 | just below |  |
| Advanced Information Technology MA | 12.8 | 3.8 | **16.6** | 19.7 | just below | thin data |
| Systems Engineering MA | 12.2 | 3.9 | **16.1** | 18.6 | just below | thin data |
| Elektromobilität MA | 10.8 | 5.2 | **16.1** | 17.7 | just below |  |
| Kommunikationsdesign MA | 11.0 | 5.0 | **16.0** | 35.3 | just below | thin data |
| Wirtschaftsinformatik MA | 11.5 | 4.3 | **15.9** | 25.1 | clearly below | close to OTH |
| Umweltinformatik MA | 11.6 | 3.6 | **15.2** | 16.7 | clearly below | thin data, mixed |
| Umweltinformatik BA | 12.2 | 2.6 | **14.8** | 14.8 | clearly below | thin data |
| Robotik und Automatisierung MA | 10.4 | 4.4 | **14.8** | 16.7 | clearly below | mixed, close to OTH |
| Medizinische Informatik MA | 8.7 | 4.7 | **13.4** | 14.6 | clearly below | mixed |
| Elektrische Energiesysteme MA | 9.2 | 3.9 | **13.1** | 15.2 | clearly below | thin data, mixed |
| Mechatronische Systeme MA | 8.7 | 4.3 | **12.9** | 16.4 | clearly below |  |
| Visual Computing BA | 11.2 | 1.7 | **12.9** | 12.9 | clearly below | thin data |
| Game Design MA | 11.5 | 1.3 | **12.8** | 35.0 | clearly below | mixed |
| Informatik MA | 7.9 | 4.1 | **12.0** | 13.0 | clearly below |  |
| Bioinformatik MA | 7.9 | 3.9 | **11.8** | 14.6 | clearly below | thin data |
| Mechatronik MA | 8.2 | 3.4 | **11.6** | 14.6 | clearly below |  |
| Smart Systems MA | 8.9 | 2.6 | **11.5** | 12.9 | clearly below | thin data, mixed |
| Computational Engineering MA | 7.5 | 3.9 | **11.4** | 12.7 | clearly below | mixed |
| Technische Informatik MA | 7.3 | 3.8 | **11.1** | 12.0 | clearly below | close to OTH |
| Elektrotechnik MA | 6.6 | 3.7 | **10.3** | 11.3 | clearly below | close to OTH |
| Dezentrale Energiesysteme MA | 6.8 | 0.8 | **7.6** | 12.1 | clearly below | thin data |
| User Experience Design BA | 5.6 | 1.9 | **7.4** | 7.4 | clearly below | thin data, close to OTH |
| Medieninformatik MA | 4.5 | 2.8 | **7.4** | 8.6 | clearly below | close to OTH |
| Geoinformatik MA | 3.9 | 1.7 | **5.6** | 9.7 | clearly below |  |
| Animation and Game MA | 3.4 | 0.6 | **4.0** | 12.8 | clearly below | thin data |
| Film MA | 2.3 | 1.5 | **3.8** | 10.5 | clearly below | thin data |
| Communication and Information Technology MA | 1.5 | 2.1 | **3.6** | 3.3 | clearly below | thin data |

**Before:** the number of the second run. **Thin data:** fewer than two Bavarian programmes in the subject, or at most one Bavarian place with a similar programme. **Mixed:** the group holds several subjects (step 2). **Close to
OTH:** OTH has a programme that is nearly the same (read by an AI). The flags do not decide anything.

## What if an assumption is different?

One assumption is changed at a time. The list above does not change. The rule gives 20 programmes, 26.9 for IT-Sicherheit BA and 17.2 for Informatik BA.

| Assumption | Our choice | Where it comes from | Tried instead | Programmes that stay | IT-Sicherheit BA | Informatik BA |
|---|---|---|---|---|---|---|
| Place of the new programme | Amberg | all 12 EMI programmes in the catalogue are there | Amberg or Weiden | 21 | 27.4 | 19.4 |
| OTH programmes whose students are not new | all related ones | the goal: students who do not come from OTH; what "related" means is our own rule | only the closest one | 22 | 29.7 | 21.6 |
| | | | each one on its own | 14 | 24.7 | 15.6 |
| | | | related ones of the other universities too | 21 | 25.5 | 17.6 |
| How attractive a related OTH programme is | half as attractive | **our own choice**: it is not the same programme | a quarter | 27 | 29.5 | 19.0 |
| | | | the same | 13 | 23.4 | 15.6 |
| How much distance matters | 1.6 | fits best to where the students of the 17 Bavarian universities of applied sciences come from (Bavarian statistics office, winter 2024/25, table 5); 1.3 and 1.95 fit almost as well | 1.3 (less) | 25 | 29.0 | 21.4 |
| | | | 1.95 (more) | 20 | 24.8 | 13.5 |
| Shortest distance | 5 km | **our own choice**: inside a town the distance does not matter | 2 km | 20 | 26.6 | 13.5 |
| | | | 10 km | 24 | 27.7 | 21.5 |
| Region of the German students | Bavaria | about 86 % of OTH's German students come from Bavaria | Germany | 13 | 27.7 | 17.6 |
| Germans who start a master, per 100 German final exams | own number for every subject | calculated from the official exam report for Bavaria, 2024 (see "Masters") | 50 for every subject (the old rule) | 26 | 26.9 | 17.2 |
| | | | one number for every subject group | 20 | 26.9 | 17.2 |
| | | | 20 of 100 people stop a master, not 7 | 23 | 26.9 | 17.2 |
| International students | as at the campus Amberg | Destatis, table 21311-0002 | as in Germany on average | 30 | 30.4 | 20.7 |
| German numbers | as calculated | a check says that they are probably too high (see "How sure are we?") | 1.6 times lower | 6 | 18.8 | 12.8 |
| Limit | 20 | **our own choice**: the supervisor gave no number, and we found no Bavarian rule | 15 | 41 | 26.9 | 17.2 |
| | | | 25 | 11 | 26.9 | 17.2 |

- **IT-Sicherheit BA stays in 17 of the 18 tests.** It leaves only if the German numbers are 1.6 times lower (18.8).
- **Informatik BA would come back in five of the 18 tests.** It is not far from the limit.
- Four programmes stay in all 18: Digital Engineering BA, Business Analytics & Data Science BA, Online-Medien BA, Quantum Engineering MA. All four have thin data, so this does not mean that their numbers are safe.
- **Bavaria or Germany** changes the order of these 20 programmes most. Film BA has 50.5 students with Bavaria and 16.1 with Germany.

## Checks

| No. | Check | Result |
|---|---|---|
| A | With the old settings, the new code gives the numbers of the first and the second run and of the three versions of the extra test | passed, 310 numbers, largest difference 0.0005 |
| B | The old and the new distance model give the same numbers | passed, 62 of 62 |
| C | No bachelor changed in the third run | passed, 25 of 25 |
| D | German and international numbers above 0, and the lists add up | passed, 20 + 42 = 62 |
| E | Realistic size, within a factor of 2 | passed, but close: German 34.1 per bachelor programme against 17.9 at OTH (factor 1.91); international 5.9 against 6.2 (factor 0.95) |
| F | No OTH programme in one of the four changed kinds | passed, 0 |
| G | The exam report and the table of the Federal Statistical Office have the same exams per subject, 2024 | passed, 53 subjects, difference 0 |

Separate, simple code counted 11 masters again from the official files: the ten of the last list and Informatik MA. All differ by less than 0.01.

## How sure are we?

- **The German numbers are probably too high.** The bachelors that stay have 34.1 German beginners before part 4 (the middle one), and OTH has 17.9 per bachelor programme in Amberg. All 25 bachelors
  have 26.5. If all German numbers are 1.6 times too high, only 6 programmes stay. The order of the programmes stays nearly the same.
- **The highest numbers are the least safe.** The first six programmes all have thin data, also all four masters, and 11 of the 20. A rare programme has few similar places in Bavaria, so Amberg looks
  like a very good place. And a special programme takes the average of its big official subject: Business Analytics & Data Science BA is listed mostly under Betriebswirtschaft and starts
  with 52 German beginners per programme. Nobody knows if so many want the special programme.
- **Film BA is an example of thin data.** In Bavaria 34 Germans started a film subject. The catalogue has only one Bavarian bachelor with this subject, OTH's own Digital Design, and it
  counts one third because it has three subjects. So the number per programme is much too high. Proposal for step 6: if a programme with thin data comes first, its number is
  checked by hand before it is called the winner.
- **The limit is not a sharp line.** Games Engineering BA is just above it (21.6), Bioinformatik BA just below (19.3). Nobody knows the real number so exactly.
- **The numbers for masters are partly estimated.** The 77 % is the same for all technical subjects, but the real one is different in every subject. The 7 % counts only people who stop in
  the first four semesters; with 20 % three more masters stay. And the calculation needs that about the same number of people start a master every year.
- **International students are rough.** The official table does not separate bachelor and master. In all of Germany more of them start a master (about 53,800) than a bachelor (about 33,000;
  study year 2024). With this split for every programme the same 20 stay (extra calculation after the run, information only). The table also counts guest and exchange students, more than a quarter of the
  international beginners. And it does not say if a programme is in German or in English. (Wissenschaft weltoffen 2026, pages 38 and 42.)
- **"Related" comes from the catalogue.** Some OTH programmes are related only on paper: Steuerrecht und Steuerlehre MA counts for Business Analytics & AI MA.
- **Full-time is not separated** in the official tables. Students and programmes are both counted with all study forms.
- **The year matters.** With the German beginners of winter 2025/26, only 10 of the 16 bachelors reach 20 (extra calculation, information only). IT-Sicherheit BA has 20.1 then. Technische
  Informatik, Systems Engineering, Medizinische Informatik, Embedded Systems, Games Engineering and Elektromobilität und autonomes Fahren fall below 20. No other programme comes in, and the
  masters do not change.
- **People who change their subject are not counted.** The official number has only people who study for the first time.
- No person has checked the list of the 62 or the flags.

## The changed kinds

| Kind | Programmes, full-time | New to OTH | |
|---|---|---|---|
| Kommunikationsdesign MA (added) | 12 | 16.0 | leaves |
| Bioinformatik MA (added) | 11 | 11.8 | leaves |
| Technische Informatik MA (added) | 10 | 11.1 | leaves |
| Elektrotechnik MA (joined) | 69 | 10.3 | leaves |

By the exact title rule, Technische Informatik MA has 10 and Bioinformatik MA 11 full-time programmes. STEP2.md said about 13 for both.

## For step 4

16 of the 20 programmes were already compared with EMI's modules. Four were not: Online-Medien BA, Medienmanagement BA, Elektrische Energiesysteme BA and Elektromobilität BA. If one of them
could come first, Soma sees it in step 4.

A second, independent reading was planned for eight programmes. Two of them have left: Informatik BA and Data Science BA. Six are left.
