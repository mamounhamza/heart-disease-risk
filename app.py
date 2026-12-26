"""The Streamlit app. Run it with: streamlit run app.py"""

import streamlit as st

from hospitals import show_hospitals
from prediction import show_prediction
from style import PAGE_STYLE

st.set_page_config(page_title="Heart Disease Prediction", page_icon="❤️", layout="wide")
st.html(PAGE_STYLE)

st.title("Heart Disease Prediction")
st.markdown("A model trained at some hospitals, then tested at ones it has never seen.")

prediction_tab, hospitals_tab = st.tabs(["Prediction", "Unseen hospitals"])
with prediction_tab:
    show_prediction()
with hospitals_tab:
    show_hospitals()

st.divider()
st.caption("A learning project, not a medical tool.")
