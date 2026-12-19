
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
    recolor_portrait,
    chart_material,
)

from studio_material import (
    MATERIAL_MOTION,
    section_surface,
    brand_ink,
)


SECTION_MOTION += MATERIAL_MOTION

W = 1200


def build(mode):

    p = PALETTE[mode]

    output = []
    add = output.append

    sequence = 0
    parts = []

    row_height = 228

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

    def rule(
        y,
        left=70,
        right=1130,
    ):

        add(
            f'<path d="M{left} {y}H{right}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".85" '
            f'opacity=".8" '
            f'fill="none"/>'
        )

    def heading(y, title):

        text(
            70,
            y,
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

        # Preserve the original SVG artwork
        # whenever a dedicated icon exists.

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

        # Brand-coloured fallback icons.

        if slug in BRANDS:

            brand = BRANDS[slug]

            colour = "#" + str(
                brand.get("hex")
                or brand.get("color")
            ).lstrip("#")

            # Theme-adaptive monochrome brands.

            if slug in {
                "nextdotjs",
                "express",
                "prisma",
                "github",
            }:

                colour = p["ink"]

            else:

                # Preserve brand identity while
                # improving visibility.

                colour = brand_ink(
                    colour,
                    mode,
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
    # HERO & INTEGRATED INTRODUCTION
    # ======================================



    h = 422

    dark = mode == "dark"

    accent = (
        "#FF315D" if dark else "#B20C47"
    )

    violet = (
        "#9383BD" if dark else "#9584B6"
    )

    violet_opacity = (
        ".28" if dark else ".19"
    )

    accent_opacity = (
        ".20" if dark else ".075"
    )

    # ======================================
    # DIRECTIONAL STUDIO LIGHTING
    # ======================================

    add(f"""

    <defs>

        <!-- Directional lavender light -->

        <linearGradient
            id="masthead-violet-field"
            x1="10%" y1="100%"
            x2="100%" y2="0%">

            <stop
                offset="0"
                stop-color="{violet}"
                stop-opacity="0"/>

            <stop
                offset=".45"
                stop-color="{violet}"
                stop-opacity="0"/>

            <stop
                offset=".78"
                stop-color="{violet}"
                stop-opacity=".05"/>

            <stop
                offset="1"
                stop-color="{violet}"
                stop-opacity="{violet_opacity}"/>

        </linearGradient>


        <!-- Restrained burgundy reflection -->

        <linearGradient
            id="masthead-crimson-field"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop
                offset="0"
                stop-color="{accent}"
                stop-opacity="{accent_opacity}"/>

            <stop
                offset=".23"
                stop-color="{accent}"
                stop-opacity=".035"/>

            <stop
                offset=".57"
                stop-color="{accent}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Bottom lighting falloff -->

        <linearGradient
            id="masthead-light-fade"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop
                offset="0"
                stop-color="white"/>

            <stop
                offset=".65"
                stop-color="white"
                stop-opacity=".8"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>


        <mask
            id="masthead-light-mask"
            maskUnits="userSpaceOnUse"
            x="0" y="0"
            width="{W}"
            height="{h}">

            <rect
                width="{W}"
                height="{h}"
                fill="url(#masthead-light-fade)"/>

        </mask>


        <!-- Top illuminated edge -->

        <linearGradient
            id="masthead-upper-edge"
            gradientUnits="userSpaceOnUse"
            x1="70" y1="0"
            x2="1130" y2="0">

            <stop
                offset="0"
                stop-color="{accent}"
                stop-opacity="0"/>

            <stop
                offset=".12"
                stop-color="{accent}"
                stop-opacity=".70"/>

            <stop
                offset=".35"
                stop-color="{accent}"
                stop-opacity=".16"/>

            <stop
                offset=".72"
                stop-color="{violet}"
                stop-opacity=".40"/>

            <stop
                offset="1"
                stop-color="{violet}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Editorial separator -->

        <linearGradient
            id="masthead-editorial-rule"
            gradientUnits="userSpaceOnUse"
            x1="145" y1="235"
            x2="1055" y2="235">

            <stop
                offset="0"
                stop-color="{p['line']}"
                stop-opacity="0"/>

            <stop
                offset=".25"
                stop-color="{p['line']}"
                stop-opacity=".45"/>

            <stop
                offset=".50"
                stop-color="{accent}"
                stop-opacity=".90"/>

            <stop
                offset=".75"
                stop-color="{p['line']}"
                stop-opacity=".45"/>

            <stop
                offset="1"
                stop-color="{p['line']}"
                stop-opacity="0"/>

        </linearGradient>

    </defs>


    <!-- Layered cinematic light -->

    <g mask="url(#masthead-light-mask)">

        <rect
            width="{W}"
            height="{h}"
            fill="url(#masthead-violet-field)"/>

        <rect
            width="{W}"
            height="{h}"
            fill="url(#masthead-crimson-field)"/>

    </g>


    <!-- Fine upper-edge reflection -->

    <path
        d="M70 14H1130"
        stroke="url(#masthead-upper-edge)"
        stroke-width="8"
        opacity=".055"
        fill="none"/>

    <path
        d="M70 14H1130"
        stroke="url(#masthead-upper-edge)"
        stroke-width="1"
        fill="none"/>


    <!-- Professional designation -->

    <text
        x="600"
        y="65"
        text-anchor="middle"
        font-family="PageBody,Arial,sans-serif"
        font-size="17"
        letter-spacing="2.4"
        fill="{p['muted']}">

        SOFTWARE ENGINEERING UNDERGRADUATE

    </text>


    <!-- Existing editorial name -->

    <text
        x="600"
        y="190"
        text-anchor="middle"
        font-family="PageTitle,Georgia,serif"
        font-size="128"
        letter-spacing="-2"
        fill="{p['ink']}"><tspan
        font-style="italic">Naily</tspan><tspan
        dx="24"
        fill="{p['rose']}">Ashvitha.</tspan></text>


    <!-- Illuminated editorial divider -->

    <path
        d="M145 235H1055"
        stroke="url(#masthead-editorial-rule)"
        stroke-width="8"
        opacity=".055"
        fill="none"/>

    <path
        d="M145 235H1055"
        stroke="url(#masthead-editorial-rule)"
        stroke-width="3"
        opacity=".15"
        fill="none"/>

    <path
        d="M145 235H1055"
        stroke="url(#masthead-editorial-rule)"
        stroke-width="1.2"
        fill="none"/>

    """)


    # ======================================
    # CENTRED EDITORIAL INTRODUCTION
    # ======================================

    text(
        600,
        282,
        "Engineering with an eye for experience.",
        32,
        "ink",
        anchor="middle",
    )

    text(
        600,
        337,
        "I build full-stack applications with a focus on",
        23,
        "muted",
        anchor="middle",
    )

    text(
        600,
        371,
        "thoughtful interfaces and human-centred design.",
        23,
        "muted",
        anchor="middle",
    )

    y = h + 12


    # ======================================
    # SELECTED WORK
    # ======================================

    y += 94

    heading(
        y,
        "Selected work",
    )

    y += 55

    parts.append(
        (
            "intro",
            0,
            y,
            "".join(output),
        )
    )


    for number, (
        title,
        category,
        lines,
        tech,
    ) in enumerate(PROJECTS, 1):

        row_top = y

        row_start = len(output)


        # ======================================
        # ILLUMINATED PROJECT MATERIAL
        # ======================================

        add(
            section_surface(
                mode,
                f"project-{number:02d}",
                row_top + 3,
                row_height - 24,
            )
        )


        # ======================================
        # STRUCTURAL DIVIDER
        # ======================================

        add(
            f'<path '
            f'd="M497 {y+27}V{y+row_height-42}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".85" '
            f'opacity=".55" '
            f'fill="none"/>'
        )


        # ======================================
        # ELECTRIC BURGUNDY DETAIL
        # ======================================

        for width, opacity in (

            (10, ".04"),

            (3.5, ".12"),

            (1.3, ".90"),

        ):

            add(
                f'<path '
                f'd="M497 {y+33}v40" '
                f'stroke="{p["copper"]}" '
                f'stroke-width="{width}" '
                f'opacity="{opacity}" '
                f'fill="none"/>'
            )


        # ======================================
        # PROJECT CATEGORY
        # ======================================

        text(
            70,
            y + 45,
            category,
            15,
            "rose",
            tracking=.65,
        )


        # ======================================
        # PROJECT TITLE
        # ======================================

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


        # ======================================
        # PROJECT DESCRIPTION
        # ======================================

        for index, line in enumerate(lines):

            text(
                530,
                y + 45 + index * 33,
                line,
                23,
            )


        # ======================================
        # TECHNOLOGY STACK
        # ======================================

        for index, slug in enumerate(
            tech.split()
        ):

            x = 530 + index * 150

            icon(
                slug,
                x,
                y + 118,
                27,
            )

            text(
                x + 35,
                y + 138,
                LABELS[slug],
                17,
                "muted",
            )


        # ======================================
        # REPOSITORY ARROW
        # ======================================

        add(
            f'<path '
            f'd="M1098 {y+181}l20 -20m-15 0h15v15" '
            f'stroke="{p["copper"]}" '
            f'stroke-width="2" '
            f'fill="none" '
            f'stroke-linecap="square"/>'
        )


        # ======================================
        # PROJECT SPACING AND EXPORT
        # ======================================

        y += row_height

        parts.append(
            (
                f"project-{number:02d}",
                row_top,
                y,
                "".join(
                    output[row_start:]
                ),
            )
        )


    tail_top = y

    tail_start = len(output)

    # ======================================
    # ENGINEERING TOOLKIT
    # ======================================

    y += 100

    heading(
        y,
        "Engineering toolkit",
    )

    y += 75


    for number, (title, technologies) in enumerate(
        GROUPS,
        1,
    ):

        slugs = technologies.split()

        if not slugs:
            continue


        # Balanced technology rows.

        row_count = (
            len(slugs) + 5
        ) // 6

        base, extra = divmod(
            len(slugs),
            row_count,
        )

        rows = []
        start = 0

        for index in range(row_count):

            count = (
                base + 1
                if index < extra
                else base
            )

            rows.append(
                slugs[start:start + count]
            )

            start += count


        lane_height = 132

        group_height = (
            lane_height * len(rows) + 28
        )

        centre_y = (
            y + group_height / 2
        )


        # ======================================
        # CHROMATIC TOOLKIT MATERIAL
        # ======================================

        material = section_surface(
            mode,
            f"toolkit-lane-{number:02d}",
            y + 3,
            group_height - 6,
        )

        material = material.replace(
            "animation-delay:0.00s",
            f"animation-delay:{number*1.15:.2f}s",
        )

        add(
            '<g opacity=".86">'
            + material
            + '</g>'
        )


        # ======================================
        # CATEGORY ACCENT
        # ======================================

        add(
            f'<path '
            f'd="M70 {centre_y-24}v48" '
            f'stroke="{accent}" '
            f'stroke-width="6" '
            f'opacity=".075" '
            f'fill="none"/>'
        )

        add(
            f'<path '
            f'd="M70 {centre_y-24}v48" '
            f'stroke="{accent}" '
            f'stroke-width="1.5" '
            f'opacity=".90" '
            f'fill="none"/>'
        )


        # Fine structural separation.

        add(
            f'<path '
            f'd="M321 {y+25}V{y+group_height-25}" '
            f'stroke="{p["line"]}" '
            f'stroke-width=".75" '
            f'opacity=".45" '
            f'fill="none"/>'
        )


        # ======================================
        # CATEGORY TYPOGRAPHY
        # ======================================

        if title == "Engineering practice":

            text(
                94,
                centre_y - 6,
                "Engineering",
                30,
                title=True,
            )

            text(
                94,
                centre_y + 28,
                "practice",
                30,
                title=True,
            )

        else:

            text(
                94,
                centre_y + 9,
                title,
                30,
                title=True,
            )


        # ======================================
        # TECHNOLOGY ICON MATRIX
        # ======================================

        for row_index, row in enumerate(rows):

            row_y = (
                y + 14
                + lane_height * row_index
            )

            for index, slug in enumerate(row):

                x = (
                    345
                    + (index + .5)
                    * 785 / len(row)
                )

                icon(
                    slug,
                    x - 23,
                    row_y + 24,
                    46,
                )

                text(
                    x,
                    row_y + 97,
                    LABELS[slug],
                    18,
                    anchor="middle",
                )


        # Consistent breathing space.

        y += group_height + 22


    # ======================================
    # BEYOND THE CODE
    # ======================================

    y += 106

    heading(
        y,
        "Beyond the code",
    )

    y += 68

    research_top = y
    research_height = 206

    add(
        section_surface(
            mode,
            "research",
            research_top,
            research_height,
        )
    )


    # Structural separation.

    add(
        f'<path '
        f'd="M602 {y+25}V{y+181}" '
        f'stroke="{p["line"]}" '
        f'stroke-width=".85" '
        f'opacity=".65" '
        f'fill="none"/>'
    )


    # Illuminated heading accents.

    for x in (70, 650):

        add(
            f'<path '
            f'd="M{x} {y+65}h48" '
            f'stroke="{accent}" '
            f'stroke-width="5" '
            f'opacity=".10"/>'
        )

        add(
            f'<path '
            f'd="M{x} {y+65}h48" '
            f'stroke="{accent}" '
            f'stroke-width="1.5" '
            f'opacity=".85"/>'
        )


    # Research interests.

    text(
        70,
        y + 49,
        "Research interests",
        33,
        title=True,
    )

    text(
        70,
        y + 112,
        "AI-assisted learning and education",
        21,
    )

    text(
        70,
        y + 148,
        "Human-centred software engineering",
        20,
        "muted",
    )


    # Continuous learning.

    text(
        650,
        y + 49,
        "Continuous learning",
        33,
        title=True,
    )

    text(
        650,
        y + 112,
        "AI/ML foundations and MongoDB",
        21,
    )

    text(
        650,
        y + 148,
        "Cybersecurity fundamentals",
        20,
        "muted",
    )

    y += research_height


    # ======================================
    # ENGINEERING ACTIVITY
    # ======================================

    from studio_activity import draw_activity

    y += 103

    heading(
        y,
        "Engineering activity",
    )

    y += 62

    y = draw_activity(
        ASSETS,
        mode,
        y,
        add,
        text,
        section_surface,
        p,
    )

    rule(y)


    # ======================================
    # CONTACT & SIGN-OFF
    # ======================================

    y += 96

    heading(
        y,
        "Let's connect",
    )

    contact_top = y + 55

    # End the existing tail asset here.
    # Each contact tile will be exported
    # independently for clickable links.

    tail_bottom = contact_top

    tail_end = len(output)

    contact_parts = []

    contact_height = 144

    contacts = [

        (
            "linkedin",
            "LinkedIn",
            "Professional profile",
        ),

        (
            "portfolio",
            "Portfolio",
            "Project repository",
        ),

        (
            "repositories",
            "Repositories",
            "Explore all projects",
        ),

    ]


    for index, (
        slug,
        label,
        description,
    ) in enumerate(contacts):

        left = index * 400

        x = left + 17

        top = contact_top

        start_index = len(output)


        # Theme-matched contact material.

        material = section_surface(
            mode,
            f"contact-{slug}",
            top + 5,
            contact_height - 10,
            x=x,
            width=366,
        )

        material = material.replace(
            "animation-delay:0.00s",
            f"animation-delay:{index*1.3:.2f}s",
        )

        add(material)


        # Main link title.

        text(
            x + 23,
            top + 63,
            label,
            31,
            title=True,
        )


        # Meaningful destination label.

        text(
            x + 23,
            top + 98,
            description,
            17,
            "muted",
        )


        # Illuminated outbound arrow.

        ax = x + 320
        ay = top + 35

        add(
            f'<path '
            f'd="M{ax} {ay+16}l16 -16'
            f'm-13 0h13v13" '
            f'stroke="{accent}" '
            f'stroke-width="5" '
            f'opacity=".10" '
            f'fill="none"/>'
        )

        add(
            f'<path '
            f'd="M{ax} {ay+16}l16 -16'
            f'm-13 0h13v13" '
            f'stroke="{accent}" '
            f'stroke-width="1.8" '
            f'fill="none" '
            f'stroke-linecap="square"/>'
        )


        # Store the independent clickable asset.

        contact_parts.append(
            (
                f"contact-{slug}",
                left,
                top,
                top + contact_height,
                400,
                "".join(output[start_index:]),
            )
        )


    contact_bottom = (
        contact_top + contact_height
    )


    # ======================================
    # EDITORIAL SIGN-OFF
    # ======================================

    signoff_start = len(output)

    rule(
        contact_bottom + 23,
    )

    text(
        600,
        contact_bottom + 77,
        "Build with care. Leave room for curiosity.",
        25,
        "rose",
        True,
        "middle",
    )

    height = contact_bottom + 124

    parts.append(
        (
            "signoff",
            contact_bottom,
            height,
            "".join(output[signoff_start:]),
        )
    )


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
            tail_bottom,
            "".join(output[tail_start:tail_end]),
        )
    )

    font_css = fonts()

    # ======================================
    # CONTINUOUS SVG DOCUMENT
    # ======================================

    def document(top, bottom, content, left=0, width=W):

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
            f'width="{width}" '
            f'height="{size}" '
            f'viewBox="{left} {top} {width} {size}" '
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

        from studio_motion import apply_motion

        result = apply_motion(result, path)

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


    for (
        name,
        left,
        top,
        bottom,
        width,
        content,
    ) in contact_parts:

        save_svg(
            folder / mode / f"{name}.svg",
            document(
                top,
                bottom,
                content,
                left=left,
                width=width,
            ),
        )


if __name__ == "__main__":

    for mode in PALETTE:

        build(mode)
