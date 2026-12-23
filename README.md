# Assam delimitation evidence explorer (pilot)

An open, non-commercial pilot that sets Assam's 2023 constituencies beside the 2001 census, so that journalists,
researchers and citizens can check how even the seats are, whether the Election Commission followed its own
stated rules, and who lives where. It shows **indicators and evidence. It does not give a verdict**: there is no
"gerrymandered" score, and a pattern is not proof of intent.

**Status: pilot, Assam only.** Not yet reviewed by outside experts. Please try to break it and open an issue.

## What is in this repository
| Folder | Contents |
|---|---|
| `data/` | Per-seat, per-district and per-Lok Sabha tables (CSV), the extracted Commission papers, and comparison tables. Read `DATA_LICENSE.md`. |
| `docs/METHODS.md` | How each number is made, the error tests, and what the rule checks found. |
| `docs/GUIDE.md` | How to read the explorer page. |
| `scripts/` | The scripts that produced the tables. They were written in a scratch workspace, so file paths are hard-coded and need editing before they run. Cleanup is on the to-do list. |
| `site/index.html` | The explorer page (one self-contained file). It reads `seats.json`, which holds map outlines and is **not** included. See below. |
| `SOURCES.md` | Every source, with who made it, its terms and what we did with it. |

## Four kinds of figure
- **counted**: printed in the Commission's papers from Census 2001.
- **as printed**: figures the Commission calculated (Paper-7), checked by us.
- **calculated**: our arithmetic on counted figures.
- **estimate**: religion shares. The census publishes religion for blocks and towns, not seats, so each village polygon takes its block's rural mix and people are split across seats by map overlap. Seat-level error is about 2 points typically and up to about 9 for 9 in 10 seats (tested on SC and ST shares, where true figures exist). Wider for hill seats and Guwahati. Columns beginning `EST_` are estimates.

## Headline findings so far (all 2001 base, see METHODS for limits)
- The Commission's stated rules (district seats from density-band averages, reservation by highest share, villages and wards never split) check out against its own printed figures in all but one borderline rounding case (Kamrup Metropolitan).
- 98 of 126 seats are within 10% of their district's average; 28 are beyond. The Commission gave no reason per seat.
- Under a single state average, 4 seats would sit in different districts. The four districts that lose a seat under the band rule are estimated about 54% Muslim, the three gaining districts that could be measured about 15%. The Commission's rule never mentions religion; this is a pattern to examine.
- Lok Sabha: Dhubri is 45.5% above the state average, Diphu 47.4% below.

## Running the explorer page
`site/index.html` needs a `seats.json` next to it. That file includes seat outlines from a GitHub mirror whose licence is
not stated, so we do not redistribute it. To build your own: get Assam seat outlines you are allowed to use, then adapt
`scripts/build_data.py` and `scripts/build_pc.py`. The extracted tables in `data/` carry every figure the page shows.

## Principles
- Non-commercial, open source. Code: MIT (`LICENSE`). Our data tables: CC BY 4.0 (`DATA_LICENSE.md`).
- Every dataset credits the organisations and people behind it. Credit is not permission: where a source states no
  licence we say so, link to it, and do not redistribute it.
- Area totals only, never individuals. No inferring caste or religion from names.
- Same tests whichever party benefits.

## Known limits
2001 census base (as the Commission used). OBC and other castes are not counted by the census. Old (1976) seat
outlines are loose, so old-versus-new comparison is at Lok Sabha level only. Hill seats and Guwahati wards have weak or
no village-level coverage. No election results yet. Single state.

## Contributing
Issues and corrections welcome, especially from people who know Assam. If you maintain a source we use and want
different credit wording or removal, open an issue.
