from pathlib import Path
from html import escape
from xml.etree import ElementTree as ET
import argparse
import colorsys
import re

from render_dashboard import font_css


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

SVG = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG)
ET.register_namespace(
    "xlink",
    "http://www.w3.org/1999/xlink",
)


# ============================================================
# CASSIS & PARCHMENT
# ============================================================

PALETTES = {
    "dark": {
        "bg": "#211A20",
        "ink": "#EEE5D8",
        "muted": "#C8BDB0",
        "line": "#50434B",
        "rose": "#C897A1",
        "olive": "#A6B49B",
        "brass": "#C8AB84",
        "bar": "#945F6D",
        "peak": "#D8A9B3",
        "levels": [
            "#302B2B",
            "#424A38",
            "#616F52",
            "#85936E",
            "#B5C4A4",
        ],
    },

    "light": {
        "bg": "#EEE5D8",
        "ink": "#211A20",
        "muted": "#615252",
        "line": "#C8B9A9",
        "rose": "#793747",
        "olive": "#536349",
        "brass": "#846442",
        "bar": "#AB7783",
        "peak": "#793747",
        "levels": [
            "#E0D9CB",
            "#C4C9B4",
            "#A3AF91",
            "#788966",
            "#4C6142",
        ],
    },
}


ROLES = {
    "#0b0d13": "bg",
    "#0e0e16": "bg",
    "#101018": "bg",
    "#0e0d13": "bg",
    "#f0e9e4": "ink",
    "#b8afca": "muted",
    "#bdb5ca": "muted",
    "#393347": "line",
    "#3a3447": "line",
    "#373243": "line",
    "#a5d0c7": "olive",
    "#b39ada": "rose",
    "#c1a9e8": "rose",
    "#e8cfaf": "brass",
    "#66558e": "bar",
    "#c9aee8": "peak",
}

OLD_LEVELS = [
    "#202930",
    "#244c4d",
    "#327776",
    "#56a499",
    "#a1d8c4",
]

HEX = re.compile(
    r"(?<![\w(#])#(?:[0-9a-f]{6}|[0-9a-f]{3})(?![\w-])",
    re.I,
)

COLOR_ATTRS = {
    "fill",
    "stroke",
    "stop-color",
    "flood-color",
    "lighting-color",
    "color",
}


# ============================================================
# COLOUR TRANSFORMATION
# ============================================================

def rgb(c):
    c = c.lstrip("#")

    if len(c) == 3:
        c = "".join(v * 2 for v in c)

    return tuple(
        int(c[i:i + 2], 16)
        for i in (0, 2, 4)
    )


def mix(a, b, t):

    t = max(0, min(1, t))

    return "#" + "".join(
        f"{round(x + (y - x) * t):02X}"
        for x, y in zip(rgb(a), rgb(b))
    )


def color(value, p, dashboard=False):

    c = "#" + "".join(
        f"{v:02x}" for v in rgb(value)
    )

    if dashboard and c in OLD_LEVELS:
        return p["levels"][
            OLD_LEVELS.index(c)
        ]

    if c in ROLES:
        return p[ROLES[c]]

    h, l, s = colorsys.rgb_to_hls(
        *(v / 255 for v in rgb(c))
    )

    if l <= .12:
        return mix(
            p["bg"],
            p["line"],
            max(0, l - .05) * 2.8,
        )

    if l >= .86:
        return p["ink"]

    if s < .16:
        target = p["ink"]

    elif .18 <= h <= .56:
        target = p["olive"]

    elif .04 <= h < .18:
        target = p["brass"]

    else:
        target = p["rose"]

    return mix(
        p["bg"],
        target,
        (l - .12) / .61,
    )


def recolor(value, p, dashboard=False):

    return HEX.sub(
        lambda m: color(m.group(), p, dashboard),
        value,
    )


def write(folder, name, svg):

    folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    ET.fromstring(svg)

    (folder / name).write_text(
        svg,
        encoding="utf-8",
    )


