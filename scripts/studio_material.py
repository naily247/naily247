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
    mode, name, y, height,
    x=34, width=1132,
):

    from studio_blend import emerged_surface, surface_id

    identifier = f"studio-{name}"
    uid = surface_id(identifier)
    accent = MATERIALS[mode]["accent"]

    delay = 0

    if name.startswith("project-"):
        try:
            delay = (
                int(name.rsplit("-", 1)[1]) - 1
            ) * .85
        except ValueError:
            pass

    artwork = emerged_surface(
        mode, identifier, x, y, width, height,
    )

    signal_y = y + height - min(18, height * .14)

    return artwork + f"""
        <g opacity=".65"
           mask="url(#{uid}-mask-x)">

            <path
                d="M{x+16} {signal_y}H{x+width-16}"
                pathLength="100"
                class="polish-edge-signal"
                style="animation-delay:{delay:.2f}s"
                fill="none"
                stroke="{accent}"
                stroke-width="1.4"
                opacity="0"/>

        </g>
    """
