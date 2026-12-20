import re


SURFACES = {
    "dark": {
        "base": "#14111D",
        "middle": "#1E1829",
        "depth": "#352E46",
        "violet": "#6B5F84",
        "accent": "#FF315D",
        "reflection": 0.16,
        "spill": 0.13,
        "opacity": 1,
    },
    "light": {
        "base": "#FBFAFC",
        "middle": "#F7F4FA",
        "depth": "#EDEAF4",
        "violet": "#B8AFCC",
        "accent": "#B20C47",
        "reflection": 0.07,
        "spill": 0.045,
        "opacity": 0.90,
    },
}


def surface_id(name):
    return "emerge-" + re.sub(
        r"[^a-zA-Z0-9_-]",
        "-",
        str(name),
    )


def fade_stops(fade):
    points = [
        (0, 0),
        (fade * 0.25, 0.10),
        (fade * 0.50, 0.40),
        (fade * 0.75, 0.78),
        (fade, 1),
        (1 - fade, 1),
        (1 - fade * 0.75, 0.78),
        (1 - fade * 0.50, 0.40),
        (1 - fade * 0.25, 0.10),
        (1, 0),
    ]

    return "".join(
        f'<stop offset="{position:.5f}" '
        f'stop-color="white" '
        f'stop-opacity="{opacity}"/>'
        for position, opacity in points
    )


def emerged_surface(mode, name, x, y, width, height):

    p = SURFACES[mode]
    uid = surface_id(name)

    horizontal = min(
        0.20,
        max(0.11, 78 / width),
    )

    vertical = min(
        0.26,
        max(0.08, 44 / height),
    )

    bounds = (
        f'x="{x}" y="{y}" '
        f'width="{width}" height="{height}"'
    )

    return f"""
    <defs>

        <linearGradient
            id="{uid}-material"
            x1="0%" y1="0%"
            x2="100%" y2="100%">

            <stop offset="0"
                  stop-color="{p['base']}"/>

            <stop offset=".48"
                  stop-color="{p['middle']}"/>

            <stop offset="1"
                  stop-color="{p['depth']}"/>

        </linearGradient>

        <linearGradient
            id="{uid}-violet"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop offset="0"
                  stop-color="{p['violet']}"
                  stop-opacity="0"/>

            <stop offset=".65"
                  stop-color="{p['violet']}"
                  stop-opacity="{p['reflection']}"/>

            <stop offset="1"
                  stop-color="{p['violet']}"
                  stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="{uid}-rose"
            x1="0%" y1="100%"
            x2="100%" y2="0%">

            <stop offset="0"
                  stop-color="{p['accent']}"
                  stop-opacity="{p['spill']}"/>

            <stop offset=".35"
                  stop-color="{p['accent']}"
                  stop-opacity="{p['spill'] * .65}"/>

            <stop offset=".8"
                  stop-color="{p['accent']}"
                  stop-opacity="0"/>

        </linearGradient>

        <linearGradient
            id="{uid}-fade-x">

            {fade_stops(horizontal)}

        </linearGradient>

        <linearGradient
            id="{uid}-fade-y"
            x1="0%" y1="0%"
            x2="0%" y2="100%">

            {fade_stops(vertical)}

        </linearGradient>

        <mask
            id="{uid}-mask-x"
            maskUnits="userSpaceOnUse"
            maskContentUnits="userSpaceOnUse"
            {bounds}>

            <rect {bounds}
                  fill="url(#{uid}-fade-x)"/>

        </mask>

        <mask
            id="{uid}-mask-y"
            maskUnits="userSpaceOnUse"
            maskContentUnits="userSpaceOnUse"
            {bounds}>

            <rect {bounds}
                  fill="url(#{uid}-fade-y)"/>

        </mask>

    </defs>

    <g opacity="{p['opacity']}"
       mask="url(#{uid}-mask-x)">

        <g mask="url(#{uid}-mask-y)">

            <rect {bounds}
                  fill="url(#{uid}-material)"/>

            <rect {bounds}
                  fill="url(#{uid}-violet)"/>

            <rect {bounds}
                  fill="url(#{uid}-rose)"/>

        </g>

    </g>
    """.strip()