# ============================================================
# PRESERVE EXISTING HERO AND LIVE DATA
# ============================================================

def legacy(folder, name, p, dashboard=False):

    root = ET.parse(ASSETS / name).getroot()

    protected = set()

    # Preserve mask gradients and opacity behaviour.

    for mask in root.iter(f"{{{SVG}}}mask"):

        for el in mask.iter():

            for value in el.attrib.values():

                protected.update(
                    re.findall(
                        r"url\(#([^)]+)\)",
                        value,
                    )
                )

    def visit(el, skip=False):

        tag = (
            el.tag.split("}")[-1]
            if isinstance(el.tag, str)
            else ""
        )

        skip = (
            skip
            or tag in {"mask", "clipPath"}
            or el.get("id") in protected
        )

        if not skip:

            for k, v in list(el.attrib.items()):

                if k in COLOR_ATTRS or k == "style":

                    el.set(
                        k,
                        recolor(v, p, dashboard),
                    )

                elif (
                    tag in {"animate", "set"}
                    and el.get("attributeName") in COLOR_ATTRS
                    and k in {"from", "to", "by", "values"}
                ):

                    el.set(
                        k,
                        recolor(v, p, dashboard),
                    )

            if tag == "style" and el.text:

                el.text = recolor(
                    el.text,
                    p,
                    dashboard,
                )

            if (
                dashboard
                and tag == "circle"
                and el.get("fill") == "url(#ambient)"
            ):

                el.set("opacity", "0")

        for child in el:

            visit(child, skip)

    visit(root)

    write(
        folder,
        name,
        ET.tostring(
            root,
            encoding="unicode",
        ),
    )


# ============================================================
# RESTRAINED MOTION
# ============================================================

MOTION = """
@media (prefers-reduced-motion: no-preference) {

    .reveal {
        animation: rise .6s ease-out both;
    }

    .trace {
        animation: flow 12s linear infinite;
    }

    .beacon {
        animation: breathe 5s ease-in-out infinite;
    }
}

@keyframes rise {
    from {
        opacity: 0;
        transform: translateY(5px);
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

@keyframes breathe {
    50% {
        opacity: .45;
    }
}
"""


# ============================================================
# EDITORIAL SVG COMPONENTS
# ============================================================

def start(w, h, title, desc, p):

    fonts = font_css(ASSETS / "fonts")

    return [f"""
<svg xmlns="{SVG}"
     viewBox="0 0 {w} {h}"
     role="img"
     aria-labelledby="title desc">

<title id="title">{escape(title)}</title>

<desc id="desc">{escape(desc)}</desc>

<metadata>
Gloock and Manrope typography.
Technology marks from Simple Icons.
See assets/icons/technology.json.
</metadata>

<style>
{fonts}
{MOTION}
</style>

<rect width="{w}"
      height="{h}"
      rx="6"
      fill="{p['bg']}"/>

<rect x=".5"
      y=".5"
      width="{w - 1}"
      height="{h - 1}"
      rx="5.5"
      fill="none"
      stroke="{p['line']}"/>
"""]


def text(
    x,
    y,
    value,
    p,
    size=20,
    role="ink",
    display=False,
    anchor="start",
):

    family = (
        "DashTitle" if display
        else "DashBody"
    )

    return (
        f'<text x="{x}" y="{y}" '
        f'font-size="{size}" '
        f'font-family="{family},Arial,sans-serif" '
        f'fill="{p[role]}" '
        f'text-anchor="{anchor}">'
        f'{escape(value)}</text>'
    )


def rule(
    x1, y1, x2, y2,
    p,
    role="line",
    width=1,
):

    return (
        f'<path d="M{x1} {y1}L{x2} {y2}" '
        f'stroke="{p[role]}" '
        f'stroke-width="{width}" '
        f'fill="none"/>'
    )


