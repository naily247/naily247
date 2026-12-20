from pathlib import Path
import re
import xml.etree.ElementTree as ET


NS = "{http://www.w3.org/2000/svg}"


CSS = """
.kinetic-contact-reflection,
.kinetic-project-trace {
    display: none;
}

@media (prefers-reduced-motion: no-preference) {

    /* =================================
       HERO — EDITORIAL NAME REVEAL
       ================================= */

    .kinetic-name {
        animation: none;
    }

    .kinetic-word {
        animation: kinetic-word-in 1.25s
                   cubic-bezier(.2,.8,.2,1) both;
        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-word-in {
        from { opacity: .12; }
        to   { opacity: 1; }
    }

    .naily-name-reflection {
        display: inline;
        opacity: .78;
    }

    .naily-name-scanner {
        animation: kinetic-name-pass 7s
                   cubic-bezier(.28,.1,.42,1) infinite;
    }

    @keyframes kinetic-name-pass {
        0%, 8% {
            transform: translateX(0);
        }

        62%, 100% {
            transform: translateX(1560px);
        }
    }


    /* =================================
       HERO — TRAVELLING LIGHT
       ================================= */

    .naily-rule-signal.kinetic-hero-trace {
        display: inline;
        stroke-width: 2.8;
        stroke-dasharray: 2 1.5 5 3 13 130;

        animation: kinetic-trace 5.2s
                   ease-in-out infinite;
    }

    @keyframes kinetic-trace {

        0%, 7% {
            stroke-dashoffset: 26;
            opacity: 0;
        }

        17% {
            opacity: .95;
        }

        63% {
            opacity: 1;
        }

        85%, 100% {
            stroke-dashoffset: -128;
            opacity: 0;
        }
    }


    /* =================================
       PROJECT CARDS — LIGHT SIGNAL
       ================================= */

    .kinetic-project-trace {
        display: inline;
        stroke-width: 2.3;
        stroke-dasharray: 19 105;

        animation: kinetic-project-pass 6.4s
                   ease-in-out infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-project-pass {

        0%, 10% {
            stroke-dashoffset: 20;
            opacity: 0;
        }

        19% {
            opacity: 1;
        }

        52% {
            opacity: .9;
        }

        64%, 100% {
            stroke-dashoffset: -105;
            opacity: 0;
        }
    }


    /* =================================
       PROJECT ARROWS
       ================================= */

    .naily-arrow-motion.kinetic-arrow {
        animation: kinetic-arrow 6.4s
                   cubic-bezier(.2,.75,.3,1) infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-arrow {

        0%, 47%, 100% {
            transform: translate(0,0);
        }

        63% {
            transform: translate(8px,-8px);
        }

        79% {
            transform: translate(0,0);
        }
    }


    /* =================================
       PROJECT TECHNOLOGIES
       ================================= */

    .naily-icon-motion.kinetic-project-icon {
        animation: kinetic-tech-light 6.4s
                   ease-in-out infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-tech-light {

        0%, 15%, 100% {
            filter: brightness(1);
        }

        39% {
            filter: brightness(1.22);
        }

        65% {
            filter: brightness(1);
        }
    }


    /* =================================
       TOOLKIT — COORDINATED ICON WAVE
       ================================= */

    .naily-icon-motion.kinetic-toolkit {
        transform-box: fill-box;
        transform-origin: center;

        animation: kinetic-toolkit-wave 7.8s
                   cubic-bezier(.25,.7,.3,1) infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-toolkit-wave {

        0%, 12%, 100% {
            transform: translateY(0) scale(1);
            filter: brightness(1);
        }

        27% {
            transform: translateY(-8px) scale(1.09);
            filter: brightness(1.3);
        }

        45% {
            transform: translateY(0) scale(1);
            filter: brightness(1);
        }
    }


    /* =================================
       ACTIVITY CALENDAR
       ================================= */

    .naily-data-motion.kinetic-calendar {
        animation: kinetic-calendar-scan 7.8s
                   ease-in-out infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-calendar-scan {

        0%, 12%, 100% {
            filter: brightness(1);
        }

        24% {
            filter: brightness(1.42);
        }

        38% {
            filter: brightness(1);
        }
    }


    /* =================================
       ENGINEERING STATISTICS
       ================================= */

    .naily-data-motion.kinetic-stat {
        animation: kinetic-tech-light 6.4s
                   ease-in-out infinite;

        animation-delay: var(--kinetic-delay, 0s);
    }


    /* =================================
       CONTACT — GLASS REFLECTION
       ================================= */

    .kinetic-contact-reflection {
        display: inline;
    }

    .kinetic-contact-beam {
        animation: kinetic-contact-pass 6.4s
                   ease-in-out infinite;
    }

    @keyframes kinetic-contact-pass {

        0%, 8% {
            transform: translateX(0);
        }

        62%, 100% {
            transform: translateX(730px);
        }
    }

    .naily-icon-motion.kinetic-contact-icon {
        animation: kinetic-tech-light 6.4s
                   ease-in-out infinite;

        animation-delay: -.5s;
    }
}
"""


