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


SECTION_MOTION = """
.studio-section-glow {
    opacity: .65;
}

@keyframes studio-section-breathe {
    0%, 100% {
        opacity: .35;
    }

    50% {
        opacity: .9;
    }
}

@media (prefers-reduced-motion: no-preference) {
    .studio-section-glow {
        animation: studio-section-breathe
                   9s ease-in-out infinite;
    }
}
"""


def section_surface(mode, key, y, height):

    p = STUDIO_PALETTES[mode]

    prefix = f"studio-surface-{key}"
    bottom = y + height

    return f'''
    <defs>

        <linearGradient
            id="{prefix}-material"
            x1="0%" y1="0%"
            x2="100%" y2="0%">

            <stop
                stop-color="{p['wash']}"
                stop-opacity="0"/>

            <stop
                offset=".18"
                stop-color="{p['wash']}"
                stop-opacity="{p['surface_opacity']}"/>

            <stop
                offset=".7"
                stop-color="{p['surface']}"
                stop-opacity=".30"/>

            <stop
                offset="1"
                stop-color="{p['wash']}"
                stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="{prefix}-vertical"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            <stop stop-color="white" stop-opacity="0"/>
            <stop offset=".12" stop-color="white"/>
            <stop offset=".88" stop-color="white"/>

            <stop
                offset="1"
                stop-color="white"
                stop-opacity="0"/>

        </linearGradient>

        <mask
            id="{prefix}-mask"
            maskUnits="userSpaceOnUse"
            x="24" y="{y}"
            width="1152" height="{height}">

            <rect
                x="24" y="{y}"
                width="1152" height="{height}"
                fill="url(#{prefix}-vertical)"/>

        </mask>

        <linearGradient
            id="{prefix}-edge"
            gradientUnits="userSpaceOnUse"
            x1="40" y1="0"
            x2="1160" y2="0">

            <stop
                stop-color="{p['line']}"
                stop-opacity="0"/>

            <stop
                offset=".2"
                stop-color="{p['line']}"
                stop-opacity=".3"/>

            <stop
                offset=".65"
                stop-color="{p['glow']}"
                stop-opacity=".75"/>

            <stop
                offset=".8"
                stop-color="{p['reflection']}"
                stop-opacity=".4"/>

            <stop
                offset="1"
                stop-color="{p['glow']}"
                stop-opacity="0"/>

        </linearGradient>

    </defs>

    <rect
        x="24" y="{y}"
        width="1152" height="{height}"
        fill="url(#{prefix}-material)"
        mask="url(#{prefix}-mask)"/>

    <g class="studio-section-glow">

        <path
            d="M40 {y}H1160"
            stroke="url(#{prefix}-edge)"
            stroke-width="8"
            opacity=".045"/>

        <path
            d="M40 {y}H1160"
            stroke="url(#{prefix}-edge)"
            stroke-width="3"
            opacity=".15"/>

        <path
            d="M40 {y}H1160"
            stroke="url(#{prefix}-edge)"
            stroke-width="1"/>

    </g>

    <path
        d="M40 {bottom}H1160"
        stroke="url(#{prefix}-edge)"
        stroke-width=".8"
        opacity=".35"/>

    '''


def recolor_portrait(svg):

    import re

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