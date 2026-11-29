# Layer 04 – Machine Learning

## Final Evaluation Report

**Project:** Mini-SOC Homelab
**Dataset:** CIC-IDS2017
**Primary model:** Random Forest
**Complementary model:** Isolation Forest
**Evaluation strategy:** Day-based split

---

## 1. Objectives

The objective of this layer is to develop and evaluate machine learning models capable of distinguishing benign network traffic from malicious traffic.

Two approaches were investigated:

- **Random Forest:** supervised binary classification.
- **Isolation Forest:** unsupervised anomaly detection trained exclusively on benign traffic.

A hybrid detection strategy combining both models was also evaluated.

## 2. Dataset and Preprocessing

The experiments use the CIC-IDS2017 dataset.

The dataset was cleaned and converted into a binary classification format:

- `BENIGN` → 0
- All attack categories → 1

Preprocessing included:

- Removal of duplicate features.
- Handling of missing and infinite values.
- Removal of conflicting labels.
- Duplicate flow removal during dataset preparation.
- Separation of numerical features from metadata.

The final cleaned dataset contains **89,301 rows**, including 77 numerical features and three metadata columns.

## 3. Day-Based Data Split

To evaluate generalization across different attack families, a day-based split was adopted.

| Dataset | Days | Purpose |
|---|---|---|
| Training | Monday–Wednesday | Model training |
| Validation | Thursday | Model evaluation and threshold analysis |
| Evaluation | Friday | Held-out-by-training generalization evaluation |

### Dataset distribution

| Split | BENIGN | ATTACK | Total |
|---|---:|---:|---:|
| Training | 29,482 | 20,060 | 49,542 |
| Validation | 9,802 | 2,179 | 11,981 |
| Friday | 15,831 | 11,729 | 27,560 |

Friday contains attack families absent from the training data:

- Bot
- DDoS
- PortScan

This split allows us to investigate how the models behave when encountering attack families not represented during training.

## 4. Random Forest

Random Forest was implemented as the primary supervised classifier.

**Configuration:**

- Estimators: 200
- Class weighting: balanced
- Random state: 42
- Features: 77
- Decision threshold: 0.10

The threshold was selected through Thursday validation.

### Thursday validation results

| Metric | Result |
|---|---:|
| Accuracy | 98.21% |
| Precision | 93.37% |
| Recall | 97.02% |
| F1-score | 95.16% |
| True Negatives | 9,652 |
| False Positives | 150 |
| False Negatives | 65 |
| True Positives | 2,114 |

Random Forest achieved strong results on Thursday, particularly for the Web Attack categories.

However, it failed to detect the Infiltration samples.

## 5. Isolation Forest

Isolation Forest was trained exclusively on benign Monday–Wednesday traffic.

**Configuration:**

- Estimators: 200
- Random state: 42
- Features: 77
- Training data: BENIGN traffic only
- Calibration: 20% benign training subset

Two anomaly thresholds were calibrated:

| Threshold | Value |
|---|---:|
| FPR_1 | -0.132787 |
| FPR_5 | -0.062915 |

The thresholds represent target false-positive rates on the benign calibration subset. They do not guarantee identical false-positive rates on other datasets.

### Thursday validation results

| Configuration | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Isolation Forest FPR_1 | 81.61% | 35.37% | 1.33% | 2.57% |
| Isolation Forest FPR_5 | 80.79% | 32.77% | 5.32% | 9.16% |

Isolation Forest detected some Infiltration samples missed by Random Forest, demonstrating complementary detection potential.

However, its standalone detection performance was weak.

## 6. Hybrid Detection Strategy

A hybrid approach was implemented using an OR decision rule:

An event is classified as an attack if either Random Forest or Isolation Forest identifies it as malicious.

Two configurations were evaluated.

### Thursday validation results

| Configuration | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Hybrid FPR_1 | 97.94% | 91.32% | 97.98% | 94.53% |
| Hybrid FPR_5 | 96.71% | 84.90% | 99.63% | 91.68% |

