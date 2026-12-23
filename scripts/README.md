# Scripts

What can be re-run from this repository alone, and what needs files you download yourself.

## Runs from the repository alone
| Script | What it does | Command (from the repo root) |
|---|---|---|
| `validate.py` | 13 checks of the data tables against the Commission's published totals | `python3 scripts/validate.py` |
| `build_language_estimates.py` | Rebuilds the mother-tongue estimates (seats and Lok Sabha seats) from the tidy census table, the SEDAC village map and the outlines in `data/geo/` | `python3 scripts/build_language_estimates.py out/` |
| `build_2011_estimates.py` | 2011 religion and mother-tongue mix laid over the 2001 ground, seats and Lok Sabha seats, with change since 2001 | `python3 scripts/build_2011_estimates.py` |
| `build_indicators.py` | Shape (compactness) and district-level concentration indicators for the 2023 seats | `python3 scripts/build_indicators.py` |
| `test_language_bands.py` | The tehsil spread test behind the language error bands | see the file header |
| `build_units_json.py` | Builds `site/units.json` (the Commission's Paper 6 list per seat) from `data/commission_paper6_units_2001.csv` | `python3 scripts/build_units_json.py` |
| `build_citizen_data.py` | Builds `site/citizen_data.json` for the map view (needs the unsimplified 2023 outline file, see the header) | see the file header |

The repository ships simplified outlines, so a rebuild can differ from the published estimates by a few tenths of a point per seat (largest seat difference when tested: 0.5 points).

## Needs the original downloads
| Script | Input you need |
|---|---|
| `parse_lang.py FOLDER [OUT.csv]` | The four Census C-16 files from censusindia.gov.in (names in the file header). Reproduces `data/source_data/census_C16_..._tidy.csv` byte for byte. |
| `parse_rel.py FOLDER` | The Census C-01 religion files for 2001 and 2011 (names in the file). |
| `p5.py`, `p6.py`, `p7.py` | Text extracted from the Commission's Papers 5, 6 and 7 (PDFs are in `data/source_data/`). Run inside a folder holding `p.txt` (the extracted text) and `paper5_ac_2001.csv`; the line ranges inside match the Commission files we used. |
| `build_data.py`, `build_pc.py`, `pipe.py`, `pipe_old.py` | Reference copies of the religion and explorer build. Folders are under `ADE_WORK` (default `./work`); you still need the raw downloads (SEDAC villages, DataMeet outlines, the 2023 outline). `pipe.py` and `pipe_old.py` are the religion version of what `build_language_estimates.py` now does cleanly. |

Libraries: pandas, shapely (2.x), pyshp, pyproj, openpyxl, xlrd.
