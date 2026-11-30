# Live paper-trading readiness audit — 2026-12-01

## Current live-day status

- Snapshot time: 2026-12-01 08:23:13 JST.
- Official K-Dreams schedule lists nine venues: Tamano, Nara, Odawara, Yokkaichi, Toyohashi, Gifu, Hiroshima, Kumamoto, and Tachikawa.
- The schedule contains 83 listed race slots (12 + 12 + 12 + 12 + 7 + 7 + 7 + 7 + 7).
- First listed closing times are Toyohashi 08:45 and Tachikawa 08:55. Remaining sessions begin later.
- No race-level forecast log existed in the repository before this audit. Historical unresolved-race count is unknown.
- No new forecasts were fixed in this run. The live entry list, lineups, current odds, and pre-race timestamps were not all captured and independently verified for every race. No guessed picks were added.
- All 83 queue entries are marked `unprocessed_no_forecast` in `logs/2026-12-01_race_queue.csv`. This is a workflow status, not a loss.

Schedule source: https://keirin.kdreams.jp/kaisai/2026/12/01/

## Backtest workflow status

The following GitHub Actions run completed successfully on 2026-11-29:
https://github.com/s9t96kv594-crypto/keirin-data/actions/runs/46324746049

Seven monthly jobs passed:
- 2024-06: 186 races, 297 tickets, 20 hits; fixed-100-yen ticket arithmetic: 29,700 yen stake, 27,030 yen payout.
- 2024-12: 213 races, 337 tickets, 16 hits; 33,700 yen stake, 22,550 yen payout.
- 2025-06: 191 races, 308 tickets, 21 hits; 30,800 yen stake, 55,970 yen payout.
- 2025-12: 205 races, 321 tickets, 14 hits; 32,100 yen stake, 16,050 yen payout.
- 2026-04: 253 races, 448 tickets, 20 hits; 44,800 yen stake, 37,740 yen payout.
- 2026-07: 165 races, 202 tickets, 9 hits; 20,200 yen stake, 12,950 yen payout.
- 2026-08: 201 races, 253 tickets, 13 hits; 25,300 yen stake, 16,440 yen payout.

Across these seven tests: 1,414 selected races, 2,166 tickets, 113 winning tickets, 216,600 yen fixed-unit simulated stake, 188,730 yen realized payout, and -27,870 yen simulated net. These are retrospective results for the **single legacy LightGBM + dynamic-formation baseline**, not AI① or AI②. Historical pre-race odds are absent, so no odds-based expected value or formal odds-aware ROI is claimed. The test universe is filtered to seven-rider races with top score >=95 and score gap >=2; it is not all races.

## Important safety findings in existing live predictor

Inspection of `scripts/predict_today.py` found that it is not safe to use as the user's requested dual-model ledger yet:

1. It produces one combo-model ticket, not separate AI① and AI② outputs.
2. It filters to seven-rider races with top score >=95 and score gap >=2, so it does not cover every race.
3. It fetches/displays closing times but does not reject a race whose close time has already passed.
4. It does not persist a race-level pre-race forecast/odds snapshot or perform a duplicate check.
5. Its current output path is Discord posting, not an immutable paper-trading record.

Therefore this script was **not** run for live picks. Do not treat old Discord-style output as an auditable pre-race ledger.

## Data and validation status

- CSV quality audit: https://github.com/s9t96kv594-crypto/keirin-data/blob/main/docs/data_quality_status_2026-11-30.md
- 59 monthly files, 936,309 rider rows, 132,290 race IDs.
- 114,354 races have complete numeric ranks; 17,936 are incomplete.
- 2026-09 through 2026-11 are especially incomplete; incomplete races must not be used as settled labels.
- Exact-match prefecture repair is applied in memory only; ambiguous rows remain unchanged.
- No historical pre-race odds snapshots were found.

## Next required work before any live staking

1. Build two distinct strategy/model paths with separate model versions and separately frozen outputs.
2. Add a strict close-time gate and a hard no-prediction state when close time cannot be verified.
3. Write immutable pre-race logs, including odds source/time or explicit `NOT_CAPTURED`.
4. Check the unique race/model key before any new prediction.
5. Reconcile results and compute model-specific metrics only after official result verification.
6. Extend evaluation to all race classes and rider counts; the current seven-rider subset is not sufficient.
7. Validate walk-forward stability and calibration. Do not deploy the 100,000-yen bankroll until these checks pass.

All activity remains paper-only.

## Additional feature-provenance risk found during code inspection

`scripts/add_stats_columns.py` retrieves `mark`, `mark_num`, `win_rate_4m`, `top2_rate_4m`, `top3_rate_4m`, `nige_4m`, and `maku_4m` from historical `racedetail` pages using `pageType=showResult`. The current CSV does not store a timestamp or immutable pre-race snapshot for those values. Until the archived page's behavior is verified to preserve the exact pre-race values, these columns have uncertain point-in-time provenance and may contain post-race or subsequently updated information. They are used by the current backtest feature list, so the seven-period results are reproducible baseline diagnostics but are **not yet certified as leakage-free**. The next backtest should either prove these fields are point-in-time safe or exclude them and compare results.

A second methodological limitation: the combo learner's training candidates are generated using individual-model probabilities on the training rows themselves, while validation candidates use out-of-sample probabilities. This in-sample/out-of-sample distribution difference should be addressed with out-of-fold probabilities before the combo model is considered production-ready.
