from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote, urlencode
from urllib.error import URLError
from html import escape
from functools import lru_cache
from tempfile import gettempdir

import argparse

from render_toolkit import (
    build_toolkit,
    insert_toolkit,
)

from discover_collaborations import (
    discover_collaborations,
)
import base64
import json
import os
import re
import textwrap
import xml.etree.ElementTree as ET

from render_page import (
    ASSETS, ROOT, SVG,
    BRANDS, SYMBOLS, fonts,
)

from render_editorial import PROJECTS, LABELS

from studio_theme import (
    STUDIO_PALETTES as PALETTES,
)


# ======================================
# CONFIGURATION
# ======================================

OWNER = os.environ.get(
    "PROFILE_USERNAME", "naily247"
)

TOKEN = os.environ.get("GITHUB_TOKEN", "")

OUT = ASSETS / "projects"

START = "<!-- LIVE-PROJECTS:START -->"
END = "<!-- LIVE-PROJECTS:END -->"


# ======================================
# EXISTING PROJECT BRANDING
# ======================================

# Retain the established names and taglines
# of our existing projects.
#
# Future repositories do not need an entry here.

CURATED = {
    "half-light-hotel": (
        "Half Light Hotel",
        "Guest experiences & hotel operations.",
    ),

    "event-planning-platform": (
        "Eventure",
        "Connecting customers, vendors and events.",
    ),

    "naily-portfolio": (
        "Naily Portfolio",
        "An exploration of design and interaction.",
    ),

    "dailydo-android-wellness-app": (
        "DailyDo",
        "Wellness through daily routines.",
    ),

    "trendify-android-clothing-store": (
        "Trendify",
        "Mobile storefront and checkout experience.",
    ),

    "tourism-management-system": (
        "Tourism Management System",
        "Destination & adventure management.",
    ),

    "careconnect-online-customer-care-system": (
        "CareConnect",
        "Customer care and administrative workflows.",
    ),
}


def normalized(text):

    return re.sub(
        r"[^a-z0-9]", "", text.lower()
    )


EXISTING_STACKS = {
    normalized(title): tech.split()
    for title, _, _, tech in PROJECTS
}


# ======================================
# TECHNOLOGY DETECTION
# ======================================

LANGUAGES = {
    "javascript": "javascript",
    "typescript": "typescript",
    "python": "python",
    "java": "java",
    "kotlin": "kotlin",
    "html": "html5",
    "css": "css3",
    "c++": "cplusplus",
    "c#": "csharp",
    "c": "c",
    "php": "php",
    "go": "go",
    "rust": "rust",
    "ruby": "ruby",
    "swift": "swift",
}

TOPICS = {
    "react": "react",
    "reactjs": "react",
    "nextjs": "nextdotjs",
    "nodejs": "nodedotjs",
    "expressjs": "express",
    "mongodb": "mongodb",
    "postgresql": "postgresql",
    "mysql": "mysql",
    "prisma": "prisma",
    "android": "android",
    "kotlin": "kotlin",
    "tailwindcss": "tailwindcss",
    "django": "django",
    "flask": "flask",
    "fastapi": "fastapi",
    "vue": "vuedotjs",
    "docker": "docker",
}

PACKAGES = {
    "next": "nextdotjs",
    "react": "react",
    "express": "express",
    "mongodb": "mongodb",
    "mongoose": "mongodb",
    "pg": "postgresql",
    "mysql": "mysql",
    "mysql2": "mysql",
    "prisma": "prisma",
    "@prisma/client": "prisma",
    "tailwindcss": "tailwindcss",
    "motion": "motion",
    "framer-motion": "motion",
    "vue": "vuedotjs",
    "vite": "vite",
    "svelte": "svelte",
    "@angular/core": "angular",
    "typescript": "typescript",
}

ALIASES = {
    "nodedotjs": ("nodedotjs", "nodejs"),
    "nextdotjs": ("nextdotjs", "nextjs"),
    "vuedotjs": ("vuedotjs", "vuejs", "vue"),
    "motion": ("motion", "framer"),
    "html5": ("html5", "html"),
    "css3": ("css3", "css"),
}

DISPLAY = {
    "nodedotjs": "Node.js",
    "nodejs": "Node.js",
    "nextdotjs": "Next.js",
    "nextjs": "Next.js",
    "vuedotjs": "Vue.js",
    "html5": "HTML",
    "css3": "CSS",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "mysql": "MySQL",
    "tailwindcss": "Tailwind CSS",
    "cplusplus": "C++",
    "csharp": "C#",
}


