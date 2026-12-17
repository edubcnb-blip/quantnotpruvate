# Player-market discovery and availability

2026-12-17 — free-first research plan; NBA, NFL, NHL only.

A scheduled game and an offered player market are separate facts. A zero-offer snapshot is not evidence that no sportsbook offers a prop. In the overnight snapshot the paid API was gated outside the existing report windows. Show scheduled matchups and N/A for missing fields; never invent a quote or fill it using a statistical projection.

## Source registry (research candidates, not connected feeds)

| Source | What was observed in public research | Next check |
|---|---|---|
| [Hard Rock Bet NBA](https://www.hardrock.bet/sportsbook/basketball/nba/) | Official explanation of game-specific props. | Observe an actual date-matched publicly accessible price where permitted; determine access and reuse terms. |
| [BetMGM NBA archive](https://sports.betmgm.com/en/blog/league/nba/) | Dated player-specific odds articles were indexed on Dec 16. | Inspect current game, timestamp, market, line and both prices; distinguish editorial snapshot from active quote. |
| [Oddsflare](https://www.oddsflare.app/sportsbooks/hardrock) | Claims Hard Rock prop coverage for NBA, NFL and NHL. | Confirm data freshness, coverage, original bookmaker identity, authorized access and reuse. |
| [Scorelib](https://scorelib.com/pricing) | Advertises free-tier sports odds data. | Check free allowance, market coverage and terms before enabling; no signup, charges or key changes assumed. |

Use authorized publicly available observations and free licensed feeds before exhausting paid verification credits. Do not circumvent sign-in, geographic or other access restrictions, use private endpoints, or assume permission to automate/redistribute public pages. Never label editorial, cached or stale prices as live. No new provider subscription without approval.

## Market-opening research

- Keep the current scoreboard schedule independent of sources that offer prices.
- For each eligible upcoming matchup, track the first and subsequent actual source observations separately from the first scheduled game observation. Record UTC, game ID, league, exact teams, start time, player and market, bookmaker, line, side, American price, source URL, source-published timestamp if provided, observation timestamp and freshness. A first observation is a lower bound on availability, not proof of true opening time.
- Distinguish not yet checked, source unreachable, no offers returned, event mismatch, and observed offer. Save empty observations as such rather than creating quotes. For identical source snapshots retain original observation time.
- Check at the noon, 2 PM and 5 PM Eastern report checkpoints; investigate allowed no-cost observations near game start. Learn actual market release patterns by league and source instead of assuming all props open at midnight. Existing independent backend may run continuously; agent-driven autonomous research stays within midnight–4 AM ET.
- Preserve the existing paid API final-verification schedule and cumulative prop credit limits (2/4/6). Do not increase them or call the paid API on every browser refresh.
- Exact event/player/market/side matching and timestamp validation are required before comparisons. Never treat independent projections as observed market lines. Keep source/quote provenance internally and clearly separate historical observations, current quotes, and statistical research. No money mode or bankroll on public pages.
- Acceptance: fixture tests for pending matchups, source failure, stale/replayed data, alternate lines, time-zone boundaries, and source deduplication; real allowed time-matched quote observation before claiming an adapter is connected.

Current deliverable: N/A display and expandable pending matchup list; source registry is an investigation backlog, not a claim of live sportsbook integrations.
