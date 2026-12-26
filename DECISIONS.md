# Decisions

## Goal (2026-12-25)

Find out whether a model trained at some hospitals still works at a hospital it has never seen, then put it in a simple Streamlit app.

**Why:** I wanted to explore how ML can help detect people at risk for certain diseases.

## Treat a cholesterol of 0 as missing (2026-12-25)

172 of 920 patients have a cholesterol of 0, which is impossible: all 123 in Switzerland and 49 at VA Long Beach.

**Decision:** Treat 0 as missing. Keep the patients and the column, and fill the gaps using only the training hospitals.

**Why:** I would rather work with the data we have than lose the cholesterol column.

**Options not chosen:** Dropping the column (simpler, but loses a familiar health measure) and dropping the patients (removes Switzerland entirely).

**Tradeoff:** Every Swiss cholesterol value will be an estimate, so cholesterol can't help tell Swiss patients apart.

## Keep cleaning code in a file and explain it in a notebook (2026-12-25)

**Decision:** The code lives in `clean.py`, and `cleaning.ipynb` imports it and shows what it does.

**Tradeoff:** The app and the analysis can share one version of the code, but there are two files to keep up to date.

**Included in this step:** The one blood pressure of 0 (id 754, VA Long Beach) is also treated as missing, for the same reason as cholesterol.

## Each hospital takes a turn as the unseen one (2026-12-25)

**Decision:** Train on three hospitals and test on the fourth, then repeat until each hospital has been the unseen one. In each round, also hold back 20% of patients from the three training hospitals.

**Why:** This gives four answers instead of one, so we can see where the model works and where it fails. The held-back patients show how the model does at familiar hospitals, which is what the unseen score is compared with.

**Options not chosen:** Training on Cleveland only (depends on Cleveland being typical) and hiding one hospital (one hospital could be unusually easy or hard).

**Tradeoff:** There are four sets of results to explain, and Switzerland's will be shaky because it has only 8 healthy patients.

## Leave out `ca`, `thal` and `slope` (2026-12-25)

**Decision:** The model uses 10 columns: age, sex, chest pain type, resting blood pressure, cholesterol, fasting blood sugar, resting ECG, maximum heart rate, chest pain with exercise, and `oldpeak`. It never sees the patient id or hospital name.

**Why:** The three dropped columns are mostly blank outside Cleveland. For example, `ca` is at least 96% blank at the other three hospitals. Filling them in would mean mostly guesses, and could tell the model which hospital a patient came from.

**Options not chosen:** Keeping all 13 columns (too many guesses) and keeping only 7 basics (loses the exercise test results).

**Tradeoff:** We lose some useful medical information, which may lower the score at Cleveland.

**What counts as disease:** `num` of 1 or more. The model predicts yes or no, not how severe it is.

## Start with logistic regression and simple fill-ins (2026-12-25)

**Decision:** The first model is logistic regression. Blank numbers are filled with the median and blank categories with the most common answer, both worked out from the training patients only.

**Why:** It is easy to explain, suits a small dataset, and gives a simple score for more complex models to beat.

**Options not chosen for now:** Random forest and XGBoost (can find more complicated patterns, but are harder to explain and can more easily pick up quirks of the training hospitals).

**Tradeoff:** It can miss more complicated patterns, and every Swiss patient gets the same cholesterol value.

## Score with sick caught, healthy cleared and a ranking score (2026-12-25)

**Decision:** Report three scores: sick patients caught (sensitivity), healthy patients cleared (specificity) and how well the model ranks sick above healthy patients (AUC). Always show the number of patients behind them. Start by calling a probability of 50% or higher "disease".

**Why:** This shows both kinds of mistake. Accuracy alone would mislead us, because always saying "disease" would score 93% on Switzerland.