def supported(slug):

    return (
        slug in BRANDS
        or slug in SYMBOLS
        or (
            ASSETS / "icons" / "original"
            / f"{slug}.svg"
        ).is_file()
    )


def canonical(slug):

    return next(
        (
            x for x in ALIASES.get(slug, (slug,))
            if supported(x)
        ),
        slug,
    )


def label(slug):

    return LABELS.get(
        slug,
        DISPLAY.get(
            slug,
            slug.replace("-", " ").title(),
        ),
    )


# ======================================
# LIVE GITHUB API
# ======================================

def api(
    path,
    optional=False,
    anonymous=False,
):

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "naily-profile-grid",
    }

    if TOKEN and (
        not anonymous
        or os.environ.get(
            "PROFILE_AUTHENTICATED_PUBLIC"
        ) == "1"
    ):
        headers["Authorization"] = f"Bearer {TOKEN}"

    try:

        request = Request(
            "https://api.github.com" + path,
            headers=headers,
        )

        with urlopen(request, timeout=15) as response:

            return json.load(response)

    except (
        URLError,
        TimeoutError,
        ValueError,
    ) as error:

        if optional:

            print(
                "Optional metadata unavailable:",
                path.split("?")[0],
            )

            return None

        raise RuntimeError(
            "Public repository retrieval failed; "
            "no cards changed."
        ) from error


def repositories():

    page = 1
    result = []

    while True:

        query = urlencode({
            "type": "owner",
            "sort": "pushed",
            "direction": "desc",
            "per_page": 100,
            "page": page,
        })

        data = api(
            f"/users/{quote(OWNER, safe='')}"
            f"/repos?{query}"
        )

        if not isinstance(data, list):

            raise ValueError(
                "Unexpected repository response"
            )

        result.extend(data)

        if len(data) < 100:
            return result

        page += 1


def eligible(repo):

    return (
        repo.get("owner", {}).get(
            "login", ""
        ).casefold() == OWNER.casefold()

        and repo.get("private") is False

        and not repo.get("fork")

        and not repo.get("archived")

        and not repo.get("disabled")

        and repo["name"].casefold()
            != OWNER.casefold()
    )


# ======================================
# DEPENDENCY FILE INSPECTION
# ======================================

def manifest_stack(repo):

    repo_owner = repo["owner"]["login"]

    external = (
        repo_owner.casefold() != OWNER.casefold()
    )

    base = (
        f"/repos/{quote(repo_owner, safe='')}/"
        f"{quote(repo['name'], safe='')}"
    )

    branch = quote(
        repo.get("default_branch", "main"),
        safe="",
    )

    tree = api(
        f"{base}/git/trees/{branch}?recursive=1",
        optional=True,
        anonymous=external,
    ) or {}

    names = {
        "package.json",
        "requirements.txt",
        "pyproject.toml",
        "build.gradle",
        "build.gradle.kts",
    }

    paths = [
        entry["path"]
        for entry in tree.get("tree", [])

        if entry.get("type") == "blob"

        and entry.get("size", 0) <= 100000

        and Path(entry["path"]).name in names

        and not set(
            Path(entry["path"]).parts
        ) & {
            "node_modules", "vendor",
            "dist", "build", ".git",
        }
    ]

    found = []

    for path in sorted(
        paths,
        key=lambda x: (x.count("/"), x),
    )[:5]:

        data = api(
            f"{base}/contents/"
            f"{quote(path, safe='/')}?ref={branch}",
            optional=True,
            anonymous=external,
        ) or {}

        if (
            not isinstance(data, dict)
            or data.get("encoding") != "base64"
        ):

            continue

        try:

            content = base64.b64decode(
                data["content"]
            ).decode(
                "utf-8",
                errors="replace",
            )

            name = Path(path).name

            if name == "package.json":

                manifest = json.loads(content)

                deps = (
                    set(manifest.get("dependencies", {}))
                    | set(manifest.get("devDependencies", {}))
                )

                found.extend(
                    slug
                    for package, slug in PACKAGES.items()
                    if package in deps
                )

                if "express" in deps:
                    found.append("nodedotjs")

            elif name.startswith("build.gradle"):

                if "com.android.application" in content:
                    found.append("android")

                if "org.jetbrains.kotlin" in content:
                    found.append("kotlin")

            else:

                for dependency in (
                    "django", "flask", "fastapi",
                ):

                    if re.search(
                        r"\b" + dependency + r"\b",
                        content,
                        re.I,
                    ):

                        found.append(dependency)

        except (ValueError, KeyError, TypeError):

            continue

    return found


