from pathlib import Path
from collections import Counter
from datetime import date, timedelta
from html import escape

import argparse
import base64
import calendar
import math
import re
import string

from generate_activity import fetch_data, demo_data
from studio_activity import write_snapshot


ROOT = Path(__file__).resolve().parents[1]

W = 1200

C = {
    "bg": "#0B0D13",
    "text": "#F0E9E4",
    "muted": "#B8AFCA",
    "teal": "#A5D0C7",
    "purple": "#B39ADA",
    "gold": "#E8CFAF",
    "line": "#393347",
}

LEVELS = [
    "#202930",
    "#244C4D",
    "#327776",
    "#56A499",
    "#A1D8C4",
]

ANIM = """
@media (prefers-reduced-motion: no-preference) {

  .cell {
    animation: reveal .45s ease-out both;
  }

  .bar {
    animation: grow .8s cubic-bezier(.2,.8,.2,1) both;
    transform-box: fill-box;
    transform-origin: center bottom;
  }
}

@keyframes reveal {

  from {
    opacity: 0;
    transform: translateY(5px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes grow {

  from {
    transform: scaleY(0);
  }

  to {
    transform: scaleY(1);
  }
}
"""


# ==========================================
# REUSABLE DASHBOARD FONTS
# ==========================================

def prepare_fonts(folder):

    from render_hero import embed_font

    folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    chars = (
        string.ascii_letters
        + string.digits
        + string.punctuation
        + " ·—–"
    )

    configurations = (
        (
            "Gloock.ttf",
            "DashTitle",
            {},
            "display.woff",
        ),
        (
            "Manrope.ttf",
            "DashBody",
            {"wght": 450},
            "body.woff",
        ),
    )

    for filename, family, axes, output in configurations:

        css, _ = embed_font(
            filename,
            family,
            chars,
            axes,
        )

        encoded = re.search(
            r"base64,([^)]*)",
            css,
        ).group(1)

        (folder / output).write_bytes(
            base64.b64decode(encoded)
        )


def font_css(folder):

    parts = []

    for family, filename in (
        ("DashTitle", "display.woff"),
        ("DashBody", "body.woff"),
    ):

        encoded = base64.b64encode(
            (folder / filename).read_bytes()
        ).decode("ascii")

        parts.append(
            f"@font-face {{"
            f"font-family: '{family}';"
            f"src: url(data:font/woff;base64,{encoded}) "
            f"format('woff');"
            f"}}"
        )

    return "\n".join(parts)


# ==========================================
# SHARED SVG UTILITIES
# ==========================================

def text(
    x,
    y,
    value,
    size=16,
    color="text",
    family="DashBody",
    extra="",
):

    return (
        f'<text x="{x:.1f}" '
        f'y="{y:.1f}" '
        f'font-size="{size}" '
        f'font-family="{family},Arial,sans-serif" '
        f'fill="{C.get(color, color)}" '
        f'{extra}>'
        f'{escape(str(value))}</text>'
    )


def start(
    height,
    title,
    description,
    css,
    demo,
    accent,
):

    label = (
        "SAMPLE DATA · LOCAL DESIGN PREVIEW"
        if demo else ""
    )

    return [

        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {W} {height}" '
        f'role="img" aria-labelledby="title desc">',

        f'<title id="title">{escape(title)}</title>',

        f'<desc id="desc">'
        f'{escape(description)}</desc>',

        '<metadata>'
        'Typography: Gloock and Manrope. '
        'SIL Open Font License 1.1. '
        'License notices accompany these assets.'
        '</metadata>',

        f'<defs>'
        f'<radialGradient id="ambient">'
        f'<stop stop-color="{accent}" '
        f'stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{accent}" '
        f'stop-opacity="0"/>'
        f'</radialGradient>'
        f'<clipPath id="frame">'
        f'<rect width="{W}" height="{height}" rx="18"/>'
        f'</clipPath>'
        f'</defs>',

        f'<style>{css}\n{ANIM}</style>',

        f'<g clip-path="url(#frame)">'
        f'<rect width="{W}" height="{height}" '
        f'fill="{C["bg"]}"/>'
        f'<circle cx="1050" cy="35" r="320" '
        f'fill="url(#ambient)"/>'
        f'</g>',

        f'<rect x=".5" y=".5" '
        f'width="{W - 1}" height="{height - 1}" '
        f'rx="17.5" fill="none" stroke="#3A3447"/>',

        text(
            44, 55, title,
            39, family="DashTitle",
        ),

        text(
            44, 83, description,
            17, "muted",
        ),

        text(
            1156, 43, label,
            13, "gold",
            extra='text-anchor="end"',
        ),
    ]


