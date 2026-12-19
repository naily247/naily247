from collections import deque
from html import escape
from io import BytesIO
from pathlib import Path
import argparse
import base64
import shutil

from PIL import Image, ImageFont, ImageOps

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "design-inputs" / "fonts"

COLS, ROWS = 108, 80
DX, DY = 4.3, 6.0

RAMP = ".,:;irsxoa*#%@"

TONES = [
    "#786B8A",
    "#927EAA",
    "#AE98C4",
    "#CDB9DC",
    "#E6DBE8",
    "#FFF1E9",
]

TAGLINE = "Engineering with an eye for experience."
DETAIL = "Full-stack development · Creative interfaces"


# ==========================================
# EMBED OPTIMIZED FONTS
# ==========================================

def embed_font(filename, family, characters, axes=None):

    font = TTFont(FONTS / filename)

    # Convert variable fonts to the desired static instance.
    if "fvar" in font:

        selected = {
            axis.axisTag: min(
                axis.maxValue,
                max(
                    axis.minValue,
                    (axes or {}).get(
                        axis.axisTag,
                        axis.defaultValue,
                    ),
                ),
            )
            for axis in font["fvar"].axes
        }

        font = instantiateVariableFont(
            font,
            selected,
            inplace=True,
        )

    # Retain a copy for accurate text measurements.
    font.flavor = None

    raw = BytesIO()
    font.save(raw)

    raw_data = raw.getvalue()

    # Keep the required characters and font metadata.
    options = subset.Options()
    options.name_IDs = list(range(26))

    subsetter = subset.Subsetter(
        options=options,
    )

    subsetter.populate(text=characters)
    subsetter.subset(font)

    # Compress the embedded font.
    font.flavor = "woff"

    packed = BytesIO()
    font.save(packed)

    encoded = base64.b64encode(
        packed.getvalue()
    ).decode("ascii")

    css = (
        f"@font-face {{"
        f"font-family: '{family}';"
        f"src: url(data:font/woff;base64,{encoded}) "
        f"format('woff');"
        f"font-weight: normal;"
        f"font-style: normal;"
        f"}}"
    )

    font.close()

    return css, raw_data


def fit_size(raw, text, start, width):

    while start > 1:

        font = ImageFont.truetype(
            BytesIO(raw),
            start,
        )

        box = font.getbbox(text)

        if max(
            font.getlength(text),
            box[2] - box[0],
        ) <= width:

            return start

        start -= 1

    return start


# ==========================================
# ASCII PORTRAIT GENERATOR
# ==========================================

def portrait_rows(path):

    image = ImageOps.exif_transpose(
        Image.open(path)
    ).convert("RGBA")

    w, h = image.size

    image = image.crop((
        round(w * .20),
        round(h * .105),
        round(w * .82),
        round(h * .62),
    ))

    image = image.resize(
        (COLS, ROWS),
        Image.Resampling.LANCZOS,
    )

    pixels = image.load()

    def luminance(p):
        return (
            .2126 * p[0]
            + .7152 * p[1]
            + .0722 * p[2]
        )

    candidates = {
        (x, y)
        for y in range(ROWS)
        for x in range(COLS)
        if pixels[x, y][3] < 128
        or (
            max(pixels[x, y][:3])
            - min(pixels[x, y][:3]) < 37
            and luminance(pixels[x, y]) > 75
        )
    }

    background = {
        (x, y)
        for x, y in candidates
        if x in (0, COLS - 1)
        or y in (0, ROWS - 1)
    }

    queue = deque(background)

    while queue:

        x, y = queue.popleft()

        for p in (
            (x - 1, y),
            (x + 1, y),
            (x, y - 1),
            (x, y + 1),
        ):

            if p in candidates and p not in background:

                background.add(p)
                queue.append(p)

    rows = []

    for y in range(ROWS):

        groups = [[] for _ in TONES]

        for x in range(COLS):

            p = pixels[x, y]

            if (x, y) in background or p[3] < 128:
                continue

            value = min(
                1,
                max(0, (luminance(p) - 5) / 185),
            )

            tone = min(
                len(TONES) - 1,
                int(value * len(TONES)),
            )

            # Subtle edge illumination for the silhouette.
            neighbours = (
                (x - 1, y),
                (x + 1, y),
                (x, y - 1),
                (x, y + 1),
            )

            if any(n in background for n in neighbours):
                tone = max(1, tone)

            char = RAMP[
                round(value * (len(RAMP) - 1))
            ]

            groups[tone].append((
                700 + x * DX,
                char,
            ))

        parts = []

        for tone, group in enumerate(groups):

            if not group:
                continue

            xs = " ".join(
                f"{x:.1f}" for x, _ in group
            )

            chars = escape(
                "".join(c for _, c in group)
            )

            parts.append(
                f'<text x="{xs}" '
                f'y="{24 + y * DY:.1f}" '
                f'fill="{TONES[tone]}">'
                f'{chars}</text>'
            )

        if parts:

            rows.append(
                f'<g class="ascii-row" '
                f'style="animation-delay:'
                f'{.55 + y * .019:.3f}s">'
                f'{"".join(parts)}</g>'
            )

    return "\n".join(rows)


