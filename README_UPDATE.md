# Animal Rescues in London — Design V4

## What changed
- Removed the Borough comparison chart and its separate column completely.
- The monthly trend now fills the dashboard width beneath the map and donut.
- Added restrained Modern Urban design refinements to hero, cards, and typography.
- Kept the map point hover/click details, cross-filtering donut, sidebar filters,
  KPIs, incident data table and CSV download.
- Display explicit zero-incidence months in the selected year range, and identify
  the peak month within the filtered records.

## Install on your existing Streamlit app
1. Extract this ZIP.
2. In https://github.com/angelospanagiotou/animal-rescues-london choose
   Add file > Upload files and upload ONLY `app.py` from this ZIP to the root.
3. Commit changes on `main`.
4. Open https://animal-rescues-london.streamlit.app/ and refresh.

Keep `data_utils.py`, `requirements.txt`, and the `data` directory unchanged.
The existing public app URL remains the same.

## Validation
Python syntax and key UI modules have been checked. The updated Streamlit view
must still be checked in the deployed application to confirm responsive layout.
