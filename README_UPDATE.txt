Animal Rescues in London — Modern Urban Design V3

Visual direction: design #6, modern light urban dashboard. Original implementation inspired by the quiet panels, muted palette, and map-first approach of a traffic management interface reference. No assets/code copied from the original designer.

Changes
- Calm off-white background, subtle green accents, compact white cards, simplified title panel.
- Larger map and restrained, consistent categorical colors.
- PyDeck incident map tooltips and click-to-inspect details, retaining donut cross-filtering.
- Improved month and borough axis labels retained.
- Records and source data are unchanged.

How to update GitHub
1. Upload ONLY app.py at the root of your existing animal-rescues-london GitHub repository.
2. GitHub will overwrite the existing app.py. Commit directly to the main branch.
3. Keep data/, data_utils.py, requirements.txt, README.md as they are.
4. Open https://animal-rescues-london.streamlit.app/ and refresh after redeploy.
5. Test donut click filters, map hover/click, year + borough filters, monthly chart, top boroughs.

The code is syntactically checked and the dataset was checked locally. It has not been end-to-end tested within Streamlit Cloud; the deployed rendering requires verification.
