# PRIAT Baseline Survey Dashboard — Phase 1

This repository contains two dashboard options.

## 1. Direct GitHub Pages dashboard
Use `index.html` for a direct working GitHub link. It is a complete static dashboard with map, filters, KPIs, charts, searchable records and data-quality section.

Expected link after GitHub Pages is enabled:

`https://zaheerrsgis-afk.github.io/PRIAT/`

or

`https://zaheerrsgis-afk.github.io/PRIAT/index.html`

## 2. Streamlit dashboard
Use `app.py` for Streamlit Community Cloud.

Main file path:

`app.py`

## Important coordinate rule

HEIS locations are mapped using only one coordinate: `Coordinates Centre`.
`Coordinates Upper Left` and `Coordinates Lower Right` are not used in the dashboard map or main public table.

Water Course locations are mapped from `Coordinates`.

## Files

- `index.html` — complete direct GitHub Pages dashboard
- `PRIAT_Baseline_Complete_Dashboard.html` — same standalone dashboard file
- `app.py` — complete Streamlit dashboard
- `data/priat_baseline_phase1_complete_clean.csv` — cleaned dashboard-ready data
- `data/AgriLAnd_25_Sep_25.xlsx` — original Excel file
- `assets/mmp_logo.jpg` — MMP logo
- `requirements.txt` — Streamlit dependencies
- `.streamlit/config.toml` — Streamlit theme
- `data_summary.json` — data summary

## GitHub Pages steps

1. Upload all extracted files to the root of your GitHub repository.
2. Go to repository `Settings` → `Pages`.
3. Select `Deploy from a branch`.
4. Branch: `main`; folder: `/root`.
5. Save and wait 1–3 minutes.
6. Open: `https://zaheerrsgis-afk.github.io/PRIAT/`
