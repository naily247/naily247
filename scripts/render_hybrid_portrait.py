
from pathlib import Path
from collections import defaultdict
from io import BytesIO
from math import sqrt
from base64 import b64encode
from random import Random
import xml.etree.ElementTree as ET

from PIL import (
    Image,
    ImageChops,
    ImageDraw,
    ImageFilter,
)


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "design-inputs" / "portrait.png"

OUTPUT = ROOT / "assets" / "portraits"

PREVIEWS = (
    ROOT / "design-inputs" / "portrait-previews"
)


# ======================================
# ARTWORK RESOLUTION
# ======================================

W = 640
H = 680

COLS = 96
ROWS = 102


# ======================================
# UTILITIES
# ======================================

def clamp(v, low=0.0, high=1.0):

    return max(low, min(high, v))


def smoothstep(a, b, v):

    t = clamp((v - a) / (b - a))

    return t * t * (3 - 2 * t)


def rgb(value):

    return round(
        clamp(value, 0, 255)
    )


# ======================================
# SOURCE PHOTOGRAPH
# ======================================

def load_photo():

    with Image.open(SOURCE) as original:

        if (
            "A" not in original.getbands()
            and "transparency" not in original.info
        ):

            raise ValueError(
                "Use the original transparent portrait PNG."
            )

        image = original.convert("RGBA")

    bounds = image.getchannel("A").getbbox()

    if bounds is None:

        raise ValueError(
            "Portrait is fully transparent."
        )

    x0, y0, x1, y1 = bounds

    person_height = y1 - y0

    # Retain the existing head-and-shoulders framing.

    top = y0 - .013 * person_height
    bottom = y0 + .49 * person_height

    crop_width = (bottom - top) * W / H

    centre = (x0 + x1) / 2

    photo = image.crop((
        round(centre - crop_width / 2),
        round(top),
        round(centre + crop_width / 2),
        round(bottom),
    )).resize(
        (W, H),
        Image.Resampling.LANCZOS,
    )

    # ======================================
    # SILHOUETTE CLEANING
    # ======================================

    alpha = photo.getchannel("A")

    tightened = alpha.filter(
        ImageFilter.MinFilter(7)
    )

    tightened = tightened.point([
        round(
            clamp((v - 25) / 210) * 255
        )
        for v in range(256)
    ])

    tightened = tightened.filter(
        ImageFilter.GaussianBlur(.55)
    )

    photo.putalpha(
        ImageChops.darker(
            alpha,
            tightened,
        )
    )

    return photo


# ======================================
# PHOTOGRAPHIC COLOUR GRADING
# ======================================

def grade(photo, mode):

    graded = Image.new(
        "RGBA",
        photo.size,
    )

    src = photo.load()
    dst = graded.load()

    dark = mode == "dark"

    saturation = .85 if dark else .91

    for y in range(H):

        for x in range(W):

            r, g, b, a = src[x, y]

            if not a:
                continue

            lum = (
                .2126 * r
                + .7152 * g
                + .0722 * b
            )

            shadow = 1 - lum / 255

            # Preserve photographic colours.
            # Avoid converting the entire image to violet.

            rr = lum + (r - lum) * saturation
            gg = lum + (g - lum) * saturation
            bb = lum + (b - lum) * saturation

            lift = (
                6 if dark else 2
            ) * shadow

            # Restrained violet bias within shadows.

            rr += lift + 3 * shadow

            gg += lift - 2 * shadow

            bb += (
                lift
                + (10 if dark else 6) * shadow
            )

            # Burgundy reflection restricted to the
            # lower right area, away from the face.

            reflection = (
                smoothstep(.70, .97, y / H)
                * smoothstep(.62, 1, x / W)
                * shadow
            )

            rr += 18 * reflection
            gg -= 3 * reflection
            bb += 3 * reflection

            dst[x, y] = (
                rgb(rr),
                rgb(gg),
                rgb(bb),
                a,
            )

    return graded


# ======================================
# VECTOR PIXEL SHAPES
# ======================================

def square(cx, cy, side):

    return (
        f"M{cx-side/2:.2f} {cy-side/2:.2f}"
        f"h{side:.2f}"
        f"v{side:.2f}"
        f"h{-side:.2f}Z"
    )


# ======================================
# PHOTOGRAPHIC-TO-PIXEL TRANSITION
# ======================================

