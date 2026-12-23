"""Draws the profile README artwork in the ngobeni.dev style, in dark and light versions.

    python scripts/build.py            # every image
    python scripts/build.py activity   # only the contribution strip (used by the daily workflow)

Standard library only. Text uses the visitor's system fonts because GitHub shows SVGs as images.
"""
import html
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "ngobeniew"
SANS = "'Segoe UI',Inter,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,Consolas,Menlo,'Liberation Mono',monospace"
THEMES = {
    "dark": dict(bg="#101112", panel="#161819", raised="#1b1d1f", line="#2a2d2f", edge="#3b3f42",
                 fg="#f3f1eb", muted="#a3a8ab", accent="#ff612c", soft="#202325", on="#101112"),
    "light": dict(bg="#f3f1eb", panel="#fbfaf6", raised="#ece9e1", line="#dfdbd1", edge="#cdc8bd",
                  fg="#101112", muted="#5d6265", accent="#d9481a", soft="#e4e0d6", on="#ffffff"),
}
PROJECTS = [
    ("02", "StatTips", ["Football match", "predictions"], "PHP · JSON", "stattips"),
    ("03", "StudExpenses", ["Desktop expense", "tracker"], "JAVA · SWING", "studexpenses"),
    ("04", "BasicUnitsOfTime", ["Console time-unit", "converter"], "JAVA", "time-converter"),
    ("05", "pablo", ["Static biography", "page"], "HTML · CSS", "pablo"),
]
TOOLKIT = [
    ("USE DAY TO DAY", ["Python", "Django", "JavaScript", "SQL", "HTML", "CSS", "Java"]),
    ("RUN & DEPLOY", ["Linux", "systemd", "Caddy", "Cloudflare", "Git"]),
    ("EXPLORING", ["Cybersecurity", "AI-assisted dev", "Data pipelines"]),
]


def esc(s):
    return html.escape(str(s), quote=True)


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", spacing=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}"{extra}>{esc(s)}</text>')


