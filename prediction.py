"""The page where you enter a patient and see the model's estimate."""

import numpy as np
import pandas as pd
import streamlit as st

from clean import clean, load_raw
from evaluate import LINE
from features import CATEGORY_COLUMNS, NUMBER_COLUMNS, split_inputs_and_answer
from model import build_model

NOT_KNOWN = "Not known"
YES_NO = {"No": False, "Yes": True, NOT_KNOWN: np.nan}
CHEST_PAIN = {
    "No chest pain": "asymptomatic",
    "Typical heart pain (angina)": "typical angina",
    "Partly like heart pain": "atypical angina",
    "Pain not like heart pain": "non-anginal",
}
RESTING_ECG = {
    "Normal": "normal",
    "Thickened heart muscle": "lv hypertrophy",
    "ST-T wave change": "st-t abnormality",
    NOT_KNOWN: np.nan,
}
NAMES = {
    "age": "Age",
    "sex": "Sex",
    "cp": "Chest pain type",
    "thalch": "Maximum heart rate",
    "exang": "Chest pain with exercise",
    "trestbps": "Resting blood pressure",
    "chol": "Cholesterol",
    "fbs": "High fasting blood sugar",
    "restecg": "Resting ECG",
    "oldpeak": "ECG change with exercise",
}


@st.cache_resource
def train_final_model():
    """Train on all four hospitals. Returns the model and its training inputs."""
    inputs, has_disease = split_inputs_and_answer(clean(load_raw()))
    return build_model().fit(inputs, has_disease), inputs


def column_effects(model, inputs):
    """Return how much each column adds to the model's total, per patient."""
    prepare, classifier = model[0], model[-1]
    effects = np.asarray(prepare.transform(inputs)) * classifier.coef_[0]
    owners = [
        next(c for c in NAMES if name.split("__")[1].startswith(c))
        for name in prepare.get_feature_names_out()
    ]
    return pd.DataFrame(effects, columns=owners, index=inputs.index).T.groupby(level=0).sum().T


def pushes(model, training_inputs, patient):
    """Return each column's push, compared with the average patient."""
    average = column_effects(model, training_inputs).mean()
    return column_effects(model, patient).iloc[0] - average


def show_percent(estimate):
    if estimate < 0.01:
        return "&lt;1%"
    return "&gt;99%" if estimate > 0.99 else f"{estimate:.0%}"


def result_card(estimate):
    says_disease = estimate >= LINE
    call = "Model's call: heart disease" if says_disease else "Model's call: no heart disease"
    return (
        f'<div class="card"><div class="call {"yes" if says_disease else "no"}">{call}</div>'
        f'<div class="muted">Model\'s estimate</div><div class="big">{show_percent(estimate)}</div>'
        f'<div class="track"><i style="width:{estimate:.0%}"></i></div>'
        f'<p class="muted" style="margin:12px 0 0">It says "heart disease" at {LINE:.0%} or higher.</p></div>'
    )


def pushes_card(effects, filled):
    """One bar per measurement: left pushes the estimate down, right pushes it up."""
    biggest = max(effects.abs().max(), 1e-9)
    rows = (
        '<div class="push"><span></span><span class="key" style="text-align:right">← Lower</span>'
        '<span class="key">Higher →</span></div>'
    )
    for column in effects.abs().sort_values(ascending=False).index:
        size = effects[column]
        bar = f'<i class="{"up" if size > 0 else "down"}" style="width:{abs(size) / biggest:.0%}"></i>'
        note = ' <span class="muted">(filled in)</span>' if column in filled else ""
        rows += (
            f'<div class="push"><span>{NAMES[column]}{note}</span>'
            f'<span class="left">{bar if size <= 0 else ""}</span><span>{bar if size > 0 else ""}</span></div>'
        )
    return (
        f'<div class="card"><h4>What moved the estimate</h4>{rows}'
        '<p class="muted" style="margin:12px 0 0">Compared with the average patient. '
        "These are patterns in the data, not causes.</p></div>"
    )


def ask_for_patient(training_inputs):
    """Show the form and return the patient as a one-row table."""

    def number(column, label, example, step=1.0):
        return st.number_input(
            label, float(training_inputs[column].min()), float(training_inputs[column].max()),
            value=example, step=step, placeholder=NOT_KNOWN, format="%.1f" if step < 1 else "%.0f",
        )

    def choice(label, options, example=0):
        return options[st.selectbox(label, options, index=example)]

    answers = {}
    with st.form("patient"):
        st.markdown("**Patient details**")
        left, right = st.columns(2, gap="medium")
        with left:
            answers["age"] = number("age", "Age", 54.0)
            answers["sex"] = choice("Sex", {"Female": "Female", "Male": "Male"}, 1)
            answers["cp"] = choice("Chest pain type", CHEST_PAIN, 3)
            answers["exang"] = choice("Chest pain with exercise", YES_NO)
            answers["thalch"] = number("thalch", "Maximum heart rate (exercise test)", 140.0)
        with right:
            answers["trestbps"] = number("trestbps", "Resting blood pressure (mm Hg)", 130.0)
            answers["chol"] = number("chol", "Cholesterol (mg/dl)", 240.0)
            answers["fbs"] = choice("Fasting blood sugar over 120 mg/dl", YES_NO)
            answers["restecg"] = choice("Resting ECG", RESTING_ECG)
            answers["oldpeak"] = number("oldpeak", "ECG change with exercise (ST depression)", 0.5, 0.1)
        st.caption("Don't know a number? Clear the box and the model will use a typical value.")
        st.form_submit_button("Predict", type="primary", use_container_width=True)

    answers = {c: np.nan if v is None else v for c, v in answers.items()}
    patient = pd.DataFrame([answers])[NUMBER_COLUMNS + CATEGORY_COLUMNS]
    return patient.astype({c: float for c in NUMBER_COLUMNS} | {c: object for c in CATEGORY_COLUMNS})


def show_prediction():
    model, training_inputs = train_final_model()
    st.markdown("Try the example patient, or change the details and press **Predict**. Nothing is saved.")
    form, result = st.columns([3, 2], gap="medium")
    with form:
        patient = ask_for_patient(training_inputs)
    filled = [c for c in patient if patient[c].isna().iloc[0]]
    with result:
        st.html(result_card(model.predict_proba(patient)[0, 1]))
        st.html(pushes_card(pushes(model, training_inputs, patient), filled))
    st.info(
        "**This is not your risk, and it's not medical advice.** The model learned only from people "
        "already being tested for heart disease, and more than half of them had it. It also misses "
        "more sick women than sick men. If you're worried about your heart, talk to a doctor."
    )
    st.caption(
        "This model learned from all four hospitals, so there's no unseen hospital left to test it on. "
        "The scores under \"Unseen hospitals\" come from the four rounds where one hospital was hidden."
    )
