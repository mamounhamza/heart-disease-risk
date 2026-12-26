# Does a heart disease model work at a hospital it has never seen?

**Sometimes.** I trained a model at three hospitals, tested it on a fourth, and repeated that until each hospital had been the unseen one. It held up at two hospitals and struggled at the other two. It also missed more sick women than sick men.

**[Try the live app](https://heart-disease-new-hospital.streamlit.app/)** or read the [one-page validation report](VALIDATION.md).

![The app's "Unseen hospitals" page. The model holds up at Cleveland and Hungary and struggles at Switzerland and VA Long Beach.](images/unseen-hospitals.jpg)

*A hospital "struggles" when the model gets more than 1 in 3 of its sick or healthy patients wrong. That's my own rule, not a medical standard.*

## Why I built this

I wanted to explore how ML can help detect people at risk for certain diseases.

Many projects test a model on patients from the same hospitals it learned from. I wanted to know what happens somewhere new.

## Results

| Unseen hospital | Sick patients caught | Healthy patients cleared | Ranking score | Ranking score at familiar hospitals |
|---|---|---|---|---|
| Cleveland | 84% of 139 | 72% of 165 | 0.86 | 0.88 |
| Hungary | 86% of 106 | 74% of 187 | 0.89 | 0.83 |
| Switzerland | 73% of 115 | 62% of 8 | 0.75 | 0.83 |
| VA Long Beach | 87% of 149 | 43% of 51 | 0.75 | 0.85 |

The ranking score (AUC) is how often the model gives a sick patient a higher estimate than a healthy one: 0.5 is guessing and 1.0 is perfect. The last column uses patients held back from the three training hospitals.

- **The VA's healthy patients look like sick patients elsewhere.** They are older, mostly male and have lower maximum heart rates, so the model wrongly flags 29 of 51.
- **Sick women are missed more often.** The model caught 62% of sick women (31 of 50) but 85% of sick men (390 of 459). Only 194 of the 920 patients are women.
- **Its percentages can't be trusted at a new hospital.** In Hungary, the average estimate was 49%, but 36% of patients had heart disease. With all four hospitals mixed together the percentages looked accurate, which hid the problem. That's why the app shows only a rough percentage, with a warning.
- **A more complex model didn't help.** XGBoost averaged 0.79 at unseen hospitals and logistic regression averaged 0.81, so I kept the simpler one. I set the rule for choosing before seeing XGBoost's scores.
- **Two verdicts are close.** With different patients, Cleveland and Switzerland could each land on either side of my rule. The [validation report](VALIDATION.md) gives a range for every score.

## The app

You can also enter a patient's details and see the model's call, and what pushed it up or down. A case study page walks through the process and the main decisions. The app starts in your device's light or dark mode, and the moon icon switches it.

![The app's "Prediction" page, with a form for a patient's details and the model's call beside it.](images/prediction.jpg)

## How it works

1. **Clean:** a cholesterol or blood pressure of 0 is impossible, so I treat it as missing. All 123 Swiss patients had a cholesterol of 0.
2. **Choose columns:** I use 10 measurements and leave out 3 that were mostly blank outside Cleveland. The model never sees the hospital name.
3. **Train:** logistic regression, with blanks filled in using only the training patients.
4. **Test:** each hospital takes a turn as the unseen one.

The [validation report](VALIDATION.md) covers the methods, results and limits on one page. [DECISIONS.md](DECISIONS.md) explains each choice, including the options I turned down.

## Limits

- **This is a learning project, not medical advice.**
- It shows who had heart disease when they were tested, not who will get it later.
- Everyone in the data was already being tested for heart disease, and 55% had it. The results don't apply to the general public.
- The data is small and dates from the 1980s, so it may not reflect patients today.
- I compared two models using the unseen hospitals, which makes the chosen model's scores slightly optimistic.
- One Cleveland patient (id 304) may belong to Hungary, and two pairs of patients may be duplicates. I left them in.

## Run it yourself

I built it with Python 3.9, and the live app runs on 3.12. From the project folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

To see the results table, run `.venv/bin/python evaluate.py`. To run the notebooks or the model comparison in `compare_models.py`, install `requirements-dev.txt` instead. `compare_models.py` has a note at the top for Macs where XGBoost won't load.

| File | What it does |
|---|---|
| `clean.py` | Loads the data and blanks out impossible values |
| `features.py` | Chooses the columns |
| `splits.py` | Gives each hospital a turn as the unseen one |
| `model.py` | Builds the model |
| `evaluate.py` | Scores it |
| `ranges.py` | Works out how much each score could vary |
| `validation_tables.py` | Prints the results by hospital and sex for the [validation report](VALIDATION.md) |
| `check_percentages.py` | Checks whether its percentages match reality |
| `compare_models.py` | Compares it with XGBoost |
| `app.py`, `prediction.py`, `hospitals.py`, `case_study.py`, `avatar.py`, `style.py`, `theme.py` | The Streamlit app |
| `cleaning.ipynb`, `va_investigation.ipynb` | Notebooks that explain the cleaning and the VA results |

## Data

[Heart Disease](https://archive.ics.uci.edu/dataset/45/heart+disease) from the UCI Machine Learning Repository, by Andras Janosi, William Steinbrunn, Matthias Pfisterer and Robert Detrano (1989), [DOI 10.24432/C52P4X](https://doi.org/10.24432/C52P4X), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project uses a version that combines the four hospitals into one file.

Built by Mamoun Hamza ([LinkedIn](https://www.linkedin.com/in/mamounhamza)). The code is under the [MIT License](LICENSE).
