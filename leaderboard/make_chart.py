"""Render the ReelCodeBench leaderboard chart for the README.

Reads the homepage leaderboard (docs/assets/tables.js), so the chart always
matches https://mrakas.github.io/reelcode/#leaderboard.

Usage: python leaderboard/make_chart.py
Writes docs/figures/leaderboard-light.svg and docs/figures/leaderboard-dark.svg,
and leaderboard/tables.md (the README leaderboard tables).
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "docs" / "assets" / "tables.js").read_text()
TABLES = json.loads(src[src.index("{"):src.rindex("}") + 1])

FAMILIES = [  # (name prefix, legend label, light, dark)
    ("GPT", "GPT", "#202123", "#E4E4E7"),
    ("Claude", "Claude", "#D97757", "#E8916F"),
    ("Gemini", "Gemini", "#1A73E8", "#5B9BFF"),
    ("Qwen", "Qwen", "#6E4CE0", "#9B82F5"),
    ("Kimi", "Kimi", "#495057", "#ADB5BD"),
    ("DeepSeek", "DeepSeek", "#4D6BFE", "#7D93FF"),
    ("GLM", "GLM", "#1F9D8B", "#3CC6B2"),
    ("MiMo", "MiMo", "#FF6900", "#FF8A33"),
    ("HY", "HY", "#0BA360", "#34C77F"),
    ("MiniMax", "MiniMax", "#E03E6B", "#F06A90"),
    ("Doubao", "Doubao", "#00B8C8", "#22D3E0"),
]
OTHER = ("", "Other", "#868E96", "#ADB5BD")
DIFFUSION = ("", "Video diffusion (pixel editing)", "#ADB5BD", "#6E7681")

THEMES = {
    "light": {"bg": "#FFFFFF", "fg": "#18181B", "muted": "#52525B", "grid": "#E4E4E7"},
    "dark": {"bg": "#0D1117", "fg": "#F4F4F5", "muted": "#A1A1AA", "grid": "#30363D"},
}

ROW, BAR, NAME_W, PLOT_W, VAL_W, PANEL_GAP = 26, 16, 210, 300, 44, 48
PAD, TOP = 24, 144


def family(row):
    if row["group"].startswith("Diffusion"):
        return DIFFUSION
    name = row["name"]
    for f in FAMILIES:
        if name.startswith(f[0]):
            return f
    return OTHER


def render(theme):
    t = THEMES[theme]
    ci = 2 if theme == "light" else 3
    panels = [("Reconstruction", "S_recon", "recon"), ("Editing", "S_edit", "edit")]
    rows = {k: sorted(TABLES[k], key=lambda r: (-r["v"][0], r["name"])) for _, _, k in panels}
    n = max(len(r) for r in rows.values())
    panel_w = NAME_W + PLOT_W + VAL_W
    width = PAD * 2 + panel_w * 2 + PANEL_GAP
    height = TOP + n * ROW + 40
    vmax = 80.0

    used = []
    for k in rows:
        for r in rows[k]:
            f = family(r)
            if f not in used:
                used.append(f)
    used.sort(key=lambda f: (FAMILIES + [OTHER, DIFFUSION]).index(f))

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
         'aria-labelledby="rc-lb-title rc-lb-desc" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">']
    o.append('<title id="rc-lb-title">ReelCodeBench leaderboard</title>')
    desc = " ".join(f'{title}: ' + "; ".join(f'{r["name"]} {r["v"][0]:.1f}' for r in rows[k]) + "."
                    for title, _, k in panels)
    o.append(f'<desc id="rc-lb-desc">{escape(desc)}</desc>')
    o.append(f'<rect width="{width}" height="{height}" rx="12" fill="{t["bg"]}"/>')
    o.append(f'<text x="{PAD}" y="40" font-size="26" font-weight="700" fill="{t["fg"]}">ReelCodeBench Leaderboard</text>')
    o.append(f'<text x="{PAD}" y="66" font-size="15" fill="{t["muted"]}">Score (0–100), mean of two judges · 420 clips · 420 edit tasks</text>')

    x = PAD
    for f in used:
        o.append(f'<rect x="{x}" y="84" width="12" height="12" rx="3" fill="{f[ci]}"/>')
        o.append(f'<text x="{x + 18}" y="95" font-size="13" fill="{t["muted"]}">{escape(f[1])}</text>')
        x += 18 + 7.6 * len(f[1]) + 22

    for p, (title, sym, k) in enumerate(panels):
        x0 = PAD + p * (panel_w + PANEL_GAP)
        px = x0 + NAME_W
        sub = "recon" if k == "recon" else "edit"
        o.append(f'<text x="{x0}" y="{TOP - 8}" font-size="16" font-weight="700" fill="{t["fg"]}">{title} '
                 f'<tspan font-weight="400" fill="{t["muted"]}">S</tspan><tspan font-size="11" dy="4" fill="{t["muted"]}">{sub}</tspan></text>')
        for g in range(0, int(vmax) + 1, 20):
            gx = px + g / vmax * PLOT_W
            o.append(f'<line x1="{gx:.1f}" y1="{TOP}" x2="{gx:.1f}" y2="{TOP + n * ROW}" stroke="{t["grid"]}" stroke-width="1"/>')
            o.append(f'<text x="{gx:.1f}" y="{TOP + n * ROW + 18}" font-size="12" text-anchor="middle" fill="{t["muted"]}">{g}</text>')
        for i, r in enumerate(rows[k]):
            y = TOP + i * ROW
            v = r["v"][0]
            f = family(r)
            bw = v / vmax * PLOT_W
            o.append(f'<text x="{px - 10}" y="{y + ROW / 2 + 5}" font-size="14" text-anchor="end" fill="{t["fg"]}">{escape(r["name"])}</text>')
            o.append(f'<rect x="{px}" y="{y + (ROW - BAR) / 2}" width="{bw:.1f}" height="{BAR}" rx="3" fill="{f[ci]}"/>')
            o.append(f'<text x="{px + bw + 6:.1f}" y="{y + ROW / 2 + 5}" font-size="13" font-weight="600" fill="{t["fg"]}">{v:.1f}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


GROUPS = ["Closed-source Models (API)", "Open-weight Models", "Diffusion Video Generation Models"]
COLS = {  # stage -> [(header, index in v)]
    "recon": [("S<sub>recon</sub>", 0), ("Rubric R", 1), ("Holistic H", 7)],
    "edit": [("S<sub>edit</sub>", 0), ("Completion C", 1), ("Keep K", 2), ("Quality Q", 3)],
}


def markdown(stage):
    cols = COLS[stage]
    best = [max(r["v"][i] for r in TABLES[stage] if r["v"][i] is not None) for _, i in cols]
    out = ["| Model | " + " | ".join(h for h, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
    for g in GROUPS:
        rows = sorted((r for r in TABLES[stage] if r["group"] == g), key=lambda r: (-r["v"][0], r["name"]))
        if not rows:
            continue
        out.append(f"| **{g}** |" + " |" * len(cols))
        for r in rows:
            cells = []
            for (_, i), b in zip(cols, best):
                v = r["v"][i]
                cells.append("–" if v is None else (f"**{v:.1f}**" if v == b else f"{v:.1f}"))
            out.append(f"| {r['name']} | " + " | ".join(cells) + " |")
    return "\n".join(out)


if __name__ == "__main__":
    out = ROOT / "docs" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    for th in THEMES:
        (out / f"leaderboard-{th}.svg").write_text(render(th))
        print("wrote", out / f"leaderboard-{th}.svg")
    (ROOT / "leaderboard" / "tables.md").write_text(
        "### Reconstruction\n\n" + markdown("recon") + "\n\n### Editing\n\n" + markdown("edit") + "\n")
    print("wrote", ROOT / "leaderboard" / "tables.md")
