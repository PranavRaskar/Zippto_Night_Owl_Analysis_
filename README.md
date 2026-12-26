# Zippto Night Owl: Streamlit dashboard

Interactive dashboard for the question **"Are late-night orders making or losing money?"**

All numbers are calculated from the raw CSV files when the app starts. Nothing is typed in by hand.
Cleaning (duplicates, city names, UTC to IST, tests, refunds) is in `data_prep.py` and follows the analysis notebook.

## What is in the dashboard
- **KPI cards:** orders, GMV, AOV, margin per order, repeat rate, on-time %
- **Filters:** city, hour band, week range, experiment group
- **Overview:** weekly orders, orders by hour, city summary
- **Unit economics:** margin build-up (night vs day), break-even per store, city by hour-band heatmap
- **City and store drill-down:** pick a city, then a store
- **Free-delivery experiment:** conversion, frequency, profit per user, weekly lift with 95% range
- **12 questions:** answers calculated live, plus data quality summary
- **Insights:** findings and recommendation

## Folder layout
```
zippto_dashboard/
  app.py            the dashboard (what you see)
  data_prep.py      loads and cleans the data
  requirements.txt
  .streamlit/config.toml   dark theme colours
  data_raw/         put the unzipped dataset here (orders.csv, stores.csv, ...)
```

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```
It opens at http://localhost:8501. The first load takes about 10 seconds while the data is cleaned, then filters respond quickly.

## Deploy (free, for the live link)
1. Push this folder, including `data_raw/` (about 38 MB), to a public GitHub repo.
2. Go to https://share.streamlit.io, sign in with GitHub, choose the repo and set the main file to `app.py`.
3. Copy the app link into your submission.

## Notes
- Night store cost (Rs 2,300 per night-enabled store per night) is shared across that store's night orders, as in the cost sheet. With all filters on, the total is Rs 2,060,800.
- Experiment tab uses the City filter and all 8 weeks since launch; the other filters do not apply there.
