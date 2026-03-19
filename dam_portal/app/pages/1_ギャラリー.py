"""
DAM Portal - Gallery & Search page  (KOKUYO brand)
"""

import base64
import streamlit as st
from utils.data import get_assets, SYNONYMS

st.set_page_config(
    page_title="DAMポータル | ギャラリー",
    page_icon="🗂️",
    layout="wide",
)

# ─── Auth guard ───────────────────────────────────────────────────────────────
if not st.session_state.get("authenticated"):
    st.warning("ログインが必要です")
    st.stop()

user = st.session_state.user
assets = get_assets()

# ─── KOKUYO Brand CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
#MainMenu, footer, header { visibility: hidden; }

html, body, [class*="css"] {
    font-family: 'Noto Sans JP', 'Hiragino Sans', 'Yu Gothic UI', sans-serif;
    color: #3a3a3a;
    background: #f5f5f5;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #fff !important;
    border-right: 1px solid #e5e5e5;
}
[data-testid="stSidebar"] .stButton > button {
    border-radius: 2px !important;
    border: 1px solid #d0d0d0 !important;
    color: #3a3a3a !important;
    font-size: 0.82rem;
}

/* Primary button */
div.stButton > button[kind="primary"],
div.stDownloadButton > button {
    background-color: #0170B9 !important;
    border: none !important;
    color: #fff !important;
    border-radius: 2px !important;
    font-weight: 600;
    letter-spacing: 0.04em;
}
div.stButton > button[kind="primary"]:hover,
div.stDownloadButton > button:hover {
    background-color: #015ea0 !important;
}

/* Multiselect pills */
span[data-baseweb="tag"] {
    background-color: #e8f3fb !important;
    color: #0170B9 !important;
    border-radius: 2px !important;
}

/* Tag badges */
.kk-tag {
    display: inline-block;
    background: #e8f3fb;
    color: #0170B9;
    border-radius: 2px;
    padding: 1px 8px;
    font-size: 0.68rem;
    margin: 1px 2px 1px 0;
    font-weight: 500;
    letter-spacing: 0.03em;
}
.kk-tag-ai {
    background: #fff3e0;
    color: #b85c00;
}
.kk-tag-restrict {
    background: #fdecea;
    color: #b71c1c;
}

