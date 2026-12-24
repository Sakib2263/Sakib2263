"""Draws the README header: the last 60 days of GitHub activity as a hill, with a gear hopping its way to today.

Usage: python3 scripts/header.py OUT_DIR [data.json]
Without data.json it asks the GitHub API (needs GITHUB_TOKEN). Standard library only.
"""
import json, math, os, sys, urllib.request
from datetime import date
from pathlib import Path

USER, DAYS = "Sakib2263", 60
GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())
THEMES = {
    "dark": dict(ink="#F3ECE4", soft="#B8AC9F", top="#7FD6C2", mid="#FFA24A", low="#FF6B3D", deep="#6A3A78", ball="#F3ECE4", mark="#FF6B3D"),
    "light": dict(ink="#1C1A17", soft="#5A534A", top="#2FA897", mid="#FFA24A", low="#F4602F", deep="#5B2C6B", ball="#1C1A17", mark="#FFA24A"),
}
# width, height, name size, name y, line size, line y, label size, hill height, gear radius, ledge width, smoothing
SHAPES = {
    "wide": (1200, 480, 136, 122, 42, 192, 24, 196, 23, 120, 1.15),
    "narrow": (720, 560, 112, 100, 41, 164, 30, 236, 25, 112, 1.5),
}


def text(s, size, x, y, weight="700", anchor="start", track=0.0, letters=False):
    font = GLYPHS[weight]
    k = size / font["upm"]
    width = sum(font["g"][c][0] * k + track for c in s) - track
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    parts = []
    for c in s:
        adv, d = font["g"][c]
        if d:
            glyph = f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{d}"/>'
            parts.append(f'<g class="l" style="animation-delay:{len(parts) * 55}ms">{glyph}</g>' if letters else glyph)
        x += adv * k + track
    return "".join(parts), width


def ask(query):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]["user"]


def fetch():
    user = ask("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}")
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[d["date"], d["contributionCount"]] for w in weeks for d in w["contributionDays"]]


