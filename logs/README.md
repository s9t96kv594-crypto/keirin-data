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

`2026-12-01_race_queue.csv` is a one-time snapshot of the nine official venues and their listed race closing times at 08:23 JST. Its `unprocessed_no_forecast` state records that no valid dual-model forecast was fixed at that snapshot; it is not a losing result.
