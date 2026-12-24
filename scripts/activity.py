"""Draws the activity card: four counters beside recent weeks of contributions, with the gear rolling along the top.

Usage: python3 scripts/activity.py OUT_DIR [data.json stars]
Without data it asks the GitHub API (needs GITHUB_TOKEN). Standard library only.
"""
import json, math, sys
from datetime import date
from pathlib import Path

from header import GLYPHS, THEMES, ask, fetch, text, wheel

LOOP = 13.0  # seconds for one trip of the gear, pause included
# width, counter column width, number size, label size, month label size, calendar left edge, calendar weeks, stacked
SHAPES = {"wide": (1200, 236, 88, 27, 22, 494, 20, False), "narrow": (720, 372, 112, 35, 28, 0, 18, True)}
EXTRA = {"dark": "#30363D", "light": "#D0D7DE"}  # quiet days, matched to GitHub's own greys


def streaks(counts):
    best = run = 0
    for n in counts:
        run = run + 1 if n else 0
        best = max(best, run)
    now = 0
    for n in reversed(counts if counts[-1] else counts[:-1]):  # a day that is still going does not break it
        if not n:
            break
        now += 1
    return now, best


def reel(n, size, x, y, i):
    """The number as counter wheels that spin up from zero."""
    font = GLYPHS["700"]
    k = size / font["upm"]
    adv = max(font["g"][d][0] for d in "0123456789") * k * 0.97
    out, row = "", size * 1.1
    for j, d in enumerate(str(n)):
        strip = "".join(
            f'<path transform="translate({(adv - font["g"][str(v)][0] * k) / 2:.1f} {v * row:.1f}) scale({k:.4f} {-k:.4f})" d="{font["g"][str(v)][1]}"/>'
            for v in range(int(d) + 1))
        out += (f'<g transform="translate({x + j * adv:.1f} {y})"><g clip-path="url(#d)"><g class="n" '
                f'style="--e:{-int(d) * row:.1f}px;transform:translateY({-int(d) * row:.1f}px);animation-delay:{.25 + i * .18 + j * .12:.2f}s">{strip}</g></g></g>')
    return out, adv


