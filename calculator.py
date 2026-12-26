"""The what-if tab: change a made-up patient and watch the estimate move."""

import numpy as np
import pandas as pd
import streamlit as st

from board import draw_robot
from clean import clean, load_raw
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
    NOT_KNOWN: np.nan,
    "Normal": "normal",
    "Thickened heart muscle": "lv hypertrophy",
    "ST-T wave change": "st-t abnormality",
}
NAMES = {
    "age": "Age",
    "sex": "Sex",
    "cp": "Chest pain type",
    "thalch": "Max heart rate",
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


def fill_ins(model):
    """Return the value the model uses when each column is blank."""
    groups = model[0].named_transformers_
    return dict(zip(NUMBER_COLUMNS, groups["numbers"][0].statistics_)) | dict(
        zip(CATEGORY_COLUMNS, groups["categories"][0].statistics_)
    )


def show_percent(estimate):
    if estimate < 0.01:
        return "<1%"
    return ">99%" if estimate > 0.99 else f"{estimate:.0%}"


def draw_gauge(estimate, line):
    """Draw the estimate on the robot's chest. It never buzzes or frowns."""
    left, width = 130, 300
    label = show_percent(estimate).replace("<", "&lt;").replace(">", "&gt;")
    mark = left + width * line
    chest = f"""
    <text x="280" y="236" text-anchor="middle" font-size="20">Model's estimate</text>
    <text x="280" y="316" text-anchor="middle" font-size="76" font-weight="700">{label}</text>
    <rect x="{left}" y="352" width="{width}" height="34" rx="8" fill="#FFFDF5"/>
    <rect x="{left}" y="352" width="{width * estimate:.1f}" height="34" rx="8" fill="#1F6FC4"/>
    <rect x="{left}" y="352" width="{width}" height="34" rx="8" fill="none" stroke="#5F6C76" stroke-width="4"/>
    <line x1="{mark}" y1="342" x2="{mark}" y2="398" stroke="#2B2320" stroke-width="5"/>
    <text x="{min(max(mark, 170), 390)}" y="424" text-anchor="middle" font-size="18">Your line: {line:.0%}</text>"""
    return draw_robot(chest, "neutral", f"Robot showing the model's estimate: {label}")


def draw_pushes(effects, filled):
    """Draw one bar per column: left pushes down, right pushes up."""
    biggest = max(effects.abs().max(), 1e-9)
    rows = '<div class="push"><span></span><span class="key" style="text-align:right">← Pushes down</span><span class="key">Pushes up →</span></div>'
    for column in effects.abs().sort_values(ascending=False).index:
        size = effects[column]
        bar = f'<i class="{"up" if size > 0 else "down"}" style="width:{abs(size) / biggest:.0%}"></i>'
        note = " (filled in)" if column in filled else ""
        rows += (
            f'<div class="push"><span>{NAMES[column]}{note}</span>'
            f'<span class="left">{bar if size <= 0 else "&nbsp;"}</span>'
            f"<span>{bar if size > 0 else ''}</span></div>"
        )
    return rows


def ask_for_patient(ranges):
    """Show the controls and return the patient as a one-row table."""
    answers = {}
    answers["cp"] = CHEST_PAIN[st.selectbox("Chest pain type", CHEST_PAIN, index=3)]
    low, high = ranges["age"]
    answers["age"] = st.slider("Age", int(low), int(high), 54)
    answers["sex"] = st.radio("Sex", ["Female", "Male"], index=1, horizontal=True)

    low, high = ranges["thalch"]
    unknown = st.session_state.get("no_heart_rate", False)
    rate = st.slider(
        "Max heart rate in an exercise test", int(low), int(high), 140, disabled=unknown
    )
    answers["thalch"] = np.nan if unknown else rate
    st.checkbox("Max heart rate not known", key="no_heart_rate")
    answers["exang"] = YES_NO[
        st.radio("Chest pain with exercise", YES_NO, horizontal=True)
    ]

    with st.expander("More measurements"):
        st.caption("Leave these empty if they're not known.")
        for column, label, step in [
            ("trestbps", "Resting blood pressure (top number, mm Hg)", 1.0),
            ("chol", "Cholesterol (mg/dl)", 1.0),
            ("oldpeak", "ECG change with exercise (ST depression)", 0.1),
        ]:
            low, high = ranges[column]
            value = st.number_input(
                label, low, high, value=None, step=step, placeholder=NOT_KNOWN,
                format="%.1f" if step < 1 else "%.0f",
            )
            answers[column] = np.nan if value is None else value
        answers["fbs"] = YES_NO[
            st.radio("Fasting blood sugar over 120 mg/dl", YES_NO, index=2, horizontal=True)
        ]
        answers["restecg"] = RESTING_ECG[st.selectbox("Resting ECG", RESTING_ECG)]

    patient = pd.DataFrame([answers])[NUMBER_COLUMNS + CATEGORY_COLUMNS]
    return patient.astype({c: float for c in NUMBER_COLUMNS} | {c: object for c in CATEGORY_COLUMNS})


def show_calculator(line):
    model, training_inputs = train_final_model()
    st.markdown(
        "Change this **made-up patient** and watch the model's estimate move. "
        "Nothing you enter is saved."
    )
    st.warning(
        "This is not your risk, and it's not medical advice. The model only learned "
        "from people already being tested for heart disease, and more than half of "
        "them had it. If you're worried about your heart, talk to a doctor.",
        icon="ℹ️",
    )
    controls, result = st.columns(2, gap="large")
    with controls:
        ranges = {c: (training_inputs[c].min(), training_inputs[c].max()) for c in NUMBER_COLUMNS}
        patient = ask_for_patient(ranges)
    filled = [c for c in patient if patient[c].isna().iloc[0]]
    estimate = model.predict_proba(patient)[0, 1]

    with result:
        st.html(draw_gauge(estimate, line))
        if filled:
            values = fill_ins(model)
            shown = {True: "yes", False: "no"}
            st.caption(
                "**Filled in with typical values:** "
                + ", ".join(
                    f"{NAMES[c]} ({values[c]:g})" if c in NUMBER_COLUMNS
                    else f"{NAMES[c]} ({shown.get(values[c], values[c])})"
                    for c in filled
                )
            )
        st.markdown("**What moved the estimate, compared with the average patient**")
        st.html(draw_pushes(pushes(model, training_inputs, patient), filled))
        st.caption(
            "These are patterns in the data, not causes. Changing a number here "
            "doesn't show what would happen if a real person changed it."
        )
    st.info(
        "**Weaker for women.** Only about 1 in 5 patients were women. At hospitals it "
        "hadn't seen, the model caught 62% of sick women (31 of 50) but 85% of sick men."
    )
    st.caption(
        "This version of the model learned from all four hospitals, so there's no unseen "
        "hospital left to test it on. The other tab shows how the same kind of model did "
        "in the four rounds where one hospital was hidden."
    )
