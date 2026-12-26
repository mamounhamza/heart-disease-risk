"""Draw the floating model patient. The character is our own design."""

from base64 import b64encode

GREY_HAIR_AGE = 60

LONG_HAIR_BACK = "M50 92 Q42 26 110 26 Q178 26 170 92 L176 140 Q162 154 150 142 L70 142 Q58 154 44 140 Z"
LONG_HAIR_FRONT = "M55 86 Q54 34 110 32 Q166 34 165 86 Q154 62 122 54 Q98 76 55 86 Z"
SHORT_HAIR_FRONT = "M53 86 Q46 30 104 28 Q118 20 134 32 Q172 40 167 86 Q160 64 144 58 Q112 68 78 56 Q60 64 53 86 Z"


def draw_patient(sex, age):
    """Return the patient as SVG, with hair that depends on sex and age."""
    hair = "#B9BEC9" if age is not None and age >= GREY_HAIR_AGE else "#4A2F27"
    back = f'<path d="{LONG_HAIR_BACK}" fill="{hair}"/>' if sex == "Female" else ""
    front = LONG_HAIR_FRONT if sex == "Female" else SHORT_HAIR_FRONT
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 246">
  <style>
    .eye {{ animation: blink 4.5s infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes blink {{ 0%, 94%, 100% {{ transform: scaleY(1); }} 97% {{ transform: scaleY(0.1); }} }}
    @media (prefers-reduced-motion: reduce) {{ .eye {{ animation: none; }} }}
  </style>
  {back}
  <ellipse cx="92" cy="231" rx="17" ry="10" fill="#E8ECF5"/>
  <ellipse cx="128" cy="231" rx="17" ry="10" fill="#E8ECF5"/>
  <path d="M82 160 Q56 168 48 188 M138 160 Q164 168 172 188" fill="none" stroke="#38BFA9" stroke-width="18" stroke-linecap="round"/>
  <circle cx="46" cy="194" r="12" fill="#D9A07A"/><circle cx="174" cy="194" r="12" fill="#D9A07A"/>
  <path d="M78 150 Q110 134 142 150 L158 214 Q110 232 62 214 Z" fill="#2BB39E"/>
  <path d="M94 143 L110 162 L126 143" fill="none" stroke="#E8ECF5" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M130 188 c-7 -6 -11 -9 -11 -14 c0 -6 8 -8 11 -2 c3 -6 11 -4 11 2 c0 5 -4 8 -11 14 Z" fill="#F0475B"/>
  <ellipse cx="54" cy="96" rx="9" ry="12" fill="#D9A07A"/><ellipse cx="166" cy="96" rx="9" ry="12" fill="#D9A07A"/>
  <ellipse cx="110" cy="92" rx="56" ry="54" fill="#E6B08A"/>
  <path d="{front}" fill="{hair}"/>
  <path d="M82 80 Q91 74 100 79 M120 79 Q129 74 138 80" fill="none" stroke="{hair}" stroke-width="5" stroke-linecap="round"/>
  <ellipse class="eye" cx="92" cy="97" rx="5.5" ry="8.5" fill="#231A18"/>
  <ellipse class="eye" cx="128" cy="97" rx="5.5" ry="8.5" fill="#231A18"/>
  <path d="M106 108 Q110 112 114 108" fill="none" stroke="#B9805C" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M95 121 Q110 133 125 121" fill="none" stroke="#7A3B33" stroke-width="4.5" stroke-linecap="round"/>
</svg>"""


def patient_figure(sex, age, changes):
    """Return the floating patient. It jumps once each time `changes` goes up."""
    image = b64encode(draw_patient(sex, age).encode()).decode()
    jump = f' class="jump" data-change="{changes}"' if changes else ""
    return (
        '<div class="patient"><div class="float">'
        f'<div{jump}><img src="data:image/svg+xml;base64,{image}" '
        f'alt="A cartoon model patient, {sex.lower()}"></div></div><div class="shadow"></div></div>'
    )
