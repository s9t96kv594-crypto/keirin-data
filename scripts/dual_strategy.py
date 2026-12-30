"""Independent ticket selection policies for the two keirin paper-trading models.

This module deliberately does not claim to estimate odds or positive EV.
It consumes candidate trifecta scores produced by the existing combo model and
keeps the two strategies separate for auditable paper tests.
"""
from __future__ import annotations

import pandas as pd

REQUIRED = {"b1", "b2", "b3", "combo_score"}


def _validate(candidates: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED - set(candidates.columns)
    if missing:
        raise ValueError(f"missing candidate columns: {sorted(missing)}")
    out = candidates.copy()
    out["combo_score"] = pd.to_numeric(out["combo_score"], errors="coerce")
    out = out.dropna(subset=["combo_score", "b1", "b2", "b3"])
    out = out[out.apply(lambda r: len({int(r.b1), int(r.b2), int(r.b3)}) == 3, axis=1)]
    out = out.drop_duplicates(subset=["b1", "b2", "b3"])
    return out.sort_values("combo_score", ascending=False).reset_index(drop=True)


def roi_master(candidates: pd.DataFrame, points: int = 10) -> pd.DataFrame:
    """Conservative baseline: take the highest-scored distinct trifectas."""
    if points < 1:
        raise ValueError("points must be >= 1")
    return _validate(candidates).head(points).assign(model_id="AI2_ROI_MASTER")


def high_payout_hunter(candidates: pd.DataFrame, points: int = 10) -> pd.DataFrame:
    """Diversified long-shot shortlist, not an odds/EV model.

    Select from the lower half of the combo-score ranking first, spreading
    first-place candidates where possible; fill remaining slots by score.
    This is intentionally a transparent heuristic pending reliable odds data.
    """
    if points < 1:
        raise ValueError("points must be >= 1")
    ranked = _validate(candidates)
    if ranked.empty:
        return ranked.assign(model_id=pd.Series(dtype=str))
    cutoff = max(1, len(ranked) // 2)
    tail = ranked.iloc[cutoff:].copy()
    selected = []
    used_first = set()
    for _, row in tail.iterrows():
        first = int(row["b1"])
        if first not in used_first:
            selected.append(row)
            used_first.add(first)
            if len(selected) >= points:
                break
    if len(selected) < points:
        chosen = {(int(r["b1"]), int(r["b2"]), int(r["b3"])) for r in selected}
        for _, row in ranked.iterrows():
            key = (int(row["b1"]), int(row["b2"]), int(row["b3"]))
            if key not in chosen:
                selected.append(row)
                chosen.add(key)
                if len(selected) >= points:
                    break
    if not selected:
        return ranked.head(points).assign(model_id="AI1_HIGH_PAYOUT")
    return pd.DataFrame(selected).head(points).reset_index(drop=True).assign(model_id="AI1_HIGH_PAYOUT")
