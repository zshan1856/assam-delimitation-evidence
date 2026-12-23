# Assam delimitation evidence explorer (pilot)

An open, non-commercial pilot that sets Assam's 2023 constituencies beside the 2001 census, so that journalists,
researchers and citizens can check how even the seats are, whether the Election Commission followed its own
stated rules, and who lives where. It shows **indicators and evidence. It does not give a verdict**: there is no
"gerrymandered" score, and a pattern is not proof of intent.

**Status: pilot, Assam only.** Not yet reviewed by outside experts. Please try to break it and open an issue.

## What is in this repository
| Folder | Contents |
|---|---|
| `data/` | Start with `DATA_DICTIONARY.md`. Per-seat, per-district and per-Lok Sabha tables (CSV), the extracted Commission papers, and comparison tables. Read `DATA_LICENSE.md`. |
| `docs/METHODS.md` | How each number is made, the error tests, and what the rule checks found. |
| `docs/GUIDE.md` | How to read the explorer page. |
| `docs/FINDINGS.md` | The main results in one short note, with limits and questions for reviewers. |
| `scripts/` | The scripts that produced the tables. They were written in a scratch workspace, so file paths are hard-coded and need editing before they run. Cleanup is on the to-do list. |
| `data/source_data/` | The original inputs, so nothing has to be fetched elsewhere: the Commission's Assam papers (PDF), Assam pages of the 1976 order (PDF), the Census C-01 religion tables (tidy CSV), and the SEDAC 2001 village shapefile (zip). Terms in `SOURCES.md`. |
| `data/geo/` | Simplified map outlines for the 2023 seats and the pre-2023 seats, with sources, licences and changes in `data/geo/ATTRIBUTION.md`. |
| `site/` | The detailed explorer (`index.html`, data `seats.json`) and the simple citizen map view (`citizen.html`, data `citizen_data.json` and `units.json`, texts in `i18n.js` in English, Assamese, Bengali and Hindi, see `docs/TRANSLATIONS.md`). Open from a local web server (see below). |
| `SOURCES.md` | Every source, with who made it, its terms and what we did with it. |

## Quick start for researchers and journalists
- **One file:** `data/assam_delimitation_evidence_v0.1.0.xlsx` (seats, districts, Lok Sabha seats, comparisons, sources).
- **For GIS:** `data/assam_seats_2023.geojson` (2023 outlines with every column joined).
- **For code:** the CSVs in `data/`, described column by column in `data/DATA_DICTIONARY.md`.
- **Check our numbers yourself:** `python3 scripts/validate.py` (standard library only) re-checks every total against the Commission's printed figures.

## Four kinds of figure
- **counted**: printed in the Commission's papers from Census 2001.
- **as printed**: figures the Commission calculated (Paper-7), checked by us.
- **calculated**: our arithmetic on counted figures.
- **estimate**: religion and mother-tongue shares. The census publishes religion for blocks and towns, not seats, so each village polygon takes its block's rural mix and people are split across seats by map overlap. Seat-level error is about 2 points typically and up to about 9 for 9 in 10 seats (tested on SC and ST shares, where true figures exist). Wider for hill seats and Guwahati. Columns beginning `EST_` are estimates. Mother tongue (language spoken in childhood) is a partial proxy for community and is not ethnicity.

## Headline findings so far (all 2001 base, see METHODS for limits)
- The Commission's stated rules (district seats from density-band averages, reservation by highest share, villages and wards never split) check out against its own printed figures in all but one borderline rounding case (Kamrup Metropolitan).
- 98 of 126 seats are within 10% of their district's average; 28 are beyond. The Commission gave no reason per seat.
- Under a single state average, 4 seats would sit in different districts. The four districts that lose a seat under the band rule are estimated about 54% Muslim, the three gaining districts that could be measured about 15%. The Commission's rule never mentions religion; this is a pattern to examine.
- Lok Sabha: Dhubri is 45.5% above the state average, Diphu 47.4% below.

## Running the explorer page
From the repository folder: `python3 -m http.server` then open `http://localhost:8000/site/` (detailed explorer) or `http://localhost:8000/site/citizen.html` (map view: zoom, search, colour layers, pre-2023 outlines). (Opening the file directly does not work, because browsers block it from reading `seats.json`.)

Once GitHub Pages is switched on for this repository (Settings, Pages, deploy from branch `main`, folder `/ (root)`), the same pages are public at `https://zshan1856.github.io/assam-delimitation-evidence/` (landing page `index.html`, citizen map `site/citizen.html`).
The page draws the 2023 seat outlines from `data/geo/`, simplified. Outline sources and licences are in `data/geo/ATTRIBUTION.md`.
One outline source (saisantoshv3 on GitHub) states no licence; we credit it and will remove it on request.

## Credits
Full list of sources and people credited: [`CREDITS.md`](CREDITS.md). Terms for each source: [`SOURCES.md`](SOURCES.md). To cite: see `CITATION.cff`.
Main sources: Election Commission of India (delimitation papers), Census of India (ORGI), NASA SEDAC / CIESIN and Meiyappan et al. (village shapes), DataMeet (pre-2023 outlines), saisantoshv3 on GitHub (2023 outlines).

## Principles
- Strictly non-commercial, public source. Code: PolyForm Noncommercial 1.0.0 (`LICENSE`). Our data tables: CC BY-NC-SA 4.0 (`DATA_LICENSE.md`). Not for commercial use of any kind; see the terms.
- Every dataset credits the organisations and people behind it. Credit is not permission: where a source states no
  licence we say so, credit the owner, and remove on request.
- Area totals only, never individuals. No inferring caste or religion from names.
- Same tests whichever party benefits.

## Known limits
2001 census base (as the Commission used). OBC and other castes are not counted by the census. Old (pre-2023) seat
outlines are loose, so old-versus-new comparison is at Lok Sabha level only. Hill seats and Guwahati wards have weak or
no village-level coverage. No election results yet. Single state.

## Contributing
Issues and corrections welcome, especially from people who know Assam. If you maintain a source we use and want
different credit wording or removal, open an issue.
