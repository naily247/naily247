from pathlib import Path
from collections import defaultdict
from urllib.parse import quote
from html import escape

import base64
import json
import math
import re
import xml.etree.ElementTree as ET

from render_page import ASSETS, SVG


# ======================================
# TECHNOLOGY IDENTIFICATION CATALOG
# ======================================

# These are detection rules, not manually
# maintained project technology lists.

LANGUAGE_SLUGS = {
    "javascript": "javascript",
    "typescript": "typescript",
    "html": "html5",
    "css": "css3",
    "python": "python",
    "java": "java",
    "kotlin": "kotlin",
    "c++": "cplusplus",
    "c#": "csharp",
    "shell": "gnubash",
    "scss": "sass",
    "vue": "vuedotjs",
    "sql": "sql",
}

STACK_PACKAGES = {
    "react": "react",
    "next": "nextdotjs",
    "express": "express",
    "fastify": "fastify",
    "mongoose": "mongodb",
    "mongodb": "mongodb",
    "pg": "postgresql",
    "mysql": "mysql",
    "mysql2": "mysql",
    "prisma": "prisma",
    "@prisma/client": "prisma",
    "tailwindcss": "tailwindcss",
    "@tailwindcss/vite": "tailwindcss",
    "@tailwindcss/postcss": "tailwindcss",
    "framer-motion": "motion",
    "motion": "motion",
    "gsap": "gsap",
    "vue": "vuedotjs",
    "svelte": "svelte",
    "@angular/core": "angular",
    "@nestjs/core": "nestjs",
    "typescript": "typescript",
    "bootstrap": "bootstrap",
    "firebase": "firebase",
    "socket.io": "socketdotio",
    "redis": "redis",
    "axios": "axios",
    "leaflet": "leaflet",
    "three": "threedotjs",
    "@react-three/fiber": "threedotjs",
}

TOOL_PACKAGES = {
    "vite": "vite",
    "@vitejs/plugin-react": "vite",
    "webpack": "webpack",
    "eslint": "eslint",
    "prettier": "prettier",
    "jest": "jest",
    "vitest": "vitest",
    "playwright": "playwright",
    "@playwright/test": "playwright",
    "cypress": "cypress",
    "nodemon": "nodemon",
    "postcss": "postcss",
    "husky": "husky",
}

PYTHON_STACKS = {
    "django": "django",
    "flask": "flask",
    "fastapi": "fastapi",
    "numpy": "numpy",
    "pandas": "pandas",
    "tensorflow": "tensorflow",
    "torch": "pytorch",
    "scikit-learn": "scikitlearn",
    "pymongo": "mongodb",
    "psycopg": "postgresql",
    "mysql-connector-python": "mysql",
}

PYTHON_TOOLS = {
    "pytest": "pytest",
    "ruff": "ruff",
    "black": "black",
    "poetry": "poetry",
}

DISPLAY_NAMES = {
    "nestjs": "NestJS",
    "githubactions": "GitHub Actions",
    "github": "GitHub",
    "git": "Git",
    "vite": "Vite",
    "npm": "npm",
    "pnpm": "pnpm",
    "yarn": "Yarn",
    "eslint": "ESLint",
    "postcss": "PostCSS",
    "gradle": "Gradle",
    "apachemaven": "Maven",
    "gnubash": "Shell",
    "junit": "JUnit",
    "springboot": "Spring Boot",
    "scikitlearn": "scikit-learn",
    "pytorch": "PyTorch",
    "threedotjs": "Three.js",
    "socketdotio": "Socket.IO",
    "gsap": "GSAP",
    "fastapi": "FastAPI",
}

IGNORED_DIRECTORIES = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "vendor",
    "dist",
    "build",
    ".next",
    "__pycache__",
    ".gradle",
    "coverage",
}

MANIFEST_NAMES = {
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "build.gradle",
    "build.gradle.kts",
    "pom.xml",
    "schema.prisma",
}


