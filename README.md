# Rajinikanth Career Tribute Dataset (v5)

A **living** career-tribute dataset for Rajinikanth (debut: *Apoorva Raagangal*, 1975), with a research paper, a searchable dashboard and relational CSV tables. He is an active artist, so this is a record to grow, not a memorial. Data status: **14 December 2026**.

## What is in this repository

| Path | What it is |
|---|---|
| `Rajinikanth_Career_Tribute_v5.xlsx` | Full workbook: all tables plus a Summary sheet whose counts are live formulas |
| `Rajinikanth_Research_Paper.pdf` | 8-page paper with tricolour charts and diagrams |
| `dashboard/index.html` | Single-file dashboard. Open in any browser; no server needed |
| `data/*.csv` | The relational tables (below), UTF-8, for pandas / R / SQL |
| `figures/` | PNG charts and diagrams used in the paper |
| `scripts/` | Python scripts that rebuilt everything from the v4 workbook (edit the absolute paths at the top before re-running) |

## Headline numbers

- **186** source-listed credits (v4) reconciled into **180** distinct productions (six alternate-language versions merged; one narration credit excluded from acting counts)
- **202** character records; **75** (37%) have an established occupation
- **62** productions have director / music / cast enrichment; **118** are listing-only
- **308** film-person links across **180** people

## Tables (`data/`)

| File | One row per | Key columns |
|---|---|---|
| `films.csv` | production | `film_id`, `year`, `title`, `language_versions`, `director`, `music_director`, `genre`, `rajini_alignment`, `phase`, `enrichment_confidence`, `verification_status`, `sibling_film_id`, `source_credit_ids` |
| `characters.csv` | character played (dual/triple roles get separate rows) | `character_id`, `film_id`, `character_name`, `occupation`, `occupation_category`, `alignment`, `occupation_confidence` |
| `cast_crew.csv` | person on a film | `film_id`, `person`, `role` (Director / Music director / Co-star / cast), `confidence` |
| `people.csv` | person (aggregate) | `person`, `films`, `roles`, `first_year`, `last_year` |
| `source_credits.csv` | original v4 credit | `credit_id`, `film_id`, `merged_into_production` (keeps the v4 count reproducible) |
| `awards.csv`, `career_milestones.csv`, `box_office.csv`, `projects.csv` | event / claim | each carries `source_id` and `verification_status` |
| `sources.csv` | source | `source_id` (S0-S10), `url`, `scope_and_caveats` |
| `data_quality.csv` | known issue | `issue_id`, `status` (open / resolved) |
| `todo_enrichment.csv` | film still needing research | the 118 listing-only films, with where to look first |

`film_id` links `films` to `characters`, `cast_crew` and `source_credits`; `source_id` links claims to `sources`.

### Quick start

```python
import pandas as pd
films = pd.read_csv("data/films.csv"); chars = pd.read_csv("data/characters.csv")
# every police role
print(chars[chars.occupation_category == "Police / Law"][["year", "film_title", "character_name"]])
# films with a given co-star
cast = pd.read_csv("data/cast_crew.csv"); print(cast[cast.person == "Nayanthara"].film_title.tolist())
```

## Read this before you quote anything

The dataset separates *what was checked* from *what was recalled*:

- `verification_status = web_verified_2026`: checked against 2026 news coverage (Jailer 2 release and gross, Dharman, KH x RK). Box-office figures are trade estimates, not audited.
- `enriched_from_recall_needs_citation` / `enriched_low_confidence`: directors, music directors, co-stars and occupations that were **recalled, not cited row by row**. Entries marked `medium` carry a lower-confidence flag. Treat these as leads to verify.
- `listing_only`: only the v4 source listing exists. Occupation reads **Not established** and other fields are blank. Nothing is guessed.
- `awards.csv` is recalled and needs checking against official lists. `box_office.csv` deliberately holds one row (Jailer 2); other grosses vary too much between sources to state uncited.

Open issues, including one unresolved possible alternate version (*Andamaina Anubhavam*, 1979), are in `data_quality.csv`.

## How to contribute

1. Pick films from `todo_enrichment.csv`. Check RajiniFans (S3), IMDb (S4) and Cinegraph (S2) first.
2. Fill the fields in `films.csv`, `characters.csv` and `cast_crew.csv`; add the `source_id` and set the status to a verified value.
3. Add any new source to `sources.csv`. Log disagreements in `data_quality.csv` rather than overwriting.
4. For a new release, add the film, its characters and a `projects.csv` row; re-run `scripts/` to refresh the workbook, paper and dashboard.

## Current status (as of 14 Dec 2026)

*Jailer 2* released 15 Oct 2026 (Nelson Dilipkumar; Anirudh Ravichander); trade reports put its worldwide gross above ₹800 crore. *Dharman* (Ashwath Marimuthu; Raaj Kamal Films International) is in production with a reported April 2027 target. *KH x RK* with Kamal Haasan (Nelson Dilipkumar) is reported for Pongal 2028. See `projects.csv` for sources and check dates.

## Licence and attribution

Facts about films and credits are compiled from the sources listed in `sources.csv`; cite those sources, not this repository, for any contested claim. Choose a licence for your own additions (CC BY 4.0 suits the data and MIT the scripts). This is an independent fan and research project, not affiliated with Rajinikanth or any studio.
