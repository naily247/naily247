from pathlib import Path
from datetime import date, timedelta
from collections import Counter
from html import escape

import calendar
import json
import math
import re
import xml.etree.ElementTree as ET

from studio_material import brand_ink


# ==========================================
# LIVE ACTIVITY SNAPSHOT
# ==========================================

def write_snapshot(assets, data, metrics):

    path = Path(assets) / "studio" / "activity-data.json"

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    payload = {

        "days": [
            {
                "date": day.isoformat(),
                "count": count,
            }
            for day, count in data.items()
        ],

        "metrics": metrics,
    }

    path.write_text(
        json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


# ==========================================
# READ EXISTING REAL ACTIVITY
# ==========================================

def read_activity(assets):

    assets = Path(assets)

    snapshot = (
        assets
        / "studio"
        / "activity-data.json"
    )

    if snapshot.exists():

        payload = json.loads(
            snapshot.read_text(encoding="utf-8")
        )

        days = {

            date.fromisoformat(item["date"]):

            max(0, int(item["count"]))

            for item in payload["days"]
        }

        if not days:
            raise ValueError("Empty activity snapshot")

        return (
            dict(sorted(days.items())),
            payload["metrics"],
        )


    # Bootstrap from existing generated artwork.
    # No invented statistics or sample data.

    atlas = ET.parse(
        assets / "activity-atlas.svg"
    ).getroot()

    days = {}

    for element in atlas.iter():

        tag = element.tag.rsplit("}", 1)[-1]

        if tag == "text":

            label = "".join(
                element.itertext()
            ).strip()

            if "SAMPLE DATA" in label.upper():

                raise ValueError(
                    "Refusing to publish sample data"
                )

        if tag != "title":
            continue

        value = "".join(
            element.itertext()
        ).strip()

        match = re.fullmatch(

            r"(\d{4}-\d{2}-\d{2}):"
            r"\s*(\d+)\s+contributions?",

            value,
        )

        if match:

            days[
                date.fromisoformat(match.group(1))
            ] = int(match.group(2))


    if not days:

        raise ValueError(
            "No real contribution data found"
        )


    rhythm = ET.parse(
        assets / "engineering-rhythm.svg"
    ).getroot()

    labels = [

        "".join(element.itertext()).strip()

        for element in rhythm.iter()

        if element.tag.rsplit("}", 1)[-1] == "text"
    ]

    metrics = {}

    for key, label in (

        ("repos", "PUBLIC REPOS"),

        ("stars", "REPO STARS"),

    ):

        metrics[key] = "—"

        if label in labels:

            index = labels.index(label)

            if index > 0:

                metrics[key] = labels[index - 1]

    return (
        dict(sorted(days.items())),
        metrics,
    )


# ==========================================
# VISUAL PALETTES
# ==========================================

ACTIVITY = {

    "dark": {

        "levels": [
            "#473C55",
            "#675371",
            "#9473A2",
            "#CB82AC",
            "#FF315D",
        ],

        "bar_top": "#B8AFCC",
        "bar_bottom": "#514461",

        "peak_top": "#FF315D",
        "peak_bottom": "#75243F",

        "accent": "#FF315D",

    },

    "light": {

        "levels": [
            "#D6CEE1",
            "#B8AFCC",
            "#9A86AF",
            "#B85D83",
            "#B20C47",
        ],

        "bar_top": "#8B7AAB",
        "bar_bottom": "#B8AFCC",

        "peak_top": "#B20C47",
        "peak_bottom": "#DBA2B8",

        "accent": "#B20C47",

    },
}


# ==========================================
# REAL ACTIVITY CALCULATIONS
# ==========================================

def streak(days):

    longest = 0
    running = 0
    previous = None

    for day, count in days.items():

        if count > 0:

            if (
                previous is not None

                and (day - previous).days == 1
            ):

                running += 1

            else:

                running = 1

            longest = max(
                longest,
                running,
            )

        else:

            running = 0

        previous = day

    return longest


# ==========================================
# ANIMATION & CHART DEFINITIONS
# ==========================================

from studio_activity_motion import (
    motion_css,
    draw_corridors,
    draw_chart_pulse,
    draw_language_signal,
    draw_legend_pulse,
)


def definitions(add, colours):

    add(f"""

    <defs>

        <linearGradient
            id="activity-v2-bar"
            x1="0%" y1="100%"
            x2="0%" y2="0%">

            <stop
                stop-color="{colours['bar_bottom']}"/>

            <stop
                offset="1"
                stop-color="{colours['bar_top']}"/>

        </linearGradient>


        <linearGradient
            id="activity-v2-peak"
            x1="0%" y1="100%"
            x2="0%" y2="0%">

            <stop
                stop-color="{colours['peak_bottom']}"/>

            <stop
                offset="1"
                stop-color="{colours['peak_top']}"/>

        </linearGradient>

    </defs>

    <style>

        @keyframes studioActivityReveal {{

            from {{
                opacity: .25;
            }}

            to {{
                opacity: 1;
            }}

        }}

        @media (prefers-reduced-motion: no-preference) {{

            .studio-activity-cell {{

                animation:
                    studioActivityReveal
                    .65s ease-out both;

            }}

            .studio-activity-bar {{

                animation:
                    studioActivityReveal
                    .9s ease-out both;

            }}

        }}

    </style>

    """)


# ==========================================
# LUMINOUS CONTRIBUTION ATLAS
# ==========================================

def draw_atlas(
    mode,
    y,
    days,
    add,
    text,
    surface,
    colours,
):

    first = min(days)
    last = max(days)

    start = first - timedelta(
        days=(first.weekday() + 1) % 7
    )

    weeks = (
        (last - start).days // 7 + 1
    )

    step = min(
        19.6,
        1020 / weeks,
    )

    cell = step - 3

    peak = max(days.values())

    add(
        surface(
            mode,
            "activity-atlas-v2",
            y,
            344,
        )
    )

    text(
        70, y + 52,
        "Activity atlas",
        39,
        title=True,
    )

    text(
        70, y + 82,
        "Daily contribution calendar",
        19,
        "muted",
    )

    x0 = 108
    y0 = y + 139

    previous_month = None


    # Month labels.

    for day in days:

        month_key = (
            day.year,
            day.month,
        )

        if month_key != previous_month:

            index = (
                (day - start).days // 7
            )

            text(
                x0 + index * step,
                y + 120,
                calendar.month_abbr[day.month],
                13,
                "muted",
            )

            previous_month = month_key


    # Weekday labels.

    for row, label in (

        (1, "Mon"),

        (3, "Wed"),

        (5, "Fri"),

    ):

        text(
            94,
            y0 + row * step + cell * .77,
            label,
            12,
            "muted",
            anchor="end",
        )


    # Real contribution matrix.

    for day, count in days.items():

        column, row = divmod(
            (day - start).days,
            7,
        )

        level = (

            0 if count == 0

            else min(
                4,
                math.ceil(
                    4 * count / max(1, peak)
                ),
            )
        )

        colour = colours["levels"][level]

        x = x0 + column * step
        py = y0 + row * step

        delay = (
            column * .018
            + row * .012
        )

        # Illumination for high activity cells.

        if level == 4:

            add(
                f'<rect '
                f'x="{x:.2f}" y="{py:.2f}" '
                f'width="{cell:.2f}" '
                f'height="{cell:.2f}" '
                f'fill="none" '
                f'stroke="{colour}" '
                f'stroke-width="3" '
                f'opacity=".14"/>'
            )

        animation = (

            f'class="studio-activity-cell" '
            f'style="animation-delay:{delay:.3f}s" '

            if count > 0 else ""
        )

        add(
            f'<rect {animation}'
            f'x="{x:.2f}" y="{py:.2f}" '
            f'width="{cell:.2f}" '
            f'height="{cell:.2f}" '
            f'rx="1.3" '
            f'fill="{colour}">'
            f'<title>{day.isoformat()}: '
            f'{count} contributions</title>'
            f'</rect>'
        )


    draw_corridors(add, mode, x0, y0, step, cell, weeks)

    # Dates and intensity legend.

    text(
        70,
        y + 307,
        f"{first.strftime('%b %d, %Y')} — "
        f"{last.strftime('%b %d, %Y')}",
        15,
        "muted",
    )

    text(
        830,
        y + 307,
        "Less",
        13,
        "muted",
    )

    for index, colour in enumerate(
        colours["levels"]
    ):

        add(
            f'<rect '
            f'x="{875 + index * 29}" '
            f'y="{y+293}" '
            f'width="23" height="16" '
            f'rx="1" fill="{colour}"/>'
        )

    text(
        1033,
        y + 307,
        "More",
        13,
        "muted",
    )

    text(
        1130,
        y + 329,
        "Intensity relative to peak day",
        11,
        "muted",
        anchor="end",
    )

    return y + 380


# ==========================================
# MONTHLY ENGINEERING RHYTHM
# ==========================================

def draw_rhythm(
    mode,
    y,
    days,
    metrics,
    add,
    text,
    surface,
    colours,
    palette,
):

    monthly = Counter()

    for day, count in days.items():

        monthly[
            (day.year, day.month)
        ] += count

    months = sorted(monthly)

    peak = max(
        monthly.values(),
        default=0,
    )

    limit = max(
        4,
        math.ceil(peak / 4) * 4,
    )

    add(
        surface(
            mode,
            "activity-rhythm-v2",
            y,
            398,
        )
    )

    text(
        70, y + 52,
        "Engineering rhythm",
        39,
        title=True,
    )

    text(
        70, y + 82,
        "Monthly contributions · boundary months may be partial",
        17,
        "muted",
    )

    x0 = 117
    width = 610

    step = width / len(months)

    bar_width = min(
        29,
        step * .58,
    )

    top = y + 128
    baseline = y + 295

    chart_height = baseline - top


    # Calibrated grid and axis.

    for index in range(5):

        value = (
            limit * index // 4
        )

        gy = (
            baseline
            - chart_height * value / limit
        )

        text(
            103,
            gy + 4,
            str(value),
            12,
            "muted",
            anchor="end",
        )

        add(
            f'<path '
            f'd="M116 {gy:.2f}H730" '
            f'stroke="{palette["line"]}" '
            f'stroke-width=".7" '
            f'stroke-dasharray="2 5" '
            f'opacity=".65" '
            f'fill="none"/>'
        )



    # RHYTHM MOTION V3

    add("""
    <style>

        @keyframes rhythmBarRise {
            from {
                transform: scaleY(0);
                opacity: .4;
            }
            to {
                transform: scaleY(1);
                opacity: 1;
            }
        }

        @keyframes rhythmInteriorSignal {
            0%, 8% {
                transform: translateY(0);
                opacity: 0;
            }
            16% {
                opacity: .65;
            }
            48% {
                transform: translateY(var(--travel));
                opacity: .5;
            }
            58%, 100% {
                transform: translateY(var(--travel));
                opacity: 0;
            }
        }

        @keyframes rhythmValueReveal {
            from {
                opacity: 0;
            }
            to {
                opacity: 1;
            }
        }

        @keyframes languageStripReveal {
            from {
                transform: scaleX(0);
            }
            to {
                transform: scaleX(1);
            }
        }

        @media (prefers-reduced-motion: no-preference) {

            .rhythm-grow-v3 {
                transform-box: fill-box;
                transform-origin: center bottom;

                animation:
                    rhythmBarRise
                    1.15s
                    cubic-bezier(.22, 1, .36, 1)
                    var(--delay)
                    both;
            }

            .rhythm-value-v3 {
                animation:
                    rhythmValueReveal
                    .55s ease
                    var(--delay)
                    both;
            }

            .rhythm-interior-v3 {
                animation:
                    rhythmInteriorSignal
                    var(--duration)
                    ease-in-out
                    var(--phase)
                    infinite;
            }

            .language-strip-v3 {
                transform-box: fill-box;
                transform-origin: left center;

                animation:
                    languageStripReveal
                    1.7s
                    cubic-bezier(.22, 1, .36, 1)
                    .3s
                    both;
            }

        }

    </style>
    """)

    # Illuminated monthly columns.

    for index, key in enumerate(months):

        year, month = key
        count = monthly[key]

        height = (
            chart_height * count / limit
        )

        x = (
            x0 + index * step
            + (step - bar_width) / 2
        )

        best = (
            count == peak and count > 0
        )

        gradient = (

            "activity-v2-peak"

            if best

            else "activity-v2-bar"
        )

        if count > 0:

            delay = .18 + index * .085

            add(
                f'<g class="rhythm-grow-v3" '
                f'style="--delay:{delay:.3f}s">'
            )

            add(
                f'<rect '
                f'class="studio-activity-bar" '
                f'x="{x:.2f}" '
                f'y="{baseline-height:.2f}" '
                f'width="{bar_width:.2f}" '
                f'height="{height:.2f}" '
                f'rx="1.8" '
                f'fill="url(#{gradient})" '
                f'style="animation-delay:'
                f'{index*.075:.3f}s">'
                f'<title>'
                f'{calendar.month_name[month]} '
                f'{year}: {count} contributions'
                f'</title>'
                f'</rect>'
            )

            draw_chart_pulse(
                add, mode, x, baseline-height,
                bar_width, index, best,
            )

            if best:

                add(
                    f'<path '
                    f'd="M{x:.2f} '
                    f'{baseline-height:.2f} '
                    f'h{bar_width:.2f}" '
                    f'stroke="{colours["accent"]}" '
                    f'stroke-width="4" '
                    f'opacity=".20"/>'
                )



            # Decorative signal inside the real bar.

            if height >= 6:

                band = min(7, height * .24)

                travel = -(height - band)

                ink = (
                    "#FFFFFF"
                    if mode == "dark"
                    else "#30243F"
                )

                duration = 4.8 + (index % 5) * .73
                phase = -(index * 1.137 % duration)

                add(
                    f'<rect '
                    f'class="rhythm-interior-v3" '
                    f'x="{x + 1:.2f}" '
                    f'y="{baseline-band:.2f}" '
                    f'width="{max(1, bar_width-2):.2f}" '
                    f'height="{band:.2f}" '
                    f'fill="{ink}" opacity="0" '
                    f'pointer-events="none" '
                    f'style="--travel:{travel:.2f}px;'
                    f'--duration:{duration:.2f}s;'
                    f'--phase:{phase:.2f}s"/>'
                )

            add('</g>')

        add(
            f'<g class="rhythm-value-v3" '
            f'style="--delay:{.85 + index*.085:.3f}s">'
        )

        text(
            x + bar_width / 2,
            baseline - height - 9,
            str(count),
            13,
            "rose" if best else "muted",
            anchor="middle",
        )

        add('</g>')

        text(
            x + bar_width / 2,
            baseline + 23,
            calendar.month_abbr[month],
            13,
            "muted",
            anchor="middle",
        )

        if index in (0, len(months) - 1):

            text(
                x + bar_width / 2,
                baseline + 40,
                str(year),
                11,
                "muted",
                anchor="middle",
            )


    text(
        70,
        y + 371,
        "Highest month illuminated",
        14,
        "muted",
    )


    # Statistics divider.

    add(
        f'<path '
        f'd="M758 {y+109}V{y+355}" '
        f'stroke="{palette["line"]}" '
        f'opacity=".7"/>'
    )


    items = [

        (
            f"{sum(days.values()):,}",
            "CONTRIBUTIONS",
        ),

        (
            str(sum(c > 0 for c in days.values())),
            "ACTIVE DAYS",
        ),

        (
            f"{streak(days)}d",
            "LONGEST STREAK",
        ),

        (
            str(max(days.values())),
            "PEAK DAY",
        ),

        (
            metrics.get("repos", "—"),
            "PUBLIC REPOS",
        ),

        (
            metrics.get("stars", "—"),
            "REPO STARS",
        ),

    ]


    for index, (value, label) in enumerate(items):

        x = 790 + (index % 2) * 172

        py = y + 151 + (index // 2) * 83

        add(
            f'<g class="activity-metric-motion" '
            f'style="animation-delay:{.35+index*.11:.2f}s">'
        )
        text(
            x,
            py,
            str(value),
            40,
            title=True,
        )
        add("</g>")

        text(
            x,
            py + 24,
            label,
            11,
            "muted",
            tracking=.5,
        )

    text(
        790,
        y + 371,
        "Accessible GitHub data",
        12,
        "muted",
    )

    return y + 434


# ==========================================
# REPOSITORY LANGUAGE DISTRIBUTION
# ==========================================

def draw_languages(
    mode,
    y,
    metrics,
    add,
    text,
    surface,
):

    languages = [

        item

        for item in metrics.get(
            "languages",
            [],
        )

        if item["count"] > 0
    ]

    # No invented language information.
    # This section appears after live refresh.

    if not languages:

        return y


    total = sum(
        item["count"]
        for item in languages
    )

    row_count = math.ceil(
        len(languages) / 3
    )

    height = 192 + row_count * 44

    add(
        surface(
            mode,
            "activity-languages-v2",
            y,
            height,
        )
    )

    text(
        70,
        y + 52,
        "Repository languages",
        39,
        title=True,
    )

    text(
        70,
        y + 82,
        "Primary language of each owned public repository",
        18,
        "muted",
    )


    # Proportional distribution strip.

    x = 70

    colours = []

    add('<g class="language-strip-v3">')

    for item in languages:

        colour = (
            item.get("color")
            or "#6B5F84"
        )

        if not re.fullmatch(
            r"#[0-9a-fA-F]{6}",
            colour,
        ):

            colour = "#6B5F84"

        colour = brand_ink(
            colour,
            mode,
        )

        colours.append(colour)

        width = (
            1060
            * item["count"]
            / total
        )

        add(
            f'<rect '
            f'x="{x:.3f}" '
            f'y="{y+119}" '
            f'width="{width:.3f}" '
            f'height="18" '
            f'fill="{colour}">'
            f'<title>'
            f'{escape(item["name"])}: '
            f'{item["count"]} repositories'
            f'</title></rect>'
        )

        x += width

    add('</g>')


    draw_language_signal(add, mode, y)

    # Language legend.

    for index, item in enumerate(languages):

        column = index % 3
        row = index // 3

        x = 70 + column * 353

        py = y + 179 + row * 44

        add(
            f'<rect '
            f'x="{x}" y="{py-12}" '
            f'width="10" height="10" '
            f'fill="{colours[index]}"/>'
        )

        draw_legend_pulse(add, mode, x, py, index)

        text(
            x + 20,
            py,
            item["name"],
            17,
        )

        count = item["count"]

        text(
            x + 313,
            py,
            f"{count} "
            f"{'repo' if count == 1 else 'repos'}",
            15,
            "muted",
            anchor="end",
        )

    return y + height + 24


# ==========================================
# STUDIO ENTRY POINT
# ==========================================

def draw_activity(
    assets,
    mode,
    y,
    add,
    text,
    surface,
    palette,
):

    days, metrics = read_activity(
        assets
    )

    colours = ACTIVITY[mode]

    definitions(
        add,
        colours,
    )

    add(motion_css())

    y = draw_atlas(
        mode,
        y,
        days,
        add,
        text,
        surface,
        colours,
    )

    y = draw_rhythm(
        mode,
        y,
        days,
        metrics,
        add,
        text,
        surface,
        colours,
        palette,
    )

    y = draw_languages(
        mode,
        y,
        metrics,
        add,
        text,
        surface,
    )

    return y