# ======================================
# PUBLIC REPOSITORY INSPECTION
# ======================================

def inspect_repository(repo, api, owner):

    repo_owner = repo["owner"]["login"]
    repo_name = repo["name"]

    base = (
        f"/repos/{quote(repo_owner, safe='')}/"
        f"{quote(repo_name, safe='')}"
    )

    external = (
        repo_owner.casefold() != owner.casefold()
    )

    def request(suffix):

        return api(
            base + suffix,
            anonymous=external,
        )

    stacks = {}
    tools = {}

    def stack(slug, display=None):

        stacks[slug] = display

    def tool(slug, display=None):

        tools[slug] = display

    # Git repositories hosted on GitHub.

    tool("git")
    tool("github")

    # ==================================
    # LIVE LANGUAGE INFORMATION
    # ==================================

    languages = request("/languages")

    if not isinstance(languages, dict):

        raise RuntimeError(
            f"Invalid language metadata: {repo_name}"
        )

    total_bytes = sum(languages.values())

    for language, amount in languages.items():

        # Ignore negligible language fragments
        # unless they are the primary language.

        if (
            total_bytes
            and amount / total_bytes < .01
            and language != repo.get("language")
        ):

            continue

        slug = LANGUAGE_SLUGS.get(
            language.lower(),

            re.sub(
                r"[^a-z0-9]",
                "",
                language.lower(),
            ),
        )

        if slug:

            stack(slug, language)

    # Empty repositories have no tree.

    if repo.get("size") == 0:

        return tools, stacks

    # ==================================
    # LIVE REPOSITORY FILE STRUCTURE
    # ==================================

    branch = quote(
        repo.get("default_branch", "main"),
        safe="",
    )

    tree = request(
        f"/git/trees/{branch}?recursive=1"
    )

    if (
        not isinstance(tree, dict)
        or tree.get("truncated")
    ):

        raise RuntimeError(
            f"Incomplete file inventory: {repo_name}"
        )

    entries = [
        entry

        for entry in tree.get("tree", [])

        if entry.get("type") == "blob"

        and not set(
            Path(entry["path"]).parts
        ) & IGNORED_DIRECTORIES
    ]

    manifests = []

    # ==================================
    # TOOL DETECTION FROM CONFIGURATION
    # ==================================

    for entry in entries:

        path = entry["path"]
        name = Path(path).name.lower()

        if (
            path.startswith(".github/workflows/")
            and name.endswith((".yml", ".yaml"))
        ):

            tool("githubactions")

        if (
            name.startswith("dockerfile")
            or name in {
                "docker-compose.yml",
                "docker-compose.yaml",
                "compose.yml",
                "compose.yaml",
            }
        ):

            tool("docker")

        if name == "package-lock.json":

            tool("npm")

        if name == "yarn.lock":

            tool("yarn")

        if name == "pnpm-lock.yaml":

            tool("pnpm")

        if name.startswith("vite.config."):

            tool("vite")

        if (
            name.startswith("eslint.config.")
            or name.startswith(".eslintrc")
        ):

            tool("eslint")

        if (
            name.startswith("prettier.config.")
            or name.startswith(".prettierrc")
        ):

            tool("prettier")

        if name.startswith(("build.gradle", "gradlew")):

            tool("gradle")

        if name == "pom.xml":

            tool("apachemaven")

        if name.endswith(".sql"):

            stack("sql")

        if name == "androidmanifest.xml":

            stack("android")

        if name.endswith((".fig", ".figma")):

            tool("figma")

        if name == "schema.prisma":

            stack("prisma")

        if (
            name in MANIFEST_NAMES

            and entry.get("size", 0) <= 150000
        ):

            manifests.append(path)

    # ==================================
    # DEPENDENCY INSPECTION
    # ==================================

    # Read up to four relevant manifests
    # per repository to control API usage.

    manifests = sorted(
        manifests,
        key=lambda path: (
            path.count("/"),
            path,
        ),
    )[:4]

    for path in manifests:

        data = request(
            f"/contents/{quote(path, safe='/')}"
            f"?ref={branch}"
        )

        if data.get("encoding") != "base64":

            continue

        content = base64.b64decode(
            data["content"]
        ).decode(
            "utf-8",
            errors="replace",
        )

        lower = content.lower()

        name = Path(path).name

        if name == "package.json":

            manifest = json.loads(content)

            deps = set(
                manifest.get("dependencies", {})
            ) | set(
                manifest.get("devDependencies", {})
            )

            for package, slug in STACK_PACKAGES.items():

                if package in deps:

                    stack(slug)

            for package, slug in TOOL_PACKAGES.items():

                if package in deps:

                    tool(slug)

            if (
                deps & {
                    "express",
                    "fastify",
                    "next",
                    "@nestjs/core",
                }

                or manifest.get("engines", {}).get("node")
            ):

                stack("nodedotjs")

        elif name.startswith("build.gradle"):

            tool("gradle")

            if "com.android.application" in lower:

                stack("android")

            if "org.jetbrains.kotlin" in lower:

                stack("kotlin")

            if "junit" in lower:

                tool("junit")

            if "firebase" in lower:

                stack("firebase")

        elif name == "pom.xml":

            tool("apachemaven")

            if "spring-boot" in lower:

                stack("springboot")

            if "mysql-connector" in lower:

                stack("mysql")

            if "postgresql" in lower:

                stack("postgresql")

            if "junit" in lower:

                tool("junit")

        elif name == "schema.prisma":

            stack("prisma")

            for provider, slug in (
                ("postgresql", "postgresql"),
                ("mysql", "mysql"),
                ("mongodb", "mongodb"),
                ("sqlite", "sqlite"),
            ):

                if re.search(
                    rf'provider\s*=\s*"{provider}"',
                    lower,
                ):

                    stack(slug)

        else:

            for package, slug in PYTHON_STACKS.items():

                if re.search(
                    r"\b" + re.escape(package) + r"\b",
                    lower,
                ):

                    stack(slug)

            for package, slug in PYTHON_TOOLS.items():

                if re.search(
                    r"\b" + re.escape(package) + r"\b",
                    lower,
                ):

                    tool(slug)

    return tools, stacks


