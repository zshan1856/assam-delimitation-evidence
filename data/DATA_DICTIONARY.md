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

## EST_language_seats_2023.csv (one row per assembly seat)
Estimated mother-tongue shares (Census 2001 table C-16), same method and error bands as religion. Columns: EST_assamese_pct, EST_bengali_pct, EST_bodo_pct, EST_hindi_pct, EST_nepali_pct, EST_mishing_pct, EST_karbi_pct, EST_other_pct (everything else), EST_error_band_points, EST_method. **Mother tongue is the language spoken in childhood. It is not ethnicity or religion.** The census groups some local varieties under larger languages (for example Rajbangsi under Bengali, Goalpariya under Assamese in some tables), and the grouping changed between 2001 and 2011.
Bands were not tested directly for language; see docs/METHODS.md section 4b and data/TEST_language_vs_religion_tehsil_spread.csv. Treat Bodo shares as less certain than the band shows.
Hill seats (108-112 Karbi Anglong, 113 North Cachar Hills) use the 2001 district row (band 15); Guwahati seats 33, 35, 36 use the Guwahati block row (band 15).

## EST_lok_sabha_1976_vs_2023_language.csv
Same as the religion comparison, for language. Hill Lok Sabha seats rest on very few covered people; treat as missing.

## COUNTED_districts_language_2001_2011.csv
Counted district shares of the seven named languages, 2001 and 2011, for the six districts used in the religion comparison. Language code numbers changed between the two censuses (for example Mishing is 086 in 2001 and 087 in 2011), so rows were matched by name.

## indicators_seats_2023.csv
One row per seat: area_km2, hull_fill, polsby_popper, hull_fill_rank_of_126 (1 = most compact). See docs/METHODS.md section 4c.

## indicators_districts_2023.csv
One row per district and group (districts with 2+ seats; groups between 2% and 98% of the district): basis (counted or estimate), district_share_pct, dissimilarity, seats_over_half, seats_over_half_if_even. Reading aid, not a verdict. See docs/METHODS.md section 4c.

## EST_mix_change_2001_to_2011_seats_2023.csv and ..._lok_sabha_2023.csv
For each seat (and 2023 Lok Sabha seat): estimated religion (hindu, muslim, christian, other_religion) and mother-tongue (assamese, bengali, bodo, hindi, nepali, mishing, karbi, other_language) shares, three columns each: `_pct_2001` (2001 mix), `_pct_2011mix` (2011 mix on the same 2001 ground) and `_change_pts` (difference in percentage points). Also EST_error_band_points, EST_method, weak_match_share (share of the seat's village people in tehsils where the 2011 match is weak). Not a 2011 headcount. See docs/METHODS.md section 4d.

## Known limits
2001 base; religion by seat is estimated; hill seats and Guwahati use district or block rows; old outlines are loose; the census does not count OBC or other castes.