def svg(w, h, title, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>{body}</svg>\n')


def arrow(x, y, t, size=26):
    return (f'<path d="M{x} {y + size}L{x + size} {y}M{x + 8} {y}H{x + size}V{y + size - 8}" fill="none" '
            f'stroke="{t["accent"]}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')


def hero(t):
    w, h = 1200, 480
    chart = [(720, 290), (800, 240), (870, 262), (950, 160), (1030, 196), (1110, 92)]
    path = "M" + " L".join(f"{x} {y}" for x, y in chart)
    body = [
        f'<g stroke="{t["line"]}" stroke-width="2" fill="none" opacity=".9"><rect x="690" y="50" width="460" height="290" rx="6"/>'
        f'<path d="M920 50v290M690 130h64v130h-64M1150 130h-64v130h64"/><circle cx="920" cy="195" r="50"/></g>',
        f'<path d="{path}" fill="none" stroke="{t["accent"]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>',
        "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="{t["accent"]}" stroke="{t["bg"]}" stroke-width="5"/>' for x, y in chart),
        text(64, 96, "IT STUDENT  /  PRETORIA, ZA", 24, t["accent"], 600, MONO, spacing=3),
        text(60, 222, "Edwin", 118, t["fg"], 800, spacing=-4),
        f'<text x="60" y="334" font-family="{SANS}" font-size="118" font-weight="800" fill="{t["fg"]}" letter-spacing="-4">'
        f'Ngobeni<tspan fill="{t["accent"]}">.</tspan></text>',
        text(64, 420, "I build for fun and love of the game :)", 30, t["muted"], 450),
    ]
    return svg(w, h, "Edwin Ngobeni. IT student in Pretoria. I build for fun and love of the game :)", "".join(body), t)


LINKS = [
    ("site", "ngobeni.dev", "PORTFOLIO"),
    ("demo", "Touchline demo", "TRY IT LIVE"),
    ("mail", "Email me", "NGOBENIEW@GMAIL.COM"),
]


def icon(kind, x, y, colour):
    """A 36px line icon whose top-left corner is at x, y."""
    s = f'fill="none" stroke="{colour}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "site":  # globe
        return (f'<g {s}><circle cx="{x + 18}" cy="{y + 18}" r="16"/><ellipse cx="{x + 18}" cy="{y + 18}" rx="7" ry="16"/>'
                f'<path d="M{x + 2} {y + 18}H{x + 34}"/></g>')
    if kind == "demo":  # play
        return f'<path d="M{x + 8} {y + 3}L{x + 32} {y + 18}L{x + 8} {y + 33}Z" {s}/>'
    return (f'<g {s}><rect x="{x + 1}" y="{y + 5}" width="34" height="26" rx="4"/>'  # envelope
            f'<path d="M{x + 3} {y + 8}L{x + 18} {y + 20}L{x + 33} {y + 8}"/></g>')


def button(t, kind, label, caption):
    w, h = 400, 112
    hot = kind == "demo"
    fill, ink, sub = (t["accent"], t["on"], t["on"]) if hot else (t["panel"], t["fg"], t["muted"])
    body = (f'<rect x="7" y="1" width="{w - 14}" height="{h - 2}" rx="16" fill="{fill}" '
            f'stroke="{t["accent"] if hot else t["edge"]}" stroke-width="2"/>'
            + icon(kind, 30, 38, ink if hot else t["accent"])
            + text(90, 56, label, 32, ink, 750, spacing=-0.5)
            + text(91, 84, caption, 15, sub, 650, MONO, spacing=1.6)
            + f'<path d="M{w - 46} {h / 2 - 8}L{w - 36} {h / 2}L{w - 46} {h / 2 + 8}" fill="none" stroke="{ink}" '
              f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity="{1 if hot else .5}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{esc(label)}"><title>{esc(label)}</title>{body}</svg>\n')


def touchline(t):
    w, h = 1200, 700
    stages = [("01", "Collect", "3 bookmakers"), ("02", "Match", "one fixture list"), ("03", "Store", "every price move"),
              ("04", "Compare", "in-sync prices only"), ("05", "Settle", "ESPN → TheSportsDB"), ("06", "Research", "hit rates, slips")]
    body = [
        text(64, 92, "01  /  FEATURED  ·  LIVE DEMO", 24, t["accent"], 600, MONO, spacing=3),
        text(60, 186, "Touchline", 92, t["fg"], 800, spacing=-3),
        arrow(1100, 60, t, 34),
        text(64, 246, "A football odds pipeline I run on my own server.", 32, t["muted"]),
    ]
    bw, bh, gx, top = 336, 140, 36, 300
    for i, (n, name, sub) in enumerate(stages):
        row, col = divmod(i, 3)
        col = col if row == 0 else 2 - col  # second row runs right to left
        x, y = 64 + col * (bw + gx), top + row * (bh + 40)
        hot = n == "04"
        body.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{t["panel"]}" '
                    f'stroke="{t["accent"] if hot else t["edge"]}" stroke-width="{3 if hot else 2}"/>')
        body.append(text(x + 26, y + 46, n, 22, t["accent"], 700, MONO, spacing=2))
        body.append(text(x + 26, y + 92, name, 40, t["fg"], 750, spacing=-1))
        body.append(text(x + 26, y + 124, sub, 22, t["muted"]))
    a = t["accent"]
    for x1, y1, x2, y2 in [(400, 370, 432, 370), (772, 370, 804, 370), (976, 444, 976, 476),
                           (804, 550, 772, 550), (432, 550, 400, 550)]:
        body.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{a}" stroke-width="4"/>')
        if x1 == x2:
            body.append(f'<path d="M{x2 - 9} {y2 - 12}L{x2} {y2}L{x2 + 9} {y2 - 12}" fill="none" stroke="{a}" stroke-width="4"/>')
        else:
            d = 1 if x2 > x1 else -1
            body.append(f'<path d="M{x2 - 12 * d} {y2 - 9}L{x2} {y2}L{x2 - 12 * d} {y2 + 9}" fill="none" stroke="{a}" stroke-width="4"/>')
    body.append(text(64, 666, "PYTHON · DJANGO · SQLITE · JAVASCRIPT · UBUNTU · CADDY", 22, t["muted"], 600, MONO, spacing=2))
    return svg(w, h, "Touchline: a football odds pipeline. Collect, match, store, compare, settle, research.", "".join(body), t)


def project(t, n, name, desc, stack):
    w, h = 600, 330
    body = [
        text(40, 70, n, 26, t["accent"], 700, MONO, spacing=2),
        arrow(530, 44, t),
        text(38, 150, name, 50 if len(name) < 14 else 42, t["fg"], 800, spacing=-1.5),
        text(40, 206, desc[0], 30, t["muted"]),
        text(40, 246, desc[1], 30, t["muted"]),
        f'<path d="M40 276H560" stroke="{t["line"]}" stroke-width="2"/>',
        text(40, 312, stack, 22, t["fg"], 600, MONO, spacing=2.5),
    ]
    return svg(w, h, f"{name}: {' '.join(desc)}. {stack}.", "".join(body), t)


def toolkit(t):
    w, h = 1200, 420
    body = [text(60, 84, "Toolkit", 56, t["fg"], 800, spacing=-1.5)]
    x0, colw = 60, 370
    for i, (label, items) in enumerate(TOOLKIT):
        x, y = x0 + i * colw, 150
        body.append(text(x, y, label, 20, t["accent"], 700, MONO, spacing=2.5))
        cx, cy = x, y + 26
        for item in items:
            width = int(len(item) * 14.2 + 40)
            if cx + width > x + colw - 20:
                cx, cy = x, cy + 62
            body.append(f'<rect x="{cx}" y="{cy}" width="{width}" height="48" rx="7" fill="{t["panel"]}" stroke="{t["edge"]}" stroke-width="2"/>')
            body.append(text(cx + width / 2, cy + 32, item, 24, t["fg"], 600, anchor="middle"))
            cx += width + 10
    return svg(w, h, "Toolkit. Day to day: " + ", ".join(TOOLKIT[0][1]) + ". Run and deploy: " + ", ".join(TOOLKIT[1][1])
               + ". Exploring: " + ", ".join(TOOLKIT[2][1]) + ".", "".join(body), t)


def contributions():
    """Daily counts for the last year from the public calendar, oldest first."""
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-build"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    days = {m.group(2): (m.group(1), int(m.group(3))) for m in
            re.finditer(r'data-date="([\d-]+)" id="([^"]+)"[^>]*data-level="(\d)"', page)}
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', page):
        if m.group(1) in days:
            found = re.match(r"(\d+) contribution", m.group(2).strip())
            counts[days[m.group(1)][0]] = (int(found.group(1)) if found else 0, days[m.group(1)][1])
    return sorted(counts.items())


