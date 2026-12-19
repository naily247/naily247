from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET
import json

from render_dashboard import font_css
from render_showcase import HOTEL, EVENT, PORTFOLIO


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

BRANDS = json.loads(
    (ASSETS / "icons" / "technology.json").read_text()
)["icons"]

FONTS = font_css(ASSETS / "fonts")


# ============================================================
# VISUAL SYSTEM
# ============================================================

INK = "#F0E9E4"
MUTED = "#BDB5CA"
LINE = "#373243"

TEAL = "#A5D0C7"
VIOLET = "#C1A9E8"
BLUE = "#ACB8ED"
ROSE = "#D9A7BE"
GOLD = "#E8CFAF"


MOTION = """
@media (prefers-reduced-motion: no-preference) {

    .enter {
        animation: enter .65s
            cubic-bezier(.2,.8,.2,1) both;
    }

    .trace {
        animation: flow 10s linear infinite;
    }

    .beacon {
        animation: pulse 3.8s
            ease-in-out infinite;
    }
}

@keyframes enter {
    from {
        opacity: 0;
        transform: translateY(7px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes flow {
    to {
        stroke-dashoffset: -100;
    }
}

@keyframes pulse {
    50% {
        opacity: .35;
    }
}
"""


# Neutral symbols for concepts without brand logos.

SYMBOLS = {
    "motion": "M2 15Q7 3 12 12T22 9",

    "rest": (
        "M5 5H19V19H5Z"
        "M1 12H5M19 12H23"
    ),

    "sql": (
        "M4 6C4 1 20 1 20 6S4 11 4 6Z"
        "M4 6V18C4 23 20 23 20 18V6"
        "M4 12C4 17 20 17 20 12"
    ),

    "testing": (
        "M4 4H20V20H4Z"
        "M7 12L11 16L17 8"
    ),

    "linkedin": (
        "M3 8H21V20H3Z"
        "M9 8V4H15V8"
        "M3 13H21"
    ),

    "portfolio": (
        "M2 7L12 2L22 7L12 12Z"
        "M2 12L12 17L22 12"
        "M2 17L12 22L22 17"
    ),
}


# ============================================================
# SHARED SVG HELPERS
# ============================================================

def txt(
    x,
    y,
    value,
    size=20,
    color=INK,
    display=False,
    anchor="start",
):
    font = "DashTitle" if display else "DashBody"

    return (
        f'<text x="{x}" y="{y}" '
        f'font-family="{font},Arial,sans-serif" '
        f'font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}">'
        f'{escape(value)}</text>'
    )


def lum(hex_color):
    values = [
        int(hex_color[i:i + 2], 16) / 255
        for i in (0, 2, 4)
    ]

    values = [
        k / 12.92
        if k <= .04045
        else ((k + .055) / 1.055) ** 2.4
        for k in values
    ]

    return sum(
        a * b
        for a, b in zip(
            values,
            (.2126, .7152, .0722)
        )
    )


def icon(slug, x, y, size, accent):
    transform = (
        f"translate({x} {y}) "
        f"scale({size / 24:.5f})"
    )

    if slug in BRANDS:
        item = BRANDS[slug]
        color = item["hex"]

        contrast = (
            (lum(color) + .05)
            / (lum("15141D") + .05)
        )

        # Dark logos receive a light monochrome
        # treatment to remain visible.

        if contrast < 3.5:
            color = "F0E9E4"

        return (
            f'<g transform="{transform}">'
            f'<path '
            f'd="{escape(item["path"], quote=True)}" '
            f'fill="#{color}"/>'
            f'</g>'
        )

    path = SYMBOLS[slug]

    return (
        f'<g transform="{transform}">'
        f'<path d="{path}" '
        f'fill="none" stroke="{accent}" '
        f'stroke-width="1.6" '
        f'stroke-linecap="round" '
        f'stroke-linejoin="round"/>'
        f'</g>'
    )


def start(w, h, title, desc, glow, gx):
    return [f"""
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 {w} {h}"
     role="img"
     aria-labelledby="t d">

<title id="t">{escape(title)}</title>
<desc id="d">{escape(desc)}</desc>

<metadata>
Typography: Gloock and Manrope.
Brand icons: Simple Icons.
Source metadata: assets/icons/technology.json.
</metadata>

<defs>

    <radialGradient id="halo">
        <stop stop-color="{glow}"
              stop-opacity=".27"/>
        <stop offset="1"
              stop-color="{glow}"
              stop-opacity="0"/>
    </radialGradient>

    <clipPath id="frame">
        <rect width="{w}" height="{h}" rx="18"/>
    </clipPath>

</defs>

<style>
{FONTS}
{MOTION}
</style>

<g clip-path="url(#frame)">

    <rect width="{w}"
          height="{h}"
          fill="#0E0E16"/>

    <circle cx="{gx}"
            cy="{h * .48}"
            r="{max(w * .36, h * .8)}"
            fill="url(#halo)"/>

</g>

<rect x=".5"
      y=".5"
      width="{w - 1}"
      height="{h - 1}"
      rx="17.5"
      fill="none"
      stroke="{LINE}"/>
"""]


