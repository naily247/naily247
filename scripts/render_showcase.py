from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET

from render_dashboard import font_css

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
W = 1200

CSS = font_css(OUT / "fonts")

MOTION = """
@media (prefers-reduced-motion: no-preference) {
  .trace {
    animation: drift 8s linear infinite;
  }

  .beacon {
    animation: breathe 4s ease-in-out infinite;
  }
}

@keyframes drift {
  to { stroke-dashoffset: -100; }
}

@keyframes breathe {
  50% { opacity: .35; }
}
"""


def label(
    x,
    y,
    value,
    size=22,
    fill="#F0E9E4",
    display=False,
):
    family = "DashTitle" if display else "DashBody"

    return (
        f'<text x="{x}" y="{y}" font-size="{size}" '
        f'fill="{fill}" '
        f'font-family="{family},Arial,sans-serif">'
        f'{escape(value)}</text>'
    )


def card(
    filename,
    name,
    category,
    lines,
    stack,
    accent,
    glow,
    artwork,
    height,
):
    bottom = height - 31
    art_y = (height - 216) / 2

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 {W} {height}"
     role="img"
     aria-labelledby="title desc">

<title id="title">{escape(name)}</title>

<desc id="desc">
{escape(' '.join(lines) + ' Stack: ' + stack)}
</desc>

<metadata>
Gloock and Manrope: SIL Open Font License 1.1.
</metadata>

<defs>

    <linearGradient id="surface" x2="1" y2="1">
        <stop stop-color="#101018"/>
        <stop offset="1" stop-color="#0B0D13"/>
    </linearGradient>

    <radialGradient id="halo">
        <stop stop-color="{glow}" stop-opacity=".28"/>
        <stop offset="1"
              stop-color="{glow}"
              stop-opacity="0"/>
    </radialGradient>

    <clipPath id="frame">
        <rect width="{W}" height="{height}" rx="18"/>
    </clipPath>

</defs>

<style>
{CSS}
{MOTION}
</style>

<g clip-path="url(#frame)">

    <rect width="{W}"
          height="{height}"
          fill="url(#surface)"/>

    <circle cx="991"
            cy="{height / 2}"
            r="260"
            fill="url(#halo)"/>

</g>

<rect x=".5"
      y=".5"
      width="{W - 1}"
      height="{height - 1}"
      rx="17.5"
      fill="none"
      stroke="#393347"/>

<path d="M45 30H110"
      stroke="{accent}"
      stroke-width="2"/>

{label(45, 55, category, 15, accent)}

{label(43, 115, name, 51, display=True)}

{label(45, 153, lines[0], 21, "#D1C9DA")}
{label(45, 181, lines[1], 21, "#D1C9DA")}

<path d="M45 {bottom - 27}H707"
      stroke="#393347"/>

{label(45, bottom, stack, 17, accent)}

<path d="M745 31V{height - 31}"
      stroke="#393347"/>

<g transform="translate(793 {art_y})">

{artwork}

</g>

<path d="M1128 37H1155V64 M1155 37L1131 61"
      stroke="{accent}"
      stroke-width="2"
      fill="none"
      stroke-linecap="round"
      stroke-linejoin="round"/>

</svg>
""".strip()

    ET.fromstring(svg)

    (OUT / filename).write_text(
        svg,
        encoding="utf-8",
    )


# HALF LIGHT HOTEL
# Crescent and coastal horizon.

HOTEL = """
<g fill="none">

    <circle cx="168"
            cy="94"
            r="79"
            stroke="#C8C6A3"
            stroke-opacity=".24"/>

    <path d="M181 25A69 69 0 1 0 227 143
             A61 61 0 0 1 181 25Z"
          fill="#C4D6C1"
          fill-opacity=".86"/>

    <path d="M44 153H305"
          stroke="#AECDBE"
          stroke-width="1.5"/>

    <path d="M60 168Q100 160 140 168T220 168T290 168
             M43 184Q91 176 139 184T235 184T307 184
             M80 200Q124 192 168 200T256 200"
          stroke="#77A99F"
          stroke-opacity=".65"/>

    <path class="trace"
          d="M49 145H299"
          stroke="#E4C39A"
          stroke-dasharray="4 21"
          stroke-opacity=".8"/>

    <circle class="beacon"
            cx="251"
            cy="78"
            r="4"
            fill="#E4C39A"/>

