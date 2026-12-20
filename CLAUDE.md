# Scout

## Quick Context

- Data pipeline: Python 3.12+, SQLite
- Frontend: Next.js 16, Tailwind CSS, Recharts
- Hosting: Vercel (static export from `web/` directory)
- Domain: scout.trainerlab.io

## Key Files

- `config.py` - Rotation sets, tier thresholds, placement weights
- `db.py` - SQLite schema (cards, tournaments, placements, decklist_cards, cl_*, meta_snapshots, archetype_stats)
- `analysis/archetype.py` - Sprite-filename archetype derivation (`normalize_archetype`, `build_sprite_key`); content-based fallback lives in `analysis/archetype_classifier.py` (`ARCHETYPE_ANCHOR_CARDS` in `config.py`)
- `analysis/meta.py` - Meta snapshot computation, tier assignment
- `analysis/buylist.py` - Priority-scored buy list for S/A/B archetypes
- `reports/json_export.py` - All JSON exports (meta, buylist, trends, archetypes, champions league, images)
- `web/app/lib/types.ts` - TypeScript types matching Python export shapes
- `web/app/lib/data.ts` - Static JSON loaders (fs.readFileSync at build time)

## Tooling

### Python

- **uv** for env + dependency management (Python 3.12, pinned in `.python-version`)
  - `uv sync` installs runtime + the `dev` dependency group (PEP 735; `dev` includes `test`)
  - `uv run pytest tests/ -v` to test; `uv run scout <cmd>` (or `uv run python cli.py ...`) to run the CLI
  - `uv lock` after editing `pyproject.toml`; commit `uv.lock`
  - Deps live in `pyproject.toml` (`[project].dependencies` + `[dependency-groups]`); the Harness pipelines run `uv sync --locked`, so `uv.lock` must be committed
- **pytest** for testing, **ruff** for lint + format (`uv run ruff check . && uv run ruff format .`)
- SQLite with WAL journaling, row_factory = sqlite3.Row

### TypeScript (web/)

- **npm** as package manager
- **vitest** for testing (`npm test`)
- **eslint** via next lint
- Path alias: `@/` maps to `web/app/`

### Pipelines (Harness)

- Source of truth is `.harness/` (v0 YAML), applied with the Harness CLI profile `harness3` (`harness update pipeline <id> --profile=harness3 -f <file>`); `tests/test_harness_pipelines.py` pins the shape
- `scout_scrape` (`.harness/pipelines/scrape.yaml`): daily 06:00 UTC on Harness Cloud, trigger `scout_scrape_daily`. Bootstraps from the GitHub Release, scrapes active JP formats, exports, validates, publishes, commits `web/data-manifest.json` as `harness-scrape[bot]`
- `scout_verify` (`.harness/pipelines/verify.yaml`): on push to main, runs ruff, pytest, tsc, eslint, vitest (no Playwright, credit budget)
- `scout_monitor` (`.harness/pipelines/monitor.yaml`): `scripts/check_freshness.py` (manifest under 72 h old) plus `scripts/smoke_test.py` (live pages from `/data/formats.json`, live data at least as new as the manifest release). Runs at 03:00 and 15:00 UTC, and 3 min after every `web/data-manifest.json` push to main. A failed run is the alert
- Harness replaced all GitHub Actions workflows (disabled 2026-12-20) and the GCP Cloud Build triggers and Cloud Scheduler job in `trainerlab-prod` (deleted 2026-12-20)
- Account `t3hF1WDtSxaMeIJE_EAy-w` (CLI profile `harness3`), org `default`, project `default_project`; Free plan, 2000 credits/month. Linux bills per minute by size: xsmall 1, small 2, medium 4 (the default). Both scout pipelines pin `size: xsmall`
- GitHub access uses one GitHub App, `Harness-GitHub-dtsong` (App ID 5933354, installation 186048909 on `dtsong`, selected repos). The account connector `account.github_app` clones the repo (`repoName: tcg-scout`) and also serves trainerlab, vgc-hub and the candidate labs. `scripts/github_app_token.sh` mints a 1 h token (contents:write, this repo only) from the account file secret `github_app_key` for the release upload and the manifest push. The key must be PKCS#8: convert a GitHub download with `openssl pkcs8 -topk8 -nocrypt`. A new repo needs adding to the App installation on GitHub first
- Migrated from account `jKE_O7LaTmaV8BCJt1ic7w` (profile `candidate-labs`) on 2026-12-20. The old `scout_*` pipelines and the repo webhook to that account are deleted; specs and plans dated before 2026-12-20 still name the old account, connector and secret
- Harness Cloud expires a stage at 30 minutes, whatever the YAML timeout says. The scrape step timeout is 24m to leave room for setup, validate, publish and the cache save. Run 74 (2026-11-25) expired on this cap.
- Exports run inside `db.snapshot_open_views`, which copies the dedup views into TEMP tables. Without it, the card export took about 6 s per card.
- State between runs: stage-level Cache Intelligence (key `scout-state`) plus the release; run with `restore_from_release: "true"` to rebuild from the release

