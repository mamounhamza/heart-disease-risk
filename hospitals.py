"""The page that shows how the model did at each unseen hospital."""

import streamlit as st

from evaluate import unseen_risks
from ranges import share_range
from style import meter

# Our own rule: a hospital "struggles" when more than 1 in 3 of its sick
# patients, or more than 1 in 3 of its healthy patients, are wrong.
GOOD_ENOUGH = 2 / 3


@st.cache_data
def load_risks():
    return unseen_risks()


def scores_at(risks, cutoff):
    """Return the share of sick caught and healthy cleared at each hospital."""
    rows = risks.assign(flagged=risks["risk"] >= cutoff)
    sick, healthy = rows[rows["sick"]], rows[~rows["sick"]]
    scores = sick.groupby("hospital")["flagged"].agg(caught="mean", sick="size")
    scores["cleared"] = 1 - healthy.groupby("hospital")["flagged"].mean()
    scores["healthy"] = healthy.groupby("hospital").size()
    return scores


def holds_up(row):
    return row["caught"] >= GOOD_ENOUGH and row["cleared"] >= GOOD_ENOUGH


def hospital_card(name, row):
    chip = (
        '<span class="chip good">✓ Holds up</span>'
        if holds_up(row)
        else '<span class="chip bad">✕ Struggles</span>'
    )
    return (
        f'<div class="card"><div class="top"><h4>{name}</h4>{chip}</div>'
        + meter("Sick patients caught", row["caught"], *share_range(row["caught"] * row["sick"], row["sick"]))
        + meter("Healthy patients cleared", row["cleared"], *share_range(row["cleared"] * row["healthy"], row["healthy"]))
        + f'<p class="muted" style="margin:14px 0 0">Tested on {row["sick"]:.0f} sick and '
        f'{row["healthy"]:.0f} healthy patients</p></div>'
    )


def finding(title, text):
    return f'<div class="card"><h4>{title}</h4><p class="muted" style="margin:8px 0 0">{text}</p></div>'


def show_hospitals():
    st.title("How It Did at Unseen Hospitals")
    st.markdown(
        "Each score comes from a model that never saw that hospital. Move the slider to change "
        "how sure the model must be before it says \"heart disease\"."
    )
    cutoff = st.slider(
        "Call it heart disease when the estimate is at least",
        0, 100, 50, format="%d%%",
        help="A lower cutoff catches more sick patients but causes more false alarms. "
        "The project's official results use 50%.",
    )
    scores = scores_at(load_risks(), cutoff / 100)
    cards = "".join(hospital_card(name, row) for name, row in scores.iterrows())
    st.html(f'<div class="cards">{cards}</div>')
    st.caption(
        "A hospital \"struggles\" when the model gets more than 1 in 3 of its sick or healthy "
        "patients wrong. That's this project's own rule, not a medical standard. \"Likely\" shows "
        "how far a score could move with different patients from the same hospital (a 95% range)."
    )

    st.subheader("What I found")
    st.html(
        '<div class="cards findings">'
        + finding("No cutoff fixes it", "Wherever you move the slider, at least two hospitals struggle.")
        + finding("Too many false alarms at the VA", "Its healthy patients look like sick patients elsewhere: older, mostly male, with lower maximum heart rates.")
        + finding("Sick women are missed more", "At 50%, the model caught 62% of sick women (31 of 50) but 85% of sick men.")
        + finding("Its percentages are off", "In Hungary, its average estimate was 49%, but 36% of patients had heart disease. So the Prediction page only shows a rough one.")
        + finding("Two verdicts are close", "At 50%, Cleveland and Switzerland could each land on either side of the line with different patients. Switzerland has only 8 healthy patients.")
        + "</div>"
    )
