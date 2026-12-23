"""Crawl all ancestors from Íslendingabók and write them to a CSV.

Starts at a person, reads their page, follows the Faðir/Móðir links
generation by generation (breadth-first). Uses the session in auth.json
(created by login_and_record.py).

Progress is saved to ancestors.json after each person, so a rerun resumes.

Usage:
    uv run python crawl.py [--root 240585] [--max-gen N] [--delay 1.0]
"""
import argparse
import csv
import html
import json
import re
import sys
import time
from collections import deque
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
BASE = "https://islendingabok.is"
STATE = ROOT / "ancestors.json"
CSV_OUT = ROOT / "forfedur.csv"

BIRTH_RE = re.compile(r"^(?:Fædd|Fæddur|Fætt|Fæddist)\s+(.*?)(?:\s+(?:í|á|að)\s+(.+))?$")


def attr(page_html: str, name: str) -> str:
    m = re.search(rf'{name}="([^"]*)"', page_html)
    if not m:
        return ""
    # Values are sometimes double-escaped (e.g. &amp;bdquo;), so unescape twice.
    return re.sub(r"<[^>]+>", "", html.unescape(html.unescape(m.group(1)))).strip()


def parent_id(page_html: str, label: str) -> str | None:
    # <h1 class="cmp-card__title...">Faðir</h1> ... data-indid="123"
    m = re.search(rf'cmp-card__title2?[\'"]>\s*{label}\s*</h1>.*?data-indid=[\'"](\d+)', page_html, re.S | re.I)
    return m.group(1) if m else None


def parse(page_html: str) -> dict:
    dob = attr(page_html, "data-person-dob")
    date, place = "", ""
    m = BIRTH_RE.match(dob)
    if m:
        date, place = m.group(1) or "", m.group(2) or ""
    return {
        "name": attr(page_html, "data-person-name"),
        "birth_raw": dob,
        "birth_date": date,
        "birth_place": place,
        "death_raw": attr(page_html, "data-person-dod"),
        "father": parent_id(page_html, "Faðir"),
        "mother": parent_id(page_html, "Móðir"),
    }


HEADER = ["generations_back", "relationship", "name", "birth_date", "birthplace", "birth_text",
          "death_text", "line", "indId", "father_id", "mother_id"]


def relationship(gen: int, line: str) -> str:
    if gen == 0:
        return "self"
    role = "father" if line[-1] == "F" else "mother"
    if gen == 1:
        return role
    if gen == 2:
        return f"grand{role}"
    if gen == 3:
        return f"great-grand{role}"
    return f"{gen - 2}x great-grand{role}"


def csv_row(r: dict) -> list:
    return [r["generation"], relationship(r["generation"], r["line"]), r["name"], r["birth_date"],
            r["birth_place"], r["birth_raw"], r["death_raw"], r["line"], r["id"],
            r["father"] or "", r["mother"] or ""]


def write_csv(people: dict) -> None:
    """Rewrite the whole CSV, sorted by generation then line."""
    rows = sorted(people.values(), key=lambda r: (r["generation"], r["line"]))
    with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(csv_row(r) for r in rows)


def append_csv(rec: dict) -> None:
    with open(CSV_OUT, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(csv_row(rec))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="240585")
    ap.add_argument("--max-gen", type=int, default=None, help="stop after this many generations back")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests")
    args = ap.parse_args()

    people: dict = json.loads(STATE.read_text()) if STATE.exists() else {}
    # Start the CSV from what's already been fetched; new people are appended as they come.
    write_csv(people)

    # Rebuild the queue: root plus parents of everyone already fetched.
    queue = deque([(args.root, 0, "")])
    seen = set()

    with sync_playwright() as p:
        req = p.request.new_context(base_url=BASE, storage_state=str(ROOT / "auth.json"))
        try:
            while queue:
                pid, gen, line = queue.popleft()
                if pid in seen:
                    continue
                seen.add(pid)
                if args.max_gen is not None and gen > args.max_gen:
                    continue

                if pid not in people:
                    resp = req.get(f"/individual?indId={pid}")
                    if "/login" in resp.url or 'data-person-name' not in (body := resp.text()):
                        print(f"\nNot logged in any more (at {pid}). Run login_and_record.py again, then rerun.")
                        break
                    rec = parse(body)
                    rec.update(id=pid, generation=gen, line=line)
                    people[pid] = rec
                    STATE.write_text(json.dumps(people, ensure_ascii=False, indent=1))
                    append_csv(rec)
                    print(f"[{len(people)}] gen {gen} {rec['name']} — {rec['birth_place'] or '?'}  (queue {len(queue)})")
                    time.sleep(args.delay)

                rec = people[pid]
                for parent, letter in ((rec["father"], "F"), (rec["mother"], "M")):
                    if parent and parent not in seen:
                        queue.append((parent, gen + 1, line + letter))
        except KeyboardInterrupt:
            print("\nStopped; progress saved. Rerun to resume.")
        finally:
            req.dispose()

    write_csv(people)
    print(f"\nWrote {len(people)} people to {CSV_OUT}")


if __name__ == "__main__":
    sys.exit(main())
