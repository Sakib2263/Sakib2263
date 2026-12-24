"""Draws the project covers in assets/. Run by hand when a project is added: python3 scripts/covers.py"""
import math
from pathlib import Path
from header import text

OUT = Path(__file__).parent.parent / "assets"


def save(slug, name, w, h, ground, ink, art, size=70, ty=92, move="", keys=""):
    """move: animation rules, skipped for visitors who ask for reduced motion."""
    title, _ = text(name, size, 34, ty, "700", track=-size * 0.028)
    (OUT / f"{slug}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{name}">'
        f'<style>@media(prefers-reduced-motion:no-preference){{{move}}}{keys}</style>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath>'
        f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{ground}"/>{art}<g fill="{ink}">{title}</g></g></svg>')


def mix(a, b, t):
    pa, pb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * max(0, min(1, t))):02x}" for x, y in zip(pa, pb))


def gear(cx, cy, r, teeth, col, hole, turn=0.0, depth=22):
    """Toothed wheel; r is the pitch radius, so two gears mesh when their centres are r1 + r2 apart."""
    pts, step = [], 2 * math.pi / teeth
    for k in range(teeth):
        a = k * step + math.radians(turn)
        for off, rad in ((-.27, -.5), (-.16, .5), (.16, .5), (.27, -.5)):
            pts.append((cx + (r + rad * depth) * math.cos(a + off * step), cy + (r + rad * depth) * math.sin(a + off * step)))
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    ring = f'<circle cx="{cx}" cy="{cy}" r="{r * .62:.1f}" fill="none" stroke="{hole}" stroke-width="{r * .09:.1f}"/>'
    return f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width="5" stroke-linejoin="round"/>{ring}<circle cx="{cx}" cy="{cy}" r="{r * .2:.1f}" fill="{hole}"/>'


