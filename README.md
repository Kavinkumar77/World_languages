# Languages Dataset Visualizer

This Streamlit app visualizes `languages_dataset.csv` with 10 chart types (Bar, Pie, Line, Scatter, Histogram, Box, Treemap, Sunburst, Heatmap, Choropleth).

Quick start

1. Create a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
streamlit run streamlit_app.py
```

Usage

- Place `languages_dataset.csv` in the same folder as `streamlit_app.py` (already present in this workspace).
- Use the sidebar to pick chart type and options; the app will infer categorical and numeric columns automatically.

If you want, I can add presets, example filters, or a small demo dataset. Want me to run a quick local test next? 