def normalize(days):

    by_date = {
        date.fromisoformat(d["date"]):
        max(0, int(d["count"]))
        for d in days
    }

    if not by_date:
        raise ValueError("No calendar data returned")

    return dict(sorted(by_date.items()))


# ==========================================
# ACTIVITY ATLAS
# ==========================================

def atlas(data, css, demo):

    first, last = min(data), max(data)

    start_day = first - timedelta(
        days=(first.weekday() + 1) % 7
    )

    weeks = (last - start_day).days // 7 + 1

    step = min(22, 1060 / weeks)
    cell = step - 3.4

    x0, y0 = 89, 130

    peak = max(data.values())

    svg = start(
        332,
        "Activity atlas",
        "Daily contribution calendar · one cell per day",
        css,
        demo,
        "#174E50",
    )

    # Calendar month labels.

    for d in data:
        i = (d - start_day).days // 7

        if d.day == 1 or (d == first and d.day <= 20):
            svg.append(
                text(
                    x0 + i * step,
                    116,
                    calendar.month_abbr[d.month],
                    13,
                    "muted",
                )
            )

            

    # Weekday labels.

    for label, row in (
        ("Mon", 1),
        ("Wed", 3),
        ("Fri", 5),
    ):

        svg.append(
            text(
                72,
                y0 + row * step + cell * .76,
                label,
                12,
                "muted",
                extra='text-anchor="end"',
            )
        )

    # Contribution cells.

    for d, count in data.items():

        offset = (d - start_day).days

        col, row = divmod(offset, 7)

        level = (
            0 if not count
            else min(
                4,
                math.ceil(4 * count / max(1, peak)),
            )
        )

        svg.append(
            f'<rect class="cell" '
            f'x="{x0 + col * step:.1f}" '
            f'y="{y0 + row * step:.1f}" '
            f'width="{cell:.1f}" '
            f'height="{cell:.1f}" '
            f'rx="2.8" '
            f'fill="{LEVELS[level]}" '
            f'style="animation-delay:'
            f'{.12 + col * .019 + row * .018:.3f}s">'
            f'<title>{d.isoformat()}: '
            f'{count} contributions</title>'
            f'</rect>'
        )

    # Date range and intensity legend.

    svg.append(
        text(
            44,
            292,
            f"{first.strftime('%b %d, %Y')} — "
            f"{last.strftime('%b %d, %Y')}",
            15,
            "muted",
        )
    )

    svg.append(
        text(837, 292, "Less", 13, "muted")
    )

    for i, color in enumerate(LEVELS):

        svg.append(
            f'<rect x="{881 + i * 33}" '
            f'y="278" width="26" height="17" '
            f'rx="3" fill="{color}"/>'
        )

    svg.append(
        text(1056, 292, "More", 13, "muted")
    )

    svg.append(
        text(
            1156,
            315,
            "Intensity relative to peak day",
            11,
            "muted",
            extra='text-anchor="end"',
        )
    )

    svg.append("</svg>")

    return "\n".join(svg)


# ==========================================
# REAL ACTIVITY METRICS
# ==========================================

def longest_streak(data):

    longest = 0
    running = 0
    previous = None

    for d, count in data.items():

        if count > 0:

            running = (
                running + 1
                if previous is not None
                and (d - previous).days == 1
                else 1
            )

            longest = max(
                longest,
                running,
            )

        else:

            running = 0

        previous = d

    return longest


# ==========================================
# ENGINEERING RHYTHM
# ==========================================

