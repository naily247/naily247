
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from collections import defaultdict
from render_page import (
    ASSETS,
    ROOT,
    SVG,
    BRANDS,
    SYMBOLS,
    fonts,
    panel,
    q,
    contrast,
)

W = 1200

PALETTES = {
    "dark": {
        "bg": "#1B1218",
        "surface": "#251820",
        "ink": "#F5EADB",
        "muted": "#C7B7B4",
        "rose": "#E1A1A7",
        "copper": "#E9AB80",
        "line": "#58414B",
        "wine": "#6B2D42",
    },
    "light": {
        "bg": "#F6EDE2",
        "surface": "#EEDFD4",
        "ink": "#28181D",
        "muted": "#695050",
        "rose": "#86394D",
        "copper": "#A45C3E",
        "line": "#CFB9AE",
        "wine": "#8A3649",
    },
}

# ==========================================
# PROJECT INDEX
# ==========================================

PROJECTS = [
    (
        "Half Light Hotel",
        "FULL-STACK HOTEL PLATFORM",
        [
            "Guest experiences and hotel operations.",
            "Rooms, dining, reservations and events.",
        ],
        "react nodedotjs express mongodb",
    ),
    (
        "Eventure",
        "EVENT PLANNING PLATFORM",
        [
            "Customer and vendor workflows for events,",
            "quotes and bookings.",
        ],
        "react nodedotjs prisma postgresql",
    ),
    (
        "Naily Portfolio",
        "CREATIVE FRONTEND DEVELOPMENT",
        [
            "An evolving portfolio exploring editorial design",
            "and scroll-driven interfaces.",
        ],
        "nextdotjs tailwindcss motion",
    ),
    (
        "DailyDo",
        "ANDROID APPLICATION",
        [
            "Personal wellness and habit tracking,",
            "including mood and hydration insights.",
        ],
        "kotlin android",
    ),
    (
        "Trendify",
        "MOBILE COMMERCE PROTOTYPE",
        [
            "Storefront interface and checkout flow",
            "with demonstration validation.",
        ],
        "kotlin android",
    ),
    (
        "Tourism Management System",
        "COLLABORATIVE WEB PROJECT",
        [
            "My contribution: destination and adventure",
            "management functionality.",
        ],
        "java mysql",
    ),
    (
        "CareConnect",
        "COLLABORATIVE WEB PROJECT",
        [
            "My contribution: administrative management",
            "and CRUD workflows.",
        ],
        "react nodedotjs express mongodb",
    ),
]

# ==========================================
# ENGINEERING TOOLKIT
# ==========================================

GROUPS = [
    (
        "Interfaces",
        "react nextdotjs javascript typescript "
        "tailwindcss html5 css3 motion",
    ),
    (
        "Applications",
        "nodedotjs express python java kotlin "
        "android rest",
    ),
    (
        "Data systems",
        "postgresql mongodb mysql prisma sql",
    ),
    (
        "Engineering practice",
        "git github docker figma testing",
    ),
]

LABELS = {
    "react": "React",
    "nextdotjs": "Next.js",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "tailwindcss": "Tailwind CSS",
    "html5": "HTML",
    "css3": "CSS",
    "motion": "Motion",
    "nodedotjs": "Node.js",
    "express": "Express",
    "python": "Python",
    "java": "Java",
    "kotlin": "Kotlin",
    "android": "Android",
    "rest": "REST APIs",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "mysql": "MySQL",
    "prisma": "Prisma",
    "sql": "SQL",
    "git": "Git",
    "github": "GitHub",
    "docker": "Docker",
    "figma": "Figma",
    "testing": "Testing",
}


# ==========================================
# SEPARATE EXISTING HERO COMPONENTS
# ==========================================

def hero_part(mode, part):
    xml, height = panel(
        ASSETS / "editions" / mode / "hero.svg",
        f"hero_{part}_",
        0,
        0,
        W,
        True,
    )

    root = ET.fromstring(xml)

    frame = next(
        (
            element
            for element in root
            if element.tag == f"{{{SVG}}}g"
            and element.get(
                "clip-path", ""
            ).endswith("frame)")
        ),
        None,
    )

    if frame is None:
        raise ValueError(
            "Unexpected existing hero structure."
        )

    frame.attrib.pop("clip-path", None)

    copy_classes = {
        "eyebrow",
        "first",
        "last",
        "intro",
        "sheen",
    }

    for child in list(frame):
        if part == "copy":
            keep = (
                child.get("class", "")
                in copy_classes
            )
        else:
            keep = child.get(
                "mask", ""
            ).endswith("portrait-fade)")

        if not keep:
            frame.remove(child)

    if not len(frame):
        raise ValueError(
            f"Could not separate hero {part}"
        )

    for child in list(root):
        tag = child.tag.rsplit("}", 1)[-1]

        if child is not frame and tag not in {
            "defs",
            "style",
            "title",
            "desc",
            "metadata",
        }:
            root.remove(child)

    return ET.tostring(
        root,
        encoding="unicode",
    ), height

