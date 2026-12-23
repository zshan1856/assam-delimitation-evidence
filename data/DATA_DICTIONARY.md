# Data dictionary (v0.1.0, Assam pilot)

All populations are Census 2001 counts, as used by the Election Commission in its 2023 order. Columns starting `EST_` are
**estimates**, not counts. Percentages are 0-100 unless a column says otherwise. Gaps are fractions (0.10 = 10%).

## assam_seats_2023.csv (one row per assembly seat, 126 rows)
| Column | Meaning | Kind |
|---|---|---|
| seat_no, seat_name | Seat number and name in the 2023 order | counted |
| reserved | `SC`, `ST` or blank | counted |
| district | District in the 2023 order (31 districts) | counted |
| lok_sabha_no, lok_sabha_name | Lok Sabha seat the assembly seat belongs to | counted |
| pop_2001, sc_2001, st_2001 | Population, Scheduled Caste and Scheduled Tribe counts (Paper-5) | counted |
| district_avg_per_seat | District 2001 population divided by its number of seats (as printed in Paper-6) | as printed |
| gap_from_district_avg | pop_2001 / district_avg_per_seat minus 1. The Commission allows +-0.10 | calculated |
| gap_from_state_avg | pop_2001 / 211,552 minus 1 | calculated |
| EST_muslim_pct, EST_hindu_pct, EST_christian_pct, EST_other_pct | Estimated religion shares (Census 2001 C-01 spread over village shapes). "Other" is everything else, including not stated | estimate |
| EST_error_band_points | Rough 9-in-10 error, in percentage points (9, 12 or 15) | estimate |
| EST_method | `village-join`, `village-join, partial cover`, `2001 district row (...)` or `2001 Guwahati block row, no ward data` | estimate |
| EST_village_map_coverage | People in the village map divided by the seat's 2001 population (1.0 = full; above 1 means the two sources differ). Below 0.7 means weak coverage | estimate |

## assam_districts_2023.csv (31 rows)
district; density_band (A, B or C); band_avg_per_seat (190,397 / 211,552 / 232,707); density_per_km2; pop_2001, sc_2001, st_2001; seats_before (1976 order) and seats_after (2023 order); avg_per_seat. All from Paper-1 and Paper-6.

## assam_lok_sabha_2023.csv (14 rows)
lok_sabha_no, name, reserved, pop_2001, sc_2001, st_2001; gap_from_state_avg_paper7 (the Commission's own printed gap from the 1,903,966 average); assembly_seats.

## commission_paper5_seats_2001.csv, commission_paper6_units_2001.csv, commission_paper7_lok_sabha.json
Plain extractions of the Commission's tables. Paper-6 has one row per unit (block, circle, town, VCDC, village or ward) listed in a seat; `pop_2001`, `sc_2001`, `st_2001` are blank for group headings; `part_flag = part` marks a unit that is only partly in the seat. Matching by name only; there are no census codes.

## EST_lok_sabha_1976_vs_2023_religion.csv
Same estimate method on both maps for the 14 Lok Sabha seats (old outlines from DataMeet, which are loose). `people_covered_by_village_map` is the population the method reached, not the full seat population.

## COUNTED_districts_religion_2001_2011.csv
Census district rows, counted, for districts whose boundaries did not change between the two censuses in a way that matters here (Kokrajhar excluded for that reason).

## geo/ and assam_seats_2023.geojson
Outlines are simplified and credited in `geo/ATTRIBUTION.md`. `assam_seats_2023.geojson` joins the 2023 outlines to the columns above, for GIS use; it carries the outline source's terms, not ours.

## Known limits
2001 base; religion by seat is estimated; hill seats and Guwahati use district or block rows; old outlines are loose; the census does not count OBC or other castes.
