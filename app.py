# app.py
import streamlit as st
import pandas as pd
import plotly.express as px

# --------- LOAD DATA ----------
@st.cache_data
def load_data(path="songs.csv"):
    df = pd.read_csv(path)
    if "min" in df.columns and "sec" in df.columns:
        df["duration_sec"] = df["min"].fillna(0).astype(int) * 60 + df["sec"].fillna(0).astype(int)
    else:
        df["duration_sec"] = pd.to_numeric(df.get("total", None), errors="coerce").fillna(0)
    df["views"] = pd.to_numeric(df["views"], errors="coerce").fillna(0).astype(int)
    df["bpm"] = pd.to_numeric(df["bpm"], errors="coerce").fillna(0).astype(int)
    return df

# --------- MAIN APP ----------
def main():
    st.set_page_config(layout="wide", page_title="2022 Fav Songlist Analysis Dashboard 🎵")
    st.title("🎶 My 2022 Song Playlist Analysis Dashboard")
    st.markdown("Analyze your music dataset with interactive Plotly visualizations and filters.")

    df = load_data()

    # ----- Sidebar Filters -----
    st.sidebar.header("Filters 🎚️")

    genres = ["All"] + sorted(df["genre"].dropna().unique().tolist())
    selected_genre = st.sidebar.selectbox("Genre", genres, index=0)

    singers = ["All"] + sorted(df["singer"].dropna().unique().tolist())
    selected_singer = st.sidebar.selectbox("Singer", singers, index=0)

    bpm_min, bpm_max = int(df["bpm"].min()), int(df["bpm"].max())
    selected_bpm = st.sidebar.slider("BPM Range", bpm_min, bpm_max, (bpm_min, bpm_max))

    views_min, views_max = int(df["views"].min()), int(df["views"].max())
    selected_views = st.sidebar.slider("Views Range", views_min, views_max, (views_min, views_max))

    top_n = st.sidebar.slider("Top N Songs by Views", 5, 25, 10)

    # ----- Apply Filters -----
    filt = df.copy()
    if selected_genre != "All":
        filt = filt[filt["genre"] == selected_genre]
    if selected_singer != "All":
        filt = filt[filt["singer"] == selected_singer]
    filt = filt[(filt["bpm"] >= selected_bpm[0]) & (filt["bpm"] <= selected_bpm[1])]
    filt = filt[(filt["views"] >= selected_views[0]) & (filt["views"] <= selected_views[1])]

    # ----- KPIs -----
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Songs (Filtered)", len(filt))
    col2.metric("Total Views", f"{int(filt['views'].sum()):,}")
    col3.metric("Average BPM", round(float(filt["bpm"].mean()), 1))
    col4.metric("Average Duration (s)", round(float(filt["duration_sec"].mean()), 1))

    st.markdown("---")

    # ----- Top N Songs -----
    st.subheader(f"Top {top_n} Songs by Views")
    topn = filt.sort_values("views", ascending=False).head(top_n)
    if not topn.empty:
        fig_bar = px.bar(
            topn,
            x="views",
            y="song",
            color="singer",
            orientation="h",
            hover_data=["album", "genre", "bpm", "duration_sec"],
            title=f"Top {top_n} Songs by Views",
        )
        fig_bar.update_layout(
            yaxis=dict(autorange="reversed"),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#1e1e1e"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No songs match the current filters.")

    # ----- BPM Histogram & Genre Distribution -----
    left, right = st.columns([2, 1])
    with left:
        st.subheader("BPM Distribution")
        if not filt.empty:
            fig_hist = px.histogram(
                filt,
                x="bpm",
                nbins=30,
                color_discrete_sequence=["#ff7f0e"],
                title="Distribution of BPM"
            )
            fig_hist.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#1e1e1e")
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.write("No data for histogram.")

    with right:
        st.subheader("Genre Distribution")
        if "genre" in filt.columns and not filt["genre"].dropna().empty:
            genre_counts = filt["genre"].value_counts().reset_index()
            genre_counts.columns = ["genre", "count"]
            fig_pie = px.pie(
                genre_counts,
                values="count",
                names="genre",
                title="Genre Distribution",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_pie.update_traces(textinfo="percent+label")
            fig_pie.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#1e1e1e")
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.write("No genre data available.")

    st.markdown("---")

    # ----- Scatter Plot -----
    st.subheader("BPM vs Views (Interactive Scatter Plot)")
    if not filt.empty:
        fig_scatter = px.scatter(
            filt,
            x="bpm",
            y="views",
            color="genre",
            size="duration_sec",
            hover_data=["song", "singer", "album", "bpm", "views", "duration_sec"],
            title="Relationship Between BPM and Views"
        )
        fig_scatter.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#1e1e1e")
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.write("No data to plot scatter.")

    st.markdown("---")

    # ----- Data Table -----
    st.subheader("Filtered Data Table")
    st.dataframe(filt.reset_index(drop=True))

    csv = filt.to_csv(index=False).encode('utf-8')
    st.download_button(
        "⬇️ Download Filtered Data as CSV",
        data=csv,
        file_name="filtered_songs.csv",
        mime="text/csv"
    )

    st.markdown("**Tip:** Use sidebar filters to explore different parts of your dataset interactively.")

if __name__ == '__main__':
    main()