# ======================================
# SVG UTILITIES
# ======================================

def name(node):
    return node.tag.rsplit("}", 1)[-1]


def has(node, cls):
    return cls in node.get("class", "").split()


def mark(node, cls):

    if not has(node, cls):

        node.set(
            "class",
            (node.get("class", "") + " " + cls).strip()
        )


def delay(node, seconds, period=None):

    if period:
        seconds = -((period - seconds % period) % period)

    current = node.get("style", "").rstrip("; ")

    node.set(
        "style",
        (current + ";" if current else "")
        + f"--kinetic-delay:{seconds:.3f}s"
    )


def number(value):

    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def icon_geometry(wrapper):

    node = next(iter(wrapper), None)

    if node is None:
        return 0, 0, 0

    if name(node) == "svg":

        return (
            number(node.get("x")),
            number(node.get("y")),
            number(node.get("width")),
        )

    transform = node.get("transform", "")

    translate = re.search(
        r"translate\(\s*([-\d.]+)[,\s]+([-\d.]+)",
        transform,
    )

    scale = re.search(
        r"scale\(\s*([-\d.]+)",
        transform,
    )

    return (
        number(translate.group(1)) if translate else 0,
        number(translate.group(2)) if translate else 0,
        24 * number(scale.group(1)) if scale else 0,
    )


# ======================================
# CONTACT REFLECTION
# ======================================

def contact_reflection(root, accent):

    defs = ET.SubElement(root, NS + "defs")

    gradient = ET.SubElement(
        defs,
        NS + "linearGradient",
        {
            "id": "kinetic-contact-gradient",
            "x1": "0%",
            "x2": "100%",
            "y1": "0%",
            "y2": "0%",
        },
    )

    for offset, opacity in (
        ("0%", "0"),
        ("50%", ".16"),
        ("100%", "0"),
    ):

        ET.SubElement(
            gradient,
            NS + "stop",
            {
                "offset": offset,
                "stop-color": accent,
                "stop-opacity": opacity,
            },
        )

    clip = ET.SubElement(
        defs,
        NS + "clipPath",
        {"id": "kinetic-contact-clip"},
    )

    ET.SubElement(
        clip,
        NS + "rect",
        {
            "x": "7",
            "y": "8",
            "width": "546",
            "height": "130",
            "rx": "4",
        },
    )

    layer = ET.Element(
        NS + "g",
        {
            "class": "kinetic-contact-reflection",
            "clip-path": "url(#kinetic-contact-clip)",
            "aria-hidden": "true",
        },
    )

    ET.SubElement(
        layer,
        NS + "rect",
        {
            "x": "-170",
            "y": "8",
            "width": "170",
            "height": "130",
            "fill": "url(#kinetic-contact-gradient)",
            "class": "kinetic-contact-beam",
        },
    )

    children = list(root)

    position = next(
        (
            i for i, node in enumerate(children)
            if has(node, "naily-icon-motion")
            or name(node) == "text"
        ),
        len(children),
    )

    root.insert(position, layer)


# ======================================
# MAIN CHOREOGRAPHY
# ======================================


# ======================================
# LETTER-BY-LETTER EDITORIAL REVEAL
# ======================================

