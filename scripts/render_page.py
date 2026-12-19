
from pathlib import Path
import base64
import json
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

SVG = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG)
ET.register_namespace(
    "xlink", "http://www.w3.org/1999/xlink"
)

W = 1200


# ==========================================
# EDITORIAL THEMES
# ==========================================

THEMES = {
    "dark": {
        "bg": "#211A20",
        "ink": "#EEE5D8",
        "muted": "#C8BDB0",
        "line": "#50434B",
        "rose": "#DE9EB6",
        "olive": "#A6B49B",
        "brass": "#C8AB84",
        "glow": "#793747",
        "cool": "#31574B",
    },
    "light": {
        "bg": "#EEE5D8",
        "ink": "#211A20",
        "muted": "#615252",
        "line": "#C8B9A9",
        "rose": "#793747",
        "olive": "#536349",
        "brass": "#846442",
        "glow": "#C897A1",
        "cool": "#A6B49B",
    },
}


BRANDS = json.loads(
    (ASSETS / "icons/technology.json").read_text()
)["icons"]


GROUPS = [
    (
        "Interfaces",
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
        [
            ("postgresql", "PostgreSQL"),
            ("mongodb", "MongoDB"),
            ("sql", "SQL"),
        ],
    ),
    (
        "Engineering practice",
        [
            ("git", "Git"),
            ("github", "GitHub"),
            ("docker", "Docker"),
            ("figma", "Figma"),
            ("testing", "Testing"),
        ],
    ),
]


SYMBOLS = {
    "motion": "M2 14C6 2 10 22 14 10S20 4 22 10",
    "rest": "M1 12H5M19 12H23M5 5H19V19H5Z",
    "sql": (
        "M4 6C4 1 20 1 20 6S4 11 4 6V18"
        "C4 23 20 23 20 18V6"
        "M4 12C4 17 20 17 20 12"
    ),
    "testing": "M4 4H20V20H4ZM7 12L10 15L17 8",
}


# ==========================================
# FONT EMBEDDING
# ==========================================

def q(value):
    return quoteattr(str(value))


def fonts():
    out = []

    for name, file in [
        ("PageTitle", "display.woff"),
        ("PageBody", "body.woff"),
    ]:
        data = base64.b64encode(
            (ASSETS / "fonts" / file).read_bytes()
        ).decode()

        out.append(
            f"@font-face{{"
            f"font-family:{name};"
            f"src:url(data:font/woff;base64,{data}) "
            f"format('woff');"
            f"font-weight:100 900;"
            f"}}"
        )

    return "".join(out)


# ==========================================
# REUSE EXISTING SVG ARTWORK
# ==========================================

def dims(root):
    vb = root.get("viewBox")

    if vb:
        return tuple(
            map(float, re.split(r"[\s,]+", vb.strip()))
        )

    return (
        0.0,
        0.0,
        float(root.get("width", W).removesuffix("px")),
        float(root.get("height", "520").removesuffix("px")),
    )


def num(v, total, default=0):
    try:
        if v.endswith("%"):
            return float(v[:-1]) * total / 100

        return float(v.removesuffix("px"))

    except (AttributeError, ValueError):
        return default


def panel(file, prefix, x, y, width, hero=False):

    root = ET.parse(file).getroot()

    vx, vy, vw, vh = dims(root)

    height = width * vh / vw

    def clean(parent):

        for el in list(parent):

            tag = el.tag.rsplit("}", 1)[-1]

            if tag in {
                "defs", "clipPath", "mask",
                "symbol", "pattern", "filter",
            }:
                continue

            # Remove original full-size card frames.
            if tag == "rect":

                rw = num(el.get("width"), vw)
                rh = num(el.get("height"), vh)

                if (
                    rw >= .97 * vw
                    and rh >= .97 * vh
                    and abs(num(el.get("x"), vw) - vx) < .025 * vw
                    and abs(num(el.get("y"), vh) - vy) < .025 * vh
                ):
                    parent.remove(el)
                    continue

            # Remove large circular hero ornaments.
            # Portrait masks and clipping definitions are preserved.
            if hero and tag in {"circle", "ellipse"}:

                if max(
                    num(el.get("r"), vw),
                    num(el.get("rx"), vw),
                    num(el.get("ry"), vh),
                ) > 85:

                    parent.remove(el)
                    continue

            clean(el)

    clean(root)

    # Prevent collisions between SVG gradients,
    # masks, clip paths and animation references.
    ids = {
        e.get("id"): prefix + e.get("id")
        for e in root.iter()
        if e.get("id")
    }

    def refs(value):
        return re.sub(
            r"#([A-Za-z_][\w.-]*)",
            lambda m: "#" + ids.get(m.group(1), m.group(1)),
            value,
        )

    for el in root.iter():

        for k, v in list(el.attrib.items()):

            if k == "id":
                el.set(k, ids[v])

            elif k in {"aria-labelledby", "aria-describedby"}:
                el.set(
                    k,
                    " ".join(ids.get(a, a) for a in v.split()),
                )

            elif k in {"begin", "end"}:

                for old, new in ids.items():
                    v = re.sub(
                        r"(?<![\w-])" + re.escape(old) + r"\.",
                        new + ".",
                        v,
                    )

                el.set(k, v)

            else:
                el.set(k, refs(v))

        if el.tag.endswith("}style") and el.text:
            el.text = refs(el.text)

    root.set("x", str(x))
    root.set("y", str(y))
    root.set("width", str(width))
    root.set("height", str(height))
    root.set("viewBox", f"{vx} {vy} {vw} {vh}")

    return ET.tostring(root, encoding="unicode"), height


