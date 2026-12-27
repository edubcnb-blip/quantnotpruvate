# Sports Guide research extension — 2026-12-27

Scope: independent offline TRACK_ONLY lab on PR #79 head
`c769dcba2a6fd01dee607e7b8e047eafc3ca87e4`, audited main
`af544cbc6b5cb9c59f3446a73fd5b701537ee5c3`. No production imports,
cron changes, API keys, odds, lock mutations, public data or private ledger.
The repo is publicly visible; never commit raw input files, private observations, credentials,
or the user's supplied PDF.

## Existing versus missing

| Guide item | Existing evidence | Increment / gap |
|---|---|---|
| NBA box scores and points/minute | player_history.py uses observed final ESPN player records, 4/20 recency and exposure shrinkage; player_shadow.py and prop pipeline exist | Independent last-10 points/minutes with authentic pregame minutes and matched last-10 average; no live NBA.com ingestion |
| NBA availability | free_sources.py probes official injury index but explicitly does not parse PDFs; pregame_context.py records provider injury groups | Timestamped official reports and independently verified rotation/minutes still absent |
| NFL data | free_sources.py reads nflverse schedule only; sports_engine.py and intelligence_engine.py cover NFL | New four-game pass/run EPA classifier; no timestamped PBP cache wired |
| NFL availability/weather | pregame_context.py provides schedule/rest and available injury evidence | Archived forecast, verified starter announcement and point-in-time weather not added |
| Supervised learning | PR #79 ml_lab.py includes L1 logistic, tree, KNN, NB, Ridge and chronological folds; shadow_research.py uses LR/RF/GB and embargo | New independent feature-specific NFL logistic vs training home-win prior, and NBA MAE vs last-10 baseline |
| Soccer/MLB | Not in shadow_research.py SPORTS or intelligence_engine.py SPORTS (NBA, NFL, NHL, NCAAB, NCAAF) | Deferred, not requested for implementation |

## Sources and rights (documentation review, not legal advice)

- [nba_api](https://github.com/swar/nba_api): MIT for client code, not underlying data.
  [NBA terms](https://www.nba.com/termsofuse) restrict NBA statistics to news/private
  noncommercial use and prohibit gambling-related uses. Do not connect this NBA.com
  source to Quant's wagering-related workflows absent written permission. Use only
  independently authorized data. Official injury index reachability does not establish
  permission for scraping or reuse. No NBA feed called or installed.
- [nflverse data](https://github.com/nflverse/nflverse-data) and [licensing](https://github.com/nflverse):
  standard PBP dataset falls under the published CC BY 4.0 terms, with attribution;
  check asset-specific exceptions (e.g. FTN share-alike data not used here).
  [PBP release assets](https://github.com/nflverse/nflverse-data/releases/expanded_assets/pbp)
  list free compressed CSV assets for 2023/2024 and other seasons. A HEAD request
  for 2024 returned HTTP 302; full binary body not downloaded, parsed or validated.
  [PBP dictionary](https://nflreadr.nflverse.com/articles/dictionary_pbp.html).
  Attribution: nflverse/nflfastR, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
  transformed into four-game EPA averages and aggregate evaluation metrics.
- [football-data.org](https://www.football-data.org/pricing) offers a restricted free
  plan (12 competitions, delayed results, 10 calls/minute); account/token and
  redistribution terms would need separate confirmation. [StatsBomb](https://github.com/hudl/open-data)
  provides selected data for research with attribution/logo obligations; commercial
  rights not cleared. International results CSV license not verified.
- [Baseball Savant](https://baseballsavant.mlb.com/statcast_search) provides pitch
  search. MLB reuse rights, Retrosheet terms, weather and NFL injury-source rights
  remain unverified for this application. No new acquisitions from these sources.

## Executable contract

Python 3.11+ using existing requirements.txt; tested Python 3.12, sklearn 1.8.
Run synthetic tests (no network):
```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m unittest -v test_ml_lab test_ml_lab_sports_guide
```

Run real research only in approved overnight 02:00–03:00 ET window, using local
read-only cached data. No downloader, API or automatic job is added. Reports go to
stdout; redirect to a local ML Lab artifact, not public/ or production files.
Exit 2 signifies an unscorable experiment; malformed input fails nonzero.

NBA JSON object:
```json
{"appearances":[{"game_id":"g1","player_id":"p1","start_utc":"2025-01-01T00:00:00Z","observed_utc":"2025-01-01T03:00:00Z","minutes":30,"points":18}],
"projections":[{"game_id":"g2","player_id":"p1","observed_utc":"2025-01-02T00:00:00Z","projected_minutes":31}]}
```
Example (requires at least ten prior played games and a timestamped projected-minutes record):
```
python ml_lab_sports_guide.py --as-of 2026-12-28T07:00:00Z --nba-json /local/authorized-nba.json --nba-authorized
```
Authorization flag is an explicit operator attestation, not license verification.
Zero-minute appearances excluded from scoring; no actual minutes substituted;
candidate and last-ten average scored on identical appearances. Report missing
history, missing projections, coverage and MAE. Forecast cutoff is one hour pregame.

NFL game metadata JSON list (independent schedule/results and contemporaneously
archived final/PBP availability):
```json
[{"game_id":"2024_01_BAL_KC","season":2024,"home_team":"KC","away_team":"BAL",
"start_utc":"2024-09-06T00:20:00Z","observed_utc":"2024-09-06T10:00:00Z",
"home_score":27,"away_score":20,"pbp_complete":true}]
```
Example row illustrates schema only, not verified historical observation.
Use the timestamp at which the exact provided final outcome AND exact complete PBP
version were recorded available. A modern revised historical download does NOT
establish this timestamp. Don't manufacture it from kickoff or current download
date. Set pbp_complete only after checking game identity and completeness; missing
or incomplete prior games prevent features. Verify manifests externally; this code
cannot independently prove timestamp truth or detect all omitted plays. It rejects
duplicate game/play identities and missing EPA/possession on eligible plays.
Use nflverse CSV or .csv.gz cached files, with original columns game_id, play_id,
posteam, play_type, epa, qb_scramble, sack, qb_kneel, qb_spike.
```
python ml_lab_sports_guide.py --as-of 2026-12-28T07:00:00Z --nfl-games /local/final-games.json --nfl-pbp /local/play_by_play_2023.csv.gz /local/play_by_play_2024.csv.gz --holdout-season 2024
```
Pass/dropbacks include sacks and scrambles; runs are designed runs; kneels, spikes,
non-pass/run plays excluded. Pool EPA by play count across last four observed
completed games in same season rather than across seasons. Tied games can inform
feature history but are excluded as binary labels. 80+ earlier-season labeled
games with both classes required. StandardScaler and logistic regression fit only
earlier-season data whose outcomes were known before first holdout forecast.
No test-season outcomes used to fit weights, and current game plays not used to
construct its own predictors. Baseline is training home-win frequency, not Champion.
Report log loss, Brier, accuracy, matched sample count, coverage and source SHA256.

## Evidence and restrictions

Synthetic fixtures only; no real-game skill, ROI or production grade inferred.
The new module is standalone beside ml_lab.py, not imported by it; the existing
nightly job is unchanged. Real training requires authorized NBA data and pregame
minutes archives; NFL requires complete season PBP and point-in-time game/PBP
availability. No real data committed, no paid or sportsbook API usage. No promotion,
main merge, scheduler change or Cloudflare deployment outside the maintenance window.
