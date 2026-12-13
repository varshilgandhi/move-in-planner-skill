#!/usr/bin/env python3
"""Turn a move-in plan (JSON) into one printable HTML page: a top-down sketch per room plus the lists.

Also checks the sketch: items that overlap, items outside the room, items in front of a door,
and walkways under 75 cm. Problems are printed and shown on the page, so a wrong fit is caught here
and not on moving day.

Usage: python3 render_layout.py plan.json [-o plan.html]
Plan format: see ../references/plan-format.md
"""
import argparse, html, json, sys
from pathlib import Path

COLORS = {  # status -> (fill, stroke, label)
    "keep":    ("#e8efe6", "#4d6b47", "From your old home"),
    "add":     ("#f6e9d7", "#a8742f", "Add (new)"),
    "storage": ("#e6e9ef", "#5a6478", "Closed storage"),
    "builtin": ("#efefef", "#9a9a9a", "Already in the new home"),
}
WALK_MIN = 75   # cm, comfortable walkway
DOOR_CLEAR = 90  # cm, keep this square clear inside each door
E = html.escape


def norm(it):
    """rotate: 90/270 swaps width and depth, so an item can be turned without rewriting its size."""
    if it.get("rotate", 0) % 180 == 90 and not it.get("_rot"):
        it["w"], it["d"], it["_rot"] = it["d"], it["w"], True
    return it


def rect(it):
    return it["x"], it["y"], it["x"] + it["w"], it["y"] + it["d"]


def is_big(it):
    return it.get("walk") or (it["w"] * it["d"] >= 5000 and not it.get("stack_ok") and not it.get("on_wall"))


def overlap(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return min(ax2, bx2) - max(ax1, bx1), min(ay2, by2) - max(ay1, by1)


def door_zone(room, dr):
    W, D, at, w = room["w"], room["d"], dr["at"], dr.get("width", 90)
    c = DOOR_CLEAR
    return {"N": (at, 0, at + w, c), "S": (at, D - c, at + w, D),
            "W": (0, at, c, at + w), "E": (W - c, at, W, at + w)}[dr["wall"]]


def check_room(room):
    probs = []
    items = [norm(i) for i in room.get("items", [])]
    floor = [i for i in items if not i.get("on_wall")]
    for i in items:
        x1, y1, x2, y2 = rect(i)
        if x1 < 0 or y1 < 0 or x2 > room["w"] + 0.5 or y2 > room["d"] + 0.5:
            probs.append(f"{i['name']} goes outside the room ({room['w']}x{room['d']} cm).")
    for a in range(len(floor)):
        for b in range(a + 1, len(floor)):
            A, B = floor[a], floor[b]
            if A.get("stack_ok") or B.get("stack_ok"):
                continue
            ox, oy = overlap(rect(A), rect(B))
            if ox > 2 and oy > 2:
                probs.append(f"{A['name']} and {B['name']} overlap.")
            elif not (A.get("touch_ok") or B.get("touch_ok")):
                # narrow gap that someone has to walk through
                gx, gy = -ox, -oy
                if 0 < gx < WALK_MIN and oy > 30 and is_big(A) and is_big(B):
                    probs.append(f"Only {gx:.0f} cm to walk between {A['name']} and {B['name']} (aim for {WALK_MIN}).")
                if 0 < gy < WALK_MIN and ox > 30 and is_big(A) and is_big(B):
                    probs.append(f"Only {gy:.0f} cm to walk between {A['name']} and {B['name']} (aim for {WALK_MIN}).")
    for dr in room.get("doors", []):
        if dr.get("type") == "opening":
            continue
        z = door_zone(room, dr)
        for i in floor:
            if i.get("status") == "builtin":
                continue
            ox, oy = overlap(z, rect(i))
            if ox > 5 and oy > 5:
                probs.append(f"{i['name']} blocks the door on the {dr['wall']} wall.")
    return probs


def svg_room(room, px=340, north=False):
    W, D = room["w"], room["d"]
    s = px / max(W, D)
    pad = 26
    vw, vh = W * s + 2 * pad, D * s + 2 * pad
    o = [f'<svg viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}" role="img" aria-label="{E(room["name"])} layout">',
         f'<rect x="{pad}" y="{pad}" width="{W*s:.1f}" height="{D*s:.1f}" fill="#fff" stroke="#222" stroke-width="3"/>']
    def wall_seg(wall, at, w):
        if wall == "N": return pad + at * s, pad, pad + (at + w) * s, pad
        if wall == "S": return pad + at * s, pad + D * s, pad + (at + w) * s, pad + D * s
        if wall == "W": return pad, pad + at * s, pad, pad + (at + w) * s
        return pad + W * s, pad + at * s, pad + W * s, pad + (at + w) * s
    for wd in room.get("windows", []):
        x1, y1, x2, y2 = wall_seg(wd["wall"], wd["at"], wd.get("width", 120))
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#6fa8dc" stroke-width="7"/>')
    for dr in room.get("doors", []):
        x1, y1, x2, y2 = wall_seg(dr["wall"], dr["at"], dr.get("width", 90))
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#fff" stroke-width="7"/>')
        if dr.get("type") == "opening":
            continue
        zx1, zy1, zx2, zy2 = door_zone(room, dr)
        o.append(f'<rect x="{pad+zx1*s:.1f}" y="{pad+zy1*s:.1f}" width="{(zx2-zx1)*s:.1f}" height="{(zy2-zy1)*s:.1f}" fill="none" stroke="#bbb" stroke-dasharray="4 3"/>')
    for n, it in enumerate(room.get("items", []), 1):
        norm(it)
        fill, stroke, _ = COLORS.get(it.get("status", "keep"), COLORS["keep"])
        x, y, w, d = pad + it["x"] * s, pad + it["y"] * s, it["w"] * s, it["d"] * s
        dash = ' stroke-dasharray="5 3"' if it.get("on_wall") else ""
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{d:.1f}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}><title>{E(it["name"])}</title></rect>')
        if it.get("stack_ok"):  # rugs: number in the bottom-right corner, out of the way of what sits on them
            lx, ly = x + w - 9, y + d - 9
        elif w < 22 or d < 22:
            lx, ly = x + w / 2, y + d / 2
        else:
            lx, ly = x + 10, y + 10
        o.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="8" fill="#fff" stroke="{stroke}"/><text x="{lx:.1f}" y="{ly+4:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{stroke}">{n}</text>')
    o.append(f'<text x="{pad+W*s/2:.1f}" y="16" text-anchor="middle" font-size="11" fill="#777">{"N ↑ · " if north else ""}{W/100:.1f} m × {D/100:.1f} m{"" if room.get("measured") else " (estimated)"}</text>')
    o.append("</svg>")
    return "\n".join(o)


