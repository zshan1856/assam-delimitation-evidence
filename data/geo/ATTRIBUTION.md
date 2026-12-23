# Map outlines: sources, terms and changes

Both files are **simplified** (shapes smoothed to about 300 m so the page loads fast) and are for drawing and rough overlay only.
They are not survey-grade and must not be used to decide where a boundary runs. The Election Commission's order is the authority.

## assam_assembly_2023_simplified.geojson
- **Original:** `assam_S03/assam.geojson` in the GitHub repository **saisantoshv3/assemnbly_gis_files** (https://github.com/saisantoshv3/assemnbly_gis_files), SHA-256 beginning `2b3efc17aea2aded`. The repository says its outlines come from the Election Commission of India's results map.
- **Licence: none stated** by the repository. The Election Commission publishes no open licence for it either that we have found. It is included here with credit to the repository owner and to the Election Commission as the apparent origin.
- **What we changed:** kept seat number and name only, repaired invalid shapes, simplified geometry (tolerance 0.003 degrees).
- **Removal:** if you own or represent the original and want this file removed or the credit changed, open an issue and we will act promptly. A note was sent to the repository owner in December 2026.

## assam_assembly_pre2023_datameet_simplified.geojson
- **Original:** `assembly-constituencies/India_AC` in **DataMeet's "maps" repository** (https://github.com/datameet/maps), built by DataMeet contributors from the Election Commission of India's polling-station site. Assam entries only (the pre-delimitation layer).
- **Licence:** Creative Commons Attribution 2.5 India (https://creativecommons.org/licenses/by/2.5/in/). Attribution is given here; changes are listed below.
- **Known issue (from DataMeet's README):** the data "has some shift". Our check: seat numbers and all 14 Lok Sabha groupings match the 1976 Delimitation Order exactly, but total area is 81,200 km2 against about 78,400 for Assam.
- **What we changed:** Assam only; multi-part seats merged; shapes repaired and simplified (tolerance 0.003 degrees); fields renamed (`ac_no`, `ac_name`, `lok_sabha`, `status`).
