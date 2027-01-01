# Step 5: will there be jobs in 2035?

Rule: [RULES.md](RULES.md), section 14, saved in Git before the forecast was opened (commit `4606ca5`). Code: `python -m programme_steps.step5 links`, `python -m programme_steps.step5_forecast`, `python -m programme_steps.step5`.
Files: [links from programme to jobs](step5_links.csv), [numbers of the forecast](step5_jobs.csv), [notes with sources](step5_notes.csv), [all 62 programmes](results/step5_programmes.csv), [the ten programmes](results/step5_ten.csv).

**Result: 5 of the 10 programmes lead to jobs that grow until 2035 ("strong"), 4 to jobs that shrink a little ("medium") and 1 to jobs that shrink more than all jobs together ("weak").**
This is not the ranking. Step 6 puts the jobs and the students together.

| Programme | Jobs 2025 to 2035 | Points (1 to 5) | Word | Unemployed today (2025) | AI: tasks a computer could do |
|---|---|---|---|---|---|
| Embedded Systems BA | +8.6 % | 3.63 | **strong** | 3.5 % | 67 % (medium) |
| Visual Computing MA | +4.8 % | 2.86 | **strong** | no data | 78 % (high) |
| IT-Sicherheit BA | +4.2 % | 2.72 | **strong** | 3.5 % | 62 % (medium) |
| Digital Engineering MA | +2.2 % | 2.33 | **strong** | 4.6 % | 50 % (medium) |
| Medien und Kommunikation BA | +1.1 % | 2.10 | **strong** | no data | 38 % (medium) |
| Film BA | −0.8 % | 1.70 | **medium** (not firm) | no data | 20 % (low) |
| Online-Medien BA | −1.1 % | 1.65 | **medium** | 4.8 % | no data |
| Medienmanagement BA | −1.1 % | 1.65 | **medium** | 4.8 % | 50 % (medium) |
| Systems Engineering BA | −1.4 % | 1.59 | **medium** | 2.5 % | 64 % (medium) |
| Elektrische Energiesysteme BA | −3.1 % | 1.25 | **weak** | 4.6 % | 72 % (high) |

- **All jobs in Germany together: −2.8 %.** Average unemployment of people in jobs for graduates: 3.3 %.
- Only the second column gives points. The last two columns are notes.
- "Not firm": the older forecast of 2024 gives a different word. This is only Film BA (+4.0 % in the older forecast).

## How one number is made

Example Embedded Systems BA. The forecast says how many people will work in a job group:

| Jobs | Share | 2025 | 2035 | Growth | Part |
|---|---|---|---|---|---|
| Informatik | 50 % | 346,000 | 399,000 | +15.3 % | +7.7 |
| Elektrotechnik | 30 % | 581,000 | 574,000 | −1.2 % | −0.4 |
| Softwareentwicklung | 20 % | 388,000 | 413,000 | +6.4 % | +1.3 |
| **Together** | | | | | **+8.6 %** |

Points: the lowest of all 62 programmes is −4.3 % (Mechatronik MA) and gets 1, the highest is +15.3 % (for example Medizinische Informatik BA) and gets 5. So +8.6 % gives 1 + 4 x (8.6 + 4.3) / (15.3 + 4.3) = **3.63**.

## The links

The official list of job titles decides, not we. The share is fixed by the number of groups.

| Programme | Jobs (one title from the official list) |
|---|---|
| Embedded Systems BA | 50 % Informatik (Embedded-Systems-Entwickler/in); 30 % Elektrotechnik (Ingenieur/in - Elektrotechnik (Elektronik)); 20 % Softwareentwicklung und Programmierung (Software-Ingenieur/in) |
| Visual Computing MA | 50 % Technische Mediengestaltung (Computervisualist/in); 30 % Informatik (Medieninformatiker/in); 20 % Softwareentwicklung und Programmierung (Software-Ingenieur/in) |
| IT-Sicherheit BA | 60 % IT-Netzwerktechnik, IT-Koordination, IT-Administration und IT-Organisation (Cyber-Security-Consultant); 40 % Softwareentwicklung und Programmierung (Software-Ingenieur/in) |
| Digital Engineering MA | 50 % Mechatronik und Automatisierungstechnik (Ingenieurinformatiker/in - Prozeß-/Automatisierungstechnik); 30 % Informatik (Ingenieurinformatiker/in); 20 % Elektrotechnik (Ingenieur/in - Elektrotechnik (Elektronik)) |
| Medien und Kommunikation BA | 50 % Werbung und Marketing (Diplom-Kommunikationswirt/in (Uni)); 30 % Öffentlichkeitsarbeit (PR-Berater/in); 20 % Redaktion und Journalismus (Content-Manager/in) |
| Film BA | 50 % Theater-, Film- und Fernsehproduktion (Filmemacher/in); 30 % Veranstaltungs-, Kamera- und Tontechnik (Kameramann/-frau); 20 % Technische Mediengestaltung (Filmdesigner/in) |
| Online-Medien BA | 60 % Verlags- und Medienwirtschaft (Multimedia-Projektmanager/in); 40 % Werbung und Marketing (Onlinemarketing-Manager/in) |
| Medienmanagement BA | 60 % Verlags- und Medienwirtschaft (Medienwirt/in / Medienmanager/in); 40 % Werbung und Marketing (Onlinemarketing-Manager/in) |
| Systems Engineering BA | 50 % Technische Produktionsplanung und -steuerung (Ingenieur/in - Systems Engineering); 30 % Mechatronik und Automatisierungstechnik (Mechatronikingenieur/in); 20 % Elektrotechnik (Ingenieur/in - Elektrotechnik (Elektronik)) |
| Elektrische Energiesysteme BA | 60 % Energietechnik (Elektroingenieur/in - Energietechnik); 40 % Elektrotechnik (Ingenieur/in - Elektrotechnik (Elektronik)) |