def relvark():
    # The project's own mark: a job runs up one lane, is handed over, and leaves by the next.
    k = .5523
    segs = [((21, 108), (21, 80), (21, 50), (21, 21)), ((21, 21), (32, 21), (43, 21), (54, 21)),
            ((54, 21), (54 + 15 * k, 21), (69, 36 - 15 * k), (69, 36)), ((69, 36), (69, 36 + 15 * k), (54 + 15 * k, 51), (54, 51)),
            ((54, 51), (51, 51), (48, 51), (45, 51)), ((45, 51), (58, 51), (64, 59), (75, 75)), ((75, 75), (81, 83.5), (86, 91.5), (98, 109))]
    def at(p, t):
        return [sum(w * q[i] for w, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) - (45, 51)[i] for i in (0, 1)]
    def leg(part, t0, t1):
        pts = [at(p, j / 8) for p in part for j in range(8)] + [at(part[-1], 1)]
        run = [0]
        for q, w in zip(pts, pts[1:]):
            run.append(run[-1] + math.dist(q, w))
        ease = lambda u: math.acos(1 - 2 * u) / math.pi
        return "".join(f"{t0 + (t1 - t0) * ease(min(d / run[-1], 1)):.1f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for d, (x, y) in zip(run, pts))
    art = ('<g transform="translate(-52 150) scale(5.7)" fill="none" stroke-width="18" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M21 100V21H54A15 15 0 0 1 54 51H45" stroke="#5B78FF"/><path d="M45 51C58 51 64 59 75 75L92 100" stroke="#17B8A6"/>'
           '<g class="a"><circle class="b" cx="45" cy="51" r="11" fill="#FF6B3D"/></g></g>')
    save("relvark", "Relvark", 480, 640, "#171C3F", "#F3ECE4", art,
         move=".a{animation:a 7s linear infinite}.b{transform-origin:45px 51px;animation:b 7s ease-in-out infinite}",
         keys=f"@keyframes a{{{leg(segs[:5], 0, 42)}{leg(segs[5:], 62, 88)}to{{transform:translate(53px,58px)}}}}"
              "@keyframes b{0%,41%{transform:scale(1)}45%{transform:scale(1.25,.8)}49%{transform:scale(.88,1.16)}53%{transform:scale(1.07,.95)}57%,to{transform:scale(1)}}")


def polyweaver():
    # A woven knot as a low-poly mesh.
    def curve(t):
        q = 2 + math.cos(3 * t)
        return q * math.cos(2 * t), q * math.sin(2 * t), 1.25 * math.sin(3 * t)
    N, M, R = 84, 6, .62
    rings = []
    for i in range(N):
        t = 2 * math.pi * i / N
        p, a, b = curve(t), curve(t - .01), curve(t + .01)
        T = [y - x for x, y in zip(a, b)]; L = math.hypot(*T); T = [v / L for v in T]
        n = [p[0], p[1], 0.0]; dot = sum(x * y for x, y in zip(n, T)); n = [x - dot * y for x, y in zip(n, T)]
        L = math.hypot(*n); n = [v / L for v in n]
        B = [T[1] * n[2] - T[2] * n[1], T[2] * n[0] - T[0] * n[2], T[0] * n[1] - T[1] * n[0]]
        rings.append([[p[k] + R * (math.cos(u) * n[k] + math.sin(u) * B[k]) for k in range(3)]
                      for u in (2 * math.pi * (j + .5 * (i % 2)) / M for j in range(M))])
    tilt, spin = .5, .35
    def view(v):
        x, y, z = v
        x, y = x * math.cos(spin) - y * math.sin(spin), x * math.sin(spin) + y * math.cos(spin)
        return x, y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
    faces = []
    for i in range(N):
        A, B = rings[i], rings[(i + 1) % N]
        for j in range(M):
            k = (j + 1) % M
            tris = ((A[j], A[k], B[j]), (A[k], B[k], B[j])) if i % 2 == 0 else ((A[j], B[k], B[j]), (A[j], A[k], B[k]))
            for tri in tris:
                f = [view(v) for v in tri]
                u, v = [f[1][q] - f[0][q] for q in range(3)], [f[2][q] - f[0][q] for q in range(3)]
                n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                L = math.hypot(*n) or 1
                n = [c / L for c in n]
                c = [sum(p[q] for p in f) / 3 for q in range(3)]
                mid = curve(2 * math.pi * (i + .5) / N); mid = view(mid)
                if sum(n[q] * (c[q] - mid[q]) for q in range(3)) < 0:
                    n = [-q for q in n]
                if n[2] > 0:
                    lit = max(0, n[0] * -.45 + n[1] * .6 + n[2] * .66)
                    faces.append((c[2], f, lit))
    faces.sort(key=lambda q: q[0])
    art = ""
    for _, f, lit in faces:
        col = mix("#8E2F4A", "#FF6B3D", lit * 1.7) if lit < .58 else mix("#FF6B3D", "#FFD08A", (lit - .58) * 2.4)
        pts = " ".join(f"{240 + x * 62:.1f},{388 - y * 62:.1f}" for x, y, _ in f)
        art += f'<polygon points="{pts}" fill="{col}" stroke="{col}" stroke-width=".8"/>'
    save("polyweaver", "PolyWeaver", 480, 640, "#3A1B45", "#F3ECE4", f'<g class="a">{art}</g>',
         move=".a{transform-origin:240px 392px;animation:a 6s cubic-bezier(.45,0,.55,1) infinite}",
         keys="@keyframes a{0%,to{transform:rotate(-9deg) scale(.97,1)}25%{transform:translateY(-9px) scale(1.02,.98)}50%{transform:rotate(9deg) scale(.97,1)}75%{transform:translateY(9px) scale(1.02,.98)}}")


def cleanc():
    # Drive usage ring: the freed part leaves a C, and the junk keeps flying out of it.
    cx, cy, r = 226, 400, 142
    a = math.radians(43)
    x, y0, y1 = cx + r * math.cos(a), cy - r * math.sin(a), cy + r * math.sin(a)
    art = f'<g class="c"><path d="M{x:.1f} {y0:.1f}A{r} {r} 0 1 0 {x:.1f} {y1:.1f}" fill="none" stroke="#14362F" stroke-width="84"/></g>'
    for i, (bx, by, s, t) in enumerate(((352, 372, 40, 12), (398, 424, 30, -18), (418, 352, 24, 30), (350, 440, 20, 40), (446, 398, 17, 8))):
        art += (f'<g class="b" style="transform-origin:{bx}px {by}px;animation-delay:-{i * .92:.2f}s;--x:{(bx - 250) * .55 + 40:.0f}px;--y:{(by - 400) * 1.5:.0f}px;--u:{230 - bx}px;--v:{400 - by}px">'
                f'<rect x="{bx - s / 2}" y="{by - s / 2}" width="{s}" height="{s}" rx="{s * .16:.1f}" fill="#F4602F" transform="rotate({t} {bx} {by})"/></g>')
    save("cleanc", "CleanC", 480, 640, "#8ADCC9", "#14362F", art,
         move=".b{animation:b 4.6s cubic-bezier(.3,.6,.4,1) infinite}.c{transform-origin:226px 400px;animation:c 2.3s ease-in-out infinite alternate}",
         keys="@keyframes b{0%{transform:translate(var(--u),var(--v)) scale(0)}30%{transform:scale(1.2) rotate(40deg)}42%{transform:scale(.95) rotate(60deg)}"
              "50%{transform:scale(1) rotate(66deg)}to{transform:translate(var(--x),var(--y)) scale(0) rotate(170deg)}}"
              "@keyframes c{from{transform:scale(1.02,.98)}to{transform:scale(.98,1.02)}}")


def pchealth():
    cx, cy = 240, 398
    blades = "".join(
        f'<path transform="rotate({k * 360 / 7:.2f} {cx} {cy})" '
        f'd="M{cx - 18} {cy - 40}C{cx - 60} {cy - 100} {cx - 40} {cy - 150} {cx + 4} {cy - 172}C{cx + 44} {cy - 168} {cx + 62} {cy - 156} {cx + 74} {cy - 146}C{cx + 34} {cy - 122} {cx + 22} {cy - 90} {cx + 26} {cy - 40}Z"/>'
        for k in range(7))
    art = (f'<rect x="34" y="192" width="412" height="412" rx="44" fill="#C9431A"/><circle cx="{cx}" cy="{cy}" r="186" fill="#7E2409"/>'
           f'<g class="a" fill="#FFE6CF">{blades}</g><g class="h"><circle cx="{cx}" cy="{cy}" r="58" fill="#1C1A17"/>'
           f'<path class="p" pathLength="100" d="M{cx - 38} {cy}h18l10-22 16 42 12-20h20" fill="none" stroke="#7FD6C2" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>')
    for x, y in ((66, 224), (414, 224), (66, 572), (414, 572)):
        art += f'<circle cx="{x}" cy="{y}" r="9" fill="#7E2409"/>'
    save("pc-health", "PC-Health", 480, 640, "#F4602F", "#FFF3E6", art,
         move=f".a{{transform-origin:{cx}px {cy}px;animation:a 9s cubic-bezier(.4,.1,.6,.9) infinite}}.p{{stroke-dasharray:100;animation:p 2.4s ease-in-out infinite}}"
              f".h{{transform-origin:{cx}px {cy}px;animation:h 2.4s ease-in-out infinite}}",
         keys="@keyframes a{to{transform:rotate(1080deg)}}@keyframes p{0%{stroke-dashoffset:100}45%,70%{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"
              "@keyframes h{0%,30%,to{transform:scale(1)}40%{transform:scale(1.09)}52%{transform:scale(.97)}62%{transform:scale(1.03)}72%{transform:scale(1)}}")


def windup():
    unit = 8.125  # radius per tooth, shared so the wheels mesh
    x, y, n, turn = 560, 392, 16, 0.0
    wheels = [(x, y, n, "#F4602F", turn)]

    def attach(base, angle, teeth, col):
        bx, by, bn, _, bturn = base
        d = (bn + teeth) * unit
        off = ((bturn - angle) / (360 / bn)) % 1
        wheels.append((bx + d * math.cos(math.radians(angle)), by + d * math.sin(math.radians(angle)), teeth, col,
                       angle + 180 + (0.5 - off) * 360 / teeth))
        return wheels[-1]

    small = attach(wheels[0], -34, 10, "#1E6F66")
    attach(small, 36, 12, "#5B2C6B")
    attach(wheels[0], 146, 18, "#FFF3E0")
    # Each wheel turns at a speed set by its teeth, neighbours in opposite directions, so the mesh holds.
    art = "".join(
        f'<g class="g{" k" if back else ""}" style="transform-origin:{x:.1f}px {y:.1f}px;animation-duration:{n * 1.1:.1f}s">'
        + gear(round(x, 1), round(y, 1), n * unit, n, col, "#FFC45E", t, 17) + "</g>"
        for (x, y, n, col, t), back in zip(wheels, (0, 1, 0, 1)))
    save("windup", "Windup", 960, 540, "#FFC45E", "#3B2107", art, 92, 116,
         move=".g{animation:g 1s linear infinite}.k{animation-direction:reverse}", keys="@keyframes g{to{transform:rotate(1turn)}}")


def cottage():
    S, ox, oy = 55, 650, 212
    def P(x, y, z=0):
        return ox + (x - y) * S, oy + (x + y) * S * .5 - z * S
    def poly(ps, col):
        return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in ps)}" fill="{col}" stroke="{col}" stroke-width=".8" stroke-linejoin="round"/>'
    def box(x, y, w, d, z, h, top, left, right):
        return (poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], left)
                + poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], right)
                + poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], top))
    def tree(x, y):
        s = box(x - .07, y - .07, .14, .14, 0, .3, "#9A6242", "#8A5638", "#73452C")
        for z, r in ((.25, .36), (.6, .28), (.92, .19)):
            tip = P(x, y, z + .62)
            s += poly([P(x - r, y + r, z), P(x + r, y + r, z), tip], "#57B08A") + poly([P(x + r, y - r, z), P(x + r, y + r, z), tip], "#3D8F6E")
        bx, by = P(x, y)
        return f'<g class="t" style="transform-origin:{bx:.0f}px {by:.0f}px;animation-delay:-{(x * 1.3 + y * .7) % 3:.1f}s">{s}</g>'
    def tower(x, y, roof, dark):
        s = box(x - .3, y - .3, .6, .6, 0, 1.5, "#F2E6D6", "#EADAC6", "#CDB79F") + box(x - .4, y - .4, .8, .8, 1.5, .28, "#FFF6EA", "#F7EAD8", "#D9C5AE")
        tip = P(x, y, 2.75)
        bx, by = P(x, y)
        return f'<g class="w" style="transform-origin:{bx:.0f}px {by:.0f}px;animation-delay:-{x:.1f}s">' + s + poly([P(x - .4, y + .4, 1.78), P(x + .4, y + .4, 1.78), tip], roof) + poly([P(x + .4, y - .4, 1.78), P(x + .4, y + .4, 1.78), tip], dark) + "</g>"
    art = box(0, 0, 5, 5, -.55, .55, "#A9DDB0", "#C98A5E", "#A86D45")
    path = {(0, 3), (1, 3), (2, 3), (2, 2), (2, 1), (3, 1), (4, 1)}
    for i in range(5):
        for j in range(5):
            col = "#F6DFB4" if (i, j) in path else ("#B7E4B8" if (i + j) % 2 else "#A3D9A9")
            art += poly([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], col)
    things = [(.5, .5, tree(.5, .5)), (1.4, .5, tree(1.4, .6)), (1.5, 1.7, tower(1.5, 1.7, "#F4602F", "#C9431A")), (3.5, 2.5, tower(3.5, 2.5, "#7A4FA0", "#5B2C6B")),
              (4.5, .4, tree(4.5, .45)), (.5, 4.5, tree(.5, 4.5)), (4.5, 4.4, tree(4.5, 4.4))]
    x, y, w, d = 1.35, 3.95, 1.5, 0.95  # cottage
    c = box(x, y, w, d, 0, .8, "#FFF6EA", "#FFF6EA", "#E8D5BF")
    ridge0, ridge1 = P(x - .1, y + d / 2, 1.55), P(x + w + .1, y + d / 2, 1.55)
    c += poly([P(x + w, y, .8), P(x + w, y + d, .8), P(x + w, y + d / 2, 1.5)], "#E8D5BF")
    c += poly([P(x - .1, y - .12, .72), P(x + w + .1, y - .12, .72), ridge1, ridge0], "#C24A57") + poly([P(x - .1, y + d + .12, .72), P(x + w + .1, y + d + .12, .72), ridge1, ridge0], "#E8636F")
    c += poly([P(x + .55, y + d, 0), P(x + .9, y + d, 0), P(x + .9, y + d, .55), P(x + .55, y + d, .55)], "#8A5638")
    for wx in (.14, 1.08):
        c += poly([P(x + wx, y + d, .25), P(x + wx + .27, y + d, .25), P(x + wx + .27, y + d, .54), P(x + wx, y + d, .54)], "#7CC6E8")
    hx, hy = P(x + 1.15, y + d / 2 - .1, 1.5)  # smoke from the ridge
    c += "".join(f'<circle class="s" cx="{hx:.0f}" cy="{hy:.0f}" r="9" fill="#fff" opacity="0" style="transform-origin:{hx:.0f}px {hy:.0f}px;animation-delay:-{i * 1.3:.1f}s"/>' for i in range(3))
    things.append((2.1, 4.4, c))
    for _, _, s in sorted(things, key=lambda t: t[0] + t[1]):
        art += s
    save("cottage-guard", "Cottage Guard", 960, 540, "#CFE8F7", "#1F3B57", f'<g class="i">{art}</g>', 92, 116,
         move=".i{animation:i 5s ease-in-out infinite alternate}.t{animation:t 3s ease-in-out infinite}.w{animation:w 3.6s ease-in-out infinite}.s{animation:s 3.9s ease-out infinite}",
         keys="@keyframes i{from{transform:translateY(-7px)}to{transform:translateY(7px)}}"
              "@keyframes t{0%,to{transform:skewX(-3deg) scale(1.03,.96)}50%{transform:skewX(4deg) scale(.97,1.05)}}"
              "@keyframes w{0%,60%,to{transform:scale(1)}68%{transform:scale(1.08,.9)}78%{transform:scale(.95,1.07)}88%{transform:scale(1.02,.98)}}"
              "@keyframes s{0%{transform:scale(.3);opacity:0}20%{opacity:.95}to{transform:translate(26px,-74px) scale(1.7);opacity:0}}")


