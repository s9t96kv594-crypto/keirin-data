# Keirin data quality status (2026-11-30)

## Scope

Read-only audit of all 59 monthly CSV files in `keirin_data/` (2022-01 through 2026-11). The audit does not modify source CSVs.

## Structural integrity and duplicates

- Files found / structurally clean: **59 / 59**
- Rider rows: **936,309**
- Unique race IDs across all files: **132,290**
- Malformed CSV row widths: **0**
- Duplicate `race_id + banum` keys within files: **0**
- Duplicate `race_id + banum` keys across files: **0**
- Race IDs appearing in multiple monthly files: **0**

## Result-field completeness

| Field / condition | Rows or races | Coverage |
|---|---:|---:|
| Nonblank rank | 865,180 / 936,309 rows | 92.40% |
| Numeric rank usable as a finish label | 853,317 / 936,309 rows | 91.14% |
| Nonblank 3連単 payout field | 865,342 / 936,309 rows | 92.42% |
| Fully numeric-rank races | 114,354 / 132,290 races | 86.44% |
| Incomplete numeric-rank races | 17,936 / 132,290 races | 13.56% |
| Races with a 3連単 payout field | 122,276 / 132,290 races | 92.43% |

A race is counted as fully ranked only when every listed rider row has a numeric rank. Non-numeric/blank results are not losses and must not be used as settled training labels.

## Monthly numeric-rank coverage

2022-01 through 2025-12 are generally above 97%, with 2022-01 at 95.5% and 2022-02 at 95.8%. 2026 changes materially:

| Month | Numeric-rank row coverage | Fully numeric-rank races | Incomplete races |
|---|---:|---:|---:|
| 2026-01 | 98.7% | 2,170 | 135 |
| 2026-02 | 97.7% | 2,007 | 151 |
| 2026-03 | 97.6% | 2,075 | 199 |
| 2026-04 | 97.6% | 2,034 | 158 |
| 2026-05 | 51.3% | 972 | 1,052 |
| 2026-06 | 22.3% | 418 | 1,570 |
| 2026-07 | 56.0% | 1,062 | 944 |
| 2026-08 | 68.8% | 1,438 | 783 |
| 2026-09 | 1.1% | 22 | 2,008 |
| 2026-10 | 0.0% | 0 | 1,678 |
| 2026-11 | 0.2% | 3 | 1,818 |

Rows from incomplete races in 2026-05 onward must not be treated as completed outcomes. The model pipeline should keep only complete races for labels and historical features; 2026-09 through 2026-11 are especially sparse.

## Prefecture repair

- **850,487** rows can be repaired by the exact-match rule in `scripts/data_cleaning.py`.
- **105** ambiguous anomalies remain unchanged.
- The original CSVs remain untouched. Feature creation applies the repair in memory only when the reconstructed value exactly matches one of Japan's 47 prefectures.

## Odds and backtest limitation

The CSVs contain result payouts, not historical pre-race odds snapshots. Therefore they cannot support historical odds-based expected value calculations. A ticket's realized payout can be checked against the actual winning 3連単 payout when that result is present, but this is not an odds-based EV estimate. Missing payout/result fields remain unverified rather than losses.

## Validation

The updated audit completed successfully on 2026-11-29/30:
- player identity / prefecture tests: passed
- formation expansion tests: passed
- Python syntax checks: passed
- CSV quality audit: passed

The machine-learning backtest is still a separate, in-progress validation. This audit report is not evidence that AI① and AI② have been independently validated or that either has a profitable long-term return.
