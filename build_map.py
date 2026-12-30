"""Build index.html: a heatmap of where ancestors were born.

Reads forfedur.csv, places each birthplace with the coordinates in places.py,
and writes a self-contained HTML page: Iceland's outline (iceland.geojson,
Natural Earth) drawn as SVG with a canvas heat layer. No external requests.

Usage:
    uv run python build_map.py [--min-gen 1] [--max-gen 7]
"""
import argparse
import csv
import html
import json
import re
from datetime import date as date_cls
from collections import Counter
from pathlib import Path

from places import PLACES

ROOT = Path(__file__).parent
CSV_IN = ROOT / "forfedur.csv"
OUT = ROOT / "index.html"  # served by GitHub Pages
ICELAND = ROOT / "iceland.geojson"


# People shown as a labelled point. If their generation is on the map they follow its
# button; if not, they are always shown and left out of the counts. Keyed by lineage.
EXTRA = {
    # The source says "Reynistaðaklaustri, V-Skaft.", but Reynistaður is in Skagafjörður (see places.py).
    "FMFFFMM": {"place": "Reynistaður, Skagafjörður", "date": "December 1753",
                "note": "daughter of Jón Steingrímsson, the fire priest"},
}


def load_extra() -> list[dict]:
    people = []
    with open(CSV_IN, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["line"] in EXTRA:
                lat, lon = PLACES[r["birthplace"].strip()]
                people.append({"name": html.unescape(html.unescape(r["name"])), "gen": int(r["generations_back"]),
                               "rel": r["relationship"], "lat": lat, "lon": lon, **EXTRA[r["line"]]})
    return people


def load(min_gen: int, max_gen: int):
    placed, unplaced = [], []
    with open(CSV_IN, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            gen = int(r["generations_back"])
            if not min_gen <= gen <= max_gen:
                continue
            # Some names are double-escaped in the source; unescape twice.
            name = html.unescape(html.unescape(r["name"]))
            place = r["birthplace"].strip()
            date = r["birth_date"]
            m = re.search(r"\d{4}", date)
            if not r["death_text"].strip() and m and int(m.group(0)) > date_cls.today().year - 110:
                # Possibly still alive: publish only the decade of birth, e.g. "1950s".
                date = f"{m.group(0)[:3]}0s"
            person = {"name": name, "gen": gen, "rel": r["relationship"], "line": r["line"],
                      "date": date, "place": place}
            coords = PLACES.get(place)
            if coords:
                person["lat"], person["lon"] = coords
                placed.append(person)
            else:
                person["reason"] = ("abroad" if place in PLACES else
                                    "no birthplace recorded" if not place else "not in places.py")
                unplaced.append(person)
    return placed, unplaced


def incomplete_generations(min_gen: int, max_gen: int) -> str:
    """Say which generations have people whose child lists them but who were never fetched."""
    with open(CSV_IN, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = {r["indId"] for r in rows}
    missing: dict[int, set] = {}
    for r in rows:
        for pid in (r["father_id"], r["mother_id"]):
            if pid and pid not in ids:
                missing.setdefault(int(r["generations_back"]) + 1, set()).add(pid)
    parts = []
    for g in sorted(missing):
        if min_gen <= g <= max_gen:
            have = sum(int(r["generations_back"]) == g for r in rows)
            parts.append(f" Generation {g} is incomplete: {have} of {have + len(missing[g])} known people collected.")
    return "".join(parts)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Birthplaces of ancestors, generations {min_gen}–{max_gen}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root {{ --fg: #1a1a1a; --muted: #666; --line: #d9d9d9; --sea: #eef1f4; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
         margin: 0; color: var(--fg); background: #fff; line-height: 1.45; }}
  main {{ max-width: 1040px; margin: 0 auto; padding: 2rem 1.25rem 3rem; }}
  h1 {{ font-size: 1.6rem; font-weight: 600; margin: 0; letter-spacing: -.01em; }}
  /* index.html?embed: shown in an iframe under a heading of its own */
  .embed h1 {{ display: none; }}
  /* same panel and caption style as the other charts in the blog post */
  .embed body {{ background: #f6f6f4; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
  .embed main {{ max-width: none; padding: 20px; }}
  .embed footer {{ margin-top: 1rem; }}
  .embed #summary {{ display: none; }}
  .sub {{ color: var(--muted); margin: .25rem 0 1.5rem; }}
  .stats {{ display: flex; gap: 2.5rem; flex-wrap: wrap; margin-bottom: 1.5rem; }}
  .stat b {{ display: block; font-size: 1.6rem; font-weight: 600; font-variant-numeric: tabular-nums; }}
  .stat span {{ color: var(--muted); font-size: .85rem; }}
  .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: .4rem .5rem; margin-bottom: .75rem; }}
  .controls .label {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted);
                      margin-right: .25rem; }}
  .controls .sep {{ width: 1px; height: 1.4rem; background: var(--line); margin: 0 .5rem; }}
  .chip {{ display: inline-flex; align-items: center; gap: .35rem; border: 1px solid var(--line);
           border-radius: 999px; padding: .25rem .7rem; font-size: .85rem; cursor: pointer; user-select: none; }}
  .chip:hover {{ border-color: #999; }}
  .chip input {{ margin: 0; accent-color: #1a1a1a; }}
  .chip {{ color: var(--muted); }}
  .chip:has(input:checked) {{ background: #f2f2f2; color: var(--fg); border-color: #888; }}
  .chip small {{ opacity: .7; }}
  #wrap {{ position: relative; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: var(--sea); }}
  #wrap svg, #wrap canvas {{ display: block; width: 100%; height: auto; }}
  #heat {{ position: absolute; left: 0; top: 0; pointer-events: none; }}
  #overlay {{ position: absolute; left: 0; top: 0; }}
  .land {{ fill: #fff; stroke: #8a8a8a; stroke-width: 1; stroke-linejoin: round; }}
  .town {{ fill: #444; }}
  .town-label {{ font-size: 13px; fill: #444; paint-order: stroke; stroke: #fff; stroke-width: 3px; }}
  .pt {{ fill: #fff; stroke: #1a1a1a; stroke-width: 1.2; cursor: pointer; }}
  .pt:hover, .pt.sel {{ fill: #1a1a1a; }}
  .extra {{ fill: #D94E24; stroke: #fff; stroke-width: 1.5; cursor: pointer; }}
  .extra-label {{ font-size: 13px; font-weight: 600; fill: #D94E24; paint-order: stroke; stroke: #fff; stroke-width: 3px; }}
  .legend {{ position: absolute; right: 12px; bottom: 12px; background: rgba(255,255,255,.9);
             border: 1px solid var(--line); border-radius: 4px; padding: .4rem .6rem; font-size: .75rem; color: var(--muted); }}
  .legend .bar {{ width: 140px; height: 8px; border-radius: 2px; margin: .25rem 0 .1rem;
                  background: linear-gradient(90deg, rgba(254,204,92,.5), #fd8d3c, #e31a1c, #800026); }}
  .legend .ends {{ display: flex; justify-content: space-between; }}
  #info {{ margin-top: .75rem; padding: .6rem .8rem; border-left: 3px solid var(--line); font-size: .9rem;
           color: var(--muted); min-height: 2.6rem; }}
  #info b {{ color: var(--fg); font-weight: 600; }}
  #summary {{ font-size: 1.1rem; margin: 1.5rem 0 .3rem; }}
  .muted {{ color: var(--muted); font-size: .9rem; margin: 0; }}
  footer {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid var(--line); color: var(--muted); font-size: .8rem; }}
  .embed :is(.sub, #info, .muted, footer) {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Consolas, monospace;
                                              font-size: 12.5px; line-height: 1.55; color: #5f5c58; }}
  .embed footer {{ font-size: 11.5px; }}
  .embed .chip:not(:has(input:checked)) {{ background: #fff; }}
  .embed .chip:has(input:checked) {{ background: #e9e9e6; }}
  @media (max-width: 600px) {{ .town-label, .extra-label {{ font-size: 18px; }} .legend {{ display: none; }} }}
</style>
<script>
if (new URLSearchParams(location.search).has("embed")) {{
  document.documentElement.classList.add("embed");
  document.head.insertAdjacentHTML("beforeend", '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=JetBrains+Mono:wght@400;500&display=swap">');
}}
</script>
</head>
<body>
<main>
<h1>Where my ancestors were born</h1>
<p class="sub">Generations {min_gen}–{max_gen} back, from parents to {oldest}.{incomplete}{extra_text}</p>

<div class="stats">
  <div class="stat"><b id="n_total">{n_total}</b><span>ancestors</span></div>
  <div class="stat"><b id="n_placed">{n_placed}</b><span>on the map</span></div>
  <div class="stat"><b id="n_places">{n_places}</b><span>separate birthplaces</span></div>
</div>

<div class="controls">
  <span class="label">Generations</span>
  <span id="gens" style="display:contents"></span>
  <span class="sep"></span>
  <label class="chip"><input type="checkbox" id="dots" checked> points</label>
  <label class="chip"><input type="checkbox" id="towns" checked> towns</label>
</div>
<div id="wrap">
  <svg id="base"></svg>
  <canvas id="heat"></canvas>
  <svg id="overlay"></svg>
  <div class="legend">Births<div class="bar"></div><div class="ends"><span>few</span><span>many</span></div></div>
</div>
<div id="info">Click a point to see who was born there.</div>

<p id="summary"></p>
<p class="muted">{unplaced_text}</p>

<footer>
  Data: Íslendingabók. Birthplaces are placed by hand: farms and towns on the spot, parishes and districts at
  roughly their centre (up to ~10–15 km off). Coastline: Natural Earth 1:10m (public domain).
</footer>
</main>

<script>
const PEOPLE = {people_json};
const EXTRA = {extra_json};
const GENS = {gens_json};
const TOTALS = {totals_json};  // everyone per generation, on the map or not
const ICELAND = {iceland_json};
const TOWNS = [
  ["Reykjavík", 64.146, -21.94], ["Akureyri", 65.683, -18.09], ["Ísafjörður", 66.075, -23.13],
  ["Egilsstaðir", 65.265, -14.395], ["Höfn", 64.25, -15.21], ["Vík", 63.419, -19.006],
  ["Selfoss", 63.933, -21.0], ["Stykkishólmur", 65.075, -22.73], ["Sauðárkrókur", 65.746, -19.64],
  ["Húsavík", 66.045, -17.34], ["Borgarnes", 64.539, -21.92], ["Blönduós", 65.66, -20.29],
  ["Patreksfjörður", 65.596, -23.99], ["Vestmannaeyjar", 63.44, -20.27],
];
// Rough areas for the summary under the map: [name, lat, lon, radius km].
const AREAS = [
  ["Akureyri og nágrenni", 65.62, -18.08, 40],
  ["Reykjavík", 64.13, -21.95, 15],
  ["Landeyjar og Eyjafjöll", 63.64, -20.05, 22],
  ["Rangárvellir og Land", 63.90, -20.25, 22],
  ["Þingeyjarsveit", 65.70, -17.60, 25],
  ["Skagafjörður", 65.95, -19.30, 30],
  ["Snæfellsnes", 64.88, -23.25, 35],
  ["Reyðarfjörður og Mjóifjörður", 65.10, -14.00, 25],
  ["Breiðafjörður og Reykhólar", 65.45, -22.50, 30],
  ["Strandir og Húnaflói", 65.40, -21.20, 30],
];
const km = (a1, o1, a2, o2) => {{
  const r = Math.PI / 180, x = (o2 - o1) * r * Math.cos((a1 + a2) / 2 * r), y = (a2 - a1) * r;
  return 6371 * Math.hypot(x, y);
}};
const LABELS = {{1: "parents", 2: "grandparents", 3: "great-grandparents"}};

// Equirectangular projection, x scaled by cos(latitude) so the shape isn't stretched.
const LON0 = -24.7, LON1 = -13.3, LAT0 = 63.25, LAT1 = 66.6, KX = Math.cos(65 * Math.PI / 180);
const W = 1100, H = Math.round(W * (LAT1 - LAT0) / ((LON1 - LON0) * KX));
const px = (lat, lon) => [(lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H];

const NS = "http://www.w3.org/2000/svg";
const base = document.getElementById("base"), overlay = document.getElementById("overlay");
for (const s of [base, overlay]) {{ s.setAttribute("viewBox", `0 0 ${{W}} ${{H}}`); }}
const heatCanvas = document.getElementById("heat");
heatCanvas.width = W; heatCanvas.height = H;
heatCanvas.style.width = "100%"; heatCanvas.style.height = "100%";
overlay.style.width = "100%"; overlay.style.height = "100%";

let d = "";
for (const poly of ICELAND.coordinates)
  for (const ring of poly)
    d += "M" + ring.map(([lon, lat]) => px(lat, lon).map(v => v.toFixed(1)).join(",")).join("L") + "Z";
const land = document.createElementNS(NS, "path");
land.setAttribute("d", d); land.setAttribute("class", "land");
base.appendChild(land);

function el(name, attrs, parent) {{
  const e = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent.appendChild(e); return e;
}}
function esc(s) {{ const t = document.createElement("div"); t.textContent = s; return t.innerHTML; }}

// Heat colour ramp: transparent → yellow → orange → red → dark red.
const ramp = (() => {{
  const c = document.createElement("canvas"); c.width = 256; c.height = 1;
  const g = c.getContext("2d"), grad = g.createLinearGradient(0, 0, 256, 0);
  grad.addColorStop(0.0, "rgba(255,255,178,0)"); grad.addColorStop(0.25, "#fecc5c");
  grad.addColorStop(0.5, "#fd8d3c"); grad.addColorStop(0.75, "#e31a1c"); grad.addColorStop(1.0, "#800026");
  g.fillStyle = grad; g.fillRect(0, 0, 256, 1);
  return g.getImageData(0, 0, 256, 1).data;
}})();

function drawHeat(sel) {{
  const ctx = heatCanvas.getContext("2d");
  ctx.clearRect(0, 0, W, H);
  const R = 34;
  for (const p of sel) {{
    const [x, y] = px(p.lat, p.lon);
    const g = ctx.createRadialGradient(x, y, 0, x, y, R);
    g.addColorStop(0, "rgba(0,0,0,0.22)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  }}
  const img = ctx.getImageData(0, 0, W, H), a = img.data;
  for (let i = 0; i < a.length; i += 4) {{
    const v = a[i + 3];
    if (!v) continue;
    a[i] = ramp[v * 4]; a[i + 1] = ramp[v * 4 + 1]; a[i + 2] = ramp[v * 4 + 2];
    a[i + 3] = Math.min(230, 60 + v * 1.2);
  }}
  ctx.putImageData(img, 0, 0);
}}

const gensBox = document.getElementById("gens");
for (const g of GENS) {{
  const lab = document.createElement("label");
  const name = LABELS[g] || (g - 2) + "× great-grandparents";
  lab.className = "chip"; lab.title = name;
  lab.innerHTML = `<input type="checkbox" value="${{g}}" checked> ${{g}} <small>${{name}}</small>`;
  gensBox.appendChild(lab);
}}

function render() {{
  const on = new Set([...gensBox.querySelectorAll("input:checked")].map(i => +i.value));
  const sel = PEOPLE.filter(p => on.has(p.gen));
  drawHeat(sel);
  document.getElementById("n_total").textContent = GENS.filter(g => on.has(g)).reduce((n, g) => n + TOTALS[g], 0);
  document.getElementById("n_placed").textContent = sel.length;
  document.getElementById("n_places").textContent = new Set(sel.map(p => p.lat + "," + p.lon)).size;
  overlay.innerHTML = "";

  if (document.getElementById("towns").checked) {{
    for (const [name, lat, lon] of TOWNS) {{
      const [x, y] = px(lat, lon);
      el("rect", {{x: x - 2.5, y: y - 2.5, width: 5, height: 5, class: "town"}}, overlay);
      el("text", {{x: x + 6, y: y + 4, class: "town-label"}}, overlay).textContent = name;
    }}
  }}

  const groups = new Map();
  for (const p of sel) {{
    const k = p.lat + "," + p.lon;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(p);
  }}
  if (document.getElementById("dots").checked) {{
    for (const ps of groups.values()) {{
      const [x, y] = px(ps[0].lat, ps[0].lon);
      const c = el("circle", {{cx: x, cy: y, r: 2.5 + Math.sqrt(ps.length) * 1.3, class: "pt"}}, overlay);
      el("title", {{}}, c).textContent = ps.map(p => `${{p.name}} (gen ${{p.gen}}), ${{p.place}}`).join("\\n");
      c.addEventListener("click", () => {{
        overlay.querySelectorAll(".pt.sel").forEach(e => e.classList.remove("sel"));
        c.classList.add("sel");
        document.getElementById("info").innerHTML = ps.map(p =>
          `<b>${{esc(p.name)}}</b>: gen ${{p.gen}}, ${{esc(p.rel)}}, born ${{esc(p.date)}}, ${{esc(p.place)}}`).join("<br>");
      }});
    }}
  }}

  if (document.getElementById("dots").checked) {{
    for (const p of EXTRA) {{
      if (GENS.includes(p.gen) && !on.has(p.gen)) continue;
      const [x, y] = px(p.lat, p.lon);
      const c = el("circle", {{cx: x, cy: y, r: 6, class: "extra"}}, overlay);
      el("title", {{}}, c).textContent = `${{p.name}} (gen ${{p.gen}}), ${{p.place}}`;
      el("text", {{x, y: y + 21, "text-anchor": "middle", class: "extra-label"}}, overlay).textContent = p.name;
      c.addEventListener("click", () => {{
        overlay.querySelectorAll(".pt.sel").forEach(e => e.classList.remove("sel"));
        document.getElementById("info").innerHTML =
          `<b>${{esc(p.name)}}</b>: gen ${{p.gen}}, ${{esc(p.rel)}}, born ${{esc(p.date)}}, ${{esc(p.place)}}, ${{esc(p.note)}}`;
      }});
    }}
  }}

  // Rough regional summary: each person goes to the nearest area within its radius;
  // only the 4 biggest areas (min 2 people) are named; everyone else counts as "other places".
  const counts = new Map(), rest = [];
  for (const p of sel) {{
    let best = null, bestD = Infinity;
    for (const [name, lat, lon, r] of AREAS) {{
      const dist = km(p.lat, p.lon, lat, lon);
      if (dist <= r && dist < bestD) {{ best = name; bestD = dist; }}
    }}
    if (best) counts.set(best, (counts.get(best) || []).concat([p])); else rest.push(p);
  }}
  const ranked = [...counts].sort((a, b) => b[1].length - a[1].length);
  const shown = [];
  for (const [name, ps] of ranked) (shown.length < 4 && ps.length >= 2 ? shown.push([name, ps.length]) : rest.push(...ps));
  const nPlaces = new Set(rest.map(p => p.lat + "," + p.lon)).size;
  let text = shown.map(([name, n]) => `${{name}}: ${{n}}`).join(", ");
  if (rest.length) text += (text ? " og " : "") + `${{rest.length}} á ${{nPlaces}} ${{shown.length ? "öðrum " : ""}}${{nPlaces === 1 ? "stað" : "stöðum"}}`;
  document.getElementById("summary").textContent = sel.length ? text + "." : "Engin kynslóð valin.";
}}

gensBox.addEventListener("change", render);
document.getElementById("dots").addEventListener("change", render);
document.getElementById("towns").addEventListener("change", render);
render();
// Embedded: tell the surrounding page how tall this is, so it can fit the frame.
if (document.documentElement.classList.contains("embed") && parent !== window) {{
  const main = document.querySelector("main");
  new ResizeObserver(() => parent.postMessage({{ mapHeight: Math.ceil(main.getBoundingClientRect().height) }}, "*")).observe(main);
}}
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-gen", type=int, default=1)
    ap.add_argument("--max-gen", type=int, default=7)
    args = ap.parse_args()

    placed, unplaced = load(args.min_gen, args.max_gen)
    no_place = sum(p["reason"] == "no birthplace recorded" for p in unplaced)
    abroad = [p["place"] for p in unplaced if p["reason"] == "abroad"]
    other = sum(p["reason"] == "not in places.py" for p in unplaced)
    parts = ([f"{no_place} án skráðs fæðingarstaðar"] if no_place else []) + \
            ([f"{len(abroad)} fædd erlendis ({', '.join(sorted(set(abroad)))})"] if abroad else []) + \
            ([f"{other} án hnita í places.py"] if other else [])
    unplaced_text = html.escape("Ekki á korti: " + ", ".join(parts) + ".") if parts else ""
    extra = load_extra()
    gens = sorted({p["gen"] for p in placed + unplaced})
    OUT.write_text(PAGE.format(
        min_gen=args.min_gen, max_gen=args.max_gen,
        oldest={1: "parents", 2: "grandparents", 3: "great-grandparents"}.get(
            args.max_gen, f"{args.max_gen - 2}× great-grandparents"),
        incomplete=incomplete_generations(args.min_gen, args.max_gen),
        n_placed=len(placed), n_total=len(placed) + len(unplaced),
        n_places=len({(p['lat'], p['lon']) for p in placed}),
        unplaced_text=unplaced_text,
        people_json=json.dumps(placed, ensure_ascii=False).replace("</", "<\\/"),
        extra_text=html.escape("".join(f" Also shown: {p['name']}, {p['note']} (generation {p['gen']})." for p in extra if p["gen"] > args.max_gen)),
        extra_json=json.dumps(extra, ensure_ascii=False).replace("</", "<\\/"),
        totals_json=json.dumps(Counter(p["gen"] for p in placed + unplaced)),
        gens_json=json.dumps(gens),
        iceland_json=ICELAND.read_text(encoding="utf-8"),
    ), encoding="utf-8")

    missing = Counter(p["place"] for p in unplaced if p["reason"] == "not in places.py")
    print(f"Placed {len(placed)}, not placed {len(unplaced)} → {OUT}")
    for place, n in missing.most_common():
        print(f"  missing coordinates: {place!r} ({n})")


if __name__ == "__main__":
    main()