def soften_masthead(svg):

    import xml.etree.ElementTree as ET

    ns = "http://www.w3.org/2000/svg"

    ET.register_namespace("", ns)
    ET.register_namespace(
        "xlink",
        "http://www.w3.org/1999/xlink",
    )

    def tag(name):
        return f"{{{ns}}}{name}"

    root = ET.fromstring(svg)

    left, top, width, height = map(
        float,
        root.attrib["viewBox"].split(),
    )

    if top != 0:
        return svg

    if any(
        node.get("id") == "hero-final-mask-top"
        for node in root.iter()
    ):
        return svg

    bounds = {
        "x": str(left),
        "y": str(top),
        "width": str(width),
        "height": str(height),
    }

    definitions = ET.SubElement(
        root,
        tag("defs"),
    )

    def gradient(
        identifier,
        x1, y1, x2, y2,
        stops,
    ):

        element = ET.SubElement(
            definitions,
            tag("linearGradient"),
            {
                "id": identifier,
                "gradientUnits": "userSpaceOnUse",
                "x1": str(x1),
                "y1": str(y1),
                "x2": str(x2),
                "y2": str(y2),
            },
        )

        for offset, opacity in stops:

            ET.SubElement(
                element,
                tag("stop"),
                {
                    "offset": str(offset),
                    "stop-color": "white",
                    "stop-opacity": str(opacity),
                },
            )

    # Gradual vertical entrance.
    gradient(
        "hero-final-fade-top",
        left, 0,
        left, 48,
        [
            (0, 0),
            (.20, .08),
            (.45, .35),
            (.72, .78),
            (1, 1),
        ],
    )

    # Gradual horizontal entrance.
    gradient(
        "hero-final-fade-sides",
        left, 0,
        left + width, 0,
        [
            (0, 0),
            (.035, .12),
            (.07, .48),
            (.12, 1),
            (.88, 1),
            (.93, .48),
            (.965, .12),
            (1, 0),
        ],
    )

    # Release the side mask before Selected work.
    gradient(
        "hero-final-release",
        left, 340,
        left, 480,
        [
            (0, 0),
            (1, 1),
        ],
    )

    def mask(identifier):

        return ET.SubElement(
            definitions,
            tag("mask"),
            {
                "id": identifier,
                "maskUnits": "userSpaceOnUse",
                "maskContentUnits": "userSpaceOnUse",
                **bounds,
            },
        )

    top_mask = mask("hero-final-mask-top")

    ET.SubElement(
        top_mask,
        tag("rect"),
        {
            **bounds,
            "fill": "url(#hero-final-fade-top)",
        },
    )

    side_mask = mask("hero-final-mask-sides")

    ET.SubElement(
        side_mask,
        tag("rect"),
        {
            **bounds,
            "fill": "url(#hero-final-fade-sides)",
        },
    )

    ET.SubElement(
        side_mask,
        tag("rect"),
        {
            **bounds,
            "fill": "url(#hero-final-release)",
        },
    )

    # Preserve metadata, styles and definitions.
    artwork = [
        child for child in list(root)
        if child.tag.split("}")[-1] not in {
            "defs",
            "style",
            "title",
            "desc",
            "metadata",
        }
    ]

    outer = ET.SubElement(
        root,
        tag("g"),
        {"mask": "url(#hero-final-mask-top)"},
    )

    inner = ET.SubElement(
        outer,
        tag("g"),
        {"mask": "url(#hero-final-mask-sides)"},
    )

    for child in artwork:
        root.remove(child)
        inner.append(child)

    return ET.tostring(
        root,
        encoding="unicode",
    )