def hybrid(graded):

    photo = graded.copy()

    alpha = photo.getchannel("A")

    draw = ImageDraw.Draw(alpha)

    sampled = graded.resize(
        (COLS, ROWS),
        Image.Resampling.BOX,
    )

    # Stable pixel arrangement between both themes.

    rng = Random(247)

    groups = defaultdict(list)

    for row in range(ROWS):

        ny = (row + .5) / ROWS

        for col in range(COLS):

            nx = (col + .5) / COLS

            chance = rng.random()

            motion = rng.random() < .18

            r, g, b, a = sampled.getpixel(
                (col, row)
            )

            # Do not generate floating or contaminated
            # fragments outside the original silhouette.

            if a < 224:
                continue

            # The face remains photographic.
            # Transformation starts near the shoulders.

            edge = abs(2 * nx - 1)

            start = .71 - .10 * edge

            amount = smoothstep(
                start,
                .96,
                ny,
            )

            if chance >= amount:
                continue

            x0 = round(
                col * W / COLS
            )

            x1 = round(
                (col + 1) * W / COLS
            )

            y0 = round(
                row * H / ROWS
            )

            y1 = round(
                (row + 1) * H / ROWS
            )

            # Replace photographic regions with pixels.
            # Do not overlay a grid on the photograph.

            draw.rectangle(
                (
                    x0,
                    y0,
                    x1 - 1,
                    y1 - 1,
                ),
                fill=0,
            )

            size = (
                min(W / COLS, H / ROWS)
                * (.98 - .16 * amount)
                * sqrt(a / 255)
            )

            cx = (
                (col + .5) * W / COLS
            )

            cy = (
                (row + .5) * H / ROWS
            )

            fade = 1 - smoothstep(
                .88,
                1,
                ny,
            )

            # Discrete colour treatment for pixel fragments.
            # The actual photograph is not quantized.

            color = "#" + "".join(
                f"{rgb(round(v / 12) * 12):02X}"
                for v in (r, g, b)
            )

            opacity = round(
                fade * a / 255,
                1,
            )

            if opacity > 0:

                groups[
                    (color, opacity, motion)
                ].append(
                    square(cx, cy, size)
                )

    # ======================================
    # LOWER PORTRAIT DISSOLUTION
    # ======================================

    fade_mask = Image.new(
        "L",
        (W, H),
    )

    fade_draw = ImageDraw.Draw(
        fade_mask
    )

    for y in range(H):

        value = round(
            255 * (
                1 - smoothstep(
                    .88,
                    1,
                    y / H,
                )
            )
        )

        fade_draw.line(
            (0, y, W - 1, y),
            fill=value,
        )

    photo.putalpha(
        ImageChops.multiply(
            alpha,
            fade_mask,
        )
    )

    # Embed the processed photograph directly
    # into the self-contained SVG.

    buffer = BytesIO()

    photo.save(
        buffer,
        format="PNG",
        optimize=True,
    )

    encoded = b64encode(
        buffer.getvalue()
    ).decode("ascii")

    return encoded, groups


# ======================================
# HYBRID SVG
# ======================================

def svg(mode, encoded, groups, preview=False):

    body = [

        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{W}" '
        f'height="{H}" '
        f'viewBox="0 0 {W} {H}">',

        f'<title>Naily Ashvitha - {mode} hybrid portrait</title>',

        """
        <style>

            .hybrid-fragments-live {
                opacity: .92;
            }

            @media (prefers-reduced-motion: no-preference) {

                .hybrid-fragments-live {

                    animation:
                        hybrid-pixel-breathe
                        9s ease-in-out infinite;

                }

            }

            @keyframes hybrid-pixel-breathe {

                0%, 100% {
                    opacity: .78;
                }

                50% {
                    opacity: 1;
                }

            }

        </style>
        """,

    ]

    # Preview backgrounds only.

    if preview:

        background = (
            "#0D0B14"
            if mode == "dark"
            else "#F4F2FA"
        )

        body.append(
            f'<rect '
            f'width="{W}" '
            f'height="{H}" '
            f'fill="{background}"/>'
        )

    # Natural photographic layer.

    body.append(
        f'<image '
        f'x="0" y="0" '
        f'width="{W}" height="{H}" '
        f'href="data:image/png;base64,{encoded}"/>'
    )

    # Separate static and animated pixel fragments.

    for live in (False, True):

        css = (
            ' class="hybrid-fragments-live"'
            if live
            else ""
        )

        body.append(f"<g{css}>")

        for (
            color,
            opacity,
            motion,
        ), paths in sorted(groups.items()):

            if motion != live:
                continue

            body.append(
                f'<path '
                f'd="{"".join(paths)}" '
                f'fill="{color}" '
                f'fill-opacity="{opacity:g}"/>'
            )

        body.append("</g>")

    body.append("</svg>")

    result = "\n".join(body)

    ET.fromstring(result)

    return result


# ======================================
# FILE EXPORT
# ======================================

def write(path, contents):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        contents,
        encoding="utf-8",
    )

    print(
        f"Created: {path.relative_to(ROOT)}"
    )


# ======================================
# MAIN GENERATOR
# ======================================

def main():

    source = load_photo()

    for mode in ("dark", "light"):

        encoded, groups = hybrid(
            grade(source, mode)
        )

        write(
            OUTPUT / f"hybrid-{mode}.svg",
            svg(
                mode,
                encoded,
                groups,
            ),
        )

        write(
            PREVIEWS / f"hybrid-{mode}.svg",
            svg(
                mode,
                encoded,
                groups,
                preview=True,
            ),
        )


if __name__ == "__main__":

    main()
