"""
streamlit_app.py
----------------
Hato Bus Integrated DB Prototype Dashboard

Tabs:
  A  コース横断一覧  - Cross-course overview table with filters
  B  優先スコア      - Priority score ranking (top/bottom 10)
  C  コース詳細      - Drill-down: time-series + representative survey texts
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine, text

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="はとバス 統合DB ダッシュボード",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global style ──────────────────────────────────────────────────────────────
PALETTE = {
    "navy":      "#1a2a4a",
    "navy_mid":  "#243858",
    "orange":    "#e8761a",
    "orange_lt": "#f9a44a",
    "bg":        "#f0f2f6",
    "card":      "#ffffff",
    "text":      "#2c3e50",
    "muted":     "#6b7a99",
    "border":    "#dde3ee",
    "pos":       "#27ae60",
    "neg":       "#e74c3c",
    "neutral":   "#f39c12",
}

CHART_COLORS = [
    "#1a6fc4", "#e8761a", "#27ae60", "#9b59b6",
    "#e74c3c", "#16a085", "#f39c12", "#2980b9",
]

def inject_css():
    st.markdown(f"""
    <style>
    /* ── Base ── */
    html, body, [class*="css"] {{
        font-family: 'Segoe UI', 'Hiragino Sans', 'Yu Gothic UI', sans-serif;
        color: {PALETTE['text']};
    }}
    .main .block-container {{
        background: {PALETTE['bg']};
        padding: 2rem 2.5rem 3rem;
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] > div:first-child {{
        background: {PALETTE['navy']};
    }}
    [data-testid="stSidebar"] * {{
        color: #d0d9ec !important;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{
        color: #ffffff !important;
    }}
    [data-testid="stSidebar"] .stMultiSelect span,
    [data-testid="stSidebar"] .stDateInput input {{
        background: {PALETTE['navy_mid']} !important;
        border-color: #3a5070 !important;
        color: #ffffff !important;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: #3a5070;
    }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] small {{
        color: #8fa0c0 !important;
    }}

    /* ── Page title ── */
    .page-header {{
        background: linear-gradient(135deg, {PALETTE['navy']} 0%, {PALETTE['navy_mid']} 100%);
        border-radius: 12px;
        padding: 1.4rem 2rem;
        margin-bottom: 1.6rem;
        display: flex;
        align-items: center;
        gap: 1rem;
    }}
    .page-header h1 {{
        color: #ffffff;
        font-size: 1.55rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.3;
    }}
    .page-header p {{
        color: #a8bcd8;
        font-size: 0.82rem;
        margin: 0.3rem 0 0;
    }}
    .header-icon {{
        font-size: 2.4rem;
        line-height: 1;
    }}
    .header-badge {{
        background: {PALETTE['orange']};
        color: #fff;
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 20px;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-left: 0.6rem;
        vertical-align: middle;
    }}

    /* ── KPI Cards ── */
    .kpi-grid {{
        display: flex;
        gap: 1rem;
        margin: 1.2rem 0;
        flex-wrap: wrap;
    }}
    .kpi-card {{
        background: {PALETTE['card']};
        border-radius: 10px;
        padding: 1rem 1.4rem;
        flex: 1;
        min-width: 140px;
        border-top: 4px solid {PALETTE['orange']};
        box-shadow: 0 2px 8px rgba(26,42,74,.08);
    }}
    .kpi-card .kpi-label {{
        font-size: 0.75rem;
        color: {PALETTE['muted']};
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.3rem;
    }}
    .kpi-card .kpi-value {{
        font-size: 1.45rem;
        font-weight: 700;
        color: {PALETTE['navy']};
        line-height: 1.2;
    }}
    .kpi-card.accent {{ border-top-color: #1a6fc4; }}
    .kpi-card.green  {{ border-top-color: {PALETTE['pos']}; }}
    .kpi-card.purple {{ border-top-color: #9b59b6; }}

    /* ── Section headers ── */
    .section-title {{
        font-size: 1.0rem;
        font-weight: 700;
        color: {PALETTE['navy']};
        border-left: 4px solid {PALETTE['orange']};
        padding-left: 0.6rem;
        margin: 1.4rem 0 0.8rem;
        line-height: 1.4;
    }}

    /* ── Tabs ── */
    [data-testid="stTabs"] [data-baseweb="tab-list"] {{
        background: {PALETTE['card']};
        border-radius: 10px 10px 0 0;
        padding: 0 1rem;
        border-bottom: 2px solid {PALETTE['border']};
        gap: 0.2rem;
    }}
    [data-testid="stTabs"] [data-baseweb="tab"] {{
        font-weight: 600;
        font-size: 0.88rem;
        color: {PALETTE['muted']};
        padding: 0.75rem 1.2rem;
        border-radius: 8px 8px 0 0;
    }}
    [data-testid="stTabs"] [aria-selected="true"] {{
        color: {PALETTE['navy']} !important;
        border-bottom: 3px solid {PALETTE['orange']} !important;
        background: transparent !important;
    }}
    [data-testid="stTabs"] [data-baseweb="tab-panel"] {{
        background: {PALETTE['card']};
        border-radius: 0 0 10px 10px;
        padding: 1.5rem 1.5rem 2rem;
        box-shadow: 0 2px 12px rgba(26,42,74,.06);
    }}

    /* ── Survey cards ── */
    .survey-card {{
        background: #f8faff;
        border-left: 3px solid {PALETTE['pos']};
        border-radius: 0 8px 8px 0;
        padding: 0.75rem 1rem;
        margin-bottom: 0.7rem;
        font-size: 0.88rem;
        line-height: 1.6;
    }}
    .survey-card.neg {{ border-left-color: {PALETTE['neg']}; background: #fff8f8; }}
    .survey-card .meta {{
        font-size: 0.72rem;
        color: {PALETTE['muted']};
        margin-top: 0.35rem;
    }}
    .survey-card .meta span {{
        background: {PALETTE['border']};
        border-radius: 4px;
        padding: 1px 6px;
        margin-right: 4px;
    }}

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {{
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid {PALETTE['border']};
    }}

    /* ── Misc ── */
    .stExpander {{
        border: 1px solid {PALETTE['border']} !important;
        border-radius: 8px !important;
    }}
    </style>
    """, unsafe_allow_html=True)


# ── DB connection ─────────────────────────────────────────────────────────────
@st.cache_resource
def get_engine():
    # Streamlit Cloud: use st.secrets
    # Docker local: use environment variables
    if "database" in st.secrets:
        db = st.secrets["database"]
        url = (
            f"postgresql+psycopg2://{db['user']}:{db['password']}"
            f"@{db['host']}:{db['port']}/{db['name']}?sslmode=require"
        )
    else:
        url = (
            f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
            f"@{os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']}"
        )
    return create_engine(url)


@st.cache_data(ttl=300)
def query(sql: str, params: dict | None = None) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


# ── Data loaders ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_summary() -> pd.DataFrame:
    return query("SELECT * FROM mart_course_summary ORDER BY total_revenue DESC")


@st.cache_data(ttl=300)
def load_daily() -> pd.DataFrame:
    df = query("SELECT * FROM mart_course_daily ORDER BY course_id, date")
    df["date"] = pd.to_datetime(df["date"])
    return df


@st.cache_data(ttl=300)
def load_surveys() -> pd.DataFrame:
    df = query("SELECT * FROM raw_surveys ORDER BY date DESC")
    df["date"] = pd.to_datetime(df["date"])
    return df


# ── Scoring ───────────────────────────────────────────────────────────────────
def normalize(series: pd.Series) -> pd.Series:
    lo, hi = series.min(), series.max()
    if hi == lo:
        return pd.Series(0.5, index=series.index)
    return (series - lo) / (hi - lo)


def compute_priority_score(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["_n_revenue"]  = normalize(df["total_revenue"])
    df["_n_cvr"]      = normalize(df["avg_cvr"])
    df["_n_sat"]      = normalize(df["avg_satisfaction"])
    df["_n_nps"]      = normalize(df["avg_nps"])
    df["_n_duration"] = normalize(df["duration_hours"])

    df["priority_score"] = (
        df["_n_revenue"]
        + df["_n_cvr"]
        + df["_n_sat"]
        + df["_n_nps"]
        - 0.3 * df["_n_duration"]
    ).round(3)

    df.drop(columns=[c for c in df.columns if c.startswith("_n_")], inplace=True)
    df.sort_values("priority_score", ascending=False, inplace=True)
    df["rank"] = range(1, len(df) + 1)
    return df


def chart_layout(fig, height=360, legend_h=True):
    """Apply consistent chart styling."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#f8faff",
        font=dict(family="Segoe UI, Hiragino Sans, sans-serif", color=PALETTE["text"]),
        margin=dict(l=4, r=4, t=28, b=4),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        if legend_h else dict(),
        xaxis=dict(showgrid=False, showline=True, linecolor=PALETTE["border"]),
        yaxis=dict(gridcolor=PALETTE["border"], showline=False),
    )
    return fig


# ── Sidebar ───────────────────────────────────────────────────────────────────
def sidebar_filters(df_summary: pd.DataFrame) -> tuple:
    st.sidebar.markdown(
        f"<div style='padding:1rem 0 0.5rem'>"
        f"<span style='font-size:1.5rem'>🚌</span>"
        f"<span style='font-size:1.1rem; font-weight:700; color:#fff; margin-left:0.5rem;'>"
        f"はとバス</span><br>"
        f"<span style='font-size:0.72rem; color:#7a90b8;'>統合DB ダッシュボード</span>"
        f"</div>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<p style='font-size:0.78rem; font-weight:700; color:#a8bcd8; "
        "text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.3rem;'>"
        "フィルタ</p>",
        unsafe_allow_html=True,
    )

    min_date = pd.Timestamp("2024-10-01")
    max_date = pd.Timestamp("2024-12-31")
    date_range = st.sidebar.date_input(
        "集計期間",
        value=(min_date.date(), max_date.date()),
        min_value=min_date.date(),
        max_value=max_date.date(),
    )
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_dt, end_dt = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    else:
        start_dt, end_dt = min_date, max_date

    areas = sorted(df_summary["area"].dropna().unique().tolist())
    sel_areas = st.sidebar.multiselect("エリア", areas, default=areas)

    seasons = sorted(df_summary["season_tag"].dropna().unique().tolist())
    sel_seasons = st.sidebar.multiselect("季節タグ", seasons, default=seasons)

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<small style='color:#6a80a0'>データ期間: 2024-10-01 〜 2024-12-31<br>"
        "更新: 手動（ETL再実行）</small>",
        unsafe_allow_html=True,
    )

    return start_dt, end_dt, sel_areas, sel_seasons


# ── KPI cards helper ──────────────────────────────────────────────────────────
def kpi_cards(items: list[dict]):
    """
    items: [{"label": str, "value": str, "style": ""}]
    style: "" | "accent" | "green" | "purple"
    """
    html = '<div class="kpi-grid">'
    for it in items:
        cls = f"kpi-card {it.get('style','')}"
        html += (
            f'<div class="{cls}">'
            f'<div class="kpi-label">{it["label"]}</div>'
            f'<div class="kpi-value">{it["value"]}</div>'
            f"</div>"
        )
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


# ── Tab A: Course overview table ──────────────────────────────────────────────
def tab_overview(df_summary, df_daily, start_dt, end_dt, sel_areas, sel_seasons):
    st.markdown(
        '<p class="section-title">コース横断一覧</p>',
        unsafe_allow_html=True,
    )
    st.caption("各ドメイン（予約・Web流入・アンケート）を course_id で統合した全期間サマリ")

    df = df_summary.copy()
    if sel_areas:
        df = df[df["area"].isin(sel_areas)]
    if sel_seasons:
        df = df[df["season_tag"].isin(sel_seasons)]

    daily_filt = df_daily[
        (df_daily["date"] >= start_dt)
        & (df_daily["date"] <= end_dt)
        & (df_daily["course_id"].isin(df["course_id"]))
    ]

    if not daily_filt.empty:
        agg = daily_filt.groupby("course_id").agg(
            total_revenue=("total_revenue", "sum"),
            total_passengers=("total_passengers", "sum"),
            total_sessions=("sessions", "sum"),
            avg_cvr=("cvr", lambda x: x[x > 0].mean()),
            avg_satisfaction=("avg_satisfaction", "mean"),
            total_survey_count=("survey_count", "sum"),
        ).reset_index()
        meta = df[
            ["course_id", "course_name", "area", "season_tag",
             "duration_hours", "price", "avg_nps"]
        ].copy()
        df_view = meta.merge(agg, on="course_id", how="left")
    else:
        df_view = df.copy()

    df_view["avg_cvr"]            = df_view["avg_cvr"].fillna(0)
    df_view["avg_satisfaction"]   = df_view["avg_satisfaction"].fillna(0)
    df_view["total_survey_count"] = df_view.get("total_survey_count", 0)

    # KPI cards
    kpi_cards([
        {"label": "総売上",       "value": f"¥{df_view['total_revenue'].sum():,.0f}",     "style": ""},
        {"label": "総乗客数",     "value": f"{df_view['total_passengers'].sum():,.0f} 人", "style": "accent"},
        {"label": "総セッション", "value": f"{df_view['total_sessions'].sum():,.0f}",      "style": "green"},
        {"label": "平均満足度",   "value": f"{df_view['avg_satisfaction'].mean():.2f} / 5","style": "purple"},
    ])

    display_cols = {
        "course_name":        "コース名",
        "area":               "エリア",
        "season_tag":         "季節",
        "total_revenue":      "売上合計",
        "total_passengers":   "乗客数合計",
        "total_sessions":     "セッション数",
        "avg_cvr":            "平均CVR",
        "avg_satisfaction":   "平均満足度",
        "avg_nps":            "NPS",
        "total_survey_count": "回答数",
    }
    df_show = df_view[list(display_cols.keys())].rename(columns=display_cols)

    st.dataframe(
        df_show,
        use_container_width=True,
        column_config={
            "売上合計":    st.column_config.NumberColumn(format="¥%,d"),
            "乗客数合計":  st.column_config.NumberColumn(format="%,d 人"),
            "セッション数":st.column_config.NumberColumn(format="%,d"),
            "平均CVR":     st.column_config.NumberColumn(format="%.2%%"),
            "平均満足度":  st.column_config.NumberColumn(format="%.2f / 5"),
            "NPS":         st.column_config.NumberColumn(format="%.1f"),
            "回答数":      st.column_config.NumberColumn(format="%,d"),
        },
        height=540,
    )


# ── Tab B: Priority score ─────────────────────────────────────────────────────
def tab_priority(df_summary, sel_areas, sel_seasons):
    st.markdown('<p class="section-title">優先スコアランキング</p>', unsafe_allow_html=True)
    st.caption(
        "**score** = 正規化(売上) + 正規化(CVR) + 正規化(満足度) + 正規化(NPS) − 0.3×正規化(所要時間)"
        "　　上位 → 伸ばす候補 ／ 下位 → 見直し候補"
    )

    df = df_summary.copy()
    if sel_areas:
        df = df[df["area"].isin(sel_areas)]
    if sel_seasons:
        df = df[df["season_tag"].isin(sel_seasons)]

    df = compute_priority_score(df)
    top10    = df.head(10).copy()
    bottom10 = df.tail(10).sort_values("priority_score").copy()

    col_top, col_bot = st.columns(2)

    with col_top:
        st.markdown(
            "<p style='font-weight:700; color:#27ae60; font-size:0.9rem;'>"
            "▲ 上位 10 コース（伸ばす候補）</p>",
            unsafe_allow_html=True,
        )
        fig_top = px.bar(
            top10[::-1],
            x="priority_score", y="course_name", orientation="h",
            color="priority_score",
            color_continuous_scale=[[0, "#a8d8ea"], [1, "#1a6fc4"]],
            text="priority_score",
        )
        fig_top.update_traces(
            texttemplate="%{text:.2f}", textposition="outside",
            marker_line_width=0,
        )
        fig_top.update_coloraxes(showscale=False)
        fig_top.update_yaxes(title="")
        fig_top.update_xaxes(title="スコア")
        chart_layout(fig_top, height=380, legend_h=False)
        st.plotly_chart(fig_top, use_container_width=True)

    with col_bot:
        st.markdown(
            "<p style='font-weight:700; color:#e74c3c; font-size:0.9rem;'>"
            "▼ 下位 10 コース（見直し候補）</p>",
            unsafe_allow_html=True,
        )
        fig_bot = px.bar(
            bottom10,
            x="priority_score", y="course_name", orientation="h",
            color="priority_score",
            color_continuous_scale=[[0, "#e74c3c"], [1, "#f9c9c5"]],
            text="priority_score",
        )
        fig_bot.update_traces(
            texttemplate="%{text:.2f}", textposition="outside",
            marker_line_width=0,
        )
        fig_bot.update_coloraxes(showscale=False)
        fig_bot.update_yaxes(title="")
        fig_bot.update_xaxes(title="スコア")
        chart_layout(fig_bot, height=380, legend_h=False)
        st.plotly_chart(fig_bot, use_container_width=True)

    with st.expander("📋 全コーススコア一覧を見る"):
        rank_cols = {
            "rank": "順位", "course_name": "コース名", "area": "エリア",
            "season_tag": "季節", "priority_score": "スコア",
            "total_revenue": "売上", "avg_cvr": "CVR",
            "avg_satisfaction": "満足度", "avg_nps": "NPS",
        }
        st.dataframe(
            df[list(rank_cols.keys())].rename(columns=rank_cols),
            use_container_width=True,
            column_config={
                "売上":   st.column_config.NumberColumn(format="¥%,d"),
                "CVR":    st.column_config.NumberColumn(format="%.2%%"),
                "満足度": st.column_config.NumberColumn(format="%.2f"),
                "NPS":    st.column_config.NumberColumn(format="%.1f"),
                "スコア": st.column_config.NumberColumn(format="%.3f"),
            },
        )

    st.markdown('<p class="section-title">売上 × CVR マトリクス（バブルサイズ = 満足度）</p>',
                unsafe_allow_html=True)
    df["avg_cvr_pct"] = df["avg_cvr"] * 100
    fig_scatter = px.scatter(
        df,
        x="avg_cvr_pct", y="total_revenue",
        size="avg_satisfaction", color="area",
        text="course_name",
        size_max=32,
        color_discrete_sequence=CHART_COLORS,
        labels={
            "avg_cvr_pct": "平均CVR (%)", "total_revenue": "売上合計 (円)",
            "avg_satisfaction": "平均満足度", "area": "エリア",
        },
        hover_data={"avg_nps": ":.1f", "season_tag": True},
    )
    fig_scatter.update_traces(textposition="top center", textfont_size=9, marker_line_width=0)
    med_cvr = df["avg_cvr_pct"].median()
    med_rev = df["total_revenue"].median()
    fig_scatter.add_vline(x=med_cvr, line_dash="dash", line_color=PALETTE["muted"], opacity=0.4)
    fig_scatter.add_hline(y=med_rev, line_dash="dash", line_color=PALETTE["muted"], opacity=0.4)
    chart_layout(fig_scatter, height=460)
    st.plotly_chart(fig_scatter, use_container_width=True)


# ── Tab C: Course drill-down ──────────────────────────────────────────────────
def tab_drilldown(df_summary, df_daily, df_surveys, start_dt, end_dt):
    st.markdown('<p class="section-title">コース詳細</p>', unsafe_allow_html=True)

    course_options = (
        df_summary[["course_id", "course_name"]]
        .assign(label=lambda d: d["course_id"] + "  " + d["course_name"])
        .set_index("course_id")["label"]
        .to_dict()
    )
    sel_id = st.selectbox(
        "コースを選択",
        options=list(course_options.keys()),
        format_func=lambda x: course_options[x],
    )

    info = df_summary[df_summary["course_id"] == sel_id].iloc[0]
    kpi_cards([
        {"label": "エリア",   "value": info["area"],                     "style": ""},
        {"label": "季節タグ", "value": info["season_tag"],               "style": "accent"},
        {"label": "所要時間", "value": f"{info['duration_hours']}h",     "style": ""},
        {"label": "料金",     "value": f"¥{info['price']:,}",            "style": "green"},
        {"label": "NPS",      "value": f"{info['avg_nps']:.1f}",         "style": "purple"},
    ])

    daily = df_daily[
        (df_daily["course_id"] == sel_id)
        & (df_daily["date"] >= start_dt)
        & (df_daily["date"] <= end_dt)
    ].copy()

    if daily.empty:
        st.warning("選択期間にデータがありません。")
        return

    st.markdown('<p class="section-title">時系列推移</p>', unsafe_allow_html=True)

    daily_sorted = daily.sort_values("date")
    daily_sorted["revenue_7d"]  = daily_sorted["total_revenue"].rolling(7, min_periods=1).mean()
    daily_sorted["sessions_7d"] = daily_sorted["sessions"].rolling(7, min_periods=1).mean()
    daily_sorted["cvr_7d"]      = daily_sorted["cvr"].rolling(7, min_periods=1).mean()
    daily_sorted["sat_7d"]      = daily_sorted["avg_satisfaction"].rolling(7, min_periods=1).mean()

    sub1, sub2, sub3 = st.tabs(["📦 売上・乗客", "🌐 Web流入・CVR", "⭐ 満足度・NPS"])

    with sub1:
        fig_rev = go.Figure()
        fig_rev.add_bar(
            x=daily_sorted["date"], y=daily_sorted["total_revenue"],
            name="日次売上", marker_color=CHART_COLORS[0], opacity=0.35,
        )
        fig_rev.add_scatter(
            x=daily_sorted["date"], y=daily_sorted["revenue_7d"],
            name="7日移動平均", line=dict(color=CHART_COLORS[0], width=2.5),
        )
        fig_rev.update_yaxes(title="売上 (円)")
        chart_layout(fig_rev, height=300)
        st.plotly_chart(fig_rev, use_container_width=True)

    with sub2:
        fig_web = go.Figure()
        fig_web.add_bar(
            x=daily_sorted["date"], y=daily_sorted["sessions"],
            name="セッション数", marker_color=CHART_COLORS[2], opacity=0.35,
        )
        fig_web.add_scatter(
            x=daily_sorted["date"], y=daily_sorted["sessions_7d"],
            name="セッション 7日MA", line=dict(color=CHART_COLORS[2], width=2.5),
        )
        fig_web.add_scatter(
            x=daily_sorted["date"], y=daily_sorted["cvr_7d"] * 100,
            name="CVR (%) 7日MA",
            line=dict(color=PALETTE["orange"], width=2, dash="dot"),
            yaxis="y2",
        )
        fig_web.update_layout(
            yaxis=dict(title="セッション数", gridcolor=PALETTE["border"]),
            yaxis2=dict(
                title="CVR (%)", overlaying="y", side="right",
                showgrid=False, titlefont_color=PALETTE["orange"],
            ),
        )
        chart_layout(fig_web, height=300)
        st.plotly_chart(fig_web, use_container_width=True)

    with sub3:
        has_sat = daily_sorted["avg_satisfaction"].notna().any()
        has_nps = daily_sorted["nps_score"].notna().any()
        if not has_sat and not has_nps:
            st.info("選択期間のアンケートデータがありません。")
        else:
            fig_sat = go.Figure()
            if has_sat:
                fig_sat.add_scatter(
                    x=daily_sorted["date"], y=daily_sorted["sat_7d"],
                    name="満足度 7日MA (1-5)",
                    line=dict(color=CHART_COLORS[3], width=2.5),
                )
            if has_nps:
                fig_sat.add_scatter(
                    x=daily_sorted["date"], y=daily_sorted["nps_score"],
                    name="日次NPS (-100〜100)",
                    line=dict(color=PALETTE["neg"], width=2, dash="dot"),
                    yaxis="y2",
                )
            fig_sat.update_layout(
                yaxis=dict(title="満足度 (1-5)", range=[1, 5], gridcolor=PALETTE["border"]),
                yaxis2=dict(
                    title="NPS", overlaying="y", side="right",
                    range=[-100, 100], showgrid=False,
                ),
            )
            chart_layout(fig_sat, height=300)
            st.plotly_chart(fig_sat, use_container_width=True)

    # ── Survey samples ────────────────────────────────────────────────────────
    st.markdown('<p class="section-title">代表アンケート</p>', unsafe_allow_html=True)

    sv = df_surveys[
        (df_surveys["course_id"] == sel_id)
        & (df_surveys["date"] >= start_dt)
        & (df_surveys["date"] <= end_dt)
    ].copy()

    if sv.empty:
        st.info("選択期間のアンケートデータがありません。")
        return

    sv_pos = sv[sv["nps"] >= 8].sort_values("nps", ascending=False)
    sv_neg = sv[sv["nps"] <= 5].sort_values("nps")

    col_pos, col_neg = st.columns(2)

    with col_pos:
        st.markdown(
            "<p style='font-weight:700; color:#27ae60;'>😊 ポジティブ（NPS 8-10）</p>",
            unsafe_allow_html=True,
        )
        for _, row in sv_pos.head(5).iterrows():
            st.markdown(
                f'<div class="survey-card">'
                f'{row["text"]}'
                f'<div class="meta">'
                f'<span>NPS {row["nps"]}</span>'
                f'<span>満足度 {row["satisfaction_score"]}</span>'
                f'<span>{row["category"]}</span>'
                f'<span>{str(row["date"])[:10]}</span>'
                f"</div></div>",
                unsafe_allow_html=True,
            )

    with col_neg:
        st.markdown(
            "<p style='font-weight:700; color:#e74c3c;'>😟 ネガティブ（NPS 0-5）</p>",
            unsafe_allow_html=True,
        )
        for _, row in sv_neg.head(5).iterrows():
            st.markdown(
                f'<div class="survey-card neg">'
                f'{row["text"]}'
                f'<div class="meta">'
                f'<span>NPS {row["nps"]}</span>'
                f'<span>満足度 {row["satisfaction_score"]}</span>'
                f'<span>{row["category"]}</span>'
                f'<span>{str(row["date"])[:10]}</span>'
                f"</div></div>",
                unsafe_allow_html=True,
            )

    st.markdown('<p class="section-title">カテゴリ別アンケート分布</p>', unsafe_allow_html=True)
    cat_counts = sv.groupby(["category", sv["nps"].apply(
        lambda x: "ポジ(8-10)" if x >= 8 else ("ネガ(0-5)" if x <= 5 else "中立(6-7)")
    )]).size().reset_index(name="count")
    cat_counts.columns = ["category", "tone", "count"]

    fig_cat = px.bar(
        cat_counts, x="category", y="count", color="tone",
        color_discrete_map={
            "ポジ(8-10)": PALETTE["pos"],
            "中立(6-7)":  PALETTE["neutral"],
            "ネガ(0-5)":  PALETTE["neg"],
        },
        labels={"count": "件数", "category": "カテゴリ", "tone": ""},
        barmode="stack",
    )
    fig_cat.update_traces(marker_line_width=0)
    chart_layout(fig_cat, height=260)
    st.plotly_chart(fig_cat, use_container_width=True)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    inject_css()

    # Header banner
    st.markdown(
        f'<div class="page-header">'
        f'<div class="header-icon">🚌</div>'
        f'<div>'
        f'<h1>はとバス 統合DB ダッシュボード'
        f'<span class="header-badge">Phase 1</span></h1>'
        f'<p>複数ドメイン（予約 / Web流入 / アンケート）を course_id で統合した意思決定支援ビュー</p>'
        f"</div></div>",
        unsafe_allow_html=True,
    )

    try:
        df_summary = load_summary()
        df_daily   = load_daily()
        df_surveys = load_surveys()
    except Exception as e:
        st.error(f"DB接続エラー: {e}")
        st.stop()

    if df_summary.empty:
        st.warning("データが見つかりません。ETLを再実行してください。")
        st.stop()

    start_dt, end_dt, sel_areas, sel_seasons = sidebar_filters(df_summary)

    tab_a, tab_b, tab_c = st.tabs([
        "　A　コース横断一覧　",
        "　B　優先スコア　",
        "　C　コース詳細　",
    ])

    with tab_a:
        tab_overview(df_summary, df_daily, start_dt, end_dt, sel_areas, sel_seasons)
    with tab_b:
        tab_priority(df_summary, sel_areas, sel_seasons)
    with tab_c:
        tab_drilldown(df_summary, df_daily, df_surveys, start_dt, end_dt)


if __name__ == "__main__":
    main()
