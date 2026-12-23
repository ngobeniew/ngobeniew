"""Draws the profile README artwork in the ngobeni.dev style, in dark and light versions.

    python scripts/build.py            # every image
    python scripts/build.py activity   # only the contribution strip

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
                 fg="#f3f1eb", muted="#a3a8ab", accent="#ff612c", soft="#202325", on="#101112", good="#52d18e"),
    "light": dict(bg="#f3f1eb", panel="#fbfaf6", raised="#ece9e1", line="#dfdbd1", edge="#cdc8bd",
                  fg="#101112", muted="#5d6265", accent="#d9481a", soft="#e4e0d6", on="#ffffff", good="#19864d"),
}
LINKS = [
    ("site", "ngobeni.dev", "PORTFOLIO"),
    ("demo", "Touchline demo", "TRY IT LIVE"),
    ("mail", "Email me", "NGOBENIEW@GMAIL.COM"),
]
TOOLS = ["Python", "Django", "JavaScript", "SQL", "HTML", "CSS", "Java", "Linux", "systemd", "Caddy", "Cloudflare", "Git"]
EXPLORING = ["Cybersecurity", "AI-assisted dev"]


def esc(s):
    return html.escape(str(s), quote=True)


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}">{esc(s)}</text>')


def svg(w, h, title, body, t, frame=True):
    box = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>' if frame else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{esc(title)}"><title>{esc(title)}</title>{box}{body}</svg>\n')


def arrow(x, y, t, size=24):
    return (f'<path d="M{x} {y + size}L{x + size} {y}M{x + 8} {y}H{x + size}V{y + size - 8}" fill="none" '
            f'stroke="{t["accent"]}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')


def hero(t):
    """A slim banner: name and line on the left, a small odds line on the right."""
    w, h = 1200, 250
    chart = [(840, 186), (900, 150), (952, 166), (1012, 96), (1070, 122), (1140, 52)]
    path = "M" + " L".join(f"{x} {y}" for x, y in chart)
    body = [
        f'<g stroke="{t["line"]}" stroke-width="2" fill="none"><rect x="812" y="34" width="352" height="182" rx="6"/>'
        f'<path d="M988 34v182M812 86h44v78h-44M1164 86h-44v78h44"/><circle cx="988" cy="125" r="32"/></g>',
        f'<path d="{path}" fill="none" stroke="{t["accent"]}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>',
        "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{t["accent"]}" stroke="{t["bg"]}" stroke-width="4"/>' for x, y in chart),
        text(48, 66, "IT STUDENT  /  PRETORIA, ZA", 20, t["accent"], 600, MONO, spacing=3),
        f'<text x="44" y="152" font-family="{SANS}" font-size="84" font-weight="800" fill="{t["fg"]}" letter-spacing="-3">'
        f'Edwin Ngobeni<tspan fill="{t["accent"]}">.</tspan></text>',
        text(48, 206, "I build for fun and love of the game :)", 28, t["muted"], 450),
    ]
    return svg(w, h, "Edwin Ngobeni. IT student in Pretoria. I build for fun and love of the game :)", "".join(body), t)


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
    return svg(w, h, label, body, t, frame=False)


def card(t, number, tag, name, line, stack, art):
    """A featured project: kicker, name, one line, a small picture of what it does, the stack."""
    w, h = 600, 330
    body = [
        f'<rect x="7" y="1" width="{w - 14}" height="{h - 2}" rx="16" fill="{t["panel"]}" stroke="{t["edge"]}" stroke-width="2"/>',
        text(40, 58, f"{number}  ·  {tag}", 19, t["accent"], 700, MONO, spacing=2.5),
        arrow(536, 38, t),
        text(38, 126, name, 56, t["fg"], 800, spacing=-2),
        text(40, 164, line, 23, t["muted"]),
        art,
        f'<path d="M40 268H560" stroke="{t["line"]}" stroke-width="2"/>',
        text(40, 302, stack, 17, t["fg"], 650, MONO, spacing=2.2),
    ]
    return svg(w, h, f"{name}: {line}. {stack}.", "".join(body), t, frame=False)


def touchline_art(t):
    steps = ["COLLECT", "MATCH", "STORE", "COMPARE", "SETTLE", "RESEARCH"]
    x0, gap, y = 54, 98, 206
    parts = [f'<path d="M{x0} {y}H{x0 + gap * 5}" stroke="{t["edge"]}" stroke-width="3"/>']
    for i, s in enumerate(steps):
        x = x0 + i * gap
        hot = s == "COMPARE"
        parts.append(f'<circle cx="{x}" cy="{y}" r="{11 if hot else 8}" fill="{t["accent"] if hot else t["panel"]}" '
                     f'stroke="{t["accent"]}" stroke-width="3"/>')
        parts.append(text(x, y + 38, s, 14, t["fg"] if hot else t["muted"], 700, MONO, "middle", 1))
    return "".join(parts)


def taximan_art(t):
    pills = [("2× Mabopane", t["edge"], t["fg"]), ("1× Wonderpark", t["edge"], t["fg"]), ("R100", t["accent"], t["fg"])]
    x, y, parts = 40, 188, []
    for label, edge, ink in pills:
        width = int(len(label) * 11.5 + 28)
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="40" rx="20" fill="{t["raised"]}" stroke="{edge}" stroke-width="2"/>')
        parts.append(text(x + width / 2, y + 27, label, 19, ink, 650, anchor="middle"))
        x += width + 10
    parts.append(text(x + 6, y + 28, "→", 24, t["muted"], 700))
    parts.append(text(x + 40, y + 30, "R48", 30, t["good"], 850, spacing=-1))
    return "".join(parts)


def toolkit(t):
    w, h = 1200, 222
    body = [text(40, 56, "TOOLKIT", 19, t["accent"], 700, MONO, spacing=3),
            text(1160, 56, "EXPLORING: " + "  ·  ".join(e.upper() for e in EXPLORING), 17, t["muted"], 650, MONO, "end", 2)]
    x, y = 40, 82
    for item in TOOLS:
        width = int(len(item) * 12.6 + 34)
        if x + width > w - 40:
            x, y = 40, y + 56
        body.append(f'<rect x="{x}" y="{y}" width="{width}" height="46" rx="8" fill="{t["panel"]}" stroke="{t["edge"]}" stroke-width="2"/>')
        body.append(text(x + width / 2, y + 31, item, 21, t["fg"], 600, anchor="middle"))
        x += width + 9
    return svg(w, h, "Toolkit: " + ", ".join(TOOLS) + ". Exploring: " + ", ".join(EXPLORING) + ".", "".join(body), t)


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
    w, h = 1200, 232
    total = sum(c for _, (c, _) in days)
    active = sum(1 for _, (c, _) in days if c)
    shades = [t["soft"], t["accent"] + "55", t["accent"] + "88", t["accent"] + "bb", t["accent"]]
    body = [text(40, 52, "ACTIVITY", 19, t["accent"], 700, MONO, spacing=3),
            text(1160, 52, f"{total} PUBLIC CONTRIBUTIONS  ·  {active} ACTIVE DAYS  ·  MOST WORK IS PRIVATE", 16, t["muted"], 650, MONO, "end", 1.6)]
    if days:
        first = date.fromisoformat(days[0][0])
        offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
        cell, gap = 16, 5
        weeks = (len(days) + offset + 6) // 7
        x0 = (w - weeks * (cell + gap) + gap) / 2
        for i, (_, (count, level)) in enumerate(days):
            col, row = divmod(i + offset, 7)
            body.append(f'<rect x="{x0 + col * (cell + gap):.1f}" y="{40 + 28 + row * (cell + gap)}" width="{cell}" height="{cell}" '
                        f'rx="3" fill="{shades[min(level, 4)]}"/>')
    return svg(w, h, f"GitHub activity: {total} public contributions in the last year. Most of my work is in private repositories.", "".join(body), t)


def write(name, maker, *args):
    for mode, t in THEMES.items():
        (OUT / f"{name}-{mode}.svg").write_text(maker(t, *args), encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:] != ["activity"]:
        write("hero", hero)
        for kind, label, caption in LINKS:
            write(f"link-{kind}", button, kind, label, caption)
        write("card-touchline", lambda t: card(t, "01", "LIVE DEMO", "Touchline", "Football odds pipeline on my own server",
                                                "PYTHON · DJANGO · SQLITE · CADDY", touchline_art(t)))
        write("card-taximan", lambda t: card(t, "02", "OPEN SOURCE", "Taximan", "Taxi fare and change calculator",
                                              "HTML · CSS · JS · WORKS OFFLINE", taximan_art(t)))
        write("toolkit", toolkit)
    write("activity", activity, contributions())


if __name__ == "__main__":
    main()
