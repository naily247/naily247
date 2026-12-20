from pathlib import Path
from copy import deepcopy
import re
import xml.etree.ElementTree as ET


SVG = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG)
ET.register_namespace(
    "xlink",
    "http://www.w3.org/1999/xlink",
)


def tag(name):
    return f"{{{SVG}}}{name}"


# =============================================
# KINETIC EDITORIAL MOTION SYSTEM
# =============================================

MOTION_CSS = """

.naily-name-reflection,
.naily-rule-signal {
    display: none;
}

@media (prefers-reduced-motion: no-preference) {

    /* Typography */

    .naily-text-enter {
        animation:
            naily-text-enter 1.1s
            cubic-bezier(.16,1,.3,1)
            both;

        animation-delay: var(--naily-entry, 0s);
    }

    @keyframes naily-text-enter {

        from {
            opacity: .35;
            transform: translateY(9px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }


    /* Stronger chromatic name reflection */

    .naily-name-reflection {
        display: inline;
    }

    .naily-name-scanner {
        animation:
            naily-name-scan 6.5s
            cubic-bezier(.35,.1,.45,1)
            infinite;
    }

    @keyframes naily-name-scan {

        0%, 12% {
            transform: translateX(0);
        }

        68%, 100% {
            transform: translateX(1600px);
        }
    }


    /* Independent technology icon choreography */

    .naily-icon-motion {

        transform-box: fill-box;
        transform-origin: center;

        animation:
            naily-icon-float 5.5s
            cubic-bezier(.35,.1,.35,1)
            infinite;

        animation-delay: var(--naily-delay, 0s);
    }

    @keyframes naily-icon-float {

        0%, 18%, 100% {
            transform:
                translateY(0)
                scale(1);

            filter: brightness(1);
        }

        42% {
            transform:
                translateY(-8px)
                scale(1.09);

            filter: brightness(1.28);
        }

        62% {
            transform:
                translateY(-3px)
                scale(1.025);

            filter: brightness(1.08);
        }

        78% {
            transform:
                translateY(0)
                scale(1);

            filter: brightness(1);
        }
    }


    /* Directional arrows */

    .naily-arrow-motion {

        animation:
            naily-arrow-travel 4.6s
            cubic-bezier(.2,.7,.3,1)
            infinite;

        animation-delay: var(--naily-delay, 0s);
    }

    @keyframes naily-arrow-travel {

        0%, 22%, 100% {
            transform: translate(0,0);
        }

        46% {
            transform: translate(8px,-8px);

            filter: brightness(1.35);
        }

        70% {
            transform: translate(0,0);
        }
    }


    /* Digital illumination signals */

    .naily-rule-signal {

        display: inline;

        stroke-width: 2.6;

        stroke-dasharray: 5 3 14 108;

        animation:
            naily-rule-travel 5.4s
            ease-in-out infinite;

        animation-delay: var(--naily-delay, 0s);
    }

    @keyframes naily-rule-travel {

        0%, 10% {
            stroke-dashoffset: 25;
            opacity: 0;
        }

        24% {
            opacity: 1;
        }

        73% {
            opacity: .95;
        }

        88%, 100% {
            stroke-dashoffset: -125;
            opacity: 0;
        }
    }


    /* Active contribution data illumination */

    .naily-data-motion {

        animation:
            naily-data-pulse 6.5s
            ease-in-out infinite;

        animation-delay: var(--naily-delay, 0s);
    }

    @keyframes naily-data-pulse {

        0%, 18%, 100% {
            filter: brightness(1);
        }

        38% {
            filter: brightness(1.45);
        }

        57% {
            filter: brightness(1.12);
        }

        75% {
            filter: brightness(1);
        }
    }

}

"""


# =============================================
# SVG UTILITIES
# =============================================

def local_name(node):

    return node.tag.rsplit("}", 1)[-1]


def numeric(value, default=0):

    try:
        return float(value)

    except (TypeError, ValueError):
        return default


def add_class(node, name):

    previous = node.get("class", "").split()

    if name not in previous:
        previous.append(name)

    node.set("class", " ".join(previous))


def add_style(node, declaration):

    previous = node.get("style", "").strip()

    node.set(
        "style",
        previous.rstrip(";")
        + (";" if previous else "")
        + declaration,
    )


def set_delay(node, index, step=.38):

    delay = -(index * step) % 7.4

    add_style(
        node,
        f"--naily-delay:-{delay:.2f}s",
    )


