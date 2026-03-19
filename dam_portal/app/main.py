"""
DAM Portal - Login page  (KOKUYO brand)
"""

import streamlit as st
from utils.data import DEMO_USERS

st.set_page_config(
    page_title="DAMポータル | ログイン",
    page_icon="🗂️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── KOKUYO Brand CSS ─────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"] { display: none; }
[data-testid="collapsedControl"] { display: none; }

/* Global font */
html, body, [class*="css"] {
    font-family: 'Noto Sans JP', 'Hiragino Sans', 'Yu Gothic UI', sans-serif;
    color: #3a3a3a;
}

/* Primary button → Kokuyo Blue */
div[data-testid="stFormSubmitButton"] > button,
div.stButton > button[kind="primary"] {
    background-color: #0170B9 !important;
    border: none !important;
    color: #fff !important;
    font-weight: 600;
    border-radius: 2px !important;
    letter-spacing: 0.05em;
}
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #015ea0 !important;
}

/* Input fields */
input[type="text"], input[type="password"] {
    border-radius: 2px !important;
    border-color: #d0d0d0 !important;
}
input[type="text"]:focus, input[type="password"]:focus {
    border-color: #0170B9 !important;
    box-shadow: 0 0 0 2px rgba(1,112,185,0.15) !important;
}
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

# ─── Top bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style='
    background:#0170B9;
    padding: 0.75rem 2rem;
    margin: -4rem -4rem 0 -4rem;
    display:flex; align-items:center; gap:1rem;
'>
  <span style='
    color:#fff; font-size:1.3rem; font-weight:700; letter-spacing:0.12em;
  '>KOKUYO</span>
  <span style='color:rgba(255,255,255,0.6); font-size:0.85rem;'>
    DAM Portal
  </span>
</div>
""", unsafe_allow_html=True)

# ─── Login card ───────────────────────────────────────────────────────────────
st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)

col_l, col_c, col_r = st.columns([1, 2, 1])
with col_c:
    st.markdown("""
    <div style='text-align:center; margin-bottom:1.8rem;'>
      <div style='font-size:0.8rem; color:#0170B9; font-weight:600;
                  letter-spacing:0.15em; text-transform:uppercase;
                  margin-bottom:0.4rem;'>
        Digital Asset Management
      </div>
      <h2 style='font-size:1.5rem; color:#111; font-weight:700; margin:0;'>
        パートナー向け素材共有サービス
      </h2>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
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
    <div style='background:#f5f5f5; border-left:3px solid #0170B9;
                padding:0.75rem 1rem; margin-top:1.2rem;
                font-size:0.78rem; color:#555;'>
    <b>デモ用アカウント</b><br>
    パートナー：<code>partner_demo</code> / <code>demo1234</code><br>
    管理者：<code>admin</code> / <code>admin999</code>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div style='text-align:center; margin-top:3rem; font-size:0.72rem; color:#aaa;
            border-top:1px solid #e5e5e5; padding-top:1rem;'>
  &copy; KOKUYO Co., Ltd. — 社内システム・無断転用禁止
</div>
""", unsafe_allow_html=True)