def reveal(delay):

    return (
        f'<g class="reveal" '
        f'style="animation-delay:{delay:.2f}s">'
    )


def logo(slug, x, y, size, p, accent="ink"):

    from render_profile_sections import BRANDS, SYMBOLS

    scale = size / 24

    if slug in BRANDS:

        path = escape(
            BRANDS[slug]["path"],
            quote=True,
        )

        glyph = (
            f'<path d="{path}" '
            f'fill="{p["ink"]}"/>'
        )

    else:

        glyph = (
            f'<path d="{SYMBOLS[slug]}" '
            f'fill="none" '
            f'stroke="{p[accent]}" '
            f'stroke-width="1.6" '
            f'stroke-linecap="round" '
            f'stroke-linejoin="round"/>'
        )

    return (
        f'<g transform="translate({x} {y}) '
        f'scale({scale})">'
        f'{glyph}</g>'
    )


def finish(folder, name, s):

    write(
        folder,
        name,
        "\n".join(s + ["</svg>"]),
    )


# ============================================================
# EDITORIAL TOOLKIT
# ============================================================

def toolkit(folder, p):

    from render_profile_sections import GROUPS

    s = start(
        1200,
        414,
        "Engineering toolkit",
        "Grouped technology tools and engineering disciplines.",
        p,
    )

    for i, (title, detail, _, items) in enumerate(GROUPS):

        y = 12 + i * 98

        accent = (
            "rose",
            "olive",
            "brass",
            "rose",
        )[i]

        if i:

            s.append(
                rule(
                    38, y,
                    1162, y,
                    p,
                )
            )

        s.append(reveal(i * .10))

        s.append(
            rule(
                38, y + 25,
                38, y + 72,
                p, accent, 2,
            )
        )

        s.append(
            text(
                53, y + 45,
                title, p, 27,
                display=True,
            )
        )

        s.append(
            text(
                53, y + 68,
                detail, p, 14,
                "muted",
            )
        )

        for j, (slug, name) in enumerate(items):

            cx = (
                338
                + (j + .5) * 820 / len(items)
            )

            s.append(
                reveal(
                    .15 + i * .10 + j * .07
                )
            )

            s.append(
                logo(
                    slug,
                    cx - 17,
                    y + 20,
                    34,
                    p,
                    accent,
                )
            )

            s.append(
                text(
                    cx,
                    y + 77,
                    name,
                    p,
                    15,
                    "ink",
                    anchor="middle",
                )
            )

            s.append("</g>")

        s.append("</g>")

    finish(folder, "toolkit.svg", s)


# ============================================================
# SELECTED WORK
# ============================================================

def project(
    folder,
    p,
    name,
    title,
    category,
    lines,
    stack,
    art,
    accent,
    reverse=False,
    feature=False,
):

    h = 276 if feature else 248

    s = start(
        1200,
        h,
        title,
        " ".join(lines),
        p,
    )

    tx = 435 if reverse else 44
    ax = 42 if reverse else 795
    split = 395 if reverse else 754

    s.append(
        rule(
            split, 24,
            split, h - 24,
            p,
        )
    )

    s.append(reveal(.08))

    s.append(
        text(tx, 40, category, p, 14, accent)
    )

    s.append(
        text(
            tx,
            99,
            title,
            p,
            50 if feature else 47,
            display=True,
        )
    )

    s.append(
        text(tx, 133, lines[0], p, 20, "muted")
    )

    s.append(
        text(tx, 159, lines[1], p, 20, "muted")
    )

    s.append(
        rule(
            tx,
            h - 69,
            1152 if reverse else 712,
            h - 69,
            p,
        )
    )

    x = tx

    for j, (slug, label) in enumerate(stack):

        s.append(reveal(.25 + j * .08))

        s.append(
            logo(
                slug, x,
                h - 49, 22,
                p, accent,
            )
        )

        s.append(
            text(
                x + 30,
                h - 32,
                label,
                p,
                15,
            )
        )

        s.append("</g>")

        x += 40 + len(label) * 9

    s.append("</g>")

    ay = (h - 216 * .9) / 2

    s.append(
        f'<g transform="translate({ax} {ay}) scale(.9)">'
        f'{recolor(art, p)}</g>'
    )

    s.append(f"""
    <path d="M1129 29H1151V51M1151 29L1130 50"
          fill="none"
          stroke="{p[accent]}"
          stroke-width="1.6"
          stroke-linecap="round"/>
    """)

    finish(folder, name, s)


