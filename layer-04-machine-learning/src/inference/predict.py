
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_FILE = (
    BASE_DIR
    / "models"
    / "random_forest_by_day"
    / "random_forest_by_day.joblib"
)

THRESHOLD = 0.10


# ============================================================
# MODEL LOADING
# ============================================================

def load_model():
    """Load the trained Random Forest model and its metadata."""

    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_FILE}"
        )

    bundle = joblib.load(MODEL_FILE)

    required_keys = {"model", "features"}

    if not required_keys.issubset(bundle):
        raise ValueError("Invalid model bundle.")

    model = bundle["model"]
    features = bundle["features"]

    if model.n_features_in_ != len(features):
        raise ValueError(
            "Model feature count does not match metadata."
        )

    return model, features


# ============================================================
# INFERENCE
# ============================================================

def predict_flows(data: pd.DataFrame) -> pd.DataFrame:
    """
    Predict whether network flows are BENIGN or ATTACK.

    Input:
        DataFrame containing the 77 expected CIC-IDS2017 features.

    Output:
        DataFrame containing attack probability,
        prediction and predicted label.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Input dataset is empty.")

    model, features = load_model()

    missing_features = [
        feature for feature in features
        if feature not in data.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    X = data[features].copy()

    for column in features:
        X[column] = pd.to_numeric(
            X[column],
            errors="coerce"
        )

    X = X.replace([np.inf, -np.inf], np.nan)

    if X.isna().any().any():
        raise ValueError(
            "Input contains missing, non-numeric or infinite values."
        )

    probabilities = model.predict_proba(X)[:, 1]

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    results = pd.DataFrame(index=data.index)

    results["attack_probability"] = probabilities
    results["prediction"] = predictions
    results["label"] = np.where(
        predictions == 1,
        "ATTACK",
        "BENIGN"
    )

    return results
