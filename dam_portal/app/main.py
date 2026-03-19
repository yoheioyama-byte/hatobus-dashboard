"""
DAM Portal - Login page
"""

import streamlit as st
from utils.data import DEMO_USERS

st.set_page_config(
    page_title="DAMポータル | ログイン",
    page_icon="🗂️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Hide sidebar on login page
st.markdown("""
<style>
[data-testid="stSidebar"] { display: none; }
[data-testid="collapsedControl"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ─── Session state init ───────────────────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None

# ─── Already logged in → redirect ────────────────────────────────────────────
if st.session_state.authenticated:
    st.switch_page("pages/1_ギャラリー.py")

# ─── Login UI ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center; padding: 3rem 0 1.5rem 0;'>
  <div style='font-size:3rem;'>🗂️</div>
  <h1 style='font-size:1.8rem; color:#1a1a2e; margin:0.3rem 0 0.2rem 0;'>
    DAMポータル
  </h1>
  <p style='color:#666; font-size:0.9rem; margin:0;'>
    デジタルアセットマネジメント — パートナー向け素材共有サービス
  </p>
</div>
""", unsafe_allow_html=True)

col_l, col_c, col_r = st.columns([1, 2, 1])
with col_c:
    with st.form("login_form"):
        st.markdown("#### ログイン")
        username = st.text_input("ユーザーID", placeholder="例: partner_demo")
        password = st.text_input("パスワード", type="password")
        submitted = st.form_submit_button("ログイン", use_container_width=True, type="primary")

    if submitted:
        user_info = DEMO_USERS.get(username)
        if user_info and user_info["password"] == password:
            st.session_state.authenticated = True
            st.session_state.user = {
                "id": username,
                "company": user_info["company"],
                "role": user_info["role"],
            }
            st.switch_page("pages/1_ギャラリー.py")
        else:
            st.error("ユーザーIDまたはパスワードが正しくありません")

    st.markdown("""
    <div style='background:#f8f9fa; border-radius:8px; padding:0.75rem 1rem; margin-top:1rem;
                font-size:0.8rem; color:#555;'>
    <b>デモ用アカウント</b><br>
    パートナー：<code>partner_demo</code> / <code>demo1234</code><br>
    管理者：<code>admin</code> / <code>admin999</code>
    </div>
    """, unsafe_allow_html=True)
