# Methods

## 1. Figures taken from the Commission (counted)
Source: Election Commission of India, Assam Final Papers 1-7 (2023), based on Census 2001.
- **Paper-5**: population, SC, ST for each of 126 seats. Totals equal Paper-1 (26,655,528; SC 1,825,949; ST 3,308,570).
- **Paper-6**: units (blocks, circles, towns, VCDCs, villages, wards) in each seat, with figures. 6,325 lines. For all 126 seats the unit figures sum exactly to the Paper-5 seat total.
- **Paper-7**: 14 Lok Sabha seats and their assembly seats; every seat total and printed gap matches.
- Of 2,409 listed units with their own figures, only 3 appear in more than one seat (Dhauliguri VCDC seats 2 and 4, Sripur 124 and 126, Balikuchi 38 and 39). To be checked against the order.

## 2. Gaps (calculated)
- Gap from district average: seat 2001 population divided by (district 2001 population / district seats), minus 1. This is the Commission's own yardstick (+-10% allowed).
- Gap from state average (211,552) and from the density-band figure (190,397, 211,552 or 232,707).
- Result: 98 seats within 10% of their district average, 28 beyond, 13 beyond 15%.

## 3. Does the Commission follow its own rules? (arithmetic on printed figures)
Rules read from the Commission's full report (376 pages): 2001 census; villages and wards never broken; seats per district = district population / band average; fractions of 0.5 or more round up; the 4 leftover seats go to the largest-area districts with fractions 0.25-0.49; SC seat to the highest SC share in the district; ST seats outside autonomous districts to the highest ST share; 6 ST seats in Bodoland; hill-district seats ST; a Lok Sabha seat is a whole number of assembly seats.
- District allocation matches in 29 of 31. Kamrup (Metropolitan): 1,047,015 / 232,707 = 4.4993, printed as 4.50 and rounded up to 5; strictly 4. The fifth leftover seat would then go to Chirang.
- All 9 SC seats are the highest SC share in their district. The 7 ST seats outside the autonomous districts and Bodoland are the 7 highest by ST share; the 6 Bodoland ST seats are the 6 highest there; all 6 hill seats are ST.
- Using one state average (largest remainder to 126) instead of band averages: 4 seats differ. Dhubri, Morigaon, Nagaon, Karimganj one fewer each; Lakhimpur, Tinsukia, Kokrajhar, West Karbi Anglong one more each. This is a baseline, not a breach.
- The Commission gives only general reasons for deviation (geography, density, communications, public convenience, contiguity, not breaking administrative units). No reason is given for any single seat.

## 4. Religion estimates (EST)
Inputs: Census 2001 table C-01 for Assam (block "tehsil" rows with Rural and Urban splits; town rows); 2001 village and town polygons with counts (SEDAC); seat outlines.
Steps: each village polygon takes its block's **rural** religion mix; each town polygon takes its own town row. Each polygon's people are split across seats by overlapping area, then summed per seat. Seat shares are people-weighted.
- All polygons matched a religion row (100% of village and town people).
- Coverage: 114 of 126 seats have at least 70% of their population in the village map. The rest are hill seats (district row used, band +-15) and three Guwahati seats (one 2001 Guwahati block row, band +-15). Dimoria, Golaghat, Sarupathar keep the village join with band +-12.
- Why bands: religion clusters village by village inside a block, so block means smooth real differences.

### Error test
The same smoothing was run on SC and ST shares, where true seat figures exist (Paper-5). Seat level: median error 1.8 points (ST) and 1.1 (SC); 90th percentile 8.8 and 5.3; worst 19.9 and 11.9. District level: median 0.1, worst 10.1. Band +-9 points is the 9-in-10 figure for ST (the harsher case).

## 4b. Language estimates (EST, mother tongue)
Same method as religion, with Census 2001 table C-16 block (rural) and town rows. Seven named groups plus "other". State check: estimated shares across all covered seats are close to the counted state shares (Assamese 50.3 estimated against 48.8 counted; Bengali 28.3 against 27.5; Bodo 4.9 against 4.9; Hindi 5.8 against 5.9; Mishing 2.0 against 1.9). The gap in Assamese and Karbi comes from the hills, which the village map barely covers; hill seats use the district row instead. Error bands are copied from religion (+-9, 12 or 15). We cannot test language against seat-level counts (the census does not publish them), so we ran a different check, `scripts/test_language_bands.py`: for every tehsil, how far is its own rural share from the rest of its district? Result (`data/TEST_language_vs_religion_tehsil_spread.csv`, population-weighted, in percentage points): Assamese median 13.8 and Bengali 9.5, against 12.9 for Muslim share, so these two languages vary across tehsils about as much as religion does and the same bands are reasonable. Bodo (median 1.7, 90th percentile 14.4) is clustered, so a Bodo estimate in a seat near the Bodo belt can be off by more than its band suggests. Hindi, Nepali, Mishing and Karbi vary much less (90th percentile 8.6 or lower), so the band is generous for them. This is a spread comparison, not a direct accuracy test of the village-join method.
Mother tongue is not ethnicity or religion. The census groups varieties under larger languages and the grouping changed between 2001 and 2011.

