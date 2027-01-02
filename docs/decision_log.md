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

## 2026-11-07: Restart as a data-driven funnel; rules pre-registered
Decision: Soma judged that starting from programmes we chose ourselves biased the analysis, and asked to start again step by step, correcting the known failures, with a written reasoning part at every step. New branch soma/funnel; earlier results stay as the baseline. Rules in configs/funnel.yaml and docs/funnel_preregistration.md, committed before any programme type was computed (9cf9072); amended after a fresh-context attack, still before any result (895c10f); label-to-Destatis table reviewed blind to results and committed before clustering (66487a9). Deviation after seeing the step 3 list: 27 mainly teacher-training candidates are excluded from the ranking, because they lead to state qualifications a faculty cannot open with existing staff alone; they stay in the stress list. Job-ad snapshot run on 7 Nov as the pre-registered fallback for the missed 1 Nov date.
Decided by: Soma (restart and instruction); rules and implementation by Claude, for Soma's review.

## 2026-11-07: Robots slips while collecting reference curricula
Decision: agents collecting reference handbooks for the funnel gate made one GET to module.hof-university.de although the robots check had returned False (a helper script printed the result without stopping); nothing from the reply was used and the row needs a manual download instead. Three WebFetch calls went out before the robots check; those hosts were allowed when checked. Later agents were instructed to check before every fetch, including WebFetch. The Kiel cyber handbook was replaced by Esslingen under a rule applied to all candidates: a reference must list at least 80 % of its total ECTS.
Decided by: Claude, reported to Soma.

## 2026-11-14: Funnel rules version 3: supervisor's input and the run-1 fixes
Decision: (1) The supervisor's meeting and reply email are taken into the rules: an entire new degree not yet at OTH; bachelor or master; an overlap of 40-80 % with existing lectures (email, replacing the 50-80 % of the meeting); no minimum cohort from him; uniqueness or a regional gap (popular elsewhere, nothing comparable in the south) as valid arguments; EMI timetables for summer 2026 and winter 2026/27 provided as the one internal source. (2) The overlap band replaces the project's own caps (80 % covered, 10 ECTS of new modules) as the gate. The scope "no new professorships, no new labs" stays: the recommendation is taken first from candidates whose new modules lie on topics a current lecturer already teaches; the best candidate that needs new expertise is reported second. Kill rule 1 (at most 50 % from one programme) is unchanged. (3) Both ends of the band are measured against all EMI modules; the reading "upper end on one programme" is a stress spec. Two questions go to the supervisor: whether new teaching beyond existing staff is acceptable inside the band, and which reading of the 80 % end he means. (4) Competition is counted by content similarity to a type's centre and is no longer a cut in the primary list; the former cut is a stress spec. (5) The minimum cohort of 20 stays as the project's own assumption. (6) No level correction is applied to the first-year estimate; every candidate gets the wide range. (7) A trend counts as validated only if extrapolating it has beaten "no change" in the backtest. (8) Every problem of docs/funnel_run1_review.md has a rule; the mapping and the rules written knowing a run-1 number are in docs/funnel_preregistration.md. (9) The timetable PDFs and any table with lecturers stay outside the repository; lecturers appear only as neutral labels.
Reason: run 1 was not a result, and the supervisor's answers change the feasibility rule and the role of competition. Rules are fixed before any run-2 code runs (criteria in docs/criteria_funnel_rules.md, committed first).
Decided by: Soma (go-ahead on the proposed rule changes); rules by Claude after three rounds of fresh-context review, for Soma's review.

## 2026-11-14: Funnel rules: existing facilities only; the 80 % end means one programme
Decision: after reviewing the version 3 rules Soma settled the two open points. (1) Only the university's existing facilities count: the recommendation comes only from candidates whose new modules lie on topics a current lecturer already teaches and that need no new lab; a candidate that needs new expertise is reported for information, never recommended. (2) "Too much overlap (then it is just a relabeled study program)" means a copy of one existing programme: the band's 80 % end applies to the share from one existing OTH programme, the 40 % end to the overlap with all EMI modules. This replaces the 50 % of kill rule 1 in the funnel gate; the 50 % limit and the reading with both ends on all EMI modules stay as stress specs. Soma accepted Step 0 with two criteria failing on their wording (C3: some own-judgement numbers have no stress value; C9: one test that predates the step). A progress notebook (notebooks/funnel_progress.ipynb) is kept step by step for the progress meetings.
Reason: Soma's reading of the supervisor's email and of the binding scope. Written in before any run-2 code ran.
Decided by: Soma.

## 2026-11-14: Funnel step 1 (data inventory): what was fixed for the later steps
Decision: (1) The offer list of the funnel is built by one function (analysis/funnel_common.py, universe): of several variants of an offer the full-time one is kept, then the one with the lowest programme id, so the list does not depend on the order of the file. (2) First-years by subject were downloaded for the 15 Laender other than Bavaria (Destatis 21311-0015, 2018-2025) for the regional-gap rule. (3) The matching threshold of the feasibility gate is 0.285, the value the existing calibration gives on the EMI module set; it is written into configs/funnel.yaml before any programme type exists. Its quality is moderate and it is calibrated on the baseline's cybersecurity and robotics references only, so every match stays subject to the hand check. (4) The supervisor's timetables are read by transform/timetables.py; lecturers get labels whose order comes from a random salt kept with the PDFs outside the repository. (5) The baseline tie-break is pinned to the job-ad snapshot its evidence document describes (SNAPSHOT_UNTIL in analysis/tie_break.py, 17 Oct), to be moved at the freeze together with JOB_SNAPSHOT; the test that compared it with the newest snapshot now checks the pinned one. (6) The catalogue has no language-of-instruction field, so the rule labour.english cannot pair keywords; stated limit. (7) Wording correction in the pre-registration's data table: the published first-year numbers are "3 documents and the two baseline anchors", not "four rows".
Reason: criteria in docs/criteria_funnel_step1.md; findings of two fresh-context check rounds.
Decided by: Claude, for Soma's review.

## 2026-11-14: Funnel step 1b: matching threshold calibrated on EMI's own handbooks
Decision: the threshold for "an EMI module covers this reference module" is no longer the 0.285 that was calibrated on the baseline's cybersecurity and robotics references. It is calibrated on EMI's own handbooks only (same-title modules in two handbooks as true matches, copies left out; the most similar module with no shared title word as the hardest wrong match; Youden). Procedure and criteria were committed before the value was computed (docs/criteria_funnel_step1b.md). Result: 0.463, bootstrap interval 0.382 to 0.538, AUC 0.627, flagged weak. The value is written into configs/funnel.yaml as pre-registered; 0.285 is kept as a stress value. The weakness and its causes are reported in docs/funnel_run2_notes.md: the matcher ranks well (the true partner is among the top 3 for 74 % of the test modules) but no single cut-off is reliable, the value does not carry over to handbooks of other universities, and the test set contains thesis and placeholder modules and synonyms. Neither 0.285 nor 0.463 should decide which candidates reach the hand check. Two ways out are put to Soma for a decision before Step 7: the computer only shows the three most similar EMI modules and a person decides every row, or a labelled cross-university calibration set.
Reason: Soma asked that the method carries no bias towards the earlier candidates.
Decided by: Soma (remove the bias); procedure and run by Claude.

## 2026-11-14: Funnel step 7: no threshold decides a module match; an AI reviewer marks, Soma checks a sample
Decision: the automatic overlap no longer decides which candidates are checked (`feasibility_gate.eligible`: a tried candidate with at least one complete reference, in the order of the pre-gate ranking). For every module of a reference curriculum the three most similar EMI modules are shown without a similarity value. A fresh-context reviewer (an AI agent) marks every row from the texts by marking rules committed first (docs/funnel_marking_rules.md). Soma checks 10 rows per candidate and every row flagged unsure; if 2 or more of the 10 change between covered and not covered, Soma marks all rows of that candidate. The second team member's blind repetition of one candidate per level stays. The thresholds 0.463 and 0.285 only produce automatic overlaps that are reported next to the marked ones.
Reason: Step 1b showed that the matcher ranks well but no cut-off is reliable, and 0.285 was tuned on the earlier candidates. Marking about 400 rows by hand was more than Soma wanted to do; a labelled calibration set would have needed downloads and labelling now. Stated limits: the first marking is made by an AI, and Soma's check is not blind to it.
Decided by: Soma ("do the recommended way without me"); rule text by Claude.

## 2026-11-14: Funnel step 2: choices the rules left open, and rule wording made exact
Decision: (1) A boilerplate string is dropped only where it is a whole focus item; `text.check` is worded accordingly (the first wording, "contains", cannot hold for a string such as "international"). Dropped strings: international, forschung, interdisziplinaritaet, forschungsmethoden (rule of thumb: the string could stand in a programme of any field). (2) The level marker is removed in its long forms too ("(grundständig außer Staatsexamen)"), and the text check looks for them. (3) Title cleaning: standard degrees go as a whole; of any other "Master of <name>" only the degree words go; a doubled name is dropped only across a removed degree word. (4) Focus items: the note is cut first, also where the catalogue cut its heading; items are split at commas and semicolons outside brackets; a last item cut by the catalogue stays. (5) Selection: noise and largest cluster are those of the clustering as fitted, on unrounded shares. (6) Rare-path cut-off: the median over all within-type pairs of the stable types (the first run had used at most 60 members per type, as run 1 did). (7) Cross-check: k is the number of stable types and only stable types are tested; the figure on the typed offers only is reported next to it. (8) Stability: 10 refits per setting on 80 % samples, the three UMAP seeds in turn; UMAP is fitted once per seed. (9) Old lists are matched on titles; offers of a list outside any type count against it.
Reason: two fresh-context code reviews (round 1: 3 blockers, 8 majors; round 2: 0 blockers, 3 majors). The first complete run (commit e578105) is void because of (2).
Decided by: Claude, for Soma's review.