def unique(values):

    return list(dict.fromkeys(
        canonical(x)
        for x in values
        if x
    ))


# ======================================
# PROJECT CARD DATA
# ======================================

def card_data(repo, offline=False):

    key = repo["name"].casefold()

    repo_owner = repo["owner"]["login"]

    owned = (
        repo_owner.casefold() == OWNER.casefold()
    )

    relationship = (
        "OWNED REPOSITORY"
        if owned
        else f"COLLABORATIVE · @{repo_owner}"
    )

    if owned and key in CURATED:

        title, tagline = CURATED[key]

        stack = list(
            EXISTING_STACKS.get(
                normalized(title), []
            )
        )

    else:

        title = " ".join(
            word.capitalize()
            if word.islower()
            else word

            for word in re.sub(
                r"[-_]+", " ", repo["name"]
            ).split()
        )

        description = " ".join(
            (repo.get("description") or "").split()
        )

        tagline = (
            description
            or "Explore the source code."
        )

        stack = [
            TOPICS.get(t.lower())
            for t in repo.get("topics", [])
        ]

        if not offline:
            stack += manifest_stack(repo)

    language = repo.get("language")

    if not stack or not owned or key not in CURATED:

        if language:

            stack.append(
                LANGUAGES.get(
                    language.lower(),
                    language.lower(),
                )
            )

    return {
        "relationship": relationship,
        "id": int(repo["id"]),
        "name": repo["name"],
        "title": title,
        "tagline": tagline,
        "stack": unique(stack)[:4],

        "url": (
            f"https://github.com/"
            f"{quote(repo_owner, safe='')}/"
            f"{quote(repo['name'], safe='')}"
        ),
    }


# ======================================
# TEXT SIZING
# ======================================

def clamp_lines(text, width, count):

    lines = textwrap.wrap(
        text,
        width=width,
        break_long_words=True,
        break_on_hyphens=False,
    )

    if len(lines) > count:

        lines = lines[:count]

        lines[-1] = (
            lines[-1].rstrip()[:width - 1]
            + "…"
        )

    return lines


# ======================================
# ORIGINAL TECHNOLOGY ICONS
# ======================================

from brand_icons import resolve_brand_icon

def icon(slug, x, y, p, index):

    size = 23

    file = (
        resolve_brand_icon((ASSETS / "icons" / "original"
        / f"{slug}.svg"), slug, p)
    )

    if file.is_file():

        root = ET.parse(file).getroot()

        ids = {
            n.get("id"): f"tech{index}_{n.get('id')}"
            for n in root.iter()
            if n.get("id")
        }

        def refs(value):

            return re.sub(
                r"#([A-Za-z_][\w.-]*)",
                lambda m: "#" + ids.get(
                    m.group(1), m.group(1)
                ),
                value,
            )

        for node in root.iter():

            for key, value in list(
                node.attrib.items()
            ):

                node.set(
                    key,
                    ids.get(value, value)
                    if key == "id"
                    else refs(value),
                )

            if (
                node.tag.endswith("}style")
                and node.text
            ):

                node.text = refs(node.text)

        root.attrib.update(
            x=str(x),
            y=str(y),
            width=str(size),
            height=str(size),
        )

        return ET.tostring(
            root, encoding="unicode"
        )

    if slug in BRANDS:

        brand = BRANDS[slug]

        colour = "#" + str(
            brand.get("hex")
            or brand.get("color")
        ).lstrip("#")

        if slug in {
            "nextdotjs", "nextjs",
            "express", "prisma", "github",
        }:

            colour = p["ink"]

        d = escape(
            str(
                brand.get("path")
                or brand.get("d")
            ),
            quote=True,
        )

        return (
            f'<g transform="translate({x} {y}) '
            f'scale({size/24})">'
            f'<path d="{d}" fill="{colour}"/>'
            f'</g>'
        )

    d = SYMBOLS.get(
        slug,
        "M8 6L2 12L8 18M16 6L22 12L16 18",
    )

    return (
        f'<g transform="translate({x} {y}) '
        f'scale({size/24})">'
        f'<path d="{escape(d, quote=True)}" '
        f'fill="none" stroke="{p["rose"]}" '
        f'stroke-width="1.7" '
        f'stroke-linecap="round" '
        f'stroke-linejoin="round"/>'
        f'</g>'
    )