## 4c. Shape and concentration indicators (2023 map only)
`scripts/build_indicators.py` writes `data/indicators_seats_2023.csv` and `data/indicators_districts_2023.csv`.
**Shape.** `hull_fill` is a seat's area divided by the area of its convex hull (1 means no indentation). It barely changes with outline detail, so it is the headline number. `polsby_popper` (4 pi area / perimeter squared) is also given but depends on how detailed the outline is, so use it only to compare seats with each other. Across the 126 seats the median hull fill is 0.67 and the least compact tenth sit below 0.50. Rivers, hills and district borders explain many low scores (the lowest are Brahmaputra river-side seats such as Gauripur, Goalpara East and Mankachar), so a low score is a reason to look, not a finding.
**Concentration.** For each district with two or more seats and each group (Muslim, Bengali and Assamese speakers as estimates; Scheduled Tribes and Castes as counted) we give the group's share of the district, a dissimilarity index (0 = spread like everyone else, 1 = never sharing a seat), the number of seats where the group is above 50%, and the number there would be if the group were spread evenly (all the district's seats if its share is above 50%, otherwise none). More seats over half than the even spread suggests packing; fewer suggests the group is split across seats. This is a reading aid. Real settlement is never even, ST and SC seats are reserved by law, and small groups give noisy index values. Districts where any seat's estimate comes from a district or block row (the hills and Guwahati) are skipped for estimated groups, because every such seat would show the same mix. We do not have the 2001 mix for the old seats at assembly level (the old outlines are too loose), so these indicators are for the 2023 map only.

## 4d. 2011 mix on the 2001 ground (EST, change since 2001)
`scripts/build_2011_estimates.py` writes `data/EST_mix_change_2001_to_2011_seats_2023.csv` and `..._lok_sabha_2023.csv`.
**What it is.** Each 2001 village keeps its 2001 population but takes the 2011 religion and mother-tongue mix of its sub-district (towns take the sub-district's urban mix). The 2001 and 2011 columns use the same method, so the difference is a like-for-like change in the *mix* of the same ground. It is not a 2011 headcount of a seat: births, deaths and moves since 2001 are not counted, and the 2023 seat lines are laid over 2001 villages.
**Matching units.** There is no open 2011 sub-district map, so 2001 tehsils are matched to 2011 sub-districts by name, inside the districts they became (Assam had 145 tehsils in 2001 and 184 sub-districts in 2011, several split, renamed or carved out). A match is treated as weak when the 2011 population does not fit (0.85 to 1.6 times the 2001 rural population), when no name matches, or when the unit's swing in Muslim/Hindu or Assamese/Bengali share is more than 7 points away from its district cluster's swing (usually a redrawn unit rather than real change). A weak tehsil keeps its own 2001 mix and adds its district cluster's change; clusters group districts that traded territory (Kokrajhar, Bongaigaon and Chirang; Barpeta, Nalbari, Kamrup, Kamrup Metropolitan and Baksa; Darrang, Sonitpur and Udalguri; every other district alone). About 39% of village people fall in weak tehsils, so local swings are smoothed toward the district's. Seats with more than a quarter of their people in weak tehsils carry a band 3 points wider (12 instead of 9).
**Checks.** Over covered people (the hills are not covered) the estimated 2011 Muslim share is 34.7% against 34.2% counted for the whole state, Hindu 61.6% against 61.5%. The 2001 column over the same people is 32.0% against 30.9% counted.
**Limits.** The error bands are the 2001 ones plus the widening above; they have not been tested against seat-level 2011 counts, which do not exist. Hills and Guwahati use district or block rows, as in 2001. Assamese and Bengali changes can reflect how census enumerators grouped local varieties, not only people moving.

## 5. Districts, 2001 against 2011 (counted)
From the two C-01 tables (district rows). Muslim share, same census district: Dhubri 74.3 to 79.7; Morigaon 47.6 to 52.6; Nagaon 51.0 to 55.4; Karimganj 52.3 to 56.4; Lakhimpur 16.1 to 18.6; Tinsukia 3.5 to 3.6. Kokrajhar is not comparable (2003 boundary change). See `data/COUNTED_districts_religion_2001_2011.csv`.

## 6. Old (1976) map comparison (EST, Lok Sabha level only)
The 1976 order (Schedule IV) gives old seats as thanas, circles and mouzas, with no map or populations. Old outlines come from DataMeet (CC BY 2.5 India). They match the 1976 order's numbering and all 14 Lok Sabha groupings exactly, but are loose (total 81,200 km2 against about 78,400), so old assembly-seat figures are not reliable (estimated sizes 68,849 to 531,190). Lok Sabha aggregates are shown with the same method on both maps. Error on the old map is untested.

## 7. What we could not do
Per-seat reasons (not published); caste beyond SC and ST (not counted by the census); religion by seat for 2011 (no 2001-to-2011 block lookup); ward-level religion in Guwahati; election results.