CSS += """
@media (prefers-reduced-motion: no-preference) {

    .kinetic-name .kinetic-letter {

        animation: kinetic-letter-reveal .20s
                   cubic-bezier(.22,.8,.3,1) both;

        animation-delay: var(--kinetic-delay, 0s);
    }

    @keyframes kinetic-letter-reveal {

        from {
            opacity: 0;
        }

        to {
            opacity: 1;
        }
    }

    .naily-name-scanner {

        animation-delay: 1.7s;
        animation-fill-mode: both;
    }
}
"""



# ======================================
# DISCRETE LETTER-BY-LETTER REVEAL
# ======================================

CSS += """
.kinetic-letter {
    animation: none !important;
    opacity: 1 !important;
}

@media (prefers-reduced-motion: no-preference) {

    .naily-name-scanner {

        animation: kinetic-delayed-reflection 12s
                   ease-in-out infinite;

        animation-delay: 0s;
    }

    @keyframes kinetic-delayed-reflection {

        0%, 31% {
            transform: translateX(0);
        }

        75%, 100% {
            transform: translateX(1560px);
        }
    }
}

@media (prefers-reduced-motion: reduce) {

    .kinetic-letter,
    .naily-name-reflection {
        visibility: visible !important;
    }
}
"""


def discrete_visibility(node, seconds):

    cycle = 12.0

    ET.SubElement(
        node,
        NS + "animate",
        {
            "attributeName": "visibility",
            "values": "hidden;visible;visible",
            "keyTimes": (
                f"0;{seconds / cycle:.6f};1"
            ),
            "calcMode": "discrete",
            "begin": "0s",
            "dur": f"{cycle:g}s",
            "repeatCount": "indefinite",
        },
    )


def reveal_letters(node):

    count = 0

    def insert_run(parent, position, value):

        nonlocal count

        previous = (
            list(parent)[position - 1]
            if position > 0
            else None
        )

        for character in value:

            # Preserve spaces without animating them.

            if character.isspace():

                if previous is None:

                    parent.text = (
                        (parent.text or "") + character
                    )

                else:

                    previous.tail = (
                        (previous.tail or "") + character
                    )

                continue

            letter = ET.Element(
                NS + "tspan",
                {
                    "class": "kinetic-letter",
                },
            )

            letter.text = character

            discrete_visibility(
                letter,
                .18 + count * .18,
            )

            parent.insert(position, letter)

            previous = letter

            position += 1
            count += 1

    def walk(parent):

        children = list(parent)

        if parent.text and parent.text.strip():

            original = parent.text

            parent.text = None

            insert_run(
                parent,
                0,
                original,
            )

        for child in children:

            if name(child) == "tspan":

                walk(child)

            if child.tail and child.tail.strip():

                original = child.tail

                child.tail = None

                position = (
                    list(parent).index(child) + 1
                )

                insert_run(
                    parent,
                    position,
                    original,
                )

    walk(node)

    print(
        f"Editorial name reveal: "
        f"{count} animated characters"
    )