# ============================================================
# RESEARCH AND LEARNING
# ============================================================

def learning(folder, p):

    s = start(
        1200,
        176,
        "Beyond the code",
        "Research interests and continuing learning.",
        p,
    )

    s.append(
        rule(600, 26, 600, 150, p)
    )

    sections = [
        (
            44,
            "Research interests",
            "rose",
            [
                "AI-assisted learning and education",
                "Human-centred software engineering",
            ],
        ),
        (
            644,
            "Continuous learning",
            "olive",
            [
                "AI/ML foundations and MongoDB",
                "Cybersecurity fundamentals",
            ],
        ),
    ]

    for x, title, accent, lines in sections:

        s.append(
            text(
                x, 52,
                title, p, 33,
                display=True,
            )
        )

        s.append(
            rule(
                x, 69,
                x + 72, 69,
                p, accent, 2,
            )
        )

        for j, line in enumerate(lines):

            s.append(
                text(
                    x,
                    107 + j * 29,
                    line,
                    p,
                    19,
                    "muted",
                )
            )

    finish(folder, "beyond-code.svg", s)


# ============================================================
# CONTACT
# ============================================================

def contact(
    folder,
    p,
    name,
    title,
    subtitle,
    slug,
    accent,
):

    s = start(
        384, 84,
        title, subtitle,
        p,
    )

    s.append(
        logo(slug, 22, 26, 32, p, accent)
    )

    s.append(
        text(
            71, 37,
            title, p, 26,
            display=True,
        )
    )

    s.append(
        text(
            72, 59,
            subtitle, p, 14,
            "muted",
        )
    )

    s.append(f"""
    <path d="M338 27H357V46M357 27L339 45"
          fill="none"
          stroke="{p[accent]}"
          stroke-width="1.7"
          stroke-linecap="round"/>
    """)

    finish(folder, name, s)


# ============================================================
# GENERATE THE STATIC PROFILE SECTIONS
# ============================================================

def static(folder, p):

    from render_showcase import HOTEL, EVENT, PORTFOLIO

    legacy(folder, "hero.svg", p)

    toolkit(folder, p)

    project(
        folder,
        p,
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
        HOTEL,
        "olive",
        feature=True,
    )

    project(
        folder,
        p,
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
        EVENT,
        "brass",
        reverse=True,
    )

    project(
        folder,
        p,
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
        PORTFOLIO,
        "rose",
    )

    learning(folder, p)

    contact(
        folder, p,
        "connect-linkedin.svg",
        "LinkedIn",
        "Professional network",
        "linkedin",
        "brass",
    )

    contact(
        folder, p,
        "connect-portfolio.svg",
        "Portfolio",
        "Explore the repository",
        "portfolio",
        "rose",
    )

    contact(
        folder, p,
        "connect-github.svg",
        "GitHub",
        "Browse repositories",
        "github",
        "olive",
    )


# ============================================================
# ENTRY POINT
# ============================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dashboard-only",
        action="store_true",
    )

    args = parser.parse_args()

    for theme, p in PALETTES.items():

        folder = ASSETS / "editions" / theme

        if not args.dashboard_only:

            static(folder, p)

        for name in (
            "activity-atlas.svg",
            "engineering-rhythm.svg",
        ):

            legacy(
                folder,
                name,
                p,
                dashboard=True,
            )

        print("Created", theme, "edition")


if __name__ == "__main__":

    main()