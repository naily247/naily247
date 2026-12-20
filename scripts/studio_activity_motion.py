import random
import re


def motion_css():
    return """<style>
@keyframes actMetricIn {
    from {opacity:.45;transform:translateY(4px)}
    to {opacity:1;transform:translateY(0)}
}
@media (prefers-reduced-motion:no-preference) {
    .activity-metric-motion {
        animation:actMetricIn .85s ease-out both;
    }
}
@media (prefers-reduced-motion:reduce) {
    .activity-decoration {
        display:none!important;
    }
}
</style>"""


def ink(mode):
    return "#F0E4FF" if mode == "dark" else "#49345F"


def signal(add, mode, d, duration, phase):

    for name, width, dash, offset, strength in (
        ("tail", 1.35, "14 106", 14, ".82"),
        ("head", 2.05, "4 116", 4, "1"),
    ):

        values = ";".join(
            str(offset + n)
            for n in (0,0,-14,-49,-49,-97,-120,-120)
        )

        timing = "0;.025;.1;.35;.39;.68;.82;1"

        fade = (
            f"0;0;{strength};{strength};"
            f"{strength};{strength};0;0"
        )

        attrs = (
            f'dur="{duration}s" '
            f'begin="{phase}s" '
            f'repeatCount="indefinite"'
        )

        add(
            f'<path class="activity-decoration '
            f'activity-corridor-{name}" '
            f'd="{d}" pathLength="100" '
            f'stroke="{ink(mode)}" '
            f'stroke-width="{width}" '
            f'stroke-dasharray="{dash}" '
            f'stroke-dashoffset="{offset}" '
            f'stroke-linecap="round" '
            f'stroke-linejoin="round" '
            f'fill="none" opacity="0" '
            f'aria-hidden="true" pointer-events="none">'

            f'<animate attributeName="stroke-dashoffset" '
            f'values="{values}" keyTimes="{timing}" {attrs}/>'

            f'<animate attributeName="opacity" '
            f'values="{fade}" keyTimes="{timing}" {attrs}/>'

            f'</path>'
        )


def draw_corridors(add, mode, x0, y0, step, cell, weeks):

    if weeks < 3 or step-cell < 2.4:
        return

    rng = random.Random(28741 + weeks)
    gap = (step-cell)/2

    def walk(start, length):

        route = [start]

        for _ in range(length):

            x, y = route[-1]

            options = [
                (x+a, y+b)
                for a,b in ((1,0),(-1,0),(0,1),(0,-1))
                if 1 <= x+a < weeks
                and 1 <= y+b <= 6
                and (x+a,y+b) not in route[-7:]
            ]

            if not options:
                break

            route.append(rng.choice(options))

        return route

    routes = []

    for i, f in enumerate((.14,.36,.64,.87)):

        route = walk(
            (
                max(1,min(weeks-1,round(weeks*f))),
                rng.randint(1,6),
            ),
            32,
        )

        if len(route) >= 5:

            routes.append((
                route,
                (13.8,17.3,15.1,19.6)[i],
                (-2,-5,-8,-11)[i],
            ))

    if routes:

        trunk = routes[0][0]
        branch = walk(trunk[len(trunk)//2],21)

        if len(branch) >= 5:
            routes.append((branch,16.9,-3.7))

    for route, duration, phase in routes:

        d = "M" + " L".join(
            f"{x0+c*step-gap:.2f} {y0+r*step-gap:.2f}"
            for c,r in route
        )

        signal(add,mode,d,duration,phase)


def pulse(add, mode, geometry, index, width=1.25):

    add(
        f'<path class="activity-decoration activity-cap-pulse" '
        f'd="{geometry}" stroke="{ink(mode)}" '
        f'stroke-width="{width}" stroke-linecap="round" '
        f'fill="none" opacity="0" aria-hidden="true" '
        f'pointer-events="none">'
        f'<animate attributeName="opacity" '
        f'values="0;.95;.35;0;0" '
        f'keyTimes="0;.17;.34;.6;1" '
        f'dur="6.8s" begin="{-index*.43}s" '
        f'repeatCount="indefinite"/>'
        f'</path>'
    )


def draw_chart_pulse(add, mode, x, top, width, index, best):

    pulse(
        add, mode,
        f"M{x+1:.2f} {top-.8:.2f}H{x+width-1:.2f}",
        index,
        1.8 if best else 1.15,
    )


def draw_language_signal(add, mode, y):

    signal(
        add,mode,
        f"M70 {y+143:.2f}H1130",
        12.6,-4.8,
    )


def draw_legend_pulse(add, mode, x, py, index):

    pulse(
        add,mode,
        f"M{x-2} {py-14}h14v14h-14Z",
        index,.9,
    )


def preserve_calendar(svg):

    def clean(match):

        tag = match.group(0)

        classes = re.search(
            r'\bclass="([^"]*)"',
            tag,
        )

        if classes and {
            "studio-activity-cell",
            "kinetic-calendar",
        } & set(classes.group(1).split()):

            return re.sub(
                r'\s+(?:class|style)="[^"]*"',
                "",
                tag,
            )

        return tag

    return re.sub(r'<rect\b[^>]*>',clean,svg)
