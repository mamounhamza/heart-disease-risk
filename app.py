"""The Streamlit app. Run it with: streamlit run app.py"""

import streamlit as st

from board import PAGE_STYLE, buzzes, draw_board, draw_patients
from calculator import show_calculator
from evaluate import unseen_risks


def scores_at(risks, line):
    """Return the share of sick caught and healthy cleared at each hospital."""
    flagged = risks["risk"] >= line
    return risks.assign(caught=flagged, cleared=~flagged).groupby("hospital").apply(
        lambda p: p.loc[p["sick"], ["caught"]].mean().combine_first(
            p.loc[~p["sick"], ["cleared"]].mean()
        ),
        include_groups=False,
    )


def count_buzzing(scores):
    return sum(buzzes(s["caught"], s["cleared"]) for _, s in scores.iterrows())


@st.cache_data
def load_risks():
    return unseen_risks()


@st.cache_data
def fewest_buzzing(risks):
    return min(count_buzzing(scores_at(risks, line / 100)) for line in range(101))


st.set_page_config(page_title="Operate on the Model", page_icon="🩺", layout="wide")
st.html(PAGE_STYLE)
risks = load_risks()

st.title("🩺 Operate on the Model")
board_tab, calculator_tab = st.tabs(["⚡ Unseen hospitals", "🔧 What if?"])

with board_tab:
    st.markdown(
        "This model estimates which patients have heart disease. Each slot is a "
        "hospital it **never saw** during training. Move the line and try to keep "
        "every hospital from buzzing."
    )

    percent = st.slider(
        "Call it disease when the model's estimate is at least…", 0, 100, 50, format="%d%%"
    )
    line = percent / 100
    scores = scores_at(risks, line)
    buzzing = count_buzzing(scores)

    left, right = st.columns(2, gap="large")

    with left:
        if buzzing:
            st.markdown(f"### ⚡ {buzzing} of {len(scores)} hospitals buzzing")
        else:
            st.markdown("### ✓ All quiet")
        st.html(draw_board(scores))
        st.caption(
            "**Caught**: sick patients the model flagged. **Cleared**: healthy patients "
            "it didn't flag. A slot buzzes when more than 1 in 3 sick, or more than "
            "1 in 3 healthy, patients are wrong. That's our game rule, not a medical standard."
        )

    with right:
        hospital = st.segmented_control(
            "Look inside a hospital", list(scores.index), default="VA Long Beach"
        ) or "VA Long Beach"
        patients = risks[risks["hospital"] == hospital]
        for sick, name, good, bad in [
            (True, "Sick patients", "caught", "missed"),
            (False, "Healthy patients", "cleared", "false alarms"),
        ]:
            group = patients.loc[patients["sick"] == sick, "risk"]
            n_right = int(((group >= line) == sick).sum())
            st.markdown(
                f"**{name} ({len(group)})**: ✓ {n_right} {good}, ✕ {len(group) - n_right} {bad}"
            )
            st.html(draw_patients(group, sick, line))
        if hospital == "Switzerland":
            st.info("Only 8 healthy patients here, so one patient changes the score a lot.")

    with st.expander("Can you stop every buzzer?"):
        fewest = fewest_buzzing(risks)
        st.markdown(
            (
                f"No. The best any line can do is **{fewest} buzzing**. "
                if fewest
                else "Yes, at least one line does it. "
            )
            + "A line that suits one hospital can fail at another, which is why a model "
            "should be tested somewhere new before anyone relies on it."
        )

    with st.expander("See the numbers as a table"):
        st.dataframe(
            scores.rename(columns={"caught": "Sick caught", "cleared": "Healthy cleared"})
            .rename_axis("Hospital")
            .style.format("{:.0%}")
        )

with calculator_tab:
    show_calculator(line)

st.caption(
    "Learning project, not medical advice. The slider is for exploring: the project's "
    "official results use 50%, chosen before we saw any scores."
)
