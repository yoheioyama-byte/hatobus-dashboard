"""
DAM Portal - Admin panel  (KOKUYO brand)
"""

import random
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data import get_assets, SYNONYMS

st.set_page_config(
    page_title="DAMポータル | 管理画面",
    page_icon="⚙️",
    layout="wide",
)

# ─── KOKUYO Brand CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
#MainMenu, footer, header { visibility: hidden; }
html, body, [class*="css"] {
    font-family: 'Noto Sans JP', 'Hiragino Sans', 'Yu Gothic UI', sans-serif;
    color: #3a3a3a;
    background: #f5f5f5;
}
[data-testid="stSidebar"] {
    background: #fff !important;
    border-right: 1px solid #e5e5e5;
}
div.stButton > button[kind="primary"] {
    background-color: #0170B9 !important;
    border: none !important;
    color: #fff !important;
    border-radius: 2px !important;
    font-weight: 600;
}
div.stButton > button[kind="primary"]:hover { background-color: #015ea0 !important; }
div.stTabs [data-baseweb="tab-list"] {
    border-bottom: 2px solid #e5e5e5;
    gap: 0;
}
div.stTabs [data-baseweb="tab"] {
    border-radius: 0 !important;
    font-size: 0.82rem;
    padding: 0.5rem 1.2rem;
    color: #666;
}
div.stTabs [aria-selected="true"] {
    background: transparent !important;
    color: #0170B9 !important;
    border-bottom: 2px solid #0170B9 !important;
    font-weight: 600;
}
span[data-baseweb="tag"] {
    background-color: #e8f3fb !important;
    color: #0170B9 !important;
    border-radius: 2px !important;
}
.kk-divider {
    border: none; border-top: 2px solid #0170B9;
    margin: 0.3rem 0 1rem; width: 2.5rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Auth guard (admin only) ──────────────────────────────────────────────────
if not st.session_state.get("authenticated"):
    st.warning("ログインが必要です")
    st.stop()

user = st.session_state.user
if user["role"] != "admin":
    st.error("管理者権限が必要です")
    st.stop()

assets = get_assets()

# ─── Top bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background:#0170B9; padding:0.6rem 1.2rem; margin:-4rem -4rem 1.5rem -4rem;
            display:flex; align-items:center; gap:1.2rem;'>
  <span style='color:#fff; font-size:1.1rem; font-weight:700; letter-spacing:0.12em;'>KOKUYO</span>
  <span style='color:rgba(255,255,255,0.5); font-size:0.75rem;'>|</span>
  <span style='color:rgba(255,255,255,0.9); font-size:0.82rem;'>DAM Portal — 管理画面</span>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar nav ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style='padding:0.5rem 0 0.8rem;'>
      <div style='font-size:0.7rem; color:#0170B9; font-weight:700;
                  letter-spacing:0.12em; text-transform:uppercase;'>KOKUYO DAM Portal</div>
      <div style='font-size:0.75rem; color:#888; margin-top:2px;'>{user['company']}</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    st.page_link("pages/1_ギャラリー.py", label="📷 素材ギャラリー")
    st.page_link("pages/2_管理画面.py", label="⚙️ 管理画面")
    st.divider()
    if st.button("ログアウト", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user = None
        st.switch_page("main.py")

# ─── Page heading ─────────────────────────────────────────────────────────────
st.markdown("""
<h2 style='font-size:1.4rem; font-weight:700; color:#111; margin-bottom:2px;'>管理画面</h2>
<hr class='kk-divider'>
""", unsafe_allow_html=True)
tabs = st.tabs(["📊 ダッシュボード", "🗃️ アセット管理", "🤖 AIタグ確認", "⬆️ アップロード",
                "👥 権限管理", "🔍 検索分析"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1: Dashboard
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    total_assets = len(assets)
    total_storage = sum(a["size_mb"] for a in assets)
    total_downloads = sum(a["downloads"] for a in assets)
    total_views = sum(a["views"] for a in assets)
    restricted_count = sum(1 for a in assets if a["restricted"])

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("総アセット数", f"{total_assets:,} 件")
    c2.metric("ストレージ使用量", f"{total_storage/1024:.1f} GB", "空き: 84.2 GB")
    c3.metric("累計ダウンロード", f"{total_downloads:,}")
    c4.metric("累計閲覧数", f"{total_views:,}")
    c5.metric("DL制限アセット", f"{restricted_count} 件")

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### カテゴリ別アセット数")
        cat_counts = {}
        for a in assets:
            cat_counts[a["category"]] = cat_counts.get(a["category"], 0) + 1
        fig = px.bar(
            x=list(cat_counts.keys()), y=list(cat_counts.values()),
            labels={"x": "カテゴリ", "y": "件数"},
            color_discrete_sequence=["#0170B9", "#3393cc", "#66b0de", "#99ccea",
                                     "#cce5f5", "#e8f3fb", "#015ea0"],
        )
        fig.update_layout(showlegend=False, height=300, margin=dict(t=10, b=10),
                          plot_bgcolor="#fff", paper_bgcolor="#fff",
                          font=dict(family="Noto Sans JP, sans-serif", color="#3a3a3a"))
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown("#### 過去30日 日別ダウンロード数")
        dates = [datetime.today() - timedelta(days=i) for i in range(30, 0, -1)]
        dl_vals = [random.randint(5, 80) for _ in dates]
        df_dl = pd.DataFrame({"日付": dates, "ダウンロード数": dl_vals})
        fig2 = px.line(df_dl, x="日付", y="ダウンロード数", markers=False,
                       color_discrete_sequence=["#0170B9"])
        fig2.update_layout(height=300, margin=dict(t=10, b=10),
                           plot_bgcolor="#fff", paper_bgcolor="#fff",
                           font=dict(family="Noto Sans JP, sans-serif", color="#3a3a3a"))
        st.plotly_chart(fig2, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("#### ストレージ使用状況（フォーマット別）")
        fmt_counts = {}
        for a in assets:
            fmt_counts[a["format"]] = fmt_counts.get(a["format"], 0) + a["size_mb"]
        fig3 = px.pie(
            names=list(fmt_counts.keys()),
            values=[round(v, 1) for v in fmt_counts.values()],
            hole=0.4,
            color_discrete_sequence=["#0170B9", "#3393cc", "#66b0de", "#cce5f5"],
        )
        fig3.update_layout(height=280, margin=dict(t=10, b=10),
                           paper_bgcolor="#fff",
                           font=dict(family="Noto Sans JP, sans-serif", color="#3a3a3a"))
        st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        st.markdown("#### 最近アップロードされた素材（直近5件）")
        recent = sorted(assets, key=lambda a: a["upload_date"], reverse=True)[:5]
        df_recent = pd.DataFrame([{
            "ID": a["id"], "タイトル": a["title"][:20],
            "カテゴリ": a["category"],
            "アップロード日": a["upload_date"].strftime("%Y-%m-%d"),
            "担当": a["uploader"],
        } for a in recent])
        st.dataframe(df_recent, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2: Asset management
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown("#### アセット一覧・管理")

    # Filters
    fc1, fc2, fc3 = st.columns([2, 2, 2])
    with fc1:
        filter_cat = st.multiselect("カテゴリ絞込", sorted(set(a["category"] for a in assets)),
                                    key="admin_cat")
    with fc2:
        filter_dl = st.checkbox("DL制限のみ表示", key="admin_restricted")
    with fc3:
        sort_col = st.selectbox("並び順", ["upload_date", "downloads", "size_mb", "views"],
                                key="admin_sort")

    view_assets = assets
    if filter_cat:
        view_assets = [a for a in view_assets if a["category"] in filter_cat]
    if filter_dl:
        view_assets = [a for a in view_assets if a["restricted"]]
    view_assets = sorted(view_assets, key=lambda a: a[sort_col], reverse=True)

    df_all = pd.DataFrame([{
        "ID": a["id"],
        "タイトル": a["title"],
        "カテゴリ": a["category"],
        "タグ": "、".join(a["tags"]),
        "DL数": a["downloads"],
        "閲覧数": a["views"],
        "サイズ(MB)": a["size_mb"],
        "形式": a["format"],
        "DL制限": "⚠️" if a["restricted"] else "",
        "アップロード日": a["upload_date"].strftime("%Y-%m-%d"),
        "担当": a["uploader"],
    } for a in view_assets])

    st.dataframe(df_all, use_container_width=True, hide_index=True, height=400)

    # Duplicate detection mock
    st.markdown("#### 🔍 重複画像の検出（デモ）")
    dup_pairs = [
        ("IMG0003", "IMG0021", 0.94),
        ("IMG0011", "IMG0038", 0.87),
        ("IMG0007", "IMG0042", 0.82),
    ]
    dup_df = pd.DataFrame(dup_pairs, columns=["アセットA", "アセットB", "類似度"])
    st.dataframe(dup_df, use_container_width=True, hide_index=True)
    st.caption("類似度 0.80 以上のペアを自動検出 — 要確認・削除判断はメニューから")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3: AI Tagging
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown("#### 🤖 AI自動タグ付け確認")
    st.info("画像アップロード時に AI がタグを自動付与します。信頼度 80% 未満のタグはレビュー待ちとなります。")

    sample_ai = [
        {"ID": "IMG0001", "自動タグ": "ナチュラル, ウッド調, 植物, 広々", "信頼度": 0.95, "ステータス": "✅ 承認済"},
        {"ID": "IMG0012", "自動タグ": "モダン, グレー系, 高級感",         "信頼度": 0.88, "ステータス": "✅ 承認済"},
        {"ID": "IMG0025", "自動タグ": "コンパクト, ウッド調",              "信頼度": 0.74, "ステータス": "⚠️ レビュー待ち"},
        {"ID": "IMG0033", "自動タグ": "ダーク系, スタイリッシュ, 収納重視","信頼度": 0.91, "ステータス": "✅ 承認済"},
        {"ID": "IMG0041", "自動タグ": "カラフル, 安全設計",               "信頼度": 0.67, "ステータス": "❌ 要修正"},
    ]
    ai_df = pd.DataFrame(sample_ai)
    st.dataframe(ai_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("#### シノニム辞書 管理")
    syn_rows = []
    for canonical, syns in SYNONYMS.items():
        syn_rows.append({"正規タグ": canonical, "同義語": "、".join(syns)})
    syn_df = pd.DataFrame(syn_rows)
    st.dataframe(syn_df, use_container_width=True, hide_index=True)

    new_canonical = st.text_input("新しい正規タグ", key="syn_canon")
    new_syns = st.text_input("同義語（カンマ区切り）", key="syn_syns")
    if st.button("シノニムを追加", type="primary"):
        if new_canonical and new_syns:
            st.success(f"✅ 「{new_canonical}」→ {new_syns} を追加しました（デモ）")
        else:
            st.warning("正規タグと同義語を入力してください")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4: Upload
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown("#### ⬆️ 新規アセットのアップロード")

    uc1, uc2 = st.columns(2)
    with uc1:
        uploaded_file = st.file_uploader(
            "ファイルを選択（JPEG / PNG / WebP / PDF）",
            type=["jpg", "jpeg", "png", "webp", "pdf"],
            accept_multiple_files=True,
        )
    with uc2:
        upload_cat = st.selectbox("カテゴリ", sorted(set(a["category"] for a in assets)))
        upload_restricted = st.checkbox("ダウンロード禁止設定")
        upload_project = st.text_input("案件紐付け（案件コード）", placeholder="例: PRJ-2024-081")

    if uploaded_file:
        st.success(f"✅ {len(uploaded_file)} ファイルを受け付けました。AI自動タグ付け処理中…")

        st.markdown("**🤖 AI タグ付け結果（プレビュー）**")
        mock_result = pd.DataFrame([{
            "ファイル名": f.name,
            "サイズ": f"{round(len(f.read())/1024, 1)} KB",
            "検出タグ": "ナチュラル, ウッド調, 広々",
            "信頼度": "92%",
            "WebP変換": "✅ 完了",
            "最適化後サイズ": f"{round(len(f.read())/1024*0.6, 1)} KB",
        } for f in uploaded_file])
        st.dataframe(mock_result, use_container_width=True, hide_index=True)

        if st.button("タグを確定して登録", type="primary"):
            st.success("✅ アセットを登録しました（デモ）")
    else:
        st.info("ファイルをドラッグ&ドロップするか、クリックして選択してください")

    st.divider()
    st.markdown("#### 🔄 提案書・資料の添付")
    st.file_uploader("提案書 PDF をアップロード", type=["pdf"], key="proposal_upload")
    proposal_summary = st.checkbox("AIによる要約を自動生成する（GPT連携 ※本番環境）")
    if proposal_summary:
        st.info("本番環境では AI が PDF を解析し、3行要約を自動生成します（デモでは省略）")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5: User management
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown("#### 👥 パートナー企業 権限管理")

    users_df = pd.DataFrame([
        {"企業名": "アルファデザイン株式会社", "ID": "partner_demo", "権限": "一般",
         "DL制限": "なし", "最終ログイン": "2026-03-18 14:32", "ステータス": "✅ 有効"},
        {"企業名": "ベータインテリア", "ID": "beta_int",    "権限": "一般",
         "DL制限": "あり", "最終ログイン": "2026-03-10 09:05", "ステータス": "✅ 有効"},
        {"企業名": "ガンマリノベーション", "ID": "gamma_rv", "権限": "プレミアム",
         "DL制限": "なし", "最終ログイン": "2026-03-17 17:48", "ステータス": "✅ 有効"},
        {"企業名": "デルタ不動産", "ID": "delta_re",        "権限": "閲覧のみ",
         "DL制限": "全て", "最終ログイン": "2026-02-28 11:20", "ステータス": "⚠️ 要確認"},
    ])
    st.dataframe(users_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("#### 新規アカウント招待")
    nc1, nc2 = st.columns(2)
    with nc1:
        new_company = st.text_input("企業名")
        new_email = st.text_input("担当者メールアドレス")
    with nc2:
        new_role = st.selectbox("権限", ["一般", "プレミアム", "閲覧のみ"])
        new_dl_restrict = st.checkbox("ダウンロード禁止設定（初期）")
    if st.button("招待メールを送信", type="primary"):
        if new_company and new_email:
            st.success(f"✅ {new_company} ({new_email}) に招待メールを送信しました（デモ）")
        else:
            st.warning("企業名とメールアドレスを入力してください")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6: Search analytics
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown("#### 🔍 検索クエリ分析")

    # Keyword ranking
    kw_rank = pd.DataFrame([
        {"キーワード": "ソファ",     "検索回数": 143, "ヒット率": "89%", "トレンド": "📈"},
        {"キーワード": "ナチュラル", "検索回数": 112, "ヒット率": "95%", "トレンド": "→"},
        {"キーワード": "ウッド調",   "検索回数":  98, "ヒット率": "91%", "トレンド": "📈"},
        {"キーワード": "オフィス",   "検索回数":  87, "ヒット率": "85%", "トレンド": "→"},
        {"キーワード": "植物",       "検索回数":  76, "ヒット率": "88%", "トレンド": "📈"},
        {"キーワード": "広々",       "検索回数":  61, "ヒット率": "72%", "トレンド": "📉"},
        {"キーワード": "高級感",     "検索回数":  55, "ヒット率": "90%", "トレンド": "→"},
        {"キーワード": "収納重視",   "検索回数":  44, "ヒット率": "68%", "トレンド": "📈"},
    ])
    sa1, sa2 = st.columns(2)
    with sa1:
        st.markdown("##### 検索キーワード ランキング（直近30日）")
        st.dataframe(kw_rank, use_container_width=True, hide_index=True)
    with sa2:
        fig_kw = px.bar(kw_rank, x="検索回数", y="キーワード", orientation="h",
                        color="検索回数",
                        color_continuous_scale=[[0, "#cce5f5"], [0.5, "#3393cc"], [1, "#0170B9"]])
        fig_kw.update_layout(showlegend=False, height=320, margin=dict(t=10),
                             plot_bgcolor="#fff", paper_bgcolor="#fff",
                             font=dict(family="Noto Sans JP, sans-serif", color="#3a3a3a"))
        st.plotly_chart(fig_kw, use_container_width=True)

    st.divider()
    st.markdown("##### ⚠️ 未ヒットキーワード（要対応）")
    no_hit_df = pd.DataFrame([
        {"キーワード": "エコ素材",   "検索日": "2026-03-15", "検索ユーザー": "アルファデザイン株式会社"},
        {"キーワード": "ペット対応", "検索日": "2026-03-14", "検索ユーザー": "ベータインテリア"},
        {"キーワード": "防音",       "検索日": "2026-03-12", "検索ユーザー": "ガンマリノベーション"},
    ])
    st.dataframe(no_hit_df, use_container_width=True, hide_index=True)
    st.caption("未ヒットキーワードは素材追加・シノニム設定の参考にご活用ください")

    st.divider()
    st.markdown("##### アクティビティログ（直近）")
    log_df = pd.DataFrame([
        {"日時": "2026-03-19 10:41", "ユーザー": "partner_demo", "操作": "ダウンロード", "対象": "IMG0023"},
        {"日時": "2026-03-19 09:55", "ユーザー": "gamma_rv",     "操作": "閲覧",         "対象": "IMG0011"},
        {"日時": "2026-03-18 17:30", "ユーザー": "beta_int",     "操作": "検索",         "対象": "「ウッド調」"},
        {"日時": "2026-03-18 14:32", "ユーザー": "partner_demo", "操作": "ログイン",     "対象": "—"},
        {"日時": "2026-03-18 11:10", "ユーザー": "admin",        "操作": "アップロード", "対象": "IMG0050"},
    ])
    st.dataframe(log_df, use_container_width=True, hide_index=True)
