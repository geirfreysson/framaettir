---
name: crawl-ancestors
description: Collect a person's ancestors (names, birth dates, birthplaces, generation) from Íslendingabók into forfedur.csv. Use when the user wants to run, resume, extend or restart the ancestor crawl, log in to Íslendingabók again, or check crawl progress.
---

# Crawl ancestors from Íslendingabók

Project: `/Users/geirfreysson/Code/framaettir`. Always run Python through `uv`.

## Files

- `login_and_record.py`: opens a visible Chromium window for the user to log in. Saves the session to `auth.json`, then closes by itself.
- `crawl.py`: fetches `/individual?indId=<id>` pages breadth-first from a root person, following the Faðir/Móðir links.
- `ancestors.json`: resume state, holding every person fetched so far.
- `forfedur.csv`: the output. It is rebuilt from `ancestors.json` at start, a row is appended per person as fetched, and it is rewritten sorted at the end.
- `crawl.log`: crawl progress output.

`auth.json`, `ancestors.json`, `chrome-profile/` and `*.har` are in `.gitignore`. `auth.json` holds the login cookie: never commit or share it.

## Steps

1. **Log in.** Do this the first time, or when the crawl prints "Not logged in any more":
   ```
   uv run python login_and_record.py
   ```
   Run it in the background. The user logs in in the window, which then closes by itself. The site uses a session cookie, which dies when the browser closes, so the script saves `auth.json` as soon as the login succeeds. The persistent-profile approach did not work for this reason.

2. **Crawl.** Run in the background and append the output to the log:
   ```
   uv run python crawl.py >> crawl.log 2>&1
   ```
   Options:
   - `--root <indId>`: the person to start from. The default is 240585, the user's own record.
   - `--max-gen N`: stop N generations back.
   - `--delay S`: seconds between requests. The default is 1. Requests run one at a time. Never lower the delay or run fetches in parallel: the user does not want to strain the server.

3. **Check progress:** `tail crawl.log` or `wc -l forfedur.csv`.

4. **Stop:** `pkill -INT -f "python crawl.py"`. This saves progress and writes the sorted CSV. Rerunning `crawl.py` resumes, and people already fetched are never fetched again.

5. **Start fresh,** for example after changing the parser: delete `ancestors.json`, then crawl again.

## CSV columns

`generations_back` (0 = self, 1 = parent, …), `relationship` (e.g. "4x great-grandmother"), `name`, `birth_date`, `birthplace`, `birth_text` (the raw text from the site), `death_text`, `line` (path from the root, F = father, M = mother, e.g. `MFM`), `indId`, `father_id`, `mother_id`.

An ancestor reached through several lines is listed once, at the nearest generation. When the site gives only a year, e.g. "Fædd 1777", the birthplace is blank.

## Parsing notes, if the site changes

- Name and birth come from the attributes `data-person-name` and `data-person-dob` (e.g. `Fædd 19. mars 1951 í Reykjavík`). `data-person-dod` holds the death text. HTML tags such as `<i>` are stripped from names.
- The birthplace is the text after the first ` í `, ` á ` or ` að `.
- Each parent's ID is the first `data-indID` after the `<h1 class='cmp-card__title'>Faðir</h1>` heading (or `Móðir`). The raw HTML uses single quotes and `data-indID` in mixed case, so match both quote types and ignore case.
- A redirect to `/login`, or a page without `data-person-name`, means the session has expired: log in again (step 1).
- A redirect to `/front` while logged in means the site has stopped serving person pages: stop the crawl, and do not work around it.
