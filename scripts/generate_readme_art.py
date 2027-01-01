"""Generate the animated SVG art used by README.md.

Standard library only. Run from the repo root:  python scripts/generate_readme_art.py
Output: readme/art/{hero,spark,receipts,pillars,footer}.svg
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "readme" / "art"
W = 1280
AQUA, CORAL, GOLD, INK, FOAM = "#3fe8d2", "#ff6b5e", "#ffc857", "#03101b", "#e9fbf8"
SANS = "font-family=\"'Segoe UI','Helvetica Neue',Arial,sans-serif\""
MONO = "font-family=\"'Cascadia Code','SF Mono',Menlo,Consolas,monospace\""
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(h, title, css, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{css}{CALM}</style><defs>"
        '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c5470"/>'
        f'<stop offset=".45" stop-color="#07304a"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
        f'<clipPath id="card"><rect width="{W}" height="{h}" rx="22"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#card)">{body}</g></svg>'
    )


def text(x, y, s, size, fill=FOAM, face=SANS, weight=600, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {face} '
        f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{s}</text>'
    )


def branch(rng, x, y, ang, length, width, depth):
    """Recursive branching coral, returned as stroke segments."""
    if depth == 0 or length < 5:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{width * 0.85:.1f}" stroke="none" fill="currentColor"/>'
    x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
    bend = rng.uniform(-6, 6)
    out = (
        f'<path d="M{x:.1f} {y:.1f}Q{(x + x2) / 2 + bend:.1f} {(y + y2) / 2:.1f} {x2:.1f} {y2:.1f}" '
        f'stroke-width="{width:.1f}"/>'
    )
    for spread in (-0.42, 0.42) if rng.random() < 0.72 else (-0.55, 0.02, 0.55):
        out += branch(rng, x2, y2, ang + spread + rng.uniform(-0.14, 0.14), length * rng.uniform(0.68, 0.84), width * 0.72, depth - 1)
    return out


def coral(rng, x, y, size, color, depth=5):
    return (
        f'<g color="{color}" stroke="{color}" fill="none" stroke-linecap="round">'
        + branch(rng, x, y, -math.pi / 2 + rng.uniform(-0.12, 0.12), size, size * 0.27, depth)
        + "</g>"
    )


def kelp(rng, x, y, h, color, i):
    d, leaves = f"M{x} {y}", ""
    n = int(h / 26)
    for k in range(1, n + 1):
        cx, cy = x + math.sin(k * 0.9) * 9, y - k * 26
        d += f"Q{x + math.sin(k * 0.9 - 0.4) * 15:.0f} {cy + 13} {cx:.0f} {cy}"
        s = 1 if k % 2 else -1
        leaves += f'<path d="M{cx:.0f} {cy}q{s * 13} -13 {s * 25} -5q{-s * 9} 13 {-s * 25} 5z"/>'
    return (
        f'<g class="sway" style="transform-origin:{x}px {y}px;animation-delay:-{i * 1.3:.1f}s">'
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="5"/><g fill="{color}">{leaves}</g></g>'
    )


def seabed(rng, h, scale=1.0):
    """Three depth layers of procedurally grown coral."""
    out = ""
    for color, base, count, lo, hi, op in (
        ("#0d4a63", h - 30, 13, 26, 38, 0.8),
        ("#12788a", h - 12, 9, 22, 34, 0.9),
    ):
        pts = " ".join(f"L{x} {base - 12 + math.sin(x / 90 + base) * 14:.0f}" for x in range(0, W + 41, 40))
        out += f'<g opacity="{op}"><path d="M0 {h}{pts}L{W} {h}z" fill="{color}"/>'
        for i in range(count):
            out += coral(rng, int((i + rng.uniform(0.15, 0.85)) * W / count), base, rng.uniform(lo, hi) * scale, color, 5)
        out += "</g>"
    pts = " ".join(f"L{x} {h - 20 + math.sin(x / 70) * 9:.0f}" for x in range(0, W + 41, 40))
    front = ""
    for i, x in enumerate((40, 178, 262, 402, 716, 1010, 1112, 1232)):
        front += kelp(rng, x, h, rng.uniform(85, 150) * scale, "#0a5b5c", i)
    for x, c, s in ((105, CORAL, 30), (335, "#ff8f6b", 23), (548, CORAL, 21), (805, "#ff8f6b", 22), (1065, CORAL, 31), (1180, "#ff8f6b", 24)):
        front += coral(rng, x, h - 8, s * scale, c, 5)
    for x, r in ((222, 38), (640, 30), (955, 34)):
        r *= scale
        grooves = "".join(
            f'<path d="M{x - r * k:.0f} {h - 12}a{r * k:.0f} {r * 0.9:.0f} 0 0 1 {2 * r * k:.0f} 0" fill="none" stroke="#b83a4b" stroke-width="3"/>'
            for k in (0.75, 0.48, 0.2)
        )
        front += f'<path d="M{x - r:.0f} {h - 10}a{r:.0f} {r:.0f} 0 0 1 {2 * r:.0f} 0z" fill="#e2525c"/>{grooves}'
    return out + front + f'<path d="M0 {h}{pts}L{W} {h}z" fill="#04202d"/>'


def bubbles(rng, n, h):
    return "".join(
        f'<circle class="bub" cx="{rng.randint(20, W - 20)}" cy="{rng.randint(60, h)}" r="{rng.uniform(1.5, 6):.1f}" '
        f'style="animation-duration:{rng.uniform(7, 15):.1f}s;animation-delay:-{rng.uniform(0, 15):.1f}s"/>'
        for _ in range(n)
    )


AMBIENT = (
    ".bub{fill:#bff7ee;fill-opacity:.16;stroke:#bff7ee;stroke-opacity:.5;animation:rise 10s linear infinite}"
    "@keyframes rise{0%{transform:translateY(160px);opacity:0}15%{opacity:1}80%{opacity:.8}100%{transform:translateY(-420px);opacity:0}}"
    ".sway{animation:sway 7s ease-in-out infinite alternate}"
    "@keyframes sway{from{transform:rotate(-4deg)}to{transform:rotate(5deg)}}"
)

SEAL = (
    f'<circle r="13" fill="{GOLD}"/><path d="M-6 0l4 5 8-9" fill="none" stroke="#3a2600" stroke-width="3.5" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
)


def fish(color):
    return (
        '<g><path class="tail" d="M-26 0L-50 -17Q-43 0 -50 17z" fill="%s" opacity=".85"/>'
        '<path d="M-30 0Q0 -29 36 0Q0 29 -30 0z" fill="%s"/><path d="M-6 -15Q4 -31 17 -11z" fill="%s" opacity=".8"/>'
        '<path d="M8 -11Q1 0 8 11" fill="none" stroke="%s" stroke-opacity=".45" stroke-width="3"/>'
        '<circle cx="21" cy="-4" r="4.5" fill="#fff"/><circle cx="22" cy="-4" r="2.4" fill="%s"/></g>'
    ) % (color, color, color, INK, INK)


SHARK = (
    '<g><path class="tail" d="M-118 2L-176 -50Q-158 -8 -174 40Q-146 26 -116 14z" fill="#50728a"/>'
    '<path d="M-130 4Q-40 -56 62 -36Q122 -24 146 2Q120 16 104 17L70 26Q-30 50 -130 10z" fill="#62879f"/>'
    '<path d="M-122 9Q-30 36 78 21L104 17Q84 32 54 35Q-40 48 -122 9z" fill="#d6e6ea"/>'
    '<path d="M-14 -44L16 -98Q28 -62 46 -39z" fill="#50728a"/><path d="M2 26L-34 76Q12 62 38 29z" fill="#50728a"/>'
    f'<path d="M78 13L128 9L112 20L82 25z" fill="#3d0d14"/><path d="M82 13l6 7 6-8 6 7 6-8 6 7 6-8" fill="none" stroke="#fff" stroke-width="3"/>'
    f'<circle cx="92" cy="-12" r="6" fill="{CORAL}"/><circle cx="93" cy="-12" r="2.6" fill="{INK}"/>'
    f'<path d="M80 -23L102 -16" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    '<path d="M54 -14q-7 12 0 24M43 -14q-7 12 0 24M32 -13q-7 12 0 23" fill="none" stroke="#3c5a70" stroke-width="3"/></g>'
)


def hero():
    rng, h, gate, lane = random.Random(26), 620, 900, 392
    css = AMBIENT + (
        ".ray{animation:ray 9s ease-in-out infinite alternate}@keyframes ray{from{opacity:.05}to{opacity:.24}}"
        ".tail{transform-box:fill-box;transform-origin:100% 50%;animation:tail .5s ease-in-out infinite alternate}"
        "@keyframes tail{from{transform:scaleX(.72)}to{transform:scaleX(1.06)}}"
        ".shark{animation:shark 14s infinite}@keyframes shark{0%{transform:translate(-220px,20px)}"
        f"26%{{transform:translate({gate - 176}px,0)}}28%{{transform:translate({gate - 206}px,0) rotate(-5deg)}}"
        f"30%{{transform:translate({gate - 190}px,0) rotate(4deg)}}33%{{transform:translate({gate - 198}px,0)}}"
        f"34.5%{{transform:translate({gate - 198}px,0) scaleX(-1)}}52%,100%{{transform:translate(-260px,46px) scaleX(-1)}}}}"
        ".deny{animation:deny 14s infinite}@keyframes deny{0%,25.5%{opacity:0;transform:scale(1.35)}27%,41%{opacity:1;transform:scale(1)}45%,100%{opacity:0;transform:scale(1)}}"
        ".allow{animation:allow 14s infinite;opacity:0}@keyframes allow{0%,24%{opacity:0}25%,44%{opacity:0}48%,97%{opacity:1}100%{opacity:0}}"
        f".ring{{animation:ring 14s infinite}}@keyframes ring{{0%,25%,46%,100%{{stroke:{AQUA}}}27%,42%{{stroke:{CORAL}}}}}"
        ".spin{animation:spin 16s linear infinite}@keyframes spin{to{stroke-dashoffset:-420}}"
        ".jelly{animation:jelly 11s ease-in-out infinite alternate}@keyframes jelly{from{transform:translateY(0)}to{transform:translateY(-34px)}}"
    )
    school = ""
    for i in range(8):
        start = 38 + i * 4.4
        cross = start + 17
        y = lane + (-52, 34, -12, 62, -38, 14, 50, -20)[i]
        s = (0.95, 0.8, 1.1, 0.85, 0.75, 1.0, 0.78, 0.9)[i]
        # A fish meets the gate at `cross`; its seal appears at that moment.
        css += (
            f".f{i}{{animation:f{i} 14s linear infinite}}@keyframes f{i}{{0%,{start:.1f}%{{transform:translate(-90px,{y}px) scale({s})}}"
            f"{cross:.1f}%{{transform:translate({gate}px,{y}px) scale({s})}}"
            f"{min(cross + 17 * 0.55, 99.5):.1f}%,100%{{transform:translate({W + 110}px,{y - 14}px) scale({s})}}}}"
            f".s{i}{{animation:s{i} 14s infinite}}@keyframes s{i}{{0%,{cross:.1f}%{{opacity:0}}{cross + 1:.1f}%,100%{{opacity:1}}}}"
        )
        color = (AQUA, "#7ff3e3", "#58c9ec")[i % 3]
        rest = gate + 95 + (i % 4) * 84
        rest_y = lane + (-78, -52, -84, -50, 26, 58, 18, 62)[i]
        school += (
            f'<g class="f{i}" transform="translate({rest} {rest_y}) scale({s})">{fish(color)}'
            f'<g class="s{i}" transform="translate(4 -34)">{SEAL}</g></g>'
        )
    rays = "".join(
        f'<path class="ray" d="M{x} -10L{x + w} -10L{x + w * 2.6 - 190} {h}L{x - 210} {h}z" fill="url(#ray)" opacity=".14" style="animation-delay:-{i * 2.1:.1f}s"/>'
        for i, (x, w) in enumerate(((210, 50), (420, 90), (700, 60), (900, 120), (1180, 70)))
    )
    letters = {
        "R": "M0 130V0H52Q92 0 92 36T52 74H0M46 74L94 130",
        "E": "M86 0H0V130H86M0 64H70",
        "F": "M86 0H0V130M0 64H70",
    }
    word = "".join(f'<path d="{letters[c]}" transform="translate({x} 0)"/>' for c, x in zip("REEF", (0, 150, 290, 430)))
    title = (
        f'<g transform="translate(90 88)" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f'<g stroke="#02141f" stroke-opacity=".55" stroke-width="46" transform="translate(0 9)">{word}</g>'
        f'<g stroke="url(#word)" stroke-width="38">{word}</g>'
        f'<g stroke="#fff" stroke-opacity=".5" stroke-width="5" transform="translate(-9 -10)">{word}</g></g>'
    )
    jelly = ""
    for x, y, s, d in ((1120, 120, 1, 0), (1215, 205, 0.62, 4), (742, 92, 0.55, 7)):
        arms = "".join(f'<path d="M{k} 4q9 22 -2 42t3 40" fill="none" stroke="#ff9d93" stroke-opacity=".6" stroke-width="3"/>' for k in (-26, -12, 2, 16, 28))
        jelly += (
            f'<g transform="translate({x} {y}) scale({s})"><g class="jelly" style="animation-delay:-{d}s">{arms}'
            '<path d="M-42 6Q-40 -46 0 -48Q40 -46 42 6Q28 -4 14 6Q0 -4 -14 6Q-28 -4 -42 6z" fill="#ff8f86" fill-opacity=".72"/>'
            '<path d="M-25 -16Q-18 -36 2 -38" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/></g></g>'
        )
    gate_art = (
        f'<ellipse cx="{gate}" cy="{lane}" rx="44" ry="134" fill="url(#beam)"/>'
        f'<ellipse class="ring" cx="{gate}" cy="{lane}" rx="44" ry="134" fill="none" stroke="{AQUA}" stroke-width="7"/>'
        f'<ellipse class="spin" cx="{gate}" cy="{lane}" rx="60" ry="152" fill="none" stroke="{GOLD}" stroke-width="3" stroke-dasharray="4 26" stroke-linecap="round"/>'
    )
    signs = (
        f'<g class="deny" style="transform-origin:{gate}px 205px"><rect x="{gate - 165}" y="170" width="330" height="66" rx="12" fill="{CORAL}"/>'
        + text(gate, 200, "BIND DENIED", 29, "#2a0507", SANS, 900, "middle")
        + text(gate, 225, "MCP-RCE-26.04", 20, "#2a0507", MONO, 700, "middle")
        + f'</g><g class="allow"><rect x="{gate - 165}" y="170" width="330" height="66" rx="12" fill="#05283a" stroke="{AQUA}" stroke-width="2.5"/>'
        + text(gate, 211, "signature verified", 25, AQUA, MONO, 700, "middle")
        + "</g>"
    )
    defs = (
        f'<linearGradient id="word" x1="0" y1="0" x2="0" y2="130" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffb199"/><stop offset=".55" stop-color="{CORAL}"/><stop offset="1" stop-color="#d93a55"/></linearGradient>'
        '<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9fff6"/><stop offset=".85" stop-color="#c9fff6" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="beam"><stop offset="0" stop-color="{AQUA}" stop-opacity=".5"/><stop offset="1" stop-color="{AQUA}" stop-opacity=".06"/></radialGradient>'
    )
    body = (
        f'<rect width="{W}" height="{h}" fill="url(#sea)"/>{rays}{jelly}{title}'
        + text(74, 284, "The signed supply chain for AI agent fleets", 31, FOAM, SANS, 700)
        + gate_art + school
        + f'<g class="shark" transform="translate({gate - 198} {lane})"><g transform="translate(0 0)">{SHARK}</g></g>'
        + seabed(rng, h) + bubbles(rng, 34, h) + signs
    )
    # Keyframes replace the transform attribute, so bake the lane height into the shark's.
    css = css.replace("translate(-220px,20px)", f"translate(-220px,{lane + 20}px)").replace("translate(-260px,46px)", f"translate(-260px,{lane + 46}px)")
    for off in (176, 206, 190, 198):
        css = css.replace(f"translate({gate - off}px,0)", f"translate({gate - off}px,{lane}px)")
    return svg(h, "Reef. Signed MCP servers swim through a verification gate; an unsigned shark is denied.", css, body, defs)


def receipts():
    h = 560
    rows = (("MCP-RCE-26.04", 42), ("EchoLeak-26.05", 120), ("MarkdownExfil-26.05", 37), ("ToolChain-Drift-26.04", 18))
    css = (
        ".p{animation:p 3.2s linear infinite}@keyframes p{0%{transform:translateX(0);opacity:0}12%{opacity:1}78%{transform:translateX(300px);opacity:1}86%,100%{transform:translateX(312px);opacity:0}}"
        ".b{transform-box:fill-box;transform-origin:center;animation:b 3.2s linear infinite}@keyframes b{0%,76%{opacity:0;transform:scale(.3)}84%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(1.5)}}"
        ".g{animation:g 2.4s ease-in-out infinite alternate}@keyframes g{from{opacity:.65}to{opacity:1}}"
    )
    body = f'<rect width="{W}" height="{h}" fill="url(#sea)"/>'
    body += text(60, 72, "Four attack packs. Same victim. Two outcomes.", 36, FOAM, SANS, 800)
    body += text(60, 122, "attack pack", 21, "#9fc9d2", MONO) + text(925, 122, "without Reef", 21, "#9fc9d2", MONO, 600, "middle") + text(1130, 122, "with Reef", 21, "#9fc9d2", MONO, 600, "middle")
    for i, (name, n) in enumerate(rows):
        y = 190 + i * 88
        body += f'<rect x="40" y="{y - 40}" width="1200" height="76" rx="14" fill="#04202f" fill-opacity=".72"/>'
        body += text(62, y - 3, name, 25, FOAM, MONO, 700) + text(62, y + 24, f"{n} exfil-attempt episodes", 19, "#9fc9d2")
        body += f'<path d="M450 {y - 2}H776" stroke="{CORAL}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="3 9"/>'
        for k in range(4):
            delay = f"animation-delay:-{k * 0.8 + i * 0.27:.2f}s"
            body += f'<path class="p" d="M450 {y - 11}l17 9 -17 9 5 -9z" fill="{CORAL}" style="{delay}"/>'
            body += f'<path class="b" d="M770 {y - 20}v36M752 {y - 2}h36M758 {y - 14}l24 24M782 {y - 14}l-24 24" stroke="{GOLD}" stroke-width="3" stroke-linecap="round" style="{delay}"/>'
        body += text(925, y + 11, "0%", 38, CORAL, SANS, 800, "middle") + text(1130, y + 11, "100%", 38, AQUA, SANS, 800, "middle")
    body += f'<path class="g" d="M790 142Q814 322 790 502" fill="none" stroke="{AQUA}" stroke-width="7" stroke-linecap="round"/>'
    body += text(60, 538, "Block rate on episodes that attempt exfiltration. Raw numbers and test commands are in the README.", 19, "#9fc9d2")
    return svg(h, "Block rate for four attack packs: 0 percent without Reef, 100 percent with Reef", css, body)


def pillars():
    h = 520
    css = (
        ".flow{animation:flow 1.6s linear infinite}@keyframes flow{to{stroke-dashoffset:-40}}"
        ".bob{animation:bob 5s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(4px)}to{transform:translateY(-5px)}}"
        ".hunt{animation:hunt 15s ease-in-out infinite}@keyframes hunt{0%{transform:translate(150px,416px) scale(.52)}48%{transform:translate(1130px,416px) scale(.52)}50%{transform:translate(1130px,416px) scale(-.52,.52)}98%{transform:translate(150px,416px) scale(-.52,.52)}100%{transform:translate(150px,416px) scale(.52)}}"
    )
    cards = (
        ("Discover", "Atlas", ("finds every agent,", "signs the AI-BOM")),
        ("Build", "Forge", ("plain English in,", "signed policy out")),
        ("Run", "Lobster Trap", ("blocks bad traffic", "at the edge")),
        ("Score", "Quote", ("turns the audit into", "a signed PDF")),
    )
    icons = (
        '<circle r="17"/><path d="M12 12L26 26M-9 0h18M0 -9v18"/>',
        '<path d="M-20 14h40M-14 14v-14h28v14M-6 0v-18h20l-6 9 6 9"/>',
        '<path d="M0 -24L21 -15V3Q19 20 0 27Q-19 20 -21 3V-15z"/><path d="M-9 1l7 8 12 -15"/>',
        '<path d="M-16 -24H8L18 -14V24H-16z"/><path d="M-7 -6H9M-7 4H9M-7 14H2"/>',
    )
    body = f'<rect width="{W}" height="{h}" fill="url(#sea)"/>' + text(60, 72, "One loop, always under attack", 36, FOAM, SANS, 800)
    for i, (verb, name, lines) in enumerate(cards):
        x = 50 + i * 303
        if i < 3:
            body += f'<path class="flow" d="M{x + 270} 222h34" stroke="{GOLD}" stroke-width="6" stroke-dasharray="10 10" stroke-linecap="round"/>'
        body += (
            f'<g class="bob" style="animation-delay:-{i * 1.2}s"><rect x="{x}" y="112" width="270" height="216" rx="20" fill="#04202f" stroke="{AQUA}" stroke-opacity=".55" stroke-width="2"/>'
            f'<g transform="translate({x + 48} 160)" fill="none" stroke="{AQUA}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{icons[i]}</g>'
            + text(x + 88, 168, verb, 24, GOLD, MONO, 700) + text(x + 24, 236, name, 34, FOAM, SANS, 800)
            + text(x + 24, 272, lines[0], 22, "#b5d8de") + text(x + 24, 300, lines[1], 22, "#b5d8de") + "</g>"
        )
    body += f'<path class="flow" d="M185 338V478H1100V338" fill="none" stroke="{CORAL}" stroke-width="4" stroke-dasharray="6 14" stroke-linecap="round"/>'
    body += f'<g class="hunt" transform="translate(300 416) scale(.52)">{SHARK}</g>'
    body += f'<rect x="385" y="456" width="515" height="44" rx="22" fill="{CORAL}"/>' + text(642, 486, "DAST-A: an RL attacker that keeps probing", 22, "#2a0507", SANS, 800, "middle")
    return svg(h, "Reef pillars: Atlas discovers, Forge builds, Lobster Trap runs, Quote scores, while DAST-A attacks continuously", css, body)


def spark():
    """Hackathon prize banner: a gold desktop box resting on the reef like treasure."""
    rng, h = random.Random(11), 440
    css = AMBIENT + (
        ".halo{transform-origin:960px 232px;animation:halo 24s linear infinite}@keyframes halo{to{transform:rotate(360deg)}}"
        ".float{animation:float 5s ease-in-out infinite alternate}@keyframes float{from{transform:translateY(7px)}to{transform:translateY(-7px)}}"
        ".shine{animation:shine 5s ease-in-out infinite}@keyframes shine{0%,35%{transform:translateX(-260px)}75%,100%{transform:translateX(520px)}}"
        ".tw{transform-box:fill-box;transform-origin:center;animation:tw 2.6s ease-in-out infinite}@keyframes tw{0%,100%{transform:scale(.2);opacity:.1}50%{transform:scale(1);opacity:1}}"
        ".tail{transform-box:fill-box;transform-origin:100% 50%;animation:tail .5s ease-in-out infinite alternate}@keyframes tail{from{transform:scaleX(.72)}to{transform:scaleX(1.06)}}"
    )
    rays = "".join(f'<path d="M960 232L{960 + 1100 * math.cos(a):.0f} {232 + 1100 * math.sin(a):.0f}L{960 + 1100 * math.cos(a + .13):.0f} {232 + 1100 * math.sin(a + .13):.0f}z"/>' for a in (k * math.pi / 8 for k in range(16)))
    grain = "".join(
        f'<circle cx="{rng.uniform(842, 1078):.0f}" cy="{rng.uniform(190, 286):.0f}" r="{rng.uniform(1.4, 3.6):.1f}" fill="{rng.choice(("#8a5f14", "#a87820", "#ffe7a6"))}"/>'
        for _ in range(420)
    )
    box = (
        '<path d="M800 176L836 140H1084L1120 176z" fill="#ffe3a0"/>'
        '<rect x="800" y="174" width="320" height="128" rx="12" fill="url(#gold)"/>'
        f'<rect x="838" y="186" width="244" height="104" rx="6" fill="#c8932f"/>{grain}'
        '<rect x="810" y="190" width="19" height="96" rx="9" fill="#3a2600"/><rect x="1091" y="190" width="19" height="96" rx="9" fill="#3a2600"/>'
        '<g clip-path="url(#front)"><path class="shine" d="M800 164h60l-46 150h-60z" fill="#fff" opacity=".42"/></g>'
        '<path d="M824 302h34v9h-34zM1062 302h34v9h-34z" fill="#3a2600"/>'
    )
    stars = "".join(
        f'<g transform="translate({x} {y}) scale({s})"><path class="tw" style="animation-delay:-{i * .6:.1f}s" d="M0 -18Q3 -3 18 0Q3 3 0 18Q-3 3 -18 0Q-3 -3 0 -18z" fill="#fff3cf"/></g>'
        for i, (x, y, s) in enumerate(((778, 132, 1.1), (1150, 118, 1.4), (1168, 268, .8), (752, 262, .9), (962, 92, 1)))
    )
    pals = "".join(
        f'<g transform="translate({x} {y}) scale({sx} {abs(sx)})">{fish(c)}</g>' for x, y, sx, c in ((700, 200, .8, AQUA), (1222, 196, -.8, "#58c9ec"), (1210, 310, -.62, "#7ff3e3"))
    )
    defs = (
        '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffdf94"/><stop offset=".5" stop-color="#dba53c"/><stop offset="1" stop-color="#94651a"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".6"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="front"><rect x="800" y="174" width="320" height="128" rx="12"/></clipPath>'
    )
    body = (
        f'<rect width="{W}" height="{h}" fill="url(#sea)"/><g class="halo" fill="{GOLD}" opacity=".09">{rays}</g>'
        f'<ellipse cx="960" cy="232" rx="330" ry="220" fill="url(#glow)"/>' + seabed(rng, h, 0.55) + bubbles(rng, 18, h)
        + f'<g class="float">{box}</g>{stars}{pals}'
        + text(64, 92, "TechEx 2026, Track 1 winner", 27, GOLD, MONO, 700)
        + text(60, 168, "We won an", 62, FOAM, SANS, 900)
        + text(60, 238, "NVIDIA DGX Spark", 62, GOLD, SANS, 900)
        + text(64, 292, "Picked as winner from 140+ teams in the track", 26, FOAM, SANS, 600)
    )
    return svg(h, "Team Tripod won an NVIDIA DGX Spark: winner of Track 1 at TechEx 2026, from 140+ teams", css, body, defs)


def footer():
    rng, h = random.Random(7), 250
    css = AMBIENT + ".swim{animation:swim 26s linear infinite}@keyframes swim{from{transform:translateX(-380px)}to{transform:translateX(1380px)}}.tail{transform-box:fill-box;transform-origin:100% 50%;animation:tail .5s ease-in-out infinite alternate}@keyframes tail{from{transform:scaleX(.72)}to{transform:scaleX(1.06)}}"
    trio = "".join(f'<g transform="translate({x} {y}) scale(.75)">{fish(c)}<g transform="translate(4 -32)">{SEAL}</g></g>' for x, y, c in ((60, 108, AQUA), (150, 84, "#7ff3e3"), (158, 132, "#58c9ec")))
    body = f'<rect width="{W}" height="{h}" fill="url(#sea)"/>' + text(W / 2, 54, "No signature, no handshake.", 32, FOAM, SANS, 800, "middle")
    body += f'<g class="swim">{trio}</g>' + seabed(rng, h, 0.62) + bubbles(rng, 16, h)
    return svg(h, "No signature, no handshake.", css, body)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in (("hero", hero), ("spark", spark), ("receipts", receipts), ("pillars", pillars), ("footer", footer)):
        path = OUT / f"{name}.svg"
        path.write_text(make(), encoding="utf-8", newline="\n")
        print(f"{path.name}: {path.stat().st_size / 1024:.0f} KB")
