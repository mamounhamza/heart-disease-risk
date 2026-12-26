# Validation report

**Question:** does a model that predicts heart disease still work at a hospital it wasn't trained on?

**Answer:** sometimes. It held up at Cleveland and Hungary and struggled at Switzerland and VA Long Beach. It isn't ready for use with real patients.

This report follows the spirit of [TRIPOD+AI](https://www.tripod-statement.org), a checklist for reporting prediction models. It doesn't cover every item.

## Model and intended use

| | |
|---|---|
| **Predicts** | Whether a patient had heart disease when they were tested, not whether they'll get it later |
| **Intended use** | Learning and demonstration only |
| **Patients it covers** | Adults already being tested for heart disease |
| **Model** | Logistic regression, which flags heart disease at an estimate of 50% or more |
| **Inputs** | Age, sex, chest pain type, resting blood pressure, cholesterol, fasting blood sugar, resting ECG, maximum heart rate, chest pain with exercise and ST depression |

## Data

920 patients from four hospitals, collected in the 1980s (UCI Heart Disease). 55% had heart disease and 21% were women.

| Hospital | Patients | Had heart disease | Women | Median age | Main gaps |
|---|---|---|---|---|---|
| Cleveland | 304 | 46% | 97 | 55.5 | None |
| Hungary | 293 | 36% | 81 | 49 | Cholesterol 8% blank |
| Switzerland | 123 | 93% | 10 | 56 | Cholesterol 100% and blood sugar 61% blank |
| VA Long Beach | 200 | 74% | 6 | 60 | Five inputs 26–28% blank |

## Method

- **Leave one hospital out.** I trained on three hospitals, tested on the fourth, and repeated that four times.
- **Preventing data leakage.** Fill-ins for blanks, scaling and category encoding were learned from the training patients only. The hospital's name wasn't an input.
- **Comparison with familiar hospitals.** I held back 20% of patients from the training hospitals to compare with the unseen one.
- **Model choice.** XGBoost had to beat logistic regression by a rule I set before seeing its scores. It didn't: its average AUC at unseen hospitals was 0.79, against 0.81.
- **Ranges.** The percentages use the Wilson method, which suits small groups. The AUC ranges come from redrawing the sick and healthy patients 10,000 times.
- **"Struggles"** means the model got more than 1 in 3 sick or healthy patients wrong. That's my own rule, not a medical standard.

## Results at unseen hospitals

Square brackets show 95% ranges.

| Hospital | Sick patients caught (sensitivity) | Healthy patients cleared (specificity) | AUC | AUC at familiar hospitals | Verdict |
|---|---|---|---|---|---|
| Cleveland | 84% [77–89%], 117 of 139 | 72% [65–78%], 119 of 165 | 0.86 [0.82–0.90] | 0.88 | Holds up (close) |
| Hungary | 86% [78–91%], 91 of 106 | 74% [68–80%], 139 of 187 | 0.89 [0.84–0.93] | 0.83 | Holds up |
| Switzerland | 73% [64–80%], 84 of 115 | 62% [31–86%], 5 of 8 | 0.75 [0.54–0.93] | 0.83 | Struggles (uncertain) |
| VA Long Beach | 87% [80–91%], 129 of 149 | 43% [31–57%], 22 of 51 | 0.75 [0.66–0.82] | 0.85 | Struggles |

**How firm are the verdicts?** The line is 67% for both sick and healthy patients. Hungary's ranges stay above it, and the VA's range for healthy patients stays below it. Cleveland and Switzerland have ranges that cross it, so different patients could change their verdicts. I set the rule on the scores themselves, before calculating ranges, so I kept the verdicts and marked these two.

**Do the percentages match reality (calibration)?** Not reliably. I set a limit of 10 points before checking, leaving out Switzerland because it has so few healthy patients. Hungary failed.

| Hospital | Average estimate | Actually had heart disease | Gap |
|---|---|---|---|
| Cleveland | 52% | 46% | +7 points |
| Hungary | 49% | 36% | +13 points |
| Switzerland | 66% | 93% | −27 points |
| VA Long Beach | 75% | 74% | +1 point |

## Results by sex

These combine the four unseen-hospital rounds.

| | Sick patients caught | Healthy patients cleared | AUC |
|---|---|---|---|
| Women | 62% [48–74%], 31 of 50 | 88% [81–92%], 126 of 144 | 0.83 [0.75–0.90] |
| Men | 85% [81–88%], 390 of 459 | 60% [54–65%], 159 of 267 | 0.82 [0.79–0.85] |

The model ranks women about as well as men, but at the 50% line it misses more sick women and wrongly flags more healthy men. The ranges for women and men don't overlap on either score, so chance alone is unlikely to explain the gap. A different line might help, but I haven't tested one for each sex.

## Limits

- **Small groups.** Switzerland has 8 healthy patients, and only 50 women in the data were sick, so their ranges are wide.
- **What the ranges leave out.** They only cover different patients at the same hospitals. They don't cover retraining the model, and they can't show how it would do at a fifth hospital.
- **Slightly optimistic scores.** I used the unseen hospitals to compare two models, so they weren't completely untouched.
- **Old data.** Patients and tests from the 1980s may not reflect care today.
- **Possible data errors.** One Cleveland patient may belong to Hungary, and two pairs of patients may be duplicates. I left them in.
- **The app's final model** learned from all four hospitals, so there was no unseen hospital left to test it on.

## What it would need next

1. A closer look at the missed women, with more women in the data.
2. A test on recent patients from a new hospital, with the model and its 50% line fixed beforehand.

## Reproduce it

After the setup in the [README](README.md#run-it-yourself), these commands print the results:

```bash
.venv/bin/python validation_tables.py
.venv/bin/python evaluate.py
```

[DECISIONS.md](DECISIONS.md) explains the choices behind the method.
