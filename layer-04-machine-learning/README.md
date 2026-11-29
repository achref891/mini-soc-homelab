# Layer 04 – Machine Learning

## Overview

This layer introduces Machine Learning capabilities into the Mini-SOC Homelab to improve network traffic detection.

The implementation explores two complementary approaches:

- **Random Forest:** supervised binary classification of network flows.
- **Isolation Forest:** unsupervised anomaly detection trained exclusively on benign traffic.

A hybrid detection strategy was also implemented and evaluated.

The experiments use the CIC-IDS2017 dataset and focus on evaluating model generalization across different capture days.

## Objectives

- Prepare and clean network flow datasets.
- Develop a supervised intrusion classification model.
- Implement unsupervised anomaly detection.
- Evaluate models using day-based data separation.
- Analyze false positives and false negatives.
- Compare standalone and hybrid detection strategies.
- Identify limitations when detecting previously unseen attack families.

## Architecture

```text
CIC-IDS2017 Dataset
        |
        v
   Preprocessing
        |
        v
  Day-Based Dataset Split
        |
        +----------------------+
        |                      |
        v                      v
   Random Forest         Isolation Forest
   (Supervised)          (Unsupervised)
        |                      |
        +----------+-----------+
                   |
                   v
            Hybrid Evaluation
                   |
                   v
             Model Evaluation
                   |
                   v
             Reports & Analysis
```

## Dataset

**Dataset:** CIC-IDS2017

The dataset contains labeled network flows representing benign and malicious traffic.

Preprocessing includes:

- Removal of duplicate features.
- Handling of missing and infinite values.
- Removal of conflicting labels.
- Duplicate flow handling.
- Binary label conversion.

Binary classification:

| Label | Value |
|---|---:|
| BENIGN | 0 |
| ATTACK | 1 |

The cleaned dataset contains 89,301 rows, with 77 numerical features and three metadata columns.

## Data Split Strategy

A day-based split was selected to evaluate generalization across different attack families.

| Dataset | Days | Purpose |
|---|---|---|
| Training | Monday–Wednesday | Model training |
| Validation | Thursday | Model validation and threshold analysis |
| Evaluation | Friday | Held-out-by-training evaluation |

Friday contains three attack families absent from the training data:

- Bot
- DDoS
- PortScan

This strategy helps assess how models behave when encountering attack families not represented during training.

**Methodological note:** Friday was not used to train the day-based models, but it had already been examined in earlier baseline experiments. It is therefore not a completely blind test set.

## Machine Learning Models

### 1. Random Forest

Supervised binary classification model.

Configuration:

- 200 estimators
- Balanced class weights
- Random state: 42
- 77 numerical features
- Decision threshold: 0.10

The threshold was selected using Thursday validation.

### 2. Isolation Forest

Unsupervised anomaly detection model.

Configuration:

- 200 estimators
- Random state: 42
- 77 numerical features
- Training exclusively on benign Monday–Wednesday traffic
- Threshold calibration using a benign training subset

Calibrated thresholds:

| Configuration | Threshold |
|---|---:|
| FPR_1 | -0.132787 |
| FPR_5 | -0.062915 |

### 3. Hybrid Detection

An OR-based decision strategy combines Random Forest and Isolation Forest.

A flow is classified as malicious when either model identifies it as an attack or anomaly.

Two configurations were evaluated:

- Hybrid FPR_1
- Hybrid FPR_5

## Evaluation Results

### Thursday – Validation

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Random Forest | 98.21% | 93.37% | 97.02% | 95.16% |
| Isolation Forest FPR_1 | 81.61% | 35.37% | 1.33% | 2.57% |
| Isolation Forest FPR_5 | 80.79% | 32.77% | 5.32% | 9.16% |
| Hybrid FPR_1 | 97.94% | 91.32% | 97.98% | 94.53% |
| Hybrid FPR_5 | 96.71% | 84.90% | 99.63% | 91.68% |

### Friday – Generalization Evaluation

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Random Forest | 71.76% | 92.89% | 36.43% | 52.34% |
| Isolation Forest FPR_1 | 56.10% | 25.27% | 1.61% | 3.03% |
| Hybrid FPR_1 | 69.75% | 82.84% | 36.47% | 50.65% |
| Hybrid FPR_5 | 68.02% | 75.50% | 36.81% | 49.49% |

### Friday – Detection by Attack Family

| Attack | Samples | Random Forest Detection |
|---|---:|---:|
| Bot | 1,948 | 0 |
| DDoS | 4,000 | 3,997 |
| PortScan | 5,781 | 276 |

The results highlight a significant generalization challenge, especially for Bot and PortScan traffic.

## Model Selection

Random Forest was selected as the primary model because it achieved the strongest overall F1-score and precision on the Friday evaluation.

Isolation Forest remains an experimental complementary detector.

The current OR-based hybrid configuration was not selected because its increase in false positives outweighed its limited improvement in attack detection.

## Project Structure

```text
layer-04-machine-learning/
│
├── datasets/
│   ├── raw/
│   └── processed/
│
├── models/
│   ├── random_forest/
│   ├── random_forest_by_day/
│   ├── random_forest_log/
│   ├── isolation_forest/
│   └── isolation_forest_day_based/
│
├── notebooks/
│
├── reports/
│   ├── layer04_thursday_validation_report.md
│   ├── layer04_final_evaluation_report.md
│   ├── friday_day_based_evaluation_metrics.csv
│   └── friday_day_based_attack_detection.csv
│
└── src/
    ├── analysis/
    ├── anomaly-detection/
    ├── classification/
    ├── decision-engine/
    ├── evaluation/
    ├── inference/
    ├── models/
    ├── preprocessing/
    └── training/
```

## Main Scripts

| Script | Purpose |
|---|---|
| `preprocessing/build_dataset.py` | Build the binary dataset |
| `preprocessing/clean_dataset.py` | Clean and prepare the dataset |
| `preprocessing/build_day_based_dataset.py` | Create day-based splits |
| `models/train_random_forest_by_day.py` | Train day-based Random Forest |
| `anomaly-detection/train_isolation_forest_by_day.py` | Train and calibrate Isolation Forest |
| `evaluation/generate_validation_report.py` | Generate Thursday validation report |
| `evaluation/evaluate_friday_final.py` | Evaluate models on Friday |

## Limitations and Future Work

The experiments revealed several limitations:

- Limited detection of unseen Bot and PortScan attack families.
- High false-positive rates for the current Isolation Forest configuration.
- Differences between validation and evaluation performance.
- Limited sample sizes for rare attack categories.

Future work includes:

- Improving detection of unseen attack families.
- Investigating complementary detection strategies.
- Developing a flow feature extraction pipeline.
- Integrating model inference into the Ubuntu SOC environment.
- Connecting ML predictions with the existing Wazuh and Suricata monitoring architecture.

**Important:** CIC-IDS2017 uses flow-based features. Raw Wazuh and Suricata alert records cannot be passed directly to these models without a compatible feature extraction and preprocessing pipeline.

## Status

**Development and offline model evaluation: Completed.**

Model deployment, real-time inference and integration with the operational SOC pipeline remain future implementation tasks.