Two links of the earlier version were wrong and are corrected. Film BA: −1.7 % before, −0.8 % now. Visual Computing MA: +8.3 % before, +4.8 % now.

## The job groups

Forecast of BIBB and IAB 2026, people who work in Germany, in thousands.

| Job group | 2025 | 2035 | Growth |
|---|---|---|---|
| all jobs in Germany | 45,982 | 44,676 | −2.8 % |
| Technische Mediengestaltung | 188 | 184 | −2.1 % |
| Mechatronik und Automatisierungstechnik | 140 | 134 | −4.3 % |
| Energietechnik | 489 | 468 | −4.3 % |
| Elektrotechnik | 581 | 574 | −1.2 % |
| Technische Produktionsplanung und -steuerung | 639 | 641 | +0.3 % |
| Informatik | 346 | 399 | +15.3 % |
| IT-Netzwerktechnik, IT-Koordination, IT-Administration und IT-Organisation | 267 | 274 | +2.6 % |
| Softwareentwicklung und Programmierung | 388 | 413 | +6.4 % |
| Werbung und Marketing | 547 | 554 | +1.3 % |
| Öffentlichkeitsarbeit | 49 | 50 | +2.0 % |
| Verlags- und Medienwirtschaft | 37 | 36 | −2.7 % |
| Redaktion und Journalismus | 157 | 156 | −0.6 % |
| Theater-, Film- und Fernsehproduktion | 37 | 37 | +0.0 % |
| Veranstaltungs-, Kamera- und Tontechnik | 72 | 71 | −1.4 % |

## What we must say openly

1. **The forecast counts everybody in a job group, also people without a degree.** For Energietechnik this matters a lot: about 489,000 people work in this group, but only about 14,000 in jobs at the level of a degree. So "weak" for Elektrische
   Energiesysteme BA is mostly about people without a degree, for example electricians, and not about engineers. (The two numbers come from different statistics, so this is only a rough picture.)
2. **IT security has no own group.** It is counted with networks and administration.
3. **Small groups are rounded.** Film, Online-Medien and Medienmanagement can be a little above or below zero (−2.7 % to +1.0 % for Film BA). So their word is not exact.
4. **Online-Medien BA and Medienmanagement BA have the same link**, so they have the same points. Online-Medien BA and Digital Engineering MA have no own job title.
5. **The main forecast has no big AI change in it.** The AI number says which tasks a computer could do today, not how many jobs will be lost.
6. **The job market for graduates is weaker today than some years ago.** The reports name no shortage for graduates in software, electrical engineering or production planning any more. For Visual Computing MA there is no unemployment rate, but its job group had
   5,547 unemployed people and only 166 reported free jobs at the end of 2024. This group is graphic, communication and photo design, so most of these people did not study Visual Computing.
7. **7 of the 9 programmes behind "Elektrische Energiesysteme BA" teach building technology.** The name fits only a part of this kind.
8. **No person has checked the links yet.** And I knew some job numbers before, see RULES.md, section 14.

## Checks

| Check | Result |
|---|---|
| Every forecast number read with two programs (20 rows, two forecasts) | all the same |
| The numbers of the forecast 2026 that were already stored | all the same |
| Every job title is in the official list, in the right group, at the level of a degree or specialist | yes |
| Rule and links saved before the forecast was opened | yes, commit `4606ca5` |
| Automatic tests | passed |

## Sources

- Forecast: BIBB and IAB, QuBe project, ninth wave 2026 and eighth wave 2024, reports by job group (file and page in [step5_jobs.csv](step5_jobs.csv)).
- Job titles: Bundesagentur für Arbeit, list of job titles, KldB 2010.
- Today: Bundesagentur für Arbeit, [Akademikerinnen und Akademiker](https://statistik.arbeitsagentur.de/DE/Navigation/Statistiken/Themen-im-Fokus/Berufe/Akademikerinnen/Berufsgruppen-Nav.html), August 2026.
- AI: IAB, [Job-Futuromat](https://job-futuromat.iab.de/), read on 1 January 2027.