</g>
"""


# EVENTURE
# Connected event planning network.

EVENT = """
<g fill="none"
   stroke-linecap="round"
   stroke-linejoin="round">

    <circle cx="170"
            cy="108"
            r="86"
            stroke="#8591CE"
            stroke-opacity=".25"
            stroke-dasharray="3 8"/>

    <path d="M170 108L69 59M170 108L272 59
             M170 108L69 158M170 108L272 158"
          stroke="#8C89C9"
          stroke-width="1.5"/>

    <path class="trace"
          d="M69 59L170 108L272 158
             M272 59L170 108L69 158"
          stroke="#D3B8F0"
          stroke-width="2"
          stroke-dasharray="5 22"/>

    <rect x="127"
          y="75"
          width="86"
          height="66"
          rx="13"
          fill="#28243C"
          stroke="#C2A9E7"
          stroke-width="1.5"/>

    <path d="M127 94H213M149 69V84M191 69V84"
          stroke="#C2A9E7"
          stroke-width="2"/>

    <path d="M150 112L164 125L190 104"
          stroke="#B9DFD7"
          stroke-width="3"/>

    <g fill="#161A2A"
       stroke="#9EA8E1"
       stroke-width="1.6">

        <circle cx="69" cy="59" r="20"/>
        <circle cx="272" cy="59" r="20"/>
        <circle cx="69" cy="158" r="20"/>
        <circle cx="272" cy="158" r="20"/>

    </g>

    <g stroke="#B6BAE4" stroke-width="1.8">

        <path d="M61 59H77M69 51V67M264 59H280"/>

        <path d="M61 158L67 164L77 152
                 M264 158L270 164L280 152"/>

    </g>

</g>
"""


# NAILY PORTFOLIO
# Layered creative interface composition.

PORTFOLIO = """
<g fill="none" stroke-linejoin="round">

    <path d="M62 77L181 24L296 76L178 129Z"
          fill="#3C293E"
          fill-opacity=".65"
          stroke="#D2A4BD"/>

    <path d="M62 116L178 168L296 115
             M62 155L178 207L296 154"
          stroke="#A28AC8"
          stroke-opacity=".8"/>

    <path d="M62 77V116M296 76V115
             M62 116V155M296 115V154"
          stroke="#A28AC8"
          stroke-opacity=".35"/>

    <path d="M93 78L181 39L266 77L178 115Z"
          stroke="#E0B6CE"
          stroke-opacity=".4"/>

    <path class="trace"
          d="M62 155L178 207L296 154"
          stroke="#E0B6CE"
          stroke-width="2"
          stroke-dasharray="5 20"/>

    <path d="M155 58L138 98M153 64L177 75L195 68
             M195 50L184 91L211 104"
          stroke="#F0E9E4"
          stroke-width="2.2"
          stroke-linecap="round"/>

    <circle class="beacon"
            cx="296"
            cy="154"
            r="4"
            fill="#E0B6CE"/>

</g>
"""


if __name__ == "__main__":

    card(
        "project-half-light.svg",
        "Half Light Hotel",
        "FULL-STACK HOTEL PLATFORM",
        [
            "Guest-facing experiences and hotel operations.",
            "Rooms, dining, reservations and events.",
        ],
        "React · Node.js · Express · MongoDB",
        "#B1D1C1",
        "#386F61",
        HOTEL,
        286,
    )

    card(
        "project-eventure.svg",
        "Eventure",
        "EVENT PLANNING PLATFORM",
        [
            "Connecting customers and vendors through",
            "event planning, quotes and bookings.",
        ],
        "React · Node.js · Prisma · PostgreSQL",
        "#B9B8EA",
        "#49477F",
        EVENT,
        266,
    )

    card(
        "project-portfolio.svg",
        "Naily Portfolio",
        "CREATIVE FRONTEND DEVELOPMENT",
        [
            "An evolving personal portfolio exploring",
            "editorial design and scroll-driven interfaces.",
        ],
        "Next.js · Tailwind CSS · Motion",
        "#D8A8C3",
        "#723A56",
        PORTFOLIO,
        266,
    )

    print("Created and validated three project cards.")