def nice(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def hill(counts, width, ledge, tallest, blur):
    """Smoothed heights, sampled every 6 px, ending on a flat ledge. The power scale keeps quiet days visible next to big ones."""
    n = len(counts)
    raw = [c ** 0.62 for c in counts]
    pts = []
    for i in range(int(width / 6) + 1):
        t = min(i * 6 / (width - ledge), 1) * (n - 1)
        ws = [(math.exp(-((t - j) ** 2) / (2 * blur ** 2)), v) for j, v in enumerate(raw)]
        pts.append(sum(w * v for w, v in ws) / sum(w for w, _ in ws))
    for _ in range(2):  # rounds off the edge where the ledge starts
        pts = [sum(pts[max(i - 4, 0):i + 5]) / len(pts[max(i - 4, 0):i + 5]) for i in range(len(pts))]
    top = max(pts) or 1
    return [(i * 6, 44 + (tallest - 44) * p / top) for i, p in enumerate(pts)]


def wheel(r, c):
    teeth = "".join(f'<rect x="-4.6" y="{-r}" width="9.2" height="{2 * r}" rx="2.4" transform="rotate({k * 36})"/>' for k in range(5))
    return (f'<g fill="{c["ball"]}">{teeth}<circle r="{r - 5}"/></g><circle r="{r * 0.42:.1f}" fill="{c["mark"]}"/>'
            f'<circle cy="{-r * 0.58:.1f}" r="2.6" fill="{c["mark"]}"/>')


def ride(pts, H, r, stop):
    """Small physics run: the gear drops in, rolls, hops at the foot of each rise and lands with a bounce."""
    def ground(x):  # centre height of a wheel resting on the hill
        return min(H - pts[min(max(round((x + d) / 6), 0), len(pts) - 1)][1] - math.sqrt(r * r - d * d) for d in range(-r + 5, r - 4, 6))
    dt, g = 1 / 120, 1500
    x, y, vy, turn, t = r * 1.6, ground(r * 1.6) - 170, 0.0, 0.0, 0.0
    frames, hits, down, rest = [], [], False, 0.0
    while t < 14 and rest < 0.5:
        left = stop - x
        vx = min(150, left * 2.4) if t > 0.5 else 0
        ahead = ground(min(x + 50, stop)) - ground(x)
        if down and ahead < -16 and left > 50:
            vy, down = -math.sqrt(2 * g * min(34 - ahead * 0.62, 120)), False
        x += vx * dt
        vy += g * dt
        y += vy * dt
        floor = ground(x)
        if y >= floor:
            if vy > 150 and not down:
                hits.append((t, min(vy / 1900, 0.26)))
                vy *= -0.42
            else:
                vy, down = 0.0, True
            y = floor
        elif floor - y < 2.5 and abs(vy) < 160:
            y, vy, down = floor, 0.0, True
        turn += math.degrees(vx * dt / r)
        t += dt
        rest = rest + dt if left < 2 and down else 0
        frames.append((t, x, y, turn))
    return frames[::6] + [frames[-1]], hits


def draw(days, shape, theme):
    W, H, ns, ny, ls, ly, cs, tallest, r, ledge, blur = SHAPES[shape]
    c = THEMES[theme]
    counts = [n for _, n in days]
    pts = hill(counts, W, ledge, tallest, blur)

    # Layers bleed past both sides so they can sway like liquid; the top one stays put for the gear.
    def layer(share, bleed=0):
        first, last = pts[0][1], pts[-1][1]
        d = "".join(f"L{x} {H - h * share:.1f}" for x, h in pts)
        return f"M{-bleed} {H + 40}V{H - first * share:.1f}{d}L{W + bleed} {H - last * share:.1f}V{H + 40}Z"
    layers = f'<path fill="{c["top"]}" d="{layer(1)}"/>' + "".join(
        f'<path class="w w{i}" fill="{col}" d="{layer(share, 40)}"/>'
        for i, (share, col) in enumerate(((0.88, c["mid"]), (0.58, c["low"]), (0.29, c["deep"]))))

    frames, hits = ride(pts, H, r, W - ledge * 0.66)
    run, total = frames[-1][0], frames[-1][0] + 5.0
    pc = lambda t: f"{100 * t / total:.2f}%" if t > 0.01 else "0%"
    _, ex, ey, ea = frames[-1]
    move = "".join(f"{pc(t)}{{transform:translate({x:.1f}px,{y:.1f}px)}}" for t, x, y, _ in frames)
    move += f"to{{transform:translate({ex:.1f}px,{ey:.1f}px)}}"
    spin = "".join(f"{pc(t)}{{transform:rotate({a:.0f}deg)}}" for t, _, _, a in frames[::4] + [frames[-1]])
    spin += f"to{{transform:rotate({ea:.0f}deg)}}"
    squash = "0%{transform:scale(1)}"
    last = 0.0
    for t, f in hits:
        if t - last < 0.05:
            continue
        squash += (f"{pc(t)}{{transform:scale(1)}}{pc(t + .07)}{{transform:scale({1 + f:.2f},{1 - f:.2f})}}"
                   f"{pc(t + .2)}{{transform:scale({1 - f * .45:.2f},{1 + f * .45:.2f})}}{pc(t + .34)}{{transform:scale(1)}}")
        last = t + .34
    squash += f"{pc(total - .6)}{{transform:scale(1)}}{pc(total - .4)}{{transform:scale(1.14)}}{pc(total - .1)},to{{transform:scale(0)}}"

    fx = W - 26
    fy = H - next(h for x, h in pts if x >= fx)
    flag = (f'<path d="M{fx} {fy + 6:.1f}V{fy - 84:.1f}" stroke="{c["ink"]}" stroke-width="5" stroke-linecap="round"/>'
            f'<path class="f" style="transform-origin:{fx}px {fy - 67:.0f}px" d="M{fx - 2} {fy - 84:.1f}q-12 9-24 8t-24 9q12 9 24 8t24 9z" fill="{c["low"]}"/>')

    best = max(range(len(counts)), key=lambda i: counts[i])
    label = f"{counts[best]} contributions on {nice(days[best][0])}"
    _, lw = text(label, cs, 0, 0, "500")
    px, ph = max(pts, key=lambda p: p[1])
    lx = min(max(px, lw / 2 + 2), W - lw / 2 - 2)
    if fy - 100 < H - ph:  # level with the flag: stay left of the ledge
        lx = min(lx, W - ledge - 14 - lw / 2)
    caption, _ = text(label, cs, lx, round(H - ph - 20), "500", "middle")
    name, _ = text("Sakib Hasan", ns, -ns * 0.045, ny, "700", track=-ns * 0.03, letters=True)
    line, _ = text("I build growth for apps and games.", ls, 0, ly, "500", track=-ls * 0.012)

    # Toy pieces, as on thesakibhasan.com
    toys = ""
    if shape == "wide":
        art = (
            (872, 74, 5.6, f'<circle r="25" fill="none" stroke="{c["top"]}" stroke-width="17"/>'),
            (968, 142, 6.8, f'<rect x="-15" y="-32" width="30" height="64" rx="15" fill="{c["mid"]}" transform="rotate(38)"/>'),
            (1050, 52, 6.1, f'<rect x="-27" y="-27" width="54" height="54" rx="15" fill="{c["low"]}" transform="rotate(-16)"/>'),
            (1148, 116, 7.4, f'<circle r="21" fill="{c["deep"]}"/>'),
        )
        toys = "".join(f'<g transform="translate({x} {y})"><g class="t" style="animation-duration:{d}s;animation-delay:-{i * 1.7:.1f}s">{a}</g></g>'
                       for i, (x, y, d, a) in enumerate(art))

    gear = wheel(r, c)
    alt = f"Sakib Hasan. I build growth for apps and games. Hill drawn from {sum(counts)} GitHub contributions in the last {len(counts)} days."
    css = f""".w{{transform-origin:0 {H}px}}.s{{transform-origin:0 {r}px}}
.m{{transform:translate({ex:.1f}px,{ey:.1f}px)}}.r{{transform:rotate({ea:.0f}deg)}}
@media(prefers-reduced-motion:no-preference){{
.l{{animation:pop .95s cubic-bezier(.3,1.7,.45,1) both}}
.w{{animation:sway 7s ease-in-out infinite alternate}}.w1{{animation-duration:5.6s;animation-delay:-2s;animation-direction:alternate-reverse}}.w2{{animation-duration:8.4s;animation-delay:-5s}}
.f{{animation:wave 2.2s ease-in-out infinite alternate}}
.t{{animation:bob 6s ease-in-out infinite}}
.m{{animation:m {total:.2f}s linear .7s infinite both}}.r{{animation:r {total:.2f}s linear .7s infinite both}}.s{{animation:s {total:.2f}s ease-in-out .7s infinite both}}
}}
@keyframes pop{{from{{transform:translateY({ns * .34:.0f}px);opacity:0}}40%{{opacity:1}}}}
@keyframes sway{{from{{transform:translateX(-26px) scaleY(.9)}}to{{transform:translateX(26px) scaleY(1.07)}}}}
@keyframes wave{{from{{transform:skewY(-9deg) scaleX(1)}}to{{transform:skewY(8deg) scaleX(.88)}}}}
@keyframes bob{{0%,to{{transform:translateY(-9px) rotate(-9deg) scale(1.03,.97)}}50%{{transform:translateY(11px) rotate(10deg) scale(.97,1.03)}}}}
@keyframes m{{{move}}}@keyframes r{{{spin}}}@keyframes s{{{squash}}}"""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><style>{css}</style>'
        f'<clipPath id="c"><path d="M0 0H{W}V{H - 18}a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18Z"/></clipPath>'
        f'<clipPath id="h"><path d="{layer(1)}"/></clipPath>'
        f'{toys}<g fill="{c["ink"]}">{name}{line}</g><g fill="{c["soft"]}">{caption}</g>'
        f'{flag}<g clip-path="url(#c)"><g clip-path="url(#h)">{layers}</g></g>'
        f'<g class="m"><g class="s"><g class="r">{gear}</g></g></g></svg>'
    )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    days = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else fetch()
    days = days[-DAYS:]
    out.mkdir(parents=True, exist_ok=True)
    for shape in SHAPES:
        for theme in THEMES:
            (out / f"header-{shape}-{theme}.svg").write_text(draw(days, shape, theme))
    print(f"{sum(n for _, n in days)} contributions in {len(days)} days")
