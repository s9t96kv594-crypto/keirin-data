# Paper-trading logs

These files are the canonical record for pre-race forecasts and result reconciliation.

## Rules

- One forecast row per race and model in `prediction_ledger.csv`; `race_key` is `YYYY-MM-DD|venue_slug|race_no`, and `duplicate_check_key` is `race_key|model_id`.
- AI① and AI② must be separate rows with separate model versions, tickets, stakes, and rationale.
- Write a forecast only after verifying that the recorded JST timestamp is earlier than the official close time.
- Capture odds with the timestamp and source URL. If unavailable, write `NOT_CAPTURED`; never reconstruct or backfill odds.
- A missing odds snapshot means no odds-based EV claim is allowed.
- Use `forecast_status=no_bet` when a model intentionally abstains; use a separate reason in `rationale`.
- Never overwrite a forecast after the race starts. Correct mistakes with a new correction note and preserve the original row.
- Reconcile only against an official or trusted result source. Unverified results remain pending.
- Do not count missing or partial results as losses.
- Metrics must be calculated separately for AI① and AI②. Do not combine versions or models.

## Initial state

No prior race-level prediction ledger was present in the repository when this log was introduced on 2026-12-01. Therefore historical prediction counts and unresolved-result counts are **unknown**, not zero. Existing retrospective backtests are not imported as pre-race forecasts.

`2026-12-01_race_queue.csv` is a one-time snapshot of nine official venues and 83 listed races at 08:23 JST. Its rows are now `closed_no_forecast_no_settlement`: no valid forecast or virtual bet was fixed before close, so result settlement is not applicable.\n\n`2026-12-02_race_queue.csv` is a one-time snapshot of eight official venues and 70 listed races at 08:20 JST. Rows start as `pending_no_forecast`; they must not be treated as model predictions or bets.

`model_scorecard.csv` keeps the two live models separate from the legacy historical diagnostic. Historical diagnostic test rows are not imported as pre-race forecasts.