# ==========================================
# BRAND-COLOUR CONTRAST
# ==========================================

def rgb(h):
    h = h.lstrip("#")

    return tuple(
        int(h[i:i + 2], 16)
        for i in (0, 2, 4)
    )


def lum(h):

    vals = [x / 255 for x in rgb(h)]

    vals = [
        v / 12.92
        if v <= .04045
        else ((v + .055) / 1.055) ** 2.4
        for v in vals
    ]

    return sum(
        v * w
        for v, w in zip(
            vals, [.2126, .7152, .0722]
        )
    )


def contrast(a, b):

    x, y = sorted([lum(a), lum(b)])

    return (y + .05) / (x + .05)


def brand_colour(raw, p):

    raw = "#" + str(raw or "").lstrip("#")

    if not re.fullmatch(
        r"#[0-9A-Fa-f]{6}", raw
    ):
        return p["ink"]

    # Neutral logos adapt to the surrounding theme.
    if max(rgb(raw)) - min(rgb(raw)) < 16:
        return p["ink"]

    a, b = rgb(raw), rgb(p["ink"])

    # Preserve the brand colour whenever its
    # contrast is adequate against the canvas.
    for i in range(11):

        f = i / 10

        c = "#" + "".join(
            f"{round(x + (y - x) * f):02x}"
            for x, y in zip(a, b)
        )

        if contrast(c, p["bg"]) >= 3:
            return c

    return p["ink"]


# ==========================================
# CONTINUOUS EDITORIAL COMPOSITION
# ==========================================