def smash():
    # A pyramid of cans on a table; the ball comes in, the top can hops.
    def can(x, y, col, dark, cls=""):
        return (f'<g class="{cls}" style="transform-origin:{x + 39}px {y + 92}px"><rect x="{x}" y="{y}" width="78" height="92" rx="12" fill="{col}"/><path d="M{x + 56} {y}h10a12 12 0 0 1 12 12v68a12 12 0 0 1-12 12h-10z" fill="{dark}"/>'
                f'<rect x="{x}" y="{y + 30}" width="78" height="32" fill="#FFF3E6"/><path d="M{x + 39} {y + 34}l3.6 7.6 8.4 1-6.200 5.700 1.700 8.300-7.500-4.200-7.500 4.200 1.700-8.300-6.200-5.700 8.400-1z" fill="{dark}"/></g>')
    c = (("#FF6B3D", "#C9431A"), ("#17B8A6", "#0E7C70"), ("#FFC45E", "#D9942A"))
    art = '<rect x="0" y="470" width="640" height="70" fill="#F4A24A"/><rect x="0" y="470" width="640" height="14" fill="#FFC079"/>'
    for i in range(3):
        art += can(318 + i * 88, 378, *c[i % 3])
    for i in range(2):
        art += can(362 + i * 88, 282, *c[(i + 1) % 3], "w")
    art += can(406, 186, *c[0], "h")
    art += '<g class="b"><path d="M40 420L190 330" stroke="#fff" stroke-opacity=".35" stroke-width="30" stroke-linecap="round"/><circle cx="214" cy="316" r="38" fill="#1C1A26"/><circle cx="201" cy="302" r="10" fill="#5a5570"/></g>'
    save("smash-party", "Smash Party", 640, 540, "#5B2C6B", "#FFF3E6", art, 80, 106,
         move=".b{animation:b 3.4s cubic-bezier(.5,0,.4,1) infinite}.h{animation:h 3.4s ease-in-out infinite}.w{animation:w 3.4s ease-in-out infinite}",
         keys="@keyframes b{0%{transform:translate(-260px,150px)}30%,46%{transform:translate(58px,-26px)}70%,to{transform:translate(-260px,150px)}}"
              "@keyframes h{0%,29%{transform:none}40%{transform:translate(26px,-58px) rotate(24deg)}58%{transform:none}64%{transform:scale(1.06,.93)}70%,to{transform:none}}"
              "@keyframes w{0%,29%{transform:none}36%{transform:rotate(4deg)}46%{transform:rotate(-2deg)}56%,to{transform:none}}")