# ======================================
# AGGREGATE TECHNOLOGIES
# ======================================

def collect_inventory(repos, api, owner, canonical):

    inventory = {
        "tools": defaultdict(set),
        "stacks": defaultdict(set),
    }

    labels = {}
    seen = set()

    for repo in repos:

        if repo["id"] in seen:

            continue

        seen.add(repo["id"])

        print(
            f"Inspecting toolkit: "
            f"{repo['owner']['login']}/{repo['name']}"
        )

        tools, stacks = inspect_repository(
            repo,
            api,
            owner,
        )

        for category, items in (
            ("tools", tools),
            ("stacks", stacks),
        ):

            for slug, display in items.items():

                slug = canonical(slug)

                inventory[category][slug].add(
                    repo["id"]
                )

                if display:

                    labels[slug] = display

    return inventory, labels, len(seen)


# ======================================
# TWO-COLUMN TOOLKIT ARTWORK
# ======================================

def render_toolkit(
    inventory,
    labels,
    repo_count,
    mode,
    p,
    icon,
    label,
    font_css,
    motion,
):

    W = 1200

    accent = (
        "#FF315D"
        if mode == "dark"
        else "#B20C47"
    )

    panels = [
        (
            "Used tools",
            inventory["tools"],
            45,
            2,
        ),

        (
            "Technology stack",
            inventory["stacks"],
            610,
            3,
        ),
    ]

    panel_width = 545
    panel_top = 150
    row_height = 100

    rows = [
        max(1, math.ceil(len(items) / cols))

        for _, items, _, cols in panels
    ]

    panel_height = 90 + max(rows) * row_height

    H = panel_top + panel_height + 25

    output = [
        f'<svg xmlns="{SVG}" '
        f'width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img">',

        '<title>Live engineering toolkit</title>',

        f'<style>{font_css()}{motion}</style>',

        f'''
<defs>

    <linearGradient id="toolkit-surface">
        <stop stop-color="{p["bg"]}"/>
        <stop offset="1"
            stop-color="{p["surface"]}"/>
    </linearGradient>

    <radialGradient id="toolkit-rose"
        cx="0%" cy="100%" r="80%">

        <stop stop-color="{accent}"
            stop-opacity=".19"/>

        <stop offset="1"
            stop-color="{accent}"
            stop-opacity="0"/>

    </radialGradient>

    <radialGradient id="toolkit-violet"
        cx="100%" cy="0%" r="90%">

        <stop stop-color="{p["rose"]}"
            stop-opacity=".13"/>

        <stop offset="1"
            stop-color="{p["rose"]}"
            stop-opacity="0"/>

    </radialGradient>

    <linearGradient id="toolkit-border">

        <stop stop-color="{accent}"
            stop-opacity=".6"/>

        <stop offset=".5"
            stop-color="{p["line"]}"
            stop-opacity=".25"/>

        <stop offset="1"
            stop-color="{p["rose"]}"
            stop-opacity=".8"/>

    </linearGradient>

</defs>
'''
    ]

    def text(
        x, y,
        value,
        size,
        color,
        title=False,
        anchor="start",
    ):

        family = (
            "PageTitle,Georgia,serif"
            if title
            else "PageBody,Arial,sans-serif"
        )

        output.append(
            f'<text x="{x}" y="{y}" '
            f'font-family="{family}" '
            f'font-size="{size}" '
            f'text-anchor="{anchor}" '
            f'fill="{color}">'
            f'{escape(str(value))}</text>'
        )

    # Section heading

    text(
        70, 66,
        "Engineering toolkit",
        48,
        p["ink"],
        title=True,
    )

    output.append(
        f'<path d="M70 94H130" '
        f'stroke="{accent}" stroke-width="2.8"/>'
    )

    text(
        70, 125,
        f"Detected across {repo_count} public repositories",
        18,
        p["muted"],
    )

    sequence = 0

    # ==================================
    # RENDER THE TWO PANELS
    # ==================================

    for title, items, x, cols in panels:

        for gradient in (
            "toolkit-surface",
            "toolkit-rose",
            "toolkit-violet",
        ):

            output.append(
                f'<rect x="{x}" y="{panel_top}" '
                f'width="{panel_width}" '
                f'height="{panel_height}" '
                f'rx="9" fill="url(#{gradient})"/>'
            )

        output.append(
            f'<rect x="{x}" y="{panel_top}" '
            f'width="{panel_width}" '
            f'height="{panel_height}" '
            f'rx="9" fill="none" '
            f'stroke="url(#toolkit-border)" '
            f'stroke-width="1"/>'
        )

        text(
            x + 25,
            panel_top + 42,
            title,
            31,
            p["ink"],
            title=True,
        )

        text(
            x + panel_width - 25,
            panel_top + 39,
            str(len(items)),
            17,
            p["muted"],
            anchor="end",
        )

        output.append(
            f'<path d="M{x+25} {panel_top+58}'
            f'H{x+panel_width-25}" '
            f'stroke="{p["line"]}" '
            f'opacity=".55" fill="none"/>'
        )

        # Most frequently observed technologies
        # appear first.

        ordered = sorted(
            items,

            key=lambda slug: (
                -len(items[slug]),
                DISPLAY_NAMES.get(
                    slug,
                    labels.get(slug, label(slug)),
                ).casefold(),
            ),
        )

        if not ordered:

            text(
                x + 25,
                panel_top + 110,
                "No detectable entries yet.",
                18,
                p["muted"],
            )

        cell_width = (
            panel_width - 28
        ) / cols

        for index, slug in enumerate(ordered):

            row, col = divmod(index, cols)

            cx = (
                x + 14
                + (col + .5) * cell_width
            )

            cy = (
                panel_top + 80
                + row * row_height
            )

            sequence += 1

            display = DISPLAY_NAMES.get(
                slug,
                labels.get(slug, label(slug)),
            )

            # Original SVG icon, enlarged from
            # the existing project-card renderer.

            output.append(
                f'<g class="grid-tech" '
                f'style="--phase:-{sequence*.18:.2f}s">'
                f'<g transform="translate({cx-21} {cy}) '
                f'scale(1.8)">'
            )

            output.append(
                icon(
                    slug,
                    0,
                    0,
                    p,
                    sequence,
                )
            )

            output.append("</g></g>")

            size = min(
                18,

                int(
                    (cell_width - 14)
                    / (.62 * max(1, len(display)))
                ),
            )

            text(
                cx,
                cy + 66,
                display,
                size,
                p["ink"],
                anchor="middle",
            )

        bottom = panel_top + panel_height - 1

        output.append(
            f'<path class="grid-signal" '
            f'd="M{x+12} {bottom}H{x+panel_width-12}" '
            f'pathLength="100" '
            f'stroke="{accent}" stroke-width="2" '
            f'stroke-dasharray="14 86" '
            f'opacity="0" fill="none"/>'
        )

    output.append("</svg>")

    result = "\n".join(output)

    root = ET.fromstring(result)

    ids = [
        node.get("id")

        for node in root.iter()

        if node.get("id")
    ]

    if len(ids) != len(set(ids)):

        raise ValueError(
            f"Duplicate toolkit SVG IDs: {mode}"
        )

    return result


