# 2023 seat estimates on the seats drawn from the order

Same method as the files in `data/` (`scripts/build_2011_estimates.py`) but the 2023 seats are the shapes built from the Commission's village lists
(`data/geo/assam_assembly_2023_from_order.geojson`, METHODS sections 11 and 12) instead of the outline mirror. Made with
`SEATS_FILE=data/geo/assam_assembly_2023_from_order.geojson python3 scripts/build_2011_estimates.py data/from_order_shapes`.

- `EST_mix_change_2001_to_2011_seats_2023.csv`, `EST_mix_change_2001_to_2011_lok_sabha_2023.csv`: as in `data/`.
- All 126 seats now have a shape (Guwahati seats 33, 35, 36 from ward polygons, METHODS section 13; re-run 24 Dec). Seats 33, 35, 36 (Guwahati) and 108 to 113 (hills) keep the district or block rows as before, so their numbers do not depend on the outline. `HILL_seats_2011_religion_from_subdistricts.csv` gives the hill seats 2011 religion shares from sub-district rows instead of the district row (2011 only; see METHODS section 12).
- `COMPARE_with_default_outline.csv`: religion and language shares under the two outlines, seat by seat.
- Difference between the two outlines over 124 seats (first comparison, before seats 89 and 98 were added): the 2001 and 2011-mix **levels** differ by a median 2.2 points (90th percentile 12.7, largest 38.5 at seat 45 Bhergaon); the **change** 2001 to 2011 differs by a median 0.2 points (90th percentile 1.2). So swings are robust to the outline; levels in the seats that differ most are not.
- The default files in `data/` still use the mirror outline. The order-built outline agrees better with the order's lists (76% against 56% of people in the listed seat) but is itself a reconstruction; neither outline is the official map.