def draw(days, stars, shape, theme):
    W, cw, ns, ls, ms, left, weeks, stacked = SHAPES[shape]
    c = THEMES[theme]
    counts = [n for _, n in days]
    now, best = streaks(counts)
    stats = [(sum(counts), "contributions"), (now, "day streak now"), (best, "best streak"), (stars, "stars")]
    pitch = (W - left) / weeks
    r = pitch * .74
    body, gap = "", ls * 1.42
    row = ns * .8 + gap + (34 if stacked else 46)
    lead = 0 if stacked else r * 2 + 4  # room for the gear above the calendar
    for i, (n, label) in enumerate(stats):
        x, y = (i % 2) * cw, ns * .8 + (i // 2) * row
        digits, adv = reel(n, ns, x - ns * .03, y, i)
        words, _ = text(label, ls, x, round(y + gap, 1), "500")
        body += f'<g fill="{c["ink"]}">{digits}</g><g fill="{c["soft"]}">{words}</g>'
    top = 2 * row + r * 2 if stacked else lead

    # Calendar: Sunday first, like GitHub. A quiet day is a dot, a busy one a bubble.
    cols, col = [], []
    for d, n in days:
        if date.fromisoformat(d).weekday() == 6 and col:
            cols.append(col)
            col = []
        col.append((d, n))
    cols = (cols + [col])[-weeks:]
    peak = max(counts) or 1
    start, end = .6, LOOP * .8
    grid, months, seen = "", "", None
    for i, col in enumerate(cols):
        x = left + (i + .5) * pitch
        dots = ""
        for d, n in col:
            y = top + ((date.fromisoformat(d).weekday() + 1) % 7 + .5) * pitch
            if n:
                level = math.sqrt(n / peak)
                fill = c["top"] if level < .22 else c["mid"] if level < .42 else c["low"] if level < .75 else c["deep"]
                dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{pitch * (.27 + .23 * min(level * 1.25, 1)):.1f}" fill="{fill}"/>'
            else:
                dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{pitch * .12:.1f}" fill="{EXTRA[theme]}"/>'
        # each column sinks and springs back as the gear passes over it
        hit = start + (end - start) * (.06 + .88 * (x - left) / (W - left))
        grid += f'<g class="c" style="animation-delay:{hit - LOOP * .012:.2f}s">{dots}</g>'
        month = date.fromisoformat(col[0][0]).strftime("%b")
        if month != seen and i < len(cols) - 1 and (seen or date.fromisoformat(col[0][0]).day < 15):
            months += text(month, ms, left + i * pitch + pitch * .2, round(top + 7 * pitch + ms * 1.35, 1), "500")[0]
        seen = month
    H = round(top + 7 * pitch + ms * 1.7)
    gy, span = top - r + 2, end - start
    trip = math.degrees((W - left) / r)
    at = lambda f: f"{100 * f * span / LOOP:.2f}%"
    put = lambda x, k, dy=0: f"{{transform:translate({x:.1f}px,{gy + dy:.1f}px) scale({k})}}"
    ride = (f"0%{put(left + pitch / 2, 0, -30)}{at(.03)}{put(left + pitch / 2, 1.15, -16)}{at(.06)}{put(left + pitch / 2, 1, pitch * .22)}"
            f"{at(.94)}{put(W - pitch / 2, 1, pitch * .22)}{at(.97)}{put(W - pitch / 2, 1.15, -16)}{at(1)},to{put(W - pitch / 2, 0, -30)}")
    css = f""".g{{transform:translate({W - pitch / 2:.1f}px,{gy:.1f}px)}}
@media(prefers-reduced-motion:no-preference){{
.n{{animation:n 1.5s cubic-bezier(.3,1.25,.5,1) backwards}}
.c{{animation:c {LOOP}s ease-in-out infinite}}
.g{{animation:g {LOOP}s linear {start}s infinite backwards}}.r{{animation:r {LOOP}s linear {start}s infinite backwards}}
}}
@keyframes n{{from{{transform:translateY(0)}}}}
@keyframes c{{0%,11%,to{{transform:none}}1.4%{{transform:translateY({pitch * .5:.1f}px)}}3.8%{{transform:translateY({-pitch * .38:.1f}px)}}6.2%{{transform:translateY({pitch * .18:.1f}px)}}8.6%{{transform:translateY({-pitch * .06:.1f}px)}}}}
@keyframes g{{{ride}}}
@keyframes r{{0%,{at(.06)}{{transform:none}}{at(.94)},to{{transform:rotate({trip:.0f}deg)}}}}"""
    alt = f"{stats[0][0]} contributions on GitHub in the last year, {now} day current streak, {best} day best streak, {stars} stars"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><style>{css}</style>'
        f'<clipPath id="d"><rect x="-4" y="{-ns * .84:.1f}" width="{ns}" height="{ns * .98:.1f}"/></clipPath>'
        f'{body}<g fill="{c["soft"]}">{months}</g>{grid}<g class="g"><g class="r"><g transform="scale({r / 23:.3f})">{wheel(23, c)}</g></g></g></svg>'
    )


if __name__ == "__main__":
    out = Path(sys.argv[1])
    if len(sys.argv) > 2:
        days, stars = json.loads(Path(sys.argv[2]).read_text()), int(sys.argv[3])
    else:
        days = fetch()
        repos = ask("query($u:String!){user(login:$u){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{stargazerCount}}}}")
        stars = sum(r["stargazerCount"] for r in repos["repositories"]["nodes"])
    out.mkdir(parents=True, exist_ok=True)
    for shape in SHAPES:
        for theme in THEMES:
            (out / f"activity-{shape}-{theme}.svg").write_text(draw(days, stars, shape, theme))
    print(f"{sum(n for _, n in days)} contributions, streaks {streaks([n for _, n in days])}, {stars} stars")
