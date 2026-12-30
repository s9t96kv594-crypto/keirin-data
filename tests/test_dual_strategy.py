import pandas as pd
import pytest

from scripts.dual_strategy import high_payout_hunter, roi_master


def candidates():
    return pd.DataFrame([
        {"b1": 1, "b2": 2, "b3": 3, "combo_score": .90},
        {"b1": 1, "b2": 3, "b3": 2, "combo_score": .80},
        {"b1": 2, "b2": 1, "b3": 3, "combo_score": .70},
        {"b1": 3, "b2": 1, "b3": 2, "combo_score": .60},
        {"b1": 4, "b2": 2, "b3": 1, "combo_score": .50},
        {"b1": 5, "b2": 2, "b3": 1, "combo_score": .40},
    ])


def test_roi_master_takes_top_scores():
    out = roi_master(candidates(), points=2)
    assert list(out.combo_score) == [.90, .80]
    assert set(out.model_id) == {"AI2_ROI_MASTER"}


def test_hunter_is_separate_and_valid():
    out = high_payout_hunter(candidates(), points=3)
    assert len(out) == 3
    assert set(out.model_id) == {"AI1_HIGH_PAYOUT"}
    assert all(len({int(r.b1), int(r.b2), int(r.b3)}) == 3 for _, r in out.iterrows())


def test_missing_columns_rejected():
    with pytest.raises(ValueError):
        roi_master(pd.DataFrame([{"b1": 1}]))