def activity(t, days):
    w, h = 1200, 330
    total = sum(c for _, (c, _) in days)
    active = sum(1 for _, (c, _) in days if c)
    shades = [t["soft"], t["accent"] + "55", t["accent"] + "88", t["accent"] + "bb", t["accent"]]
    body = [text(60, 84, "Activity", 56, t["fg"], 800, spacing=-1.5),
            text(1140, 84, f"{total} PUBLIC CONTRIBUTIONS  ·  {active} ACTIVE DAYS", 20, t["muted"], 600, MONO, anchor="end", spacing=2)]
    if days:
        first = date.fromisoformat(days[0][0])
        offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
        cell, gap = 17, 4
        for i, (_, (count, level)) in enumerate(days):
            col, row = divmod(i + offset, 7)
            body.append(f'<rect x="{60 + col * (cell + gap)}" y="{124 + row * (cell + gap)}" width="{cell}" height="{cell}" '
                        f'rx="3" fill="{shades[min(level, 4)]}"/>')
    body.append(text(60, 300, "Most of my work lives in private repositories.", 22, t["muted"]))
    return svg(w, h, f"GitHub activity: {total} public contributions in the last year.", "".join(body), t)


def write(name, maker, *args):
    for mode, t in THEMES.items():
        (OUT / f"{name}-{mode}.svg").write_text(maker(t, *args), encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:] != ["activity"]:
        write("hero", hero)
        write("touchline", touchline)
        write("toolkit", toolkit)
        for kind, label, caption in LINKS:
            write(f"link-{kind}", button, kind, label, caption)
        for n, name, desc, stack, slug in PROJECTS:
            write(f"project-{slug}", project, n, name, desc, stack)
    write("activity", activity, contributions())


if __name__ == "__main__":
    main()
