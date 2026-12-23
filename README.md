# The Briefing Room

<!-- coolcode:guide -->
Save briefing references across searches, then select an institution to draft a request containing its saved notes. Follow the ATIP Explorer link to look for an earlier release; the briefing register provides titles and metadata rather than the documents themselves.
<!-- /coolcode:guide -->

Search the Government of Canada's published briefing note titles and numbers. Filter by institution, date received, or action, and use a selected note to prepare a focused access-to-information request.

[Open the app](https://coolcode.ca/briefings/) · [ATIP Explorer](https://coolcode.ca/atip/) · [Official briefing register](https://search.open.canada.ca/briefingt/)

## Search and request records

- Search English and French titles, reference numbers, originating sectors, institutions, and published comments. Quotes keep a phrase together, a leading minus excludes a term, and the last unquoted word matches as you type.
- Open a result for the original government listing, a direct link to search its reference in ATIP Explorer, and a broader topic search. A match in ATIP Explorer can point to an earlier release. For example, Finance briefing `2023FIN020068` appears in completed ATI request `A-2023-00739`.
- The editable draft includes the institution, note reference, title, reported date, and a link to the official metadata. Copy it into the federal ATIP portal when ready.
- This register contains titles and published metadata. It does not contain the briefing note documents. Titles may be redacted, and some briefings are outside the published listing.
- The build keeps records with missing fields and flags received dates before 2019 or after the current day for verification.

## Data and reuse

The Treasury Board of Canada Secretariat publishes the [Briefing Note Titles and Numbers dataset](https://open.canada.ca/data/en/dataset/ee9bd7e8-90a5-45db-9287-85c8cf3589b6), including a [bilingual bulk CSV](https://open.canada.ca/data/dataset/ee9bd7e8-90a5-45db-9287-85c8cf3589b6/resource/299a2e26-5103-4a49-ac3a-53db9fcc06c7/download/briefingt.csv) and [data schema](https://open.canada.ca/data/recombinant-published-schema/briefingt.json). Updating the local snapshot does not change the upstream publication schedule.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada). CoolCode is an independent presentation of the government information.

## Build and deploy

```sh
python3 scripts/build.py
python3 -m http.server 8080 --directory dist
```

Python 3.9+ standard library is sufficient. To build offline, download the official bulk CSV and run `python3 scripts/build.py --csv /path/to/briefingt.csv`. The optional offline mode cannot determine the publisher's update date.

The builder checks the CSV columns, preserves both official languages, and makes compressed search files grouped by year. The generated `dist/data/manifest.json` carries the source URL, publisher's update date when available, build timestamp, coverage, record counts and CSV SHA-256. The preview server is for local development. On GitHub Pages the app runs entirely in a modern browser with JavaScript modules, Web Workers and gzip decompression support.

**GitHub Pages refresh:** the workflow in `.github/workflows/pages.yml` downloads the official CSV and rebuilds the site daily, on app source changes, and when started manually in the Actions tab. Select **GitHub Actions** as the Pages publishing source. The deployed Pages artifact contains `dist/`, including the public compressed data. The workflow does not add the CSV or build outputs to Git. If an upstream download or import fails, the deployment job is skipped and the previous published snapshot remains available.

Pages assets resolve relative to `/briefings/`. The existing account site's CoolCode.ca domain covers the project site. A project-specific custom domain is unnecessary.

Run targeted search checks with `node --test tests/search.test.mjs`.

### Research workspace

Save notes across searches to collect a local list. Select an institution to draft a request containing only its saved notes. The draft is editable before copying. The saved list is kept in browser storage, where available; generated drafts are kept in the open page.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/briefings/actions) with the [published freshness data](https://coolcode.ca/briefings/data/manifest.json).
<!-- /schedule-reliability -->

### Review a page of notes

Use the arrows in a result’s details to read the previous or next title on the
current page. Choose Save note there or in the results list. Open Saved notes
and choose a reference to inspect it again after a different search.
Edited single-note requests stay in this tab until navigation or reload.
Only the public records you save go into browser storage. Batch requests still
use the original register entries. If your selection changes, the open batch
draft stays intact until you choose Create request draft again.

Use the buttons below Filters and sort order to remove individual filters
without clearing your search. The links in a note still open the official
register and ATIP Explorer.

After building, run `python3 tests/browser_smoke.py` with Playwright and Chromium
installed to exercise filtering and draft navigation at phone and desktop widths.
