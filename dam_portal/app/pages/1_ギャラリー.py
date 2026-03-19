"""
DAM Portal - Gallery & Search page (Pinterest-style)
"""

import base64
import streamlit as st
import streamlit.components.v1 as components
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

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Hide Streamlit top decoration */
#MainMenu, footer, header { visibility: hidden; }

/* Tag badge */
.tag-badge {
    display: inline-block;
    background: #e8f0fe;
    color: #3c5aab;
    border-radius: 12px;
    padding: 1px 9px;
    font-size: 0.7rem;
    margin: 1px 2px;
}
.tag-badge.ai {
    background: #fce8e6;
    color: #c0392b;
}
.tag-badge.restricted {
    background: #fff3e0;
    color: #e65100;
}

/* Card */
.asset-card {
    border: 1px solid #e0e0e0;
    border-radius: 10px;
    padding: 0;
    overflow: hidden;
    background: #fff;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    transition: box-shadow 0.2s;
    margin-bottom: 12px;
}
.asset-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.12); }
.card-meta { padding: 8px 10px 10px 10px; }
.card-title { font-size: 0.82rem; font-weight: 600; color: #1a1a2e; margin-bottom: 4px; }
.card-stats { font-size: 0.72rem; color: #888; margin-top: 4px; }

/* Keyword highlight */
.kw-hit { background: #fff176; border-radius:3px; padding: 0 2px; }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar nav ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"**🗂️ DAMポータル**")
    st.caption(f"ログイン中: {user['company']}")
    st.divider()
    st.page_link("pages/1_ギャラリー.py", label="📷 ギャラリー")
    if user["role"] == "admin":
        st.page_link("pages/2_管理画面.py", label="⚙️ 管理画面")
    st.divider()
    if st.button("ログアウト", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user = None
        st.switch_page("main.py")

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("## 📷 素材ギャラリー")

# ─── Search & Filter ──────────────────────────────────────────────────────────
col_search, col_sort = st.columns([4, 1])
with col_search:
    query = st.text_input("🔍 キーワード検索", placeholder="例：ソファ、ナチュラル、オフィス …",
                          label_visibility="collapsed")
with col_sort:
    sort_by = st.selectbox("並び順", ["新着順", "ダウンロード数", "閲覧数"],
                           label_visibility="collapsed")

col_cat, col_tag, col_fmt = st.columns([2, 3, 1])
with col_cat:
    all_cats = sorted(set(a["category"] for a in assets))
    sel_cats = st.multiselect("カテゴリ", all_cats, placeholder="すべて")
with col_tag:
    all_tags = sorted(set(t for a in assets for t in a["tags"]))
    sel_tags = st.multiselect("タグ", all_tags, placeholder="すべてのタグ")
with col_fmt:
    sel_restricted = st.checkbox("制限付きを除外", value=True)

# ─── Synonym expansion ────────────────────────────────────────────────────────
expanded_keywords: list[str] = []
synonym_info: str = ""
if query:
    base_kws = [q.strip() for q in query.split() if q.strip()]
    for kw in base_kws:
        expanded_keywords.append(kw)
        # Look for synonyms
        for canonical, syns in SYNONYMS.items():
            if kw in syns or kw == canonical:
                for s in ([canonical] + syns):
                    if s not in expanded_keywords:
                        expanded_keywords.append(s)
    if len(expanded_keywords) > len(base_kws):
        synonym_info = "、".join(expanded_keywords)

if synonym_info:
    st.info(f"🔄 シノニム展開: **{synonym_info}** で検索しています")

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
        haystack = (a["title"] + " " + a["category"] + " " + " ".join(a["tags"]) + " " + a["item"]).lower()
        return any(kw.lower() in haystack for kw in expanded_keywords)
    filtered = [a for a in filtered if matches(a)]

# Sort
if sort_by == "ダウンロード数":
    filtered = sorted(filtered, key=lambda a: a["downloads"], reverse=True)
elif sort_by == "閲覧数":
    filtered = sorted(filtered, key=lambda a: a["views"], reverse=True)
else:
    filtered = sorted(filtered, key=lambda a: a["upload_date"], reverse=True)

# ─── Result count ─────────────────────────────────────────────────────────────
c1, c2 = st.columns([3, 1])
with c1:
    st.caption(f"**{len(filtered)}件** の素材が見つかりました（全{len(assets)}件中）")
with c2:
    cols_n = st.selectbox("列数", [3, 4, 5], index=1, label_visibility="collapsed")

st.divider()

# ─── Gallery grid ─────────────────────────────────────────────────────────────
if not filtered:
    st.warning("該当する素材が見つかりませんでした。検索条件を変えてお試しください。")
    if query:
        st.markdown("**未ヒットキーワード（管理者に通知済み）：** " + query)
else:
    cols = st.columns(cols_n)
    for idx, asset in enumerate(filtered):
        with cols[idx % cols_n]:
            # Image
            b64 = asset["_b64"]
            restrict_badge = '<span class="tag-badge restricted">⚠️ DL制限</span>' if asset["restricted"] else ""
            tag_html = "".join(
                f'<span class="tag-badge ai">🤖 {t}</span>' for t in asset["tags"][:3]
            )

            card_html = f"""
            <div class="asset-card">
              <img src="data:image/png;base64,{b64}"
                   style="width:100%; display:block;" />
              <div class="card-meta">
                <div class="card-title">{asset['title']}</div>
                <div>{tag_html}{restrict_badge}</div>
                <div class="card-stats">
                  👁 {asset['views']}　⬇ {asset['downloads']}
                  📁 {asset['size_mb']} MB　{asset['format']}
                </div>
              </div>
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)

            with st.expander("詳細・ダウンロード"):
                st.markdown(f"**ID:** `{asset['id']}`")
                st.markdown(f"**カテゴリ:** {asset['category']} / **素材名:** {asset['item']}")
                st.markdown(f"**アップロード:** {asset['upload_date'].strftime('%Y-%m-%d')}　"
                            f"**担当:** {asset['uploader']}")
                st.markdown(f"**解像度:** {asset['img_width']}×{asset['img_height']} px")
                st.markdown(f"**AIタグ信頼度:** {asset['ai_confidence']*100:.0f}%")

                all_asset_tags = asset["tags"]
                st.markdown("**タグ:** " + "　".join(f"`{t}`" for t in all_asset_tags))

                if asset["restricted"]:
                    st.warning("このファイルはダウンロード制限が設定されています。")
                else:
                    img_bytes = base64.b64decode(asset["_b64"])
                    st.download_button(
                        label="⬇️ ダウンロード",
                        data=img_bytes,
                        file_name=f"{asset['id']}.png",
                        mime="image/png",
                        use_container_width=True,
                    )

# ─── Footer: no-hit keyword notice ───────────────────────────────────────────
if query and not filtered:
    st.markdown("---")
    st.markdown(f"""
    <div style='background:#fff3e0;border-radius:8px;padding:1rem;'>
    <b>🔍 検索サジェスト</b>: 「{query}」に関連する素材が見つかりませんでした。<br>
    このキーワードは管理者に記録されます（未ヒットキーワード分析機能）。<br>
    <b>関連キーワード候補:</b> ナチュラル、モダン、シンプル、高級感
    </div>
    """, unsafe_allow_html=True)