def rhythm(data, metrics, css, demo):

    monthly = Counter()

    for d, count in data.items():

        monthly[
            (d.year, d.month)
        ] += count

    months = sorted(monthly)

    peak = max(
        monthly.values(),
        default=0,
    )

    svg = start(
        382,
        "Engineering rhythm",
        "Monthly contributions · boundary months may be partial",
        css,
        demo,
        "#7657A6",
    )

    # Chart and statistics divider.

    svg.append(
        f'<path d="M760 106V347" '
        f'stroke="{C["line"]}"/>'
    )

    x0 = 53

    step = 680 / max(1, len(months))

    bar_width = min(
        33,
        step - 11,
    )

    baseline = 293
    top = 123

    # Subtle chart grid.

    for i in range(4):

        y = (
            baseline
            - (baseline - top) * i / 3
        )

        svg.append(
            f'<path d="M44 {y:.1f}H734" '
            f'stroke="{C["line"]}" '
            f'stroke-opacity=".7" '
            f'stroke-dasharray="2 5"/>'
        )

    # Monthly bars.

    for i, key in enumerate(months):

        year, month = key

        count = monthly[key]

        x = (
            x0
            + i * step
            + (step - bar_width) / 2
        )

        height = (
            (baseline - top)
            * count
            / max(1, peak)
        )

        best = (
            count == peak
            and peak > 0
        )

        color = (
            "#C9AEE8"
            if best else "#66558E"
        )

        if count:

            svg.append(
                f'<rect class="bar" '
                f'x="{x:.1f}" '
                f'y="{baseline - height:.1f}" '
                f'width="{bar_width:.1f}" '
                f'height="{height:.1f}" '
                f'rx="4" fill="{color}" '
                f'style="animation-delay:'
                f'{.22 + i * .075:.2f}s">'
                f'<title>{calendar.month_name[month]} '
                f'{year}: {count} contributions</title>'
                f'</rect>'
            )

        svg.append(
            text(
                x + bar_width / 2,
                316,
                calendar.month_abbr[month],
                13,
                "muted",
                extra='text-anchor="middle"',
            )
        )

        if i == 0 or i == len(months) - 1:

            svg.append(
                text(
                    x + bar_width / 2,
                    335,
                    str(year),
                    11,
                    "muted",
                    extra='text-anchor="middle"',
                )
            )

        svg.append(
            text(
                x + bar_width / 2,
                baseline - height - 8,
                str(count),
                13,
                "gold" if best else "muted",
                extra='text-anchor="middle"',
            )
        )

    svg.append(
        text(
            44, 360,
            "Highest month highlighted",
            13, "muted",
        )
    )

    # Derived metrics and public repository statistics.

    total = sum(data.values())

    active = sum(
        count > 0
        for count in data.values()
    )

    items = [
        (f"{total:,}", "CONTRIBUTIONS"),
        (str(active), "ACTIVE DAYS"),
        (f"{longest_streak(data)}d", "LONGEST STREAK"),
        (str(max(data.values())), "PEAK DAY"),
        (metrics.get("repos", "—"), "PUBLIC REPOS"),
        (metrics.get("stars", "—"), "REPO STARS"),
    ]

    for i, (value, label) in enumerate(items):

        x = 790 + (i % 2) * 184
        y = 137 + (i // 2) * 78

        svg.append(
            text(
                x, y, value, 33,
                "text",
                family="DashTitle",
            )
        )

        svg.append(
            text(
                x, y + 23,
                label,
                12,
                "teal",
            )
        )

    svg.append(
        text(
            790,
            360,
            "Counts reflect accessible GitHub data",
            12,
            "muted",
        )
    )

    svg.append("</svg>")

    return "\n".join(svg)


# ==========================================
# GENERATION ENTRY POINT
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Local sample preview; never writes public assets",
    )

    parser.add_argument(
        "--snapshot-only",
        action="store_true",
        help="Refresh live activity data without legacy artwork",
    )

    args = parser.parse_args()

    if args.demo and args.snapshot_only:
        parser.error("--demo and --snapshot-only cannot be combined")


    if args.demo:

        out = ROOT / "_preview" / "dashboard"

        fonts = out / "fonts"

        prepare_fonts(fonts)

        days, metrics = demo_data()

    else:

        out = ROOT / "assets"

        fonts = out / "fonts"

        days, metrics = fetch_data()

    out.mkdir(
        parents=True,
        exist_ok=True,
    )

    data = normalize(days)

    css = font_css(fonts)

    if not args.demo:

        write_snapshot(
            ROOT / "assets",
            data,
            metrics,
        )

    if args.snapshot_only:
        print("Live activity snapshot refreshed.")
        return

    (out / "activity-atlas.svg").write_text(
        atlas(data, css, args.demo),
        encoding="utf-8",
    )

    (out / "engineering-rhythm.svg").write_text(
        rhythm(data, metrics, css, args.demo),
        encoding="utf-8",
    )

    print("Created dashboard:", out)


if __name__ == "__main__":
    main()