/* Asset card */
.kk-card {
    background: #fff;
    border: 1px solid #e5e5e5;
    border-radius: 0;
    overflow: hidden;
    margin-bottom: 12px;
}
.kk-card:hover { border-color: #0170B9; }
.kk-card-meta { padding: 8px 10px 10px; }
.kk-card-id   { font-size:0.68rem; color:#aaa; margin-bottom:2px; font-family:monospace; }
.kk-card-title{ font-size:0.82rem; font-weight:600; color:#111; margin-bottom:4px;
                 white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.kk-card-stat { font-size:0.7rem; color:#888; margin-top:4px; }

/* Section divider */
.kk-divider {
    border: none;
    border-top: 2px solid #0170B9;
    margin: 0.5rem 0 1rem;
    width: 2.5rem;
}

/* Info banner */
.kk-info {
    background: #e8f3fb;
    border-left: 3px solid #0170B9;
    padding: 0.6rem 1rem;
    font-size: 0.82rem;
    color: #1a1a2e;
    border-radius: 0 2px 2px 0;
    margin-bottom: 0.8rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Top bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background:#0170B9; padding:0.6rem 1.2rem; margin:-4rem -4rem 1.5rem -4rem;
            display:flex; align-items:center; gap:1.2rem;'>
  <span style='color:#fff; font-size:1.1rem; font-weight:700; letter-spacing:0.12em;'>KOKUYO</span>
  <span style='color:rgba(255,255,255,0.5); font-size:0.75rem;'>|</span>
  <span style='color:rgba(255,255,255,0.9); font-size:0.82rem;'>DAM Portal</span>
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
    if user["role"] == "admin":
        st.page_link("pages/2_管理画面.py", label="⚙️ 管理画面")
    st.divider()
    if st.button("ログアウト", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user = None
        st.switch_page("main.py")

# ─── Page heading ─────────────────────────────────────────────────────────────
st.markdown("""
<h2 style='font-size:1.4rem; font-weight:700; color:#111; margin-bottom:2px;'>素材ギャラリー</h2>
<hr class='kk-divider'>
""", unsafe_allow_html=True)

# ─── Search & Filter bar ──────────────────────────────────────────────────────
col_search, col_sort = st.columns([4, 1])
with col_search:
    query = st.text_input("キーワード検索", placeholder="例：ソファ、ナチュラル、オフィス …",
                          label_visibility="collapsed")
with col_sort:
    sort_by = st.selectbox("並び順", ["新着順", "ダウンロード数", "閲覧数"],
                           label_visibility="collapsed")

col_cat, col_tag, col_fmt = st.columns([2, 3, 1])
with col_cat:
    all_cats = sorted(set(a["category"] for a in assets))
    sel_cats = st.multiselect("カテゴリ", all_cats, placeholder="すべてのカテゴリ")
with col_tag:
    all_tags = sorted(set(t for a in assets for t in a["tags"]))
    sel_tags = st.multiselect("タグ", all_tags, placeholder="すべてのタグ")
with col_fmt:
    sel_restricted = st.checkbox("DL制限を除外", value=True)

# ─── Synonym expansion ────────────────────────────────────────────────────────
expanded_keywords: list[str] = []
synonym_info: str = ""
if query:
    base_kws = [q.strip() for q in query.split() if q.strip()]
    for kw in base_kws:
        expanded_keywords.append(kw)
        for canonical, syns in SYNONYMS.items():
            if kw in syns or kw == canonical:
                for s in ([canonical] + syns):
                    if s not in expanded_keywords:
                        expanded_keywords.append(s)
    if len(expanded_keywords) > len(base_kws):
        synonym_info = "、".join(expanded_keywords)

if synonym_info:
    st.markdown(f"""
    <div class='kk-info'>
    🔄 シノニム展開中：<b>{synonym_info}</b>
    </div>
    """, unsafe_allow_html=True)

# ─── Filtering ────────────────────────────────────────────────────────────────
filtered = assets
if sel_restricted:
    filtered = [a for a in filtered if not a["restricted"]]
if sel_cats:
    filtered = [a for a in filtered if a["category"] in sel_cats]
if sel_tags:
    filtered = [a for a in filtered if any(t in a["tags"] for t in sel_tags)]
if expanded_keywords:
    def matches(a: dict) -> bool:
        haystack = (a["title"] + " " + a["category"] + " " +
                    " ".join(a["tags"]) + " " + a["item"]).lower()
        return any(kw.lower() in haystack for kw in expanded_keywords)
    filtered = [a for a in filtered if matches(a)]

if sort_by == "ダウンロード数":
    filtered = sorted(filtered, key=lambda a: a["downloads"], reverse=True)
elif sort_by == "閲覧数":
    filtered = sorted(filtered, key=lambda a: a["views"], reverse=True)
else:
    filtered = sorted(filtered, key=lambda a: a["upload_date"], reverse=True)

# ─── Result summary ───────────────────────────────────────────────────────────
rc1, rc2 = st.columns([3, 1])
with rc1:
    st.caption(f"**{len(filtered)} 件**の素材が見つかりました（全 {len(assets)} 件中）")
with rc2:
    cols_n = st.selectbox("列数", [3, 4, 5], index=1, label_visibility="collapsed")

st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)

# ─── Gallery grid ─────────────────────────────────────────────────────────────
if not filtered:
    st.markdown("""
    <div style='background:#fff; border:1px solid #e5e5e5; padding:2rem; text-align:center;
                color:#888; font-size:0.9rem;'>
      該当する素材が見つかりませんでした。検索条件を変更してお試しください。
    </div>
    """, unsafe_allow_html=True)
    if query:
        st.markdown(f"""
        <div style='background:#fdecea; border-left:3px solid #b71c1c;
                    padding:0.6rem 1rem; font-size:0.8rem; margin-top:0.5rem;'>
        ⚠️ 未ヒットキーワード「<b>{query}</b>」を記録しました（検索分析に反映）
        </div>
        """, unsafe_allow_html=True)
else:
    cols = st.columns(cols_n)
    for idx, asset in enumerate(filtered):
        with cols[idx % cols_n]:
            b64 = asset["_b64"]
            restrict_badge = '<span class="kk-tag kk-tag-restrict">⚠ DL制限</span>' \
                if asset["restricted"] else ""
            tag_html = "".join(
                f'<span class="kk-tag kk-tag-ai">🤖 {t}</span>' for t in asset["tags"][:3]
            )
            card_html = f"""
            <div class="kk-card">
              <img src="data:image/png;base64,{b64}" style="width:100%; display:block;"/>
              <div class="kk-card-meta">
                <div class="kk-card-id">{asset['id']} · {asset['format']}</div>
                <div class="kk-card-title">{asset['title']}</div>
                <div>{tag_html}{restrict_badge}</div>
                <div class="kk-card-stat">👁 {asset['views']} &nbsp; ⬇ {asset['downloads']} &nbsp; 📁 {asset['size_mb']} MB</div>
              </div>
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)

            with st.expander("詳細・ダウンロード"):
                st.markdown(f"""
                | 項目 | 内容 |
                |------|------|
                | **ID** | `{asset['id']}` |
                | **カテゴリ** | {asset['category']} |
                | **素材** | {asset['item']} |
                | **アップロード** | {asset['upload_date'].strftime('%Y-%m-%d')} |
                | **担当** | {asset['uploader']} |
                | **解像度** | {asset['img_width']} × {asset['img_height']} px |
                | **AIタグ信頼度** | {asset['ai_confidence']*100:.0f}% |
                """)
                tag_str = "　".join(f"`{t}`" for t in asset["tags"])
                st.markdown(f"**タグ:** {tag_str}")

                if asset["restricted"]:
                    st.markdown("""
                    <div style='background:#fdecea; border-left:3px solid #b71c1c;
                                padding:0.5rem 0.8rem; font-size:0.8rem;'>
                    ダウンロード制限が設定されています。
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    img_bytes = base64.b64decode(asset["_b64"])
                    st.download_button(
                        label="⬇️ ダウンロード",
                        data=img_bytes,
                        file_name=f"{asset['id']}.png",
                        mime="image/png",
                        use_container_width=True,
                        type="primary",
                    )