def wrap_element(root, node, class_name):

    position = list(root).index(node)

    wrapper = ET.Element(
        tag("g"),
        {"class": class_name},
    )

    root.remove(node)
    wrapper.append(node)

    root.insert(position, wrapper)

    return wrapper


# =============================================
# EDITORIAL NAME REFLECTION
# =============================================

def add_name_reflection(
    root,
    node,
    accent,
):

    definitions = ET.SubElement(
        root,
        tag("defs"),
    )

    gradient = ET.SubElement(
        definitions,
        tag("linearGradient"),
        {
            "id": "naily-kinetic-reflection",
            "x1": "0%",
            "y1": "0%",
            "x2": "100%",
            "y2": "0%",
        },
    )

    stops = [
        ("0%", "0"),
        ("28%", ".15"),
        ("50%", "1"),
        ("68%", ".24"),
        ("100%", "0"),
    ]

    for offset, opacity in stops:

        ET.SubElement(
            gradient,
            tag("stop"),
            {
                "offset": offset,
                "stop-color": "#FFFFFF",
                "stop-opacity": opacity,
            },
        )

    text_y = numeric(node.get("y"), 190)

    text_size = numeric(
        node.get("font-size"),
        128,
    )

    top = text_y - text_size * 1.35

    mask = ET.SubElement(
        definitions,
        tag("mask"),
        {
            "id": "naily-kinetic-name-mask",
            "maskUnits": "userSpaceOnUse",
            "x": "0",
            "y": str(top),
            "width": "1200",
            "height": str(text_size * 2),
        },
    )

    ET.SubElement(
        mask,
        tag("rect"),
        {
            "x": "-320",
            "y": str(top),
            "width": "320",
            "height": str(text_size * 2),
            "fill": "url(#naily-kinetic-reflection)",
            "class": "naily-name-scanner",
        },
    )

    reflected = deepcopy(node)

    for child in reflected.iter():

        child.attrib.pop("id", None)
        child.attrib.pop("class", None)
        child.attrib.pop("style", None)
        child.attrib.pop("fill", None)

    reflected.set("fill", accent)
    reflected.set("opacity", ".82")

    reflected.set(
        "class",
        "naily-name-reflection",
    )

    reflected.set(
        "mask",
        "url(#naily-kinetic-name-mask)",
    )

    reflected.set("aria-hidden", "true")

    position = list(root).index(node)

    root.insert(position + 1, reflected)


# =============================================
# ILLUMINATED RULES
# =============================================

def add_rule_signal(
    root,
    node,
    accent,
    index,
):

    signal = ET.Element(
        tag("path"),
        {
            "d": node.get("d"),
            "fill": "none",
            "stroke": accent,
            "stroke-width": "2",
            "stroke-linecap": "square",
            "pathLength": "100",
            "class": "naily-rule-signal",
            "aria-hidden": "true",
        },
    )

    set_delay(signal, index, .67)

    root.append(signal)


# =============================================
# APPLY MOTION TO GENERATED DOCUMENT
# =============================================

