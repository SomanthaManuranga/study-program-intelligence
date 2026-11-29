# Decision log

## 2026-10-14: Faculty

Decision: Elektrotechnik, Medien und Informatik (EMI).
Reason: specified in the project brief.
Decided by: team.

## 2026-10-14: Degree levels

Decision: bachelor and master, analysed separately, then compared.
Reason: the project brief asks for both.
Decided by: team.

## 2026-10-14: Data sources

Decision: publicly available sources only. No primary survey and no internal OTH data.
Reason: the project brief specifies publicly available data.
Consequence: capture is estimated from public data and stated as a limitation.
Decided by: team.

## 2026-10-14: Geography

Decision: all of Germany for demand and competition; capture estimated regionally for bachelor and nationally for master.
Reason: national data shows whether the field is growing; capture depends on location, because most bachelor students choose a university near home.
Decided by: team.

## 2026-10-14: GENESIS scope

Decision: download 11 GENESIS tables for 2005 to 2025 (winter semesters / examination years); state-by-subject tables for Bavaria only, national figures from Germany-level tables.
Reason: token logins cannot start background jobs; Bavaria plus Germany covers the regional and national views.
Consequence: summer-semester entrants are not included; stated as a limitation.
Decided by: team.

## 2026-10-14: Competitor data source

Decision: retrieve programme listings from the Bundesagentur fuer Arbeit study search API (rest.arbeitsagentur.de/infosysbub/studisu), which publishes Hochschulkompass data. No automated access to hochschulkompass.de search pages (blocked by its robots.txt).
Reason: structured, complete programme data; the API has no published terms of use, which the team accepts for this academic project.
Safeguards: programme data only (no personal data), 2-second delay between requests, raw replies cached and not redistributed, source cited as Hochschulkompass via BA Studiensuche with retrieval date.
Decided by: team (Somantha Manuranga).

## 2026-10-15: Catalogue coverage
Decision: use the hand-curated EMI portfolio (configs/oth_portfolio.yaml, from the EMI faculty page) for all overlap checks.
Reason: 2 of 14 active EMI programmes (AI for Industrial Applications M.Sc., KI International B.Sc.) are not listed in Hochschulkompass/Studiensuche; an institution-only API query is rejected (HTTP 400).
Consequence: the national competitor catalogue may also miss very new programmes elsewhere; stated as a limitation.
Decided by: team.

## 2026-10-15: Kill rule 1 applied
Decision: drop embedded/cyber-physical master (88 % of core topics already in IT und Automation) and the part-time AI master (already offered by AI for Industrial Applications). Keep cybersecurity bachelor and master; keep robotics + AI bachelor as comparison case (50 %, at threshold).
Evidence: docs/overlap_test.md, configs/overlap_test.yaml.
Decided by: team.

## 2026-10-15: Job-ad data and search interest
Decision: count open job ads from the BA Jobsuche API (rest.arbeitsagentur.de/jobboerse/jobsuche-service) by keyword and region; download Google Trends CSVs by hand from trends.google.com.
Reason: Destatis has no separate subject for cybersecurity, so demand and outlet need independent signals; the Python Trends library (pytrends) is no longer reliable.
Safeguards: totals only (no ad content or personal data stored beyond the first result page, kept locally), 2-second delay, snapshot date recorded; Trends settings (terms, region, period, category) recorded with each download.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Google Trends method
Decision: use one download per comparison with "Informatik Studium" as anchor; report shares of the anchor by year (January-October), never absolute levels; treat 2022-01-01 (Google data-collection change) as a break.
Reason: Trends values are relative per download; absolute search volume for "Informatik Studium" fell while Destatis first-year numbers stayed flat, so levels reflect search behaviour, not students.
Consequence: Trends is a supporting leading indicator for Claim A, not a demand count. Bavaria not downloaded (too sparse).
Decided by: team.

## 2026-10-17: Google Trends check without the anchor
Decision: add a second download with the five specialist terms only (Cyber Security Studium, Cybersecurity Studium, IT Sicherheit Studium, Kuenstliche Intelligenz Studium, Robotik Studium; same settings) as a resolution check; the first term is the reference for ratios, not an anchor.
Reason: with "Informatik Studium" in the download the specialist terms were 0-7 on the 0-100 scale with 30-51 % zero months.
Consequence: both downloads give the same rank order since 2022 (cyber > KI > Robotik > IT Sicherheit). Reading corrected: cyber search interest rose 2018-2022 and is a plateau since 2022; its rising share of the anchor after 2022 comes from the anchor falling.
Decided by: team.

## 2026-10-17: Precision check of the theme rules (Step 38)
Decision: check the title keyword rules (analysis/themes.py, title match as used for the supply counts in analysis/first_look.py) by hand on bachelor and master offers in data/processed/programmes.csv. Sheet built by analysis/theme_check.py (seed 20261017) -> data/interim/theme_labels.xlsx, 110 rows:
- all 70 programmes whose title matches the cybersecurity rule (census instead of a sample, so the competitor count becomes exact);
- random samples of title matches: 10 robotics (of 43), 10 ai_data (of 274), 5 embedded_iot (of 21), for precision;
- miss check: 15 programmes (5 per theme) whose title matches none of cybersecurity/robotics/ai_data but whose content text matches one of them (pools: 139 / 125 / 329), to find specialised programmes the title rules miss.
Label per row: is this a specialised programme of the theme (main focus or a named track in the title)? y / n / ?.
Reason: the competitor counts in Claim B depend on the rules; precision was so far only checked informally. A random untagged sample would almost never contain a missed programme, so the miss check targets near-misses.
Limitation: content is the short Studiensuche teaser (max ~400 characters); the miss check estimates whether misses exist, not the full miss rate.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Theme-rule check results, exact cyber count, secondary competitors (Step 38)
Decision: (1) Labels in data/interim/theme_labels_EN.xlsx were proposed by Claude (AI) with an English summary of each content text and reviewed row by row by a team member, who agreed with all 110; this is reported in the method. (2) Keep all theme rules unchanged: precision cybersecurity 94 % (66/70), robotics 90 % (9/10), AI/data 100 % (10/10), embedded/IoT 100 % (5/5), all >= 80 %; 0 of 15 near-misses were specialised programmes. (3) Count dedicated cybersecurity programmes as distinct programmes: drop the 4 false matches (rows 40, 43, 46, 48) and merge 3 duplicate pairs (HS Niederrhein B.Sc. and M.Sc. Teilzeit/Vollzeit; shared online B.Sc. IT-Sicherheit at TH Brandenburg/Ostfalia) -> 31 BA / 32 MA in Germany, 5 / 6 in Bavaria, 4 / 6 within 150 km. Saarland's English/German cyber bachelors and TH Lübeck's online bachelor are kept as separate (to verify; not near OTH). (4) Count secondary competitors automatically: general programmes whose title does not match the theme but whose "Schwerpunkte" list names it (same rules; "security printing" excluded; variants of one programme counted once).
Reason: the competitor count enters Claim B and the MCDA; variants and non-IT "security" titles inflated it. General programmes with a focus area compete for the same students but are not dedicated programmes, so they are reported separately rather than added.
Consequence: OTH's own Medieninformatik and Industrie-4.0-Informatik list "Informationssicherheit" as a focus area; the incrementality test must cover them. Secondary counts are lower bounds (focus areas come from a ~400-character teaser).
Decided by: team (Somantha Manuranga).

## 2026-10-17: Competitor module handbooks (Step 39)
Decision: collect the current module handbooks of the 10 dedicated cybersecurity programmes within 150 km of OTH (docs/theme_precision.md) plus the TH Mannheim master "Technische Informatik - Security und Industrial Internet of Things" (244 km) as a benchmark, because it is the only one with an industrial/OT security focus like our master idea. Download only public PDFs that robots.txt allows, 3 s delay after every request (incl. robots.txt), contact User-Agent, non-PDF replies rejected; every file recorded with URL, retrieval time, version (title page) and SHA-256 in docs/competitor_modules_manifest.json. Anything blocked or not found is not worked around but listed in docs/manual_downloads.md for manual download.
Result: 6 of 11 downloaded (FAU BA, THI BA, THI MA Cloud Applications und Security Engineering, TH Deggendorf MA, THWS BA, HDBW MA); 5 manual (TH Deggendorf BA: host of the found link does not resolve; THI MA Cyber Security Engineer, THI MA Sociotechnical Cybersecurity, HS Aalen MA Cyber Security, TH Mannheim MA: no public handbook found). URLs found by web search.
Caveat: THI MA Cloud Applications handbook is "Stand 28.09.2023"; an SPO is used only as a fallback where no handbook exists.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Competitor handbooks, second round (Step 39)
Decision: official university URLs supplied by Soma are used with the same downloader rules. A third-party mirror (StudyCheck) is acceptable only for a document the university does not publish, labelled as a mirror. robots.txt is read with Python's robotparser (first match); where a file's rules conflict (static.studycheck.de: Disallow / and *.pdf, Allow /media/), it is treated as blocked and left to manual download.
Result: TH Deggendorf BA downloaded from th-deg.de; TH Mannheim handbook blocked by robots.txt (Disallow /fileadmin/) -> manual; Aalen SPO 511 link returns 404 -> manual; THI Sociotechnical Cybersecurity marked "no published handbook" (SPO notice has no module list, checked by Soma).
Decided by: team (Somantha Manuranga).

## 2026-10-17: Competitor handbooks closed (Step 39)
Decision: (1) TH Mannheim: the handbook PDF stays blocked (robots.txt Disallow /fileadmin/); the module tables of "Schwerpunkt Security" and "Schwerpunkt Industrial Internet of Things" are taken from the programme page, which robots.txt allows (transform/thm_modules.py; term = WS/SS offered, not semester number). (2) HS Aalen: use the two current module lists (Pflicht-/Wahlpflichtmodule, Stand 02.03.2026); names only, no module content. The page's "Modulhandbuch SPO 511" link is the Data Science und Business Analytics handbook (title page checked), so it is not used and its local copy was deleted. (3) THI Cyber Security Engineer: "no official handbook"; the StudyCheck mirror is skipped.
Consequence: of 11 programmes, 7 have full module descriptions, 2 only module names (Aalen, Mannheim), 2 none (THI Cyber Security Engineer, THI Sociotechnical Cybersecurity). The gap analysis must weight or flag programmes by how much text exists.
Decided by: team (Somantha Manuranga).

## 2026-10-17: One module table from all handbooks (Step 40)
Decision: build data/interim/modules.csv with transform/modules.py from 7 competitor handbooks, 6 EMI handbook files (8 EMI programmes; Industrie-4.0-Informatik and Medieninformatik share one handbook, modules assigned by section) and the names-only sources (HS Aalen module lists, TH Mannheim programme page). Module list = each handbook's table of contents in order; titles are found forward in the body by letters/digits only (robust to line breaks, hyphenation, bilingual headings); TOC page numbers are not used (several EMI handbooks restart numbering). Headers/footers are removed only as the repeated top/bottom block of a page, so field labels stay. Second pass for EMI layouts: a second "Modul-ID" block inside one module marks a module missing from the TOC. "siehe Seite N" pointers take the text of the referenced module; empty TOC group headings are dropped.
Result: 382 handbook modules + 1 cross-reference + 42 names-only rows (452 programme-module rows). Every TOC entry found; 2 modules not in the KI M.Sc. TOC added (Advanced Deep Learning, Modellbasierte Entwicklung); 3 group headings dropped; 0 texts under 200 characters; ECTS missing for 6 modules (5 KI B.Sc. where the handbook cell has no number, THI Einführungsprojekt). Independent check: per-module field labels counted in each handbook agree (differences are label words in running text).
Limitations: the E&IT B.Eng. file describes only the 10 first-section modules (sections 3.2-3.6 are headings only) and is SPO 226B; SPO 222B is still missing. Module texts include the form fields; Step 41 strips them before comparing.
Decided by: team (Somantha Manuranga).
Check: Soma compared 10 random modules (seed 20261017) with the PDFs; title, ECTS and text correct in 10 of 10. Step 40 closed.