Hybrid increased attack detection coverage, particularly for Infiltration, but also increased false positives.

## 7. Friday Generalization Evaluation

The day-based models were evaluated on Friday using the previously established thresholds.

No model retraining or threshold adjustment was performed for this evaluation.

### Overall results

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Random Forest | 71.76% | 92.89% | 36.43% | 52.34% |
| Isolation Forest FPR_1 | 56.10% | 25.27% | 1.61% | 3.03% |
| Hybrid FPR_1 | 69.75% | 82.84% | 36.47% | 50.65% |
| Hybrid FPR_5 | 68.02% | 75.50% | 36.81% | 49.49% |

### Confusion matrix results

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Random Forest | 15,504 | 327 | 7,456 | 4,273 |
| Isolation Forest FPR_1 | 15,272 | 559 | 11,540 | 189 |
| Hybrid FPR_1 | 14,945 | 886 | 7,451 | 4,278 |
| Hybrid FPR_5 | 14,430 | 1,401 | 7,412 | 4,317 |

### Detection by attack family

| Attack | Total | Random Forest | Isolation Forest FPR_1 | Hybrid FPR_1 |
|---|---:|---:|---:|---:|
| Bot | 1,948 | 0 | 5 | 5 |
| DDoS | 4,000 | 3,997 | 184 | 3,997 |
| PortScan | 5,781 | 276 | 0 | 276 |

Hybrid FPR_5 detected 44 Bot samples, 3,997 DDoS samples and 276 PortScan samples.

### Interpretation

The Friday evaluation reveals a significant generalization challenge.

- Random Forest detects almost all DDoS traffic.
- Bot attacks remain largely undetected.
- PortScan detection is limited.
- Isolation Forest does not provide a meaningful improvement in overall detection.
- Hybrid configurations increase false positives without providing sufficient additional attack coverage.

Random Forest achieves the best overall F1-score and precision among the evaluated configurations.

## 8. Model Selection

Based on the validation and Friday evaluation results, Random Forest is retained as the primary detection model.

Isolation Forest remains an experimental complementary detector.

The current OR-based hybrid strategy is not selected as the primary configuration because its additional false positives outweigh its limited detection improvement on Friday.

### Selected configuration

| Component | Decision |
|---|---|
| Primary detector | Random Forest |
| Random Forest threshold | 0.10 |
| Complementary detector | Isolation Forest |
| Hybrid OR strategy | Evaluated, not selected |
| Primary evaluation metric | F1-score, precision and recall |

## 9. Limitations

Several limitations must be considered:

1. **Unseen attack families:** Friday contains Bot, DDoS and PortScan, which were absent from model training. Detection performance varies significantly between these families.

2. **Limited generalization:** Strong Thursday validation results do not guarantee strong performance on different attack families.

3. **Isolation Forest false positives:** The anomaly detector flags some benign traffic as anomalous, reducing its operational usefulness in the current configuration.

4. **Rare attack categories:** Infiltration (36 samples) and SQL Injection (21 samples) have limited sample sizes. Their results should be interpreted with caution.

5. **Friday holdout exposure:** Friday was not used to train the day-based models, but it had already been examined in earlier baseline experiments. Therefore, this evaluation is not a completely blind or pristine final test.

6. **Feature compatibility:** CIC-IDS2017 uses flow-based features. Raw Wazuh or Suricata alert JSON records cannot be directly passed to these models without a compatible flow feature extraction and preprocessing pipeline.

## 10. Conclusion

Layer 04 successfully implemented and evaluated supervised classification, unsupervised anomaly detection and a hybrid detection strategy.

Random Forest demonstrated the strongest overall performance among the tested configurations and was selected as the primary model.

The experiments also revealed important limitations in detecting unseen attack families, particularly Bot and PortScan.

These findings provide a basis for future improvements and operational integration.

**Development and offline evaluation are complete. Deployment and real-time inference integration in the Ubuntu SOC environment remain separate implementation tasks.**