def finish(parts, filename):
    svg = "\n".join(parts + ["</svg>"])

    ET.fromstring(svg)

    (ASSETS / filename).write_text(
        svg,
        encoding="utf-8",
    )


# ============================================================
# ENGINEERING TOOLKIT
# ============================================================

GROUPS = [
    (
        "Interfaces",
        "Creative frontend development",
        VIOLET,
        [
            ("react", "React"),
            ("nextdotjs", "Next.js"),
            ("javascript", "JavaScript"),
            ("typescript", "TypeScript"),
            ("tailwindcss", "Tailwind CSS"),
            ("motion", "Motion"),
        ],
    ),

    (
        "Applications",
        "Backend and API development",
        TEAL,
        [
            ("nodedotjs", "Node.js"),
            ("express", "Express"),
            ("python", "Python"),
            ("prisma", "Prisma"),
            ("rest", "REST APIs"),
        ],
    ),

    (
        "Data systems",
        "Relational and document data",
        BLUE,
        [
            ("postgresql", "PostgreSQL"),
            ("mongodb", "MongoDB"),
            ("sql", "SQL"),
        ],
    ),

    (
        "Engineering practice",
        "Design, tooling and delivery",
        ROSE,
        [
            ("git", "Git"),
            ("github", "GitHub"),
            ("docker", "Docker"),
            ("figma", "Figma"),
            ("testing", "Testing"),
        ],
    ),
]


def toolkit():

    s = start(
        1200,
        474,
        "Engineering toolkit",
        "Technology logos grouped into "
        "interfaces, applications, data systems "
        "and engineering practice.",
        "#46315E",
        1100,
    )

    for i, (title, detail, accent, items) in enumerate(GROUPS):

        y = 14 + i * 112

        s.append(
            f'<g class="enter" '
            f'style="animation-delay:{i * .13:.2f}s">'
        )

        s.append(f"""
        <rect x="16"
              y="{y}"
              width="1168"
              height="108"
              rx="13"
              fill="#FFFFFF"
              fill-opacity=".022"
              stroke="{accent}"
              stroke-opacity=".19"/>

        <rect x="16"
              y="{y + 18}"
              width="3"
              height="72"
              rx="1.5"
              fill="{accent}"/>
        """)

        s.append(
            txt(
                40, y + 45,
                title, 27,
                display=True
            )
        )

        s.append(
            txt(
                40, y + 72,
                detail, 14, accent
            )
        )

        s.append(f"""
        <path d="M314 {y + 17}V{y + 91}"
              stroke="{LINE}"/>

        <path d="M342 {y + 45}H1158"
              stroke="{accent}"
              stroke-opacity=".24"/>

        <path class="trace"
              d="M342 {y + 45}H1158"
              stroke="{accent}"
              stroke-opacity=".65"
              stroke-dasharray="3 38"/>
        """)

        for j, (slug, name) in enumerate(items):

            cx = (
                330
                + (j + .5) * 830 / len(items)
            )

            delay = .12 + i * .13 + j * .07

            s.append(
                f'<g class="enter" '
                f'style="animation-delay:{delay:.2f}s">'
            )

            s.append(f"""
            <circle cx="{cx}"
                    cy="{y + 45}"
                    r="27"
                    fill="#14131D"
                    stroke="{accent}"
                    stroke-opacity=".45"/>
            """)

            s.append(
                icon(
                    slug,
                    cx - 17,
                    y + 28,
                    34,
                    accent
                )
            )

            s.append(
                txt(
                    cx,
                    y + 93,
                    name,
                    15,
                    INK,
                    anchor="middle"
                )
            )

            s.append("</g>")

        s.append("</g>")

    finish(s, "toolkit.svg")


# ============================================================
# UPGRADED PROJECT CARDS
# ============================================================

def project(
    filename,
    title,
    category,
    lines,
    stack,
    accent,
    glow,
    art,
    reverse=False,
):

    text_x = 440 if reverse else 45
    art_x = 51 if reverse else 805
    split = 399 if reverse else 755

    s = start(
        1200,
        266,
        title,
        " ".join(lines),
        glow,
        art_x + 160,
    )

    s.append(
        f'<path d="M{split} 25V241" '
        f'stroke="{LINE}"/>'
    )

    s.append(
        '<g class="enter" '
        'style="animation-delay:.10s">'
    )

    s.append(
        txt(text_x, 41, category, 15, accent)
    )

    s.append(
        txt(
            text_x - 2,
            98,
            title,
            49,
            display=True
        )
    )

    s.append(
        txt(text_x, 137, lines[0], 21, MUTED)
    )

    s.append(
        txt(text_x, 165, lines[1], 21, MUTED)
    )

    line_end = 1150 if reverse else 711

    s.append(
        f'<path d="M{text_x} 190H{line_end}" '
        f'stroke="{LINE}"/>'
    )

    x = text_x

    for j, (slug, name) in enumerate(stack):

        s.append(
            f'<g class="enter" '
            f'style="animation-delay:'
            f'{.28 + j * .10:.2f}s">'
        )

        s.append(icon(slug, x, 210, 23, accent))

        s.append(txt(x + 31, 227, name, 16))

        s.append("</g>")

        x += 43 + len(name) * 9

    s.append("</g>")

    s.append(
        f'<g transform="translate({art_x} 25)">'
        f'{art}</g>'
    )

    s.append(f"""
    <path d="M1129 28H1152V51M1152 28L1131 49"
          fill="none"
          stroke="{accent}"
          stroke-width="2"
          stroke-linecap="round"/>
    """)

    finish(s, filename)


