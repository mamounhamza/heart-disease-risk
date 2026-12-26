"""Draw the floating model patient. The character is our own design."""

from base64 import b64encode

GREY_HAIR_AGE = 60

LONG_HAIR_BACK = "M50 92 Q42 26 110 26 Q178 26 170 92 L176 140 Q162 154 150 142 L70 142 Q58 154 44 140 Z"
LONG_HAIR_FRONT = "M55 86 Q54 34 110 32 Q166 34 165 86 Q154 62 122 54 Q98 76 55 86 Z"
SHORT_HAIR_FRONT = "M53 86 Q46 30 104 28 Q118 20 134 32 Q172 40 167 86 Q160 64 144 58 Q112 68 78 56 Q60 64 53 86 Z"


def mouth(x, y, width, mood, color, thickness):
    """Draw a mouth: mood 1 is a smile, 0 is flat and -1 is a small frown."""
    # Frowns are half as deep as smiles, to keep the patient worried rather than upset.
    bend = width * (0.75 if mood > 0 else 0.4) * mood
    ends = y - bend / 4
    return (
        f'<path d="M{x - width / 2:.1f} {ends:.1f} Q{x} {ends + bend:.1f} {x + width / 2:.1f} {ends:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{thickness}" stroke-linecap="round"/>'
    )


def draw_heart(mood):
    """Draw the patient's companion: a small winged heart with a face."""
    wing = "M0 0 C-10 -20 -34 -24 -36 -10 C-37 -2 -30 2 -25 2 C-28 9 -18 14 -12 10 C-8 9 -3 6 0 0 Z"
    return f"""
  <g transform="translate(241 78)"><g class="hover">
    <g transform="translate(-24 0)"><path class="wing" d="{wing}" fill="#DCE6FF" stroke="#9DB2E3" stroke-width="1.5"/></g>
    <g transform="translate(24 0) scale(-1 1)"><path class="wing" d="{wing}" fill="#DCE6FF" stroke="#9DB2E3" stroke-width="1.5"/></g>
    <g class="heart">
      <path d="M0 32 C-24 14 -33 3 -33 -10 C-33 -29 -9 -33 0 -17 C9 -33 33 -29 33 -10 C33 3 24 14 0 32 Z" fill="#F0475B"/>
      <path d="M-24 -11 Q-22 -19 -15 -20" fill="none" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="4" stroke-linecap="round"/>
      <circle cx="-10" cy="-5" r="3.4" fill="#3A0A12"/><circle cx="10" cy="-5" r="3.4" fill="#3A0A12"/>
      {mouth(0, 8, 17, mood, "#3A0A12", 3.4)}
    </g>
  </g></g>"""


def draw_patient(sex, age, mood):
    """Return the patient as SVG. Hair depends on sex and age, and faces on mood."""
    hair = "#B9BEC9" if age is not None and age >= GREY_HAIR_AGE else "#4A2F27"
    back = f'<path d="{LONG_HAIR_BACK}" fill="{hair}"/>' if sex == "Female" else ""
    front = LONG_HAIR_FRONT if sex == "Female" else SHORT_HAIR_FRONT
    worry = 5 * max(0, -mood)  # Worried eyebrows rise in the middle.
    # The view is wide enough for the heart, with the patient in the middle.
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-95 0 410 246">
  <style>
    .eye, .heart {{ transform-box: fill-box; transform-origin: center; }}
    .wing {{ transform-box: fill-box; transform-origin: 100% 60%; animation: flap 0.5s ease-in-out infinite alternate; }}
    .hover {{ animation: hover 2.6s ease-in-out infinite; }}
    .eye {{ animation: blink 4.5s infinite; }}
    .heart {{ animation: beat 1.2s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 94%, 100% {{ transform: scaleY(1); }} 97% {{ transform: scaleY(0.1); }} }}
    @keyframes beat {{ 0%, 40%, 100% {{ transform: scale(1); }} 12%, 30% {{ transform: scale(1.1); }} 21% {{ transform: scale(1.02); }} }}
    @keyframes flap {{ from {{ transform: rotate(-10deg); }} to {{ transform: rotate(16deg); }} }}
    @keyframes hover {{ 0%, 100% {{ transform: translate(0, 7px) rotate(-3deg); }} 50% {{ transform: translate(4px, -9px) rotate(4deg); }} }}
    @media (prefers-reduced-motion: reduce) {{ .eye, .heart, .wing, .hover {{ animation: none; }} }}
  </style>
  {back}
  <ellipse cx="92" cy="231" rx="17" ry="10" fill="#E8ECF5" stroke="#A9B4CC" stroke-width="1.5"/>
  <ellipse cx="128" cy="231" rx="17" ry="10" fill="#E8ECF5" stroke="#A9B4CC" stroke-width="1.5"/>
  <path d="M82 160 Q56 168 48 188 M138 160 Q164 168 172 188" fill="none" stroke="#38BFA9" stroke-width="18" stroke-linecap="round"/>
  <circle cx="46" cy="194" r="12" fill="#D9A07A"/><circle cx="174" cy="194" r="12" fill="#D9A07A"/>
  <path d="M78 150 Q110 134 142 150 L158 214 Q110 232 62 214 Z" fill="#2BB39E"/>
  <path d="M94 143 L110 162 L126 143" fill="none" stroke="#E8ECF5" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  {draw_heart(mood)}
  <ellipse cx="54" cy="96" rx="9" ry="12" fill="#D9A07A"/><ellipse cx="166" cy="96" rx="9" ry="12" fill="#D9A07A"/>
  <ellipse cx="110" cy="92" rx="56" ry="54" fill="#E6B08A"/>
  <path d="{front}" fill="{hair}"/>
  <path d="M82 {80 + worry / 2:.1f} Q91 {74 + worry / 4:.1f} 100 {79 - worry:.1f} M120 {79 - worry:.1f} Q129 {74 + worry / 4:.1f} 138 {80 + worry / 2:.1f}" fill="none" stroke="{hair}" stroke-width="5" stroke-linecap="round"/>
  <ellipse class="eye" cx="92" cy="97" rx="5.5" ry="8.5" fill="#231A18"/>
  <ellipse class="eye" cx="128" cy="97" rx="5.5" ry="8.5" fill="#231A18"/>
  <path d="M106 108 Q110 112 114 108" fill="none" stroke="#B9805C" stroke-width="3.5" stroke-linecap="round"/>
  {mouth(110, 125, 32, mood, "#7A3B33", 4.5)}
</svg>"""


def describe(mood):
    """Put the mood into words, for people using a screen reader."""
    if mood > 0.2:
        return "smiling"
    return "worried" if mood < -0.2 else "neutral"


def patient_figure(sex, age, risk, changes):
    """Return the floating patient, happier at lower risk. It jumps when `changes` goes up.

    A risk of None means there's no up-to-date prediction, so the faces are neutral.
    """
    mood = 0 if risk is None else 1 - 2 * risk
    image = b64encode(draw_patient(sex, age, mood).encode()).decode()
    jump = f' class="jump" data-change="{changes}"' if changes else ""
    return (
        '<div class="patient"><div class="float">'
        f'<div{jump}><img src="data:image/svg+xml;base64,{image}" '
        f'alt="A {describe(mood)} cartoon {sex.lower()} patient, with a {describe(mood)} heart '
        'floating beside them"></div></div><div class="shadow"></div></div>'
    )
