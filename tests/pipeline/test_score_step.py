"""Tests for pipeline step 05_score.run (SHAP row alignment).

The DB query is replaced with in-memory frames; no database is opened.
"""

import importlib.util
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier

from src.pipeline.model import compute_shap_values
from src.pipeline.scoring import (
    attach_prior_chargeback_rate,
    build_compliance_defaults,
    build_feature_matrix,
    build_product_quality_flags,
)

STEP_PATH = Path(__file__).resolve().parents[2] / "src" / "pipeline" / "05_score.py"


def _load_step():
    spec = importlib.util.spec_from_file_location("_test_05_score", STEP_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _train_model():
    rng = np.random.default_rng(1)
    n = 200
    X = pd.DataFrame(
        {
            "gtin14_missing": (rng.random(n) < 0.4).astype(float),
            "upc_missing": (rng.random(n) < 0.2).astype(float),
            "case_dims_missing": (rng.random(n) < 0.3).astype(float),
            "case_weight_missing": (rng.random(n) < 0.2).astype(float),
            "data_quality_score": rng.integers(0, 5, n).astype(float),
            "sku_prior_chargeback_rate": rng.random(n) * 0.3,
            "retailer_WMT": (rng.random(n) < 0.5).astype(float),
            "retailer_KGR": (rng.random(n) < 0.5).astype(float),
        }
    )
    y = ((X["gtin14_missing"] + X["case_dims_missing"] + rng.random(n)) > 1.2).astype(int)
    model = GradientBoostingClassifier(n_estimators=20, max_depth=2, random_state=0)
    model.fit(X, y)
    return model


def test_shap_rows_follow_each_order_line_when_order_has_multiple_lines(tmp_path, monkeypatch):
    """Lines of one order (same order_id, different SKUs) keep distinct SHAP rows."""
    model = _train_model()
    model_dir = tmp_path / "model"
    frames_dir = tmp_path / "frames"
    model_dir.mkdir()
    frames_dir.mkdir()
    joblib.dump(model, model_dir / "chargeback_model.joblib")

    pd.DataFrame(
        {
            "sku": ["SKU-A", "SKU-B", "SKU-C"],
            "retailer_WMT": [True, True, False],
            "retailer_KGR": [False, False, True],
            "sku_prior_chargeback_rate": [0.25, 0.02, 0.10],
        }
    ).to_parquet(frames_dir / "training_features.parquet", index=False)

    # PO1 has two lines: SKU-A (missing GTIN and case dims) and SKU-B (clean).
    # PO2 comes first with a token value so the dollar_exposure sort must move it.
    pos_df = pd.DataFrame(
        {
            "order_id": ["PO2", "PO1", "PO1"],
            "retailer_id": ["KGR", "WMT", "WMT"],
            "sku": ["SKU-C", "SKU-A", "SKU-B"],
            "order_date": pd.to_datetime(["2027-02-02", "2027-02-01", "2027-02-01"]),
            "order_value": [1.0, 500.0, 5000.0],
        }
    )
    product_master = pd.DataFrame(
        {
            "sku": ["SKU-A", "SKU-B", "SKU-C"],
            "gtin14": [None, "12345678901234", "23456789012345"],
            "upc": ["012345678901", "023456789012", None],
            "case_length_in": [None, 12.0, 10.0],
            "case_width_in": [None, 9.0, 8.0],
            "case_height_in": [None, 7.0, 6.0],
            "case_weight_lbs": [5.0, 6.0, 7.0],
        }
    )

    step = _load_step()

    def fake_query(sql):
        return pos_df.copy() if "retailer_orders" in sql else product_master.copy()

    monkeypatch.setattr(step, "query_to_df", fake_query)
    step.run(frames_dir=frames_dir, model_dir=model_dir)

    scored = pd.read_parquet(frames_dir / "scored_pos.parquet")
    shap_written = pd.read_parquet(frames_dir / "scored_pos_shap.parquet")
    assert "_pos_row" not in scored.columns
    assert len(scored) == len(shap_written) == 3
    # The realignment only matters when the dollar_exposure sort moves rows.
    assert scored["sku"].tolist() != ["SKU-C", "SKU-A", "SKU-B"], "sort left input order"

    # Recompute SHAP for each scored row, in scored order, from its own (order, sku).
    rates = step._load_historical_rates(frames_dir)
    default_rate = float(rates["sku_prior_chargeback_rate"].mean())
    lines = scored[["order_id", "retailer_id", "sku", "order_date", "order_value"]]
    df = build_product_quality_flags(lines, product_master)
    df = build_compliance_defaults(df)
    df = attach_prior_chargeback_rate(df, rates, default_rate=default_rate)
    expected = compute_shap_values(model, build_feature_matrix(df, model))

    np.testing.assert_allclose(
        shap_written.to_numpy(), expected.reset_index(drop=True).to_numpy(), rtol=1e-9
    )
    # The two PO1 lines differ in features, so their SHAP rows must differ.
    po1 = scored.index[scored["order_id"] == "PO1"].tolist()
    assert not np.allclose(shap_written.iloc[po1[0]], shap_written.iloc[po1[1]])
