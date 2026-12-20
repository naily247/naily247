from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "connect"

THEMES = {
    "dark": {
        "base": "#0D0B14",
        "surface": "#1E1829",
        "depth": "#352E46",
        "line": "#6B5F84",
        "title": "#F4F2FA",
        "muted": "#B8AFCC",
        "accent": "#FF295E",
        "glow": "#B81849",
        "strength": ".24",
    },
    "light": {
        "base": "#F4F2FA",
        "surface": "#EBE7F1",
        "depth": "#DCD5E7",
        "line": "#B8AFCC",
        "title": "#1E1829",
        "muted": "#514663",
        "accent": "#B41247",
        "glow": "#D82458",
        "strength": ".12",
    },
}


def linkedin_icon():

    return '''
    <g transform="translate(28 48)">

        <rect class="contact-link-pulse"
              x="-3" y="-3"
              width="50" height="50"
              rx="5"
              fill="none"
              stroke-width="1.4"
              opacity="0"/>

        <rect class="contact-link-pulse contact-pulse-second"
              x="-3" y="-3"
              width="50" height="50"
              rx="5"
              fill="none"
              stroke-width="1"
              opacity="0"/>

        <rect width="44" height="44" rx="3"
              fill="#0A66C2"/>

        <circle cx="11" cy="11" r="3.2"
                fill="#FFFFFF"/>

        <path d="M8 17H14V36H8Z
                 M18 17H24V20
                 C26 17 29 16 32 16
                 C37 16 38 20 38 25
                 V36H32V26
                 C32 22 31 21 28 21
                 C25 21 24 23 24 26
                 V36H18Z"
              fill="#FFFFFF"/>
    </g>
    '''


def portfolio_icon(color, accent):

    return f'''
    <g transform="translate(28 48)"
       fill="none"
       stroke="{color}"
       stroke-width="2">

        <rect x="1" y="4"
              width="42" height="35"
              rx="3"/>

        <path d="M1 13H43"/>

        <path d="M7 8.5H9
                 M13 8.5H15
                 M19 8.5H21"
              stroke="{accent}"/>

        <path d="M8 21H24
                 M8 27H19
                 M8 33H16"/>


        <path class="contact-browser-signal"
              d="M8 21H24"
              stroke="{accent}"
              stroke-width="2"
              stroke-dasharray="16 16"
              opacity="0"
              style="--length:16;--phase:0s"/>

        <path class="contact-browser-signal"
              d="M8 27H19"
              stroke="{accent}"
              stroke-width="2"
              stroke-dasharray="11 11"
              opacity="0"
              style="--length:11;--phase:.32s"/>

        <path class="contact-browser-signal"
              d="M8 33H16"
              stroke="{accent}"
              stroke-width="2"
              stroke-dasharray="8 8"
              opacity="0"
              style="--length:8;--phase:.64s"/>

        <path class="contact-browser-preview"
              d="M29 20H36V33H29Z"
              fill="{accent}"
              stroke="none"
              opacity=".65"/>
    </g>
    '''


