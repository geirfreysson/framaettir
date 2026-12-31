"""Draw prompts-over-time.svg for PROMPTS.md: one dot per prompt, stacked by day.

    uv run python build_prompts_chart.py
"""
from pathlib import Path

# day of December 2026, prompts quoted in PROMPTS.md, other prompts, what happened
DAYS = [
    (23, 9, 5, ["Birthplace map", "goes online"]),
    (24, 5, 3, ["Tracing", "descendants"]),
    (25, 4, 4, ["Animated", "map"]),
    (26, 2, 1, []),
    (27, 0, 0, []),
    (28, 2, 10, ["Checking", "the numbers"]),
    (29, 0, 0, []),
    (30, 27, 24, ["Laki, the fire priest,", "fonts, published"]),
    (31, 0, 1, []),
]
W, H, LEFT, RIGHT = 797, 372, 20, 777
BASE, STEP, R, COLS = 268, 14, 5.2, 4
ORANGE, GREY = "#D94E24", "#8d8d8a"
SANS = 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Consolas, monospace'

quoted, other = sum(d[1] for d in DAYS), sum(d[2] for d in DAYS)
total = quoted + other
label = (f"{total} prompts from 23 to 31 December 2026, by day: "
         + ", ".join(f"{d} December {q + o}" for d, q, o, _ in DAYS) + ".")
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">',
    f"<style>text {{ font-family: {SANS}; font-size: 12px; fill: #666; }}"
    " .b { font-size: 13px; font-weight: 600; fill: #222; }"
    f" .c {{ font-family: {MONO}; font-size: 11.5px; fill: #5f5c58; }}</style>",
    f'<rect width="{W}" height="{H}" fill="#f6f6f4"/>',
    f'<text class="b" x="{LEFT}" y="32">{total} prompts, from a family tree to a blog post</text>',
    f'<circle cx="{LEFT + 5}" cy="50" r="{R}" fill="{ORANGE}"/><text x="{LEFT + 16}" y="54">quoted on this page ({quoted})</text>',
    f'<circle cx="{LEFT + 181}" cy="50" r="{R}" fill="{GREY}"/><text x="{LEFT + 192}" y="54">small fixes, questions and publishing ({other})</text>',
    f'<line x1="{LEFT}" x2="{RIGHT}" y1="{BASE}" y2="{BASE}" stroke="#ccc"/>',
]
slot = (RIGHT - LEFT) / len(DAYS)
for i, (day, q, o, notes) in enumerate(DAYS):
    mid, n = LEFT + slot * (i + .5), q + o
    cols = min(COLS, n)
    for k in range(n):
        x = mid + (k % COLS - (cols - 1) / 2) * STEP
        y = BASE - 10 - k // COLS * STEP
        out.append(f'<circle cx="{x:.1f}" cy="{y}" r="{R}" fill="{ORANGE if k < q else GREY}"/>')
    if n:
        top = BASE - 10 - (n - 1) // COLS * STEP
        out.append(f'<text class="b" x="{mid:.1f}" y="{top - 12}" text-anchor="middle">{n}</text>')
    out.append(f'<text x="{mid:.1f}" y="{BASE + 19}" text-anchor="middle">{day} Dec</text>')
    for j, line in enumerate(notes):
        out.append(f'<text x="{mid:.1f}" y="{BASE + 37 + j * 14}" text-anchor="middle" style="font-size: 11px">{line}</text>')
out += [f'<text class="c" x="{LEFT}" y="{H - 18}">Each dot is one prompt typed into Claude Code.</text>', "</svg>"]
Path(__file__).with_name("prompts-over-time.svg").write_text("\n".join(out) + "\n", encoding="utf-8")
print(total, quoted, other)
