import hashlib
import re
import xml.etree.ElementTree as ET


SVG = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG)
ET.register_namespace(
    "xlink",
    "http://www.w3.org/1999/xlink",
)


MOTION = """
@keyframes idleTechnology {

    0%, 62%, 85%, 100% {
        transform: translateY(0);
    }

    70% {
        transform: translateY(-4px);
    }

    78% {
        transform: translateY(-1px);
    }
}

@keyframes idleArrow {

    0%, 60%, 84%, 100% {
        transform: translate(0, 0);
    }

    70% {
        transform: translate(3px, -3px);
    }

    78% {
        transform: translate(1px, -1px);
    }
}

@keyframes idleSignal {

    0%, 58% {
        stroke-dashoffset: 100;
        opacity: 0;
    }

    64% {
        opacity: .85;
    }

    88% {
        opacity: .65;
    }

    94%, 100% {
        stroke-dashoffset: 0;
        opacity: 0;
    }
}

@keyframes idleContactSignal {

    0%, 58% {
        stroke-dashoffset: 550;
        opacity: 0;
    }

    66% {
        opacity: .85;
    }

    88% {
        opacity: .65;
    }

    94%, 100% {
        stroke-dashoffset: 0;
        opacity: 0;
    }
}

@keyframes idleSignature {

    0%, 4%, 20%, 100% {
        filter: none;
    }

    11% {
        filter: drop-shadow(
            0 0 3px rgba(255,49,93,.28)
        );
    }
}

@keyframes idleHeading {

    0%, 70%, 90%, 100% {
        transform: translateY(0);
        filter: none;
    }

    80% {
        transform: translateY(-1.5px);
        filter: drop-shadow(
            0 0 2px rgba(164,108,145,.20)
        );
    }
}

@keyframes idleContactIcon {

    0%, 58%, 86%, 100% {
        transform: translateY(0);
    }

    70% {
        transform: translateY(-3px);
    }
}


@media (prefers-reduced-motion: no-preference) {

    .naily-idle-tech {
        animation: idleTechnology
            var(--idle-cycle, 10s)
            ease-in-out
            var(--idle-offset, 0s)
            infinite !important;
    }

    .naily-idle-arrow {
        animation: idleArrow
            var(--idle-cycle, 9s)
            ease-in-out
            var(--idle-offset, 0s)
            infinite !important;
    }

    .naily-idle-signal {
        animation: idleSignal
            var(--idle-cycle, 11s)
            linear
            var(--idle-offset, 0s)
            infinite !important;
    }

    .naily-idle-contact-signal {
        animation: idleContactSignal
            var(--idle-cycle, 11s)
            linear
            var(--idle-offset, 0s)
            infinite !important;
    }

    .naily-idle-name {
        animation: idleSignature
            14s ease-in-out 4.5s infinite;
    }

    .naily-idle-heading {
        animation: idleHeading
            var(--idle-cycle, 15s)
            ease-in-out
            var(--idle-offset, 0s)
            infinite;
    }

    .naily-idle-contact-icon {
        animation: idleContactIcon
            var(--idle-cycle, 10s)
            ease-in-out
            var(--idle-offset, 0s)
            infinite;
    }

}

@media (prefers-reduced-motion: reduce) {

    .naily-idle-tech,
    .naily-idle-arrow,
    .naily-idle-name,
    .naily-idle-heading,
    .naily-idle-contact-icon {
        animation: none !important;
    }

    .naily-idle-signal,
    .naily-idle-contact-signal {
        animation: none !important;
        opacity: 0 !important;
    }

}
"""


HEADINGS = {
    "Selected work",
    "Engineering toolkit",
    "Used tools",
    "Technology stack",
    "Beyond the code",
    "Research interests",
    "Continuous learning",
    "Engineering activity",
    "Activity atlas",
    "Engineering rhythm",
    "Repository languages",
    "Let's connect",
}


def tag(name):
    return f"{{{SVG}}}{name}"


def phase(seed, sequence):

    value = int(
        hashlib.sha256(
            f"{seed}:{sequence}".encode()
        ).hexdigest()[:8],
        16,
    )

    duration = 9 + (value % 70) / 10

    delay = -(value % 89) / 10

    return duration, delay


def apply_idle_motion(svg, kind, mode):

    root = ET.fromstring(svg)

    if any(
        element.get("id") == "naily-idle-motion-v1"
        for element in root.iter()
    ):
        return svg

    title = root.find(tag("title"))

    seed = (
        "".join(title.itertext())
        if title is not None
        else kind
    )

    nodes = list(root.iter())

    parents = {
        child: parent
        for parent in nodes
        for child in parent
    }

    sequence = 0
    counts = {}

    def decorate(node, name):

        nonlocal sequence
        sequence += 1

        duration, offset = phase(
            seed, sequence,
        )

        classes = node.get("class", "").split()

        if name not in classes:
            classes.append(name)

        node.set("class", " ".join(classes))

        old_style = node.get("style", "").rstrip(";")

        node.set(
            "style",
            old_style
            + (";" if old_style else "")
            + f"--idle-cycle:{duration:.1f}s;"
              f"--idle-offset:{offset:.1f}s",
        )

        counts[name] = counts.get(name, 0) + 1

    def wrap(node, name):

        parent = parents.get(node)

        if parent is None:
            return

        position = list(parent).index(node)

        group = ET.Element(tag("g"))

        decorate(group, name)

        parent.remove(node)
        group.append(node)
        parent.insert(position, group)

    # Project and toolkit visuals.

    for node in nodes:

        classes = set(
            node.get("class", "").split()
        )

        if "grid-tech" in classes:

            decorate(node, "naily-idle-tech")

        elif "grid-arrow" in classes:

            decorate(node, "naily-idle-arrow")

        elif "grid-signal" in classes:

            decorate(node, "naily-idle-signal")

        elif "moving-edge" in classes:

            decorate(
                node,
                "naily-idle-contact-signal",
            )

    # Name animation.
    # Wrap the existing animation instead of replacing it.

    for node in nodes:

        if "naily-live-title" in (
            node.get("class", "").split()
        ):

            wrap(node, "naily-idle-name")
            break

    # Section headings.
    # No chart numbers or contribution cells are animated here.

    seen = set()

    for node in nodes:

        if node.tag != tag("text"):
            continue

        value = " ".join(
            "".join(node.itertext()).split()
        )

        if value in HEADINGS and value not in seen:

            wrap(node, "naily-idle-heading")
            seen.add(value)

    # Contact cards.
    # Preserve the original icon positioning and artwork.

    if kind == "contact":

        for node in nodes:

            transform = node.get("transform", "")

            if (
                node.tag == tag("g")
                and re.fullmatch(
                    r"translate\(\s*28[\s,]+48\s*\)",
                    transform,
                )
            ):

                wrap(
                    node,
                    "naily-idle-contact-icon",
                )

            if node.tag == tag("path"):

                d = node.get("d", "").lstrip()

                if d.startswith("M510 57"):

                    wrap(node, "naily-idle-arrow")

    if not counts:
        return svg

    style = ET.SubElement(
        root,
        tag("style"),
        {"id": "naily-idle-motion-v1"},
    )

    style.text = MOTION

    result = ET.tostring(
        root,
        encoding="unicode",
    )

    ET.fromstring(result)

    return "\n".join(
        line.rstrip()
        for line in result.splitlines()
    ).strip() + "\n"
