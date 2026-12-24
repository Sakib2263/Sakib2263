"""Draws the link buttons in assets/: chunky toy keys that press down one after another. Run by hand."""
from covers import OUT
from header import text

W, H, LIFT, BEAT = 420, 124, 12, 6.0
IN = 'fill="none" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
# file, label, face, lip, ink, icon in a 64 px box around 0,0, icon motion
BUTTONS = [
    ("portfolio", "Portfolio", "#F4602F", "#B23A12", "#FFF6EC",
     f'<g {IN} stroke="#FFF6EC"><circle r="28"/><path d="M-27 0H27"/><ellipse class="i" rx="12" ry="28"/></g>',
     "0%,to{transform:scaleX(1)}25%{transform:scaleX(-.1)}50%{transform:scaleX(-1)}75%{transform:scaleX(.1)}", 5),
    ("play", "Play games", "#FFC45E", "#CF8A22", "#3B2107",
     f'<g class="i"><path d="M-20-18H20C36-18 38 22 28 22 20 22 16 10 10 10H-10C-16 10-20 22-28 22-38 22-36-18-20-18Z" fill="#3B2107"/>'
     '<path d="M-17-10V4M-24-3H-10" stroke="#FFC45E" stroke-width="5" stroke-linecap="round"/><circle cx="13" cy="1" r="4" fill="#F4602F"/><circle cx="22" cy="-8" r="4" fill="#FFF6EC"/></g>',
     "0%,60%,to{transform:rotate(0)}66%{transform:rotate(-14deg)}73%{transform:rotate(12deg)}80%{transform:rotate(-7deg)}88%{transform:rotate(3deg)}", 3.6),
    ("cv", "My CV", "#8ADCC9", "#4FA692", "#14362F",
     f'<g {IN} stroke="#14362F"><path d="M-21-29H9L21-17V29H-21Z"/><path class="i" pathLength="100" stroke-dasharray="100" d="M-9-8H9M-9 4H9M-9 16H3"/></g>',
     "0%{stroke-dashoffset:100}35%,85%{stroke-dashoffset:0}to{stroke-dashoffset:-100}", 4.5),
    ("linkedin", "LinkedIn", "#5B78FF", "#3148BE", "#FFFFFF",
     '<g stroke="#fff" stroke-width="6" stroke-linecap="round"><path d="M-18 14L0-16 20 12Z" fill="none" stroke-linejoin="round"/></g>'
     '<g fill="#fff"><circle class="i" cx="0" cy="-17" r="12"/><circle class="i j" cx="-19" cy="15" r="11"/><circle class="i k" cx="20" cy="14" r="11"/></g>',
     "0%,45%,to{transform:scale(1)}12%{transform:scale(1.32)}24%{transform:scale(.88)}34%{transform:scale(1.06)}", 3.3),
    ("youtube", "YouTube", "#7A4490", "#4B2559", "#FFF6EC",
     f'<g {IN} stroke="#FFF6EC"><path d="M-12-32L0-19 12-32"/><rect x="-30" y="-19" width="60" height="46" rx="12"/></g><path class="i" d="M-7-7L12 4-7 15Z" fill="#FFC45E" stroke="#FFC45E" stroke-width="5" stroke-linejoin="round"/>',
     "0%,50%,to{transform:scale(1)}14%{transform:scale(1.35)}28%{transform:scale(.88)}40%{transform:scale(1.07)}", 2.8),
    ("email", "Email me", "#CFE8F7", "#86B1CC", "#1F3B57",
     f'<g {IN} stroke="#1F3B57"><rect x="-30" y="-21" width="60" height="43" rx="9"/><path class="i" d="M-27-15L0 6 27-15"/></g>',
     "0%,55%,to{transform:scaleY(1)}66%{transform:scaleY(-.45)}80%{transform:scaleY(1.2)}90%{transform:scaleY(.95)}", 4),
]
ORIGIN = {"email": "0 -15px", "youtube": "0 4px"}

for i, (slug, label, face, lip, ink, icon, keys, secs) in enumerate(BUTTONS):
    words, _ = text(label, 47, 116, 78, "700", track=-1)
    css = f"""@media(prefers-reduced-motion:no-preference){{.f{{animation:f {BEAT}s ease-in-out {.6 + i * .28:.2f}s infinite}}.i{{animation:i {secs}s ease-in-out infinite}}}}
.i{{transform-origin:{ORIGIN.get(slug, "0 0")}}}"""
    if slug == "linkedin":
        css += ".i{transform-origin:0 -17px}.j{transform-origin:-19px 15px;animation-delay:.35s}.k{transform-origin:20px 14px;animation-delay:.7s}"
    css += f"""@keyframes i{{{keys}}}
@keyframes f{{0%,17%,to{{transform:none}}3%{{transform:translateY({LIFT - 2}px)}}7%{{transform:translateY(-5px)}}11%{{transform:translateY(3px)}}14%{{transform:translateY(-1px)}}}}"""
    (OUT / f"button-{slug}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H + 6}" role="img" aria-label="{label}"><style>{css}</style>'
        f'<rect y="{6 + LIFT}" width="{W}" height="{H - LIFT}" rx="32" fill="{lip}"/>'
        f'<g class="f"><rect y="6" width="{W}" height="{H - LIFT}" rx="32" fill="{face}"/>'
        f'<g transform="translate(66 62)">{icon}</g><g fill="{ink}">{words}</g></g></svg>')
