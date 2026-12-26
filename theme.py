"""The moon button: start from the visitor's device setting, and switch on a click.

Streamlit 1.50 allows one custom theme, so .streamlit/config.toml holds the dark
one and the CSS here turns it light. If you upgrade Streamlit, check light mode.
"""

import streamlit as st

# The colors our own cards and charts use. style.py refers to them by name.
DARK_COLORS = """
:root { --page: #0B1020; --card: #141B2D; --line: #2A3550; --text: #E8ECF5; --muted: #A9B4CC;
  --good-bg: #12372F; --good: #7FE3CF; --bad-bg: #43202A; --bad: #FFA9B4;
  --tile: #223052; --tile-text: #C4D0EA; --axis: #6B7894; --bar: #5B9BF5;
  --knob: #0B1020; --shadow: #000000; }
.st-key-to-dark { display: none; }
"""
LIGHT_COLORS = """
:root { --page: #F6F8FC; --card: #FFFFFF; --line: #D3DAE8; --text: #161D30; --muted: #535F7A;
  --good-bg: #D8F3EC; --good: #0B5848; --bad-bg: #FCE0E5; --bad: #9A1D33;
  --tile: #E3E9F5; --tile-text: #36435F; --axis: #8A96AF; --bar: #3B7BDD;
  --knob: #36435F; --shadow: #8A96AF;
  --field: #EDF1F8; --accent: #C9213F; --link: #1B53BF; color-scheme: light; }
.st-key-to-dark { display: block; }
.st-key-to-light { display: none; }
"""

# Streamlit's own parts, which only need recoloring in light mode.
LIGHT_STREAMLIT = """
.stApp { background: var(--page) !important; color: var(--text) !important; color-scheme: light !important; }
[data-testid="stHeader"] { background: var(--page) !important; }
[data-testid="stHeader"] button, [data-testid="stHeader"] a, [data-testid="stHeader"] span { color: var(--text) !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp label,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMarkdownContainer"] :is(p, strong, li) { color: var(--text) !important; }
.stApp [data-testid="stCaptionContainer"] { opacity: 1 !important; }
.stApp [data-testid="stCaptionContainer"] :is(p, strong) { color: var(--muted) !important; }
.stApp [data-testid="stMarkdownContainer"] a, .stApp [data-testid="stCaptionContainer"] a { color: var(--link) !important; }
.stApp hr { border-color: var(--line) !important; }
.stApp [data-testid="stVerticalBlock"] { border-color: var(--line) !important; }
[data-testid="stNumberInputContainer"], [data-testid="stNumberInputContainer"] :is(div, button),
[data-testid="stSelectbox"] [data-baseweb="select"] > div { background-color: var(--field) !important; }
[data-testid="stNumberInputContainer"]:not(:focus-within),
[data-testid="stSelectbox"] [data-baseweb="select"]:not(:focus-within) > div { border-color: var(--line) !important; }
[data-testid="stNumberInputContainer"] :is(input, button, svg), [data-testid="stSelectbox"] [data-baseweb="select"] * {
  color: var(--text) !important; -webkit-text-fill-color: var(--text); }
[data-testid="stNumberInputContainer"] input::placeholder { color: var(--muted) !important; -webkit-text-fill-color: var(--muted); }
[data-testid="stNumberInputContainer"] button:hover { background-color: var(--line) !important; }
.stApp [data-testid="stBaseButton-secondary"] {
  background: var(--card) !important; border-color: var(--line) !important; color: var(--text) !important; }
.stApp [data-testid="stBaseButton-secondary"]:hover { border-color: var(--accent) !important; }
.stApp [data-testid="stBaseButton-primary"] { background: var(--accent) !important; border-color: var(--accent) !important; }
.stApp [data-testid="stBaseButton-primary"] p { color: #FFFFFF !important; }
.stApp [role="tab"][aria-selected="true"] p, .stApp [role="tab"]:hover p,
[data-testid="stSliderThumbValue"] { color: var(--accent) !important; }
[data-testid="stSliderTickBar"] * { color: var(--muted) !important; }
[data-baseweb="tab-highlight"] { background: var(--accent) !important; }
[data-baseweb="tab-border"] { background: var(--line) !important; }
[data-testid="stAlertContainer"] { background: #DFEBFC !important; }
.stApp [data-testid="stAlertContainer"] :is(p, strong) { color: #17427F !important; }
[data-testid="stTooltipIcon"] svg { stroke: var(--muted) !important; }
[data-baseweb="popover"] > div, [data-baseweb="popover"] ul,
[data-testid="stTooltipContent"] { background: var(--card) !important; color: var(--text) !important; border-color: var(--line) !important; }
[data-baseweb="popover"], [data-baseweb="popover"] div { box-shadow: none !important; }
[data-baseweb="popover"] ul { box-shadow: 0 8px 28px rgba(22, 29, 48, 0.18) !important; }
[data-baseweb="popover"] :is(li, li *, p) { color: var(--text) !important; }
[data-baseweb="popover"] li { background: transparent !important; }
[data-baseweb="popover"] li:is(:hover, [aria-selected="true"]) { background: var(--field) !important; }
"""


def theme_css(choice):
    """Return the CSS for System, Light or Dark. System asks the visitor's device."""
    light = LIGHT_COLORS + LIGHT_STREAMLIT
    if choice == "Light":
        return DARK_COLORS + light
    if choice == "Dark":
        return DARK_COLORS
    return DARK_COLORS + "@media (prefers-color-scheme: light) {" + light + "}"


def current_theme():
    """Return the visitor's choice. It starts as System on every visit."""
    return st.session_state.get("theme", "System")


def choose(theme):
    st.session_state["theme"] = theme


def show_theme_button():
    """Show the moon button in the corner.

    Python can't see the device's setting, so we make a button for each direction
    and the CSS above shows the one that fits the colors on screen.
    """
    moon = ":material/dark_mode:"
    with st.container(key="theme-button"):
        st.button("Switch to light mode", icon=moon, key="to-light", on_click=choose, args=["Light"])
        st.button("Switch to dark mode", icon=moon, key="to-dark", on_click=choose, args=["Dark"])