@lru_cache(maxsize=1)
def font_css():

    return fonts()


# ======================================
# LIVING CARD ANIMATIONS
# ======================================

MOTION = """
@media(prefers-reduced-motion:no-preference){

    .grid-signal {
        animation: signal 6s ease-in-out infinite;
    }

    .grid-arrow {
        animation: arrow 6s ease-in-out infinite;
    }

    .grid-tech {
        animation: tech 7s ease-in-out infinite;
        animation-delay: var(--phase,0s);
    }

    @keyframes signal {

        0%,8% {
            stroke-dashoffset:18;
            opacity:0;
        }

        20%,75% {
            opacity:1;
        }

        95%,100% {
            stroke-dashoffset:-100;
            opacity:0;
        }
    }

    @keyframes arrow {

        0%,48%,100% {
            transform:translate(0,0);
        }

        65% {
            transform:translate(4px,-4px);
        }

        80% {
            transform:translate(0,0);
        }
    }

    @keyframes tech {

        0%,12%,100% {
            filter:brightness(1);
            transform:translateY(0);
        }

        25% {
            filter:brightness(1.25);
            transform:translateY(-3px);
        }

        42% {
            filter:brightness(1);
            transform:translateY(0);
        }
    }
}
"""


# ======================================
# EDITORIAL PROJECT CARD RENDERER
# ======================================

def render_card(card, mode):

    from studio_blend import emerged_surface

    p = PALETTES[mode]

    accent = (
        "#FF315D"
        if mode == "dark"
        else "#B20C47"
    )

    title_lines = clamp_lines(
        card["title"], 29, 2
    )

    tag_lines = clamp_lines(
        card["tagline"], 53, 2
    )

    out = [
        f'<svg xmlns="{SVG}" '
        f'width="600" height="220" '
        f'viewBox="0 0 600 220" role="img">',

        f'<title>{escape(card["title"])}</title>',

        f'<style>{font_css()}{MOTION}</style>',

        f'''
<defs>

    <linearGradient id="surface">
        <stop stop-color="{p['bg']}"/>
        <stop offset="1" stop-color="{p['surface']}"/>
    </linearGradient>

    <radialGradient id="wash"
        cx="100%" cy="5%" r="105%">

        <stop stop-color="{p['rose']}"
            stop-opacity=".16"/>

        <stop offset="1"
            stop-color="{p['rose']}"
            stop-opacity="0"/>

    </radialGradient>

    <radialGradient id="glow"
        cx="0%" cy="100%" r="80%">

        <stop stop-color="{accent}"
            stop-opacity=".17"/>

        <stop offset="1" stop-color="{accent}"
            stop-opacity="0"/>

    </radialGradient>

    <linearGradient id="edge">

        <stop stop-color="{accent}"
            stop-opacity=".65"/>

        <stop offset=".45" stop-color="{p['line']}"
            stop-opacity=".28"/>

        <stop offset="1" stop-color="{p['rose']}"
            stop-opacity=".75"/>

    </linearGradient>

</defs>


{emerged_surface(mode, "project-card", 8, 8, 584, 204)}

<g opacity=".65"
   mask="url(#emerge-project-card-mask-x)">

    <path class="grid-signal"
          d="M18 194H582"
          pathLength="100"
          stroke="{accent}"
          stroke-width="1.5"
          stroke-dasharray="14 86"
          fill="none"
          opacity="0"/>

</g>

<path class="grid-arrow"
    d="M548 48l19 -19m-14 0h14v14"
    stroke="{accent}"
    stroke-width="2"
    fill="none"
    stroke-linecap="round"/>
'''
    ]

    def text(
        x, y, value, size, colour, title=False
    ):

        family = (
            "PageTitle,Georgia,serif"
            if title
            else "PageBody,Arial,sans-serif"
        )

        out.append(
            f'<text x="{x}" y="{y}" '
            f'font-family="{family}" '
            f'font-size="{size}" '
            f'fill="{colour}">'
            f'{escape(value)}</text>'
        )

    # Project name

    for i, line in enumerate(title_lines):

        size = min(
            33 if len(title_lines) == 1 else 29,
            int(
                480 / (.65 * max(1, len(line)))
            ),
        )

        text(
            33,
            45 + i * 31,
            line,
            size,
            p["ink"],
            True,
        )

    # Short project tagline

    tag_y = (
        85 if len(title_lines) == 1 else 105
    )

    for i, line in enumerate(tag_lines):

        text(
            34,
            tag_y + i * 22,
            line,
            19,
            p["muted"],
        )

    # Repository ownership / collaboration

    text(
        34,
        145,
        card["relationship"],
        11,
        p["muted"],
    )

    # Technology icons with staggered movement

    x, y = 34, 157

    for i, slug in enumerate(card["stack"]):

        value = label(slug)

        if len(value) > 17:
            value = value[:16] + "…"

        width = 31 + len(value) * 8.5 + 17

        if x + width > 565:
            x, y = 34, 185

        out.append(
            f'<g class="grid-tech" '
            f'style="--phase:-{i*.24:.2f}s">'
        )

        out.append(
            icon(slug, x, y, p, i)
        )

        text(
            x + 30,
            y + 17,
            value,
            15,
            p["muted"],
        )

        out.append("</g>")

        x += width

    out.append("</svg>")

    svg = "\n".join(
        line.rstrip()
        for line in "".join(out).splitlines()
    ) + "\n"

    from studio_idle import apply_idle_motion

    svg = apply_idle_motion(
        svg,
        "project",
        mode,
    )

    root = ET.fromstring(svg)

    ids = [
        node.get("id")
        for node in root.iter()
        if node.get("id")
    ]

    if len(ids) != len(set(ids)):

        raise ValueError(
            f"Duplicate SVG IDs: {card['title']}"
        )

    return svg