# ==========================================
# HERO COMPOSITION
# ==========================================

def render(rows, fonts_css, sizes, static=False):

    (
        first_size,
        last_size,
        tagline_size,
        detail_size,
    ) = sizes

    animation = "" if static else """

    @media (prefers-reduced-motion: no-preference) {

      .eyebrow {
        animation: rise .7s .05s both;
      }

      .first {
        animation: rise .85s .14s both;
      }

      .last {
        animation: rise .9s .32s both;
      }

      .intro {
        animation: rise .8s .82s both;
      }

      .ascii-row {
        animation: appear .42s ease-out both;
      }

      .status {
        animation: pulse 3s ease-in-out infinite;
      }
    }

    @media (prefers-reduced-motion: reduce) {

      .sheen {
        display: none;
      }
    }

    @keyframes rise {

      from {
        opacity: 0;
        transform: translateY(14px);
      }

      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    @keyframes appear {

      from { opacity: 0; }
      to { opacity: 1; }
    }

    @keyframes pulse {

      0%, 100% { opacity: .5; }
      50% { opacity: 1; }
    }
    """

    travel = "" if static else """
    <animateTransform
      attributeName="gradientTransform"
      type="translate"
      values="-230 0;-230 0;650 0;650 0"
      keyTimes="0;.50;.80;1"
      dur="8s"
      begin="1.8s"
      repeatCount="indefinite"
    />
    """

    sheen_first = "" if static else f"""
    <text
      class="sheen"
      x="62"
      y="199"
      font-size="{first_size}"
      font-family="HeroFirst,Georgia,serif"
      fill="url(#sheen)"
    >Naily</text>
    """

    sheen_last = "" if static else f"""
    <text
      class="sheen"
      x="60"
      y="322"
      font-size="{last_size}"
      font-family="HeroLast,Georgia,serif"
      fill="url(#sheen)"
    >Ashvitha.</text>
    """

    return f"""
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 1200 520"
     role="img"
     aria-labelledby="title desc">

  <title id="title">Naily Ashvitha</title>

  <desc id="desc">
    Software engineering undergraduate
    with an animated ASCII portrait.
  </desc>

  <metadata>
    Typography: Bodoni Moda, Gloock and Manrope.
    SIL Open Font License 1.1.
    License notices accompany this asset.
  </metadata>

  <defs>

    <linearGradient id="base"
                    x1="0" y1="0"
                    x2="1" y2="1">

      <stop stop-color="#090A10"/>
      <stop offset="1" stop-color="#171321"/>

    </linearGradient>

    <radialGradient id="violet">

      <stop stop-color="#7657A6"
            stop-opacity=".28"/>

      <stop offset="1"
            stop-color="#7657A6"
            stop-opacity="0"/>

    </radialGradient>

    <radialGradient id="teal">

      <stop stop-color="#174E50"
            stop-opacity=".30"/>

      <stop offset="1"
            stop-color="#174E50"
            stop-opacity="0"/>

    </radialGradient>

    <radialGradient id="wine">

      <stop stop-color="#722F43"
            stop-opacity=".22"/>

      <stop offset="1"
            stop-color="#722F43"
            stop-opacity="0"/>

    </radialGradient>

    <linearGradient id="name">

      <stop stop-color="#F0E9E4"/>

      <stop offset=".62"
            stop-color="#D9C9EB"/>

      <stop offset="1"
            stop-color="#A88CD1"/>

    </linearGradient>

    <linearGradient
      id="sheen"
      gradientUnits="userSpaceOnUse"
      x1="0" y1="0"
      x2="190" y2="0"
      gradientTransform="translate(-230 0)"
    >

      <stop stop-color="#FFF8E7"
            stop-opacity="0"/>

      <stop offset=".42"
            stop-color="#FFF8E7"
            stop-opacity=".08"/>

      <stop offset=".52"
            stop-color="#FFF8E7"
            stop-opacity=".75"/>

      <stop offset=".65"
            stop-color="#FFF8E7"
            stop-opacity=".10"/>

      <stop offset="1"
            stop-color="#FFF8E7"
            stop-opacity="0"/>

      {travel}

    </linearGradient>

    <linearGradient id="fade"
                    x1="0" y1="0"
                    x2="0" y2="1">

      <stop stop-color="white"/>
      <stop offset=".84" stop-color="white"/>
      <stop offset="1" stop-color="black"/>

    </linearGradient>

    <mask id="portrait-fade"
          maskUnits="userSpaceOnUse"
          x="640" y="0"
          width="560" height="520">

      <rect x="640"
            width="560"
            height="520"
            fill="url(#fade)"/>

    </mask>

    <clipPath id="frame">

      <rect width="1200"
            height="520"
            rx="18"/>

    </clipPath>

  </defs>

  <style>

    {fonts_css}

    {animation}

  </style>


  <g clip-path="url(#frame)">

    <!-- Canvas and ambient light -->

    <rect width="1200"
          height="520"
          fill="url(#base)"/>

    <circle cx="925"
            cy="222"
            r="300"
            fill="url(#violet)"/>

    <circle cx="1120"
            cy="493"
            r="250"
            fill="url(#teal)"/>

    <circle cx="70"
            cy="505"
            r="250"
            fill="url(#wine)"/>

    <ellipse cx="925"
             cy="254"
             rx="245"
             ry="218"
             stroke="#9B81BA"
             stroke-opacity=".19"
             stroke-dasharray="2 7"
             fill="none"/>

    <path d="M625 49 V471"
          stroke="#B19AD7"
          stroke-opacity=".17"/>


    <!-- Professional identity -->

    <g class="eyebrow"
       font-family="Menlo,monospace"
       font-size="15"
       letter-spacing="1.3"
       fill="#BEB2D3">

      <circle class="status"
              cx="70"
              cy="65"
              r="5"
              fill="#79B4AA"/>

      <text x="86" y="70">
        SOFTWARE ENGINEERING UNDERGRADUATE
      </text>

    </g>


    <!-- First name: Bodoni Moda Italic -->

    <g class="first">

      <text x="62"
            y="199"
            font-size="{first_size}"
            font-family="HeroFirst,Georgia,serif"
            fill="#F0E9E4">Naily</text>

      {sheen_first}

    </g>


    <!-- Surname: Gloock -->

    <g class="last">

      <text x="60"
            y="322"
            font-size="{last_size}"
            font-family="HeroLast,Georgia,serif"
            fill="url(#name)">Ashvitha.</text>

      {sheen_last}

    </g>


    <!-- Supporting information -->

    <g class="intro"
       font-family="HeroBody,Arial,sans-serif">

      <path d="M68 358 H560"
            stroke="#9B81BA"
            stroke-opacity=".63"/>

      <text x="68"
            y="395"
            font-size="{tagline_size}"
            fill="#F0E9E4">{escape(TAGLINE)}</text>

      <text x="68"
            y="432"
            font-size="{detail_size}"
            fill="#A5D0C7">{escape(DETAIL)}</text>

    </g>


    <!-- ASCII artwork -->

    <g font-family="Menlo,monospace"
       font-size="7.1"
       mask="url(#portrait-fade)">

      {rows}

    </g>

  </g>


  <!-- Outer border -->

  <rect x=".5"
        y=".5"
        width="1199"
        height="519"
        rx="17.5"
        fill="none"
        stroke="#4B3D59"/>

</svg>
"""