def pixel_portrait():

    xml, _ = panel(
        ASSETS / "portraits" / "pixel.svg",
        "pixel_",
        730,
        32,
        425,
    )

    return (
        '''
        <defs>
            <clipPath id="pixel-portrait-cut">
                <path d="M810 0H1200V520H610Z"/>
            </clipPath>
        </defs>

        <g clip-path="url(#pixel-portrait-cut)">
        '''
        + xml
        + "</g>"
    )
# ==========================================
# EDITORIAL PAGE COMPOSITION
# ==========================================

def build(mode):
    p = PALETTES[mode]

    output = []
    add = output.append
    icon_sequence = 0

    def text(
        x,
        y,
        value,
        size=22,
        colour="ink",
        heading=False,
        anchor="start",
    ):
        family = (
            "PageTitle,Georgia,serif"
            if heading
            else "PageBody,Arial,sans-serif"
        )

        add(
            f'<text x="{x}" y="{y}" '
            f'text-anchor="{anchor}" '
            f'font-family="{family}" '
            f'font-size="{size}" '
            f'fill="{p[colour]}">'
            f'{escape(value)}</text>'
        )

    def rule(y, x=70, end=1130):
        delay = -(y % 1400) / 100

        add(
            f'<path d="M{x} {y}H{end}" '
            f'stroke="url(#editorial-rule)" '
            f'fill="none"/>'
        )

        add(f'''
        <g class="editorial-trace"
           style="animation-delay:{delay}s">

            <path
                d="M{x} {y}H{end}"
                pathLength="1000"
                fill="none"
                stroke="{p['copper']}"
                stroke-width="9"
                opacity=".09"/>

            <path
                d="M{x} {y}H{end}"
                pathLength="1000"
                fill="none"
                stroke="{p['copper']}"
                stroke-width="4"
                opacity=".28"/>

            <path
                d="M{x} {y}H{end}"
                pathLength="1000"
                fill="none"
                stroke="url(#luminous-metal)"
                stroke-width="1.6"/>

        </g>
        ''')

    def heading(y, title):
        add(f'''
        <g class="heading-light">

            <path
                d="M70 {y-36}H145"
                stroke="{p['copper']}"
                stroke-width="18"
                opacity=".045"/>

            <path
                d="M70 {y-36}H145"
                stroke="{p['copper']}"
                stroke-width="8"
                opacity=".16"/>

            <path
                d="M70 {y-36}H145"
                stroke="url(#luminous-metal)"
                stroke-width="2.4"/>

        </g>
        ''')

        text(
            70,
            y + 26,
            title,
            48,
            heading=True,
        )

    # ======================================
    # TECHNOLOGY ICONS
    # ======================================

    def icon(slug, x, y, size):
        nonlocal icon_sequence
        icon_sequence += 1

        source = (
            ASSETS
            / "icons"
            / "original"
            / f"{slug}.svg"
        )

        # Original multicolour SVG assets.
        if source.exists():
            root = ET.parse(source).getroot()

            ids = {
                element.get("id"):
                f"logo{icon_sequence}_{element.get('id')}"
                for element in root.iter()
                if element.get("id")
            }

            def refs(value):
                return re.sub(
                    r"#([A-Za-z_][\w.-]*)",
                    lambda match:
                        "#" + ids.get(
                            match.group(1),
                            match.group(1),
                        ),
                    value,
                )

            for element in root.iter():
                for key, value in list(
                    element.attrib.items()
                ):
                    element.set(
                        key,
                        ids[value]
                        if key == "id"
                        else refs(value),
                    )

                if (
                    element.tag.endswith("}style")
                    and element.text
                ):
                    element.text = refs(
                        element.text
                    )

            root.attrib.update(
                x=str(x),
                y=str(y),
                width=str(size),
                height=str(size),
            )

            add(
                ET.tostring(
                    root,
                    encoding="unicode",
                )
            )

            return

        add(
            f'<g transform="translate({x} {y}) '
            f'scale({size / 24})">'
        )

        # Preserve the original Simple Icons
        # brand colours.
        if slug in BRANDS:
            brand = BRANDS[slug]

            colour = "#" + str(
                brand.get("hex")
                or brand.get("color")
            ).lstrip("#")

            # Neutral marks adapt to the theme.
            if slug in {
                "nextdotjs",
                "express",
                "prisma",
                "github",
            }:
                colour = p["ink"]

            # Preserve bright brand colours using
            # a small contrast backing when needed.
            elif contrast(
                colour, p["bg"]
            ) < 2.5:
                backing = (
                    "#20151B"
                    if mode == "light"
                    else "#F6EDE2"
                )

                add(
                    f'<rect x="-2" y="-2" '
                    f'width="28" height="28" '
                    f'fill="{backing}"/>'
                )

            add(
                f'<path '
                f'd={q(brand.get("path") or brand["d"])} '
                f'fill="{colour}"/>'
            )

        elif slug in SYMBOLS:
            add(
                f'<path d={q(SYMBOLS[slug])} '
                f'stroke="{p["rose"]}" '
                f'fill="none" '
                f'stroke-width="1.7" '
                f'stroke-linejoin="round"/>'
            )

        else:
            raise KeyError(
                f"Missing technology icon: {slug}"
            )

        add("</g>")

    # ======================================
    # HERO — ILLUMINATED CUTAWAY
    # ======================================

    copy, hero_height = hero_part(
        mode, "copy"
    )

    portrait = pixel_portrait()

    h = int(hero_height)

    add(f'''
    <path
        d="M810 0H1200V{h}H610Z"
        fill="url(#portrait-field)"/>

    <path
        d="M810 0H1200V{h}H610Z"
        fill="url(#portrait-light)"
        class="portrait-illumination"/>

    <path
        d="M812 0L612 {h}L720 {h}L920 0Z"
        fill="url(#refracted-light)"
        opacity=".65"/>

    <g class="hero-travelling-light">

        <path
            d="M810 0L610 {h}"
            pathLength="1000"
            stroke="#E8A576"
            stroke-width="24"
            opacity=".05"
            fill="none"/>

        <path
            d="M810 0L610 {h}"
            pathLength="1000"
            stroke="#E8A576"
            stroke-width="8"
            opacity=".25"
            fill="none"/>

        <path
            d="M810 0L610 {h}"
            pathLength="1000"
            stroke="#FFE0BB"
            stroke-width="2.5"
            fill="none"/>

    </g>
    ''')

    # Sharp linear illumination.
    # No circular halos.
    for width, opacity in [
        (25, .035),
        (13, .08),
        (5, .23),
        (1.7, .96),
    ]:
        add(
            f'<path d="M810 0L610 {h}" '
            f'stroke="url(#cut)" '
            f'stroke-width="{width}" '
            f'opacity="{opacity}" '
            f'fill="none"/>'
        )

    add(copy)
    add(portrait)

    # ======================================
    # ABOUT
    # ======================================

    y = h + 102

    text(
        70, y,
        "About me",
        37,
        heading=True,
    )

    text(
        430, y - 8,
        "I build full-stack applications and explore how",
        23,
    )

    text(
        430, y + 28,
        "software works and how it feels to use.",
        23,
    )

    text(
        430, y + 75,
        "Thoughtful interfaces. Human-centred engineering.",
        21,
        "muted",
    )

    y += 154
    rule(y)

    # ======================================
    # SELECTED WORK — EQUAL PROJECT ROWS
    # ======================================

    y += 106

    heading(y, "Selected work")

    y += 92

    for title, category, lines, technologies in PROJECTS:

        text(
            70, y + 27,
            category,
            15,
            "rose",
        )

        if title == "Tourism Management System":
            text(
                70, y + 73,
                "Tourism Management",
                34,
                heading=True,
            )

            text(
                70, y + 111,
                "System",
                34,
                heading=True,
            )

        else:
            text(
                70, y + 78,
                title,
                39,
                heading=True,
            )

        for index, line in enumerate(lines):
            text(
                530,
                y + 33 + index * 32,
                line,
                21,
            )

        for index, slug in enumerate(
            technologies.split()
        ):
            x = 530 + index * 150

            icon(
                slug,
                x,
                y + 94,
                25,
            )

            text(
                x + 33,
                y + 113,
                LABELS[slug],
                15,
                "muted",
            )

        y += 160
        rule(y)
        y += 22

    # ======================================
    # ENGINEERING TOOLKIT
    # ======================================

    y += 76

    heading(y, "Engineering toolkit")

    y += 90

    for title, technologies in GROUPS:
        slugs = technologies.split()

        if title == "Engineering practice":
            text(
                70, y + 47,
                "Engineering",
                29,
                heading=True,
            )

            text(
                70, y + 79,
                "practice",
                29,
                heading=True,
            )

        else:
            text(
                70, y + 64,
                title,
                29,
                heading=True,
            )

        available_width = 1130 - 350

        for index, slug in enumerate(slugs):
            centre = (
                350
                + (index + .5)
                * available_width
                / len(slugs)
            )

            icon(
                slug,
                centre - 20,
                y + 14,
                40,
            )

            text(
                centre,
                y + 89,
                LABELS[slug],
                15,
                "ink",
                anchor="middle",
            )

        y += 128
        rule(y)

    # ======================================
    # BEYOND THE CODE
    # ======================================

    y += 120

    heading(y, "Beyond the code")

    y += 112

    text(
        70, y,
        "Research interests",
        33,
        heading=True,
    )

    text(
        70, y + 45,
        "AI-assisted learning and education",
        21,
    )

    text(
        70, y + 81,
        "Human-centred software engineering",
        21,
        "muted",
    )

    text(
        640, y,
        "Continuous learning",
        33,
        heading=True,
    )

    text(
        640, y + 45,
        "AI/ML foundations and MongoDB",
        21,
    )

    text(
        640, y + 81,
        "Cybersecurity fundamentals",
        21,
        "muted",
    )

    y += 154
    rule(y)

    # ======================================
    # ENGINEERING ACTIVITY
    # ======================================

    y += 112

    heading(y, "Engineering activity")

    y += 84

    for index, filename in enumerate([
        "activity-atlas.svg",
        "engineering-rhythm.svg",
    ]):
        xml, chart_height = panel(
            ASSETS
            / "editions"
            / mode
            / filename,
            f"activity{index}_",
            22,
            y,
            1156,
        )

        add(xml)

        y += int(chart_height) + 56

    rule(y)

    # ======================================
    # EDITORIAL SIGN-OFF
    # ======================================

    text(
        600,
        y + 83,
        "Build with care. Leave room for curiosity.",
        25,
        "rose",
        heading=True,
        anchor="middle",
    )

    height = y + 155

    # ======================================
    # DIRECTIONAL LIGHT SYSTEM
    # ======================================

 
    illumination = (
        ".24" if mode == "dark" else ".13"
    )

    peak_light = (
        "#FFE0BB"
        if mode == "dark"
        else "#B96A47"
    )

    definitions = f"""
    <defs>

        <!-- Continuous editorial surface -->

        <linearGradient
            id="field"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop
                stop-color="{p['bg']}"/>

            <stop
                offset=".28"
                stop-color="{p['surface']}"/>

            <stop
                offset=".52"
                stop-color="{p['bg']}"/>

            <stop
                offset=".78"
                stop-color="{p['surface']}"/>

            <stop
                offset="1"
                stop-color="{p['bg']}"/>

        </linearGradient>


        <!-- Directional illumination -->

        <linearGradient
            id="ambient-light"
            x1="0%" y1="20%"
            x2="100%" y2="65%">

            <stop
                stop-color="{p['copper']}"
                stop-opacity=".055"/>

            <stop
                offset=".22"
                stop-color="{p['wine']}"
                stop-opacity="0"/>

            <stop
                offset=".79"
                stop-color="{p['wine']}"
                stop-opacity=".04"/>

            <stop
                offset="1"
                stop-color="{p['wine']}"
                stop-opacity="{illumination}"/>

        </linearGradient>


        <!-- Portrait architectural surface -->

        <linearGradient
            id="portrait-field"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="#592637"/>

            <stop
                offset=".28"
                stop-color="#321A27"/>

            <stop
                offset=".65"
                stop-color="#1C1219"/>

            <stop
                offset="1"
                stop-color="#100C11"/>

        </linearGradient>


        <linearGradient
            id="portrait-light"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop
                stop-color="#FFB883"
                stop-opacity=".22"/>

            <stop
                offset=".3"
                stop-color="#BF576C"
                stop-opacity=".13"/>

            <stop
                offset=".75"
                stop-color="#592637"
                stop-opacity=".025"/>

            <stop
                offset="1"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Refraction following the diagonal -->

        <linearGradient
            id="refracted-light"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="#E9AC82"
                stop-opacity=".09"/>

            <stop
                offset=".35"
                stop-color="#DA8E73"
                stop-opacity=".065"/>

            <stop
                offset="1"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Illuminated copper edge -->

        <linearGradient
            id="cut"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop
                stop-color="#713746"
                stop-opacity=".3"/>

            <stop
                offset=".32"
                stop-color="#CB8159"/>

            <stop
                offset=".55"
                stop-color="#FFE0BB"/>

            <stop
                offset=".76"
                stop-color="#F2AD83"/>

            <stop
                offset="1"
                stop-color="#A4505D"/>

        </linearGradient>


        <!-- Metallic highlight -->

        <linearGradient
            id="luminous-metal"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="{p['rose']}"/>

            <stop
                offset=".42"
                stop-color="{peak_light}"/>

            <stop
                offset=".68"
                stop-color="{p['copper']}"/>

            <stop
                offset="1"
                stop-color="{p['rose']}"/>

        </linearGradient>


        <!-- Fine illuminated rulings -->

        <linearGradient
            id="editorial-rule"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="{p['copper']}"
                stop-opacity=".7"/>

            <stop
                offset=".16"
                stop-color="{p['line']}"/>

            <stop
                offset=".82"
                stop-color="{p['line']}"/>

            <stop
                offset="1"
                stop-color="{p['rose']}"
                stop-opacity=".45"/>

        </linearGradient>

    </defs>

    <style>

        .editorial-trace {{
            stroke-dasharray: 110 1000;
            stroke-dashoffset: 110;
            opacity: 0;

            animation:
                editorial-travel
                14s
                linear
                infinite;
        }}

        @keyframes editorial-travel {{

            0%, 44% {{
                stroke-dashoffset: 110;
                opacity: 0;
            }}

            50% {{
                opacity: .85;
            }}

            90% {{
                opacity: .65;
            }}

            100% {{
                stroke-dashoffset: -1000;
                opacity: 0;
            }}
        }}


        .hero-travelling-light {{
            stroke-dasharray: 200 1000;
            stroke-dashoffset: 200;

            animation:
                hero-light-travel
                9s
                ease-in-out
                infinite;
        }}

        @keyframes hero-light-travel {{

            0%, 20% {{
                stroke-dashoffset: 200;
                opacity: 0;
            }}

            32% {{
                opacity: 1;
            }}

            75% {{
                opacity: .8;
            }}

            100% {{
                stroke-dashoffset: -1000;
                opacity: 0;
            }}
        }}


        .portrait-illumination {{
            animation:
                portrait-light-breathe
                12s
                ease-in-out
                infinite;
        }}

        @keyframes portrait-light-breathe {{
            0%, 100% {{
                opacity: .52;
            }}

            50% {{
                opacity: 1;
            }}
        }}


        .heading-light {{
            animation:
                metal-breathe
                7s
                ease-in-out
                infinite;
        }}

        @keyframes metal-breathe {{
            0%, 100% {{
                opacity: .6;
            }}

            50% {{
                opacity: 1;
            }}
        }}


        @media (prefers-reduced-motion: reduce) {{

            .editorial-trace,
            .hero-travelling-light {{
                animation: none;
                opacity: 0;
            }}

            .portrait-illumination,
            .heading-light {{
                animation: none;
                opacity: .8;
            }}
        }}

    </style>
    """

    result = (
        f'<svg xmlns="{SVG}" '
        f'width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" '
        f'role="img" '
        f'aria-label="Naily Ashvitha engineering profile">'
        f'<title>Naily Ashvitha · Engineering profile</title>'
        f'<style>{fonts()}</style>'
        f'{definitions}'
        f'<rect width="{W}" height="{height}" '
        f'fill="url(#field)"/>'

        f'<rect width="{W}" height="{height}" '
        f'fill="url(#ambient-light)"/>'
        + "".join(output)
        + "</svg>"
    )

    # Validate XML and prevent duplicate IDs.
    root = ET.fromstring(result)

    ids = [
        element.get("id")
        for element in root.iter()
        if element.get("id")
    ]

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Duplicate SVG identifiers"
        )

    destination = (
        ASSETS
        / "editorial"
        / f"{mode}.svg"
    )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination.write_text(
        result,
        encoding="utf-8",
    )

    print(
        f"Created {destination.relative_to(ROOT)} "
        f"({W} × {height})"
    )


if __name__ == "__main__":
    for edition in PALETTES:
        build(edition)