def toycar():
    # Tangled toy roads; the taxi has the only clear way out.
    road = lambda d: f'<path d="{d}" fill="none" stroke="#2B3FA8" stroke-width="62" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#FFF3E6" stroke-width="50" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#5B78FF" stroke-width="4" stroke-dasharray="14 14" stroke-linecap="round"/>'
    def car(x, y, col, dark, cls="", turn=0):
        return (f'<g class="{cls}"><g transform="translate({x} {y}) rotate({turn})"><rect x="-44" y="-22" width="88" height="44" rx="14" fill="{col}"/><rect x="-20" y="-17" width="38" height="34" rx="9" fill="{dark}"/>'
                f'<rect x="-13" y="-13" width="24" height="26" rx="6" fill="{col}"/><circle cx="40" cy="-12" r="4.500" fill="#FFF7D6"/><circle cx="40" cy="12" r="4.500" fill="#FFF7D6"/></g></g>')
    art = (road("M470 560V330A50 50 0 0 0 420 280H210A50 50 0 0 0 160 330V470") + road("M590 200H300A40 40 0 0 0 260 240V330A60 60 0 0 0 320 390H700")
           + car(160, 420, "#17B8A6", "#0E7C70", "q", -90) + car(470, 470, "#FF6B3D", "#C9431A", "q", -90) + car(380, 390, "#FFC45E", "#B97716", "g"))
    save("toy-car-tangle", "Toy Car Tangle", 640, 540, "#5B78FF", "#FFF3E6", art, 76, 106,
         move=".g{animation:g 4.6s cubic-bezier(.6,0,.7,.6) infinite}.q{animation:q 1.1s ease-in-out infinite alternate}",
         keys="@keyframes g{0%,22%{transform:none}30%{transform:translateX(-10px)}58%{transform:translateX(330px)}58.100%{transform:translateX(330px);opacity:0}70%{transform:translateX(-40px);opacity:0}80%,to{transform:none;opacity:1}}@keyframes q{to{transform:translateY(-3px)}}")