def apply_motion(svg, path):

    path = Path(path)

    root = ET.fromstring(svg)

    # Avoid applying the same layer twice.

    if any(
        node.get("id") == "naily-kinetic-css"
        for node in root.iter()
    ):

        return svg

    dark = (
        path.parent.name == "dark"
        or path.stem == "dark"
    )

    accent = (
        "#FF315D"
        if dark
        else "#B20C47"
    )

    reflection = (
        "#FF779B"
        if dark
        else "#B20C47"
    )

    contact = (
        path.parent.parent.name == "connect"
    )

    full = path.stem in ("dark", "light")

    icon_index = 0
    text_index = 0
    arrow_index = 0
    rule_index = 0
    data_index = 0

    hero_name = None


    # Only animate the relevant visible elements.
    # Definitions, masks and original internal
    # logo geometry are left untouched.

    for node in list(root):

        kind = local_name(node)

        # =====================================
        # TYPOGRAPHY
        # =====================================

        if kind == "text":

            size = numeric(node.get("font-size"))

            content = "".join(
                node.itertext()
            ).strip()

            if (
                "Naily" in content
                and "Ashvitha" in content
                and size >= 80
            ):

                hero_name = node

            # Larger headings and hero typography
            # enter with a short stagger.

            if (
                size >= 30
                or (
                    path.stem == "intro"
                    and numeric(node.get("y")) < 420
                )
            ):

                add_class(
                    node,
                    "naily-text-enter",
                )

                delay = min(
                    text_index * .075,
                    .55,
                )

                add_style(
                    node,
                    f"--naily-entry:{delay:.3f}s",
                )

                text_index += 1


        # =====================================
        # ORIGINAL BRAND ICONS
        # =====================================

        elif kind == "svg":

            width = numeric(node.get("width"))

            if 10 <= width <= 64:

                wrapper = wrap_element(
                    root,
                    node,
                    "naily-icon-motion",
                )

                set_delay(wrapper, icon_index)

                icon_index += 1


        elif kind == "g":

            transform = node.get(
                "transform",
                "",
            )

            fallback_icon = (
                "translate(" in transform
                and "scale(" in transform
            )

            footer_icon = (
                contact
                and "translate(28 48)" in transform
            )

            if fallback_icon or footer_icon:

                wrapper = wrap_element(
                    root,
                    node,
                    "naily-icon-motion",
                )

                set_delay(wrapper, icon_index)

                icon_index += 1


        # =====================================
        # CLICKABLE CARD ARROWS
        # =====================================

        elif kind == "path":

            d = " ".join(
                node.get("d", "").split()
            )

            project_arrow = (
                d.startswith("M1098 ")
                and "l20 -20" in d
            )

            footer_arrow = (
                contact
                and d.startswith("M510 57")
            )

            if project_arrow or footer_arrow:

                add_class(
                    node,
                    "naily-arrow-motion",
                )

                set_delay(node, arrow_index)

                arrow_index += 1

            # Travelling illumination along project dividers.

            if re.fullmatch(
                r"M497\s+[\d.]+\s*V[\d.]+",
                d,
            ):

                project_offset = 0

                if path.stem.startswith("project-"):

                    project_offset = int(
                        path.stem.split("-")[-1]
                    )

                add_rule_signal(
                    root,
                    node,
                    accent,
                    rule_index + project_offset,
                )

                rule_index += 1

            # Existing short heading accents.

            if re.fullmatch(
                r"M70\s+[\d.]+\s*H130",
                d,
            ):

                add_rule_signal(
                    root,
                    node,
                    accent,
                    rule_index,
                )

                rule_index += 1


        # =====================================
        # REAL ACTIVITY DATA
        # =====================================

        elif kind == "rect":

            title = next(
                (
                    child
                    for child in node
                    if local_name(child) == "title"
                ),
                None,
            )

            if title is None:
                continue

            description = "".join(
                title.itertext()
            )

            count = re.search(
                r"(\d+)\s+contributions?\b",
                description,
                re.IGNORECASE,
            )

            # Never illuminate inactive calendar cells.

            if count and int(count.group(1)) > 0:

                add_class(
                    node,
                    "naily-data-motion",
                )

                set_delay(
                    node,
                    data_index,
                    .19,
                )

                data_index += 1


    # =========================================
    # HERO DIVIDER
    # =========================================

    if path.stem == "intro" or full:

        for node in list(root.iter()):

            if local_name(node) != "path":
                continue

            d = " ".join(
                node.get("d", "").split()
            )

            if re.fullmatch(
                r"M145\s+[\d.]+\s*H1055",
                d,
            ):

                add_rule_signal(
                    root,
                    node,
                    accent,
                    rule_index,
                )

                rule_index += 1

                break


    # =========================================
    # NAME REFLECTION
    # =========================================

    if hero_name is not None:

        add_name_reflection(
            root,
            hero_name,
            reflection,
        )


    # =========================================
    # REGISTER SHARED ANIMATIONS
    # =========================================

    style = ET.SubElement(
        root,
        tag("style"),
        {"id": "naily-kinetic-css"},
    )

    from studio_choreography import choreograph

    style.text = MOTION_CSS + choreograph(root, path, accent)


    # =========================================
    # VALIDATION
    # =========================================

    ids = [
        node.get("id")
        for node in root.iter()
        if node.get("id")
    ]

    if len(ids) != len(set(ids)):

        raise ValueError(
            f"Duplicate motion SVG IDs: {path}"
        )

    result = ET.tostring(
        root,
        encoding="unicode",
    )

    # Normalize generated SVG formatting.
    result = "\n".join(
        line.rstrip(" \t")
        for line in result.split("\n")
    )

    ET.fromstring(result)

    print(
        f"Kinetic motion: {path.name} | "
        f"{text_index} titles | "
        f"{icon_index} icons | "
        f"{arrow_index} arrows | "
        f"{rule_index} signals | "
        f"{data_index} data elements"
    )

    return result