## 2026-10-17: Module gap analysis (Step 41)
Decision: (1) Embeddings: intfloat/multilingual-e5-base ("query: " prefix, symmetric task) on 200-word chunks, mean-pooled; chosen over paraphrase-multilingual-MiniLM-L12-v2, which truncates at ~128 tokens. Embeddings are centred per handbook (each handbook's mean subtracted): raw e5 cosines are compressed (~0.9 for unrelated pairs) and every handbook has a house style. (2) Cross-check: character 3-5-gram TF-IDF (chosen over word TF-IDF by reference-set AUC, 0.75 vs 0.67; robust to German compounds). (3) Thresholds by Youden's J at the best-match level (per competitor module: best score among same-topic EMI modules vs among other-topic ones; topic groups from titles). Pair-level calibration had labelled 100 % as covered, because the best of ~150 candidates nearly always exceeds a pair threshold. (4) Literature sections are cut only at headings, not at the word "Literatur" in running text (this had removed most of the EMI content). (5) CyBOK areas by ordered title rules, else OT flag -> Cyber-Physical Systems Security, else embedding fallback (103 of 111 security modules by title rule). (6) Headline: ECTS-weighted share of security / general ECTS covered, median over competitor programmes.
Validation: Soma's hand check of 20 pairs (10 near the threshold, 5 clearly covered, 5 clearly gap): e5 16/20 correct, TF-IDF 14/20. All 4 e5 errors are "advanced competitor module matched to an EMI basics module" (pairs 7, 8, 13, 15), so e5 overestimates coverage; the 31 % (bachelor) / 39 % (master) headline is an upper-end estimate. Agreement between the methods is 74 %, below the 80 % target set for this step.
Decision on the missed target (Soma, option a): e5 is the headline because it is better validated by hand; TF-IDF (47 % / 45 %) is reported as a sensitivity range. The 80 % agreement target is not treated as a hard gate.
Result: EMI covers ~31 % of a typical cyber bachelor's security ECTS (range 18-39 %) and ~71 % of its general foundations; missing core: penetration testing/auditing, forensics, security operations/incident response, software security, management, law, human factors. TH Deggendorf already teaches OT/industrial security (BA and MA). Details: docs/evidence_fit_modules.md.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Catchment data and method (Step 42)
Decision: (1) Data source: Bayerisches Landesamt für Statistik, Statistische Berichte B I/II 1 j (Tabelle 5: school leavers by general-education qualification and county), public PDFs via the Statistische Bibliothek, report years 2014-2018 and 2020-2024 (2019 edition not in the archive). Not used: Regionaldatenbank (robots.txt "Disallow: /", all automated access) and the GENESIS-Online Bayern API (account registered by Soma; login works with credentials as form fields, but table/catalogue services return error 15 "not entitled", i.e. no web-service rights for this account). (2) Parsing by the table's own arithmetic (row subtotals; counties sum to Bezirk, Bezirke to Bavaria; rows with several valid splits resolved by these sums). (3) Groups: Gymnasium Abitur, FOS/BOS (Fachhochschulreife + Hochschulreife from vocational schools), combined. (4) Catchment geometry: population-weighted county centres (Destatis GV-ISys 30.06.2026), straight-line distance; OTH = nearer of Amberg/Weiden; competitors = locations of their cybersecurity programmes (TH Deggendorf, TH Ingolstadt, nearer of FAU Erlangen/TH Nürnberg); own pool = counties closer to OTH than to all three; sensitivity with OTH Regensburg. (5) Forecast = 2023/24 values x KMK Dok. 251 index for Bavaria; sensitivity: the region's own trend gap continued.
Reason: county-level data with both Abitur and FOS/BOS for 10 years, from an official public source that allows automated download; the overlap test answers whether OTH has its own pool now that OT security is not a differentiator against TH Deggendorf.
Result: own pool ~5,500 qualified leavers a year (10.1 % of Bavaria; 3,800 without Regensburg), -19 % since 2013/14 (Bavaria -13.5 %); 91 % of OTH's 100-km catchment is closer to OTH than to TH Deggendorf, only 42 % closer than to Nuremberg/Erlangen; G9 gap 2024/25 halves the pool for one year. Details: docs/evidence_catchment.md.
Limitations: counts by school location; 17 non-Bavarian counties within 150 km not covered (Regionaldatenbank blocked).
Decided by: team (Somantha Manuranga).

## 2026-10-17: GENESIS-Online Bayern retest and correction (Step 42)
Correction: the Step 42 entry said the registered account "logs in with credentials as form fields, but has no web-service rights". That was wrong: with form fields the server ignores the credentials and logs in as the guest ("Username": "GAST"); the guest gets error 15 on every data/catalogue service. The account itself was never tested with a correct password (the password in .env was wrong at the time).
Retest after Soma corrected the password (once, as agreed): credentials as form fields -> guest, error 15; credentials in the HTTP headers (the documented way) -> no reply within 60 s (request timed out), as already observed in Step 42.
Decision: leave Step 42 as it is (PDF reports B I/II 1 j; 2018/19 stays a gap year). No further API attempts; if the API is needed later, ask genesis-online@statistik.bayern.de whether registered accounts have web-service access.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Regional labour market, lean version (Step 43)
Decision (Soma): keep Step 43 lean. (1) Use the Bavarian employment reports A VI 5 - Teil 1 (30.06.2019, 30.06.2023; public PDFs via the Statistische Bibliothek) for IT occupations (KldB 2010 main group 43) Bavaria-wide. (2) Drop the county-level ICT-sector table (Tabelle 9): two parsing attempts timed out (facing-page layout); stated as a limitation. (3) Skip the BA occupation-by-county tables (only behind /SiteGlobals/ download forms, disallowed by robots.txt; Crawl-delay 30 is now honoured by ingest/documents.py). (4) Shortage status from the BA Fachkräfteengpassanalyse 2025 (Germany). (5) Second Jobsuche snapshot.
Result: IT occupations in Bavaria +23.8 % (2019-2023), with academic degree +34.3 % (academic share 48.5 % -> 52.6 %); Informatik (4310) again a shortage occupation at specialist level in 2025, software development no longer at expert level; job-ad counts stable between 15 and 17 Oct (median change 1.4 %), Bavarian security shares unchanged. Details: docs/evidence_outlet_jobs.md.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Staff and labs fit (Step 44)
Decision: (1) Step order swapped (Soma): Step 44 = staff & labs fit, Step 45 = international benchmarks (lean). (2) Teaching capacity from module responsibility in the EMI module handbooks; labs and institutes from public OTH pages found via the sitemap (robots.txt respected, 3 s delay, manifest docs/oth_web_manifest.json). (3) Person pages not read: OTH's robots.txt blocks AI crawlers (GPTBot) from /hochschule/ueber-uns/personen/; we follow that intent although our user agent is not named, and also skip professors' personal microsites. (4) Teaching load 18 SWS per semester for HAW professors (§ 4 AVBayHIG, version 13.02.2023, valid from 01.03.2026); 15 SWS effective as sensitivity. (5) New load = uncovered security ECTS of a full-time competitor bachelor (40-52) x 4/5 SWS + 8 SWS lab groups.
Result: ~4 EMI professors teach security today (information security, cryptography, network security, AI security) and ~4 the industrial/embedded side; gaps in pentesting, forensics, SOC, malware need new staff; OT and software security partly covered; law/governance via teaching assignments. New bachelor load 40-50 SWS/year = 1.1-1.7 professorships -> estimate 2 new professorships + 1 lab engineer + a security lab. Details: docs/evidence_fit_staff.md.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Neutral labels instead of professors' names (Step 45)
Decision (Soma): the repository shows no names of EMI professors; docs/evidence_fit_staff.md uses neutral labels (Prof. A-N with their area) and module titles, keeping the evidence (module responsibilities, counts). Checked with git grep: no names left in tracked files except the course supervisor in CLAUDE.md (project metadata, not evidence). Remaining: the git history (commit eb1bdb8, pushed) still contains the names; rewriting published history was not done (only on explicit request). Local git-ignored data (data/interim/modules.csv, reports/) keep the handbook text as source material.
Decided by: team (Somantha Manuranga).

## 2026-10-17: International benchmarks, lean (Step 45)
Decision: 4 programmes with public curriculum structure: USTP St. Pölten IT Security (BSc, full module list), FH OÖ Hagenberg Sichere Informationssysteme (BSc, module groups), Hochschule Luzern Information & Cyber Security (BSc, module categories), Abertay Ethical Hacking (BSc Hons, frame only). OT-focused programme: none usable (ECAM LaSalle: no ECTS/modules published; Turku UAS Cyber Security and IoT: robots.txt blocks its study guide, skipped; elsewhere ICS/SCADA security is a master topic or a single course); OT reference = TH Deggendorf (Step 41) and HSLU's product-security core modules. Draft OTH bachelor in the verified Bavarian HAW format (7 semesters, 210 ECTS, practical semester 5; BayHIG Art. 77 Abs. 3, RaPO § 2 Abs. 2, HAW regulations): 45 ECTS new by new staff (consistent with 2 new professorships, Step 44), 10 ECTS teaching assignments, 110 ECTS reused/adapted EMI modules, 45 ECTS practical semester and thesis formats; security share 36 %.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Phase 3 plan and demand forecast (Step 46)
Decision: Phase 3 = Steps 46 (demand forecast), 47 (capture model), 48 (cannibalisation), 49 (MCDA + Monte Carlo), each with a Done-when (CLAUDE.md). Step 46: Destatis first-years 2005-2025 (winter semesters) for Informatik and a cyber proxy (Informatik + Technische Informatik + Computer- und Kommunikationstechniken; Destatis has no cyber subject), Germany and Bavaria, trained to 2024 (2025 = Bavarian G9 transition). Models naive, drift, damped-trend ETS; rolling-origin backtests from 2012, h = 1-5, MASE. KMK Dok. 1 (table 5.1) only as a growth index (state-run HEIs, study year), not as levels; the constant-share model can only be checked with actual totals (conditional). Reporting: conservative = KMK scenario (constant share), upside = drift with 80 % band from empirical backtest errors, central = midpoint (stated as a planning value).
Result: drift best in all series (mean MASE 1.0-1.9 vs naive 2.5-3.5); constant share worst (3.8-4.3) because the Informatik share rose; drift under-forecast in 62-80 % of backtest errors. Bavaria cyber proxy: conservative 5,057 / 5,519, upside 6,019 / 6,922, central ~5,540 / 6,220 (2030 / 2035); 2024: 4,936. Cross-check: KMK Bavarian school leavers 2023 (54,773) match the Step 42 parse (54,771). Details: docs/evidence_forecast.md.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Capture model (Step 47)
Decision: (1) Calibrate distance decay on real flows: Bavarian report "Studierende an den Hochschulen in Bayern" WS 2024/25, Tabelle 5 (students of 17 state HAWs by Regierungsbezirk of entrance qualification), doubly-constrained gravity model, beta by lowest SRMSE (best 1.6, R2 0.95; 1.3-1.95 within 10 %). (2) The absolute demand side (qualified leavers x cyber-proxy rate 9.0 % x dedicated-cyber share 3.9-12.6 %) fails the check (THI implied 59-173 vs planned capacity 25), so only relative capture is used, anchored on real intakes: THI capacity 25 (official, likely >= intake; low) and TH Deggendorf ~60 (one student review, weak; high); central = geometric mean (a choice). Secondary competitors (focus areas, Step 38) as sensitivity w = 0/0.5/1. (3) Ramp-up 60/80/100 % (assumption). (4) Minimum viable cohort: no Bavarian rule found; assumption 20, THI's 25 as reference. (5) Step 46 central value restated as a chosen midpoint, not a model output.
Result: OTH draws 0.65-0.86 x THI and 1.20-1.28 x Deggendorf (stable). OTH Cyber B.Sc. steady state: low 21, central 39, high 75 first-years (year 1: 12 / 24 / 45). Viable in central/high, borderline in low. OTH programme-level intake not public (only engineering sciences 452 first-years, WS 2024/25). Next best evidence: actual cyber intakes from THI/TH Deggendorf.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Cannibalisation and regional benefit (Step 48)
Decision: (1) Split the new programme's students with the Step 47 Huff model (with vs without the new OTH programme): (a) from OTH's existing programmes, (b) from other universities (net new), (c) from OTH's own pool whose baseline choice was outside the region (regional benefit, part of b). OTH's Industrie-4.0-Informatik/Medieninformatik enter as security-focus alternatives at weight 0.5/1; beta 1.3/1.6/1.95. (2) Threshold: kill rule 1 (more than 50 % of core modules in one OTH programme at the same level; docs/kill_rules.md, set 14 Oct 2026 before scoring). kill_rules.md has no cannibalisation threshold and none is added after scoring started; cannibalisation enters the MCDA via the student-demand criterion ("includes the new-to-OTH share", configs/analysis.yaml). (3) Public data only (Soma: no intake figures from universities); the Step 47 low/central/high range is carried forward in data/interim/capture_scenarios.csv for the Step 49 Monte Carlo.
Result: (a) 14-27 %, (b) 73-86 %, (c) 13-16 % of gross. Net new first-years low 15.3 / central 32.0 / high 64.4; stress test with 50 % cannibalisation 10.5 / 19.5 / 37.5. Kill rule 1 passed (2 of 15 core security modules = 13 % in Industrie-4.0-Informatik; module-level coverage <= 28 %).
Decided by: team (Somantha Manuranga).

## 2026-10-17: Ranking of the shortlist, MCDA + Monte Carlo (Step 49)
Decision: (1) Against evidence asymmetry (Soma), the Step 47/48 capture + cannibalisation model is run unchanged for the Robotics+AI B.Sc. and the Cyber/OT M.Sc. (analysis/options.py; reproduces Step 48 for the cyber B.Sc.). Robotics: competitors from the robotics theme in the catalogue (title = dedicated, focus areas = w); from OTH = KI B.Sc., E&IT and Mechatronik und digitale Automation (IT und Automation is a master and is used for the master only). Master: hand-checked cyber masters within 150 km; from OTH = AI for Industrial Applications and IT und Automation; origins = Bavarian state HAWs (Tabelle 5). (2) Anchors: robotics has no verified public intake figure (THI Robotik handbook host does not resolve / 404, TH Augsburg 404, Kempten no figure; no workaround) -> assumed comparator intake 20-60 with the range over all model variants; master: THI CASE capacity 30, high = low x cyber B.Sc. spread (assumption). (3) Score sheet configs/scores.yaml proposed by Claude, reviewed by Soma, who changed: robotics fit and feasibility to 2/3/5 and added the rule "weak evidence widens the range, it doesn't raise the centre" (docs/kill_rules.md); robotics labour from the BA Engpassanalyse 2025 (Mechatronik/Automatisierung not named in the published top-10 lists; Elektrotechnik and technical R&D are specialist-level shortages) plus the local job signal -> 3/3.5/4.5. (4) Monte Carlo: Dirichlet weights (10,000, concentration 50, seed 42); one common capture-model draw per iteration for all options (Soma: shared anchor error must not flip the ranking at random); other scores independent triangular. Robotics with 50 % cannibalisation reported as a full scenario. Anchors for criteria other than demand written in Step 49, after evidence collection, before the ranking.
Result: Cyber B.Sc. P(rank 1) 87.8 % (robotics-50 % scenario 91.7 %; independent capture draws 82.5 %); first in every leave-one-criterion-out run except without demand (tie with robotics 49 % / 50 %). Second place open (master 52 % / robotics 37 % rank 2; master 73 % in the robotics-50 % case). Robotics evidence weakest (no anchor, fit/feasibility title-level). The 2/3/5 skew lifts the robotics mean; symmetric 1.5/3/4.5 gives 2.3 % instead of 6.9 %.
Decided by: team (Somantha Manuranga).

## 2026-10-17: Robotics fit/feasibility made symmetric (Step 49 correction; heading date corrected in Step 55, git 6c6138f 23:40)
Decision: robotics institutional fit and feasibility 1.5 / 3 / 4.5 instead of 2 / 3 / 5, so the range follows the rule "weak evidence widens the range, it doesn't raise the centre" (2 / 3 / 5 had a mean of 3.33). 2 / 3 / 5 kept as a sensitivity line.
Result: Cyber B.Sc. P(rank 1) 91.7 % (robotics 50 %: 93.2 %; skewed 2/3/5: 87.8 %); first in every leave-one-criterion-out run (lowest without demand 67.2 %, without labour 77.8 %). Master second (67 % rank 2), robotics last (72 % rank 3).
Decided by: team (Somantha Manuranga).

## 2026-10-18: Key numbers, shared figures, report outline (Step 50)
Decision: one build (python -m study_program_intelligence.report.build) generates reports/key_numbers.yaml, reports/figures/ and reports/final/outline.md. Every number used by report, slides and dashboard is defined once with its source doc; numbers from generated tables are read from data/interim, others are taken as stated in the evidence doc. Each number must occur verbatim in its source doc (no partial matches inside longer numbers; job-ad numbers matched against their full table row). Job-ad numbers use the snapshot shown in the evidence doc (15 Oct) until the 4 Dec freeze. Figures: matplotlib, one palette (options always in the same colour), source line on each figure. Outline numbers inserted from the key-numbers file; an unknown placeholder stops the build. Wording fixes in the outline: "drift is the best model in all four series" (not "every backtest"), no 2026/27 start (semester already running), master as follow-on marked as a proposal. reports/ stays git-ignored; the Step 51 draft source will live in docs/report/.
Result: 74 numbers, all found in their source docs; 7 figures; outline with sections 0-9 + appendix. Spot check of 12 numbers passed (Soma).
Decided by: team (Somantha Manuranga).

## 2026-10-18: Report draft (Step 51)
Decision: (1) Format per Soma: English, Markdown -> .docx/PDF via pandoc (pypandoc_binary in .venv; PDF via MiKTeX xelatex), author-year citations (docs/report/references.yaml, pandoc citeproc), ~20-25 pages + appendix; length, format and section order in docs/report/report.yaml. (2) Section texts in docs/report/ (committed) contain no typed numbers: every number is a {{key}} from reports/key_numbers.yaml, figures are {{fig:...}}, appendix tables {{table:sources}} / {{table:scores}} are generated; the build fails on an unknown placeholder or a typed number (percentages, decimals, thousands separators, integers >= 10 outside allowed patterns). (3) Additions by Soma: a selection-funnel section and figure early in the report (docs/evidence_funnel.md; git history shows weights and kill rules committed 14 Oct 16:35/16:37, before the first screening at 22:42), a "Use of AI tools" paragraph in the method section, section 10 proposals (master as follow-on, robotics as KI specialisation) labelled as team judgement. (4) Register repaired: configs/sources.yaml had unquoted colons (did not parse since Step 39) and lacked BA Studiensuche, BA Jobsuche and Google Trends; fixed and added. (5) Key numbers extended to 179 (method, funnel and claim-level numbers), all matched verbatim in their source docs. (6) Spot check: python -m study_program_intelligence.report.spotcheck draws 10 sentences with key numbers (seed 20261018) and shows the matched source text.
Weak point recorded in the funnel: automation, energy and medtech were not carried forward on 14 Oct without a separate written verdict (OTH already offers each theme).
Decided by: team (Somantha Manuranga).

## 2026-10-18: Dashboard (Step 52)
Decision: Streamlit dashboard in app/, local only (Soma: no deployment; data/ and reports/ stay git-ignored). No analysis of its own: every number is a key number (metrics carry their key and source doc), tables come from data/interim, and the ranking explorer calls analysis.ranking.simulate unchanged (base weights passed through exactly, changed weights normalised to sum 1). Checks: tests/test_dashboard.py (all 8 pages run; every metric equals its key number; explorer reproduces 91.7 / 6.0 / 2.3 %; demand weight 0 reproduces the leave-one-out 67.2 %; Reset restores the base). Same option colours as the report figures; the palette validator could not run (no Node.js), identity is always also given by text labels. Screenshots of all pages as presentation backup via headless Chrome with a throw-away profile (app/screenshots.py). README commands were checked against the module CLIs before this step (document lists need --out/--manifest).
Decided by: team (Somantha Manuranga).

## 2026-10-18: Reproducibility (Step 54)
Decision: one-command pipeline (python -m study_program_intelligence.pipeline) that runs the documented module commands as subprocesses in order, stops at the first failure, runs the tests and compares the new key numbers with the previous run. Downloads only with --ingest (cached files kept; a download list that ends with known gaps, e.g. the two dead anchor links, does not stop the run); job-ad snapshots only with --snapshot, because a snapshot adds dated data. Manual inputs are checked before the run: Google Trends CSVs, OTH module handbooks, and the hand-checked theme labels data/interim/theme_labels_EN.xlsx. The theme labelling sheet is rebuilt from the catalogue (fixed seed) only when missing, never overwritten. Tests (44): PDF number parsing, model building blocks (distances, gravity margins, forecasts, score mappings, Monte Carlo reproducibility), configs (parse, weights, score ranges incl. symmetric weak-evidence ranges, source register, citations), key numbers vs evidence docs, report number rules, dashboard.
Result: in-place rerun 19/19 steps + tests passed, 179/179 key numbers unchanged, no tracked file changed. Clean clone (committed code + data/raw + hand labels, no generated files): 20/20 steps + tests passed, 179/179 key numbers identical; the clone run found and fixed one gap (theme labelling sheet was not rebuilt). Not tested: re-downloading all sources (--ingest) from scratch, to spare the source servers; downloads are recorded in the manifests.
Decided by: team (Somantha Manuranga).

## 2026-10-18: Theme labels committed (Step 54 addition)
Decision (Soma): the 110 hand-checked theme labels of Step 38 are committed as docs/theme_labels.csv (all columns of the reviewed sheet, incl. the English explanations; .gitignore exception for this one file). analysis/theme_check.py reads the labels from there; the pipeline no longer treats them as a manual input. Reason: they are the team's own work and a required input of the rebuild; public programme titles only, no personal data. Check: reports/theme_check.md is identical before and after the switch except for the label-file path in its header (labels y 90, n 20; all results unchanged).
Decided by: team (Somantha Manuranga).

## 2026-10-14 (recorded 2026-10-18): Criteria, weights and kill rules
Decision: MCDA criteria and weights (configs/analysis.yaml: demand .30, labour .20, fit .20, feasibility .15, differentiation .10, regional .05) committed 14 Oct 16:35; kill-rule draft 16:37; final kill rules 1-5 incl. the 50 % overlap threshold 17:40 (docs/kill_rules.md), all before the first screening (22:42). Reason: fix the rules before any candidate is seen, so the winner cannot be chosen first. Recorded here in Step 55 because the log had no entry for it; dates from the git history.
Decided by: team (Somantha Manuranga).

## 2026-10-18: Use of AI tools (recorded; practice since 14 Oct)
Decision: the analysis code and the drafting of the evidence docs and the report were done with Claude Code (an AI coding assistant) under the team's direction. The choice of data sources, every method decision, the human checks (theme labels, module pairs, score sheet) and all final judgements are the team's; the report states this in Section 1 ("Use of AI tools"). Every statistic in the report is generated from reports/key_numbers.yaml and checked against its evidence doc. The Step 55 claim review was done by separate fresh-context AI reviewers that did not see the drafting conversation.
Decided by: team (Somantha Manuranga).

## 2026-10-18: Independent claim review (Step 55)
Decision: every statement in the report (sections 0-10, appendix), the dashboard texts and the README Result block was extracted into docs/review_claims.md (443 claims; python -m study_program_intelligence.report.claims) and judged by three fresh-context reviewer agents against the evidence docs (docs/review_verdicts_part1-3.md: supported / caveat / overstated / unsupported / wrong / n/a, each with a verbatim evidence quote). All 83 non-supported claims were reworded, given their source or removed; the merged table with the fix per claim is docs/review_verdicts.md. Evidence docs corrected where the reviewers found verifiable errors: evidence_funnel.md (final kill rules 17:40, not 16:37; robotics kept at stage 1 as a combined AI angle), evidence_fit_modules.md (TH Ingolstadt, not Deggendorf, is the nearest competitor with a cyber master), research_protocol.md (course brief recorded), sources.yaml (EMI handbooks and the studycheck review registered; HRK entry marked as used via BA Studiensuche). The 80 % robustness bar was set when the ranking results were reported (17 Oct), not before the run; the report now says so. Open for the team: the protocol requires that AI-related scores are checked by the second team member; this check is not recorded yet.
Decided by: team (Somantha Manuranga).

## 2026-10-18: Plain-English project summary (Step 57, preliminary)
Decision: a 10-15 page summary for readers without a data background, built by python -m study_program_intelligence.report.summary from docs/summary/*.md (config docs/summary/summary.yaml) to reports/final/project_summary.pdf, with the same placeholder system as the report (numbers only from reports/key_numbers.yaml; the build fails on typed numbers or unknown placeholders). A readability check (reports/final/summary_readability.md) counts sentence length (average <= 20, none over 30 words), technical terms used but missing from the glossary, and specialist words that must not appear. Every factual sentence was checked by a fresh-context reviewer agent (docs/summary_review_1-3.md, docs/summary_review.md); all non-supported sentences were fixed and rechecked. The PDF is committed (.gitignore exception) so readers without the pipeline can open it; it is rebuilt after the 4 Dec freeze. Reason: the course and the faculty need a version of the result that non-specialists can check and follow.
Decided by: team (Somantha Manuranga).

## 2026-10-19: Data-sufficiency audit before the freeze
Decision: docs/data_gap_audit.md approved as proposed. Collect before the freeze: G1 (demand proxy split by nationality, and by degree level for one year), G5 (written verdict for every theme group with the two existing funnel filters), G4 (share of students from outside Bavaria, LfStat tables 4 and 8) and G3 (time-boxed national benchmark of published cyber programme intakes, plausibility check only, not a new anchor). D1: figures that universities publish themselves count as public data and are allowed; figures obtained by request are not. D2: a direct request to THI / TH Deggendorf or a custom LfStat tabulation stays a recommendation for OTH, not something the project does. D3: the nationality split is added as a fact and a sensitivity in the demand evidence and the limitations; the proxy definition is unchanged (any redefinition belongs to Phase 5). Reason: the audit found that the proxy's growth is mostly foreign entrants, while the intake range cannot be narrowed with public data.
Decided by: team (Somantha Manuranga).

## 2026-10-19: robots.txt slip during the data-sufficiency audit
Decision: during the audit, one page under statistikdaten.bayern.de/genesis/online/ (the table list of statistic 21311) was fetched with a web-fetch tool before the robots.txt check, which disallows /genesis/online/ for all crawlers. Nothing from it was stored on disk (the tool keeps a 15-minute cache only); what the audit had taken from it (table codes and level of detail) was removed, and the page is not used. From now on robots.txt is checked before any page of a new host is fetched, also for one-off existence checks. Anything under that path is a manual check by Soma.
Decided by: team (Somantha Manuranga).

## 2026-10-19: Data-sufficiency items G1, G3, G4, G5 collected
Decision: (1) G1: German vs foreign first-years and graduates computed from the cached Destatis tables (analysis/demand_split.py, docs/evidence_demand_split.md). Sensitivity for all three options: the existing trend anchor applied to German entrants / graduates only (configs/scores.yaml sensitivity.trend_german: cyber B.Sc. 4 -> 3, master 4 -> 4, robotics 2 -> 1; widths kept, clipped at 1), run as an extra ranking scenario next to the base case; the proxy itself is unchanged (D3). These German-only scores were proposed by Claude and are open for review by Soma. (2) G4: share of German students with a school certificate from outside Bavaria from LfStat Tabelle 4 (exact, OTH) and Tabelle 5 with Destatis 21311-0002 (approximate, THI, TH Deggendorf) (analysis/out_of_state.py). (3) G5: the two funnel filters written out as thresholds (drop if feeders fall > 3 %/yr in Germany and Bavaria; watch list below 500 feeder first-years; supply gap = at most 3 titled offers within 100 km and none at OTH) and applied to all 18 themes (analysis/theme_verdicts.py); the thresholds were written after the screening and are checked against it; candidates the rule finds that the funnel did not carry get a title-level note, not a test. (4) G3: one-day search for published per-programme cyber intakes; only Ruhr-Uni Bochum and Saarland publish them (configs/intake_benchmark_documents.yaml); used as a plausibility check, not as an anchor. (5) The ministry contracts 2023-2027 (OTH, TH Deggendorf, TH Ingolstadt) are registered and quoted verbatim (docs/evidence_ministry_contracts.md): IT security as an OTH research field supports fit (score unchanged); TH Deggendorf's IT-security transfer centre supports the competition reading (score unchanged). (6) English-taught programme: reported as an option and a limitation, linked to proposal (a). (7) report/summary.py added to the pipeline so the plain-English summary rebuilds with the rest. Reason: approved audit items; every option gets the same treatment in the sensitivity.
Decided by: team (Somantha Manuranga); German-only trend scores proposed by Claude, pending Soma's review.

## 2026-10-19: German-only trend scores and Step 56 accepted
Decision: the German-only demand trend scores used in the ranking sensitivity (configs/scores.yaml sensitivity.trend_german: Cybersecurity B.Sc. 4 -> 3, Cyber/OT M.Sc. 4 unchanged, Robotics + AI B.Sc. 2 -> 1; proposed by Claude) and the updated defence Q&A (Step 56; Q4, Q6, Q10, Q13, Q16, Q22-Q24, fact-checked in docs/data_sufficiency_review.md) pass Soma's review. The report no longer calls the scores pending review.
Decided by: team (Somantha Manuranga).

## 2026-10-19: Supervisor's scope answers recorded as binding constraints
Decision: the supervisor's answers to the team's scope questions are binding (CLAUDE.md, Scope): (1) the new programme must be feasible with EMI's existing staff and labs, with no new professorships and no new labs; (2) competition and trends Germany-wide, student numbers for Bavaria and the OTH catchment; (3) bachelor and master both allowed; (4) target group German and international students; (5) EMI fit only; (6) success measure "new to OTH" confirmed; (7) full-time only, part-time at most a minor variant; (8) programmes that are rare or not yet offered in Germany are explicitly welcome (example Motorsport Engineering, Stralsund and Amberg), neighbouring countries optional; (9) internal OTH data: the supervisor will ask, the project does not plan around it. Consequence: the current recommendation (Cybersecurity B.Sc. with about two new professorships, a lab engineer and a new security lab) does not meet constraint 1. It is kept as the comparison "baseline: with new resources". The analysis is re-scoped per docs/rescope_plan.md once that plan is approved; no code changes before approval.
Decided by: supervisor (Prof. Dr.-Ing. Thomas Nierhoff), recorded by the team (Somantha Manuranga).

## 2026-10-19: Re-scope plan approved
Decision: docs/rescope_plan.md approved with the recommended decisions. R1: strict feasibility rule as the decision (F1 at least 80 % of taught ECTS covered by existing EMI modules unchanged or adapted; teaching assignments and new modules by existing professors each at most 10 ECTS for a bachelor, 5 for a master; F3 existing labs only; F4 at most 50 % of taught ECTS from any one OTH programme); lenient rule (F1 at least 70 %, new modules by existing professors at most 20 / 10 ECTS) as a sensitivity only. R2: modules of other OTH faculties are not counted as covered. R3: feasibility keeps its MCDA weight of 0.15, with the gate in front. R4: re-harvest the whole BA Studiensuche catalogue if the API allows it, otherwise all fields with an EMI link. R5: an international intake stream only for English-taught or bilingual variants. R6: baseline kept as git tag baseline-new-resources, a committed comparison table and a ranking scenario. Reason: the supervisor's constraint 1; the rule is fixed before any candidate is re-scored.
Decided by: team (Somantha Manuranga).

## 2026-10-19: Feasibility rule pre-registered
Decision: the feasibility test with existing resources is fixed in configs/feasibility.yaml (F1 coverage at least 80 % of taught ECTS by existing EMI modules unchanged or adapted, F2 new content at most 20 % with teaching assignments and new modules by existing professors each at most 10 ECTS bachelor / 5 ECTS master, F3 existing labs only, F4 at most 50 % of taught ECTS from any one OTH programme; e5 match at the calibrated Step 41 threshold, every counted match for a shortlisted candidate confirmed by hand; lenient values as a sensitivity only). Committed before any candidate is re-scored; the commit time is the proof of order.
Decided by: team (Somantha Manuranga).

## 2026-10-19: EMI module handbooks downloaded by script from /files/
Decision: the current handbooks of all EMI programmes are linked from the public programme pages and served under oth-aw.de/files/, which OTH's robots.txt does not disallow (it disallows /fileadmin/; a header check showed no redirect). They are therefore downloaded by ingest/documents.py (configs/oth_handbooks_documents.yaml, robots.txt checked per file, 3 s delay), not by hand: 12 handbooks (Industrie-4.0-Informatik and Medieninformatik share one) and two elective catalogues. The KI B.Sc. page lists no handbook; the earlier manual copy is used. The earlier manual copies stay unchanged for the baseline. The full Studiensuche catalogue (90 fields, both levels) is harvested separately for the rarity step (R4); the 13-field harvest behind the baseline is not changed.
Decided by: team (Somantha Manuranga).

## 2026-10-19: Parsing the current EMI handbooks (re-scope week 1)
Decision: the current EMI handbooks are parsed by transform/modules.py --set emi2026 into a separate table (data/interim/modules_emi_2026.csv, check report reports/modules_emi_2026_check.md); the baseline module table is unchanged (verified byte for byte). Two parser options were added and used only for this set: a "numbered" contents style (MT, MP: numbered entries, page numbers missing or 3-level numbering, cross-references "vgl." and elective-group headings skipped, numbering stripped when matching body headings) and an "unordered" second search for handbooks whose contents order differs from the body (GI). Result: 412 unique modules from 13 handbooks; 3 contents entries not found (DD Fotodesign, GI Ausgleichungsrechnung, EDU E-Assessments in MINT-Fächern); EDU's credit fields are not in the PDF text layer, so its ECTS will be imputed and flagged. E&IT's dropped entries are cross-references of shared modules, not lost modules. The faculty elective catalogues are kept for a later names-only check. The full catalogue is built by transform/programmes.py --set full into separate files; the baseline catalogue is unchanged (verified).
Decided by: team (Somantha Manuranga).

## 2026-10-19: Rarity screen amended before running
Decision: configs/rarity.yaml (committed 22:23) defined a programme type by the exact normalised title. A dry count before any screening result showed 2,872 of 2,996 title types at no more than 3 institutions: exact titles measure wording, not rarity. The primary type is therefore a rare topic word: a content word of the normalised titles that appears in the full-time titles of at most 3 institutions (e.g. "motorsport"); subject and exact-title counts are still reported. The threshold (3 institutions), the study fields and the teachability ranking are unchanged.
Decided by: team (Somantha Manuranga); amendment proposed by Claude.

## 2026-10-19: Re-scope week 2: feasibility re-check, recombination and rarity screen
Decision: (1) Feasibility of the current options checked against the pre-registered rule (analysis/feasibility.py; reference curricula THI/THD/THWS, THI/THD/HDBW, Hochschule Kempten Robotik, parsed by transform/modules.py --set references; Kempten's credits split by teaching form are summed). The Step 41 matching method is reused; its threshold recalibrated on this module set (0.277, AUC 0.762) as the rule requires; TF-IDF shown as a cross-check. The cyber bachelor and the cyber/OT master fail F1, F2 and F3; a reduced cyber bachelor is not viable (10 security ECTS at bachelor level). Robotics: path A (industrial robotics) fails F3 (no robot cell in EMI's public lab list, configs/emi_labs.yaml); path B (assistive / service robotics) passes F1-F4 on a hand check proposed by Claude (configs/feasibility_handcheck.yaml), pending Soma's confirmation. (2) Recombination (analysis/recombination.py): 263 distinct EMI modules clustered (agglomerative, cosine on centred e5; k by silhouette 8-30 gave k = 30, silhouette 0.092, i.e. weak structure); profiles are hypotheses for the hand review. (3) Rarity (analysis/rarity.py, configs/rarity.yaml as amended): 1,017 rare topic words in 5,034 EMI-linked full-time offers; the top 40 by teachability go to a hand review. (4) Proposed week-3 candidates: robotics path B, autonomous mobile systems, AR/VR & visual computing, energy data management, geo-data & geovisualisation, reduced OT-security master (docs/evidence_feasibility.md). Cluster labels and rarity verdicts are proposed by Claude and reviewed by Soma.
Decided by: team (Somantha Manuranga); proposals by Claude pending review.
## 2026-10-21: Branch workflow for two collaborators
Decision: main holds only reviewed work and changes only through pull requests (CONTRIBUTING.md); each person works on topic branches named <name>/<topic>. The eight unreviewed re-scope commits (week 1 and 2, be0b3eb..43a3800) were moved to branch soma/rescope, and main was reset to the reviewed baseline (13aa60b, tag baseline-new-resources) and force-pushed once, before any collaborator cloned the repository. Nothing was lost: soma/rescope holds all eight commits. From now on main is never force-pushed. Reason: pushing everything to main makes parallel work by two people unsafe.
Decided by: team (Somantha Manuranga).

## 2026-10-24: Candidates for the equal-evidence step
Decision: all six week-2 candidates get the same evidence as the baseline options (criteria fixed first in docs/criteria_equal_evidence.md): robotics + AI B.Sc. path B (assistive / service), autonomous mobile systems, AR/VR & visual computing, energy data management, geo-data & geovisualisation, and the reduced OT-security master. Soma delegated the choice ("evaluate yourself"); Claude kept all six because dropping a candidate before it has equal evidence would decide the ranking by omission. The robotics path B hand check (configs/feasibility_handcheck.yaml) is treated as delegated in the same way and stays marked "proposed". Reference curricula (configs/reference_documents.yaml, robots.txt checked per file): TH Deggendorf EM-B (autonomous), FH Dortmund Energiewirtschaft und Energiedatenmanagement (energy data), Hochschule Coburg Visual Computing (AR/VR; the HFT Stuttgart handbook exists only on a studycheck.de mirror whose robots.txt disallows PDFs), Hochschule München Geodata Science (geo; the THWS Geovisualisierung handbook is under the disallowed /fileadmin/).
Decided by: Claude, on Soma's delegation; to be reviewed by Soma.

## 2026-10-24: Equal evidence for the six candidates: method decisions
Decision: (1) Feasibility: the week-2 method unchanged; thresholds calibrated on the week-2 reference programmes only and TF-IDF fitted on the week-2 module set, so week-2 results do not move (verified). Practical-phase items and placeholder electives of the new references are frame modules. Every taught core module of the four new references got a hand verdict (configs/feasibility_handcheck.yaml, proposed by Claude). The reduced OT-security master has no fitting reference and is assessed as a design from EMI's existing master modules. (2) Demand: closest Destatis subject codes per candidate (configs/candidates.yaml); trend score by a numeric rule written before any candidate series was computed, which reproduces all six baseline trend scores. (3) Competition: theme regexes on titles (dedicated) and focus fields; exclusions added after the hand check of every hit within 150 km (physiotherapy, economics, technical communication, cyber-physical systems, cybernetics, MBA/defence/law/security studies), before any score was set. (4) Capture: Step 47/48 model unchanged; no new candidate has an intake anchor, so the robotics logic (assumed comparator 20-60 at the nearest dedicated site) applies to the three own runs (autonomous, AR/VR, geo-data); the OT master reuses the cyber-master run with its THI anchor; energy data has no competitor site in Bavaria, so its gross range is widened to 10-60 and its shares are the span of the other runs. (5) Scores: numeric versions of the Step 49 anchors (configs/scores_candidates.yaml), written after the evidence and before the ranking, each checked against the baseline scores it can reproduce (tests/test_candidates.py). Labour relevance uses only the shortage condition until the 1 Nov ad snapshot; weak ranges are symmetric. (6) Result: two candidates pass the gate (robotics path B, AR/VR & visual computing); AR/VR leads with P(rank 1) 73.5 %, below the 80 % robustness bar (docs/evidence_candidates.md). Google Trends for the new terms and neighbouring-country programmes were not collected (manual download; only a sensitivity).
Decided by: Claude on Soma's delegation; to be reviewed by Soma.

## 2026-10-25: FH Dortmund handbook re-parsed (review finding)
Decision: the third claim review found that the second of two FH Dortmund modules titled "Regulatorische Energiewirtschaft" (pp. 33 and 36) had been matched to a course row inside the first, and that the thesis heading ("103 Thesis") was missed, so the thesis ECTS defaulted to 5. Fixed in transform/modules.py: module headings must open a page (heading_first, Dortmund only), three-digit module numbers are stripped, and the contents is page 2 only; feasibility.py now drops exact repeats (same title, section and page) and a second listing of the same elective; two modules with one title in core sections are kept. Result: all 40 modules with their ECTS; energy data F1 69.4 % (was 72.5 %), T 26 ECTS (was 20), fit score 2 (was 3); its gate verdict (fail) and the ranking of the two candidates that pass are unchanged. Week-2 rows and the EMI module table are unchanged (verified).
Decided by: Claude, on Soma's approval of a fourth review round.

## 2026-10-25: Fourth review: Digital Design "AR/VR" module and Deggendorf specialisations
Decision: (1) transform/modules.py treated every all-caps contents line as a section heading, so the Digital Design module "AR/VR" (5 ECTS) was merged into "Web-Anwendungsentwicklung". Only all-caps lines longer than six characters are headings now; the module is in the EMI table, the baseline and reference tables are unchanged (verified byte for byte). As the pre-registered rule requires when the EMI module set changes, the e5 threshold was recalibrated: 0.285 (was 0.277). Automatic numbers moved (e.g. robotics 80.7 % -> 75.4 %, cyber bachelor references 49-76 %); no overall verdict changed (robotics' automatic match now also fails F1; its verdict rests on the hand check), and this supersedes the 2026-10-24 note that week-2 results do not move; and the hand checks do not depend on the threshold. (2) TH Deggendorf's EM-B has two specialisations (Elektromobilität EM, Autonomes Fahren / mobile Robotik FR; handbook pp. 96-113). As for Kempten's paths, the candidate is assessed on its own track (FR): F1 93.4 %, T 0, N 10, labs sufficient, F4 77.0 % from E&IT, so it fails on F4 only (before: both tracks counted, F2 and F3 also failed). Its fit score is 5 by the rule; it stays excluded by the gate.
Decided by: Claude, on Soma's approval of a fifth review round.

## 2026-10-25: Hand-check sheet and demand tie-break
Decision: (1) Hand-check sheet (docs/handcheck_sheet.md, report/handcheck_sheet.py; F4 there counts each E2 row for the programme (family: KI and KI International count as one) of the EMI module the sheet names, which gives robotics path B 38.0 % for the KI family instead of week 2's 25.5 % from the automatic match; still under 50 %): every adapted-module (E2) verdict behind the two gate passes (7 AR/VR, 10 robotics path B) with the EMI module behind it (configs/handcheck_sheet.yaml). The texts shown are 300 characters starting at each module's learning-outcome heading (Lernziele / Qualifikationsziele / Learning Outcomes, in that order), not the first 300 characters of the whole text, because the whole text starts with form fields that contain professors' names (project rule: no names); names are masked. A rejected module becomes a teaching assignment or a new module by an existing professor as stated per row; F1-F4 and the ranking are recomputed only after Soma's answers. (2) Demand tie-break (analysis/tie_break.py, docs/evidence_tie_break.md) from data already collected; the broad Informatik pool is shown as a pool both candidates share (favours neither, weak); an English-title count of competitors was considered as a language-of-instruction indicator and not used (a title does not show the teaching language; the catalogue has no language field). (3) XR hardware: no public headset count; the Digitaler Campus page, its Creative Space and Maker Space pages and the IKKI page were downloaded (robots.txt checked, configs/oth_xr_documents.yaml); a need of 10-20 headsets for a cohort of about 40 is an assumption. (4) Google Trends: three downloads specified for Soma with the baseline settings; file names do not start with trends_ so the baseline Trends step is unchanged. (5) Two-level answer: (a) existing resources: demand does not break the AR/VR vs robotics path B tie yet (the first draft said robotics leads moderately; the opposing review showed that the Destatis rows are one signal and that AR/VR's proxy matches none of its competitors); a decision rule for the pending job ads and Trends was fixed before those data arrive (docs/evidence_tie_break.md); (b) with investment: the baseline Cybersecurity B.Sc. result.
Decided by: Claude, on Soma's instruction; to be reviewed by Soma.

## 2026-10-26: Fourth claim-review round as a documented exception
Decision: the third claim review of the hand-check sheet and demand tie-break found two wrong claims with one cause: the robotics F4 on docs/handcheck_sheet.md was labelled "ba_ki" although KI and KI International are counted as one family. The fix changes labels only (sheet intro, summary label "KI family: ba_ki + ba_iki", the 2026-10-25 log entry); no number changed (F4 stays 38.0 %, key numbers unchanged). A fourth review round limited to this fix is an exception to the three-round limit of the standing rule, allowed by Soma for this label-only case; the criteria were not changed.
Decided by: Soma.

## 2026-10-26: Soma's hand check, first answers
Decision: Soma rejected two adapted-module (E2) verdicts of robotics path B: RO 31 Wissenschaftliches Arbeiten und statistische Datenanalyse ("Data Analytics is not statistics / scientific writing") and RO 34 Verteilte Softwaresysteme ("cloud is not distributed systems"); both become new modules by existing professors (N), as configs/handcheck_sheet.yaml states. Recorded in configs/handcheck_sheet.yaml (decisions, with reasons) and docs/handcheck_sheet.md. Result with these two (the other rows keep the proposed verdict until decided): robotics path B F1 83.9 % (passes), T 7, N 15 ECTS, so F2 fails (N above 10); F4 34.3 % (KI family). Any split of the two modules between T and N also breaks F2 (T would exceed 10 or N would exceed 10). AR/VR unchanged (no decision recorded). The other answers in Soma's message used row numbers that the sheet did not show and did not match the two stated reasons; the sheet now numbers its rows 1-17 and those answers are to be re-sent. The ranking is not rerun before the 1 Nov job ads and the Trends downloads.
Decided by: Soma (verdicts); recorded by Claude.

## 2026-10-26: Soma's hand check, part 1 (by sheet row)
Decision: Soma's verdicts, recorded per sheet row in configs/handcheck_sheet.yaml (decisions, with reasons) and shown in docs/handcheck_sheet.md: rows 1, 2, 4, 5 (seminar format), 6, 8 (project format), 10, 12-15 (project format), 16 (law part as teaching assignment) and 17 confirmed; row 11 (RO 34 Verteilte Softwaresysteme) rejected ("cloud is not distributed systems"); rows 3 (Mathematik für Visual Computing), 7 (Interdisziplinäre Projektarbeit) and 9 (RO 31 Wissenschaftliches Arbeiten und statistische Datenanalyse) open, to be decided on content. The earlier reject of row 9 is withdrawn (now open). Row 16: Claude counts it as adapted (E2) with no teaching-assignment ECTS, a reading to be confirmed by Soma (the law part's ECTS are not stated; more than 3 ECTS as teaching assignment would make robotics path B fail F2). Soma's request named five mathematics topics to check in row 3: 3D rotations, coordinate transforms, optimisation, multivariate analysis, eigenvalues. For the open rows a side-by-side comparison with quotes and PDF pages, without a proposed verdict: docs/handcheck_open_rows.md. Recompute and single-flip sensitivity: docs/evidence_tie_break.md (generated by report/handcheck_sheet.py). With the open rows counted as confirmed both candidates pass F1-F4 and sit exactly at the cap of 10 ECTS for new modules by existing professors; robotics path B passes only if row 9 is confirmed (or row 11 reversed), AR/VR only if rows 3 and 7 are both confirmed. The ranking is not rerun before the 1 Nov job ads and the Trends downloads.
Decided by: Soma (verdicts); recorded by Claude (row-16 reading: Claude, pending Soma).

## 2026-10-26: Soma's hand check, part 2, and the three-level answer
Decision: Soma rejected rows 3 (Mathematik für Visual Computing: 3 of 8 topics missing and 4 only partly covered, so new content is over a third, 38-88 %), 7 (Interdisziplinäre Projektarbeit: the workload doubles, 150 h -> 300 h, so half of it is new) and 9 (RO 31: none of the scientific-work part is covered and regression and experiment design are missing). Row 16: the law part is counted by its share of RO 71's learning outcomes, as Soma instructed; outcome 1 of 4 is the legal framework (hske_ba_robotik.pdf p. 118), so 1.25 of 5 ECTS become a teaching assignment (2.5 ECTS if outcome 4, which also names laws, is counted too; both stay within the cap). Recomputed under the strict rule (decision) and the lenient sensitivity, both pre-registered in configs/feasibility.yaml (commit 71d281a): no candidate passes the strict rule (robotics path B fails F2 only, 15 ECTS of new modules by existing professors against the cap of 10; AR/VR fails F1 79.3 % and F2); under the lenient rule only robotics path B passes (F1 83.0 %, T 8.25, N 15, new content 17.0 %). The conclusion has three levels: (a) strict existing resources: none; (b) lenient existing resources: robotics path B; (c) with investment: the cybersecurity baseline. The 10-ECTS cap is recorded as the project's own operationalisation of the supervisor's constraint. The demand comparison is marked pending; the demand ranking is not rerun before the 1 Nov job ads and the Trends downloads. The reviewer's three optional wording notes on docs/handcheck_open_rows.md are left out, as Soma asked. After the opposing review (E4) the answer was sharpened: level (b) is labelled a sensitivity, not a decision; the project's answer is that no candidate passes the decision rule and robotics path B is a conditional candidate (conditions: the faculty confirms about 15 ECTS, about 12 SWS a year (on the 137-ECTS reference base; about 18 ECTS scaled to 165 taught ECTS), of new teaching by existing professors as absorbable, and the demand data due after 1 Nov do not go against it); the smallest new resource is stated (5 ECTS, about 4 SWS a year, with whole modules; 3.25 ECTS, about 2.6 SWS, if 1.75 ECTS fill the free teaching-assignment headroom; about 8 ECTS scaled to 165 taught ECTS); the three candidates that fail only F4 are named apart; the 137 vs 165 ECTS base is disclosed; level (c) is marked outside constraint 1.
Decided by: Soma (verdicts, row-16 rule, structure); computed and recorded by Claude.

## 2026-10-26: Fourth claim-review round for the three-level answer, a documented exception
Decision: the third claim review of the three-level answer found two overstated claims: the resource figures for robotics path B (5 ECTS / 4 SWS, 3.25 ECTS / 2.6 SWS, 15 ECTS / 12 SWS) were stated without saying they are on the 137-ECTS reference base, and the cybersecurity pool was called "mostly foreign" although only its growth is (80 %; the 2024 pool is 44 % foreign). The fix adds qualifiers and the scaled figures (about 8 ECTS / 6.5 SWS beyond the caps and about 18 ECTS / 14.5 SWS as the condition at 165 taught ECTS) and corrects the wording, including a third change in the same commit ("its new teaching rose from 5 to 15 ECTS" became "its new modules by existing professors rose from 5 to 15 ECTS", the same figure); no computed result, gate or table changes. The round-4 check confirmed both fixes; its one finding (this entry did not name the third change) was fixed here and, by Soma's decision, pushed without a further review round. A fourth review round limited to these two fixes is an exception to the three-round limit of the standing rule, allowed by Soma for this wording/qualifier-only case; the criteria were not changed.
Decided by: Soma.

## 2026-10-26: Demand thresholds pre-registered (commit a4a6908)
Decision: configs/demand_thresholds.yaml fixes, before any 1 Nov data exists, how the 1 Nov job ads and the Google Trends download are read: robotics path B vs AR/VR (job ads within 100 km, largest single keyword per group, neutral within a ratio of 1.10; Trends slope 2022-2026 of each term as a share of "Informatik Studium", neutral below 0.1 percentage points a year), robotics path B vs the minimum cohort of 20 (job ads >= 150 favours, <= 74 goes against; Trends slope >= +0.1 favours, <= -0.1 goes against), and the downgrade of robotics path B to "not recommended" (both against, or one against and central steady-state gross first-years below 20). The 3-of-4 rule is unchanged. Committed in a4a6908 and pushed to soma/rescope; data/raw/jobsuche then held only the 15 and 17 Oct snapshots (tests/test_demand_thresholds.py checks the order).
Decided by: Soma (task); thresholds written by Claude.

## 2026-10-26: First-years and professor-equivalents for the three-level answer
Decision: (1) First-years for robotics path B, AR/VR, the cybersecurity bachelor and, as the one reference F4-only fail, the reduced OT-security master (the F4-only fail with the highest central total, 3.14) run through one shared layer (analysis/first_years.py, configs/first_years.yaml) on top of the unchanged Step 47/48 model: German / international split by the Bavarian subject pool's mix in its base year, each group projected with its pool's yearly growth over the window (robotics path B: German -3.3 %/yr, foreign +3.1 %/yr, as model inputs), ramp-up 60 / 80 / 100 % and the minimum cohort of 20 from analysis/capture.py. Assumptions: first intake winter 2028/29 (an assumption), steady state in year 3. The cyber model values (21 / 39 / 75) are unchanged (tests/test_first_years_cost.py). A rolling-origin backtest of each German pool series is reported with MASE; for robotics path B no model beats the naive scale (best 1.30, drift 2.03), so its pool trend is stated as an assumption. (2) Cost in professor-equivalents (analysis/cost.py, configs/cost.yaml): one professor-equivalent = 18 SWS per semester, the regular teaching load of a professor in civil-servant status (AVBayHIG § 4 Abs. 1 Nr. 1, configs/regulation_documents.yaml) in both semesters; ECTS to SWS by the configs/feasibility.yaml assumption; a new professorship counts 1 and the lab engineer is counted as one position; lab and equipment cost not estimated. Cost per expected first-year is shown with and without the trend projection, because cyber's projection rises mainly through foreign growth carried on to 2030.
Decided by: Soma (task); assumptions written by Claude.
Review round 1 fixes (before any 1 Nov data): analysis/demand_thresholds.py now reads the capture model's own central steady-state gross for robotics path B (28.7, column "gross (model, base year)"), as the pre-registered text says, instead of the trend-projected 28.6; the thresholds are unchanged. The cost comparison adds a like-for-like column (all new teaching, no positions) after the E6 attack.
Review round 2 fixes (before any 1 Nov data): the cost table adds robotics path B's figures scaled to 165 taught ECTS (N and T scaled, the cap of 10 not), which shows that on new teaching alone robotics path B is not cheaper per first-year than cyber with cyber's trend projection (it is cheaper without it); analysis/demand_thresholds.py now applies the pre-registered fallback (the first complete snapshot on or after 1 Nov); the thresholds section states what a downgrade would need given the 17 Oct count. Thresholds unchanged.

## 2026-10-31: Hand-check decisions applied to the candidate score sheet (external review, finding B1)
Decision: configs/scores_candidates.yaml now carries the decided gate state recorded in configs/handcheck_sheet.yaml
(Soma's verdicts of 26 Oct) instead of the proposed one: robotics path B fails the strict gate (F1 83.0 %, T 8.25,
N 15 against the cap of 10, F4 34.3 % KI family) and passes the lenient sensitivity; AR/VR fails both rules (F1
79.3 %, N 25, new content 20.7 %); the lenient pass list is robotics path B alone. By the pre-registered fit rule the
decided values set AR/VR's institutional fit to 4 (T+N 25 ECTS; was 5 on the proposed verdicts); robotics path B's
fit stays 4 (T+N 23.25 ECTS). Both candidates carry feasibility 1 under the strict rule (gate failed, kill rule 2);
the lenient sensitivity restores robotics path B's pre-registered 4 / 5 / 5 via sensitivity.lenient_gate.feasibility.
analysis/ranking.py --candidates now sizes the Monte Carlo by the gate population per rule and simulates a ranking
only when at least two candidates pass (currently: strict none, lenient robotics path B alone, so no ranking is
simulated and the report states that); the central-score comparison of all six is kept (strict rule: ot_master 3.14,
autonomous 2.90, robotics_b 2.85, arvr 2.83, energydata 2.58, geodata 2.43; lenient: robotics_b 3.45), and the AR/VR
counter-argument scenarios of the pre-hand-check ranking are retired (docs/evidence_candidates.md section 7 records
them as the superseded state). report/key_numbers.py reads the new summary schema (P(rank 1) only where a ranking was
simulated); tests/test_candidates.py now checks the sheet's gates, fit scores and lenient list against the recorded
decisions (report/handcheck_sheet.py) instead of the proposed verdicts, and a new test fails if the sheet and the
decisions ever drift apart again. This applies recorded evidence; no pre-registered criterion, threshold or scoring
rule changed. Known consequence for the 4 Dec freeze: the superseded passages of docs/evidence_candidates.md (gate
passes, P(rank 1) 73.5 %, central totals 3.63 / 3.45) no longer match the regenerated outputs, so the verbatim
key-number check will flag them until that doc is updated (external review, finding M2).
Reason: the post-1-Nov demand-ranking rerun and the 4 Dec freeze rerun would otherwise have reproduced the superseded
"AR/VR passes, 73.5 %" result from the stale sheet (external review, finding B1).
Decided by: Soma (instruction to apply the review's fix B1); carried out by the external reviewer in the review copy,
to be ported and committed on soma/rescope.

## 2026-10-31: Review fixes M1-M5, foreign-pool backtests and supporting actions (external review)
Decision: (1) M1: analysis/feasibility.py appends the DECIDED gates (configs/handcheck_sheet.yaml, computed by
report/handcheck_sheet.all_gates) to reports/feasibility.md and retitles its hand-check tables as proposed verdicts;
configs/feasibility_handcheck.yaml marks robotics_bsc and arvr_bsc as decided. (2) M2: supersession banners on
docs/evidence_candidates.md and docs/evidence_feasibility.md, the stale week-2 verdict cell and the stale open-risks
bullet corrected, the handover's stale-docs list completed. (3) M3: the snapshot done-when is 92 counts (23 keywords
x 4 regions) with no null totals (CLAUDE.md, both handover copies). (4) M4: ingest/jobsuche.py treats a missing total
field as ERROR and refuses to replace a day's stored snapshot with a more incomplete rerun;
analysis/demand_thresholds.py rejects null totals (a null can no longer silently drop a keyword from a group
maximum); pipeline.py no longer tolerates a failed snapshot step as "ok with gaps"; a null-total case was added to
tests/test_demand_thresholds.py. A probe on 31 Oct confirmed the endpoint (v6, maxErgebnisse; "Cyber Security" 872 in
Germany against 851 / 858 on 15 / 17 Oct). (5) M5 presentation: a reading note under the three-level table makes the
model base-year first-years the primary figures; evidence_forecast's interval is labelled a bias-corrected band and
its origins caveat corrected to 12 (2012-2023); evidence_tie_break states that, given the 17 Oct count of 162 ads,
the pre-registered downgrade is practically out of reach, so the operative level-(b) condition is the faculty's
answer on the new teaching. (6) NEW EVIDENCE: analysis/first_years.py now backtests each pool's German AND foreign
series (rolling origin, MASE). Result: the foreign cyber-proxy pool is far from forecastable (best MASE 4.22, drift
5.02; robotics foreign best 2.76; only AR/VR's small foreign series beats the scale at 0.79), so the compounded
foreign growth behind the projected steady states is recorded as a scenario, not a forecast
(reports/first_years.md, data/interim/pool_backtest.csv with a new "group" column, docs/evidence_tie_break.md). In
the review copy the long table was read from data/interim/demand_split.csv because data/raw is not shipped; a rerun
from raw reproduces it (the German rows were verified to match the shipped values exactly). (7) Housekeeping:
ot_master's lenient gate row shows the most favourable attribution (58.3 %, with a note in the generated gate
block); README qualifies the catalogue size (4,875 unique offers, 4,806 bachelor or master; counted from
data/processed/programmes.csv); the two dead LUFV entries left docs/regulation_manifest.json; robots.txt errors
(5xx or unreachable) now count as blocked instead of allowed (ingest/documents.py); pypdf moved to the core
dependencies (capture, demand_split and school_leavers import it); module_gaps.embed imports sentence-transformers
only when a text is missing from the embedding cache, so cached reruns work without torch; a CI workflow
(.github/workflows/tests.yml) runs pytest on every push (data-dependent tests skip in a clean clone); scores.yaml
notes the clipping asymmetry of the German-only robotics range (1 / 1 / 2, mean 1.33); evidence_feasibility notes
the in-sample threshold calibration. (8) Neighbours check (rescope_plan (e), time-boxed, docs/neighbours_check.md,
pending Soma's review): no robotics-titled bachelor found in Plzeň; ZČU's Kybernetika a řídicí technika bachelor
carries robotics as a specialisation, a focus-type competitor under the pre-registered rule, so the differentiation
score is unchanged; Austria's nearest sites lie beyond 150 km; AR/VR is moot (fails the gate). Verification after
the changes: all 340 committed key numbers still occur verbatim in their source docs; the decided gates, the
baseline ranking (91.7 / 6.0 / 2.3) and the German pool backtests reproduce; the test suite is unchanged apart from
the additions (82 passed; the 3 known environment failures of the bundle remain). No pre-registered criterion,
threshold, weight or score changed.
Reason: the user's instruction to apply review fixes M1-M4 and the actions the pipeline had not taken (external
review findings and section 6 of the handover).
Decided by: Soma (instruction); carried out by the external reviewer in the review copy, to be ported and committed
on soma/rescope. The neighbours check and the M5 reading note are reviewer proposals pending Soma's review.

## 2026-10-31: Deep-analysis layer added (Soma's instruction; criteria fixed first in docs/criteria_deep_analysis.md)
Decision: on Soma's instruction ("build the deep analysis for the arguments now; git handling stays with me") the
additive deep-analysis layer was built under its own pre-fixed criteria D1-D7: (1) a data-quality gate
(analysis/data_quality.py, 26 structural checks, runs in the pipeline); (2) a specification-curve analysis
(analysis/spec_curve.py) that reruns the pre-registered Step 47/48 machinery from the generated tables behind a
reproduction gate (the pre-registered specification reproduces 21/39/75, 15.3/32.0/64.4 and 14.9/28.7/55.3 exactly)
and then under every reasonable alternative: the central intake clears the minimum cohort of 20 in 100.0 % (cyber)
and 91.2 % (robotics path B) of 2,880 capture specifications, and the baseline winner is first in 100.0 % of 192
ranking specifications (P(rank 1) 0.659-0.945, median 0.804; seed noise about 0.2 points; single weights scaled
0.5x-1.5x keep it within 0.858-0.958); the spread is driven by the declared assumptions (cyber: pool trend 62.2 %;
robotics: high anchor 48.9 %); (3) a Gamma-Poisson shrinkage model over the published comparable intakes
(analysis/intake_model.py): 92.5 % of the OTH predictive mass inside the pre-registered 21-75, median 39.2, 3.8 %
below the minimum cohort; (4) a required-share benchmark and accessibility indices (analysis/capture_benchmark.py):
the minimum cohort is 0.36 % and the central cyber case 0.71 % of the own pool against a reported 1.07 % (one student review) at
TH Deggendorf's equivalent pool; (5) an embedding-based cannibalisation profile
(analysis/cannibalisation_similarity.py): substitution concentrates on the programmes the Huff model names
(cyber: the security-focus pair, 52.6 %; robotics: the KI family, 41.3 %); (6) demand corridors to 2030 from the
rolling-origin errors (analysis/demand_corridor.py): cyber 39.4-63.2 with a conservative point of 42.7 that needs no
foreign compounding, robotics 22.7-29.4; (7) figures f09/f10 (report/figures_deep.py), the synthesis
docs/evidence_deep_analysis.md with the D1-D7 scorecard, and the professor-facing docs/argument_brief.md mapping
every claim to its evidence, strength and counterargument. All modules are pipeline steps and covered by
tests/test_deep_analysis.py (incl. the reproduction gate). Nothing pre-registered changed; every new result is
framed as a sensitivity, benchmark or corridor around the three-level answer.
Reason: the defence needs arguments that survive attack; the layer quantifies robustness instead of asserting it.
Decided by: Soma (instruction); built by the external reviewer in the working clone; commits and pushes stay with
Soma.

## 2026-10-31: External review merged into soma/rescope; E8 recorded as failed
Decision: (1) The external review's changes (findings B1, M1-M5, the minors, the foreign-pool backtests, the
neighbours check, CI and the deep-analysis layer; entries above) are applied to soma/rescope and verified on the full
data: the affected steps and all deep-analysis modules rerun, the outputs reproduce the review's numbers, 322 key
numbers are found verbatim (the retired pre-hand-check keys are gone, as intended) and 115 tests pass. (2) Three
overstatements in the new docs are corrected before committing: the shrinkage model is not independent of the
anchors (THI 25 and Deggendorf ~60 are in its sample; the two Saarland values are one research-university programme
in two years, while Bochum is left out for being a research university), so it is described as a consistency check;
Deggendorf's ~60 is a reported value (one student review), not a demonstrated one; robotics' 58 ads within 50 km
are the strongest local signal among the specialist keywords, not among all keywords (IT-Sicherheit 113,
Softwareentwickler 97, Informatiker 92); the 192 ranking specifications concern the three baseline options (level
(c)), not robotics path B. (3) Process notes: the deep-analysis criteria were written first in the review copy, which
had no git history, so their order before building is not provable by commit; the layer implements items of the
Phase-5 backlog early, on Soma's instruction. (4) E8 of the capture/cost/demand step stays recorded as failed after
three rounds; the unreviewed wording fix 373d3fd is pushed with this, and its check is folded into the claim review
of the re-scope report rewrite. No criterion is loosened and no fourth round is counted as passed.
Decided by: Soma (merge and push); wording corrections and verification by Claude.

## 2026-10-31: Commit history rewritten to remove AI co-author lines (one-time exception)
Decision: 68 earlier commits (17-21 Oct) carried a "Co-Authored-By" trailer naming the AI assistant, which made it
appear as a repository contributor, against the rule "no AI attribution in commits". On Soma's explicit instruction
the history of main, soma/rescope and the tag baseline-new-resources was rewritten once (git filter-branch, message
filter only) and force-pushed. Verified before pushing: every commit keeps its file tree, author and dates (80 commits
on main, 124 on soma/rescope); only the trailer lines are gone. A backup bundle of the old history was kept outside
the repository. This is a one-time exception to "never rewrite or force-push main"; the rule stands. Collaborators
must re-clone or reset their local branches to the new history.
Decided by: Soma.

## 2026-11-16: Overlap rule for the independent cross-check (branch poovallal/dev)
Decision: (1) Step-1 screening: a candidate is dropped if more than 80 % of its taught ECTS overlap with one existing
OTH programme, tested at module level instead of by title (supervisor, meeting 9 Nov and email 16 Nov: too much
overlap "is just a relabeled study program"). (2) Final programme: 40-80 % of its taught ECTS covered by lectures EMI
already runs (supervisor's email of 16 Nov: "40-80 % overlap is ideal"); below 40 % a candidate is kept but flagged as
costly. The team agreed on this reading on 16 Nov; the first reading from the meeting (about 20 % shared modules) is
superseded. (3) Limits are settings in configs/overlap_rule.yaml, fixed before any candidate is scored. (4) Staff
capability comes from the EMI timetables provided by the supervisor; the PDFs and lecturer names stay in the
git-ignored data folder, outputs use neutral labels. (5) Poovallal runs an independent cross-check on the shared data
with the same rules; agreement or disagreement with the funnel result is reported.
Decided by: Soma and Poovallal (rule); Poovallal (cross-check).

## 2026-11-17: Independent cross-check v1 (branch poovallal/dev)
Decision: (1) Method fixed in docs/crosscheck/method.md before the code ran; one amendment before any run (no drop by
subject or title; the module test decides whether a kind is already at OTH). (2) After the first run, two data-cleaning
fixes, made by name and not by result: 14 catalogue subjects without an exact Destatis name were mapped by hand (list
in crosscheck/common.py), and the fuzzy name match was tightened (0.8 -> 0.92) after two false matches
(Archivwissenschaft -> Rechtswissenschaft, Angewandte Naturwissenschaft -> Angewandte Sprachwissenschaft). (3) The
Step-2 control failed: subjects OTH already offers range from 10 % to 93 % "from one EMI programme" on catalogue focus
lists, so the 80 % copy test is not decided from catalogue topics. Instead kinds whose subject or name an OTH programme
of the same level carries are flagged "relabel risk" and are tested first with real module handbooks (ECTS level) in
the hand check. (4) Known before the method was written: only the funnel's headline from its plain-English PDF; its
tables, candidate lists and AI marks were not read. Results: docs/crosscheck/results.md (provisional).
Decided by: Poovallal (method); corrections as stated.

## 2026-11-17: Cross-check engine and a reproducibility fix

- The cross-check is split into a slow part (`prepare`, cached) and a fast part (`run`, under 1 s) that applies the rules in `configs/crosscheck_rules.yaml`. The agreed rules in that file are the official ones; any other setting is a what-if.
- Every programme kind that is removed or not eligible gets a logged reason (step, rule, value, threshold).
- Fix: topic lists were built from a Python set, so when topics tied on frequency a different subset was kept on each run. Ties are now broken alphabetically. Effect: some coverage values moved by up to 7 points (for example Gamedesign BA 37% to 43%); the top three per level, tau (0.15) and the winners (BA Informatik, MA IT-Sicherheit) did not change. `docs/crosscheck/results.md` was regenerated.
- Check: the engine with the agreed rules reproduces the v1 pipeline (largest score difference 0.0004).

## 2026-11-17: Region and job rules made explicit (cross-check)

- Added to `configs/crosscheck_rules.yaml`: `step5_region.competition_radius_km` (150), `step6_jobs.job_region` (100 km around Amberg) and `step6_jobs.min_jobs` (0 = off). The defaults equal what v1 already did, so the official result is unchanged; they only make the choices visible and testable.
- Local app `app_crosscheck/` (Streamlit, runs only on our computers) shows the official result or a labelled what-if, the reason for every removal, and the robustness checks.
- Robustness (one rule changed at a time, 11 changes): the winner is always Informatik or IT-Sicherheit at both levels, except tau 0.10, where matching is too loose. Which of the two wins depends on relabel handling, alpha, tau, competition radius and weights.

## 2026-11-17: Module basis for the fit check (decided before any timetable run)

- Official basis stays the EMI module handbooks (as in the agreed rules). The timetables (WS 2026/27, SS 2026) are shown next to it as a stated stricter check: only handbook modules that are actually scheduled count.
- Reason: some electives run only every other year and can be missing from one year's timetable while still being an existing resource.
- Decided by Poovallal on 2026-11-17 before the timetable variant was computed. Rule: `step3_fit.module_basis` (handbook | timetable).

## 2026-11-17: Verification protocol written before the run

- `docs/crosscheck/verification_protocol.md` and `configs/crosscheck_verification.yaml`: a sweep of 2,000 random rule sets decides which programmes get the handbook test (win share >= 2 %) and the topic check (eligible share >= 5 %); two blind AI reviewers mark every row, a third settles disagreements, Poovallal spot-checks 20 rows per contender.
- Agreed by Poovallal on 2026-11-17 before the sweep, the topic check or the handbook test was run.

## 2026-11-24: Topic-check packets rebuilt (input defect), first marking discarded

- The first packets cut each module description after 600 characters. EMI handbooks start with a header table (module ID, ECTS, convenor, workload), so 242 of 252 shown descriptions held no content; reviewers reported judging from titles. The packets also carried lecturer names from those headers (public handbook data, but not needed).
- Fix: each description is now the module's "Course Content" and subject/method "Learning Outcomes" (up to 1,100 characters), with names and standard wording removed; batches reduced to about 55 rows. Rows, row ids, marking rules and reviewers are unchanged.
- All first-round verdicts are discarded (kept in `verification/reviews_v1_discarded/`). Only their format was checked; no agreement or coverage was computed from them, so the rerun is not influenced by their results.

## 2026-11-24: Handbook-test references for IT-Sicherheit MA (deviation, before any marking)

- The three nearest cyber-security Masters listed as full-time in the catalogue are part-time continuing-education programmes: TH Ingolstadt (Cyber Security Engineer MSc, 82 km, EUR 3,725 per semester), TH Deggendorf (Cyber Security M.Eng., 105 km, "berufsbegleitend"), Hochschule Aalen (Cyber Security MSc, 145 km, EUR 9,240-11,550). The protocol asks for full-time references.
- Decided by Poovallal on 2026-11-24: use part-time programmes as curriculum references (TH Deggendorf, Hochschule Aalen), because the modules describe what a cyber-security Master teaches whatever the study form. TH Ingolstadt is left out because it publishes no module handbook PDF.
- Follow-up: the catalogue's full-time label is wrong for these offers; the competition and demand figures for IT-Sicherheit MA must be re-checked.

## 2026-11-24: Handbook test, counting of electives (before any marking)

- Reference programmes list many electives (THWS: 30 electives with 150 credits, of which a student takes 45). Counting all listed electives would let unrelated electives dominate.
- Rule: compulsory modules count with their credits; the elective credits a student must take (programme credits minus compulsory credits) count at the average mark of all listed electives. Best and worst elective choice are reported as a check. Placeholder modules without content ("Wahlpflichtmodul 1") are marked like any other module (usually "unclear") and excluded from the denominator.
- Aalen: only the four core modules and the overall compulsory part are compulsory; specialisation modules count as electives; duplicates removed.
- Decided before marking; Poovallal agreed to the handbook test on 2026-11-17.

## 2026-11-25: Handbook test, one-programme share includes electives (method fix)

- The one-programme share counted covered compulsory credits only. For elective-heavy Masters (TH Nürnberg Informatik: only project and thesis are compulsory) it showed 0 %, which is meaningless. Electives now count with the same weight as in the overlap (share of covered electives per EMI programme x elective credits needed).
- Found while computing the Informatik results, before the third reader ran. The IT-Sicherheit shares are recomputed with the same rule and reported with both values.

## 2026-11-28: Part-time offers labelled full-time (open decision)

- Finding: the catalogue lists some part-time continuing-education programmes as "Vollzeitstudium"; their study models say "berufsbegleitend". Checked by hand for TH Ingolstadt, TH Deggendorf and Hochschule Aalen (cyber-security Masters, all part-time with fees). 728 of 12,069 offers in the universe (6 %; 507 Masters) carry the flag.
- Rule added, default off so the agreed result is unchanged: `step1_universe.exclude_part_time`. Effect when on: winners unchanged (BA Informatik, MA IT-Sicherheit); IT-Sicherheit MA has 7 instead of 12 offers in Germany and 0 instead of 3 within 150 km; its score rises from 4.55 to 4.65.
- To decide by Soma and Poovallal before the freeze: switch it on (it applies the agreed "full-time only" rule more correctly) or keep it off.

## 2026-11-29: Step 3 upper end of the 40-80 % band enforced strictly (deviation, after results were seen)

- Until now the upper end (80 %) of the Step 3 band was a label only; the lower end made a subject not eligible. Rule added: `step3_fit.above_band_action` (flag | drop), now `drop` in the agreed rules: a subject whose topics EMI already covers above 80 % is removed as "not a new programme".
- Decided by Poovallal on 2026-11-29 ("we must strictly follow the Step 3 40-80 % overlap"), to be confirmed with Soma. This change is made after the results were known, so the result before it is reported next to it.
- Before (upper end as label): BA Informatik (score 4.20), MA IT-Sicherheit (4.55). After: BA Medien-, Multimediatechnik (4.10, first in 98 % of weight draws), MA Technische Informatik (4.10, 98 %). IT-Sicherheit (topic coverage 91 % BA, 90 % MA) and Informatik (83 %, 84 %) leave the ranking, although the module-by-module handbook test puts IT-Sicherheit at 61-74 % (BA) and 60 % (MA).
- The 2,000-rule-set sweep was rerun on the new agreed rules (the earlier sweep is kept in `verification/archive_v1_above_flag/`). Win shares now: BA Medien-, Multimediatechnik 31 %, IT-Sicherheit 21 %, Informatik 14 %, Mikrotechnik 13 %; MA IT-Sicherheit 39 %, Umweltinformatik 15 %, Mediendesign 10 %, Informatik 10 %, Künstliche Intelligenz 8 %, Technische Informatik 6 %.
- Known weakness, stated: Step 3 coverage is a topic measure; for subjects with few catalogue topics (IT-Sicherheit: 7-9) it overshoots the credit-based handbook overlap by 20-30 points.

## 2026-11-29: Handbook test for the new winners after the strict Step 3 rule (scope and references, before any marking)

- Scope decided by Poovallal on 2026-11-29: only the two new winners get the module-by-module handbook test now (Medien-, Multimediatechnik BA; Technische Informatik MA). The other sweep contenders with at least 2 % win share (BA Mikrotechnik, Film-/Fernsehkamera, Automatisierungstechnik, Sensortechnik, Film-/Fernsehproduktion; MA Umweltinformatik, Mediendesign, Künstliche Intelligenz, Medien-, Multimediatechnik) are reported as not tested. This narrows the protocol (all contenders with at least 2 %).
- References: the nearest full-time offers of the subject in the catalogue that publish a complete current module handbook. Medien-, Multimediatechnik BA: TH Deggendorf, Medientechnik (B.Eng., 105 km, handbook 2024); TU Ilmenau, Medientechnologie (B.Sc., 143 km, handbook 2021/WS 2023). Hochschule Mittweida (157 km) publishes no module handbook; HTWK Leipzig only a 2008 catalogue. Technische Informatik MA: Berliner Hochschule für Technik, Technische Informatik - Embedded Systems (M.Eng., 328 km, handbook 2023); TH Köln, Technische Informatik (M.Sc., 386 km, handbook 2020). Nearer offers in the same subject group are titled differently (Hof: Software Engineering for Industrial Applications; Deggendorf: High Performance Computing / Quantum Computing; Passau: Artificial Intelligence Engineering) or publish no handbook (Nordhausen).
- Marking as before: two blind AI reviewers, a third reader on disagreements, same rules (covered / partly / new / unclear; electives at the average mark; pass = overlap 40-80 % and at most 80 % from one EMI programme).

## 2026-11-29: Handbook test for the new winners: result, and three rule changes (deviation, after results were seen)

- Result (two blind AI reviewers, agreement 84-100 %, kappa 0.70-1.00; third reader on 19 disagreements). Medien-, Multimediatechnik BA: overlap 83 % (TH Deggendorf; 78-86 % with best/worst electives) and 81 % (TU Ilmenau; 76-87 %), so above 80 % in both references, although the topic measure gave 68 %. Technische Informatik MA: 75 % (BHT Berlin) and 52 % (TH Köln; 10-95 %, almost all electives), passes.
- Change 1, `step3_fit.handbook_check`: the handbook test now decides the 40-80 % check where it exists. A kind whose every tested reference fails is removed (Medien-, Multimediatechnik BA); a kind that passes in at least one reference is not removed by the topic measure's upper band end (IT-Sicherheit BA and MA: topic 91 % / 90 %, handbook 61-74 % / 60 %). Decided by Poovallal on 2026-11-29 ("handbook decides both ways"), after the alternative "only removes" was shown: it gives BA Film-/Fernsehkamera (2 offers in Germany, topic coverage exactly 40 %, near-tie with Digitale Geisteswissenschaften) and MA Mediendesign/-kunst, both untested.
- Change 2, `step2_relabel.relabel_risk_action: drop` (was flag): subjects OTH already runs at the same level are removed (condition 1: only programmes OTH does not offer). Found because Künstliche Intelligenz BA, which OTH offers, was next in line. Removes Technische Informatik MA (same subject group as OTH's IT und Automation). Decided by Poovallal on 2026-11-29.
- Result after the changes: BA IT-Sicherheit (score 4.05, first in 98 % of weight draws), MA IT-Sicherheit (4.40, 99.5 %). Sweep of 2,000 rule sets rerun (the drop-only sweep is kept in `verification/archive_v3_handbook_drop/`, the relabel-flag sweep in `archive_v2_relabel_flag/`): BA IT-Sicherheit 83 %, Mikrotechnik 8 %, Film-/Fernsehkamera 3 %; MA IT-Sicherheit 60 %, Informatik 27 %, Umweltinformatik 5 %.
- Stated plainly: all three changes of 29 Nov were made after results were seen. Before them the agreed answer was BA Informatik / MA IT-Sicherheit; with only the strict band, BA Medien-, Multimediatechnik / MA Technische Informatik. To be confirmed with Soma. Under Soma's frame (a suitable EMI lecturer for every module) IT-Sicherheit fails on one compulsory IT-security law module per handbook; this is the open question for the supervisor meeting.
