# Inference Module

## Overview

This module provides inference capabilities using the final day-based Random Forest classifier trained on CIC-IDS2017.

The model predicts whether network flows are BENIGN or ATTACK using 77 numerical features.

## Model Configuration

- **Model:** Random Forest
- **Training period:** Monday–Wednesday
- **Validation period:** Thursday
- **Classification threshold:** 0.10
- **Input features:** 77 CIC-IDS2017 numerical features

The model artifact is stored locally and excluded from Git.

## Main Component

### `predict.py`

The inference module provides:

- Model loading and metadata validation.
- Input DataFrame validation.
- Missing feature detection.
- Non-numeric and infinite value detection.
- Attack probability calculation.
- Binary classification into BENIGN or ATTACK.

### Prediction Output

The `predict_flows()` function returns a DataFrame containing:

| Column | Description |
|---|---|
| `attack_probability` | Predicted attack probability |
| `prediction` | Binary prediction: 0 or 1 |
| `label` | BENIGN or ATTACK |

The classification threshold is set to 0.10.

## Input Requirements

The input must be a non-empty pandas DataFrame containing all 77 expected numerical features.

Missing, non-numeric, infinite, or invalid inputs are rejected.

**Important:** Raw Suricata EVE JSON events are not directly compatible with this model. A flow extraction and feature engineering pipeline is required before live SOC integration.

## Testing

Automated tests are located in:

`tests/inference/test_predict.py`

Run the tests from the repository root:

```bash
python -m pytest layer-04-machine-learning/tests/inference/ -v
```

Run tests with coverage:

```bash
python -m pytest layer-04-machine-learning/tests/inference/ --cov=layer-04-machine-learning/src/inference --cov-report=term-missing -v
```

## Test Results

- **Automated tests:** 13 passed
- **Code coverage:** 100%
- **Uncovered statements:** 0

These results validate the current inference module and its tested input-validation paths. They do not establish production readiness or live SOC integration.