def render(mode, kind):

    from studio_blend import emerged_surface

    p = THEMES[mode]

    if kind == "linkedin":
        title = "LinkedIn"
        subtitle = "Professional network"
        icon = linkedin_icon()

    else:
        title = "Personal portfolio"
        subtitle = "Explore my website"
        icon = portfolio_icon(
            p["muted"],
            p["accent"],
        )

    return f'''
<svg xmlns="http://www.w3.org/2000/svg"
     width="560" height="146"
     viewBox="0 0 560 146">

    <title>{title}</title>

    <defs>

        <linearGradient id="surface"
                        x1="0" y1="0"
                        x2="1" y2="1">

            <stop offset="0"
                  stop-color="{p['base']}"/>

            <stop offset=".55"
                  stop-color="{p['surface']}"/>

            <stop offset="1"
                  stop-color="{p['depth']}"/>
        </linearGradient>

        <linearGradient id="illumination"
                        x1="0" y1="1"
                        x2="1" y2="0">

            <stop offset="0"
                  stop-color="{p['glow']}"
                  stop-opacity="{p['strength']}"/>

            <stop offset=".55"
                  stop-color="{p['glow']}"
                  stop-opacity="0"/>
        </linearGradient>

        <linearGradient id="border">

            <stop offset="0"
                  stop-color="{p['accent']}"
                  stop-opacity=".05"/>

            <stop offset=".3"
                  stop-color="{p['accent']}"
                  stop-opacity=".65"/>

            <stop offset=".72"
                  stop-color="{p['line']}"
                  stop-opacity=".65"/>

            <stop offset="1"
                  stop-color="{p['line']}"
                  stop-opacity=".05"/>

        </linearGradient>

        <filter id="edge-glow">
            <feGaussianBlur stdDeviation="2.5"/>
        </filter>

    </defs>

    <style>
        @keyframes edge-travel {{
            from {{ stroke-dashoffset: 550; }}
            to {{ stroke-dashoffset: 0; }}
        }}

        @media (prefers-reduced-motion: no-preference) {{
            .moving-edge {{
                animation: edge-travel 5.5s linear infinite;
            }}
        }}

        @keyframes contactConnectionPulse {{
            0%, 100% {{
                transform: scale(1);
                opacity: 0;
            }}
            12% {{
                opacity: .85;
            }}
            48% {{
                transform: scale(1.19);
                opacity: 0;
            }}
            72% {{
                opacity: 0;
            }}
        }}

        @keyframes contactBrowserSignal {{
            0%, 8% {{
                stroke-dashoffset: var(--length);
                opacity: 0;
            }}
            16% {{
                opacity: .95;
            }}
            40%, 52% {{
                stroke-dashoffset: 0;
                opacity: .85;
            }}
            66%, 100% {{
                opacity: 0;
                stroke-dashoffset: 0;
            }}
        }}

        @keyframes contactBrowserPreview {{
            0%, 100% {{
                opacity: .65;
            }}
            35% {{
                opacity: 1;
            }}
            65% {{
                opacity: .45;
            }}
        }}

        @keyframes contactArrowDeparture {{
            0%, 56%, 100% {{
                transform: translate(0, 0);
            }}
            72% {{
                transform: translate(4px, -4px);
            }}
            85% {{
                transform: translate(1px, -1px);
            }}
        }}

        @media (prefers-reduced-motion: no-preference) {{

            .contact-link-pulse {{
                stroke: {"#72B9FF" if mode == "dark" else "#0A66C2"};
                transform-box: fill-box;
                transform-origin: center;

                animation:
                    contactConnectionPulse
                    5s ease-out infinite;
            }}

            .contact-pulse-second {{
                animation-delay: .6s;
            }}

            .contact-browser-signal {{
                animation:
                    contactBrowserSignal
                    5.4s ease-in-out
                    var(--phase)
                    infinite;
            }}

            .contact-browser-preview {{
                animation:
                    contactBrowserPreview
                    4.6s ease-in-out infinite;
            }}

            .contact-arrow-v4 {{
                animation:
                    contactArrowDeparture
                    4.2s ease-in-out infinite
                    !important;
            }}

        }}

    </style>

    {emerged_surface(mode, "contact-card", 7, 8, 546, 130)}

    <g opacity=".65"
       mask="url(#emerge-contact-card-mask-x)">

        <path class="moving-edge"
              d="M20 121H540"
              stroke="{p['accent']}"
              stroke-width="1.3"
              stroke-dasharray="75 475"
              stroke-opacity=".85"/>

    </g>

    {icon}

    <text x="94" y="66"
          font-family="Georgia, serif"
          font-size="30"
          font-weight="bold"
          fill="{p['title']}">{title}</text>

    <text x="96" y="94"
          font-family="Arial, sans-serif"
          font-size="17"
          fill="{p['muted']}">{subtitle}</text>

    <path class="contact-arrow-v4" d="M510 57H530V77
             M530 57L507 80"
          fill="none"
          stroke="{p['accent']}"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"/>

</svg>
'''


for mode in THEMES:

    directory = OUTPUT / mode

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    for kind in ("linkedin", "portfolio"):

        from studio_motion import apply_motion

        svg = apply_motion(
            render(mode, kind),
            directory / f"{kind}.svg",
        )

        from studio_idle import apply_idle_motion

        svg = apply_idle_motion(
            svg,
            "contact",
            mode,
        )

        ET.fromstring(svg)

        path = directory / f"{kind}.svg"

        path.write_text(
            svg.strip(),
            encoding="utf-8",
        )

        print(f"Created: {path.relative_to(ROOT)}")
