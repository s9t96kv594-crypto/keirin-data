# 2026-12-04 live paper-trading checkpoint

- Snapshot: 2026-12-04 08:14:09 JST
- Official K-Dreams schedule: https://keirin.kdreams.jp/kaisai/2026/12/04/
- Venues listed: 7 (Beppu, Seibuen, Shizuoka, Maebashi, Kawasaki, Matsuyama, Kochi)
- Scheduled race slots recorded: 63
- All queue rows are marked `pending_no_forecast`; this is not a loss and no picks were invented.
- The first published closing time is Kochi 1R at 08:45 JST. At snapshot time it had not yet closed.
- No runner/lineup snapshot, odds snapshot, or valid dual-model output was captured for these races. Therefore no forecast was fixed.
- Previous queue: 2026-12-03 has 75 rows, all `pending_no_forecast`. The prediction ledger and settlement ledger currently contain headers only, so there are no recorded forecasts to settle and no duplicate forecast keys from the ledgers.
- Model scorecard: AI① and AI② remain `not_ready`, with zero forecasts and zero settled forecasts. Do not attribute legacy diagnostic results to either model.

## Data audit status

Latest repository data-quality report is dated 2026-11-30:
- 59 monthly CSV files, 936,309 rider rows, 132,290 race IDs.
- 0 malformed-width rows; 0 duplicate race+rider keys within or across files.
- Numeric-rank coverage: 91.14% of rider rows; fully numeric-rank races: 86.44%.
- 17,936 races have incomplete numeric ranks and must not be treated as settled labels.
- 2026-09 to 2026-11 results are especially incomplete; 2026-10 has no complete-rank races and 2026-11 has only 3.
- Exact-match prefecture repair is applied in memory; 850,487 rows repairable, 105 ambiguous anomalies left unchanged.
- Historical pre-race odds snapshots are absent.

## Model validation

The 2026-12-02 core diagnostic is one legacy LightGBM baseline, not AI① or AI②. Its filtered seven-rider test reported 1,414 races, 2,363 tickets, 109 hits, ¥236,300 simulated stake, ¥214,040 payout and -¥22,260 net (90.58% payout-based return). It is not an odds-based EV test and does not cover all races. Feature provenance was improved by excluding unverified mark/4-month fields, but the result is not proof of either requested model's readiness.

## Decision

Paper-only. No real-money staking. Keep AI①/AI② blocked until independent strategies, strict verified close-time gating, immutable pre-race logs, duplicate prevention, odds capture or explicit NOT_CAPTURED, result settlement and full-universe walk-forward validation are implemented.
