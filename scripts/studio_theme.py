import re
import xml.etree.ElementTree as ET


# ======================================
# VIOLET NOIR — THEME SYSTEM
# ======================================

STUDIO_PALETTES = {
    "dark": {
        "bg": "#0D0B14",
        "wash": "#1E1829",
        "surface": "#352E46",
        "ink": "#F4F2FA",
        "muted": "#B8AFCC",
        "line": "#6B5F84",
        "rose": "#B8AFCC",
        "copper": "#FF315D",
        "glow": "#FF315D",
        "reflection": "#FFB0C3",
        "surface_opacity": ".65",
    },
    "light": {
        "bg": "#F4F2FA",
        "wash": "#E7E2EF",
        "surface": "#B8AFCC",
        "ink": "#1E1829",
        "muted": "#352E46",
        "line": "#B8AFCC",
        "rose": "#6B5F84",
        "copper": "#A90840",
        "glow": "#FF315D",
        "reflection": "#A90840",
        "surface_opacity": ".48",
    },
}


# ======================================
# ACTIVITY ARTWORK PALETTES
# ======================================

EDITION_PALETTES = {
    "dark": {
        "bg": "#0D0B14",
        "ink": "#F4F2FA",
        "muted": "#B8AFCC",
        "line": "#352E46",
        "rose": "#B8AFCC",
        "olive": "#B8AFCC",
        "brass": "#FFB0C3",
        "bar": "#6B5F84",
        "peak": "#FF315D",
        "levels": [
            "#1E1829",
            "#352E46",
            "#6B5F84",
            "#B8AFCC",
            "#F4F2FA",
        ],
    },
    "light": {
        "bg": "#F4F2FA",
        "ink": "#1E1829",
        "muted": "#352E46",
        "line": "#B8AFCC",
        "rose": "#6B5F84",
        "olive": "#352E46",
        "brass": "#A90840",
        "bar": "#6B5F84",
        "peak": "#A90840",
        "levels": [
            "#E7E2EF",
            "#B8AFCC",
            "#6B5F84",
            "#352E46",
            "#1E1829",
        ],
    },
}


# ======================================
# ATMOSPHERIC MOTION
# ======================================

SECTION_MOTION = """
.studio-section-glow {
    opacity: .75;
}

.studio-material-light {
    opacity: .86;
}

@keyframes studio-section-breathe {

    0%, 100% {
        opacity: .55;
    }

    50% {
        opacity: .95;
    }

}

@keyframes studio-material-breathe {

    0%, 100% {
        opacity: .72;
    }

    50% {
        opacity: 1;
    }

}

@media (prefers-reduced-motion: no-preference) {

    .studio-section-glow {
        animation:
            studio-section-breathe
            12s ease-in-out infinite;
    }

    .studio-material-light {
        animation:
            studio-material-breathe
            16s ease-in-out infinite;
    }

}

@media (prefers-reduced-motion: reduce) {

    .studio-section-glow,
    .studio-material-light {
        animation: none;
    }

}
"""


# ======================================
# ARCHITECTURAL SURFACES
# ======================================

