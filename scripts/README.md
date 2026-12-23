# Scripts (reference, not yet runnable as-is)
Written in a scratch workspace; paths such as /home/claude/... and /mnt/user-data/uploads/... are hard-coded.
Rough order: `p5.py` (Paper-5 seats), `p6.py` (Paper-6 units), `p7.py` (Paper-7 Lok Sabha), `parse_rel.py` (Census C-01 tables to tidy CSV),
`build_data.py` and `build_pc.py` (the explorer's seats.json; the outline files they read are included in `data/geo/`, in simplified form),
`pipe.py` (religion estimates, 2023 seats), `pipe_old.py` (same on the 1976 outlines).
`p5.py` also reads a legacy area-estimate file that is not shipped; that part is only a cross-check and can be removed.
Libraries: pandas, shapely, pyshp, pyproj, openpyxl, xlrd. Making these paths configurable is on the to-do list.
Inputs the scripts expect are in `data/source_data/` (unzip the SEDAC file; extract the C-01 tidy CSV is already tidy) and `data/geo/`.
