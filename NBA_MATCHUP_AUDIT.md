# NBA matchup metrics audit v1

Research only; no production routing, money mode, locks, ledger, model archive,
frozen Challenger, API quotas or other-sport changes. This is not a promotion.

## Source findings

Audited all four notebooks, requirements, README, and MIT license from
[Pirkn/NBA-Game-Outcome-Prediction](https://github.com/Pirkn/NBA-Game-Outcome-Prediction/tree/b9fcd628992acbb725edc8cc3b53e61790838adc).

- Source README advertises Ridge 65.05%, XGBoost 64.8%, NN 66.9%;
  stored cells reproduce **reported outputs**, not independent runs: 65.05%,
  64.77%, and 65.7242%. Home-only reported baseline 57%.
- Missing historical/daily CSVs; no independent reproduction of those figures.
- Global MinMaxScaler before season split leaks held-out distribution; Optuna
  tunes with same season replay used for headline evaluation. NN uses row splits
  without a verified chronological game boundary, and precision thresholds are
  selected in-sample. Two mirrored rows may double-count or disagree.
- Head-to-head empty rate defaults to 50 although populated rates are 0–1.
  Home/away early venue rates may be uninitialized or retain a preceding value.
  Some next-game predictors are lagged/given an ambiguous as-of cutoff;
  merge uses team/date keys, not exact event ID. Elo preseason shrink happens
  after recording pregame rating. Player maxima/duplicate NN feature names and
  interactive notebook state impede reproducibility.
- Reuse concepts, not notebook execution or protected/unsupplied scraped data.

## Existing and added metrics

Champion archive: 8 inputs (overall win rates, margins, differences, counts).
Existing advanced isolated research already has fixed Elo, uncertainty Elo,
season/venue, rest, score-rate and 10-game possession/offensive/defensive rating.
New NBA-only arm uses explicit game identity and pregame 1h cutoff with 24h
final embargo. Scores use one row per game, no fabricated missing box stats.
Unknown NBA venue uses a documented nominal home prior (60 Elo points); neutral
venue removes it. This prior is not optimized.

| Feature | Formula or treatment |
| --- | --- |
| Margin Elo | E = 1/(1+10^(-rating difference/400)); R'=R+K(actual-E). K=min(60,20*(abs(margin)+3)^0.8/max(3,7.5+0.006*(winner rating-loser rating))); offseason 25% pull toward 1500 before expectation |
| Opponent win rate | (wins+2)/(games+4), last ten H2H; separate current season count/rate |
| Venue win rate | same smoothing, season home/away sample; interaction with H2H; both counts visible |
| Streak/rest | signed consecutive wins/losses; hours since prior eligible result, capped at 336 |
| Score windows | 10/20 games: win rate, points for/against, margin, margin SD, sample count |
| FG%, 3P%, FT% | made / attempted |
| eFG% | (FGM + .5*3PM)/FGA |
| TS% | points/(2*(FGA+.44*FTA)) |
| Three-point / FT attempt rates | 3PA/FGA; FTA/FGA |
| ORB% | ORB/(ORB+opponent DRB) |
| TOV% proxy | TOV/(FGA+.44*FTA+TOV) |
| Possessions proxy | FGA+.44*FTA-ORB+TOV; mean of both teams |
| Offensive/defensive/net rating | 100*points scored/allowed per estimated possession; ORtg-DRtg |
| Assist/steal/block proxies | AST/FGM, STL/estimated possessions, BLK/opponent two-point attempts |
| Rolling shooting/efficiency | 10/20 games with per-metric counts, three measured samples minimum; both teams and differences |

No new provider calls: the existing bounded final boxscore parser retains NBA
metrics when source values exist; old cached boxes lack newly added values and
will not be automatically refetched. Strict completeness for box-model eligibility
is intentional. Player maxima, injuries, lineup/usage and player plus-minus are
not added until source coverage, timestamps and validation are available.

## Validation

Daily chronological walk-forward; label embargo before training fold start;
training-fit scaling only; >=40 eligible games and two classes, fixed
hyperparameters; Ridge classification, basic eight-input LR vs full score
matchup LR, optional box-enriched LR vs score LR; fixed non-fitted plain and
margin Elo. Report accuracy, Brier, log loss, ROC AUC, home precision/recall,
calibration bins, matched cohort counts and paired day-block Brier intervals.
Exact verified archived Champion forecasts only, no fabricated Challenger.
Candidate forecasts are retrospective, held-out values are not stamped as locks.

Real-data checkpoint: OmniQuant main cb1bd18f3c558cfe9565653f21f4d3aeb69042d3, published history/exact verified
finals from outcome_predictions (snapshot 2026-12-30 01:02:47 UTC). 99 public NBA
finals, 51 missing identity pairs recovered through exact event/name/date/score
join; one missing identity and two embargoed games excluded, 96 usable.
46 feature eligible, zero complete new box cohorts and zero learned-model test
games with the minimum training threshold.

| Matched rows | Accuracy | Brier | Log loss |
| --- | ---: | ---: | ---: |
| Plain Elo, 46 | 47.83% | .250680 | .694540 |
| MOV Elo, 46 | 52.17% | .246224 | .685629 |
| Champion, same 46 | 60.87% | .241447 | .674223 |

MOV Elo vs plain paired Brier difference 95% interval [-.009315,.000830];
vs Champion [-.034633,.037378]. Exploratory, no demonstrated superiority.
Neither sample length nor feature coverage supports production promotion.
Archived Champion comparison uses its exact version/hash and verified scores,
but the new arm has a fixed 1h replay cutoff and is NOT an equivalent prospective
prediction timestamp or a certified lock comparison. Frozen Challenger archive
unavailable here.

Local: python -m unittest -v test_audit_nba (9 passed).
Replay on public snapshots from the pinned commit:
    python audit_nba.py --history public/historical_results.json --champion public/outcome_predictions.json --as-of 2026-12-30T01:02:47.782917Z

Nightly: existing audit-batch 00:00 Eastern guard, cached backend history and
existing audit archive; no new cron/provider calls, independent report artifact.
Promotion requires a new versioned prospective model evaluation with paired
Champion/Challenger evidence, sufficient sample/box coverage and improvement
on both Brier and log loss, then separate authorized production deployment.

## Attribution

The external repository is MIT licensed. Concepts and adapted MOV Elo formula
are attributed to Berkhan Guzeller. License included below.

```
MIT License

Copyright (c) 2024 Berkhan Guzeller

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
