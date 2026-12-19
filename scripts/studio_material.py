from html import escape

from studio_theme import (
    section_surface as legacy_surface
)


# ======================================
# MATERIAL ANIMATION
# ======================================

MATERIAL_MOTION = """
@keyframes materialEdgeTravel {
    0% {
        stroke-dashoffset: 100;
        opacity: 0;
    }

    16% {
        opacity: .8;
    }

    72% {
        opacity: .65;
    }

    100% {
        stroke-dashoffset: 0;
        opacity: 0;
    }
}

.polish-edge-signal {
    stroke-dasharray: 9 91;
    stroke-dashoffset: 100;
    animation: materialEdgeTravel 10s linear infinite;
}

@media (prefers-reduced-motion: reduce) {
    .polish-edge-signal {
        animation: none;
        opacity: 0;
    }
}
"""


# ======================================
# THEME MATERIALS
# ======================================

MATERIALS = {

    "dark": {
        "base": "#14111D",
        "surface": "#1E1829",
        "wash": "#352E46",
        "violet": "#6B5F84",
        "edge": "#847697",
        "accent": "#FF315D",
        "reflection": ".17",
        "spill": ".14",
    },

    "light": {
        "base": "#F4F2FA",
        "surface": "#EBE7F2",
        "wash": "#E0DAEA",
        "violet": "#6B5F84",
        "edge": "#B8AFCC",
        "accent": "#B20C47",
        "reflection": ".09",
        "spill": ".075",
    },
}


# ======================================
# TECHNOLOGY ICON CONTRAST
# ======================================

def rgb(value):

    value = value.lstrip("#")

    if len(value) == 3:

        value = "".join(
            c * 2 for c in value
        )

    return tuple(
        int(value[i:i + 2], 16)
        for i in (0, 2, 4)
    )


def ratio(a, b):

    def luminance(color):

        channels = [
            v / 255 for v in color
        ]

        values = [

            v / 12.92

            if v <= .04045

            else (
                (v + .055) / 1.055
            ) ** 2.4

            for v in channels
        ]

        return sum(
            v * w

            for v, w in zip(
                values,
                (.2126, .7152, .0722),
            )
        )

    a, b = sorted((
        luminance(a),
        luminance(b),
    ))

    return (b + .05) / (a + .05)


def brand_ink(colour, mode):

    original = rgb(colour)

    background = rgb(
        MATERIALS[mode]["surface"]
    )

    target = rgb(
        "#F4F2FA"
        if mode == "dark"
        else "#0D0B14"
    )

    # Preserve original brand colours
    # whenever sufficient contrast exists.

    if ratio(original, background) >= 3:

        return colour

    for step in range(1, 21):

        amount = step / 20

        result = tuple(

            round(a + (b - a) * amount)

            for a, b in zip(
                original,
                target,
            )
        )

        if ratio(result, background) >= 3:

            return "#" + "".join(
                f"{v:02x}" for v in result
            )

    return "#" + "".join(
        f"{v:02x}" for v in target
    )


# ======================================
# ILLUMINATED SECTION SURFACES
# ======================================