# ======================================
# INDIVIDUALLY CLICKABLE PROJECT CARDS
# ======================================

def card_markup(card):

    path = (
        f"assets/projects/"
        f"{{mode}}/{card['id']}.svg"
    )

    dark = path.format(mode="dark")
    light = path.format(mode="light")

    alt = escape(
        f"Explore {card['title']} — "
        f"{card['tagline']} — "
        f"{card['relationship']}",
        quote=True,
    )

    return (
        f'<a href="{card["url"]}">'
        f'<picture>'

        f'<source '
        f'media="(prefers-color-scheme: dark)" '
        f'srcset="{dark}"/>'

        f'<source '
        f'media="(prefers-color-scheme: light)" '
        f'srcset="{light}"/>'

        f'<img src="{light}" '
        f'alt="{alt}" width="49%"/>'

        f'</picture></a>'
    )


# ======================================
# README GRID INTEGRATION
# ======================================

def update_readme(source, cards):

    rows = [
        '<p align="center">'
        + "".join(
            card_markup(c)
            for c in cards[i:i+2]
        )
        + "</p>"

        for i in range(0, len(cards), 2)
    ]

    block = (
        START + "\n"

        + "\n".join(
            rows or ["No public projects yet."]
        )

        + "\n" + END
    )

    if START in source or END in source:

        if (
            source.count(START) != 1
            or source.count(END) != 1
            or source.index(START) > source.index(END)
        ):

            raise ValueError(
                "Project markers are invalid"
            )

        a = source.index(START)
        b = source.index(END) + len(END)

    else:

        # First-time migration from the old
        # individually generated project cards.

        pics = list(re.finditer(
            r'<picture\b[^>]*>.*?</picture>',
            source,
            re.S | re.I,
        ))

        old = [
            m for m in pics

            if re.search(
                r'assets/studio/(?:dark|light)'
                r'/project-\d+\.svg',
                m.group(),
            )
        ]

        if not old:

            raise ValueError(
                "No legacy project cards found; "
                "README unchanged"
            )

        first, last = old[0], old[-1]

        a = source.rfind(
            "<a ", 0, first.start()
        )

        close = re.match(
            r"\s*</a>",
            source[last.end():],
        )

        if (
            a < 0

            or not re.fullmatch(
                r"<a\b[^>]*>\s*",
                source[a:first.start()],
            )

            or not close
        ):

            raise ValueError(
                "Legacy project links do not "
                "match expected structure"
            )

        b = last.end() + close.end()

        if len([
            m for m in pics
            if a <= m.start() < b
        ]) != len(old):

            raise ValueError(
                "Unexpected pictures in "
                "legacy project region"
            )

    return (
        source[:a]
        + block
        + source[b:]
    )