**Options not chosen:** Accuracy only (hides which mistakes are made) and the ranking score only (doesn't say how many sick patients are missed).

**Tradeoff:** There are more numbers to explain. If we move the 50% line later, we must choose it using training patients only.

## Investigate the VA before trying another model (2026-12-25)

**Decision:** Look into why the model wrongly flags 29 of 51 healthy VA patients, before comparing models or building the app.

**What we found:** Healthy VA patients look like sick patients at the other hospitals: older, mostly male, with lower maximum heart rates and more often no chest pain. Maximum heart rate is also no longer a useful clue there. Missing exercise results don't explain the false alarms.

**Limits:** There are only 51 healthy VA patients, so these are likely reasons, not proof. We did not change the model, so the VA still counts as unseen.

## Compare XGBoost with logistic regression (2026-12-25)

**Decision:** Compare XGBoost with logistic regression, using the same columns, fill-ins and rounds.

**Rule, agreed before seeing any XGBoost scores:** Keep logistic regression unless XGBoost's ranking score is at least 0.02 higher on average across the four unseen hospitals, and it isn't more than 0.02 worse at any of Cleveland, Hungary or the VA. Switzerland isn't in the second check because it has only 8 healthy patients.

**Settings:** Small, cautious trees to limit memorizing. They were fixed before scoring and are not tuned on the unseen hospitals.

**Options not chosen:** Random forest (needs less tuning and no download) and skipping the comparison.

**Tradeoff:** Using the unseen scores to choose a model makes the chosen model's scores slightly optimistic. XGBoost also needs the OpenMP library, which some Macs don't have.

**Result:** We keep logistic regression. XGBoost's average ranking score on unseen hospitals was 0.02 lower (0.79 against 0.81), and it didn't score higher at any of the four. It also failed the rule on all 12 other random draws we tried.

## Build the app as an operating-table game about the model (2026-12-25)

**Decision:** The Streamlit app will have three features, built one at a time: a slider that moves the line between "disease" and "no disease", a what-if calculator, and "you vs the model". The look is inspired by classic operating-table board games.

**Why:** I want it to be interactive and attractive, not just a page of scores.

**Limits we set:** The patient on the table is a robot that stands for the model, so nobody's health is the joke. The character and artwork are our own.

**Buzzer rule:** A hospital buzzes when the model gets more than 1 in 3 sick patients wrong, or more than 1 in 3 healthy patients wrong. This is a game rule we made up, not a medical standard.

**The slider is only for exploring.** We still report results at 50%, because picking the best-looking line on the unseen hospitals would be leakage.

## Put the calculator's main controls first (2026-12-25)

**Decision:** The what-if calculator shows five main controls up front and tucks the other five under "More measurements", where they start as "not known". Its model trains on all four hospitals.

**Why:** It is quick to play with and still uses the whole model.

**Options not chosen:** All 10 controls at once (looks like a medical form) and two patients side by side (crowded on a phone).

**Tradeoff:** Some people will miss the hidden controls. This exact model can't be tested on an unseen hospital, so the app points to the scores from the four earlier rounds.

**Safeguards:** No buzzer or score on this tab, nothing is saved, filled-in values are shown, and the bars are described as patterns, not causes.

**Found while building it:** At unseen hospitals, with the line at 50%, the model caught 62% of sick women (31 of 50) but 85% of sick men (390 of 459). Only 194 of the 920 patients are women. The app says this next to the calculator.

## Skip "You vs the model" for now (2026-12-25)

**Decision:** Leave out the guessing game and move on to the README. This changes the earlier plan to build three app features.

**Why:** The board and calculator already answer the project's question. A 10-patient game would mostly be luck, and could make a project about real illness look less serious.

## Replace the board game design with a clean, dark one (2026-12-25)

**Decision:** Drop the operating-table theme. The app now has a dark design with two pages: a prediction form and the unseen-hospital results. All 10 measurements are on the form, and the result updates when you press Predict.

**Why:** The game board looked unfinished and unpolished. This look is closer to the project that inspired this one.

**What this replaces:** The operating-table board and the calculator with tucked-away controls. The "more than 1 in 3 wrong" rule stays, but now marks a hospital as "struggles" instead of making it buzz.

**Left out on purpose:** Health suggestions and labels like "moderate risk", because this data can't support them.

## Check whether the percentages can be trusted (2026-12-25)

**Decision:** Compare the model's estimates with how many patients really had heart disease at each unseen hospital, and report the result. Don't adjust the model.

**Rule, agreed before seeing the result:** For Cleveland, Hungary and the VA, compare the average estimate with the share of patients who really had heart disease. If any of them is off by more than 10 percentage points, the app stops showing an exact percentage. Switzerland is reported but not in the rule, because it has only 8 healthy patients.

**Options not chosen:** Correcting the percentages (the correction would be learned from familiar hospitals, so it may not help at a new one) and removing them without checking (we would never learn whether they were any good).

**Result:** The percentages failed the rule. In Hungary the average estimate was 49%, but only 36% of patients had heart disease, a gap of 13 points. Cleveland was 7 points too high and the VA was within 1 point. In Switzerland the estimates were 27 points too low (66% against 93%).

With all four hospitals mixed together, the percentages looked accurate: every group was within 8 points. Checking each hospital separately is what showed the problem.

**What happens next:** The app will stop showing an exact percentage.

## Add a case study page to the app (2026-12-25)

**Decision:** Add a page that explains the question, the process, the main decisions and what each one cost.

**Why:** Visitors can see how the project was thought through, not just the final result.

## Show a rough percentage instead of none (2026-12-25)

**Decision:** Show a percentage next to the model's call, rounded to the nearest 5%, with a warning that it can be far off at a new hospital.

**Why:** I liked having a percentage. The rule we agreed on removed the exact number, and this keeps to that while still giving visitors something concrete.

**Options not chosen:** Bringing back the exact percentage (it failed our check) and showing no number at all (less useful to visitors).

**Tradeoff:** Some people may still trust the number too much. Rounding doesn't fix the error, which averaged 13 points in Hungary.

## Lead with the finding and make the app easier to try (2026-12-25)

**Decision:** Each page has its own title and a short explanation. The case study opens with the project's question and its answer. The prediction page has three example patients, the case study has a picture of the four rounds, and the app links to my LinkedIn and GitHub.

**Why:** The app looked like a standard heart disease predictor, and its main idea was hidden behind the second tab. Most visitors also won't know measurements like ST depression.

**Options not chosen:** More tabs or a chatbot, because they would distract from the finding.

## Add a floating model patient (2026-12-25)

**Decision:** The prediction page has a cartoon patient that floats, changes with the sex and age entered, and jumps when a detail changes. A line under the title also gives the main finding.

**Why:** It makes the form more fun to use and shows that the app noticed each change.

**Options not chosen:** Copying Nintendo's Mii characters, because they aren't ours to use. Making the patient look sick or happy with the result, because that would make the prediction seem more certain than it is.

**Tradeoff:** The form now updates as people type, so the result can be out of date until they press Predict. A note says so when that happens.

## Write a one-page validation report (2026-12-25)

**Decision:** `VALIDATION.md` reports the intended use, data, method, results by hospital and sex, and limits.

**Why:** In health and biotech, how a model was tested matters as much as the model. The evidence was spread across the README, the app and this log.

**Options not chosen:** Waiting until the uncertainty ranges are done. The report lists them as missing, and they can be added later. Claiming that it follows TRIPOD+AI in full, because it doesn't cover every item.

## Let the patient's face follow the prediction (2026-12-25)

**Decision:** The patient looks less happy as the estimate rises. A small winged heart floats beside them with the same expression. This replaces the earlier choice to keep the patient's face the same.

**Why:** It makes the result easy to understand at a glance and more fun to explore.

**Options not chosen:** A magnifying glass over the chest, which I tried and replaced with the floating heart. Crying or collapsing at a high estimate, because the estimate can be far off and heart disease is a serious subject.

**Tradeoff:** A face can make the result feel more certain than it is. To limit that, the mood changes gradually, a close call looks neutral, and the face stays neutral until the prediction is up to date. The written warning stays beside the result.

## Add ranges to the scores (2026-12-25)

**Decision:** Each score at the unseen hospitals has a 95% range in the validation report, and the percentages have one in the app. Percentages use the Wilson method, and AUC uses 10,000 redraws of the patients.

**Why:** Some groups are small. Switzerland's 62% comes from 8 healthy patients and could plausibly be anywhere from 31% to 86%.

**What I found:** Hungary's pass and the VA's struggle are clear. Cleveland and Switzerland could go either way. I kept the "2 of 4" rule, because changing it after seeing the ranges would be unfair, and marked those two as close or uncertain.

**Options not chosen:** Redrawing patients for the percentages, because it's unreliable with 8 patients. Retraining the model on every redraw, because it's slower and harder to explain.

**Tradeoff:** The ranges only cover different patients at the same hospitals. They can't show how the model would do at a fifth hospital.

## Add light and dark modes with our own switch (2026-12-25)

**Decision:** The app starts in the light or dark mode the visitor's device uses. Clicking the moon icon switches it.

**Why:** Visitors get the look they already use, and the switch is easy to find.

**Options not chosen:** Upgrading Streamlit to use its built-in light and dark themes. It would be sturdier, but it needs a newer Python and hides the switch in a menu. A menu with System, Light and Dark, because one click is simpler.

**Tradeoff:** The choice isn't saved, so refreshing the page goes back to the device's setting. Light mode recolors Streamlit's own parts with CSS, so a Streamlit upgrade could break it. The version is fixed in `requirements.txt`, and light mode should be checked before changing it. Light mode visitors may also see a brief dark flash while the page loads.
