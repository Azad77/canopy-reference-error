`results.json` holds every number reported in the study, keyed by section, together with the
16 automated checks the notebook runs over them. It is rewritten each time the notebook is
executed; it is committed so a reader can diff their run against the reference run.

`revision/` holds the output of `src/revision_analysis.py`: `results_revision.json` (every
number added in the revised manuscript) and the campaign- and height-class tables
`T_sigma_by_year_v2.csv` and `T_sigma_by_height_v2.csv`.