# ==========================================
# GENERATE HERO AND LICENSES
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--image",
        type=Path,
        default=ROOT / "design-inputs/portrait.png",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "_preview",
    )

    args = parser.parse_args()

    css1, raw1 = embed_font(
        "BodoniModa-Italic.ttf",
        "HeroFirst",
        "Naily",
        {
            "wght": 550,
            "opsz": 30,
        },
    )

    css2, raw2 = embed_font(
        "Gloock.ttf",
        "HeroLast",
        "Ashvitha.",
    )

    css3, raw3 = embed_font(
        "Manrope.ttf",
        "HeroBody",
        TAGLINE + DETAIL,
        {
            "wght": 450,
        },
    )

    sizes = (
        fit_size(raw1, "Naily", 126, 510),
        fit_size(raw2, "Ashvitha.", 109, 510),
        fit_size(raw3, TAGLINE, 26, 492),
        fit_size(raw3, DETAIL, 18, 492),
    )

    rows = portrait_rows(args.image)

    args.output.mkdir(
        parents=True,
        exist_ok=True,
    )

    fonts_css = "\n".join((
        css1,
        css2,
        css3,
    ))

    (args.output / "hero.svg").write_text(
        render(
            rows,
            fonts_css,
            sizes,
        ),
        encoding="utf-8",
    )

    (args.output / "hero-static.svg").write_text(
        render(
            rows,
            fonts_css,
            sizes,
            static=True,
        ),
        encoding="utf-8",
    )

    licenses = args.output / "licenses"

    licenses.mkdir(exist_ok=True)

    for name in (
        "BodoniModa-LICENSE.txt",
        "Gloock-LICENSE.txt",
        "Manrope-LICENSE.txt",
    ):

        shutil.copyfile(
            FONTS / name,
            licenses / name,
        )

    print("Created final hero previews and font license copies.")

    print(
        "Name and supporting font sizes:",
        sizes,
    )


if __name__ == "__main__":
    main()