# ======================================
# GENERATE BOTH THEME EDITIONS
# ======================================

def build_toolkit(
    repos,
    api,
    owner,
    canonical,
    label,
    icon,
    font_css,
    motion,
    palettes,
):

    inventory, labels, count = collect_inventory(
        repos,
        api,
        owner,
        canonical,
    )

    print(
        f"Detected {len(inventory['tools'])} tools "
        f"and {len(inventory['stacks'])} technologies."
    )

    return {
        ASSETS / "studio" / mode / "toolkit.svg":

        render_toolkit(
            inventory,
            labels,
            count,
            mode,
            palettes[mode],
            icon,
            label,
            font_css,
            motion,
        )

        for mode in ("dark", "light")
    }


# ======================================
# README TOOLKIT INTEGRATION
# ======================================

START = "<!-- LIVE-TOOLKIT:START -->"
END = "<!-- LIVE-TOOLKIT:END -->"

def insert_toolkit(source):

    block = f"""
{START}

<picture>
  <source
    media="(prefers-color-scheme: dark)"
    srcset="assets/studio/dark/toolkit.svg"
  />
  <source
    media="(prefers-color-scheme: light)"
    srcset="assets/studio/light/toolkit.svg"
  />
  <img
    src="assets/studio/light/toolkit.svg"
    width="100%"
    alt="Live engineering toolkit: tools and technology stack"
  />
</picture>

{END}
"""

    if START in source or END in source:

        if (
            source.count(START) != 1
            or source.count(END) != 1
            or source.index(START) > source.index(END)
        ):

            raise ValueError(
                "Invalid toolkit markers"
            )

        a = source.index(START)
        b = source.index(END) + len(END)

        return (
            source[:a]
            + block.strip()
            + source[b:]
        )

    pics = list(re.finditer(
        r"<picture\b[^>]*>.*?</picture>",
        source,
        re.S | re.I,
    ))

    tails = [
        match

        for match in pics

        if re.search(
            r"assets/studio/(?:dark|light)/tail\.svg",
            match.group(),
        )
    ]

    if len(tails) != 1:

        raise ValueError(
            "Could not identify the profile tail."
        )

    position = tails[0].start()

    return (
        source[:position]
        + block
        + "\n"
        + source[position:]
    )
