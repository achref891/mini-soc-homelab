from unittest.mock import patch
import importlib.util
from pathlib import Path

import pandas as pd
import pytest


# ============================================================
# MODULE LOADING
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

PREDICT_FILE = (
    PROJECT_ROOT
    / "layer-04-machine-learning"
    / "src"
    / "inference"
    / "predict.py"
)

spec = importlib.util.spec_from_file_location(
    "predict",
    PREDICT_FILE
)

predict_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(predict_module)


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture(scope="module")
def model_features():
    _, features = predict_module.load_model()
    return features


@pytest.fixture(scope="module")
def sample_data(model_features):
    dataset_path = (
        PROJECT_ROOT
        / "layer-04-machine-learning"
        / "datasets"
        / "processed"
        / "test_friday.csv"
    )

    if not dataset_path.exists():
        pytest.skip("Friday test dataset is not available.")

    dataset = pd.read_csv(dataset_path)
    return dataset[model_features].head(10)


# ============================================================
# MODEL TESTS
# ============================================================

def test_model_loads_successfully():
    model, features = predict_module.load_model()

    assert model is not None
    assert len(features) == 77
    assert model.n_features_in_ == 77


# ============================================================
# INFERENCE TESTS
# ============================================================

def test_prediction_returns_expected_columns(sample_data):
    results = predict_module.predict_flows(sample_data)

    assert list(results.columns) == [
        "attack_probability",
        "prediction",
        "label",
    ]


def test_prediction_contains_valid_labels(sample_data):
    results = predict_module.predict_flows(sample_data)

    assert set(results["label"].unique()).issubset(
        {"BENIGN", "ATTACK"}
    )


def test_prediction_probabilities_are_valid(sample_data):
    results = predict_module.predict_flows(sample_data)

    assert results["attack_probability"].between(0, 1).all()


def test_prediction_count_matches_input(sample_data):
    results = predict_module.predict_flows(sample_data)

    assert len(results) == len(sample_data)


# ============================================================
# INPUT VALIDATION TESTS
# ============================================================

def test_missing_feature_is_rejected(model_features, sample_data):
    incomplete_data = sample_data.drop(
        columns=[model_features[-1]]
    )

    with pytest.raises(ValueError, match="Missing features"):
        predict_module.predict_flows(incomplete_data)


def test_empty_dataset_is_rejected(model_features):
    empty_data = pd.DataFrame(columns=model_features)

    with pytest.raises(ValueError, match="Input dataset is empty"):
        predict_module.predict_flows(empty_data)


def test_infinite_values_are_rejected(model_features, sample_data):
    invalid_data = sample_data.iloc[[0]].copy().astype(float)
    invalid_data.iloc[0, 0] = float("inf")

    with pytest.raises(ValueError, match="infinite values"):
        predict_module.predict_flows(invalid_data)


def test_non_numeric_values_are_rejected(model_features, sample_data):
    invalid_data = sample_data.iloc[[0]].copy()
    invalid_data[model_features[0]] = "invalid"

    with pytest.raises(ValueError, match="non-numeric"):
        predict_module.predict_flows(invalid_data)


# ============================================================
# MODEL ERROR HANDLING TESTS
# ============================================================

def test_missing_model_file():
    with patch.object(
        predict_module,
        "MODEL_FILE"
    ) as mocked_path:

        mocked_path.exists.return_value = False

        with pytest.raises(FileNotFoundError, match="Model file not found"):
            predict_module.load_model()


def test_invalid_model_bundle():
    invalid_bundle = {
        "model": object()
    }

    with patch.object(
        predict_module.joblib,
        "load",
        return_value=invalid_bundle
    ):
        with pytest.raises(ValueError, match="Invalid model bundle"):
            predict_module.load_model()


def test_model_feature_count_mismatch():
    invalid_model = type(
        "FakeModel",
        (),
        {"n_features_in_": 2}
    )()

    invalid_bundle = {
        "model": invalid_model,
        "features": ["Feature_A"]
    }

    with patch.object(
        predict_module.joblib,
        "load",
        return_value=invalid_bundle
    ):
        with pytest.raises(
            ValueError,
            match="Model feature count does not match metadata"
        ):
            predict_module.load_model()


# ============================================================
# INVALID INPUT TYPE TEST
# ============================================================

def test_non_dataframe_input_is_rejected():
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame"
    ):
        predict_module.predict_flows([1, 2, 3])