### Node.js / NVM

When running `node`, `npm`, `npx`, or any Node.js tools:
```bash
source ~/.nvm/nvm.sh && nvm use default --silent && <command>
```

## Databases

- One SQLite DB per format slug in `config.FORMATS` (`data/<slug>.db`); status derives from `dataset_end` via `is_format_frozen`
- **Active (2026-27 season):** `hadou-seeker.db` (JP, M7 Hadou Seeker legal 2026-12-11 to 2027-06-03; `DEFAULT_FORMAT`), `tpci-standard-2027.db` (TPCi 2026-27 season, regulation H-I-J; end date is a placeholder until the 2027 rotation is announced)
- **JP rotation:** upcoming JP products live in `config.JP_SET_RELEASES`; `tests/test_release_schedule.py` pins JP format windows to them, and `scout release-check` (first command of the scrape step) fails the run once a format-starting set is legal with no format
- **Frozen:** `storm-emeralda.db` (JP, ended 2026-12-10), `nihil-zero.db`, `ninja-spinner.db`, `abyss-eye.db` (JP, ended 2026-08-13), `tpci-standard.db` (2025-26 season incl. Worlds 2026), `tpci-standard-2025.db`, `tpci-standard-2024.db`, plus legacy `scout.db`
- The scrape pipeline derives the active/frozen split from `scout formats-list --status active|frozen`, so rotation only touches `config.FORMATS`; `tests/test_harness_pipelines.py` guards that no slug is hard-coded. Empty active formats (no placements yet) export nothing and appear as `"upcoming"` in `formats.json`.
- JP set legality convention: a JP set is tournament-legal two weeks after release; format boundaries follow that date
- `scraper/pokemon_jp_api.py` must use `curl_cffi` with Chrome impersonation (Cloudflare fingerprints TLS; plain httpx gets 403)
- Tournaments have a `division` column (open/senior/junior); meta analysis filters to open only

## Architecture

### Data Flow

```
Scrapers -> SQLite -> compute_meta_snapshot -> json_export -> GitHub Release tarball -> Vercel prebuild -> Next.js SSG
```

`scripts/publish_data_release.py` (run by `scout_scrape`) uploads exported JSON as `data-<ts>.tar.gz` and the SQLite DBs as `dbs.tar.gz` to the GitHub Release tagged `data` (prerelease, last 8 tarballs kept), then commits `web/data-manifest.json`.
Vercel prebuild downloads the URL in `web/data-manifest.json` and verifies its sha256.
All frontend data is static JSON read at build time via `fs.readFileSync`. No runtime API calls.

For local development, run `uv run scout --format <format> export-web` to generate data on disk.

### Archetype Detection

- Primary (`normalize_archetype`): derive the name directly from Limitless sprite-URL
  filenames, no lookup table. Single sprite -> titled stem ("Dragapult"); multiple ->
  alphabetical, " / "-joined ("Dragapult / Dusknoir"). This is host- and era-agnostic.
- Fallback: HTML text label from the tournament page, then "Unknown".
- Content-based (`classify_from_decklist` -> `archetype_classifier.classify_decklist`):
  classifies from decklist contents via `ARCHETYPE_ANCHOR_CARDS` (config) for JP City
  League / CL placements that have no sprite icons (`JP_CARD_NAME_MAP` maps JP names).
- Sprite key (`build_sprite_key`): sorted, lowercased, hyphenated filename stems
  (e.g., "charizard-pidgeot").

### Weighted Scoring

Placements weighted by finish position (config `PLACEMENT_WEIGHTS`):
- 1st: 3.0x, 2nd: 2.5x, 3rd-4th: 2.0x, 5th-8th: 1.5x, 9th-16th: 1.2x, 17th+: 1.0x
- CL results not included in archetype scoring (cl_placements lack archetype classification)

## Testing

- All feature work should include tests
- Python: pytest with in-memory SQLite fixtures (see `tests/conftest.py`)
- Frontend: vitest with mocked fs for data loaders
- Run both before pushing: `uv run pytest tests/ -v && cd web && npm test`

## Git Workflow

- Direct pushes to main during active development
- Vercel auto-deploys from main (root directory: `web/`)

## Session Guidelines

This project is the highest-friction project in the workspace (135 friction events, 7 cost-sink sessions). To avoid context decay:
- **Split by layer:** Separate sessions for Python pipeline work vs Next.js frontend work. Do not mix both in one session.
- **Session cap:** If a session exceeds 100 tool calls, wrap up current work and suggest starting a new session.
- **Key files first:** Read `config.py`, `db.py`, and `web/app/lib/types.ts` early, these are re-read most often.

## Conventions

- Avoid emdashes in UI text
- Keep Python exports and TypeScript types in sync
- New optional fields in types (for backward compatibility with existing JSON)
- Archetype slugs: lowercase, `[^a-z0-9]+` replaced with hyphens (`_slugify`)
- All 269 archetypes get detail pages (no minimum deck count filter)
