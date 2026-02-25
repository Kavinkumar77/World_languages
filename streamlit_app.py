import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


DATA_PATH = Path("languages_dataset.csv")


@st.cache_data
def load_data(path):
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def numeric_cols(df):
    return df.select_dtypes(include=["number"]).columns.tolist()


def categorical_cols(df):
    return df.select_dtypes(include=["object", "category"]).columns.tolist()


def main():
    st.set_page_config(layout="wide", page_title="Languages Visualizer")
    st.title("Languages Dataset Visualizer")

    df = load_data(DATA_PATH)
    if df.empty:
        st.error("Could not read languages_dataset.csv from workspace root.")
        return

    st.sidebar.header("Controls")
    show_full = st.sidebar.checkbox("Show full 10-chart dashboard (recommended)", value=True)


    st.sidebar.markdown("---")

    st.sidebar.write("Dataset preview")
    st.sidebar.dataframe(df.head(10))

    st.write("**Dataset snapshot**")
    st.dataframe(df.head(20))

    num_cols = numeric_cols(df)
    cat_cols = categorical_cols(df)

    chart_area = st.container()

    def display_dashboard(df_original):
        df2 = df_original.copy()
        # Ensure Speakers numeric
        df2["Speakers"] = pd.to_numeric(df2.get("Speakers", pd.Series()), errors="coerce")
        df2["Language Length"] = df2.get("Language", pd.Series()).astype(str).map(len)
        df2["Region Count"] = df2.get("Region", pd.Series()).astype(str).map(lambda x: 0 if x in ["nan", "None"] or pd.isna(x) else x.count(",") + 1)
        # safe log conversion
        df2["Speakers Log"] = df2["Speakers"].apply(lambda v: None if pd.isna(v) else (None if v <= 0 else np.log10(v)))

        st.header("10-Question Dashboard")
        # Question titles for clarity
        q = {
            "q1": "1) Top 10 languages by number of speakers",
            "q2": "2) Top language families (count)",
            "q3": "3) Distribution of speaker counts",
            "q4": "4) Writing system frequency",
            "q5": "5) Top regions (by row count)",
            "q6": "6) Speakers distribution by family",
            "q7": "7) Family -> Language treemap (by speakers)",
            "q8": "8) Region -> Family sunburst",
            "q9": "9) Correlation between numeric features",
            "q10": "10) Choropleth: speakers by single-region rows",
        }

        # Build figures with graceful checks
        # 1
        st.subheader(q["q1"])
        if df2["Speakers"].notna().any():
            top_langs = df2.dropna(subset=["Speakers"]).nlargest(10, "Speakers")
            fig1 = px.bar(top_langs, x="Language", y="Speakers")
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("No numeric `Speakers` data available for Top 10 languages.")

        # 2 - family distribution as pie
        st.subheader(q["q2"])
        if "Family" in df2.columns and df2["Family"].notna().any():
            fam_counts = df2["Family"].value_counts().nlargest(15).reset_index()
            fam_counts.columns = ["Family", "count"]
            fig2 = px.pie(fam_counts, names="Family", values="count", title="Family distribution (top 15)")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No `Family` categorical data available.")

        # 3
        st.subheader(q["q3"])
        if df2["Speakers"].notna().any():
            fig3 = px.histogram(df2, x="Speakers", nbins=40)
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No numeric `Speakers` data for histogram.")

        # 4 - writing system as donut chart
        st.subheader(q["q4"])
        if "Writing System" in df2.columns and df2["Writing System"].notna().any():
            ws_counts = df2["Writing System"].value_counts().nlargest(15).reset_index()
            ws_counts.columns = ["Writing System", "count"]
            fig4 = px.pie(ws_counts, names="Writing System", values="count", hole=0.4, title="Writing systems (top 15)")
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No `Writing System` data available.")

        # 5 - scatter: Language length vs Speakers
        st.subheader(q["q5"])
        if "Language" in df2.columns and df2["Speakers"].notna().any():
            scatter_df = df2.dropna(subset=["Speakers"]).copy()
            scatter_df["Language Length"] = scatter_df["Language"].astype(str).map(len)
            fig5 = px.scatter(scatter_df, x="Language Length", y="Speakers", color=scatter_df.get("Family"), hover_data=["Language"], title="Language length vs Speakers")
            st.plotly_chart(fig5, use_container_width=True)
        else:
            st.info("Insufficient data for scatter (needs `Language` and numeric `Speakers`).")

        # 6
        st.subheader(q["q6"])
        if df2["Speakers"].notna().any() and "Family" in df2.columns and df2["Family"].notna().any():
            fig6 = px.box(df2, x="Family", y="Speakers")
            st.plotly_chart(fig6, use_container_width=True)
        else:
            st.info("Insufficient data for boxplot (needs `Family` and numeric `Speakers`).")

        # 7
        st.subheader(q["q7"])
        if df2["Speakers"].notna().any() and "Family" in df2.columns:
            fig7 = px.treemap(df2.dropna(subset=["Speakers"]), path=["Family", "Language"], values="Speakers")
            st.plotly_chart(fig7, use_container_width=True)
        else:
            st.info("Insufficient data for treemap (needs `Family` and numeric `Speakers`).")

        # 8
        st.subheader(q["q8"])
        if "Region" in df2.columns and "Family" in df2.columns and df2["Region"].notna().any():
            fig8 = px.sunburst(df2.dropna(subset=["Region"]), path=["Region", "Family"]) 
            st.plotly_chart(fig8, use_container_width=True)
        else:
            st.info("Insufficient data for sunburst (needs `Region` and `Family`).")

        # 9
        st.subheader(q["q9"])
        num_for_corr = [c for c in ["Speakers", "Language Length", "Region Count"] if c in df2.columns]
        if len(num_for_corr) > 1 and df2[num_for_corr].dropna().shape[0] > 0:
            corr = df2[num_for_corr].corr()
            fig9 = px.imshow(corr, text_auto=True)
            st.plotly_chart(fig9, use_container_width=True)
        else:
            st.info("Not enough numeric features for correlation heatmap.")

        # 10
        st.subheader(q["q10"])
        if "Region" in df2.columns and df2["Speakers"].notna().any():
            single_region = df2[~df2["Region"].astype(str).str.contains(",")].dropna(subset=["Region", "Speakers"]) 
            if not single_region.empty:
                agg_country = single_region.groupby("Region")["Speakers"].sum().reset_index()
                try:
                    fig10 = px.choropleth(agg_country, locations="Region", locationmode="country names", color="Speakers")
                    st.plotly_chart(fig10, use_container_width=True)
                except Exception:
                    st.info("Choropleth could not be rendered for the available Region names.")
            else:
                st.info("No single-region rows available to aggregate for a choropleth.")
        else:
            st.info("Insufficient data for choropleth (needs `Region` and numeric `Speakers`).")

    with chart_area:
        try:
            if show_full:
                display_dashboard(df)
                # keep sidebar snapshot
            else:
                chart = st.sidebar.selectbox(
                    "Chart type",
                    [
                        "10-question dashboard",
                    ],
                )
                if chart == "10-question dashboard":
                    display_dashboard(df)
                else:
                    st.info("Single-chart mode is disabled. Enable the dashboard to view charts.")

        except Exception as e:
            st.error(f"Could not build chart: {e}")

    st.sidebar.markdown("---")
    st.sidebar.download_button("Download CSV", df.to_csv(index=False), file_name="languages_dataset_sample.csv")


if __name__ == "__main__":
    main()