def choreograph(root, path, accent):

    path = Path(path)

    contact = path.parent.parent.name == "connect"

    nodes = list(root)

    toolkit = []
    calendar = []
    statistics = []
    traces = {}
    arrows = []

    dark = (
        path.stem == "dark"
        or path.parent.name == "dark"
    )

    reflection_colour = (
        "#FF83AD" if dark else "#B20C47"
    )

    # Hero name reflection.

    for node in root.iter():

        if has(node, "naily-name-scanner"):

            node.set("x", "-360")
            node.set("width", "360")

        if has(node, "naily-name-reflection"):

            node.set("opacity", ".78")
            node.set("fill", reflection_colour)

            discrete_visibility(node, 3.2)

            for child in node.findall(NS + "tspan"):
                child.set("fill", reflection_colour)

    # Classify the existing visual elements.

    for node in nodes:

        kind = name(node)

        if (
            kind == "text"
            and not has(node, "naily-name-reflection")
        ):

            content = "".join(node.itertext())

            if (
                "Naily" in content
                and "Ashvitha" in content
                and number(node.get("font-size")) >= 80
            ):

                mark(node, "kinetic-name")


        if has(node, "naily-icon-motion"):

            x, y, size = icon_geometry(node)

            if contact:

                mark(node, "kinetic-contact-icon")

            elif size >= 40:

                mark(node, "kinetic-toolkit")
                toolkit.append((y, x, node))

            else:

                mark(node, "kinetic-project-icon")

                delay(
                    node,
                    (x / 150) * .2,
                    6.4,
                )

        if has(node, "naily-arrow-motion"):

            mark(node, "kinetic-arrow")
            arrows.append(node)

        if kind == "path":

            d = " ".join(
                node.get("d", "").split()
            )

            if (
                has(node, "naily-rule-signal")
                and re.fullmatch(
                    r"M145\s+[\d.]+\s*H1055",
                    d,
                )
            ):

                mark(node, "kinetic-hero-trace")

            if re.fullmatch(
                r"M497\s+[\d.]+\s*V[\d.]+",
                d,
            ):

                traces.setdefault(d, None)

                if has(node, "naily-rule-signal"):
                    traces[d] = node

        if (
            kind == "rect"
            and has(node, "naily-data-motion")
        ):

            title = node.find(NS + "title")

            value = (
                "".join(title.itertext())
                if title is not None
                else ""
            )

            w = number(node.get("width"))
            h = number(node.get("height"))

            if (
                re.search(r"\d{4}-\d{2}-\d{2}", value)
                or (
                    0 < w <= 23
                    and 0 < h <= 23
                    and abs(w - h) <= 2
                )
            ):

                mark(node, "kinetic-calendar")

                calendar.append(
                    (number(node.get("x")), node)
                )

            else:

                mark(node, "kinetic-stat")
                statistics.append(node)

    # Synchronise project signals and arrows.

    project_offset = 0

    if re.fullmatch(r"project-\d+", path.stem):

        project_offset = (
            int(path.stem.split("-")[-1]) - 1
        )

    for i, (d, node) in enumerate(traces.items()):

        if node is None:

            node = ET.SubElement(
                root,
                NS + "path",
                {
                    "d": d,
                    "fill": "none",
                    "stroke": accent,
                    "pathLength": "100",
                    "aria-hidden": "true",
                    "stroke-width": "2.3",
                },
            )

        node.set("class", "kinetic-project-trace")

        delay(
            node,
            (project_offset + i) * .46,
            6.4,
        )

    for i, node in enumerate(arrows):

        delay(
            node,
            (project_offset + i) * .46,
            6.4,
        )

    # Coordinate the toolkit row by row.

    rows = {}

    for y, x, node in sorted(
        toolkit,
        key=lambda entry: (entry[0], entry[1]),
    ):

        rows.setdefault(
            round(y, 1),
            [],
        ).append(node)

    for row, items in enumerate(rows.values()):

        for column, node in enumerate(items):

            delay(
                node,
                row * .42 + column * .19,
                7.8,
            )

    # Animate only the existing activity marks.

    if calendar:

        lo = min(x for x, _ in calendar)
        hi = max(x for x, _ in calendar)

        for x, node in calendar:

            delay(
                node,
                (x - lo) / max(1, hi - lo) * 4.1,
                7.8,
            )

    for i, node in enumerate(statistics):

        delay(node, i * .22, 6.4)

    if contact:

        contact_reflection(root, accent)

    print(
        f"Choreography: {path.name} | "
        f"{len(traces)} project traces | "
        f"{len(toolkit)} toolkit icons | "
        f"{len(calendar)} active calendar cells | "
        f"{len(statistics)} other data marks"
    )

    return CSS + living_hero(root, path)

# ======================================
# LIVING HERO
# ======================================

