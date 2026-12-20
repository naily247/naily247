from pathlib import Path
from functools import lru_cache
from tempfile import TemporaryDirectory
import gzip
import json
import re
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]

CATALOG = (
    ROOT / "assets" / "icons" / "catalog.json.gz"
)

SVG = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG)

TEMP = TemporaryDirectory(
    prefix="naily-brand-icons-"
)

CACHE = Path(TEMP.name)


# ======================================
# BRAND NAME NORMALISATION
# ======================================

ALIASES = [
    ("vite", "vitejs"),
    ("npm", "npm"),
    ("yarn", "yarnpkg"),
    ("junit", "junit5"),
    ("three", "threejs", "threedotjs"),
    ("nodejs", "nodedotjs"),
    ("nextjs", "nextdotjs"),
    ("nestjs", "nest"),
    ("vuejs", "vuedotjs", "vue"),
    ("reactjs", "react"),
    ("tailwind", "tailwindcss"),
    ("html", "html5"),
    ("css", "css3"),
    ("maven", "apachemaven"),
    ("bash", "gnubash"),
    ("motion", "framer", "framermotion"),
    ("socketio", "socketdotio"),
]


def normalise(value):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower(),
    )


def candidates(slug):

    key = normalise(slug)

    names = [key]

    for group in ALIASES:

        if key in group:

            names.extend(group)

    return list(dict.fromkeys(names))


@lru_cache(maxsize=1)
def load_catalog():

    with gzip.open(
        CATALOG,
        "rt",
        encoding="utf-8",
    ) as file:

        return json.load(file)


# ======================================
# SVG ARTWORK GENERATION
# ======================================

def simple_svg(entry, ink):

    colour = entry["hex"]

    rgb = [
        int(colour[i:i+2], 16)
        for i in (0, 2, 4)
    ]

    # Keep monochrome black logos visible
    # against both light and dark surfaces.

    if (
        max(rgb) < 70
        and max(rgb) - min(rgb) < 18
    ):

        fill = ink

    else:

        fill = "#" + colour

    svg = ET.Element(
        f"{{{SVG}}}svg",
        {
            "viewBox": "0 0 24 24",
            "role": "img",
        },
    )

    ET.SubElement(
        svg,
        f"{{{SVG}}}path",
        {
            "d": entry["path"],
            "fill": fill,
        },
    )

    return ET.tostring(
        svg,
        encoding="unicode",
    )


def find_artwork(slug, ink):

    catalog = load_catalog()

    names = candidates(slug)

    # Three.js works especially well
    # with a theme-aware monochrome logo.

    if set(names) & {
        "three",
        "threejs",
        "threedotjs",
    }:

        for name in names:

            entry = (
                catalog["simple-icons"].get(name)
            )

            if entry:

                return simple_svg(entry, ink)

    # Prefer the original developer artwork.

    for name in names:

        artwork = catalog["devicon"].get(name)

        if artwork:

            return artwork

    # Fall back to the larger brand catalog.

    for name in names:

        entry = (
            catalog["simple-icons"].get(name)
        )

        if entry:

            return simple_svg(entry, ink)

    return None


# ======================================
# SHARED ICON RESOLVER
# ======================================


DARK_LOGO_COLOURS = {
    "github": "#F4F2FA",
    "express": "#E8E3F1",
    "motion": "#E8E3F1",
    "framermotion": "#E8E3F1",
    "prisma": "#D8D0E8",
    "gradle": "#70B8BE",
    "axios": "#AE91FF",
    "jest": "#DA819C",
}


def improve_logo_contrast(slug, artwork, ink):

    key = normalise(slug)
    colour = DARK_LOGO_COLOURS.get(key)

    if colour is None:
        return artwork

    rgb = ink.lstrip("#")

    if len(rgb) != 6:
        return artwork

    channels = [
        int(rgb[i:i+2], 16)
        for i in (0, 2, 4)
    ]

    brightness = (
        .2126 * channels[0]
        + .7152 * channels[1]
        + .0722 * channels[2]
    )

    if brightness < 128:
        return artwork

    entry = load_catalog()["simple-icons"].get(key)

    if entry:
        entry = dict(entry)
        entry["hex"] = colour.lstrip("#")

        return simple_svg(entry, ink)

    root = ET.fromstring(artwork)

    shapes = {
        "path",
        "polygon",
        "polyline",
        "circle",
        "ellipse",
        "rect",
        "line",
    }

    def paint(node, inherited_fill="black",
              inherited_stroke="none"):

        styles = {}

        for declaration in node.get("style", "").split(";"):

            if ":" in declaration:
                name, value = declaration.split(":", 1)
                styles[name.strip()] = value.strip()

        fill = styles.get(
            "fill",
            node.get("fill", inherited_fill),
        )

        stroke = styles.get(
            "stroke",
            node.get("stroke", inherited_stroke),
        )

        tag = node.tag.split("}")[-1]

        if tag in shapes:

            for attribute, value in (
                ("fill", fill),
                ("stroke", stroke),
            ):

                if (
                    value not in ("none", "transparent")
                    and not value.startswith("url(")
                ):
                    node.set(attribute, colour)
                    styles[attribute] = colour

            if styles:
                node.set(
                    "style",
                    ";".join(
                        f"{name}:{value}"
                        for name, value in styles.items()
                    ),
                )

        for child in node:
            paint(child, fill, stroke)

    paint(root)

    return ET.tostring(
        root,
        encoding="unicode",
    )


def resolve_brand_icon(original, slug, palette):

    original = Path(original)

    # Existing artwork always takes precedence.

    if original.is_file():

        return original

    ink = palette["ink"]

    key = normalise(slug)

    filename = (
        f"{key}-{normalise(ink)}.svg"
    )

    destination = CACHE / filename

    if destination.is_file():

        return destination

    artwork = find_artwork(
        slug,
        ink,
    )

    # No recognised brand:
    # let the original renderer handle it.

    if artwork is None:

        return original

    artwork = improve_logo_contrast(slug, artwork, ink)

    ET.fromstring(artwork)

    destination.write_text(
        artwork,
        encoding="utf-8",
    )

    return destination