def zoo():
    # A giraffe looks over the savanna.
    art = ('<circle cx="140" cy="300" r="92" fill="#FFD98A"/><path d="M0 430C160 380 300 440 640 392V540H0z" fill="#C96A2B"/><path d="M0 482C200 440 420 500 640 452V540H0z" fill="#8F4318"/>'
           '<g class="t"><path d="M176 452L186 330" stroke="#5A2A12" stroke-width="14" stroke-linecap="round"/><path d="M184 372L150 326M187 352L226 316" stroke="#5A2A12" stroke-width="9" stroke-linecap="round"/><ellipse cx="146" cy="312" rx="66" ry="22" fill="#2E6B4F"/><ellipse cx="226" cy="298" rx="72" ry="24" fill="#3D8F6E"/></g>'
           '<g transform="translate(0 24)"><g stroke="#E39B3C" stroke-width="22" stroke-linecap="round"><path d="M414 396V488M446 400V494M528 396V488M556 392V482"/></g><path d="M574 330q26 30 14 70" stroke="#E39B3C" stroke-width="8" fill="none" stroke-linecap="round"/><circle cx="588" cy="404" r="9" fill="#5A2A12"/>'
           '<rect x="394" y="306" width="188" height="106" rx="50" fill="#FFC45E"/>'
           '<g class="n"><path d="M424 350L382 176" stroke="#FFC45E" stroke-width="46" stroke-linecap="round"/><path d="M372 168V136M396 164V132" stroke="#E39B3C" stroke-width="9" stroke-linecap="round"/><circle cx="372" cy="132" r="8" fill="#5A2A12"/><circle cx="396" cy="128" r="8" fill="#5A2A12"/>'
           '<path d="M408 176L436 158" stroke="#E39B3C" stroke-width="14" stroke-linecap="round"/><rect x="308" y="156" width="106" height="54" rx="27" fill="#FFC45E"/><rect x="300" y="172" width="44" height="40" rx="20" fill="#FFE1A6"/><circle cx="372" cy="178" r="7" fill="#3B1D0A"/>'
           '<g fill="#C9731F"><circle cx="396" cy="226" r="11"/><circle cx="410" cy="262" r="13"/><circle cx="398" cy="290" r="9"/><circle cx="424" cy="306" r="11"/></g></g>'
           '<g fill="#C9731F"><circle cx="452" cy="344" r="15"/><circle cx="494" cy="334" r="12"/><circle cx="484" cy="376" r="16"/><circle cx="532" cy="356" r="17"/><circle cx="440" cy="384" r="10"/><circle cx="560" cy="384" r="9"/></g></g>')
    save("zoo-ranger", "Zoo Ranger", 640, 540, "#F58A4B", "#3B1D0A", art, 80, 106,
         move=".n{transform-origin:424px 356px;animation:n 5s ease-in-out infinite}.t{transform-origin:176px 452px;animation:t 4s ease-in-out infinite alternate}",
         keys="@keyframes n{0%,to{transform:rotate(-2deg)}40%{transform:rotate(7deg)}55%{transform:rotate(7deg)}}@keyframes t{from{transform:rotate(-1.500deg)}to{transform:rotate(1.500deg)}}")


if __name__ == "__main__":
    for f in (relvark, polyweaver, cleanc, pchealth, windup, cottage, smash, toycar, zoo):
        f()
