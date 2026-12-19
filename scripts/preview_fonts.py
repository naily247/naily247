from pathlib import Path
import base64

from PIL import ImageFont


ROOT = Path(__file__).resolve().parents[1]

FONTS = ROOT / "design-inputs" / "fonts"
PREVIEW = ROOT / "_preview"

SOURCE = PREVIEW / "hero-static.svg"


def font_face(path, family):
    encoded = base64.b64encode(
        path.read_bytes()
    ).decode("ascii")

    return (
        f"@font-face {{"
        f"font-family: '{family}';"
        f"src: url(data:font/ttf;base64,{encoded}) "
        f"format('truetype');"
        f"font-weight: normal;"
        f"font-style: normal;"
        f"}}"
    )


def fit_size(path, text, start, max_width):
    size = start

    while size > 1:
        font = ImageFont.truetype(str(path), size)

        if font.getlength(text) <= max_width:
            return size

        size -= 1

    return size


def create_preview(display_file, output_name):
    display_path = FONTS / display_file
    body_path = FONTS / "Manrope.ttf"

    svg = SOURCE.read_text(encoding="utf-8")

    css = (
        font_face(display_path, "HeroDisplay")
        + "\n"
        + font_face(body_path, "HeroBody")
    )

    svg = svg.replace(
        "<style>",
        "<style>\n" + css,
        1,
    )

    # Display typography for your name.
    svg = svg.replace(
        'font-family="Georgia, serif"',
        'font-family="HeroDisplay, Georgia, serif"',
        1,
    )

    first_size = fit_size(
        display_path,
        "Naily",
        126,
        510,
    )

    last_size = fit_size(
        display_path,
        "Ashvitha.",
        109,
        510,
    )

    svg = svg.replace(
        'font-size="126"',
        f'font-size="{first_size}"',
        1,
    )

    svg = svg.replace(
        'font-size="109"',
        f'font-size="{last_size}"',
        1,
    )

    # Supporting typography.
    svg = svg.replace(
        'font-family="Georgia, serif"',
        'font-family="HeroBody, Arial, sans-serif"',
    )

    svg = svg.replace(
        'font-family="Arial, sans-serif"',
        'font-family="HeroBody, Arial, sans-serif"',
    )

    output = PREVIEW / output_name

    output.write_text(
        svg,
        encoding="utf-8",
    )

    print(f"Created {output.name}")


create_preview(
    "Gloock.ttf",
    "hero-gloock.svg",
)

create_preview(
    "BodoniModa-Italic.ttf",
    "hero-bodoni.svg",
)