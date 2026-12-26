"""The page where you enter a patient and see the model's estimate."""

import numpy as np
import pandas as pd
import streamlit as st

from avatar import patient_figure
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


# Made-up patients, in the order the form shows its questions.
EXAMPLES = {
    "Lower estimate": {
        "age": 45.0, "sex": "Female", "cp": "Partly like heart pain", "exang": "No", "thalch": 165.0,
        "trestbps": 120.0, "chol": 210.0, "fbs": "No", "restecg": "Normal", "oldpeak": 0.0,
    },
    "Close call": {
        "age": 56.0, "sex": "Male", "cp": "Pain not like heart pain", "exang": "No", "thalch": 135.0,
        "trestbps": 130.0, "chol": 250.0, "fbs": "No", "restecg": "Normal", "oldpeak": 1.2,
    },
    "Higher estimate": {
        "age": 62.0, "sex": "Male", "cp": "No chest pain", "exang": "Yes", "thalch": 115.0,
        "trestbps": 145.0, "chol": 280.0, "fbs": "No", "restecg": "ST-T wave change", "oldpeak": 2.0,
    },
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


def rough_percent(estimate):
    """Round to the nearest 5%, because the exact number isn't reliable."""
    nearest = 5 * round(estimate * 20)
    if nearest < 5:
        return "under 5%"
    if nearest > 95:
        return "over 95%"
    if nearest == 50 and estimate < LINE:
        return "just under 50%"
    return f"roughly {nearest}%"


def result_card(estimate):
    """Show the model's call with a rough percentage and a warning about it.

    The exact percentage failed our check at an unseen hospital. See DECISIONS.md.
    """
    says_disease = estimate >= LINE
    call = "Heart disease" if says_disease else "No heart disease"
    return (
        '<div class="card"><div class="row muted" style="margin-top:0"><span>Model\'s call</span>'
        "<span>Chance of heart disease</span></div>"
        f'<div class="call {"yes" if says_disease else "no"}">'
        f"<span>{call}</span><span>{rough_percent(estimate)}</span></div>"
        '<div class="row muted"><span>Less likely</span><span>More likely</span></div>'
        f'<div class="scale"><i style="left:{estimate:.0%}"></i></div>'
        '<p class="muted" style="margin:14px 0 0"><b>Treat the percentage as a rough guide.</b> At '
        "hospitals the model hadn't seen, it could be far off. In Hungary, its average estimate was "
        "49%, but 36% of patients had heart disease.</p></div>"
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


def current_answers():
    """Return what the form shows right now."""
    return {column: st.session_state[column] for column in NAMES}


def submit():
    """Save the form's answers, so the prediction uses them."""
    st.session_state["submitted"] = current_answers()


def use_example(name):
    """Fill in the form with one of the example patients, and predict."""
    for column, answer in EXAMPLES[name].items():
        st.session_state[column] = answer
    submit()


def count_changes(current):
    """Return how many times the patient has changed since the page opened."""
    if st.session_state.get("last_patient", current) != current:
        st.session_state["changes"] = st.session_state.get("changes", 0) + 1
    st.session_state["last_patient"] = current
    return st.session_state.get("changes", 0)


def show_form(training_inputs):
    """Show the questions. The Predict button saves the answers."""

    def number(column, label, step=1.0):
        st.number_input(
            label, float(training_inputs[column].min()), float(training_inputs[column].max()),
            step=step, placeholder=NOT_KNOWN, format="%.1f" if step < 1 else "%.0f",
            value=None, key=column,
        )

    def choice(column, label, options):
        st.selectbox(label, options, key=column)

    with st.container(border=True):
        st.markdown("**Patient details**")
        left, right = st.columns(2, gap="medium")
        with left:
            number("age", "Age")
            choice("sex", "Sex", ["Female", "Male"])
            choice("cp", "Chest pain type", CHEST_PAIN)
            choice("exang", "Chest pain with exercise", YES_NO)
            number("thalch", "Maximum heart rate (exercise test)")
        with right:
            number("trestbps", "Resting blood pressure (mm Hg)")
            number("chol", "Cholesterol (mg/dl)")
            choice("fbs", "Fasting blood sugar over 120 mg/dl", YES_NO)
            choice("restecg", "Resting ECG", RESTING_ECG)
            number("oldpeak", "ECG change with exercise (ST depression)", 0.1)
        st.caption("Don't know a number? Clear the box and the model will use a typical value.")
        st.button("Predict", type="primary", on_click=submit, use_container_width=True)


def to_patient(answers):
    """Turn the form's answers into a one-row table for the model."""
    codes = {"cp": CHEST_PAIN, "exang": YES_NO, "fbs": YES_NO, "restecg": RESTING_ECG}
    row = {c: codes[c][a] if c in codes else a for c, a in answers.items()}
    patient = pd.DataFrame([row])[NUMBER_COLUMNS + CATEGORY_COLUMNS]
    return patient.astype({c: float for c in NUMBER_COLUMNS} | {c: object for c in CATEGORY_COLUMNS})


def show_prediction():
    model, training_inputs = train_final_model()
    if "age" not in st.session_state:
        use_example("Close call")
    answers = current_answers()
    patient = to_patient(st.session_state["submitted"])
    risk = model.predict_proba(patient)[0, 1]
    up_to_date = answers == st.session_state["submitted"]
    changes = count_changes((answers, up_to_date))

    intro, figure = st.columns([3, 2], gap="medium", vertical_alignment="center")
    with intro:
        st.title("Heart Disease Predictor")
        st.markdown(
            "Pick an example patient, or fill in the details and press **Predict**. You'll see "
            "whether the model thinks the patient has heart disease, and why. Nothing is saved."
        )
        st.caption(
            "This model held up at only 2 of 4 new hospitals. See how it was tested in the "
            "**Case study** tab."
        )
        for column, name in zip(st.columns(len(EXAMPLES)), EXAMPLES):
            column.button(name, on_click=use_example, args=(name,), use_container_width=True)
    with figure:
        st.html(patient_figure(answers["sex"], answers["age"], risk if up_to_date else None, changes))

    form, result = st.columns([3, 2], gap="medium")
    with form:
        show_form(training_inputs)
    filled = [c for c in patient if patient[c].isna().iloc[0]]
    with result:
        if not up_to_date:
            st.caption("You've changed the details. Press **Predict** to update the result.")
        st.html(result_card(risk))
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
