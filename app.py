"""The Streamlit app. Run it with: streamlit run app.py"""

import streamlit as st

from case_study import show_case_study
from hospitals import show_hospitals
from prediction import show_prediction
from style import PAGE_STYLE

GITHUB = "https://github.com/mamounhamza"
LINKEDIN = "https://www.linkedin.com/in/mamounhamza"

st.set_page_config(page_title="Heart Disease Predictor", page_icon="❤️", layout="wide")
st.html(PAGE_STYLE)

prediction_tab, hospitals_tab, case_study_tab = st.tabs(
    ["Prediction", "Unseen hospitals", "Case study"]
)
with prediction_tab:
    show_prediction()
with hospitals_tab:
    show_hospitals()
with case_study_tab:
    show_case_study()

st.divider()
st.caption(
    f"Built by Mamoun Hamza · [LinkedIn]({LINKEDIN}) · [GitHub]({GITHUB}) · "
    f"[See the code]({GITHUB}/heart-disease-risk) · "
    "A learning project, not a medical tool."
)
