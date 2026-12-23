# Credits and acknowledgements

This project stands on other people's work. Thank you to everyone below. Licences and exact terms are in `SOURCES.md`;
what we changed is in `data/geo/ATTRIBUTION.md` and `docs/METHODS.md`.

## Data and documents used in the published results
- **Election Commission of India**: the Assam delimitation order and Final Papers 1 to 7 (2023), the Commission's full report, and the Delimitation of Parliamentary and Assembly Constituencies Order, 1976. https://www.eci.gov.in
- **Office of the Registrar General and Census Commissioner, India (Census of India)**: Census 2001 and 2011 tables, including C-01 (religion). https://censusindia.gov.in
- **NASA Socioeconomic Data and Applications Center (SEDAC), CIESIN, Columbia University**, and the authors **Naga Manohar Meiyappan, Parth Roy, Yaaseen Soliman, Xiangjun Li, Pinki Mondal, Xi Wang, Meha Jain**: *India Village-Level Geospatial Socio-Economic Data Set: 1991, 2001, v1.00* (2018). DOI 10.7927/H4CN71ZJ. Village and town polygons with census counts.
- **DataMeet** and its contributors: assembly-constituency outlines (pre-2023 Assam), CC BY 2.5 India. https://github.com/datameet/maps
- **saisantoshv3** (GitHub): the repository `assemnbly_gis_files`, source of the 2023 Assam assembly outlines (no licence stated; credited, removable on request). https://github.com/saisantoshv3/assemnbly_gis_files

## Checked or used only in early tests (no published number depends on them)
- **Development Data Lab, SHRUG** (Asher, Lunt, Matsuura, Novosad and collaborators), village shapes and census tables, CC BY-NC-SA 4.0. https://www.devdatalab.org/shrug
- **yashveeeeeeer/india-geodata** (GitHub): third-party collection used to obtain 2011 village shapes for the early join test, and its catalogue of boundary data.
- **DataMeet Indian Village Boundaries** (ODbL): checked, no Assam file.

## Reviewed for the wider project, not yet used
- Jensenius, Chhibber and collaborators, polling-station results linked to villages for the 2009, 2014 and 2019 national elections (*Scientific Data*, 2025).
- Local Government Directory (Government of India), Survey of India village boundaries on the National Water Data Portal, Assam Remote Sensing Application Centre (ARSAC) maps.

## Tools
Python, pandas, Shapely, pyshp, pyproj, openpyxl, xlrd, Poppler and qpdf (PDF handling), Tesseract OCR, Playwright (page checks).

## How this was built
Written by @zshan1856 (https://github.com/zshan1856) with analysis, code and documentation assistance from Claude (Anthropic). Method and results are documented so
that they can be checked and corrected by others. Reviewers and corrections are welcome.

## Want different credit wording, or removal?
Open an issue. We will act promptly.