def section_surface(
    mode,
    name,
    y,
    height,
    x=34,
    width=1132,
):

    # Preserve the existing activity charts.
    # We'll redesign those independently.

    if name.startswith("chart-"):

        return legacy_surface(
            mode,
            name,
            y,
            height,
            x=x,
            width=width,
        )

    p = MATERIALS[mode]

    uid = "polish-" + escape(
        name,
        quote=True,
    )

    right = x + width
    bottom = y + height

    top_edge = y + 8
    bottom_edge = bottom - 8

    vfade = min(
        10 / height,
        .12,
    )

    # Stagger the movement across projects.

    delay = 0

    if name.startswith("project-"):

        delay = (
            int(name.rsplit("-", 1)[1]) - 1
        ) * .85

    return f"""

    <defs>

        <!-- Surface material -->

        <linearGradient
            id="{uid}-base"
            x1="0%"
            y1="0%"
            x2="100%"
            y2="100%">

            <stop
                stop-color="{p['base']}"/>

            <stop
                offset=".55"
                stop-color="{p['surface']}"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"/>

        </linearGradient>


        <!-- Internal lavender reflection -->

        <linearGradient
            id="{uid}-reflection"
            x1="0%"
            y1="0%"
            x2="100%"
            y2="75%">

            <stop
                stop-color="{p['violet']}"
                stop-opacity="0"/>

            <stop
                offset=".36"
                stop-color="{p['violet']}"
                stop-opacity="0"/>

            <stop
                offset=".70"
                stop-color="{p['violet']}"
                stop-opacity="{p['reflection']}"/>

            <stop
                offset="1"
                stop-color="{p['violet']}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Electric burgundy reflection -->

        <linearGradient
            id="{uid}-spill"
            x1="0%"
            y1="100%"
            x2="100%"
            y2="0%">

            <stop
                stop-color="{p['accent']}"
                stop-opacity="{p['spill']}"/>

            <stop
                offset=".32"
                stop-color="{p['accent']}"
                stop-opacity=".035"/>

            <stop
                offset=".64"
                stop-color="{p['accent']}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Controlled horizontal falloff -->

        <linearGradient id="{uid}-fade-x">

            <stop
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset=".025"
                stop-color="white"/>

            <stop
                offset=".975"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Controlled vertical falloff -->

        <linearGradient
            id="{uid}-fade-y"
            x1="0%"
            y1="0%"
            x2="0%"
            y2="100%">

            <stop
                stop-color="white"
                stop-opacity="0"/>

            <stop
                offset="{vfade:.5f}"
                stop-color="white"/>

            <stop
                offset="{1-vfade:.5f}"
                stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>


        <mask
            id="{uid}-mask-x"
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
                fill="url(#{uid}-fade-x)"/>

        </mask>


        <mask
            id="{uid}-mask-y"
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
                fill="url(#{uid}-fade-y)"/>

        </mask>


        <!-- Subtle upper edge -->

        <linearGradient id="{uid}-edge-top" gradientUnits="userSpaceOnUse" x1="{x+5}" y1="0" x2="{right-5}" y2="0">

            <stop
                stop-color="{p['edge']}"
                stop-opacity="0"/>

            <stop
                offset=".16"
                stop-color="{p['edge']}"
                stop-opacity=".42"/>

            <stop
                offset=".62"
                stop-color="{p['edge']}"
                stop-opacity=".88"/>

            <stop
                offset="1"
                stop-color="{p['edge']}"
                stop-opacity="0"/>

        </linearGradient>


        <!-- Illuminated lower edge -->

        <linearGradient id="{uid}-edge-bottom" gradientUnits="userSpaceOnUse" x1="{x+5}" y1="0" x2="{right-5}" y2="0">

            <stop
                stop-color="{p['accent']}"
                stop-opacity="0"/>

            <stop
                offset=".20"
                stop-color="{p['accent']}"
                stop-opacity="{
                    '.88' if mode == 'dark'
                    else '.60'
                }"/>

            <stop
                offset=".48"
                stop-color="{p['accent']}"
                stop-opacity=".22"/>

            <stop
                offset=".76"
                stop-color="{p['edge']}"
                stop-opacity=".38"/>

            <stop
                offset="1"
                stop-color="{p['edge']}"
                stop-opacity="0"/>

        </linearGradient>

    </defs>


    <!-- Layered material -->

    <g mask="url(#{uid}-mask-x)">

        <g mask="url(#{uid}-mask-y)">

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{uid}-base)"/>

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{uid}-reflection)"/>

            <rect
                x="{x}"
                y="{y}"
                width="{width}"
                height="{height}"
                fill="url(#{uid}-spill)"/>

        </g>

    </g>


    <!-- Upper edge illumination -->

    <path
        d="M{x+5} {top_edge}H{right-5}"
        fill="none"
        stroke="url(#{uid}-edge-top)"
        stroke-width="4"
        opacity=".09"/>

    <path
        d="M{x+5} {top_edge}H{right-5}"
        fill="none"
        stroke="url(#{uid}-edge-top)"
        stroke-width=".9"/>


    <!-- Lower edge illumination -->

    <path
        d="M{x+5} {bottom_edge}H{right-5}"
        fill="none"
        stroke="url(#{uid}-edge-bottom)"
        stroke-width="5"
        opacity=".10"/>

    <path
        d="M{x+5} {bottom_edge}H{right-5}"
        fill="none"
        stroke="url(#{uid}-edge-bottom)"
        stroke-width="1.3"/>


    <!-- Travelling light signal -->

    <path
        d="M{x+16} {bottom_edge}H{right-16}"
        pathLength="100"
        class="polish-edge-signal"
        style="animation-delay:{delay:.2f}s"
        fill="none"
        stroke="{p['accent']}"
        stroke-width="1.5"
        opacity="0"/>

    """