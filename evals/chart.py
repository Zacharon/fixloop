#!/usr/bin/python3
"""Draws evals/faults-{light,dark}.svg from results.json: one square for every fault, one row for every way it was run.

Small samples are shown attempt by attempt, not as a percentage bar, and rows that nobody has run yet stay visibly empty.
Plain SVG, no dependencies. Run it by hand, or let `fixloop eval` run it after every attempt.
"""
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = "ui-sans-serif,-apple-system,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", soft="#5c5c5c", line="#e4e4e4", empty="#eeeeee", hit="#257de0", miss="#ffffff", edge="#c22f30"),
    "dark": dict(bg="#0d1117", ink="#f0f3f6", soft="#9da7b3", line="#262c36", empty="#1b212a", hit="#338ced", miss="#0d1117", edge="#f0716f"),
}
GROUPS = (("Written with the guide", "nlk"), ("Written by another model", "b"))
ARMS = (("title shown", True), ("title shown", False), ("complaint only", True), ("complaint only", False))
LEFT, CELL, STEP, GAP, TOP, ROW = 206, 24, 28, 30, 152, 40


def order(ids):
    return sorted(ids, key=lambda i: ("nlkb".index(i[0]), int(i[1:])))


def draw(rows, faults, theme):
    c, out = THEMES[theme], []
    say = lambda x, y, s, size=13, fill="ink", weight=400, anchor="start": out.append(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c[fill]}" text-anchor="{anchor}">{html.escape(str(s))}</text>')
    fair = [r for r in rows if not r.get("void")]
    x, at = LEFT, {}
    for g, (name, letters) in enumerate(GROUPS):
        ids = [i for i in order(faults) if i[0] in letters]
        x += GAP * bool(g)
        say(x, TOP - 38, name, 13, weight=600)
        say(x, TOP - 21, f"{len(ids)} faults", 12, "soft")
        for i in ids:
            at[i] = x
            x += STEP
    width, bottom = x - STEP + CELL + 84, TOP + ROW * len(ARMS) + 26
    title = "Every fault, every way it was run"
    say(24, 40, title, 20, weight=650)
    say(24, 62, "One square is one repair attempt in the lab. The lab, not the agent, decides whether the fault is gone.", 13, "soft")
    y = TOP
    for n, (ticket, guide) in enumerate(ARMS):
        y = TOP + n * ROW + (26 if n >= 2 else 0)
        if n in (0, 2):
            out.append(f'<line x1="24" x2="{width - 24}" y1="{y - 9}" y2="{y - 9}" stroke="{c["line"]}"/>')
            say(24, y + 11, "Title shown" if n == 0 else "Complaint only", 13, weight=600)
            say(24, y + 28, "can name the cause" if n == 0 else "a blind test", 12, "soft")
        say(LEFT - 14, y + 17, "guide" if guide else "no guide", 12, "soft", anchor="end")
        arm = [r for r in fair if r.get("ticket", "title shown") == ticket and r["guide"] == guide]
        for i, cx in at.items():
            tries = [r["fixed"] for r in arm if r["drill"] == i]
            tip = f"{i}, {ticket}, {'guide' if guide else 'no guide'}: " + (f"{sum(tries)} of {len(tries)} fixed" if tries else "not run")
            if not tries:
                mark = f'<rect x="{cx}" y="{y}" width="{CELL}" height="{CELL}" rx="6" fill="{c["empty"]}"/>'
            elif all(tries):
                mark = f'<rect x="{cx}" y="{y}" width="{CELL}" height="{CELL}" rx="6" fill="{c["hit"]}"/>'
            else:
                a, b = cx + 8, cx + CELL - 8
                mark = (f'<rect x="{cx + 1}" y="{y + 1}" width="{CELL - 2}" height="{CELL - 2}" rx="5" fill="{c["miss"]}" stroke="{c["edge"]}" stroke-width="2"/>'
                        f'<path d="M{a} {y + 8}L{b} {y + CELL - 8}M{b} {y + 8}L{a} {y + CELL - 8}" stroke="{c["edge"]}" stroke-width="2" stroke-linecap="round"/>')
            out.append(f"<g><title>{html.escape(tip)}</title>{mark}</g>")
        done = len({r["drill"] for r in arm})
        say(width - 24, y + 17, f"{sum(r['fixed'] for r in arm)} of {len(arm)}" if done else "not run", 13, "ink" if done else "soft", 600 if done else 400, "end")
    ky, kx = bottom + 40, 24
    for fill, edge, label in ((c["hit"], "", "fixed"), (c["miss"], c["edge"], "not fixed"), (c["empty"], "", "not run yet")):
        out.append(f'<rect x="{kx + 1}" y="{ky - 11}" width="12" height="12" rx="3" fill="{fill}"' + (f' stroke="{edge}" stroke-width="2"' if edge else "") + "/>")
        say(kx + 20, ky, label, 12, "soft")
        kx += 40 + 7 * len(label)
    models = ", ".join(sorted({r["model"].capitalize() for r in fair})) or "no model yet"
    say(width - 24, ky, f"Model: {models}. Small lab, one fault at a time.", 12, "soft", anchor="end")
    height = ky + 22
    counts = "; ".join(f"{t}, {'guide' if g else 'no guide'}: " + (f"{sum(r['fixed'] for r in a)} of {len(a)} fixed" if (a := [
        r for r in fair if r.get("ticket", "title shown") == t and r["guide"] == g]) else "not run") for t, g in ARMS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="t d" '
            f'font-family="{FONT}"><title id="t">{title}</title><desc id="d">{html.escape(counts)}</desc>'
            f'<rect width="{width}" height="{height}" rx="12" fill="{c["bg"]}"/>{"".join(out)}</svg>\n')


def main(rows=None):
    rows = json.loads((HERE / "results.json").read_text()) if rows is None else rows
    faults = {r["drill"] for r in rows}
    for theme in THEMES:
        (HERE / f"faults-{theme}.svg").write_text(draw(rows, faults, theme))


if __name__ == "__main__":
    sys.exit(main())