## 2026-11-14: Funnel step 2 does not pass its quality bar; no type list is accepted yet
Decision: the types of the pre-registered procedure (50/eom: 63 stable and 229 rare types) are not carried into Step 3. In the reader's check (criterion G9) 17 of 30 types hold one kind of programme (57 %; stable types only: 14 of 30); the bar is 80 %. Diagnostics outside the selection rule, each with its own independent reader: 20/eom 19 and 20 of 30; 10/eom 21 and 21 of 30; the catalogue's own subject labels as types 10 and 13 of 30. Two further weaknesses are recorded: the selection between 50/eom and 30/eom is fragile (1.4 points), and 30 mid-sized left-over groups (2,513 full-time offers) are dropped because they are too large for the rare path. The criterion is not loosened. Options put to Soma: redo with the finest setting as a logged deviation, mid-sized groups kept with a flag, and the reader's check repeated on the screened types in Step 3; or another attempt to improve the grouping.
Reason: docs/criteria_funnel_step2.md says that a failed G9 stops the step and is not repaired by hand.
Decided by: Soma chose the first option on 14 Nov 2026 (next entry).

## 2026-11-14: Funnel step 2 is redone with the finest setting; mid-sized groups kept; coherence check moved to Step 3
Decision: (1) `discovery.selection` now takes the smallest min_cluster_size of the grid (10), between the two methods the one with the higher share of offers in stable clusters; the former rule (highest share over the whole grid, 50/eom) becomes the stress spec "clustering". (2) A left-over group above the rare path's size limit with offers of at least 2 institutions is kept as a mid-sized type, flagged "mid-sized, not stability-tested", with a radius like a stable type. (3) Step 3 reads every type that survives the primary screen (10 titles, fresh-context reader, bar 80 %); a failing type is flagged "mixed" and cannot take a gate slot without a full reading of its titles (`screen.type_coherence`). The reader's check on all types (criterion G9) is measured again on the redo and reported; its bar is not changed.
Reason: the pre-registered procedure gave types that are too broad (17 of 30 in the reader's check; bar 24); finer settings did better (10/eom: 21 of 30) but none reached the bar; 30 mid-sized groups (2,513 full-time offers) were dropped. This is a deviation from the pre-registration made after seeing Step 2's types and before any type was screened or scored; the setting was chosen by the reader's check, not by a candidate.
Decided by: Soma ("Yes, redo finer"); rule text by Claude.

## 2026-11-14: Funnel step 2 redo: result, and the types go to Step 3 with the coherence check
Decision: the types of the redo (10/eom: 233 stable, 130 mid-sized, 461 rare) are the type list for Step 3. The reader's check on all types was measured again: 22 of 30 in both samples, below the bar of 24; criterion G9 stays recorded as not passed and the bar is not changed. As decided in the entry above, Step 3 reads every type that survives the screen and flags mixed types. Written down in addition: a setting counts for the selection only if it has at least one stable group (the code's third limit since the first run; the yaml named only two limits when the redo ran, and its wording was completed afterwards, with no effect on the selection because all 10 settings are inside the limits); a mid-sized type can contain a group that was stability-tested and fell below the bar, so its flag "not stability-tested" means "not shown to be stable"; the minor points of the last code review (diagnostic mode, report formatting, tests for some new numbers) are not changed in the code.
Reason: Soma's decision of the same day; review of the redo with 0 blockers and 0 majors.
Decided by: Soma (decision), Claude (run and record).

## 2026-11-15: Funnel step 3: two rules did not work in the first run and are changed (confirmed by Soma)
Decision: (1) Merged candidates: units of one level form a candidate only if every pair of them has centroids inside each other's radius_90 (complete linkage), not through chains. As first written (connected groups) the rule put 411 of 613 bachelor units and 448 of 672 master units into one group each (Mechatronik with Asian studies), and because a group with a unit "at OTH" is dropped as a whole, 840 units were dropped that way. (2) EMI-field screen: the score is now the cosine of an offer's title and focus items to the titles of EMI's modules on centred vectors, and its bar is set on 300 units that a fresh-context reader marked from titles only (28 inside, 21 partly, 251 outside; docs/funnel_emi_labels.csv): the highest score that keeps 95 % of the marked field units. The score as first written (raw cosine to full handbook texts; bar from 11 EMI and 30 other OTH offers) reached AUC 0.71 on these units: Informatik (type 13) and 30 of the 49 marked field units fell outside, and 55 of the 251 marked outside units were inside, among them Philosophie (2 Fächer) and Kunstgeschichte (2-Fächer). Eight measures were compared on the marked units; the changed score had the highest AUC for "yes or partly against no" (0.948; after the two fixes of the second review 0.965). The first run's lists (43 primary units) are void.
Reason: both rules produced results that are plainly wrong, and the first run's primary list followed from them. Both changes were chosen by checks that do not look at any candidate (group sizes; AUC against labels made blind to all scores). The former rules stay as stress specs or as reported numbers.
Decided by: proposed by Claude; confirmed by Soma on 15 Nov 2026 ("Yes, confirm").

