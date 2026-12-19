
from pathlib import Path
from collections import defaultdict
from argparse import ArgumentParser
from math import sqrt
from statistics import median
import xml.etree.ElementTree as ET

from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "design-inputs" / "portrait.png"

DESTINATION = (
    ROOT / "assets" / "portraits" / "pixel.svg"
)

PREVIEWS = (
    ROOT / "design-inputs" / "portrait-previews"
)


# ======================================
# PORTRAIT RESOLUTION
# ======================================

COLS = 128
ROWS = 136

CELL = 4.0

WIDTH = COLS * CELL
HEIGHT = ROWS * CELL


# ======================================
# COLOUR PALETTES
# ======================================

SOURCE_PALETTE = [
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

DARK_PALETTE = [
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

LIGHT_PALETTE = [
    "#42374F",
    "#51425D",
    "#5B4B67",
    "#70536E",
    "#867294",
    "#9E88A7",
    "#B29DB5",
    "#C2AEC5",
    "#D0BDCF",
    "#DFCFDF",
    "#E9DBE8",
    "#F4EBF4",
]


# ======================================
# IMAGE UTILITIES
# ======================================

def clamp(value, low=0.0, high=1.0):

    return max(low, min(high, value))


def luminance(r, g, b):

    return (
        .2126 * r
        + .7152 * g
        + .0722 * b
    )


# ======================================
# PORTRAIT SAMPLING
# ======================================

def sample_portrait():

    with Image.open(SOURCE) as original:

        if (
            "A" not in original.getbands()
            and "transparency" not in original.info
        ):

            raise ValueError(
                "Use the transparent portrait PNG."
            )

        image = original.convert("RGBA")

    bounds = image.getchannel("A").getbbox()

    if bounds is None:

        raise ValueError(
            "Portrait is fully transparent."
        )

    x0, y0, x1, y1 = bounds

    person_height = y1 - y0

    # Preserve the existing portrait composition.

    top = y0 - .013 * person_height
    bottom = y0 + .49 * person_height

    crop_height = bottom - top
    crop_width = crop_height * COLS / ROWS

    centre = (x0 + x1) / 2

    crop = image.crop((
        round(centre - crop_width / 2),
        round(top),
        round(centre + crop_width / 2),
        round(bottom),
    ))

    # BOX sampling avoids ringing artefacts along
    # transparent photographic boundaries.

    sampled = crop.resize(
        (COLS, ROWS),
        Image.Resampling.BOX,
    )

    alpha = sampled.getchannel("A")

    # ======================================
    # TRANSPARENCY CLEANING
    # ======================================

    matte = alpha.point([
        0 if a < 220 else 255
        for a in range(256)
    ])

    # Remove the contaminated outermost pixel layer.

    clean_mask = matte.filter(
        ImageFilter.MinFilter(3)
    )

    inner_mask = clean_mask.filter(
        ImageFilter.MinFilter(5)
    )

    pixels = Image.new(
        "RGBA",
        (COLS, ROWS),
        (0, 0, 0, 0),
    )

    visible = []

    # ======================================
    # EDGE COLOUR DECONTAMINATION
    # ======================================

    for row in range(ROWS):

        for col in range(COLS):

            if clean_mask.getpixel((col, row)) == 0:
                continue

            r, g, b, _ = sampled.getpixel(
                (col, row)
            )

            tone = luminance(r, g, b)

            # Correct bright edge pixels that do not
            # match the neighbouring interior tones.

            if inner_mask.getpixel((col, row)) == 0:

                neighbours = []

                for yy in range(
                    max(0, row - 4),
                    min(ROWS, row + 5),
                ):

                    for xx in range(
                        max(0, col - 4),
                        min(COLS, col + 5),
                    ):

                        if inner_mask.getpixel((xx, yy)) == 0:
                            continue

                        nr, ng, nb, _ = sampled.getpixel(
                            (xx, yy)
                        )

                        neighbours.append(
                            luminance(nr, ng, nb)
                        )

                if not neighbours:
                    continue

                local_tone = median(neighbours)

                # Suppress white matte contamination.

                if tone > local_tone + 22:

                    tone = min(
                        tone,
                        local_tone + 15,
                    )

            value = round(
                clamp(tone, 0, 255)
            )

            pixels.putpixel(
                (col, row),
                (value, value, value, 255),
            )

            visible.append(value)

    # ======================================
    # ADAPTIVE TONAL RANGE
    # ======================================

    visible.sort()

    if not visible:

        raise ValueError(
            "No usable portrait pixels in the crop."
        )

    low = min(
        22.0,
        visible[int(.02 * (len(visible) - 1))],
    )

    high = max(
        185.0,
        min(
            255.0,
            visible[int(.98 * (len(visible) - 1))] + 12,
        ),
    )

    return pixels, low, high


# ======================================
# VECTOR SHAPES
# ======================================

def square(cx, cy, side):

    x = cx - side / 2
    y = cy - side / 2

    return (
        f"M{x:.2f} {y:.2f}"
        f"h{side:.2f}"
        f"v{side:.2f}"
        f"h{-side:.2f}Z"
    )


def dot(cx, cy, radius):

    diameter = 2 * radius

    return (
        f"M{cx-radius:.2f} {cy:.2f}"
        f"a{radius:.2f} {radius:.2f} "
        f"0 1 0 {diameter:.2f} 0"
        f"a{radius:.2f} {radius:.2f} "
        f"0 1 0 {-diameter:.2f} 0Z"
    )


# ======================================
# PORTRAIT ARTWORK
# ======================================

def render_layers(pixels, low, high, style):

    layers = defaultdict(list)

    for row in range(ROWS):

        for col in range(COLS):

            r, g, b, alpha = pixels.getpixel(
                (col, row)
            )

            # Preserve the cleaned silhouette only.

            if alpha < 32:
                continue

            coverage = sqrt(alpha / 255)

            # Maintain facial definition and midtones.

            tone = clamp(
                (
                    luminance(r, g, b) - low
                ) / (high - low)
            ) ** 1.02

            level = round(
                tone * (len(SOURCE_PALETTE) - 1)
            )

            cx = (col + .5) * CELL
            cy = (row + .5) * CELL

            if style == "halftone":

                radius = (
                    CELL
                    * (.32 + .15 * tone ** .7)
                    * coverage
                )

                shape = dot(
                    cx,
                    cy,
                    radius,
                )

            else:

                # High-definition pixel mosaic.
                # Reduced grid separation for a
                # smoother photographic appearance.

                side = (
                    CELL
                    * .97
                    * coverage
                )

                shape = square(
                    cx,
                    cy,
                    side,
                )

            layers[level].append(shape)

    return layers


# ======================================
# SVG GENERATION
# ======================================

def make_svg(
    layers,
    palette,
    title,
    background=None,
):

    body = [

        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH:g}" '
        f'height="{HEIGHT:g}" '
        f'viewBox="0 0 {WIDTH:g} {HEIGHT:g}">',

        f"<title>{title}</title>",

    ]

    # Solid backgrounds are only used in local previews.

    if background is not None:

        body.append(
            f'<rect '
            f'width="{WIDTH:g}" '
            f'height="{HEIGHT:g}" '
            f'fill="{background}"/>'
        )

    # Group by colour for more compact vector output.

    for level, shapes in sorted(layers.items()):

        body.append(
            f'<path '
            f'd="{"".join(shapes)}" '
            f'fill="{palette[level]}"/>'
        )

    body.append("</svg>")

    result = "\n".join(body)

    ET.fromstring(result)

    return result


# ======================================
# FILE EXPORT
# ======================================

def write_svg(path, svg):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        svg,
        encoding="utf-8",
    )

    print(
        f"Created: {path.relative_to(ROOT)}"
    )


# ======================================
# MAIN GENERATOR
# ======================================

def main():

    parser = ArgumentParser()

    parser.add_argument(
        "--style",
        choices=["halftone", "pixel"],
        default="pixel",
    )

    args = parser.parse_args()

    pixels, low, high = sample_portrait()

    variants = {}

    for style in ("halftone", "pixel"):

        layers = render_layers(
            pixels,
            low,
            high,
            style,
        )

        variants[style] = make_svg(
            layers,
            SOURCE_PALETTE,
            f"Naily Ashvitha - {style} portrait",
        )

        for mode, palette, background in (

            (
                "dark",
                DARK_PALETTE,
                "#0D0B14",
            ),

            (
                "light",
                LIGHT_PALETTE,
                "#F4F2FA",
            ),

        ):

            preview = make_svg(
                layers,
                palette,
                f"Naily Ashvitha - {style} - {mode}",
                background,
            )

            write_svg(
                PREVIEWS / f"{style}-{mode}.svg",
                preview,
            )

    # Keep the original filename for compatibility
    # with the existing studio renderer.

    write_svg(
        DESTINATION,
        variants[args.style],
    )

    print(
        f"Active portrait: {args.style}"
    )


if __name__ == "__main__":

    main()