def section_surface(
    mode,
    key,
    y,
    height,
    x=24,
    width=1152,
    kind="section",
):

    # Retain a dark portrait material in both editions.

    material_mode = (
        "dark"
        if kind == "portrait"
        else mode
    )

    p = STUDIO_PALETTES[material_mode]

    dark = material_mode == "dark"

    prefix = f"studio-surface-{key}"

    # Vary the placement and timing of illumination.
    # Prevent every section from looking identical.

    index = sum(ord(char) for char in key)

    violet_x = (
        "19%"
        if index % 2 == 0
        else "78%"
    )

    crimson_x = (
        "88%"
        if index % 2 == 0
        else "12%"
    )

    delay = -(index % 12)

    if kind == "portrait":

        violet_x = "30%"
        crimson_x = "84%"

    base_opacity = ".86" if dark else ".76"
    violet_strength = ".64" if dark else ".53"
    crimson_strength = ".36" if dark else ".19"
    edge_strength = ".55" if dark else ".36"

    if kind == "masthead":

        base_opacity = ".24" if dark else ".16"
        violet_strength = ".30" if dark else ".25"
        crimson_strength = ".17" if dark else ".10"
        edge_strength = "0"

    if kind == "portrait":

        base_opacity = ".98"
        violet_strength = ".65"
        crimson_strength = ".34"
        edge_strength = ".26"

    violet = "#6B5F84" if dark else "#B8AFCC"

    middle = "#352E46" if dark else "#E7E2EF"

    crimson = "#A90840" if dark else "#FF315D"

    return f"""
    <defs>

        <!-- Deep architectural base -->

        <linearGradient
            id="{prefix}-material"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop stop-color="{p['bg']}"/>

            <stop
                offset=".5"
                stop-color="{p['wash']}"/>

            <stop
                offset="1"
                stop-color="{middle}"/>

        </linearGradient>


        <!-- Diffused violet illumination -->

        <radialGradient
            id="{prefix}-violet"
            cx="{violet_x}"
            cy="8%"
            r="78%">

            <stop
                stop-color="{violet}"
                stop-opacity="{violet_strength}"/>

            <stop
                offset=".35"
                stop-color="{violet}"
                stop-opacity=".20"/>

            <stop
                offset="1"
                stop-color="{violet}"
                stop-opacity="0"/>

        </radialGradient>


        <!-- Localized crimson reflection -->

        <radialGradient
            id="{prefix}-crimson"
            cx="{crimson_x}"
            cy="100%"
            r="62%">

            <stop
                stop-color="{crimson}"
                stop-opacity="{crimson_strength}"/>

            <stop
                offset=".42"
                stop-color="{crimson}"
                stop-opacity=".09"/>

            <stop
                offset="1"
                stop-color="{crimson}"
                stop-opacity="0"/>

        </radialGradient>


        <!-- Precision edge -->

        <linearGradient id="{prefix}-edge">

            <stop
                stop-color="{p['line']}"
                stop-opacity="0"/>

            <stop
                offset=".18"
                stop-color="{p['line']}"
                stop-opacity=".45"/>

            <stop
                offset=".65"
                stop-color="{p['rose']}"
                stop-opacity=".36"/>

            <stop
                offset=".86"
                stop-color="{p['glow']}"
                stop-opacity=".48"/>

            <stop
                offset="1"
                stop-color="{p['glow']}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Horizontal material dissolution -->

        <linearGradient id="{prefix}-fade-x">

            <stop
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset=".055"
                stop-color="white"/>

            <stop
                offset=".945"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Vertical material dissolution -->

        <linearGradient
            id="{prefix}-fade-y"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset=".065"
                stop-color="white"/>

            <stop
                offset=".935"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>


        <mask
            id="{prefix}-mask-x"
            maskUnits="userSpaceOnUse"
            x="{x}"
            y="{y}"
            width="{width}"
            height="{height}">

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{prefix}-fade-x)"/>

        </mask>


        <mask
            id="{prefix}-mask-y"
            maskUnits="userSpaceOnUse"
            x="{x}"
            y="{y}"
            width="{width}"
            height="{height}">

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{prefix}-fade-y)"/>

        </mask>

    </defs>


    <!-- Layered illuminated material -->

    <g mask="url(#{prefix}-mask-x)">

        <g mask="url(#{prefix}-mask-y)">

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{prefix}-material)"
                opacity="{base_opacity}"/>

            <g
                class="studio-material-light"
                style="animation-delay:{delay}s">

                <rect
                    x="{x}"
                    y="{y}"
                    width="{width}"
                    height="{height}"
                    fill="url(#{prefix}-violet)"/>

                <rect
                    x="{x}"
                    y="{y}"
                    width="{width}"
                    height="{height}"
                    fill="url(#{prefix}-crimson)"/>

            </g>

        </g>


        <!-- Restrained architectural outline -->

        <rect
            x="{x+1}"
            y="{y+1}"
            width="{width-2}"
            height="{height-2}"
            rx="5"
            fill="none"
            stroke="url(#{prefix}-edge)"
            stroke-width="1"
            opacity="{edge_strength}"/>

    </g>

    """


# ======================================
# CHART MATERIAL INTEGRATION
# ======================================

def chart_material(xml, mode):

    # Only soften the full-canvas background.
    # Preserve chart text, contribution cells and bars.

    try:
        root = ET.fromstring(xml)

    except ET.ParseError:
        return xml

    ignored = {
        "defs",
        "clipPath",
        "mask",
        "filter",
        "pattern",
        "symbol",
    }

    def elements(node):

        if node.tag.split("}")[-1] in ignored:
            return

        yield node

        for child in node:
            yield from elements(child)

    def number(value):

        try:
            return float(
                str(value).removesuffix("px")
            )

        except (TypeError, ValueError):
            return None

    candidates = []

    for elem in elements(root):

        if elem.tag.split("}")[-1] != "rect":
            continue

        w = number(elem.get("width"))
        h = number(elem.get("height"))

        x = number(elem.get("x", "0"))
        y = number(elem.get("y", "0"))

        if (
            w is not None
            and h is not None
            and x is not None
            and y is not None
            and w >= 500
            and h >= 150
            and 0 <= x <= 1
            and 0 <= y <= 1
        ):

            candidates.append(
                (w * h, elem, w, h)
            )

    if not candidates:
        return xml

    _, _, full_w, full_h = max(
        candidates,
        key=lambda item: item[0],
    )

    for _, elem, w, h in candidates:

        if (
            abs(w - full_w) > 2
            or abs(h - full_h) > 2
        ):
            continue

        fill = elem.get("fill", "")

        if fill and fill != "none":

            existing = number(
                elem.get("fill-opacity", "1")
            )

            if existing is not None:

                opacity = (
                    .46
                    if mode == "dark"
                    else .54
                )

                elem.set(
                    "fill-opacity",
                    str(existing * opacity),
                )

        if elem.get("stroke", "none") != "none":

            elem.set(
                "stroke-opacity",
                ".48",
            )

    return ET.tostring(
        root,
        encoding="unicode",
    )


# ======================================
# PIXEL PORTRAIT COLOUR SYSTEM
# ======================================

def recolor_portrait(svg):

    original = [
        "#542B3C",
        "#613245",
        "#703A4C",
        "#824557",
        "#965264",
        "#AC6570",
        "#BF7A79",
        "#CE9083",
        "#DDA48D",
        "#EABA9D",
        "#F4CEAE",
        "#FFE4C5",
    ]

    violet = [
        "#352E46",
        "#40364E",
        "#4D405C",
        "#604158",
        "#725E7F",
        "#886C8A",
        "#A0809A",
        "#B09CAB",
        "#C5B0C2",
        "#D6C6D5",
        "#E8DCE9",
        "#F4F2FA",
    ]

    colors = dict(zip(original, violet))

    colors["#C9847C"] = "#6B5F84"

    return re.sub(
        r'(fill=")(#[0-9a-fA-F]{6})(")',
        lambda match: (
            match.group(1)
            + colors.get(
                match.group(2).upper(),
                match.group(2),
            )
            + match.group(3)
        ),
        svg,
    )