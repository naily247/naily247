
import re
import xml.etree.ElementTree as ET

from xml.sax.saxutils import escape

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

from render_editorial import (
    hero_part,
    PROJECTS,
    GROUPS,
    LABELS,
)


W = 1200

PALETTE = {
    "dark": {
        "bg": "#1B1218",
        "wash": "#301B26",
        "ink": "#F5EADB",
        "muted": "#D0BCB6",
        "rose": "#E1A1A7",
        "copper": "#E9AB80",
        "line": "#644653",
    },
    "light": {
        "bg": "#F8F0E5",
        "wash": "#EAD6C8",
        "ink": "#28181D",
        "muted": "#695050",
        "rose": "#86394D",
        "copper": "#A45C3E",
        "line": "#CDB9AF",
    },
}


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
        x,
        y,
        value,
        size=22,
        color="ink",
        title=False,
        anchor="start",
        tracking=0,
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

        text(
            70, y,
            title,
            48,
            title=True,
        )

        add(
            f'<path d="M70 {y+29}H1130" '
            f'stroke="url(#studio-rule)" '
            f'fill="none"/>'
        )

        add(
            f'<path d="M70 {y+29}H130" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2.8" '
            f'fill="none"/>'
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
                    lambda match:
                        "#" + ids.get(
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
                    element.text = refs(
                        element.text
                    )

            node.attrib.update(
                x=str(x),
                y=str(y),
                width=str(size),
                height=str(size),
            )

            add(
                ET.tostring(
                    node,
                    encoding="unicode",
                )
            )

            return

        add(
            f'<g transform="translate({x} {y}) '
            f'scale({size/24})">'
        )

        if slug in BRANDS:

            brand = BRANDS[slug]

            colour = "#" + str(
                brand.get("hex")
                or brand.get("color")
            ).lstrip("#")

            if slug in {
                "nextdotjs",
                "express",
                "prisma",
                "github",
            }:
                colour = p["ink"]

            elif contrast(
                colour, p["bg"]
            ) < 2.5:

                backing = (
                    "#21151C"
                    if mode == "light"
                    else "#F8F0E5"
                )

                add(
                    f'<rect x="-1.8" y="-1.8" '
                    f'width="27.6" height="27.6" '
                    f'fill="{backing}"/>'
                )

            add(
                f'<path '
                f'd={q(brand.get("path") or brand["d"])} '
                f'fill="{colour}"/>'
            )

        else:

            add(
                f'<path d={q(SYMBOLS[slug])} '
                f'stroke="{p["rose"]}" '
                f'fill="none" '
                f'stroke-width="1.8" '
                f'stroke-linejoin="round"/>'
            )

        add("</g>")

    # ======================================
    # HERO
    # ======================================

    copy, hero_height = hero_part(
        mode,
        "copy",
    )

    h = int(hero_height)

    portrait, _ = panel(
        ASSETS / "portraits" / "pixel.svg",
        "studio_portrait_",
        740,
        27,
        412,
    )

    # Art-direct the two editions separately.
    panel_effect = (
        'mask="url(#studio-panel-fade)"'
        if mode == "dark"
        else 'clip-path="url(#studio-portrait-clip)"'
    )

    add(f'''
    <g {panel_effect}>

        <path
            d="M810 0H1200V{h}H610Z"
            fill="url(#studio-cutaway)"/>

        <!-- Directional refraction -->

        <path
            d="M810 0L610 {h}H643L843 0Z"
            fill="url(#studio-refraction)"/>

        <path
            d="M822 0L622 {h}"
            stroke="#E5A681"
            stroke-width=".65"
            opacity=".28"/>

        <!-- Layered copper edge -->

        <path
            d="M810 0L610 {h}"
            stroke="#C97C65"
            stroke-width="22"
            opacity=".045"/>

        <path
            d="M810 0L610 {h}"
            stroke="#E9AB80"
            stroke-width="7"
            opacity=".16"/>

        <path
            d="M810 0L610 {h}"
            stroke="url(#studio-edge)"
            stroke-width="1.7"/>

        <!-- Moving architectural highlight -->

        <g class="studio-beam">

            <path
                d="M810 0L610 {h}"
                pathLength="1000"
                stroke="#F8BA8C"
                stroke-width="8"
                opacity=".22"
                fill="none"/>

            <path
                d="M810 0L610 {h}"
                pathLength="1000"
                stroke="#FFE6C9"
                stroke-width="2.4"
                fill="none"/>

        </g>

        <!-- Pixel portrait dissolution -->

        <g class="studio-portrait-light"
            clip-path="url(#studio-portrait-clip)"
            mask="url(#studio-pixel-fade)">

            {portrait}

        </g>

    </g>
    ''')

    if mode == "light":

        add(
            f'<path d="M610 {h}L1200 {h-48}" '
            f'stroke="#A56D56" '
            f'stroke-opacity=".65" '
            f'fill="none"/>'
        )

    add(copy)

    # ======================================
    # ABOUT ME
    # ======================================

    y = h + 66

    text(
        70,
        y + 16,
        "About me",
        38,
        title=True,
    )

    text(
        430,
        y + 6,
        "I build full-stack applications and explore how",
        23,
    )

    text(
        430,
        y + 40,
        "software works and how it feels to use.",
        23,
    )

    text(
        430,
        y + 86,
        "Thoughtful interfaces. Human-centred engineering.",
        20,
        "muted",
    )

    y += 144

    rule(y)

    # ======================================
    # SELECTED WORK
    # ======================================

    y += 94

    heading(y, "Selected work")

    y += 55

    parts.append((
        "intro",
        0,
        y,
        "".join(output),
    ))

    for number, (title, category, lines, tech) in enumerate(
        PROJECTS, 1
    ):

        row_top = y
        row_start = len(output)

        # Fine architectural divider.
        add(
            f'<path d="M497 {y+27}V{y+row_height-32}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".85" '
            f'opacity=".55" fill="none"/>'
        )

        # Layered copper illumination.
        add(
            f'<path d="M497 {y+33}v40" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="12" opacity=".045"/>'
        )

        add(
            f'<path d="M497 {y+33}v40" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="4" opacity=".14"/>'
        )

        add(
            f'<path d="M497 {y+33}v40" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="1.4" opacity=".85"/>'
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
                70, y + 94,
                "Tourism Management",
                32,
                title=True,
            )

            text(
                70, y + 129,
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

            icon(
                slug,
                x,
                y + 110,
                27,
            )

            text(
                x + 35,
                y + 130,
                LABELS[slug],
                17,
                "muted",
            )

        # Open repository indicator.
        add(
            f'<path d="M1098 {y+171}l20 -20m-15 0h15v15" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2" '
            f'fill="none" '
            f'stroke-linecap="square"/>'
        )

        y += row_height

        rule(y - 10)

        parts.append((
            f"project-{number:02d}",
            row_top,
            y,
            "".join(output[row_start:]),
        ))

    tail_top = y
    tail_start = len(output)

        # ======================================
    # ENGINEERING TOOLKIT
    # ======================================

    y += 100

    heading(y, "Engineering toolkit")

    y += 68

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
            f'stroke-width="2" opacity=".85"/>'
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
                    + (index + .5)
                    * 780
                    / len(row)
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

    # ======================================
    # BEYOND THE CODE
    # ======================================

    y += 106

    heading(y, "Beyond the code")

    y += 100

    add(
        f'<path d="M602 {y-34}V{y+96}" '
        f'stroke="{p["line"]}" '
        f'fill="none"/>'
    )

    text(
        70, y,
        "Research interests",
        33,
        title=True,
    )

    text(
        70, y + 45,
        "AI-assisted learning and education",
        21,
    )

    text(
        70, y + 80,
        "Human-centred software engineering",
        20,
        "muted",
    )

    text(
        650, y,
        "Continuous learning",
        33,
        title=True,
    )

    text(
        650, y + 45,
        "AI/ML foundations and MongoDB",
        21,
    )

    text(
        650, y + 80,
        "Cybersecurity fundamentals",
        20,
        "muted",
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
            ASSETS
            / "editions"
            / mode
            / name,
            f"studio_chart{index}_",
            22,
            y,
            1156,
        )

        add(xml)

        y += int(chart_height) + 36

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
    # MATERIAL & LIGHTING SYSTEM
    # ======================================

    definitions = f'''
    <defs>

        <linearGradient
            id="studio-paper"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="{p['bg']}"/>

            <stop
                offset=".46"
                stop-color="{p['bg']}"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"/>

        </linearGradient>


        <linearGradient
            id="studio-ambient"
            x1="0%" x2="100%">

            <stop
                stop-color="{p['wash']}"
                stop-opacity=".1"/>

            <stop
                offset=".45"
                stop-color="{p['bg']}"
                stop-opacity="0"/>

            <stop
                offset="1"
                stop-color="{p['rose']}"
                stop-opacity=".09"/>

        </linearGradient>


        <!-- Fine surface texture -->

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


        <!-- Portrait material -->

        <linearGradient
            id="studio-cutaway"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="#542735"/>

            <stop
                offset=".4"
                stop-color="#291720"/>

            <stop
                offset="1"
                stop-color="#130F14"/>

        </linearGradient>


        <linearGradient
            id="studio-refraction"
            x1="0%" x2="100%">

            <stop
                stop-color="#D7926F"
                stop-opacity=".2"/>

            <stop
                offset="1"
                stop-color="#D7926F"
                stop-opacity="0"/>

        </linearGradient>


        <linearGradient
            id="studio-edge"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop
                stop-color="#713746"
                stop-opacity=".15"/>

            <stop
                offset=".45"
                stop-color="#FFE3B9"/>

            <stop
                offset="1"
                stop-color="#BD6F63"/>

        </linearGradient>


        <!-- Continuous project index -->

        <linearGradient
            id="studio-index"
            x1="0%" x2="100%">

            <stop
                stop-color="{p['wash']}"
                stop-opacity=".58"/>

            <stop
                offset=".6"
                stop-color="{p['wash']}"
                stop-opacity=".16"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"
                stop-opacity=".02"/>

        </linearGradient>


        <linearGradient
            id="studio-index-edge"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop
                stop-color="{p['copper']}"
                stop-opacity=".12"/>

            <stop
                offset=".45"
                stop-color="{p['copper']}"
                stop-opacity=".55"/>

            <stop
                offset="1"
                stop-color="{p['line']}"
                stop-opacity=".12"/>

        </linearGradient>


        <!-- Toolkit surface -->

        <linearGradient
            id="studio-toolkit"
            x1="0%" x2="100%">

            <stop
                stop-color="{p['wash']}"
                stop-opacity=".26"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"
                stop-opacity="0"/>

        </linearGradient>


        <linearGradient
            id="studio-rule"
            x1="0%" x2="100%">

            <stop
                stop-color="{p['copper']}"/>

            <stop
                offset=".24"
                stop-color="{p['line']}"/>

            <stop
                offset="1"
                stop-color="{p['line']}"
                stop-opacity=".3"/>

        </linearGradient>


        <!-- Dark edition surface fade -->

        <linearGradient
            id="studio-panel-mask-gradient"
            x1="0" y1="0"
            x2="0" y2="{h}"
            gradientUnits="userSpaceOnUse">

            <stop
                offset=".77"
                stop-color="white"/>

            <stop
                offset="1"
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


        <!-- Dissolving lower portrait pixels -->

        <linearGradient
            id="studio-pixel-mask-gradient"
            x1="0" y1="0"
            x2="0" y2="490"
            gradientUnits="userSpaceOnUse">

            <stop
                offset=".81"
                stop-color="white"/>

            <stop
                offset="1"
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

            <path
                d="M810 0H1200V{h-48}L610 {h}Z"/>

        </clipPath>

    </defs>


    <style>

        .studio-beam {{

            stroke-dasharray: 170 1000;
            stroke-dashoffset: 170;

            animation:
                studio-pass
                11s
                ease-in-out
                infinite;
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


        .studio-index-pass {{

            stroke-dasharray: 100 1000;
            stroke-dashoffset: 100;

            animation:
                studio-index-pass
                16s
                linear
                infinite;
        }}


        @keyframes studio-index-pass {{

            0%, 24% {{
                stroke-dashoffset: 100;
                opacity: 0;
            }}

            35% {{
                opacity: .7;
            }}

            86% {{
                opacity: .65;
            }}

            100% {{
                stroke-dashoffset: -1000;
                opacity: 0;
            }}

        }}

        .studio-portrait-light {{
    animation: studio-portrait-light 9s ease-in-out infinite;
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

            .studio-beam,
            .studio-index-pass {{

                animation: none;
                opacity: 0;

            }}

            .studio-portrait-light {{
    animation: none;
    filter: none;
}}

        }}

    </style>
    '''

    # ======================================
    # FINAL SVG
    # ======================================

    parts.append((
        "tail",
        tail_top,
        height,
        "".join(output[tail_start:]),
    ))

    font_css = fonts()

    # ======================================
    # CONTINUOUS SVG DOCUMENT
    # ======================================
    def document(top, bottom, content):

        size = bottom - top

        hero_end = h + 52

        background = ""

        if top == 0:

            background = f'''
            <defs>

                <linearGradient
                    id="studio-masthead-fade"
                    x1="0" y1="0"
                    x2="0" y2="{hero_end}"
                    gradientUnits="userSpaceOnUse">

                    <stop
                        offset="0"
                        stop-color="white"/>

                    <stop
                        offset="{h / hero_end:.5f}"
                        stop-color="white"/>

                    <stop
                        offset="1"
                        stop-color="black"/>

                </linearGradient>

                <mask
                    id="studio-masthead-mask"
                    x="0"
                    y="0"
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
            '''

        return (
            f'<svg xmlns="{SVG}" '
            f'width="{W}" height="{size}" '
            f'viewBox="0 {top} {W} {size}" '
            f'overflow="hidden" '
            f'role="img" '
            f'aria-label="Naily Ashvitha engineering profile">'

            f'<title>Naily Ashvitha · Engineering profile</title>'

            f'<style>{font_css}</style>'

            f'{definitions}'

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

    # Preserve the complete standalone artwork.

    save_svg(
        folder / f"{mode}.svg",
        document(
            0,
            height,
            "".join(output),
        ),
    )

    # Export independently embeddable fragments.
    # Each retains its original canvas coordinates.

    for name, top, bottom, content in parts:

        save_svg(
            folder / mode / f"{name}.svg",
            document(
                top,
                bottom,
                content,
            ),
        )


if __name__ == "__main__":

    for mode in PALETTE:

        build(mode)