## 2026-11-15: Funnel step 3: choices the rules left open
Decision: an offer without a Land or coordinates counts for Germany only (1 offer). Teacher-training share: subject labels without the level marker ("grundständig außer Staatsexamen" is no state examination). Trend: positive yearly values only; the backtest of first-years ends in 2024 (2025 is the Bavarian G9 gap year), graduates in 2025; a unit without a slope is not dropped. Unit score of the EMI screen without OTH's own offers. Competition: each institution and cleaned title once; similar distance-learning offers counted apart; Bavaria's base share over all offers of the level. Merged groups: all counts and flags also for the union. Validity sample: only units with at least 5 similar offers inside the radius; the unit is described by 5 central titles and offers with these titles are not shown; "outside" is every supply offer beyond the radius. Order of the screens: all four in Step 3 (the trend screen needs the pools' backtests, which are therefore computed here); Step 4 reports the demand numbers in full. The reader's verdicts on coherence are kept in docs/funnel_type_coherence.csv and joined to the lists; the frozen lists themselves do not change.
Reason: fresh-context code review of the first run (2 blockers, 12 majors, 12 minors).
Decided by: Claude, for Soma's review.

## 2026-11-15: Funnel step 3: after the second review, the "already at OTH" test and three details are changed (confirmed by Soma)
Decision: (1) A unit is "already at OTH" if an OTH offer of its level is assigned to the type or lies within the type's median member distance of its centroid. As first written (median distance only) 24 of OTH's 46 offers dropped no unit, 7 of the 12 EMI offers among them, because many of the finer types have a very small median distance. A merged group is no longer dropped as a whole: which units share a group depends on the order of merging (other valid groupings give between 0 and at least 52 such drops). A type that only resembles an OTH programme stays; the capture model and the one-programme limit of the gate deal with it. (2) Similar offers are counted once per institution and cleaned title inside the set that is counted; the second run had marked duplicates over the whole file and lost 349 offers in 176 units. (3) The EMI-field score is measured against module titles that name a subject (a handbook's change table, theses, internships and elective placeholders are left out: 15 of 293 titles; "Change History" alone had put one unit on the list), and the unit score is the mean over all offers of the unit, not only those with focus items (206 units had rested on a single offer). (4) The second run's lists (372 primary units) are void.
Reason: second fresh-context review (2 blockers, 6 majors, 9 minors; every number recomputed without mismatch). The changes were chosen by checks that look at no candidate: the share of OTH's own offers that trigger the test, the dependence on the order of merging, and the reviewer's recomputation.
Decided by: proposed by Claude; confirmed by Soma on 15 Nov 2026 ("Yes, confirm").

## 2026-11-15: Funnel step 3: the check of "similar" is marked by three AI readers, not by Soma
Decision: the 100 offers of the validity check (`screen.competition.validity_check`) are marked by three fresh-context AI readers, each alone, without the side and without the key; an offer counts as "yes" if at least two say yes. The pass rule (at least 70 % yes inside the radius, at most 30 % yes outside) and the fallback stay as written. Each reader's own result and the agreement between them are reported.
Reason: Soma did not mark the sheet and asked that the work is done by agents without him. Limit: the check is no longer a person's judgement; wherever the competition counts are called validated, the text says "by three independent AI readers".
Decided by: Soma ("I did not do any marks you have to use your agents and do the work without me"); rule text by Claude.

## 2026-11-15: Funnel step 3: the check of "similar" failed in both rounds; competition counts are flagged "not validated"
Decision: as `screen.competition.validity_check.second_failure` says, the per-type radius_90 stays in force, all competition counts carry the flag "not validated", and the offers half of the differentiation value takes the range 1 to 5 in the ranking. Round 1 (each type's own radius): 46 % "same kind" among the 50 offers inside the radius, 40 % among the 50 outside. Round 2 (the fallback: one common radius of 0.0494, new sample with seed 43): 64 % and 46 %. Needed: at least 70 % and at most 30 %.
Reason: the pre-registered rule. Limits: the marks come from three AI readers of the same model (identical on all 100 offers in round 1, 2 differences in round 2), so they are one judgement and no person has marked the offers; the samples hold only offers at the edge of the radius.
Decided by: the rule; applied by Claude.

## 2026-11-15: Funnel step 5: first counts void (wrong Amberg); three points of the keyword rule settled
Decision: (1) The first counts of 15 Nov 2026 are void: the job board resolved the place "Amberg" to Amberg bei Buchloe (Unterallgäu, 177 km from Amberg in der Oberpfalz), so every "within 100 km" count was for the wrong place. The place is now sent as "Amberg, Oberpfalz", and every reply's coordinates are checked. (2) Hyphens stay in phrases as the rule says ("elektro-"); the first code had stripped them. (3) In the 5 % rule a phrase tied with the third-highest share counts as being among the three; with that reading "management" (42 of 824 types) is dropped. (4) A list is counted on one day: a run stops if the day changes. All keywords and counts are made again.
Reason: fresh-context review of Step 5 (1 blocker, 3 majors). The same error is in the baseline's job snapshots (docs/jobsuche_snapshots.json: the regions amberg_50km and amberg_100km of 15 and 17 Oct 2026 resolve to Amberg bei Buchloe; on 7 Nov the resolution was mixed), so the baseline numbers "within 100 km" and "within 50 km" are not valid; this is a follow-up for the baseline, outside the funnel.
Decided by: Claude, for Soma's review.

## 2026-11-15: Funnel step 6: first table void (anchor formula); choices the rule does not state
Decision: (1) The first capture table (commit 2c89355) is void: its anchor was the mean of per-subject ratios (the reading of run 1); the rule says the pool's students over the pool's Bavarian offers. The code now does that; the Germany-wide value is taken only when the whole pool has no Bavarian offer. The per-subject value is kept as a column for information. (2) Flags added, no rule changed: fewer than 2 weighted Bavarian offers in the pool, pool weight on subjects with offers but no German student in the statistics, one Bavarian comparator, OTH offer within the type's radius. (3) Choices the rule does not state: one distance decay (1.6, the baseline's central value); scale and gross at w central; one site per institution and city at the median coordinates, weight 1 whatever the number of offers; OTH's assigned offers of the unit's level only, one site per city; the anchor's denominator holds offers of all forms, OTH's included; master graduates are all passed exams of the subject (the table has no split by degree); the upper end of the international corridor is gross x share / (1 - share); "in OTH's own region" needs a Bavarian site (analysis/options.py does not ask for that; the baseline's share (c) counts sites outside Bavaria as in the region); capture is per unit, not per merged group (similarity.which_set); the level check uses the five published numbers of the baseline typed into the code, compares the anchor, bachelor only, and leaves out an offer that belongs to no type. (4) The share from OTH is not always larger with w 1.0 than with 0.5 (one unit on neither list, 414 master, where OTH's own offer of the type sits at the new site); the test asks for the order of net-new and of pessimistic against optimistic.
Reason: fresh-context review of Step 6 (2 blockers, 5 majors); all 1,285 units recomputed by the reviewer without mismatch. Open for Soma before Step 8: a floor for the anchor's denominator, a scale shrunk towards 1 with fewer than 3 comparator sites, and whether net-new is scored where the OTH site is a placeholder (all 365 primary units).
Decided by: Claude, for Soma's review.

## 2026-11-15: Funnel step 7: the sample check of the marked rows is done by a second AI reviewer, not by Soma
Decision: In `feasibility_gate.hand_check` the sample check (10 drawn rows per eligible candidate and every "unsure" row) is done by a second fresh-context AI reviewer who does not see the first verdicts. With 2 or more of the 10 rows differing between covered and not covered, the second reviewer marks all rows of the candidate and a third reader settles the rows on which the two differ. Where the two differ and no third reader looked, the more cautious verdict (not covered) holds. The second rater of the rule (the other team member, blind, Cohen's kappa) is unchanged and still open.
Reason: Soma does no hand work (15 Nov 2026) and confirmed this replacement when starting Step 7. The change is made before any Step 7 row exists. Consequence stated in the notes: no person has checked a module verdict; the overlap figures rest on AI readers.
Decided by: Soma (confirmed), proposed by Claude.

## 2026-11-15: Funnel step 7: how the gate list was walked, and a first marking made void
Decision: (1) Gate list: a level with 3 eligible candidates skips its later candidates without looking for their references; they are not counted as tried (the rule's "a 4th eligible candidate of one level is skipped and not counted", read so that no handbook is fetched for a candidate that cannot take a slot). The limit of 20 counts tried candidates, so the list of offers to try reaches beyond position 20 (the first version stopped at position 20; the rows of positions 1-20 are unchanged). (2) A mixed type whose Step 3 reading already showed all its fitted-member titles counts as read in full (573 master: 1 of 2 titles in the main kind; 726 bachelor: 3 of 4); both are "mixed, not a candidate". (3) References: collectors find the handbook on the institution's own site; every request goes through the project fetcher (robots.txt, User-Agent, delay) and is logged (docs/funnel_refs_manifest.json); a handbook behind robots.txt, a login or a request form is a failed try. For TH Mannheim (cybersecurity, reference A) the module texts come from the module detail pages (86 pages), because the overview page has one or two sentences per module. (4) Blind rows: institution names, their distinctive words, cities and acronyms are replaced by "[university]" in the module title and text (4 rows named their university). (5) The first marking is void: the sheet showed the first 1,200 characters of each EMI module, which in EMI's handbooks are form fields (credits, workload, persons), not the content; two markers reported it. The sheet now shows EMI's content and learning outcomes as prepared for module matching (funnel_modules.cleaned), persons removed, and the marking was started again on the new sheet. The void marks are kept outside the repository and not used.
Reason: rule readings and fixes found while running Step 7, before any verdict was computed.
Decided by: Claude, for Soma's review.

## 2026-11-15: Funnel step 7: all module rows are marked again on a fuller sheet
Decision: The rows show the 5 most similar EMI modules plus every other allowed EMI module whose title shares a content word with the module's title (up to 5 more), copies of one module shown once, each EMI text up to 3,000 characters. All 357 rows are marked again by fresh AI markers; the second reviewer marks the drawn and unsure rows blind as before; a third blind reader marks every row on which the two differ, and that verdict holds (before: differing rows counted as not covered). The first pass is kept as a sensitivity and is not the result.
Reason: the review of the first pass found real EMI partners missing from the rows ("Software Engineering", "Mathematik 1", "Theoretical Computer Science" not shown their EMI modules of the same name); the matcher has the true partner in its top 3 for 74 % of modules (Step 1b). Cybersecurity missed the 40 % bar by less than one module per handbook, so the verdicts rested on what the matcher happened to show. Written knowing the first-pass result.
Decided by: Soma ("Yes, re-mark"), proposed by Claude.

## 2026-11-15: Funnel step 7: content counts, not credit points; AI readers are the check; third marking
Decision: (1) A module is covered (E1 or E2) when one EMI module, or two EMI modules together, cover its content as the marking rules say; credit points do not decide. (2) No person repeats the marking; the second rater of the rule (the other team member, Cohen's kappa) is dropped; the agreement of the first and second AI reader is reported. (3) The second reviewer also marks every row of a candidate whose first-marking overlap on any reference lies within 0.10 of a band end. (4) Title matching on the sheet also crosses English and German (a word list), and region names and handbook module codes are removed from the sheet. All 357 rows are marked again on these rules; the second pass is kept as a sensitivity. (5) "Existing resources" needs no new rule: by the supervisor's measure an overlap of at least 40 % with existing lectures is acceptable ("less costs too many resources"), and new modules by current lecturers are not capped (Soma, 14 Nov 2026); every passer states its new teaching in ECTS and professor-equivalents as the condition the faculty has to accept.
Reason: the review of the second pass found that the readers treated credit points in opposite ways and that this decided both key verdicts (computer science passed with 5-ECTS modules covering 8-ECTS modules; cybersecurity failed because a 10-ECTS module was split over two 5-ECTS EMI modules). Soma: "most of the time our EMI do 5 ECTS modules"; a hand check "will be error prone", the AI check goes ahead. Written knowing the second-pass result.
Decided by: Soma (1, 2, 5 from the documents), proposed by Claude (3, 4).

## 2026-11-16: Funnel step 7: the gate walk applies the minimum cohort; communication and media master leaves the gate
Decision: The rule capture.min_cohort says a candidate whose central gross first-years lie below 20 is dropped ("gate"); the Step 7 walk had not applied it. Corrected: such a candidate takes no slot and is not counted as tried. Only communication and media master (gate order 22, gross 12.2) is affected among the tried candidates; it had failed the gate anyway. 438 master (gate order 24, gross 13.5) would not take a slot either. Its master slot goes to the next valid candidate down the order (architecture master, gate order 25; then the walk continues as the rule says). The rows already marked keep their numbers; rows of a new candidate are added after them (`rows --add`), and rows of a candidate that left the walk stay in the files but are not used.
Reason: found while building Step 8 (the stress grid applies the minimum cohort). Correction of an error against the pre-registered rule, not a rule change.
Decided by: Claude, for Soma's review.

## 2026-11-16: Funnel step 8: how the ranking and stress rules were read
Decision: Choices the rule does not state, made in the code of Step 8 and reported: (1) fit "flat from 0.40 upwards" is the value 5 at or above 0.40 and 1 below; (2) "anchor interval widened" moves the outer anchors by a quarter of the interval, half each way (on the log scale for labour), inner anchors stay; (3) under the reading "upper end on one programme" the one-programme limit alone is the upper end; (4) "projected" uses the Step 4 model choice (naive), so it equals unprojected; "foreign added flat" multiplies net-new by 1/(1 - foreign share of the pool's last year); (5) master trend windows end in 2025; (6) the offers half of differentiation is drawn triangular over 1 to 5 with its central value as the mode (rule second_failure; a uniform draw is reported as a reading); (7) the "primary" reference is reference a; (8) tier 2 is shown when the pool's trend in the Laender elsewhere is at least 0; (9) the recommended unit is also measured as the plain Informatik types 13 and 242; (10) 8b reports how many of the six gate candidates stay in the first 20 and the bachelor slot of the recommended unit; the radius specs change only the competition input; four specs need Steps 2, 3 or 5 again and were not run.
Reason: needed to compute Step 8; each choice is stated in the notes with its effect.
Decided by: Claude, for Soma's review.

## 2026-11-16: Funnel step 8: existing resources, one handbook, and the stress values not run
Decision: (1) New modules written and taught by current lecturers count as existing resources: no new professorship, no new lab; the supervisor's own measure (at least 40 % overlap with existing lectures, "less costs too many resources") accepts up to 60 % new content. They are not capped; every result states them in ECTS and professor-equivalents as the condition the faculty has to accept (as settled on 14 Nov 2026). (2) One handbook is what the rule allows for the recommended candidate: the only other offer of its type at a university of applied sciences (Hochschule Hof) blocks scripts in robots.txt. As a check with public data only, the recommendation is also tested against one plain Informatik bachelor handbook (type 242, the largest Informatik type; the offer nearest its centre whose handbook is public and complete), marked the same way in its own files (`funnel_feasibility sens ...`, `docs/funnel_module_marks_sens_*.csv`). The check is reported next to the result and never changes the gate or the decision. (3) The 7 stress values of Step 8b that need Steps 2, 3 or 5 again are not run; they are stated as a limit.
Reason: Soma: "we have to go with our existing resources only and use only publicly available data; you can decide which approach is better".
Decided by: Soma (frame), Claude (approach).

## 2026-11-27: Independent re-check of the funnel; three decisions for the rerun
Decision: The funnel result (Steps 0-8) is preliminary. README, `docs/funnel_explained.md` and the progress notebook
state what an independent re-check (tables, module marking, rule history) confirmed and what it did not. For the
rerun (rules version 4, written and shown to Soma before any rerun): (1) gate breadth: every EMI-field candidate among
the top 20 of the gate order gets a module check, instead of at most 3 per level; (2) marking standard: every module
row is marked so that a strict reading (a current lecturer can write it only when an EMI module or timetable subject
on that topic is shown) and a lenient reading (EMI teaches the parent field) can both be computed, and each candidate
is reported as passing under strict, lenient, both or neither; (3) person check: Soma and the second team member check
the 20-30 rows that decide outside teaching (T/X), reversing the earlier decision against hand checks for these rows
only. How "report both" turns into a verdict is proposed in rules version 4 for Soma to confirm.
Reason: the re-check found that only two plausible EMI bachelors were checked, that N against "new" followed which EMI
modules the sheet showed, and that several deciding rules were set after earlier results.
Decided by: Soma.

## 2026-11-27: Funnel rules version 4
Decision: Rules version 4 (`docs/funnel_rules_v4.md`, block `version_4` in `configs/funnel.yaml`, marking rules
version 4 in `docs/funnel_marking_rules.md`), committed before any step runs again: R1 one candidate per normalised
programme title (Informatik types merged by rule, applied to every unit); R2 module check for every EMI-field
candidate among the first 20 of the gate order, no cap per level (automation and robotics, order 38, stays outside
unless the merged order moves it up); R3-R7 readers record facts (covered, topic, parent field, lab, general) with the
whole EMI module and timetable lists, verdicts computed under a strict and a lenient reading and under a content and
a size reading, language and general-studies modules apart, one set of facts per topic; R8 Soma and the second team
member check up to 40 rows that carry T, X or lab; R9 "new to OTH" as scenarios (model share, 35 %, 50 %) with the
break-even share; R10 a firm existing-resources passer passes under the strict and the size reading, a conditional
passer only under the lenient or the content reading, and the recommendation comes from firm passers only.
Reason: the fixes of the independent re-check (`docs/funnel_recheck.md`).
Decided by: Soma ("Approve as drafted"); drafted by Claude.
Addendum (same day): a fresh review of the approved draft found 26 places where the wording was loose or
contradicted version 3; the binding text in `configs/funnel.yaml` was made exact before any rerun. Four points go a
little beyond wording and are shown to Soma with the commit: a candidate is dropped as a whole only if a title-matched
unit is at OTH; the person check also takes 5 covered or N rows per candidate and shows no AI citations; if the
supervisor rejects a point, the stricter reading becomes primary; the "new to OTH" scenarios do not change the
ranking or the decision. Listed in `docs/funnel_rules_v4.md`.

## 2026-11-27: Rules version 4, R1 merge: exact readings and code fixes
Decision: The merge rule is applied with the exact readings E1-E9 of `docs/criteria_funnel_v4_merge.md`, written
before the run (a title match needs a second unit of the same level with the same title; a partner of one title
group joins it, a partner of two or more joins none; a dropped title group frees its partners; screens stay on single
units). After the fresh review (85 of 85 values recomputed and matching), three code-to-rule differences were fixed:
square brackets are removed like round ones, the candidate number is the lowest type number of all its units, and a
break-even share below 0 is shown as 0 with the flag "net-new below 15 even with none from OTH". No rule was changed.
The job-ad artefact for merged candidates (median over the union of keywords; Informatik 0 ads) is reported and not
changed: a change now would be a deviation after the result.
Reason: rule version 4 committed before the run; the review found no wrong number.
Decided by: Claude (readings and code fixes); the job-ad artefact goes to Soma.

## 2026-11-27: Rules version 4: job-ad measure of merged candidates (deviation) and Informatik as a control
Decision: (1) The keywords of a merged candidate are made by the version-3 keyword rule (labour.keywords, 3 phrases)
applied to the fitted members of all its types, instead of the union of its types' keywords; keywords committed in
`docs/funnel4_keywords.csv` before any request; counts of 15 Nov 2026 where they exist, keywords never counted are
counted once and flagged with their date. (2) The Informatik bachelor gets a module check as a control whatever its
gate order; it competes for the recommendation only if it is among the first 20. Both are deviations after the R1
result; the gate order as written is kept as a sensitivity (`version_4.deviations` in `configs/funnel.yaml`).
Reason: as written, rare variant phrases pulled the median of the union to 0 (Informatik bachelor: "informatik" 685
ads within 100 km, median 0); the control shows how the earlier answer fares under the same marking as the others.
Decided by: Soma ("Fix it and check Informatik too").

## 2026-11-27: Rules version 4: mixed types leave singly; references from the title type (deviations 3 and 4)
Decision: (3) A type flagged mixed leaves its merged candidate singly, like every other screen; the rest of the
candidate stays and is measured without it. (4) A merged candidate's reference curricula come from the centre of its
title-matched type with the most offers; partner types count only for a candidate without a title match. The check
list as written is kept as a sensitivity.
Reason: (3) as written, data science (type 283, 39 offers, one kind of programme) was left out only because two small
partner types (3 and 4 offers) are mixed, which contradicts reading E6 (screens act on single units). (4) As written,
the Elektrotechnik bachelor's references would have been energy and building engineering programmes, because its
partner type Energietechnik has one offer more than the Elektrotechnik type; a reference must be a programme of the
candidate's own kind.
Decided by: Soma ("do the recommended way"); proposed by Claude.

## 2026-11-28: No person check; Step 8 under the professor's conditions as restated by Soma
Decision: (1) The person check of the 40 deciding module rows is not done; all module verdicts rest on the AI
readers and are labelled "AI marks only" (deviation 5 in `configs/funnel.yaml`). (2) Step 8 is run under rules
version 4 with the professor's conditions as Soma restated them: the aim is more students for the EMI faculty through
a new programme; it must match OTH's existing resources; the minimum cohort is 20 first-years; an overlap below 40 %
is ruled out (too many new resources) and above 80 % is not a new programme. The 80 % end is reported in both
readings (share from one existing programme, the primary reading since 14 Nov 2026, and overlap with all EMI
modules).
Reason: Soma: "no need the check go ahead, go for step 8", with the conditions above.
Decided by: Soma.

## 2026-11-28: The final frame (Soma's answers to the open questions)
Decision: (a) no new and no hired lecturers: every module of the new programme needs a suitable existing EMI lecturer;
(b) suitable = same field (lenient marking); (c) overlap at least 40 % and at most 80 % against all EMI modules;
(d) content counts, two 5-ECTS EMI modules may cover one module; (e) electives are filled first from those an EMI
lecturer can teach, compulsory modules cannot be avoided. The timetables are not used for free hours (incomplete;
the university plans hours later); the public module handbooks are the basis. Deviation 6 in `configs/funnel.yaml`.
Reason: Soma: "no new lecturers ... we have to get those lectures with suitability", "40 % is right ... above 80 %
... can not be considered as a new program", "EMI has mostly 5 ECTS modules so we consider that pathway", "take the
recommended step". (e) was proposed by Claude knowing that without it no candidate passes; the result without (e) is
reported next to it.
Decided by: Soma; (e) proposed by Claude.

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

## 2026-11-29: Joint analysis of the funnel and the cross-check
Decision: the two analyses (funnel on soma/funnel: data science bachelor; cross-check on poovallal/dev: IT-Sicherheit)
are combined on branch soma/joint. Nine changes, from Soma's four comments on the study guide and from the
cross-check: full-time only strictly; modules instead of names; international students in the class size; at least 20
candidates with a module check; a step on northern Germany; masters checked; two routes to the candidate list; a
random rule-set sweep; the lecturer rule stays the main test with hired teaching reported next to it. Rules and
criteria: docs/criteria_joint.md, committed before the code. The final frame's results stay in results/final_frame
for comparison.
Reason: two different answers to one question; the comments name real gaps (German students only, same-name merge,
7 instead of 20 candidates checked).
Decided by: Soma (go-ahead on the nine changes); rules drafted by Claude.

## 2026-12-11: Joint analysis, rules version 2 (the professor's changes of the last meeting)
Decision: four rule changes, written before any rerun (docs/criteria_joint_v2.md): (1) new lectures are allowed; the
"suitable EMI lecturer for every module" condition is no longer a gate, the new teaching needed (N and X credits)
becomes a main result; 40 % floor, 80 % ceiling, EMI field, no new lab and minimum class stay; (2) EMI's teaching =
courses offered in the timetables of summer 2026 and winter 2026/27; (3) job market by the trend over the planning
horizon, Germany-wide primary; (4) the first-years trend enters the demand score at the 2032 horizon. Three questions
for Soma (weights for "offered widely, not near Amberg", the lab gate, how new expertise counts in feasibility) and
two for the professor (new staff or existing staff only; Germany or the region for jobs).
Reason: the professor's answers in the last meeting.
Decided by: the professor (content), Soma (rerun with them); rules drafted by Claude for Soma's review.

## 2026-12-11: Joint analysis, rules version 2 amended with Soma's answers
Decision: new lectures by current and new staff; new-expertise teaching limited to 45 credits a year (about one new
professorship), sensitivities 0 and 90; the labour measure is the projected future demand by occupation (BIBB-IAB
projections), history and job ads only as support; weights kept, with a second ranking in the professor's logic; no
new lab (pass/fail); new-expertise credits count double in feasibility, once as a sensitivity.
Reason: Soma's answers (text in docs/criteria_joint_v2.md); limits set by us with their reasoning, as Soma asked.
Decided by: Soma; limit values proposed by Claude.

## 2026-12-12: Emerging-technology side analysis shortened
Decision: one reader per row and the cautious reading for covers on modules not offered (no re-mark) for the 10
emerging-technology handbooks; the main set keeps the full procedure.
Reason: Soma asked to finish quickly with fewer agents.
Decided by: Soma.

## 2026-12-12: Two settings of the version-2 decision written down after the review
Decision: (1) the 10,000 weight draws use a Dirichlet concentration of 50, as in the cross-check's agreed Monte Carlo
(configs/crosscheck_rules.yaml); the written rule did not name a value, and the sweep's 20 is reported next to it
(Technische Informatik 93.9 % at 50, 80.3 % at 20). (2) The 2032 projection caps the yearly trends at +-10 %; it was
in the code only; caps of 5 % and no cap are reported as sensitivities. Both were set before the results, but written
down only after the independent review found them unwritten.
Reason: the review of the version-2 results.
Decided by: Claude, reported to Soma.

## 2026-12-20: Presentation to the supervisor uses route A only
Decision: the slides for the meeting on 21 Dec show one way of finding candidates, route A (grouping by meaning), because one route is easier to explain. The written report keeps both routes and its recommendation.
How: `joint.frame2` run with the version 2 rules unchanged, the candidate list in `walk.csv` restricted to the 7 checked candidates nominated by route A (two of them also by route B). Outputs: `results/joint_v2_route_a/`.
Result: 5 of 7 pass; IT-Sicherheit BA is first (4.35; Data Science BA 3.40, Elektrotechnik BA 3.34), first in over 99 % of the weight draws (97.8 % at concentration 20), clearly first in 15 of 18 single-rule changes and in 51 % of 2,000 rule sets (no passer in 31 %). With no new staff it fails (5 credits of IT law) and Data Science BA is the only passer.
Difference to the report: Technische Informatik BA was nominated by route B only, so it is not in this list; with both routes it is first (4.31 against 4.00). The last slide says so.
Decided by: Soma.

## 2026-12-20: Route A counts international students from Step 1
Decision: the trend, the first-years and the students new to OTH in Step 1 of route A are German plus international, because the target group is both. Rules in `docs/criteria_route_a_total.md`, code `joint.route_a_total` and `joint.route_a_total_rank`, outputs `results/joint_v2_route_a_total/`. This replaces the entry above for the slides; the report is unchanged.
Result: 175 kinds, first 20, 13 in EMI's field, 7 checked module by module, 5 pass. IT-Sicherheit BA 4.02, Embedded Systems BA 3.84, Elektrotechnik BA 2.92, Systems Engineering BA 2.40, Robotik und Automatisierung BA 2.23. IT-Sicherheit is first in 86.5 % of the weight draws (76.2 % at concentration 20), clearly first in 13 of 18 single-rule changes and in 40 % of 2,000 rule sets (no passer in 25 %).
Embedded Systems BA leads with no new staff, under strict marking and, narrowly, without the student trend. Technische Informatik BA is at place 25 and not in the list.
Limits: Embedded Systems and Robotik rest on one handbook and one AI reader each. Two candidates have no usable handbook. Four were not checked by module; none reaches first place in the best-case test, but Informations- und Elektrotechnik BA comes within 0.001 points (3.834 against 3.835), so its exclusion is the weakest one.
Decided by: Soma.

## 2026-12-22: Simplified analysis with two ranking criteria
Decision: after a check for loopholes (12 found, docs/criteria_simple.md) the analysis is redone from Step 1 with three filters (new to OTH, EMI's field, feasible with existing resources) and two ranking criteria (students new to OTH in 2032, 60 %; change of labour demand to 2035, 40 %). Removed: overlap score, teaching effort score, competition, supply gap in the south, trend filter, job ads, minimum of 20 first-years, first-20 cut, best-case test. Rules committed before the run; the earlier results were known.
Result: IT-Sicherheit BA stays first (3.89), then Informatik BA (3.59) and Technische Informatik BA (3.41); first in 10 of 11 single changes. Above it stand Business Analytics & Data Science BA (10 credits over the limit for new staff) and Digital Engineering BA (fails on one of two handbooks because of a materials-testing laboratory).
Limits: three new handbooks have one AI reader; Digital Engineering BA would be first if the laboratory of another faculty may be used.
Decided by: Soma (fewer criteria, new run); Claude (which criteria, reported to Soma).

## 2026-12-22: Simplified analysis, version 2: fixed rules before the ranking, robustness as several tables
Decision: the 40-80 % rule, the limit of one professorship of new staff (45 credits), the timetables as the record of what EMI teaches and "no laboratory EMI lacks" are fixed rules; only programmes that keep them get a place. The ranking keeps two criteria (students 60 %, jobs 40 %). The robustness analysis is five tables with changed settings and all 320 combinations of our own choices. Rules in docs/criteria_simple_v2.md, committed before the run; code joint/simple_tables.py; outputs results/simple_v2/.
Result: IT-Sicherheit BA first (3.89), Informatik BA 3.59, Technische Informatik BA 3.41, Embedded Systems BA 3.40; first in 15 of 18 single changes and in 96.6 % of the combinations (at least 83.8 % if every unchecked programme kept the rules).
Limits: the supervisor's wish for several tables is Soma's reading of the meeting, to be confirmed; 44 of 66 kinds were not compared course by course; the marks are from AI readers.
Decided by: Soma (fixed rules, timetables, several tables); Claude (settings of the tables, reported to Soma).

## 2026-12-23: Final analysis, then closed
Decision: the method of version 2 stays; the open gaps are closed, everything is run once and the rules are then fixed. Rules in `docs/criteria_final_analysis.md` (committed before the run), code `joint.final` and `joint.embedding_check`, outputs `results/final/`, all numbers for the report in `results/final/numbers.json`, summary in `docs/final_analysis_result.md`.
Result: IT-Sicherheit BA first (3.89), Informatik BA 3.59, Technische Informatik BA 3.41, Embedded Systems BA 3.40; first in 15 of 18 single changes and in 85.0 % of the 320 combinations (bar 80 %), so it is recommended by the rule. No programme that was not compared stands above the first in any combination.
Not passed: test F1 (second language model). IT-Sicherheit BA is found again (74 % overlap, 60 students in both), but Systems Engineering BA comes first because its best matching new group (22 % overlap) mixes it with mechanical engineering and teacher training. Only 22 of 66 kinds are found again.
Weak points: with independent errors of the student numbers of 25 / 50 / 100 % IT-Sicherheit BA is first in 65 / 48 / 33 % of the draws. Two changed marks would let Business Analytics & Data Science BA keep the staff rule and come first.
Error corrected: for the 7 kinds merged from several groups the international trend came from the first group only; now from all (at most 2 % of the student number; no place and no share changed). Versions 1 and 2 keep their published numbers.
Not done as planned: Visual Computing MA has no usable second public handbook (Koblenz blocked by robots.txt, Saarland not full-time in the catalogue) and stays at one.
Decided by: Soma (go-ahead for the plan); Claude (settings of the tests, reported to Soma).

## 2026-12-26: Programme decision, a new analysis with fewer criteria
Decision: a new analysis in its own folder `programme_decision/`; the earlier analyses stay as they are. Four yes/no rules (new to OTH and in EMI's field; 40-80 % already taught by the timetables; at most one professorship and no missing laboratory; at least 20 new students in 2032), then two scores of 50 % each (students new to OTH in 2032; future jobs). German and international students are estimated separately from the start, international ones without a region. The job data are the 2026 forecast (QuBe, ninth wave). Rules in `programme_decision/RULES.md`, committed before any number was calculated.
Result: no clear winner. Business Analytics & AI MA 3.36, Digital Engineering MA 3.30, Informatik BA 3.25, Technische Informatik BA 3.19, Visual Computing MA 3.17; IT-Sicherheit BA 2.81 (place 11). The first is first in 18 of 28 single changes, in 14 % of the 1,400 combinations and in 27 % of the draws with student errors of 25 % (bar 80 %). Shortlist by the rule: seven programmes. Full text in `programme_decision/RESULT.md`.
Two runs: in the first run three kinds that were not compared stood above the first place (Informatik BA). By the rule they were compared (round r11, 45 courses): Business Analytics & AI MA and Digital Engineering MA keep the rules, Umweltinformatik MA is below 40 % (38 %). The second run is the result.
Differences to the text of the rules: (1) in the AI cases the search time is set to the average only where it was longer, because software development (61 days) is already easier to fill than the average job (84 days); (2) the forecast gives no search time for occupation group 945 (0 days = no value), so the value of its main group 94 is used.
Limits: the marks of round r11 are from one AI reader who had seen the first run and knew the programmes. Both first programmes rest on one handbook each and fall below 40 % when credits are compared by size; Digital Engineering MA also with an average choice of electives. The official occupation groups count IT security with networks and administration. No person has checked the marks.
Also corrected: README said 12,069 full-time programmes were grouped; it is 14,902.
Decided by: Soma (new analysis, at least 20 students, both student groups from the start, own folder); Claude (scores, weights and tests, approved by Soma before the run).

## 2026-12-26: Programme decision, days to fill a job removed, last run and health check
Decision: the job score is the job growth from 2025 to 2035 only. Soma wants the analysis simple, and the number of days describes an occupation group, not the graduates of a programme. This breaks the rule "no change after the run"; the result of the test "growth only" was known. So both results are reported and the first version is kept in `programme_decision/results/first_version/`. The change and eight health checks were committed before the run (RULES.md, section 7). The analysis is now closed.
Result: Informatik BA 3.72, Business Analytics & AI MA 3.56, Technische Informatik BA 3.48, Visual Computing MA 3.48, Data Science BA 3.27, IT-Sicherheit BA 3.24. No clear winner: Informatik BA is first in 17 of 26 single changes, in 11 % of the 840 combinations and in 42 % of the draws with student errors of 25 %. Shortlist: six programmes. All first eight places are computing programmes.
Health check: 6 of 8 passed. Not passed: H5 (other ways of giving points give another first place) and H8 (with the forecast of 2024 IT-Sicherheit BA is first). H2 passed with a factor of 1.6: our German student numbers are higher than OTH's official average.
Correction during the check: the second calculation in H3 first left out general modules; the written rule counts them as taught. The checker was corrected, the ranking was not touched, and both calculations agree.
Decided by: Soma (removal, last run, health check); Claude (the eight checks, written before the run).

## 2026-12-26: Programme steps, a simpler version built step by step
Decision: a new analysis in `programme_steps/`; `programme_decision/` stays closed and unchanged. Four yes/no rules and two scores of 50 % each: students new to OTH today (2024, German and international together) and job growth from 2025 to 2035. Six steps; after each step Soma sees the result and decides whether to go on. The ranking is shown as five tables with different weights. Left out: student numbers for 2032 and trends, jobs in 2045, days to fill a job, a top-20 cut, a rule that jobs must not decline. Rules in `programme_steps/RULES.md`, committed before step 1 was run.
Reason: Soma wants a version that is simple and can be checked step by step. It is not a blind test; what was known before is listed in the rules.
Decided by: Soma (question, rules, scores, steps); Claude (the exact checks and examples of step 1).

## 2026-12-29: Programme steps, step 2
Decision: the earlier filters are used again, with two changes written before the run. The filter for falling student numbers is gone, because trends are left out (no effect: its 17 cases leave for other reasons). A kind now needs at least two universities that offer it full-time, because the question is about full-time programmes; the earlier count used all study forms.
Result: 1,285 cases, 175 kinds, 60 kinds left (66 before). Four checks passed. The points of the scores are scaled over the kinds left after step 2, so over 60 and not 66.
AI readings (not blind, no check by a person): 45 of the 60 kinds are good, 15 are mixed. Missing in the list, because of mixed groups or the computer filter: Technische Informatik MA, Bioinformatik MA, Kommunikationsdesign MA (12 or more universities each) and three small subjects. Close to an OTH programme: Data Science BA, Film BA, Robotik MA. The readings changed nothing.
Open: Soma decides whether the missing subjects are added.
Decided by: Soma (go-ahead for the plan of step 2); Claude (the exact rule, including the full-time point, reported to Soma).

## 2026-12-31: Programme steps, changes to the list and rule of step 3
Decision: the list goes from 60 to 62 kinds. Added: Technische Informatik MA, Bioinformatik MA and Kommunikationsdesign MA, defined by their titles. Joined: the two kinds Elektrotechnik MA and Elektro- und Informationstechnik MA. Eleven kinds get the mark "close to an OTH programme", which removes nothing. The exact rule of step 3 is in `programme_steps/RULES.md`, section 8.
Reason: the three subjects left step 2 only because their group was mixed or because the computer filter was a little too strict; the two Elektrotechnik kinds are one subject under two names. Written and committed before the student numbers of step 3 were looked at. It is not blind: the numbers of the 60 kinds exist in the earlier version, and eight of them are named in the rules.
Source for the marks: the official list of study programmes and programme pages of OTH Amberg-Weiden (oth-aw.de, read on 31 December 2026, allowed by robots.txt). Answers of an OTH chatbot were only used as hints; one was wrong (it called a general Informatik bachelor the same as Elektro- und Informationstechnik).
Decided by: Soma (the three subjects, the joining, the marks); Claude (title rule, words for the size, checks).

## 2026-12-31: Programme steps, step 3
Decision: no change to the rule after the run. A kind stays with at least 20.0 students new to OTH today (German and international together).
Result: 31 of 62 kinds stay (21 bachelor, 10 master). Five checks passed. Of the added kinds Kommunikationsdesign MA stays (35.3); Bioinformatik MA (14.6), Technische Informatik MA (12.0) and the joined Elektrotechnik MA (11.3) leave. Informatik BA has 23.6 (23.5 by hand from the official files), IT-Sicherheit BA 31.8, Technische Informatik BA 26.2, Data Science BA 23.0.
Limits: the German numbers are high (1.82 times OTH's official average per bachelor programme for the kinds that stay); if they are 1.6 times too high, 14 kinds stay and Informatik BA is not among them. Eight of the nine highest numbers rest on thin data. Six kinds miss the limit by half a student or less. The official tables do not separate full-time from part-time students. The marks are AI readings; no person has checked the list.
Decided by: Soma (go-ahead); Claude (nothing changed after the run).

## 2026-12-31: Programme steps, extra test of step 3 with all related OTH programmes
Decision: a test, no change to the rule or the list of step 3. All related OTH programmes count as a source of students who would come to OTH anyway, not only the closest one. Related = the closest by text, or a main official subject of the kind (at least half of its programmes have it). The rule is the same for all 62 kinds (`programme_steps/RULES.md`, section 9), committed before the run.
Reason: OTH has four programmes related to Informatik BA, and step 3 counts one. A trial by hand gave 19.4 or 17.2 instead of 23.6; this was known before the rule was written.
Result: 27 kinds instead of 31 have at least 20 students in the main version (one place per city). Informatik BA 19.4, Computational Engineering BA 18.5, Data Science BA 18.2 and Smart Systems BA 16.9 fall below 20. In the strictest version 18 kinds are left. If the related programmes of the other universities count too, Informatik BA has 20.1. Three checks passed. A code error (an empty list of places) stopped the first run before any number was shown; it was corrected, the rule was not.
Limits: the main version is stricter for OTH than for the other universities. Some programmes are related only by their official subject.
Open: Soma decides if the main version becomes the rule for all 62 kinds or if the four kinds only carry a flag.
Decided by: Soma (the test); Claude (what counts as related, the three versions, written before the run).

## 2026-12-31: Programme steps, the four kinds below 20 in the extra test stay with a warning
Decision: the list of step 3 stays at 31 kinds, with the student numbers of step 3. Informatik BA, Data Science BA, Computational Engineering BA and Smart Systems BA carry a warning. Step 6 shows the ranking with and without them. If one of them is first, the result says that its student number is uncertain and names the first kind without the four (`programme_steps/RULES.md`, section 9).
Reason: the limit and its rule were fixed before the test; the main version of the test is stricter for OTH than for the other universities; Informatik BA is at the limit (16.4 to 23.6 students, depending on the version).
To be said openly: the result of the test was known, and the decision helps Informatik BA, which was first in the earlier version.
Also corrected: STEP3.md gave only one reason for the highest numbers (few similar places in Bavaria). The second is the big official subject a special programme is counted in: Business Analytics & Data Science BA is listed mostly under Betriebswirtschaft and starts with 52 German beginners per programme. No number changed.
Decided by: Soma (after a recommendation by Claude).

## 2026-12-31: Programme steps, step 3 corrected in two parts
Decision: (1) a new EMI programme is only in Amberg, for a bachelor as for a master; in the first run a bachelor was in Amberg or Weiden, whichever is nearer. (2) All related OTH programmes count as a source of students who would come to OTH anyway (version A of the extra test), not only the closest one. The four warnings are gone, and step 6 shows one ranking. The exact rule is in `programme_steps/RULES.md`, section 10, committed before the new numbers were calculated.
Reason: (1) was an error. All 12 EMI programmes in the study catalogue are in Amberg, and a programme that shares 40 to 80 % of its lectures with EMI has to be there. The setting was copied from the first analysis without a written reason; a question of Soma led to it. (2) With Amberg alone, the closest programme of Informatik BA is in Weiden, so only 4 % of its students would count as coming to OTH anyway, although OTH has three computing bachelors in Amberg.
To be said openly: the effect of each change alone was known, and it was expected that Informatik BA leaves. Both changes together were not calculated before. This replaces the decision to keep four kinds with a warning.
Decided by: Soma (both changes, after a recommendation by Claude).

## 2026-12-31: Programme steps, result of the corrected step 3
Decision: no change to the rule after the run. A programme stays with at least 20.0 students new to OTH today.
Result: 26 of 62 stay (16 bachelor, 10 master); the first run had 31. Five leave: Informatik BA (17.2, before 23.6), Data Science BA (17.7), Computational Engineering BA (17.8), Robotik und Automatisierung BA (18.1) and Smart Systems BA (17.2). None comes in. IT-Sicherheit BA has 26.9, Technische Informatik BA 24.5. Six checks passed; the size check is close to its limit (German numbers 1.91 times OTH's official average, limit 2). Two programmes were counted again from the official files with separate code: IT-Sicherheit BA 27.1, Informatik BA 17.2.
What if: 17 tests, one assumption changed at a time. IT-Sicherheit BA stays in 16, Informatik BA would come back in 5. The number of programmes that stay is between 9 and 45.
To be said openly: the correction removes the programme that was first in the earlier version. This was expected when the rule was written.
Found while the sources were checked for the explanation: the German number of a master is 50 for every 100 final exams, and this has no source. The table counts all final exams (bachelor, master, doctorate). In the technical subjects in Bavaria 8,780 people started a master in winter 2024/25, 5,748 of them after studying in Germany (Bavarian statistics office, B3120C 202400, table 2.2); this is at most about 33 for every 100 German final exams (17,221 in 2025, Destatis 21321-0006). With 30 instead of 50, 20 programmes stay, and six masters leave. Nothing was changed.
Also found: the number of Film BA (50.5) is not usable as it is. The only Bavarian bachelor listed under a film subject is OTH's own Digital Design. The programme carries the flag "thin data".
Open: Soma decides before step 4 if the number for masters is corrected.
Decided by: Claude (nothing changed after the run).

## 2026-12-31: Programme steps, a wrong number in the note about masters
Correction: the entry above says that a master is started by at most about 33 people for every 100 final exams. This is wrong. The 5,748 people are only those who started in winter, but the 17,221 exams are of a whole year, and many people start in summer: about 44,500 people started a technical programme in Bavaria in the study year 2024, only about 33,900 of them in winter (same report, tables 1.4 and 2.2). The estimate of 27 that was given to Soma has the same error.
Better source: exams at the Bavarian universities in the exam year 2024 (Bavarian statistics office, B3320C 202400, table 3), Germans only. Technical subjects with Informatik: 17,227 final exams, of them 10,001 bachelor (58 %) and 6,330 master (37 %). Law, business and social sciences: 7,504 of 26,033 are master exams (29 %). Mathematics and science: 2,077 of 6,775 (31 %). Art and design: 204 of 1,667 (12 %; the artistic degrees of the art colleges are not divided into bachelor and master). About 7 % of the Germans stop a master in the first four semesters (DAAD and DZHW, Wissenschaft weltoffen 2026, page 52), so in the technical subjects about 40 people start a master for every 100 final exams.
Effect that is known before a rule is written: with 40 instead of 50 for every master 23 programmes stay, and Medienmanagement MA, Business Analytics & Data Science MA and Computational Science MA leave. A version with an own number for every subject group was not calculated.
Also checked, after a question of Soma: the international number is different for every subject (1.5 to 6.9 per programme), but a bachelor and a master of the same subject get the same number. For all subjects together a bachelor programme in Germany has 4.0 foreign beginners (38,840 in 9,703 programmes, winter 2024/25, Destatis 21311-0013) and a master programme 5.3 (53,794 in 10,169, study year 2024, Wissenschaft weltoffen 2026, page 43), or 6.7 with those who did a bachelor in Germany. We use 5.3 for both. An own number would be about 1 student less for a bachelor and about 1 more for a master. We found no public table with subject and degree together.
Nothing was changed in the calculation or in the list. The sentences in RULES.md, STEP3.md and CLAUDE.md were corrected.
Found by: Claude, while a question of Soma was answered. Open: Soma decides before step 4 if the number for masters is corrected.

## 2027-01-01: Programme steps, new number of Germans who start a master
Decision: every official subject has its own number of Germans who start a master for every 100 German final exams, instead of 50 for every subject. It is the share of exams after a first degree in the subject (Bavaria 2024), times the part of them that are German master exams in the subject group, divided by 0.93 for people who stop. Everything else in step 3 stays. The exact rule, what was known before and the checks are in `programme_steps/RULES.md`, section 11, committed before the run (5bfc55c).
Reason: the 50 was a guess without a source and too high, see the entry above. Example: it said that about 218 Germans start a master in Grafikdesign in Bavaria every year, but in 2024 only 69 people finished anything after a first degree there.
To be said openly: Soma agreed to one number for every subject group. While the rule was written, Claude found that this is not exact enough and used one number for every subject: in Wirtschaftsinformatik at most 33 of 100 German exams can be master exams, but its group has 37. No number of a programme was known at that point. With one number per group also 20 programmes stay, but Wirtschaftsinformatik MA instead of Business Analytics & AI MA.
Result: 20 of 62 stay (16 bachelor, 4 master); the second run had 26. Six masters leave: Kommunikationsdesign MA (16.0, before 35.3), Game Design MA (12.8, before 35.0), Wirtschaftsinformatik MA (15.9, before 25.1), Medienmanagement MA (17.1, before 23.7), Business Analytics & Data Science MA (16.9, before 21.6) and Computational Science MA (18.1, before 20.2). None comes in, no bachelor changed. The four masters that stay are Quantum Engineering MA (35.3), Digital Engineering MA (28.8), Business Analytics & AI MA (23.1) and Visual Computing MA (22.4); all four have thin data. Seven checks passed. Separate code counted 11 masters again from the official files, with differences below 0.01.
What if: 18 tests. IT-Sicherheit BA stays in 17, Informatik BA would come back in 5. The number of programmes that stay is between 6 and 41.
Extra calculation after the run, information only: the official table of foreign beginners does not separate bachelor and master. With the split of all of Germany (3.4 international beginners per bachelor programme and 5.3 per master programme, study year 2024, Wissenschaft weltoffen 2026, page 42) the same 20 programmes stay.
Still weak: the part for German master exams is the same for all subjects of a group; the 7 % counts only people who stop in the first four semesters; the share is from 2024 and the exams are from 2025.
Decided by: Soma (that it is corrected); Claude (the exact rule, before the run; nothing changed after it).

## 2027-01-01: Programme steps, reason for the year 2024 corrected
Correction: RULES.md called winter 2024/25 the newest data. This is not exact: winter 2025/26 is already in the same table (Destatis 21311-0015). The year stays, with the right reason: 2024/25 is the last normal year. In 2025 almost no class of the Bavarian Gymnasium finished, because it went back from 8 to 9 years (people who finished school and may study: 55,017 in 2024, 27,575 in 2025; KMK, Dokumentation 251), and the German beginners in Bavaria fell from 49,527 to 37,400.
To be said openly: with the beginners of winter 2025/26, 10 of the 16 bachelors reach 20, and no other programme comes in (extra calculation, information only). No number, rule or list changed.
Found by: Claude, while the evidence for step 3 was collected. Decided by: Soma (go-ahead for the correction).

## 2027-01-01: Programme steps, exact rule of step 4
Decision: the 20 programmes of step 3 are compared with the courses in EMI's timetables. The rule, what was known before and the checks are in `programme_steps/RULES.md`, section 12, committed before a handbook of the four new programmes was opened. Two additions to the old plan: (1) Online-Medien BA, Medienmanagement BA, Elektrische Energiesysteme BA and Elektromobilität BA are compared now, not only if one could come first. (2) Every course of all 20 programmes is read again by new AI readers who do not see the programme, the university or the earlier answers. Before, this was planned for six programmes.
Reason: the same rule for every programme. Several results are close to a limit (Systems Engineering BA 42.2 %, Business Analytics & AI MA 42.9 %, Technische Informatik BA 79.7 %).
New: each programme gets "yes", "no" or "open". Open means that the answer depends on courses where the two readings differ. Soma and Poovallal decide only these courses; an AI does not decide them.
To be said openly: Soma was told that the 16 programmes had been read by one AI reader. This was not exact: five of them already had two readers, and a third where the two differed. They are read again all the same, so that all programmes have the same new reading.
Decided by: Soma (both additions); Claude (the exact rule, before the work).

## 2027-01-01: Programme steps, handbooks of the four new programmes and the sheets for the readers
Decision: the handbooks of Stuttgart (Online-Medien-Management), Würzburg-Schweinfurt (Medienmanagement), Aschaffenburg (Erneuerbare Energien und Energiemanagement) and Ingolstadt (Elektrotechnik und Elektromobilität) are used. Each was the first in the fixed order, all are public, and robots.txt allows them. All 906 courses of the 25 handbooks go to new AI readers with the brief in `programme_steps/step4_brief.md`. The details are in `programme_steps/RULES.md`, end of section 12, written before the first reader started.
Found while the sheets were made: (1) the earlier list of EMI's courses often showed the learning goals and cut off the contents, and for some courses it showed only the headings of the form. (2) The earlier sheets hid the word "Elektrotechnik" in seven course titles and some texts, because it is part of the name of one university's faculty. The new sheets show the contents first and hide only names of universities, cities and programmes. The earlier answers are not changed; they stay reading 1.
Reason for an own AI reader for reading 1 of the four new programmes: the AI that wrote the rules knows which programme a course belongs to.
Decided by: Claude (details, before any answer of a new reader was known).

## 2027-01-01: Programme steps, result of step 4
Result: 8 of the 20 programmes keep the three rules with every mix of the two readings ("yes"): Film BA, Online-Medien BA, Medienmanagement BA, Digital Engineering MA, Elektrische Energiesysteme BA, Systems Engineering BA, Visual Computing MA, Medien und Kommunikation BA. 6 are "open": Game Design BA, IT-Sicherheit BA, Elektromobilität und autonomes Fahren BA, Technische Informatik BA, Embedded Systems BA, Business Analytics & AI MA. 6 are "no": Business Analytics & Data Science BA, Digital Engineering BA, Quantum Engineering MA, Elektromobilität BA, Medizinische Informatik BA, Games Engineering BA. 14 programmes go on to step 5. All six checks passed; the two readings agree on 797 of 906 courses (88.0 %). Details: `programme_steps/STEP4.md`.
Correction after the first calculation: the rule says that every mix of the two readings counts, but the code tried only two mixes and took them for the limits. For Digital Engineering MA the "lowest" value was above the "highest". Now every mix is calculated (3,286). One answer changed: IT-Sicherheit BA from "yes" to "open", because 3 of its 256 mixes are above 80 % (at most 80.2 %). No limit and no answer of a reader was changed. The first result was seen before this repair.
To be said openly: no person has checked a course. Five of the nine new readers ended before their own last look at their answers; all answers were saved and have no formal error. The readers saw at most 1,000 letters of every EMI course. Four of the six "no" rest on one single course that needs a laboratory.
Open: 25 courses for Soma and Poovallal (`programme_steps/results/step4_to_decide.csv`), only needed if an open programme could come first. Question for the faculty: may EMI use the materials laboratory of mechanical engineering? If yes, Digital Engineering BA keeps all three rules.
Decided by: Claude (repair of the code, as the written rule says); Soma decides if step 5 starts.

## 2027-01-01: Programme steps, a person checks courses before step 5
Decision: 39 courses go to Soma and Poovallal before step 5 starts: the 25 courses that decide the six open programmes, the 4 courses that alone make a programme a "no" because of a laboratory, and 10 courses drawn by chance where both AI readings agree. The rule and the use of the answers are in `programme_steps/RULES.md`, section 13, written before the page was built.
Change: section 12 planned the decision only if an open programme could come first. Reason for doing it now: nobody knows the ranking yet, so it cannot influence an answer.
Help on the page: an AI writes the topics of every course in short English and puts the closest lines of EMI's courses next to them. The person gives the answer. The page does not show the answers of the AI readers. It stays outside the repository, because it has texts of other universities.
Decided by: Soma (check before step 5, as a page); Claude (details).

## 2027-01-01: Programme steps, Soma's check of step 4
Result: Soma answered all 39 courses. 10 of the 20 programmes keep the three rules, 10 break one, none is open. The six open programmes: IT-Sicherheit BA and Embedded Systems BA are "yes"; Technische Informatik BA and Elektromobilität und autonomes Fahren BA are "no" (more than 80 % taught); Game Design BA and Business Analytics & AI MA are "no" (less than 40 %). The other 14 programmes did not change. The earlier result is in `programme_steps/results/step4_before_check/`.
Control: on the 10 courses drawn by chance, Soma and the AI readings agree 10 times (target 8).
To be said openly: the notes in the file were written with the help of an AI, and the file first came without a name. It was used only after Soma confirmed that every answer was checked by Soma and compared with a second AI model. Before this confirmation Soma knew what the answers would change; no answer was changed after that. So the agreement of 10 of 10 is not fully independent of an AI. IT-Sicherheit BA has 79.92 % in one handbook, and one changed answer would make it a "no"; the limit of 80 % was not changed.
Open: Poovallal has not answered. May EMI use the materials laboratory of mechanical engineering?
Decided by: Soma (all 39 answers); Claude (the calculation, by the rule written before).

## 2027-01-01: Programme steps, step 5: links to jobs and rule saved before the forecast is opened
Decision: only job growth from 2025 to 2035 gives points; jobs today and AI are notes without points; the words strong, medium and weak have limits that were fixed before the numbers. First the links and the rule, then the numbers.
Links corrected by the official list of job titles: Film BA and MA get group 944 as main group (Filmemacher/in), Animation and Game MA in the same way, Visual Computing BA and MA get 232 as main group (Computervisualist/in). Three links are new (Technische Informatik MA, Bioinformatik MA, Kommunikationsdesign MA).
Not used: the complete tables of the shortage analysis (blocked by robots.txt). The reports about jobs for graduates are used instead.
Decided by: Soma (only growth gives points, and the order); Claude (links, by the official list). What was known before: programme_steps/RULES.md, section 14.

## 2027-01-01: Programme steps, result of step 5
Result for the 10 programmes that passed step 4: strong: Embedded Systems BA (+8.6 %), Visual Computing MA (+4.8 %), IT-Sicherheit BA (+4.2 %), Digital Engineering MA (+2.2 %), Medien und Kommunikation BA (+1.1 %); medium: Film BA (-0.8 %), Online-Medien BA and Medienmanagement BA (-1.1 %), Systems Engineering BA (-1.4 %); weak: Elektrische Energiesysteme BA (-3.1 %). All jobs in Germany: -2.8 %.
Made clear while calculating: the older forecast has no value for 2025 and 2035, so they lie on a straight line between its years; two notes were added without points (effect of rounded numbers, unemployed people and free jobs where there is no unemployment rate).
Effect of the two corrected links: Film BA from -1.7 % to -0.8 %, Visual Computing MA from +8.3 % to +4.8 %.
Corrected: the numbers +4.2 % and +9.7 %, known from the earlier version, belong to IT-Sicherheit BA. The rule named Informatik BA by mistake.
To be said openly: the forecast counts all people in a job group, also without a degree; IT security has no own group; no person has checked the links.
Decided by: Claude (calculation by the written rule); Soma decides if step 6 starts.

## 2027-01-01: Programme steps, a person checks the links of step 5 before step 6
Decision: a person checks the links from programme to jobs of the 10 programmes before step 6. The rule was written first (programme_steps/RULES.md, section 15), then the page (programme_steps/step5_check.py, step5_check.html, step5_check_texts.json).
Reason: the links carry the whole step 5 and an AI made them.
The page shows for each programme what two universities say about the jobs, the 26 job groups of the links and 31 others that could fit. It shows no growth numbers, but it is not a blind check: Soma has seen the result of step 5.
State: the page is ready, no answers yet.
Decided by: Soma.

## 2027-01-01: Programme steps, two links of step 5 changed after the check
Decision: Visual Computing BA and MA get computer science (431) as main group before media design (232); Online-Medien BA gets marketing (921), media business (923) and computer science (431). Digital Engineering BA and MA keep their link, because the answers call it a close decision and "not sure" changes nothing. The other links stay.
Reason: the universities name mostly image processing, AI and software for Visual Computing, and web development, e-commerce and online marketing for Online-Medien.
Result: Visual Computing MA from +4.8 % (2.86 points) to +8.3 % (3.57); Online-Medien BA from -1.1 % (1.65, medium) to +2.9 % (2.46, strong). Now 6 strong, 3 medium, 1 weak. The result before the check is in programme_steps/results/step5_before_check/.
To be said openly: an AI filled the page and all 57 answers are the same as its draft; Soma wrote in the chat that Soma checked them. The growth numbers were known, and both changes give more weight to the group that grows the most.
Decided by: Soma (two of three proposed changes), on a proposal by Claude.

## 2027-01-01: Programme steps, step 6, the ranking
Decision: five tables with the weights students/jobs 30/70 to 70/30; the 50/50 table gives the first place. Film BA is shown without a place, because its number of students is not usable (1.4 Bavarian programmes behind it; 50.5 with Bavaria, 16.1 with Germany). The rule was saved before the calculation (programme_steps/RULES.md, section 16).
Corrected before the calculation: the plan said that Film BA would have about 18 students if OTH's Digital Design is counted as a whole programme. The right number is 40.1. Soma had said yes to the plan with the wrong number; Soma is told.
Result: Embedded Systems BA 3.06 (leading option), Visual Computing MA 2.99 (too close to call), Online-Medien BA 2.90, IT-Sicherheit BA 2.74, Digital Engineering MA 2.61, Medienmanagement BA 2.32, Medien und Kommunikation BA 2.24, Systems Engineering BA 2.05, Elektrische Energiesysteme BA 1.95. With 60/40 and 70/30 Online-Medien BA is first.
To be said openly: with its number of 50.5 Film BA would be first in the main table; with the links before the check of step 5 Embedded Systems BA would be first in all five tables; the first three programmes have thin student data.
Decided by: Soma (plan and Film BA without a place); Claude (calculation by the written rule).

## 2027-01-01: Programme steps, Film BA stays without a place
Decision: Film BA keeps no place in the ranking of step 6. Soma confirmed this after the wrong number (18) was corrected to 40.1, and after seeing the ranking and that this choice decides the first place.
Reason: its number of students rests on 1.4 Bavarian programmes and changes from 50.5 to 16.1 with the data of all of Germany.
Decided by: Soma.

## 2027-01-02: Report on the programme steps, plan and sections 1 to 3
Decision: a new report in `Report/AI_Project_Report/` (at most 20 pages without title page, contents, references and appendix), eight sections, one programme (Embedded Systems BA) as the example in all sections, small extracts of the real data, about 15 references. It describes only the final method; what stays open and the corrected rules are named in the limits. The four rules are numbered in the order of use (field, students, 40 to 80 %, staff and laboratory), so the numbers differ from programme_steps/RULES.md. Written in three parts; Soma reads each part before the next one.
Numbers: taken from the result files by `programme_steps/report.py` into `numbers.tex`; a test compares both.
Not in the repository: the old report used as a template and the form folder (`Report/Abschlussarbeit/`, `Report/Formalia/`), because the repository is public. The old report in docs/report_final stays as it is.
Decided by: Soma (plan, 20 pages, data extracts, no history in the text); Claude (text of the draft).

## 2027-01-02: Report, new structure with one methodology section
Decision: section 3 is now the methodology and explains steps 1 to 6 one after the other, each with question, data, method and reason, sample calculation and result; then discussion and conclusion. This replaces the eight sections and the limit of 20 pages.
Reason: Soma finds it clearer to follow the steps in the order in which the work was done.
Numbers: the counts of the cleaning (degree, country, form of study) are made by `programme_steps/report.py` into `programme_steps/results/report_cleaning.json` and must add up to the numbers of step 1.
Decided by: Soma (structure, page limit); Claude (text of the draft).