LIVING_CSS = """
@media (prefers-reduced-motion: no-preference) {

    .naily-live-title {

        animation: living-title 10s
                   cubic-bezier(.22,.8,.3,1) infinite;
    }

    @keyframes living-title {

        0% {
            opacity: .08;
            transform: translateY(14px);
        }

        16% {
            opacity: 1;
            transform: translateY(0);
        }

        40% {
            opacity: 1;
            transform: translateY(-2px);
        }

        75%, 87% {
            opacity: 1;
            transform: translateY(0);
        }

        100% {
            opacity: .08;
            transform: translateY(14px);
        }
    }


    /* TAGLINE */

    .naily-live-tagline {

        animation: living-tagline 10s
                   cubic-bezier(.22,.8,.3,1) infinite;
    }

    @keyframes living-tagline {

        0%, 6% {
            opacity: .25;
            transform: translateY(8px);
        }

        23%, 88% {
            opacity: 1;
            transform: translateY(0);
        }

        100% {
            opacity: .25;
            transform: translateY(8px);
        }
    }


    /* ABOUT — SOFTER ENTRANCE */

    .naily-live-about {

        animation: living-about 10s
                   ease-in-out infinite;
    }

    @keyframes living-about {

        0%, 12% {
            opacity: .35;
            transform: translateY(6px);
        }

        30%, 90% {
            opacity: 1;
            transform: translateY(0);
        }

        100% {
            opacity: .35;
            transform: translateY(6px);
        }
    }
}
"""


def living_hero(root, path):

    path = Path(path)

    titles = []
    taglines = []
    descriptions = []

    for node in list(root):

        if name(node) != "text":
            continue

        content = " ".join(
            "".join(node.itertext()).split()
        )

        compact = re.sub(
            r"\s+",
            "",
            content,
        ).rstrip(".")

        if (
            compact == "NailyAshvitha"
            or has(node, "naily-name-reflection")
        ):

            titles.append(node)

        elif content.startswith(
            "Engineering with an eye for experience"
        ):

            taglines.append(node)

        elif (
            content.startswith(
                "I build full-stack applications"
            )
            or content.startswith(
                "thoughtful interfaces"
            )
        ):

            descriptions.append(node)


    def wrap(nodes, css_class):

        if not nodes:
            return

        position = min(
            list(root).index(node)
            for node in nodes
        )

        group = ET.Element(
            NS + "g",
            {"class": css_class},
        )

        for node in nodes:

            # Disable older character-level animations.

            for item in node.iter():

                for child in list(item):

                    if (
                        name(child) in ("animate", "set")
                        and child.get("attributeName")
                        == "visibility"
                    ):

                        item.remove(child)

                classes = [
                    cls
                    for cls in item.get(
                        "class", ""
                    ).split()

                    if cls not in {
                        "kinetic-letter",
                        "kinetic-word",
                        "kinetic-name",
                        "naily-text-enter",
                    }
                ]

                if classes:

                    item.set(
                        "class",
                        " ".join(classes),
                    )

                else:

                    item.attrib.pop("class", None)

            root.remove(node)
            group.append(node)

        root.insert(position, group)


    wrap(titles, "naily-live-title")

    # Reveal the original name character by character.
    # Keep the completed name visible afterwards.

    for node in titles:

        if has(node, "naily-name-reflection"):

            discrete_visibility(node, 3.2)

        else:

            reveal_letters(node)

        for animation in node.iter(NS + "animate"):

            if animation.get("attributeName") == "visibility":

                animation.set("repeatCount", "1")
                animation.set("fill", "freeze")


    wrap(taglines, "naily-live-tagline")

    wrap(descriptions, "naily-live-about")

    if titles:

        print(
            f"Living hero: {path.name} | "
            f"{len(titles)} title layers | "
            f"{len(taglines)} taglines | "
            f"{len(descriptions)} about lines"
        )

    return LIVING_CSS

# ======================================
# FINAL EDITORIAL HERO CHOREOGRAPHY
# ======================================

LIVING_CSS += """
@media (prefers-reduced-motion: no-preference) {

    /* Individual characters now control the entrance. */

    .naily-live-title {

        animation: none;
    }


    /* TAGLINE — SINGLE ENTRANCE */

    .naily-live-tagline {

        animation: editorial-tagline-in .85s
                   cubic-bezier(.22,.8,.3,1) both;

        animation-delay: 2.35s;
    }

    @keyframes editorial-tagline-in {

        from {
            opacity: 0;
            transform: translateY(8px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }


    /* ABOUT — FOLLOWING THE TAGLINE */

    .naily-live-about {

        animation: editorial-about-in .85s
                   cubic-bezier(.22,.8,.3,1) both;

        animation-delay: 2.8s;
    }

    @keyframes editorial-about-in {

        from {
            opacity: 0;
            transform: translateY(6px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
}
"""
