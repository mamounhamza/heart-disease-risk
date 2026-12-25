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