# ======================================
# FULL PROFILE LOCAL PREVIEWS
# ======================================

def preview(cards, mode):

    def image(path, width="100%"):

        return (
            f'<img src="{path.resolve().as_uri()}" '
            f'style="width:{width};'
            f'vertical-align:top"/>'
        )

    studio = ASSETS / "studio" / mode

    parts = [
        image(studio / "intro.svg")
    ]

    for i in range(0, len(cards), 2):

        parts.append(
            "<p>" + "".join(
                f'<a href="{c["url"]}">'
                + image(
                    OUT / mode / f"{c['id']}.svg",
                    "49%",
                )
                + "</a>"

                for c in cards[i:i+2]

            ) + "</p>"
        )

    parts.append(
        image(studio / "toolkit.svg")
    )

    parts.append(
        image(studio / "tail.svg")
    )

    parts.append("".join(
        image(
            ASSETS / "connect" / mode / f"{name}.svg",
            "49%",
        )

        for name in ("linkedin", "portfolio")

        if (
            ASSETS / "connect" / mode / f"{name}.svg"
        ).exists()
    ))

    if (studio / "signoff.svg").exists():

        parts.append(
            image(studio / "signoff.svg")
        )

    bg = (
        "#0d1117" if mode == "dark" else "#fff"
    )

    path = (
        Path(gettempdir())
        / f"naily-project-grid-{mode}.html"
    )

    path.write_text(
        f'<!doctype html>'
        f'<meta charset="utf-8">'
        f'<title>Naily - {mode}</title>'
        f'<body style="margin:32px;background:{bg}">'
        f'<main style="max-width:900px;'
        f'margin:auto;text-align:center">'
        f'{"".join(parts)}'
        f'</main></body>',
        encoding="utf-8",
    )

    print(f"Preview: {path}")


# ======================================
# MAIN GENERATOR
# ======================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--preview",
        action="store_true",
    )

    args = parser.parse_args()

    all_owned = repositories()

    live = [
        r for r in all_owned
        if eligible(r)
    ]

    # Preserve established project ordering.
    # New repositories follow automatically.

    order = {
        name: i
        for i, name in enumerate(CURATED)
    }

    live.sort(
        key=lambda r: order.get(
            r["name"].casefold(),
            len(order),
        )
    )

    own_count = len(live)

    collaborations = discover_collaborations(
        api,
        OWNER,
    )

    existing_ids = {
        repo["id"]
        for repo in live
    }

    live.extend(
        repo for repo in collaborations
        if repo["id"] not in existing_ids
    )

    print(f"Owned repositories: {own_count}")

    print(
        f"Collaborative repositories: "
        f"{len(live) - own_count}"
    )

    cards = [
        card_data(repo)
        for repo in live
    ]

    readme = ROOT / "README.md"

    updated = update_readme(
        readme.read_text(encoding="utf-8"),
        cards,
    )

    # Include the public profile repository as
    # technology evidence, not as a project card.

    toolkit_repositories = live + [
        repo for repo in all_owned

        if repo["name"].casefold() == OWNER.casefold()

        and repo.get("private") is False

        and not repo.get("archived")
    ]

    updated = insert_toolkit(updated)

    # Prepare and validate artwork before writing.

    generated = {
        OUT / mode / f"{c['id']}.svg":
        render_card(c, mode)

        for c in cards
        for mode in ("dark", "light")
    }

    generated.update(
        build_toolkit(
            toolkit_repositories,
            api,
            OWNER,
            canonical,
            label,
            icon,
            font_css,
            MOTION,
            PALETTES,
        )
    )

    for mode in ("dark", "light"):

        (OUT / mode).mkdir(
            parents=True,
            exist_ok=True,
        )

    for path, svg in generated.items():

        path.write_text(
            svg, encoding="utf-8"
        )

    readme.write_text(
        updated, encoding="utf-8"
    )

    # Remove obsolete cards for repositories
    # that are no longer eligible.

    for mode in ("dark", "light"):

        for path in (OUT / mode).glob("*.svg"):

            if (
                path not in generated
                and path.stem.isdecimal()
            ):

                path.unlink()

    for c in cards:

        print(
            f"{c['title']} | "
            f"{', '.join(c['stack'])}"
        )

    print(
        f"Generated {len(cards)} public "
        f"project cards in both themes."
    )

    if args.preview:

        for mode in ("dark", "light"):

            preview(cards, mode)


if __name__ == "__main__":

    main()
