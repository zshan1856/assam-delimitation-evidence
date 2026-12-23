# Source register

Every dataset used, who made it, its terms as we understood them, and what we did with it.
If a term here is wrong or out of date, please open an issue.

| Dataset | Made by | Where | Terms (as found) | What we did |
|---|---|---|---|---|
| Assam delimitation order, Final Papers 1-7 (2023), and the Commission's full report | Election Commission of India | https://www.eci.gov.in/Documents/Delimitation/FINAL-PAPERS1-7.pdf | Government publication; no data licence found | Extracted seat populations, SC, ST and unit lists into `data/commission_*`. Papers 5, 6, 7 reconcile with the printed totals. |
| Delimitation of Parliamentary and Assembly Constituencies Order, 1976 (Assam, Schedule IV) | Election Commission of India | ECI archive (666-page scan) | Government publication | Read to confirm old seat numbering and Lok Sabha groupings. |
| Census 2001 and 2011, table C-01 (religion), Assam | Office of the Registrar General and Census Commissioner, India | https://censusindia.gov.in | Terms not checked in detail; not redistributed here | Block, town and district rows used to estimate religion shares. Raw tables not included. |
| India Village-Level Geospatial Socio-Economic Data Set 1991, 2001 (v1.00) | Meiyappan, Roy, Soliman, Li, Mondal, Wang, Jain (2018), NASA SEDAC / CIESIN, Columbia University | https://doi.org/10.7927/H4CN71ZJ | NASA states openly shared without restriction (EOSDIS); data.gov lists no formal licence | 2001 village and town polygons with census counts, used for overlap with seat outlines. Not redistributed. |
| Assam 2023 assembly outlines | GeoJSON mirror by saisantoshv3, said to derive from the Election Commission's results map | https://github.com/saisantoshv3/assemnbly_gis_files (file assam_S03/assam.geojson) | **No licence stated.** Owner was sent a note in December 2026; no reply recorded. | Used to draw the map and overlay public figures. **Not redistributed here.** Remove on request. |
| Old (pre-2023) Assam assembly outlines | DataMeet, built from Election Commission polling-station site data | https://github.com/datameet/maps (assembly-constituencies) | CC BY 2.5 India | Overlay for the 1976-map comparison. Not redistributed here. Its README warns of "some shift". |
| SHRUG village shapes (2011) | Development Data Lab; Census of India | https://www.devdatalab.org/shrug | CC BY-NC-SA 4.0 for the listed datasets (checked 15 Dec 2026) | Used only in an early join test. No published number depends on it. |
| DataMeet Indian Village Boundaries | DataMeet | repo "Indian Village Boundaries" | ODbL | Checked; has no Assam file. Not used. |
