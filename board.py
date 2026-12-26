"""Draw the operating table: a robot (the model) with a slot per hospital."""

from base64 import b64encode

# Game rule: buzz when more than 1 in 3 sick, or 1 in 3 healthy, are wrong.
BUZZ_BELOW = 2 / 3

PAGE_STYLE = """
<style>
.board { width: 100%; max-width: 560px; display: block; margin: 0 auto; }
.patients { display: flex; flex-wrap: wrap; gap: 3px; margin: 4px 0 16px; }
.patients span { width: 19px; height: 19px; border-radius: 50%; color: #fff;
  font: bold 12px/19px sans-serif; text-align: center; cursor: default; }
.patients .right { background: #1F6FC4; }
.patients .wrong { background: #D03B3B; border-radius: 4px; }
.push { display: grid; grid-template-columns: minmax(120px, 38%) 1fr 1fr; align-items: center;
  font-size: 15px; line-height: 1.25; margin: 7px 0; }
.push .left { display: flex; justify-content: flex-end; border-right: 2px solid #8A7F70; }
.push i { display: block; height: 14px; }
.push .down { background: #008A78; border-radius: 4px 0 0 4px; }
.push .up { background: #B45309; border-radius: 0 4px 4px 0; }
.push .key { font-size: 13px; font-weight: 700; padding: 0 6px; }
</style>
"""

BOARD_STYLE = """
<style>
text { font-family: "Trebuchet MS", "Avenir Next", sans-serif; fill: #2B2320; }
.buzzing { animation: buzz 0.12s linear 5; }
.glow { animation: glow 0.9s ease-in-out infinite alternate; }
@keyframes buzz { 25% { transform: translateX(-3px); } 75% { transform: translateX(3px); } }
@keyframes glow { from { opacity: 0.35; } to { opacity: 0.9; } }
@media (prefers-reduced-motion: reduce) { .buzzing, .glow { animation: none; } }
</style>
"""

MOUTHS = {
    "happy": "M250 136 Q280 160 310 136",
    "worried": "M250 146 Q280 126 310 146",
    "neutral": "M254 141 L306 141",
}


def draw_robot(chest, mood, description):
    """Return the robot as an image tag, with `chest` drawn on its body.

    Streamlit strips raw SVG from pages, so the drawing is embedded as an image.
    """
    worried = mood == "worried"
    bulb = "#E53935" if worried else "#E9DCC0"
    glow = '<circle class="glow" cx="280" cy="34" r="27" fill="#FF8A80"/>' if worried else ""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 520">
  {BOARD_STYLE}
  <rect x="6" y="6" width="548" height="508" rx="34" fill="#F7C843" stroke="#C62828" stroke-width="10"/>
  <rect x="62" y="222" width="38" height="190" rx="19" fill="#B9C6CF" stroke="#5F6C76" stroke-width="4"/>
  <rect x="460" y="222" width="38" height="190" rx="19" fill="#B9C6CF" stroke="#5F6C76" stroke-width="4"/>
  <rect x="94" y="186" width="372" height="304" rx="40" fill="#D5DEE4" stroke="#5F6C76" stroke-width="5"/>
  <rect x="256" y="164" width="48" height="26" fill="#94A3AD"/>
  <line x1="280" y1="46" x2="280" y2="68" stroke="#5F6C76" stroke-width="6"/>
  {glow}
  <circle cx="280" cy="34" r="15" fill="{bulb}" stroke="#5F6C76" stroke-width="4"/>
  <rect x="198" y="64" width="164" height="104" rx="28" fill="#D5DEE4" stroke="#5F6C76" stroke-width="5"/>
  <circle cx="246" cy="106" r="13" fill="#FFFDF5" stroke="#5F6C76" stroke-width="4"/>
  <circle cx="314" cy="106" r="13" fill="#FFFDF5" stroke="#5F6C76" stroke-width="4"/>
  <circle cx="246" cy="106" r="5" fill="#2B2320"/><circle cx="314" cy="106" r="5" fill="#2B2320"/>
  <path d="{MOUTHS[mood]}" fill="none" stroke="#2B2320" stroke-width="5" stroke-linecap="round"/>
  {chest}
</svg>"""
    data = b64encode(svg.encode()).decode()
    return (
        f'<img class="board" src="data:image/svg+xml;base64,{data}" '
        f'alt="{description}">'
    )


SLOT_CORNERS = [(120, 208), (290, 208), (120, 346), (290, 346)]


def buzzes(caught, cleared):
    return caught < BUZZ_BELOW or cleared < BUZZ_BELOW


def draw_slot(corner, hospital, caught, cleared):
    x, y = corner
    buzz = buzzes(caught, cleared)
    rim, fill = ("#D03B3B", "#FFD9D3") if buzz else ("#8A949E", "#FFFDF5")
    status = "⚡ BZZT!" if buzz else "✓ Steady"
    return f"""
    <g class="{'buzzing' if buzz else ''}">
      <rect x="{x}" y="{y}" width="150" height="126" rx="20" fill="{fill}"
            stroke="{rim}" stroke-width="7"/>
      <text x="{x + 75}" y="{y + 29}" text-anchor="middle" font-size="18"
            font-weight="700">{hospital}</text>
      <text x="{x + 75}" y="{y + 56}" text-anchor="middle" font-size="18"
            font-weight="700">{status}</text>
      <text x="{x + 75}" y="{y + 83}" text-anchor="middle" font-size="16"
            >Caught {caught:.0%}</text>
      <text x="{x + 75}" y="{y + 107}" text-anchor="middle" font-size="16"
            >Cleared {cleared:.0%}</text>
    </g>"""


def draw_board(scores):
    """Return the board as an image tag. `scores` has one row per hospital."""
    slots, buzzing = "", 0
    for corner, (hospital, row) in zip(SLOT_CORNERS, scores.iterrows()):
        slots += draw_slot(corner, hospital, row["caught"], row["cleared"])
        buzzing += buzzes(row["caught"], row["cleared"])

    summary = "; ".join(
        f"{hospital}: {'buzzing' if buzzes(row['caught'], row['cleared']) else 'steady'}"
        for hospital, row in scores.iterrows()
    )
    mood = "worried" if buzzing else "happy"
    return draw_robot(slots, mood, f"Robot on an operating table. {summary}.")


def draw_patients(risks, sick, line):
    """Return one icon per patient, highest estimate first."""
    icons = ""
    for risk in sorted(risks, reverse=True):
        right = (risk >= line) == sick
        css, mark, word = ("right", "✓", "right") if right else ("wrong", "✕", "wrong")
        icons += f'<span class="{css}" title="Model\'s estimate: {risk:.0%} ({word})">{mark}</span>'
    return f'<div class="patients">{icons}</div>'
