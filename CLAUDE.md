# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small set of Playwright scripts that crawl a person's ancestors from Íslendingabók (islendingabok.is, the Icelandic genealogy database, which requires login) and write them to a CSV. There is no package structure, no tests and no linter. Python ≥ 3.13; the only dependency is `playwright`.

Note: this directory is not its own git repository. `git` resolves to an unrelated repo at `~/Code`, so don't commit from here unless asked.

## Commands

Always run through uv:

```bash
uv sync                                   # install deps
uv run playwright install chromium        # first time only
uv run python login_and_record.py         # opens a visible browser; user logs in by hand → writes auth.json + capture/*.html
uv run python crawl.py                    # crawl from default root indId 240585
uv run python crawl.py --root <indId> --max-gen 5 --delay 1.0
uv run python build_map.py --max-gen 10   # birthplace heatmap → index.html (GitHub Pages); coords: places.py, outline: iceland.geojson; offline
uv run python fetch_samples.py            # re-fetch sample pages into capture/ (uses chrome-profile/, not auth.json)
```

## How it fits together

- **Auth**: `login_and_record.py` waits for a manual login, then saves the Playwright storage state (session cookies) to `auth.json`. `crawl.py` makes plain HTTP requests (`p.request.new_context(storage_state=auth.json)`), not a browser. When the session expires, the crawler sees a redirect to `/login` (or a page without `data-person-name`), stops, and says to log in again.
- **Crawl** (`crawl.py`): breadth-first from the root over `/individual?indId=<id>`. Each page is parsed with regex, not a DOM parser:
  - name / birth / death come from `data-person-name`, `data-person-dob`, `data-person-dod` attributes;
  - parents come from the `data-indid` that follows a `cmp-card__title` `<h1>` labelled `Faðir` (father) or `Móðir` (mother);
  - `BIRTH_RE` splits Icelandic birth text ("Fæddur 8. mars 1978 í Reykjavík") into date and place.
  If the site's markup changes, compare against the saved pages in `capture/` and update these regexes.
- **Resume**: every fetched person is written to `ancestors.json` (keyed by indId) right away. On a rerun the BFS starts again from the root but reuses cached records, so it only makes requests for people it has not fetched yet. Ctrl-C is safe.
- **Lineage encoding**: `line` is a string of `F`/`M` steps from the root (e.g. `FMF` = father's mother's father); `generation` = `len(line)`. `relationship()` turns this into English labels ("3x great-grandmother").
- **Output**: `forfedur.csv` (UTF-8 with BOM so Excel opens it correctly) is rewritten in full and sorted at start and end, with rows appended during the crawl. Columns are in `HEADER` in `crawl.py`.

## Data and secrets

`auth.json`, `chrome-profile/` and `ancestors.json` are gitignored: they hold a live session and personal genealogy data. Don't print or share them. `capture/` contains raw logged-in HTML for inspecting the page structure.

## Known quirk

Some names keep HTML entities that were escaped twice (e.g. `&bdquo;ríki&ldquo;`), because `attr()` calls `html.unescape` only once.
