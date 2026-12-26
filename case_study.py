"""The page that explains the process and the decisions behind the project."""

import streamlit as st

STEPS = [
    ("Look before building", "I checked the data by hospital first. All 123 Swiss patients had a cholesterol of 0, which is impossible."),
    ("Hide a hospital", "I trained on three hospitals and tested on the fourth, then repeated that until each one had been hidden."),
    ("Start simple", "I built an easy-to-explain model first, to give more complex ones a score to beat."),
    ("Ask why it failed", "At the VA, the first suspect was missing exercise results. The data said no: its healthy patients look like sick patients elsewhere."),
    ("Test the app itself", "I checked whether the app's percentages matched reality. They didn't, so it now shows only a rough one, with a warning."),
]

# What I chose, what I turned down, and what the choice cost.
DECISIONS = [
    (
        "Treat a cholesterol of 0 as missing",
        "Dropping the column, or dropping those patients",
        "Every Swiss cholesterol value is an estimate.",
    ),
    (
        "Let every hospital take a turn as the unseen one",
        "Training only on Cleveland, or hiding just one hospital",
        "There are four sets of results to explain instead of one.",
    ),
    (
        "Leave out three mostly blank measurements",
        "Keeping all 13 and filling in the gaps with guesses",
        "The model loses some useful medical information.",
    ),
    (
        "Score both kinds of mistake",
        "Reporting accuracy alone. Always saying \"disease\" would score 93% in Switzerland",
        "There are more numbers to explain.",
    ),
    (
        "Keep the simpler model",
        "XGBoost, which didn't score higher at any unseen hospital",
        "It can miss more complicated patterns.",
    ),
    (
        "Show only a rough percentage",
        "Showing an exact number, when the average was 13 points too high in Hungary, or no number at all",
        "Some people may still trust the number too much.",
    ),
]


HOSPITALS = ["Cleveland", "Hungary", "Switzerland", "VA Long Beach"]


def rounds_picture():
    """Draw the four rounds: each hospital is hidden once, then used as the test."""
    cells = "<b></b>" + "".join(f"<b>{h}</b>" for h in HOSPITALS)
    for number, hidden in enumerate(HOSPITALS, start=1):
        cells += f"<b>Round {number}</b>" + "".join(
            '<span class="test">Test</span>' if h == hidden else "<span>Train</span>"
            for h in HOSPITALS
        )
    label = "Four rounds. In each, the model trains on three hospitals and is tested on the fourth."
    return f'<div class="card"><div class="rounds" role="img" aria-label="{label}">{cells}</div></div>'


def step_card(number, title, text):
    return (
        f'<div class="card step"><span class="number">{number}</span>'
        f'<div><h4>{title}</h4><p class="muted">{text}</p></div></div>'
    )


def decision_card(choice, instead_of, cost):
    return (
        f'<div class="card"><h4>{choice}</h4>'
        f'<p class="muted"><b>Instead of:</b> {instead_of}.</p>'
        f'<p class="muted"><b>What it cost:</b> {cost}</p></div>'
    )


def show_case_study():
    st.title("Does a heart disease model work at a new hospital?")
    st.markdown(
        "**Sometimes.** I tested one at four hospitals it had never seen. It held up at two and "
        "struggled at two."
    )

    st.subheader("The question")
    st.markdown(
        "I wanted to explore how ML can help detect people at risk for certain diseases. Many "
        "projects test a model on patients from the same hospitals it learned from. I asked what "
        "happens at a hospital **the model has never seen**, using 920 patients from four hospitals."
    )

    st.subheader("How I tested it")
    st.html(rounds_picture())
    st.caption("The model never sees the test hospital's patients while it's learning.")

    st.subheader("How I worked")
    st.html(
        '<div class="steps">'
        + "".join(step_card(n, *step) for n, step in enumerate(STEPS, start=1))
        + "</div>"
    )

    st.subheader("The decisions that mattered")
    st.html('<div class="cards findings">' + "".join(decision_card(*d) for d in DECISIONS) + "</div>")
    st.caption(
        "For XGBoost and the percentages, I set the pass mark before seeing the results, "
        "so I couldn't move it afterwards."
    )

    st.subheader("What I learned")
    st.markdown(
        "- **Where you test matters.** The model held up at two unseen hospitals and struggled at two.\n"
        "- **Averages hide problems.** With all four hospitals mixed together, the percentages looked accurate.\n"
        "- **One score isn't enough.** Hungary had the best ranking score, but its percentages were off."
    )

    st.subheader("Limits and next steps")
    st.markdown(
        "The data is small and dates from the 1980s, and everyone in it was already being tested for "
        "heart disease. Next, I'd look into why the model misses more sick women than sick men, then "
        "test it once on a newer dataset from a fifth hospital."
    )
    st.markdown(
        "[Read the full decision log on GitHub]"
        "(https://github.com/mamounhamza/heart-disease-risk/blob/main/DECISIONS.md)"
        " · [Read the one-page validation report]"
        "(https://github.com/mamounhamza/heart-disease-risk/blob/main/VALIDATION.md)"
    )