# ============================================================
# RESEARCH & CONTINUOUS LEARNING
# ============================================================

def learning():

    s = start(
        1200,
        196,
        "Beyond the code",
        "Research interests and ongoing learning.",
        "#682E49",
        1020,
    )

    s.append(
        f'<path d="M600 28V168" stroke="{LINE}"/>'
    )

    sections = [
        (
            44,
            "Research interests",
            VIOLET,
            [
                "AI-assisted learning and education",
                "Human-centred software engineering",
            ],
        ),
        (
            644,
            "Continuous learning",
            TEAL,
            [
                "AI/ML foundations, MongoDB",
                "Cybersecurity fundamentals",
            ],
        ),
    ]

    for i, (x, title, accent, lines) in enumerate(sections):

        s.append(
            f'<g class="enter" '
            f'style="animation-delay:{i * .18:.2f}s">'
        )

        s.append(
            txt(x, 62, title, 34, display=True)
        )

        s.append(
            f'<path d="M{x} 80H{x + 82}" '
            f'stroke="{accent}" stroke-width="2"/>'
        )

        for j, line in enumerate(lines):

            y = 113 + j * 30

            s.append(
                f'<circle cx="{x + 4}" '
                f'cy="{y - 5}" '
                f'r="3" fill="{accent}"/>'
            )

            s.append(
                txt(x + 17, y, line, 19, MUTED)
            )

        s.append("</g>")

    finish(s, "beyond-code.svg")


# ============================================================
# CONTACT CARDS
# ============================================================

def contact(
    filename,
    title,
    subtitle,
    slug,
    accent,
    glow,
):

    s = start(
        384,
        96,
        title,
        subtitle,
        glow,
        60,
    )

    s.append(f"""
    <rect x="17"
          y="18"
          width="60"
          height="60"
          rx="14"
          fill="{accent}"
          fill-opacity=".08"
          stroke="{accent}"
          stroke-opacity=".32"/>
    """)

    s.append(icon(slug, 32, 33, 30, accent))

    s.append(
        txt(94, 42, title, 26, display=True)
    )

    s.append(
        txt(96, 65, subtitle, 15, MUTED)
    )

    s.append(f"""
    <path d="M338 34H357V53M357 34L339 52"
          fill="none"
          stroke="{accent}"
          stroke-width="1.8"
          stroke-linecap="round"/>
    """)

    finish(s, filename)


# ============================================================
# GENERATE ALL ASSETS
# ============================================================

if __name__ == "__main__":

    toolkit()

    project(
        "work-half-light.svg",
        "Half Light Hotel",
        "FULL-STACK HOTEL PLATFORM",
        [
            "Guest-facing experiences and hotel operations.",
            "Rooms, dining, reservations and events.",
        ],
        [
            ("react", "React"),
            ("nodedotjs", "Node.js"),
            ("express", "Express"),
            ("mongodb", "MongoDB"),
        ],
        TEAL,
        "#386F61",
        HOTEL,
    )

    project(
        "work-eventure.svg",
        "Eventure",
        "EVENT PLANNING PLATFORM",
        [
            "Connecting customers and vendors through",
            "event planning, quotes and bookings.",
        ],
        [
            ("react", "React"),
            ("nodedotjs", "Node.js"),
            ("prisma", "Prisma"),
            ("postgresql", "PostgreSQL"),
        ],
        BLUE,
        "#49477F",
        EVENT,
        reverse=True,
    )

    project(
        "work-portfolio.svg",
        "Naily Portfolio",
        "CREATIVE FRONTEND DEVELOPMENT",
        [
            "An evolving personal portfolio exploring",
            "editorial design and scroll-driven interfaces.",
        ],
        [
            ("nextdotjs", "Next.js"),
            ("tailwindcss", "Tailwind CSS"),
            ("motion", "Motion"),
        ],
        ROSE,
        "#723A56",
        PORTFOLIO,
    )

    learning()

    contact(
        "connect-linkedin.svg",
        "LinkedIn",
        "Professional network",
        "linkedin",
        BLUE,
        "#49477F",
    )

    contact(
        "connect-portfolio.svg",
        "Portfolio",
        "Explore the repository",
        "portfolio",
        ROSE,
        "#723A56",
    )

    contact(
        "connect-github.svg",
        "GitHub",
        "Browse repositories",
        "github",
        TEAL,
        "#386F61",
    )

    print("Created and validated eight SVG cards.")