def build(mode, p):

    s = []

    def add(value):
        s.append(value)

    def text(
        x, y, txt,
        size=22,
        color="ink",
        title=False,
        anchor="start",
        spacing=0,
    ):

        family = "PageTitle" if title else "PageBody"

        add(
            f'<text x="{x}" y="{y}" '
            f'text-anchor="{anchor}" '
            f'style="font-family:{family},serif;'
            f'font-size:{size}px;'
            f'fill:{p[color]};'
            f'letter-spacing:{spacing}px">'
            f'{escape(txt)}</text>'
        )

    def rule(y, x1=54, x2=1146):

        add(
            f'<path d="M{x1} {y}H{x2}" '
            f'stroke="{p["line"]}" fill="none"/>'
        )

    def path(
        d,
        color="rose",
        fill="none",
        width=1.5,
        opacity=1,
    ):

        add(
            f'<path d={q(d)} '
            f'stroke="{p[color]}" fill="{fill}" '
            f'stroke-width="{width}" opacity="{opacity}" '
            f'stroke-linecap="round" '
            f'stroke-linejoin="round"/>'
        )

    def icon(slug, x, y, size=28):

        add(
            f'<g transform="translate({x} {y}) '
            f'scale({size / 24})">'
        )

        if slug in BRANDS:

            b = BRANDS[slug]

            c = brand_colour(
                b.get("hex") or b.get("color"), p
            )

            add(
                f'<path d={q(b.get("path") or b["d"])} '
                f'fill="{c}"/>'
            )

        else:

            add(
                f'<path d={q(SYMBOLS[slug])} '
                f'stroke="{p["rose"]}" fill="none" '
                f'stroke-width="1.8" '
                f'stroke-linecap="round" '
                f'stroke-linejoin="round"/>'
            )

        add("</g>")

    def stack(x, y, items):

        for j, (slug, label) in enumerate(items):

            xx = x + j * 144

            icon(slug, xx, y - 19, 22)

            text(xx + 30, y, label, 15, "muted")


    # ======================================
    # HERO
    # ======================================

    hero, h = panel(
        ASSETS / "editions" / mode / "hero.svg",
        "hero_", 0, 0, W, True,
    )

    add(hero)

    y = int(h) + 64

    rule(y, 76, 1124)


    # ======================================
    # INTRODUCTION
    # ======================================

    text(
        76, y + 98,
        "About me",
        46, title=True,
    )

    text(
        450, y + 86,
        "Software engineering undergraduate, exploring",
        22,
    )

    text(
        450, y + 122,
        "how systems work and how they feel to use.",
        22,
    )

    text(
        450, y + 174,
        "Full-stack applications, thoughtful interfaces",
        21, "muted",
    )

    text(
        450, y + 208,
        "and human-centred software engineering.",
        21, "muted",
    )

    y += 278

    rule(y, 76, 1124)


    # ======================================
    # SELECTED WORK
    # ======================================

    text(
        76, y + 92,
        "Selected work",
        54, title=True,
    )

    y += 148


    # HALF LIGHT HOTEL
    # Primary editorial feature

    text(
        76, y + 40,
        "FULL-STACK HOTEL PLATFORM",
        15, "olive", spacing=1.4,
    )

    text(
        76, y + 110,
        "Half Light Hotel",
        54, title=True,
    )

    text(
        76, y + 158,
        "Guest experiences and hotel operations.",
        23,
    )

    text(
        76, y + 193,
        "Rooms, dining, reservations and events.",
        21, "muted",
    )

    stack(
        76, y + 260,
        [
            ("react", "React"),
            ("nodedotjs", "Node.js"),
            ("express", "Express"),
            ("mongodb", "MongoDB"),
        ],
    )

    add(
        f'<g transform="translate(760 {y + 66})">'
    )

    add(
        f'<path d="M200 0 A88 88 0 1 0 235 156 '
        f'A72 72 0 0 1 200 0Z" '
        f'fill="{p["olive"]}" opacity=".86"/>'
    )

    path(
        "M12 144H322 M27 158H306 M48 172H280",
        "brass", opacity=.68,
    )

    path(
        "M20 120H68V65H102V120 "
        "M225 120V80H270V120H315",
        "olive", opacity=.45,
    )

    add("</g>")

    y += 342

    rule(y, 76, 1124)


    # EVENTURE
    # Illustration on the left

    add(
        f'<g transform="translate(92 {y + 135})">'
    )

    path(
        "M0 14H90L111 36H205L226 14H315 "
        "M111 36V80H205V36",
        "brass", width=1.5,
    )

    path(
        "M122 43H194V71H122Z "
        "M143 56L154 65L174 47",
        "rose", width=2,
    )

    add("</g>")

    text(
        465, y + 77,
        "EVENT PLANNING PLATFORM",
        15, "brass", spacing=1.1,
    )

    text(
        465, y + 140,
        "Eventure",
        52, title=True,
    )

    text(
        465, y + 180,
        "Connecting customers and vendors",
        23,
    )

    text(
        465, y + 215,
        "through event planning, quotes and bookings.",
        21, "muted",
    )

    stack(
        465, y + 269,
        [
            ("react", "React"),
            ("nodedotjs", "Node.js"),
            ("prisma", "Prisma"),
            ("postgresql", "PostgreSQL"),
        ],
    )

    y += 344

    rule(y, 76, 1124)


    # NAILY PORTFOLIO
    # Illustration on the right

    text(
        76, y + 77,
        "CREATIVE FRONTEND DEVELOPMENT",
        15, "rose", spacing=1,
    )

    text(
        76, y + 140,
        "Naily Portfolio",
        52, title=True,
    )

    text(
        76, y + 180,
        "An evolving personal portfolio exploring",
        23,
    )

    text(
        76, y + 215,
        "editorial design and scroll-driven interfaces.",
        21, "muted",
    )

    stack(
        76, y + 269,
        [
            ("nextdotjs", "Next.js"),
            ("tailwindcss", "Tailwind CSS"),
            ("motion", "Motion"),
        ],
    )

    add(
        f'<g transform="translate(764 {y + 115})">'
    )

    for dy in [34, 17, 0]:

        path(
            f"M0 {dy + 38}L143 {dy}"
            f"L286 {dy + 38}L143 {dy + 76}Z",
            "rose",
            opacity=.55 if dy else 1,
        )

    path(
        "M92 43L117 18L146 42L171 25L196 47",
        "brass", width=2.2,
    )

    add("</g>")

    y += 344

    rule(y, 76, 1124)


    # ======================================
    # ENGINEERING TOOLKIT
    # ======================================

    text(
        76, y + 94,
        "Engineering toolkit",
        54, title=True,
    )

    y += 153

    for idx, (label, items) in enumerate(GROUPS):

        x = 76 if idx % 2 == 0 else 650

        yy = y + (idx // 2) * 280

        text(
            x, yy + 30,
            label,
            31, title=True,
        )

        for j, (slug, name) in enumerate(items):

            xx = x + (j % 2) * 244

            ty = yy + 90 + (j // 2) * 62

            icon(slug, xx, ty - 25, 30)

            text(xx + 43, ty, name, 19)

    y += 554

    rule(y, 76, 1124)


    # ======================================
    # RESEARCH & LEARNING
    # ======================================

    text(
        76, y + 93,
        "Beyond the code",
        48, title=True,
    )

    text(
        76, y + 164,
        "Research interests",
        31, title=True,
    )

    text(
        76, y + 207,
        "AI-assisted learning and education",
        21,
    )

    text(
        76, y + 241,
        "Human-centred software engineering",
        21, "muted",
    )

    text(
        650, y + 164,
        "Continuous learning",
        31, title=True,
    )

    text(
        650, y + 207,
        "AI/ML foundations and MongoDB",
        21,
    )

    text(
        650, y + 241,
        "Cybersecurity fundamentals",
        21, "muted",
    )

    y += 316

    rule(y, 76, 1124)


    # ======================================
    # ENGINEERING ACTIVITY
    # ======================================

    text(
        76, y + 94,
        "Engineering activity",
        49, title=True,
    )

    y += 140

    for i, name in enumerate([
        "activity-atlas.svg",
        "engineering-rhythm.svg",
    ]):

        xml, hh = panel(
            ASSETS / "editions" / mode / name,
            f"chart{i}_",
            0, y, W,
        )

        add(xml)

        y += int(hh) + 45

    rule(y, 76, 1124)


    # ======================================
    # EDITORIAL SIGN-OFF
    # ======================================

    text(
        W / 2, y + 65,
        "Build with care. Leave room for curiosity.",
        23, "muted", True, "middle",
    )

    height = y + 126


    # ======================================
    # DIRECTIONAL LIGHTING
    # ======================================

    defs = f"""
    <defs>

        <linearGradient
            id="page-light"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop offset="0"
                stop-color="{p['bg']}"
                stop-opacity="0"/>

            <stop offset=".75"
                stop-color="{p['glow']}"
                stop-opacity=".08"/>

            <stop offset="1"
                stop-color="{p['glow']}"
                stop-opacity=".38"/>

        </linearGradient>

        <linearGradient
            id="page-cool"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="{p['cool']}"
                stop-opacity=".22"/>

            <stop offset="1"
                stop-color="{p['bg']}"
                stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="page-edge"
            x1="0%" x2="100%">

            <stop stop-color="{p['brass']}"
                stop-opacity=".1"/>

            <stop offset=".5"
                stop-color="{p['rose']}"
                stop-opacity=".85"/>

            <stop offset="1"
                stop-color="{p['brass']}"
                stop-opacity=".1"/>

        </linearGradient>

    </defs>
    """

    bg = f"""
    <rect width="{W}" height="{height}"
        fill="{p['bg']}"/>

    <path class="page-lumen"
        d="M660 0H1200V{int(h) + 170}
           L480 {int(h) + 65}Z"
        fill="url(#page-light)"/>

    <path
        d="M0 {int(h) + 50}
           L520 {int(h) + 150}
           L0 {int(h) + 650}Z"
        fill="url(#page-cool)"
        opacity=".5"/>
    """

    result = (
        f'<svg xmlns="{SVG}" '
        f'width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}">'

        f'<title>'
        f'Naily Ashvitha | Editorial profile'
        f'</title>'

        f'<style>'
        f'{fonts()}'

        f'.page-lumen{{'
        f'animation:page-light-breathe '
        f'16s ease-in-out infinite;'
        f'}}'

        f'@keyframes page-light-breathe{{'
        f'0%,100%{{opacity:.65;}}'
        f'50%{{opacity:1;}}'
        f'}}'

        f'@media(prefers-reduced-motion:reduce){{'
        f'.page-lumen{{animation:none;}}'
        f'}}'

        f'</style>'

        f'{defs}'
        f'{bg}'

        + "".join(s)

        + '</svg>'
    )

    ET.fromstring(result)

    dest = ASSETS / "page" / f"{mode}.svg"

    dest.parent.mkdir(exist_ok=True)

    dest.write_text(result, encoding="utf-8")

    print(
        f"Created {dest.relative_to(ROOT)} "
        f"({W} × {height})"
    )


if __name__ == "__main__":

    for mode, p in THEMES.items():
        build(mode, p)