def li(items):
    return "".join(f"<li>{x}</li>" for x in items)


def render(plan):
    all_probs = {}
    rooms_html = []
    for room in plan["rooms"]:
        probs = check_room(room) if room.get("w") else []
        if probs:
            all_probs[room["name"]] = probs
        legend = "".join(
            f'<li><b>{n}.</b> {E(it["name"])} <span class="tag {E(it.get("status","keep"))}">{COLORS.get(it.get("status","keep"),COLORS["keep"])[2]}</span>'
            + (f' <span class="note">{E(it["note"])}</span>' if it.get("note") else "") + "</li>"
            for n, it in enumerate(room.get("items", []), 1))
        sketch = svg_room(room, north=plan.get("north_known", False)) if room.get("w") else ""
        warn = f'<div class="warn"><b>Check before moving in:</b><ul>{li(E(p) for p in probs)}</ul></div>' if probs else ""
        why = f'<p class="why">{E(room["idea"])}</p>' if room.get("idea") else ""
        tips = f'<ul class="tips">{li(E(t) for t in room["tips"])}</ul>' if room.get("tips") else ""
        rooms_html.append(f'<section class="room"><h2>{E(room["name"])}</h2>{why}<div class="grid"><div>{sketch}</div><ol class="items">{legend}</ol></div>{tips}{warn}</section>')

    def table(rows, cols):
        if not rows:
            return ""
        head = "".join(f"<th>{E(c[1])}</th>" for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{E(str(r.get(c[0],'')))}</td>" for c in cols) + "</tr>" for r in rows)
        return f"<table><tr>{head}</tr>{body}</table>"

    let_go = table(plan.get("let_go", []), [("item", "Item"), ("why", "Why"), ("way", "Best way"), ("who_decides", "Who decides")])
    add = table(plan.get("add", []), [("item", "Add"), ("room", "Room"), ("why", "What it fixes"), ("price", "Approx. price"), ("priority", "Priority")])
    steps = li(E(s) for s in plan.get("steps", []))
    months = li(E(s) for s in plan.get("three_months", []))
    lo = sum(a.get("cost_min", 0) for a in plan.get("add", []))
    hi = sum(a.get("cost_max", 0) for a in plan.get("add", []))
    budget = plan.get("budget")
    budget_html = ""
    if hi:
        budget_html = f"<p><b>Total: about {lo:,} - {hi:,}</b>" + (f" against a budget of {budget:,}." if budget else ".") + "</p>"
        if budget is not None and hi > budget:
            budget_html += f'<div class="warn">The top of this range is over the budget by {hi-budget:,}. Buy in priority order and stop at the budget; the plan works without the last items.</div>'
    unmeasured = [r["name"] for r in plan["rooms"] if r.get("w") and not r.get("measured")]
    draft = ""
    if unmeasured:
        draft = f'<div class="warn"><b>Draft layout.</b> These room sizes are estimated from video, not measured: {E(", ".join(unmeasured))}. Measure them (length × width, and where doors and windows are) before moving anything heavy.</div>'
    box = li(E(s) for s in plan.get("first_night_box", []))
    summary = li(E(s) for s in plan.get("big_moves", []))
    probs_top = ""
    if all_probs:
        probs_top = '<div class="warn"><b>Fit checks to measure before moving day:</b><ul>' + "".join(
            f"<li><b>{E(r)}:</b> {E('; '.join(p))}</li>" for r, p in all_probs.items()) + "</ul></div>"
    legend = "".join(f'<span class="tag {k}">{v[2]}</span> ' for k, v in COLORS.items())
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(plan.get('title','Move-in plan'))}</title>
<style>
body{{font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#222;max-width:980px;margin:0 auto;padding:24px;background:#faf8f5}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:20px;margin:0 0 6px}} .sub{{color:#666;margin:0 0 18px}}
.room,.box{{background:#fff;border:1px solid #e6e1da;border-radius:12px;padding:18px;margin:16px 0;break-inside:avoid}}
.grid{{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start}} .grid>div{{flex:0 0 auto}} .items{{flex:1;min-width:240px;margin:0;padding-left:0;list-style:none}}
.items li{{margin:4px 0}} .note{{color:#666;font-size:13px}} .why{{color:#444;font-style:italic;margin:0 0 10px}}
.tag{{font-size:11px;padding:1px 7px;border-radius:9px;white-space:nowrap}} .keep{{background:#e8efe6;color:#4d6b47}} .add{{background:#f6e9d7;color:#a8742f}} .storage{{background:#e6e9ef;color:#5a6478}} .builtin{{background:#efefef;color:#777}}
.warn{{background:#fff4e5;border:1px solid #f0c48a;border-radius:8px;padding:8px 12px;margin-top:10px}} .warn ul{{margin:4px 0}}
table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{border-bottom:1px solid #eee;padding:6px 8px;text-align:left;vertical-align:top}} th{{color:#666;font-weight:600}}
.tips li{{margin:3px 0}} footer{{color:#888;font-size:12px;margin-top:24px}}
@media print{{body{{background:#fff}} .room,.box{{border-color:#ccc}}}}
</style></head><body>
<h1>{E(plan.get('title','Your move-in plan'))}</h1>
<p class="sub">{E(plan.get('subtitle',''))}</p>
{f'<div class="box"><h2>The big moves</h2><ol>{summary}</ol></div>' if summary else ''}
{draft}
{probs_top}
<p>{legend} · blue line = window · white gap = door · dashed square = keep clear · dashed outline = on the wall</p>
{''.join(rooms_html)}
{f'<div class="box"><h2>Let go, with respect</h2>{let_go}</div>' if let_go else ''}
{f'<div class="box"><h2>Few things to add</h2>{add}{budget_html}</div>' if add else ''}
{f'<div class="box"><h2>Setup order</h2><ol>{steps}</ol></div>' if steps else ''}
{f'<div class="box"><h2>The first 3 months: habits to start now</h2><ul>{months}</ul></div>' if months else ''}
{f'<div class="box"><h2>First-night box (carry it yourself)</h2><ul>{box}</ul></div>' if box else ''}
<footer>Sketch is to scale from the sizes given; sizes read from video are estimates, so measure anything marked to check. Made with the move-in-planner Claude skill.</footer>
</body></html>"""
    if budget is not None and hi > budget:
        all_probs["Budget"] = [f"add list tops out at {hi:,}, budget is {budget:,}"]
    if unmeasured:
        all_probs["Sizes"] = ["estimated, not measured: " + ", ".join(unmeasured)]
    return page, all_probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    page, probs = render(plan)
    out = Path(a.out or Path(a.plan).with_suffix(".html"))
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out}")
    if probs:
        print("FIT CHECKS:")
        for r, ps in probs.items():
            for p in ps:
                print(f"  - {r}: {p}")
    else:
        print("fit checks: none")


if __name__ == "__main__":
    sys.exit(main())
