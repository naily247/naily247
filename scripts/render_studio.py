
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from render_page import (
    ASSETS, ROOT, SVG, BRANDS, SYMBOLS,
    fonts, panel, q, contrast,
)

from render_editorial import (
    PROJECTS, GROUPS, LABELS,
)

from studio_theme import (
    STUDIO_PALETTES as PALETTE,
    SECTION_MOTION,
    section_surface,
    recolor_portrait,
    chart_material,
)


W = 1200


def build(mode):

    p = PALETTE[mode]

    output = []
    add = output.append

    sequence = 0
    parts = []
    row_height = 208

    # ======================================
    # TYPOGRAPHY
    # ======================================

    def text(
        x, y, value, size=22,
        color="ink", title=False,
        anchor="start", tracking=0,
    ):

        font = (
            "PageTitle,Georgia,serif"
            if title
            else "PageBody,Arial,sans-serif"
        )

        add(
            f'<text x="{x}" y="{y}" '
            f'font-family="{font}" '
            f'font-size="{size}" '
            f'fill="{p[color]}" '
            f'text-anchor="{anchor}" '
            f'letter-spacing="{tracking}">'
            f'{escape(value)}</text>'
        )

    def rule(y, left=70, right=1130):

        add(
            f'<path d="M{left} {y}H{right}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".85" '
            f'opacity=".8" fill="none"/>'
        )

    def heading(y, title):

        text(70, y, title, 48, title=True)

        add(
            f'<path d="M70 {y+29}H1130" '
            f'stroke="url(#studio-rule)" '
            f'fill="none"/>'
        )

        add(
            f'<path d="M70 {y+29}H130" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2.8" fill="none"/>'
        )

    # ======================================
    # ORIGINAL TECHNOLOGY ICONS
    # ======================================

    def icon(slug, x, y, size):

        nonlocal sequence
        sequence += 1

        file = (
            ASSETS
            / "icons"
            / "original"
            / f"{slug}.svg"
        )

        if file.exists():

            node = ET.parse(file).getroot()

            ids = {
                element.get("id"):
                f"studio_icon{sequence}_{element.get('id')}"
                for element in node.iter()
                if element.get("id")
            }

            def refs(value):

                return re.sub(
                    r"#([A-Za-z_][\w.-]*)",
                    lambda match: "#" + ids.get(
                        match.group(1),
                        match.group(1),
                    ),
                    value,
                )

            for element in node.iter():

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

                    element.text = refs(element.text)

            node.attrib.update(
                x=str(x),
                y=str(y),
                width=str(size),
                height=str(size),
            )

            add(ET.tostring(node, encoding="unicode"))
            return

        add(
            f'<g transform="translate({x} {y}) '
            f'scale({size/24})">'
        )

        if slug in BRANDS:

            brand = BRANDS[slug]

            colour = "#" + str(
                brand.get("hex") or brand.get("color")
            ).lstrip("#")

            if slug in {
                "nextdotjs",
                "express",
                "prisma",
                "github",
            }:

                colour = p["ink"]

            elif contrast(colour, p["bg"]) < 2.5:

                backing = p["ink"]

                add(
                    f'<rect x="-1.8" y="-1.8" '
                    f'width="27.6" height="27.6" '
                    f'fill="{backing}"/>'
                )

            add(
                f'<path d={q(brand.get("path") or brand["d"])} '
                f'fill="{colour}"/>'
            )

        else:

            add(
                f'<path d={q(SYMBOLS[slug])} '
                f'stroke="{p["rose"]}" '
                f'fill="none" stroke-width="1.8" '
                f'stroke-linejoin="round"/>'
            )

        add("</g>")

    
    # ======================================
    # HERO & INTEGRATED INTRODUCTION
    # ======================================

    portrait_x = 755
    portrait_y = 36
    portrait_width = 375

    portrait_file = (
        ASSETS
        / "portraits"
        / f"hybrid-{mode}.svg"
    )

    portrait_node = ET.parse(portrait_file).getroot()

    source_width = float(portrait_node.get("width"))
    source_height = float(portrait_node.get("height"))

    portrait_height = round(
        portrait_width * source_height / source_width
    )

    portrait_node.attrib.update(
        x=str(portrait_x),
        y=str(portrait_y),
        width=str(portrait_width),
        height=str(portrait_height),
    )

    portrait = ET.tostring(
        portrait_node,
        encoding="unicode",
    )

    portrait_bottom = portrait_y + portrait_height
    h = max(470, portrait_bottom + 28)
    dark = mode == "dark"

    # Integrated illumination and photographic portrait.

    add(f"""
    <defs>

        <linearGradient
            id="masthead-atmosphere"
            x1="0%" y1="0%"
            x2="100%" y2="25%">

            <stop
                stop-color="{p['bg']}"
                stop-opacity="0"/>

            <stop
                offset=".55"
                stop-color="{p['bg']}"
                stop-opacity="0"/>

            <stop
                offset=".82"
                stop-color="{p['surface']}"
                stop-opacity="{'.65' if dark else '.23'}"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"
                stop-opacity=".35"/>

        </linearGradient>

        <linearGradient
            id="masthead-vertical-fade"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop
                stop-color="white"
                stop-opacity=".55"/>

            <stop
                offset=".22"
                stop-color="white"/>

            <stop
                offset=".72"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>

        <mask
            id="masthead-light-mask"
            maskUnits="userSpaceOnUse"
            x="0" y="0"
            width="1200" height="{h}">

            <rect
                width="1200"
                height="{h}"
                fill="url(#masthead-vertical-fade)"/>

        </mask>

        <linearGradient
            id="masthead-reflected-light"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="{p['glow']}"
                stop-opacity="0"/>

            <stop
                offset=".58"
                stop-color="{p['glow']}"
                stop-opacity="0"/>

            <stop
                offset=".90"
                stop-color="{p['glow']}"
                stop-opacity="{'.22' if dark else '.13'}"/>

            <stop
                offset="1"
                stop-color="{p['glow']}"
                stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="masthead-reflection-fade"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset=".45"
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset=".76"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>

        <mask
            id="masthead-reflection-mask"
            maskUnits="userSpaceOnUse"
            x="0" y="0"
            width="1200" height="{h}">

            <rect
                width="1200"
                height="{h}"
                fill="url(#masthead-reflection-fade)"/>

        </mask>

        <linearGradient
            id="masthead-portrait-fade"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop stop-color="white"/>

            <stop
                offset=".86"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>

        <mask
            id="masthead-portrait-mask"
            maskUnits="userSpaceOnUse"
            x="{portrait_x}"
            y="{portrait_y}"
            width="{portrait_width}"
            height="{portrait_height}">

            <rect
                x="{portrait_x}"
                y="{portrait_y}"
                width="{portrait_width}"
                height="{portrait_height}"
                fill="url(#masthead-portrait-fade)"/>

        </mask>

        <linearGradient
            id="masthead-light-rule"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="{p['glow']}"
                stop-opacity="0"/>

            <stop
                offset=".15"
                stop-color="{p['copper']}"/>

            <stop
                offset=".58"
                stop-color="{p['line']}"
                stop-opacity=".60"/>

            <stop
                offset="1"
                stop-color="{p['line']}"
                stop-opacity="0"/>

        </linearGradient>

    </defs>

    <!-- Atmospheric illumination -->

    <g mask="url(#masthead-light-mask)">

        <rect
            width="1200"
            height="{h}"
            fill="url(#masthead-atmosphere)"/>

        <g
            class="studio-material-light"
            mask="url(#masthead-reflection-mask)">

            <rect
                width="1200"
                height="{h}"
                fill="url(#masthead-reflected-light)"/>

        </g>

    </g>

    <!-- Natural photographic hybrid portrait -->

    <g mask="url(#masthead-portrait-mask)">
        {portrait}
    </g>

    <!-- Illuminated editorial divider -->

    <path
        d="M70 221H735"
        fill="none"
        stroke="{p['line']}"
        opacity=".4"/>

    <g class="studio-section-glow">

        <path
            d="M70 221H735"
            stroke="url(#masthead-light-rule)"
            stroke-width="5"
            opacity=".08"/>

        <path
            d="M70 221H735"
            stroke="url(#masthead-light-rule)"
            stroke-width="1.4"/>

    </g>

    <!-- Name typography -->

    <text
        x="70"
        y="181"
        font-family="PageTitle,Georgia,serif"
        font-size="100"
        letter-spacing="-1.5"
        fill="{p['ink']}"><tspan font-style="italic">Naily</tspan><tspan
        dx="22" fill="{p['rose']}">Ashvitha.</tspan></text>

    """)

    # Professional introduction

    text(
        70, 65,
        "SOFTWARE ENGINEERING UNDERGRADUATE",
        16, "muted", tracking=1.2,
    )

    text(
        70, 278,
        "Engineering with an eye for experience.",
        30,
    )

    text(
        70, 339,
        "I build full-stack applications with a focus on",
        22, "muted",
    )

    text(
        70, 372,
        "thoughtful interfaces and human-centred design.",
        22, "muted",
    )

    y = h + 12

    # ======================================
    # SELECTED WORK
    # ======================================

    y += 94

    heading(y, "Selected work")

    y += 55

    parts.append(
        ("intro", 0, y, "".join(output))
    )

    for number, (
        title,
        category,
        lines,
        tech,
    ) in enumerate(PROJECTS, 1):

        row_top = y
        row_start = len(output)

        add(
            section_surface(
                mode,
                f"project-{number:02d}",
                row_top + 3,
                row_height - 15,
            )
        )

        # Fine structural divider.

        add(
            f'<path d="M497 {y+27}V{y+row_height-32}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".85" '
            f'opacity=".55" fill="none"/>'
        )

        # Restrained electric crimson accent.

        for width, opacity in (
            (12, ".045"),
            (4, ".14"),
            (1.4, ".85"),
        ):

            add(
                f'<path d="M497 {y+33}v40" '
                f'stroke="{p["copper"]}" '
                f'stroke-width="{width}" '
                f'opacity="{opacity}"/>'
            )

        text(
            70,
            y + 45,
            category,
            15,
            "rose",
            tracking=.65,
        )

        if title == "Tourism Management System":

            text(
                70,
                y + 94,
                "Tourism Management",
                32,
                title=True,
            )

            text(
                70,
                y + 129,
                "System",
                32,
                title=True,
            )

        else:

            text(
                70,
                y + 98,
                title,
                38,
                title=True,
            )

        for index, line in enumerate(lines):

            text(
                530,
                y + 45 + index * 33,
                line,
                23,
            )

        for index, slug in enumerate(tech.split()):

            x = 530 + index * 150

            icon(slug, x, y + 110, 27)

            text(
                x + 35,
                y + 130,
                LABELS[slug],
                17,
                "muted",
            )

        add(
            f'<path d="M1098 {y+171}l20 -20m-15 0h15v15" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2" '
            f'fill="none" '
            f'stroke-linecap="square"/>'
        )

        y += row_height

        rule(y - 10)

        parts.append(
            (
                f"project-{number:02d}",
                row_top,
                y,
                "".join(output[row_start:]),
            )
        )

    tail_top = y
    tail_start = len(output)

    # ======================================
    # ENGINEERING TOOLKIT
    # ======================================

    y += 100

    heading(y, "Engineering toolkit")

    y += 68

    toolkit_start = len(output)
    toolkit_top = y

    for title, technologies in GROUPS:

        slugs = technologies.split()

        if len(slugs) > 5:

            rows = [
                slugs[i:i+4]
                for i in range(0, len(slugs), 4)
            ]

        else:

            rows = [slugs]

        group_height = 132 * len(rows) + 18

        centre_y = y + group_height / 2

        add(
            f'<path d="M70 {centre_y-25}v50" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2" '
            f'opacity=".85"/>'
        )

        if title == "Engineering practice":

            text(
                92,
                centre_y - 5,
                "Engineering",
                30,
                title=True,
            )

            text(
                92,
                centre_y + 27,
                "practice",
                30,
                title=True,
            )

        else:

            text(
                92,
                centre_y + 10,
                title,
                30,
                title=True,
            )

        for row_index, row in enumerate(rows):

            row_y = y + 132 * row_index

            for index, slug in enumerate(row):

                x = (
                    350
                    + (index + .5) * 780 / len(row)
                )

                icon(
                    slug,
                    x - 24,
                    row_y + 23,
                    48,
                )

                text(
                    x,
                    row_y + 99,
                    LABELS[slug],
                    20,
                    anchor="middle",
                )

        y += group_height

        rule(y)

    output.insert(
        toolkit_start,
        section_surface(
            mode,
            "toolkit",
            toolkit_top - 8,
            y - toolkit_top + 16,
        ),
    )

    # ======================================
    # BEYOND THE CODE
    # ======================================

    y += 106

    heading(y, "Beyond the code")

    y += 100

    add(
        section_surface(
            mode,
            "research",
            y - 45,
            172,
        )
    )

    add(
        f'<path d="M602 {y-34}V{y+96}" '
        f'stroke="{p["line"]}" '
        f'fill="none"/>'
    )

    text(
        70, y,
        "Research interests",
        33, title=True,
    )

    text(
        70, y + 45,
        "AI-assisted learning and education",
        21,
    )

    text(
        70, y + 80,
        "Human-centred software engineering",
        20, "muted",
    )

    text(
        650, y,
        "Continuous learning",
        33, title=True,
    )

    text(
        650, y + 45,
        "AI/ML foundations and MongoDB",
        21,
    )

    text(
        650, y + 80,
        "Cybersecurity fundamentals",
        20, "muted",
    )

    y += 142

    rule(y)

    # ======================================
    # ENGINEERING ACTIVITY
    # ======================================

    y += 103

    heading(y, "Engineering activity")

    y += 54

    for index, name in enumerate([
        "activity-atlas.svg",
        "engineering-rhythm.svg",
    ]):

        xml, chart_height = panel(
            ASSETS / "editions" / mode / name,
            f"studio_chart{index}_",
            22,
            y,
            1156,
        )

        chart_height = int(chart_height)

        add(
            section_surface(
                mode,
                f"chart-{index}",
                y,
                chart_height,
                x=22,
                width=1156,
            )
        )

        # Blend the existing charts with the
        # illuminated material underneath.

        add(chart_material(xml, mode))

        y += chart_height + 36

        if index == 0:

            rule(y - 6)

            y += 25

    rule(y)

    # ======================================
    # SIGN-OFF
    # ======================================

    text(
        600,
        y + 78,
        "Build with care. Leave room for curiosity.",
        25,
        "rose",
        True,
        "middle",
    )

    height = y + 140

    # ======================================
    # MATERIAL AND LIGHTING SYSTEM
    # ======================================

    definitions = f"""

    <defs>

        <linearGradient
            id="studio-paper"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="{p['bg']}"/>

            <stop offset=".46"
                  stop-color="{p['bg']}"/>

            <stop offset="1"
                  stop-color="{p['wash']}"/>

        </linearGradient>

        <linearGradient
            id="studio-ambient"
            x1="0%"
            x2="100%">

            <stop stop-color="{p['wash']}"
                  stop-opacity=".1"/>

            <stop offset=".45"
                  stop-color="{p['bg']}"
                  stop-opacity="0"/>

            <stop offset="1"
                  stop-color="{p['rose']}"
                  stop-opacity=".09"/>

        </linearGradient>

        <pattern
            id="studio-grain"
            width="7"
            height="9"
            patternUnits="userSpaceOnUse">

            <path
                d="M1 2h.6 M5 7h.3"
                stroke="{p['ink']}"
                stroke-width=".5"
                opacity=".095"/>

        </pattern>

        <linearGradient
            id="studio-cutaway"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="#352E46"/>

            <stop offset=".4"
                  stop-color="#1E1829"/>

            <stop offset="1"
                  stop-color="#0D0B14"/>

        </linearGradient>

        <linearGradient
            id="studio-refraction"
            x1="0%"
            x2="100%">

            <stop stop-color="#FF315D"
                  stop-opacity=".2"/>

            <stop offset="1"
                  stop-color="#FF315D"
                  stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="studio-edge"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop stop-color="#A90840"
                  stop-opacity=".15"/>

            <stop offset=".45"
                  stop-color="#FFB0C3"/>

            <stop offset="1"
                  stop-color="#FF315D"/>

        </linearGradient>

        <linearGradient
            id="studio-rule"
            x1="0%"
            x2="100%">

            <stop stop-color="{p['copper']}"/>

            <stop offset=".24"
                  stop-color="{p['line']}"/>

            <stop offset="1"
                  stop-color="{p['line']}"
                  stop-opacity=".3"/>

        </linearGradient>

        <linearGradient
            id="studio-panel-mask-gradient"
            x1="0" y1="0"
            x2="0" y2="{h}"
            gradientUnits="userSpaceOnUse">

            <stop offset=".77"
                  stop-color="white"/>

            <stop offset="1"
                  stop-color="black"/>

        </linearGradient>

        <mask
            id="studio-panel-fade"
            x="0" y="0"
            width="1200"
            height="{h}"
            maskUnits="userSpaceOnUse"
            maskContentUnits="userSpaceOnUse">

            <rect
                width="1200"
                height="{h}"
                fill="url(#studio-panel-mask-gradient)"/>

        </mask>

        <linearGradient
            id="studio-pixel-mask-gradient"
            x1="0" y1="0"
            x2="0" y2="490"
            gradientUnits="userSpaceOnUse">

            <stop offset=".81"
                  stop-color="white"/>

            <stop offset="1"
                  stop-color="black"/>

        </linearGradient>

        <mask
            id="studio-pixel-fade"
            x="0" y="0"
            width="1200"
            height="{h}"
            maskUnits="userSpaceOnUse"
            maskContentUnits="userSpaceOnUse">

            <rect
                width="1200"
                height="{h}"
                fill="url(#studio-pixel-mask-gradient)"/>

        </mask>

        <clipPath id="studio-portrait-clip">

            <path d="M810 0H1200V{h-48}L610 {h}Z"/>

        </clipPath>

    </defs>

    <style>

        .studio-beam {{
            stroke-dasharray: 170 1000;
            stroke-dashoffset: 170;
            animation: studio-pass 11s ease-in-out infinite;
        }}

        @keyframes studio-pass {{

            0%, 20% {{
                stroke-dashoffset: 170;
                opacity: 0;
            }}

            33% {{
                opacity: 1;
            }}

            77% {{
                opacity: .8;
            }}

            100% {{
                stroke-dashoffset: -1000;
                opacity: 0;
            }}

        }}

        .studio-portrait-light {{
            animation:
                studio-portrait-light
                9s ease-in-out infinite;
        }}

        @keyframes studio-portrait-light {{

            0%, 100% {{
                filter: brightness(1);
            }}

            45% {{
                filter: brightness(1.10);
            }}

            65% {{
                filter: brightness(1.025);
            }}

        }}

        @media (prefers-reduced-motion: reduce) {{

            .studio-beam {{
                animation: none;
                opacity: 0;
            }}

            .studio-portrait-light {{
                animation: none;
                filter: none;
            }}

        }}

    </style>

    """

    parts.append(
        (
            "tail",
            tail_top,
            height,
            "".join(output[tail_start:]),
        )
    )

    font_css = fonts()

    # ======================================
    # CONTINUOUS SVG DOCUMENT
    # ======================================

    def document(top, bottom, content):

        size = bottom - top

        hero_end = h + 52

        background = ""

        if top == 0:

            background = f"""

            <defs>

                <linearGradient
                    id="studio-masthead-fade"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="{hero_end}"
                    gradientUnits="userSpaceOnUse">

                    <stop offset="0"
                          stop-color="white"/>

                    <stop offset="{h/hero_end:.5f}"
                          stop-color="white"/>

                    <stop offset="1"
                          stop-color="black"/>

                </linearGradient>

                <mask
                    id="studio-masthead-mask"
                    x="0" y="0"
                    width="{W}"
                    height="{hero_end}"
                    maskUnits="userSpaceOnUse">

                    <rect
                        width="{W}"
                        height="{hero_end}"
                        fill="url(#studio-masthead-fade)"/>

                </mask>

            </defs>

            <g mask="url(#studio-masthead-mask)">

                <rect
                    width="{W}"
                    height="{hero_end}"
                    fill="url(#studio-paper)"/>

                <rect
                    width="{W}"
                    height="{hero_end}"
                    fill="url(#studio-ambient)"/>

                <rect
                    width="{W}"
                    height="{hero_end}"
                    fill="url(#studio-grain)"/>

            </g>

            """

        return (
            f'<svg xmlns="{SVG}" '
            f'width="{W}" '
            f'height="{size}" '
            f'viewBox="0 {top} {W} {size}" '
            f'overflow="hidden" '
            f'role="img" '
            f'aria-label="Naily Ashvitha engineering profile">'
            f'<title>Naily Ashvitha · Engineering profile</title>'
            f'<style>{font_css}</style>'
            f'{definitions}'
            f'<style>{SECTION_MOTION}</style>'
            f'{background}'
            + content
            + "</svg>"
        )

    # ======================================
    # VALIDATION AND EXPORT
    # ======================================

    def save_svg(path, result):

        root = ET.fromstring(result)

        ids = [
            element.get("id")
            for element in root.iter()
            if element.get("id")
        ]

        if len(ids) != len(set(ids)):

            raise ValueError(
                f"Duplicate SVG IDs: {path}"
            )

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            result,
            encoding="utf-8",
        )

        print(
            f"Created {path.relative_to(ROOT)}"
        )

    folder = ASSETS / "studio"

    save_svg(
        folder / f"{mode}.svg",
        document(
            0,
            height,
            "".join(output),
        ),
    )

    for name, top, bottom, content in parts:

        save_svg(
            folder / mode / f"{name}.svg",
            document(top, bottom, content),
        )


if __name__ == "__main__":

    for mode in PALETTE:

        build(mode)
