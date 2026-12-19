
from pathlib import Path
from collections import defaultdict
from PIL import Image
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "design-inputs" / "portrait.png"

DESTINATION = (
    ROOT / "assets" / "portraits" / "pixel.svg"
)

# Pixel resolution
COLS = 64
ROWS = 68

CELL = 6.6
GAP = 0.95

WIDTH = COLS * CELL
HEIGHT = ROWS * CELL

# Original transparent photograph
with Image.open(SOURCE) as original:

    if "A" not in original.getbands():
        raise ValueError(
            "Use the transparent portrait image."
        )

    image = original.convert("RGBA")

bounds = image.getchannel("A").getbbox()

if bounds is None:
    raise ValueError(
        "Portrait is fully transparent."
    )

x0, y0, x1, y1 = bounds

person_height = y1 - y0

# Focus on head and upper torso.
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

# Sample the actual photographic pixels.
pixels = crop.resize(
    (COLS, ROWS),
    Image.Resampling.BOX,
)

# Twelve tonal levels for better facial detail.
PALETTE = [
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


def square(col, row):

    x = col * CELL + GAP / 2
    y = row * CELL + GAP / 2

    side = CELL - GAP

    return (
        f"M{x:.3f} {y:.3f}"
        f"h{side:g}"
        f"v{side:g}"
        f"h{-side:g}Z"
    )


layers = defaultdict(list)
grid = []

for y in range(ROWS):

    for x in range(COLS):

        tile = square(x, y)

        grid.append(tile)

        r, g, b, alpha = pixels.getpixel((x, y))

        # Ignore transparent background pixels.
        if alpha < 160:
            continue

        luminance = (
            .2126 * r
            + .7152 * g
            + .0722 * b
        )

        tone = max(
            0,
            min(
                1,
                (luminance - 15) / 130,
            ),
        ) ** .88

        level = round(
            tone * (len(PALETTE) - 1)
        )

        layers[level].append(tile)


# Construct the vector pixel matrix.
body = [
    f'''
    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="{WIDTH:g}"
        height="{HEIGHT:g}"
        viewBox="0 0 {WIDTH:g} {HEIGHT:g}">

        <title>
            Pixel matrix portrait of Naily Ashvitha
        </title>

        <path
            d="{"".join(grid)}"
            fill="#C9847C"
            opacity=".045"/>
    '''
]

for level, tiles in sorted(layers.items()):

    body.append(
        f'''
        <path
            d="{"".join(tiles)}"
            fill="{PALETTE[level]}"/>
        '''
    )

body.append("</svg>")

result = "".join(body)

# Validate generated SVG.
ET.fromstring(result)

DESTINATION.parent.mkdir(
    parents=True,
    exist_ok=True,
)

DESTINATION.write_text(
    result,
    encoding="utf-8",
)

print(
    f"Created: "
    f"{DESTINATION.relative_to(ROOT)}"
)
