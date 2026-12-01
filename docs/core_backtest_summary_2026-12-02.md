# Core-feature chronological diagnostic — 2026-12-02

## Status

All seven GitHub Actions matrix jobs completed successfully. This is still one legacy LightGBM baseline with a dynamic 1-or-2-ticket formation rule. It is **not** AI① 高配当ハンター or AI② 回収率マスター, and it is not a full-universe test.

Workflow: https://github.com/s9t96kv594-crypto/keirin-data/actions/runs/46536695159

## Results

Each ticket is simulated at ¥100. Payouts come from the recorded historical 3連単 result field. The CSV does not contain historical pre-race odds snapshots, so these results are not an odds-based expected-value test.

| Test month | Filtered races | Tickets | Hits | Simulated stake | Recorded payout | P/L |
|---|---:|---:|---:|---:|---:|---:|
| 2024-06 | 186 | 294 | 18 | ¥29,400 | ¥25,980 | -¥3,420 |
| 2024-12 | 213 | 338 | 16 | ¥33,800 | ¥28,250 | -¥5,550 |
| 2025-06 | 191 | 308 | 20 | ¥30,800 | ¥59,790 | +¥28,990 |
| 2025-12 | 205 | 329 | 18 | ¥32,900 | ¥28,220 | -¥4,680 |
| 2026-04 | 253 | 435 | 20 | ¥43,500 | ¥35,160 | -¥8,340 |
| 2026-07 | 165 | 302 | 7 | ¥30,200 | ¥8,510 | -¥21,690 |
| 2026-08 | 201 | 357 | 10 | ¥35,700 | ¥28,130 | -¥7,570 |
| **Total** | **1,414** | **2,363** | **109** | **¥236,300** | **¥214,040** | **-¥22,260** |

- Ticket hit rate: 4.61%
- Race hit rate: 7.71%
- Payout-based simulated return: 90.58%
- Highest recorded payout among hits: ¥12,860

## Method and limitations

- Train/test split is chronological by month. For each test month, training rows are strictly earlier than that month.
- Incomplete-rank races are excluded from training labels and test scoring.
- Exact-match prefecture repair is applied in memory using `scripts/data_cleaning.py`; ambiguous rows remain unchanged.
- The feature set excludes `mark_num`, the 4-month rate fields, and lineup honmei marks because their historical pre-race timestamp provenance is not established.
- Features use race score, class, running style, gear, score rank, field size, lagged results, and days since prior appearance.
- The reported sample is filtered to seven-rider races with top race score >=95 and score gap >=2, and requires recorded payout/result fields. It does not cover all races.
- Historical odds are unavailable. The payout-based simulation does not establish odds-based EV or guarantee future profitability.
- This baseline is not a separate high-payout model or ROI model. No AI①/AI② performance figures should be attributed from it.
