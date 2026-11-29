# Layer 04 – Machine Learning

## Thursday Validation Report

**Dataset:** CIC-IDS2017

**Training:** Monday–Wednesday

**Validation:** Thursday

**Random Forest threshold:** 0.10

**Isolation Forest thresholds:** calibrated on BENIGN training data (FPR_1 and FPR_5).

## 1. Overall Results

| Model | Accuracy | Precision | Recall | F1 | TN | FP | FN | TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.9821 | 0.9337 | 0.9702 | 0.9516 | 9652 | 150 | 65 | 2114 |
| Isolation Forest FPR_1 | 0.8161 | 0.3537 | 0.0133 | 0.0257 | 9749 | 53 | 2150 | 29 |
| Isolation Forest FPR_5 | 0.8079 | 0.3277 | 0.0532 | 0.0916 | 9564 | 238 | 2063 | 116 |
| Hybrid OR FPR_1 | 0.9794 | 0.9132 | 0.9798 | 0.9453 | 9599 | 203 | 44 | 2135 |
| Hybrid OR FPR_5 | 0.9671 | 0.8490 | 0.9963 | 0.9168 | 9416 | 386 | 8 | 2171 |

## 2. Detection by Attack Type

Detection rate = detected attack flows / total attack flows.

| Attack Type | Samples | Random Forest | Isolation Forest FPR_1 | Isolation Forest FPR_5 | Hybrid OR FPR_1 | Hybrid OR FPR_5 |
|---|---:|---:|---:|---:|---:|---:|
| Infiltration | 36 | 0/36 (0.0%) | 13/36 (36.1%) | 28/36 (77.8%) | 13/36 (36.1%) | 28/36 (77.8%) |
| Web Attack – Brute Force | 1470 | 1449/1470 (98.6%) | 0/1470 (0.0%) | 72/1470 (4.9%) | 1449/1470 (98.6%) | 1470/1470 (100.0%) |
| Web Attack – Sql Injection | 21 | 21/21 (100.0%) | 0/21 (0.0%) | 0/21 (0.0%) | 21/21 (100.0%) | 21/21 (100.0%) |
| Web Attack – XSS | 652 | 644/652 (98.8%) | 16/652 (2.5%) | 16/652 (2.5%) | 652/652 (100.0%) | 652/652 (100.0%) |

## 3. Operational Comparison

| Configuration | Recall | Precision | False Positives | False Negatives |
|---|---:|---:|---:|---:|
| Random Forest | 0.9702 | 0.9337 | 150 | 65 |
| Hybrid OR FPR_1 | 0.9798 | 0.9132 | 203 | 44 |
| Hybrid OR FPR_5 | 0.9963 | 0.8490 | 386 | 8 |

## 4. Interpretation

- Random Forest is the primary supervised detector.
- Isolation Forest provides complementary anomaly detection.
- Hybrid OR increases detection coverage but also increases false positives.
- FPR_1 is the more conservative hybrid operating point.
- FPR_5 prioritizes recall at a higher false-positive cost.

## 5. Methodological Limitations

- Thursday was used for error analysis and configuration comparison.
- These results are exploratory validation results, not an independent final performance estimate.
- Isolation Forest thresholds were calibrated using BENIGN training data.
- Calibration FPR is not a guarantee of the actual FPR on Thursday.
- Friday remains reserved as the untouched final test dataset.
- CIC-IDS2017 flow features are not directly interchangeable with raw Wazuh or Suricata alert fields.

## 6. Current Architecture

1. Random Forest: primary detector.
2. Isolation Forest: complementary experimental detector.
3. Hybrid OR: evaluated at FPR_1 and FPR_5.

The final operating configuration should be selected after the independent Friday evaluation.
