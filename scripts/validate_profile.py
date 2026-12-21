from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]

readme = (ROOT / "README.md").read_text(
    encoding="utf-8"
)

references = set(
    re.findall(
        r"assets/[A-Za-z0-9_./-]+\.svg",
        readme,
    )
)

expected = set()

for mode in ("dark", "light"):

    for filename in (
        "intro",
        "toolkit",
        "tail",
        "signoff",
    ):
        expected.add(
            f"assets/studio/{mode}/{filename}.svg"
        )

    for name in ("linkedin", "portfolio"):
        expected.add(
            f"assets/connect/{mode}/{name}.svg"
        )

    projects = sorted(
        (ROOT / "assets/projects" / mode).glob(
            "*.svg"
        )
    )

    if not projects:
        raise RuntimeError(
            f"No project cards for {mode} theme"
        )

    expected.update(
        path.relative_to(ROOT).as_posix()
        for path in projects
    )

dark = {
    path.name
    for path in (
        ROOT / "assets/projects/dark"
    ).glob("*.svg")
}

light = {
    path.name
    for path in (
        ROOT / "assets/projects/light"
    ).glob("*.svg")
}

if dark != light:
    raise RuntimeError("Theme project cards do not match.")

missing = expected - references

if missing:
    raise RuntimeError(
        f"Expected assets absent from README: {missing}"
    )

for relative in sorted(references):

    path = ROOT / relative

    if not path.is_file():
        raise FileNotFoundError(path)

    if not path.stat().st_size:
        raise RuntimeError(f"Empty asset: {path}")

    root = ET.parse(path).getroot()

    ids = [
        node.get("id")
        for node in root.iter()
        if node.get("id")
    ]

    if len(ids) != len(set(ids)):
        raise RuntimeError(
            f"Duplicate SVG IDs: {path}"
        )

    print(f"Validated: {relative}")

generated = set()

for folder in ("studio", "projects", "connect"):

    generated.update(
        path.relative_to(ROOT).as_posix()
        for path in (
            ROOT / "assets" / folder
        ).rglob("*.svg")
    )

unused = generated - references

if unused:
    raise RuntimeError(
        f"Unused generated SVGs: {sorted(unused)}"
    )

snapshot = ROOT / "assets/studio/activity-data.json"

json.loads(
    snapshot.read_text(encoding="utf-8")
)

print()
print(f"PASS: {len(references)} active SVG assets.")
print(f"PASS: {len(dark)} projects in both themes.")
print("PASS: Activity snapshot is valid.")
print("PASS: No obsolete generated SVGs.")
