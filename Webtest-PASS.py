import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from streamlit_gsheets import GSheetsConnection
import random
import smtplib
from email.mime.text import MIMEText
import unicodedata  # Thư viện xóa dấu tiếng Việt
import time         # Thư viện điều khiển thời gian chờ
import html

# ==========================================
# CẤU HÌNH TRANG
# ==========================================
st.set_page_config(
    layout="wide",
    page_title="IMMLab · Onsite Agenda",
    page_icon="🧪",
    initial_sidebar_state="collapsed",
)

# ==========================================
# HỆ THỐNG GIAO DIỆN (MODERN LAB DARK THEME)
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* --- Nền tổng thể & Typography --- */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    }

    .stApp {
        background-color: #0B1120 !important;
        background-image:
            radial-gradient(at 12% 0%, rgba(14, 165, 233, 0.13) 0px, transparent 42%),
            radial-gradient(at 88% 8%, rgba(99, 102, 241, 0.10) 0px, transparent 38%);
        color: #F1F5F9 !important;
    }

    /* Ẩn bớt thành phần thừa của Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1120px !important;
        padding-top: 2.2rem !important;
        padding-bottom: 3rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
    }

    /* --- Header / Hero Banner --- */
    .imm-hero {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        background: linear-gradient(135deg, rgba(17, 24, 39, 0.92), rgba(15, 23, 42, 0.85));
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 18px;
        padding: 22px 26px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px -12px rgba(2, 6, 23, 0.65);
    }

    .imm-brand-row {
        display: flex;
        align-items: center;
        gap: 14px;
    }

    .imm-logo {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        background: linear-gradient(135deg, #0EA5E9 0%, #6366F1 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 6px 18px rgba(14, 165, 233, 0.32);
    }

    .imm-kicker {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #38BDF8;
        margin-bottom: 3px;
    }

    .imm-title {
        font-size: 24px;
        font-weight: 800;
        color: #F8FAFC;
        line-height: 1.2;
        margin: 0;
        letter-spacing: -0.02em;
    }

    .imm-subtitle {
        font-size: 13.5px;
        color: #94A3B8;
        margin-top: 4px;
    }

    .imm-hero-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
    }

    .imm-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 14px;
        border-radius: 999px;
        font-size: 12.5px;
        font-weight: 600;
        border: 1px solid rgba(148, 163, 184, 0.2);
        background: rgba(30, 41, 59, 0.72);
        color: #E2E8F0;
    }

    .imm-pill-open {
        background: rgba(16, 185, 129, 0.14);
        border-color: rgba(16, 185, 129, 0.4);
        color: #6EE7B7;
    }

    .imm-pill-closed {
        background: rgba(245, 158, 11, 0.14);
        border-color: rgba(245, 158, 11, 0.38);
        color: #FCD34D;
    }

    .imm-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
    }
    .imm-dot-open { background: #10B981; box-shadow: 0 0 8px #10B981; }
    .imm-dot-closed { background: #F59E0B; box-shadow: 0 0 8px #F59E0B; }

    /* --- Card Container (Form & Section) --- */
    div[data-testid="stForm"],
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 24, 39, 0.86) !important;
        border: 1px solid rgba(148, 163, 184, 0.16) !important;
        border-radius: 16px !important;
        padding: 22px 24px !important;
        box-shadow: 0 8px 26px -10px rgba(2, 6, 23, 0.55) !important;
    }

    .imm-section-title {
        font-size: 18px;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 4px 0;
        letter-spacing: -0.01em;
    }

    .imm-section-desc {
        font-size: 13.5px;
        color: #94A3B8;
        margin: 0 0 16px 0;
    }

    /* --- Login Card Header --- */
    .imm-login-header {
        text-align: center;
        padding: 4px 0 14px 0;
    }
    .imm-login-icon {
        width: 46px;
        height: 46px;
        margin: 0 auto 12px auto;
        border-radius: 12px;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.28);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
    }
    .imm-login-title {
        font-size: 20px;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0;
    }
    .imm-login-sub {
        font-size: 13px;
        color: #94A3B8;
        margin-top: 5px;
    }
    .imm-login-hint {
        text-align: center;
        font-size: 12px;
        color: #64748B;
        margin-top: 10px;
    }

    /* --- User Profile Bar --- */
    .imm-profile-card {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 10px 16px;
        background: rgba(17, 24, 39, 0.82);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
    }
    .imm-avatar {
        width: 40px;
        height: 40px;
        border-radius: 11px;
        background: linear-gradient(135deg, #0284C7, #4F46E5);
        color: #FFFFFF;
        font-weight: 700;
        font-size: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .imm-user-name {
        font-size: 15px;
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.25;
    }
    .imm-role-badge {
        display: inline-block;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        margin-top: 2px;
    }
    .imm-role-admin {
        background: rgba(99, 102, 241, 0.2);
        color: #A5B4FC;
        border: 1px solid rgba(99, 102, 241, 0.35);
    }
    .imm-role-member {
        background: rgba(56, 189, 248, 0.14);
        color: #7DD3FC;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }

    /* --- KPI Cards --- */
    .imm-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 14px;
        margin: 14px 0 20px 0;
    }
    .imm-kpi-card {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 14px;
        padding: 15px 18px;
    }
    .imm-kpi-label {
        font-size: 12px;
        font-weight: 500;
        color: #94A3B8;
        margin-bottom: 6px;
    }
    .imm-kpi-value {
        font-size: 20px;
        font-weight: 700;
        color: #F8FAFC;
        letter-spacing: -0.02em;
    }
    .imm-kpi-sub {
        font-size: 11.5px;
        color: #64748B;
        margin-top: 4px;
    }

    /* --- Status Callout Banners --- */
    .imm-banner {
        border-radius: 12px;
        padding: 13px 16px;
        font-size: 13.5px;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 8px 0 16px 0;
    }
    .imm-banner-open {
        background: rgba(16, 185, 129, 0.10);
        border: 1px solid rgba(16, 185, 129, 0.30);
        color: #A7F3D0;
    }
    .imm-banner-closed {
        background: rgba(245, 158, 11, 0.10);
        border: 1px solid rgba(245, 158, 11, 0.30);
        color: #FDE68A;
    }

    /* --- Day Checkbox Tiles --- */
    .imm-day-date {
        text-align: center;
        font-size: 11.5px;
        color: #64748B;
        margin-top: -6px;
        margin-bottom: 6px;
    }

    div[data-testid="stCheckbox"] {
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 12px;
        padding: 12px 10px;
        display: flex;
        justify-content: center;
        transition: all 0.15s ease;
    }
    div[data-testid="stCheckbox"]:hover {
        border-color: rgba(56, 189, 248, 0.55);
        background: rgba(30, 41, 59, 0.9);
    }
    div[data-testid="stCheckbox"] label p {
        font-weight: 600 !important;
        font-size: 13.5px !important;
        color: #E2E8F0 !important;
    }

    /* --- Inputs & Selectboxes --- */
    div[data-testid="stTextInput"] input {
        background-color: rgba(15, 23, 42, 0.9) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
        padding: 0.65rem 0.85rem !important;
        font-size: 14px !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18) !important;
    }
    div[data-testid="stTextInput"] label p,
    div[data-testid="stSelectbox"] label p {
        color: #CBD5E1 !important;
        font-weight: 500 !important;
        font-size: 13.5px !important;
    }

    div[data-testid="stSelectbox"] > div > div {
        background-color: rgba(15, 23, 42, 0.9) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 10px !important;
    }

    /* --- Buttons --- */
    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 0.58rem 1.25rem !important;
        transition: all 0.18s ease !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        background-color: rgba(30, 41, 59, 0.85) !important;
        color: #F1F5F9 !important;
    }
    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        border-color: rgba(56, 189, 248, 0.55) !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
    }

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
        background: linear-gradient(135deg, #0EA5E9 0%, #6366F1 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 18px -6px rgba(14, 165, 233, 0.55) !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"]:hover {
        box-shadow: 0 10px 24px -6px rgba(14, 165, 233, 0.72) !important;
        filter: brightness(1.06);
    }

    /* --- Tabs --- */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        font-size: 14px !important;
        color: #94A3B8 !important;
        padding: 10px 16px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38BDF8 !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #38BDF8 !important;
    }

    /* --- Bảng căn giữa --- */
    [data-testid="stTable"] table { width: 100% !important; table-layout: fixed !important; }
    [data-testid="stTable"] th, [data-testid="stTable"] td {
        text-align: center !important;
        vertical-align: middle !important;
        word-wrap: break-word !important;
    }
    [data-testid="stTable"] th {
        background-color: #1E2530 !important;
        color: #FFFFFF !important;
    }

    /* --- Divider --- */
    hr {
        border-color: rgba(148, 163, 184, 0.14) !important;
        margin: 1.5rem 0 !important;
    }

    /* --- Footer --- */
    .imm-footer {
        text-align: center;
        font-size: 12px;
        color: #64748B;
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(148, 163, 184, 0.1);
    }

    /* --- Responsive Mobile --- */
    @media (max-width: 640px) {
        .imm-hero { padding: 18px; }
        .imm-title { font-size: 20px; }
        .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# KHỞI TẠO BỘ NHỚ VÀ HÀM PHỤ TRỢ
# ==========================================
DAYS = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ Nhật"]

if "logged_in_name" not in st.session_state:
    st.session_state.logged_in_name = None
    st.session_state.is_admin = False

def tao_username(ten):
    """Hàm tự động tạo Username từ Họ Tên (Xóa dấu, viết thường, bỏ khoảng trắng)"""
    if pd.isna(ten) or str(ten).strip() == "":
        return ""
    ten = str(ten).replace('Đ', 'd').replace('đ', 'd')
    ten = unicodedata.normalize('NFKD', ten).encode('ASCII', 'ignore').decode('utf-8')
    return ten.lower().replace(" ", "")

def lay_initials(ten):
    """Tạo chữ cái đại diện avatar từ họ tên"""
    parts = str(ten).strip().split()
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()

def tinh_tuan_muc_tieu(now_dt):
    """Tính ngày Thứ 2 - Chủ Nhật cho tuần đăng ký tiếp theo"""
    if now_dt.weekday() == 6:
        target_monday = now_dt + timedelta(days=1)
    else:
        target_monday = now_dt - timedelta(days=now_dt.weekday())
    target_sunday = target_monday + timedelta(days=6)
    return target_monday, target_sunday, f"{target_monday.strftime('%d/%m')} - {target_sunday.strftime('%d/%m')}"

# ==========================================
# KẾT NỐI GOOGLE SHEETS
# ==========================================
conn_agenda = st.connection("gsheets_agenda", type=GSheetsConnection)
conn_accounts = st.connection("gsheets_accounts", type=GSheetsConnection)

df_current = conn_agenda.read(worksheet="Lab Check-in Schedule", ttl="10m")
df_accounts = conn_accounts.read(worksheet="ACCOUNTS", ttl="10m")

if 'User' not in df_accounts.columns:
    df_accounts['User'] = ""

# ==========================================
# HÀM GỬI EMAIL TỰ ĐỘNG
# ==========================================
def send_email(receiver_email, username, password):
    sender_email = st.secrets["email"]["sender"]
    app_password = st.secrets["email"]["password"]

    msg_body = f"""Chào bạn,

Hệ thống IMMLab Attendance Booking đã cấp tài khoản truy cập cho bạn:
- Tên đăng nhập (Username): {username}
- Mật khẩu (Password): {password}

Bạn có thể sử dụng Username hoặc Email để đăng nhập hệ thống. Vui lòng không chia sẻ thông tin này cho người khác.

Trân trọng,
IMMLAB Admin."""

    msg = MIMEText(msg_body)
    msg['Subject'] = 'Tài khoản truy cập hệ thống IMMLab Attendance Booking'
    msg['From'] = sender_email
    msg['To'] = receiver_email

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender_email, app_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())

# ==========================================
# HEADER / HERO BANNER
# ==========================================
now = datetime.now()
current_weekday = now.weekday()  # 0 = Thứ 2, 6 = Chủ Nhật
is_gate_open = current_weekday in [0, 6]
target_monday, target_sunday, week_str = tinh_tuan_muc_tieu(now)

gate_pill_class = "imm-pill-open" if is_gate_open else "imm-pill-closed"
gate_dot_class = "imm-dot-open" if is_gate_open else "imm-dot-closed"
gate_label = "Cổng đang MỞ" if is_gate_open else "Cổng đang ĐÓNG"

st.markdown(
    f"""
    <div class="imm-hero">
        <div class="imm-brand-row">
            <div class="imm-logo">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M9 3h6"></path>
                    <path d="M10 9V3"></path>
                    <path d="M14 9V3"></path>
                    <path d="M10 9l-5.5 9.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9"></path>
                    <path d="M7 16h10"></path>
                </svg>
            </div>
            <div>
                <div class="imm-kicker">IMMLAB · ONSITE AGENDA</div>
                <h1 class="imm-title">Đăng ký lịch có mặt tại Lab</h1>
                <div class="imm-subtitle">Cổng đăng ký trực tuyến &amp; quản lý lịch làm việc thành viên</div>
            </div>
        </div>
        <div class="imm-hero-meta">
            <span class="imm-pill">📅 Tuần {week_str}</span>
            <span class="imm-pill {gate_pill_class}">
                <span class="imm-dot {gate_dot_class}"></span>
                {gate_label}
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# PHẦN 1: ĐĂNG NHẬP HOẶC ĐĂNG KÝ LỊCH
# ==========================================
if st.session_state.logged_in_name is None:
    # Bố cục thẻ đăng nhập căn giữa, gọn gàng
    _, col_center, _ = st.columns([1, 1.8, 1])
    with col_center:
        with st.container(border=True):
            st.markdown(
                """
                <div class="imm-login-header">
                    <div class="imm-login-icon">🔐</div>
                    <h2 class="imm-login-title">Đăng nhập hệ thống</h2>
                    <div class="imm-login-sub">Sử dụng Username hoặc Email IMMLab đã được cấp để tiếp tục</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form("login_form", border=False):
                email_input = st.text_input(
                    "Tài khoản (Email hoặc Username)",
                    placeholder="VD: nguyenvana hoặc email@gmail.com",
                )
                pass_input = st.text_input(
                    "Mật khẩu",
                    type="password",
                    placeholder="Nhập mã PIN / mật khẩu của bạn",
                )
                submit_login = st.form_submit_button(
                    "Đăng nhập",
                    type="primary",
                    use_container_width=True,
                )

            if submit_login:
                input_user_clean = email_input.strip().lower()
                input_pass_clean = pass_input.strip()

                if not input_user_clean or not input_pass_clean:
                    st.error("Vui lòng nhập đầy đủ tài khoản và mật khẩu.")
                elif input_user_clean == "immlabstaff" and input_pass_clean == "immlabstaff":
                    st.session_state.logged_in_name = "Staff"
                    st.session_state.is_admin = True
                    st.success("Đăng nhập Admin thành công!")
                    st.rerun()
                else:
                    if not df_accounts.empty:
                        sheet_passwords = (
                            df_accounts['Password']
                            .astype(str)
                            .str.replace(r'\.0$', '', regex=True)
                            .str.replace(',', '', regex=False)
                            .str.strip()
                        )
                        sheet_users = df_accounts['User'].astype(str).str.strip().str.lower()
                        sheet_emails = df_accounts['Email'].astype(str).str.strip().str.lower()

                        user_match = df_accounts[
                            ((sheet_emails == input_user_clean) | (sheet_users == input_user_clean))
                            & (sheet_passwords == input_pass_clean)
                        ]

                        if not user_match.empty:
                            st.session_state.logged_in_name = user_match.iloc[0]['Name']
                            st.session_state.is_admin = False
                            st.success("Đăng nhập thành công!")
                            st.rerun()
                        else:
                            st.error("Sai tài khoản hoặc mật khẩu! Vui lòng kiểm tra lại.")
                    else:
                        st.error("Hệ thống chưa tải được dữ liệu tài khoản.")

            st.markdown(
                """
                <div class="imm-login-hint">
                    🕒 Cổng đăng ký mở định kỳ vào <strong>Chủ Nhật &amp; Thứ 2</strong> hàng tuần
                </div>
                """,
                unsafe_allow_html=True,
            )

else:
    # --- Thanh thông tin người dùng đã đăng nhập ---
    safe_name = html.escape(str(st.session_state.logged_in_name))
    initials = html.escape(lay_initials(st.session_state.logged_in_name))
    role_text = "Quản trị viên" if st.session_state.is_admin else "Thành viên Lab"
    role_class = "imm-role-admin" if st.session_state.is_admin else "imm-role-member"

    col_info, col_logout = st.columns([4.5, 1.2])
    with col_info:
        st.markdown(
            f"""
            <div class="imm-profile-card">
                <div class="imm-avatar">{initials}</div>
                <div>
                    <div class="imm-user-name">{safe_name}</div>
                    <span class="imm-role-badge {role_class}">{role_text}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_logout:
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Đăng xuất", use_container_width=True):
            st.session_state.logged_in_name = None
            st.session_state.is_admin = False
            st.rerun()

    # --- Hàng KPI tổng quan nhanh ---
    week_reg_count = 0
    if not df_current.empty and 'Tuần đăng ký' in df_current.columns:
        week_reg_count = int((df_current['Tuần đăng ký'].astype(str).str.strip() == week_str).sum())

    st.markdown(
        f"""
        <div class="imm-kpi-grid">
            <div class="imm-kpi-card">
                <div class="imm-kpi-label">Tuần đăng ký</div>
                <div class="imm-kpi-value">{week_str}</div>
                <div class="imm-kpi-sub">Thứ 2 → Chủ Nhật</div>
            </div>
            <div class="imm-kpi-card">
                <div class="imm-kpi-label">Trạng thái cổng</div>
                <div class="imm-kpi-value" style="color: {'#34D399' if is_gate_open else '#FBBF24'};">
                    {'ĐANG MỞ' if is_gate_open else 'ĐANG ĐÓNG'}
                </div>
                <div class="imm-kpi-sub">Mở vào Chủ Nhật &amp; Thứ 2</div>
            </div>
            <div class="imm-kpi-card">
                <div class="imm-kpi-label">Lượt đã ghi nhận tuần này</div>
                <div class="imm-kpi-value">{week_reg_count}</div>
                <div class="imm-kpi-sub">Đồng bộ từ Google Sheets</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- Khu vực cập nhật lịch có mặt ---
    if is_gate_open:
        st.markdown(
            """
            <div class="imm-banner imm-banner-open">
                <span>🟢</span>
                <span>Cổng đăng ký hiện đang <strong>MỞ</strong>. Đánh dấu những ngày bạn sẽ có mặt tại Lab bên dưới.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("registration_form"):
            current_user = st.session_state.logged_in_name
            st.markdown(
                f"""
                <div class="imm-section-title">1. Cập nhật lịch có mặt</div>
                <div class="imm-section-desc">Chọn ít nhất 1 ngày trong tuần <strong>{week_str}</strong> để hệ thống ghi nhận.</div>
                """,
                unsafe_allow_html=True,
            )

            cols = st.columns(7)
            selected_days = {}
            for i, day in enumerate(DAYS):
                day_date = (target_monday + timedelta(days=i)).strftime("%d/%m")
                with cols[i]:
                    selected_days[day] = st.checkbox(day, key=f"day_chk_{i}")
                    st.markdown(f"<div class='imm-day-date'>{day_date}</div>", unsafe_allow_html=True)

            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
            _, col_submit = st.columns([3.5, 1.5])
            with col_submit:
                submitted = st.form_submit_button("Gửi đăng ký lịch", type="primary", use_container_width=True)

            if submitted:
                if not any(selected_days.values()):
                    st.error("Vui lòng chọn ít nhất một ngày!")
                else:
                    timestamp = now.strftime("%d/%m %H:%M")
                    new_row = {"Dấu thời gian": timestamp, "Tuần đăng ký": week_str}
                    for day in DAYS:
                        new_row[day] = current_user if selected_days[day] else ""

                    new_entry = pd.DataFrame([new_row])
                    updated_df = pd.concat([df_current, new_entry], ignore_index=True)
                    conn_agenda.update(worksheet="Lab Check-in Schedule", data=updated_df)

                    st.success("✅ Đã ghi nhận lịch có mặt thành công!")
                    st.cache_data.clear()
                    time.sleep(1.5)
                    st.rerun()
    else:
        st.markdown(
            """
            <div class="imm-banner imm-banner-closed">
                <span>🟠</span>
                <span>Cổng đăng ký hiện đang <strong>ĐÓNG</strong>. Bạn chỉ có thể đăng ký vào <strong>Chủ Nhật</strong> và <strong>Thứ 2</strong> hàng tuần.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==========================================
# KHU VỰC QUẢN TRỊ VIÊN
# ==========================================
if st.session_state.is_admin:
    st.markdown("---")
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="font-size:20px; font-weight:800; color:#F8FAFC;">Khu vực Quản trị viên</span>
            <span class="imm-role-badge imm-role-admin">ADMIN WORKSPACE</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(["📅 Quản lý Lịch Onsite", "✉️ Cấp Pass & Gửi Mail", "📊 Thống kê Lab"])

    # --- TAB 1: QUẢN LÝ LỊCH ---
    with tab1:
        st.caption("Chọn tuần cần xem hoặc chỉnh sửa trực tiếp trên bảng, sau đó nhấn Lưu để đồng bộ Google Sheets.")

        if not df_current.empty and 'Tuần đăng ký' in df_current.columns:
            danh_sach_tuan = df_current['Tuần đăng ký'].dropna().unique().tolist()

            if danh_sach_tuan:
                col_sel, col_stat = st.columns([2.5, 1.5])
                with col_sel:
                    selected_week = st.selectbox(
                        "Chọn tuần để xem",
                        danh_sach_tuan,
                        index=len(danh_sach_tuan) - 1,
                    )
                df_filtered = df_current[df_current['Tuần đăng ký'] == selected_week]
                with col_stat:
                    st.markdown(
                        f"""
                        <div class="imm-kpi-card" style="padding:10px 16px; margin-top:24px;">
                            <div class="imm-kpi-label" style="margin-bottom:2px;">Số dòng tuần này</div>
                            <div class="imm-kpi-value" style="font-size:18px;">{len(df_filtered)} lượt</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                edited_df = st.data_editor(
                    df_filtered,
                    num_rows="dynamic",
                    use_container_width=True,
                    hide_index=True,
                )

                col_save, _ = st.columns([1.4, 3.6])
                with col_save:
                    if st.button("💾 Lưu thay đổi Lịch", type="primary", use_container_width=True):
                        with st.spinner("Đang lưu dữ liệu lên Google Sheets..."):
                            df_other_weeks = df_current[df_current['Tuần đăng ký'] != selected_week]
                            edited_df['Tuần đăng ký'] = selected_week
                            df_final = pd.concat([df_other_weeks, edited_df], ignore_index=True)
                            conn_agenda.update(worksheet="Lab Check-in Schedule", data=df_final)

                            st.success(f"✅ Đã cập nhật thành công lịch cho tuần {selected_week}! Hệ thống đang làm mới...")
                            st.cache_data.clear()
                            time.sleep(1.5)
                            st.rerun()
            else:
                st.info("Chưa có thông tin tuần nào được đăng ký.")
        else:
            st.info("Chưa có dữ liệu lịch.")

    # --- TAB 2: CẤP PASS & GỬI MAIL ---
    with tab2:
        total_acc = len(df_accounts)
        has_pass = int(
            df_accounts['Password'].notna().sum()
            if 'Password' in df_accounts.columns and not df_accounts.empty
            else 0
        )
        missing_pass = max(total_acc - has_pass, 0)

        st.markdown(
            f"""
            <div class="imm-kpi-grid">
                <div class="imm-kpi-card">
                    <div class="imm-kpi-label">Tổng tài khoản</div>
                    <div class="imm-kpi-value">{total_acc}</div>
                    <div class="imm-kpi-sub">Từ tab ACCOUNTS</div>
                </div>
                <div class="imm-kpi-card">
                    <div class="imm-kpi-label">Đã có mật khẩu</div>
                    <div class="imm-kpi-value" style="color:#34D399;">{has_pass}</div>
                    <div class="imm-kpi-sub">Sẵn sàng đăng nhập</div>
                </div>
                <div class="imm-kpi-card">
                    <div class="imm-kpi-label">Chưa cấp mật khẩu</div>
                    <div class="imm-kpi-value" style="color:#FBBF24;">{missing_pass}</div>
                    <div class="imm-kpi-sub">Sẽ được cấp khi quét</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_bulk, col_test = st.columns([1.15, 1])

        with col_bulk:
            with st.container(border=True):
                st.markdown("<div class='imm-section-title'>Cấp tài khoản tự động</div>", unsafe_allow_html=True)
                st.markdown(
                    "<div class='imm-section-desc'>Quét các thành viên chưa có mật khẩu, tự sinh Username + PIN 5 số và gửi Email thông báo.</div>",
                    unsafe_allow_html=True,
                )
                if st.button("🚀 Bắt đầu Quét & Gửi Mail", type="primary", use_container_width=True):
                    with st.spinner("Đang xử lý và gửi mail... (Vui lòng không tắt trang)"):
                        updates_made = False
                        df_acc_updated = df_accounts.copy()

                        df_acc_updated['User'] = df_acc_updated['User'].astype(object)
                        df_acc_updated['Password'] = df_acc_updated['Password'].astype(object)
                        df_acc_updated['Status'] = df_acc_updated['Status'].astype(object)

                        existing_passwords = df_acc_updated['Password'].dropna().astype(str).tolist()

                        for index, row in df_acc_updated.iterrows():
                            current_user = str(row.get('User', ''))
                            current_pass = str(row.get('Password', ''))

                            if pd.isna(row.get('User')) or current_user.strip() == "" or current_user == "nan":
                                current_user = tao_username(row['Name'])
                                df_acc_updated.at[index, 'User'] = current_user
                                updates_made = True

                            if pd.isna(row.get('Password')) or current_pass.strip() == "" or current_pass == "nan":
                                random_pass = str(random.randint(10000, 99999))
                                while random_pass in existing_passwords:
                                    random_pass = str(random.randint(10000, 99999))
                                existing_passwords.append(random_pass)

                                try:
                                    send_email(row['Email'], current_user, random_pass)
                                    df_acc_updated.at[index, 'Password'] = random_pass
                                    df_acc_updated.at[index, 'Status'] = "Đã gửi mail"
                                    updates_made = True
                                    st.write(f"✅ Đã tạo tài khoản và gửi mail cho: **{row['Name']}** ({row['Email']})")
                                except Exception as e:
                                    st.error(f"❌ Lỗi khi gửi cho {row['Email']}: {e}")

                        if updates_made:
                            conn_accounts.update(worksheet="ACCOUNTS", data=df_acc_updated)
                            st.success("Hoàn tất cấp tài khoản và đồng bộ lên Google Sheets!")
                            st.cache_data.clear()
                        else:
                            st.warning("Tất cả thành viên đều đã có Username và Password. Không có email nào được gửi thêm.")

        with col_test:
            with st.container(border=True):
                st.markdown("<div class='imm-section-title'>Gửi thử nghiệm (Test)</div>", unsafe_allow_html=True)
                st.markdown(
                    "<div class='imm-section-desc'>Kiểm tra cấu hình SMTP Gmail trước khi gửi hàng loạt.</div>",
                    unsafe_allow_html=True,
                )
                test_email = st.text_input("Email nhận thử nghiệm", value="hoangquantran2201@gmail.com")
                if st.button("🧪 Gửi Test", use_container_width=True):
                    with st.spinner("Đang gửi mail test..."):
                        try:
                            send_email(test_email, "hoangquantest", "99999")
                            st.success(f"✅ Đã gửi mail test thành công tới {test_email}!")
                        except Exception as e:
                            st.error(f"❌ Lỗi gửi mail: {e}")

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        st.markdown("<div class='imm-section-title'>Danh sách trạng thái tài khoản</div>", unsafe_allow_html=True)
        if not df_accounts.empty:
            st.dataframe(df_accounts, use_container_width=True, hide_index=True)

    # --- TAB 3: THỐNG KÊ LAB ---
    with tab3:
        st.caption("Theo dõi số ngày CÓ MẶT THỰC TẾ và số lần VẮNG MẶT theo từng tháng.")

        if not df_current.empty and 'Tuần đăng ký' in df_current.columns:
            try:
                df_melted = df_current.melt(
                    id_vars=['Dấu thời gian', 'Tuần đăng ký'],
                    value_vars=DAYS,
                    var_name='Thứ',
                    value_name='Thành viên',
                )

                df_valid = df_melted[
                    (df_melted['Thành viên'].notna()) & (df_melted['Thành viên'].str.strip() != "")
                ].copy()

                if not df_valid.empty:
                    df_valid['Tháng'] = df_valid['Tuần đăng ký'].astype(str).str.extract(r'/(\d{2})\s*-')
                    df_valid['Tháng'] = "Tháng " + df_valid['Tháng'].fillna("Khác")

                    danh_sach_thang = sorted(df_valid['Tháng'].unique().tolist())

                    if danh_sach_thang:
                        selected_month = st.selectbox("🗓️ Chọn tháng để xem thống kê", danh_sach_thang)
                        df_month = df_valid[df_valid['Tháng'] == selected_month].copy()

                        is_absent = df_month['Thành viên'].str.lower().str.contains('vắng')
                        df_month['Tên'] = (
                            df_month['Thành viên']
                            .str.replace(r'(?i)[-_\(\)\[\]\s]*vắng.*', '', regex=True)
                            .str.strip()
                        )

                        df_present = df_month[~is_absent]
                        df_absent = df_month[is_absent]

                        if not df_present.empty:
                            df_stats = df_present.groupby(['Tên', 'Tuần đăng ký']).size().reset_index(name='Số ngày')
                            df_pivot = df_stats.pivot(index='Tên', columns='Tuần đăng ký', values='Số ngày').fillna(0).astype(int)
                            df_pivot['Tổng có mặt (Tháng này)'] = df_pivot.sum(axis=1)
                        else:
                            df_pivot = pd.DataFrame(columns=['Tổng có mặt (Tháng này)'])

                        if not df_absent.empty:
                            absent_counts = df_absent.groupby('Tên').size()
                            df_pivot = df_pivot.join(absent_counts.rename('Tổng Vắng (Tháng này)')).fillna(0)
                            df_pivot['Tổng Vắng (Tháng này)'] = df_pivot['Tổng Vắng (Tháng này)'].astype(int)
                        else:
                            df_pivot['Tổng Vắng (Tháng này)'] = 0

                        df_pivot = df_pivot.sort_values(by='Tổng có mặt (Tháng này)', ascending=False)

                        total_present = int(df_pivot['Tổng có mặt (Tháng này)'].sum()) if not df_pivot.empty else 0
                        total_absent = int(df_pivot['Tổng Vắng (Tháng này)'].sum()) if not df_pivot.empty else 0
                        top_member = html.escape(str(df_pivot.index[0])) if not df_pivot.empty else "—"

                        st.markdown(
                            f"""
                            <div class="imm-kpi-grid">
                                <div class="imm-kpi-card">
                                    <div class="imm-kpi-label">Tổng lượt có mặt</div>
                                    <div class="imm-kpi-value" style="color:#38BDF8;">{total_present}</div>
                                    <div class="imm-kpi-sub">{selected_month}</div>
                                </div>
                                <div class="imm-kpi-card">
                                    <div class="imm-kpi-label">Tổng lượt vắng</div>
                                    <div class="imm-kpi-value" style="color:#FB7185;">{total_absent}</div>
                                    <div class="imm-kpi-sub">{selected_month}</div>
                                </div>
                                <div class="imm-kpi-card">
                                    <div class="imm-kpi-label">Chuyên cần cao nhất</div>
                                    <div class="imm-kpi-value" style="font-size:17px;">{top_member}</div>
                                    <div class="imm-kpi-sub">Dẫn đầu {selected_month}</div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        st.dataframe(df_pivot, use_container_width=True)

                        if not df_pivot.empty:
                            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
                            st.markdown("<div class='imm-section-title'>Biểu đồ so sánh chuyên cần</div>", unsafe_allow_html=True)
                            chart_df = df_pivot[['Tổng có mặt (Tháng này)', 'Tổng Vắng (Tháng này)']]
                            st.bar_chart(chart_df, color=["#0EA5E9", "#F43F5E"])
                    else:
                        st.info("Không tìm thấy dữ liệu tháng hợp lệ.")
                else:
                    st.info("Hiện chưa có dữ liệu thành viên đăng ký lịch.")
            except Exception as e:
                st.error(f"❌ Có lỗi xảy ra khi tính toán thống kê: {e}")
        else:
            st.info("Chưa có dữ liệu lịch trên Google Sheets để thống kê.")

# ==========================================
# FOOTER
# ==========================================
st.markdown(
    """
    <div class="imm-footer">
        IMMLab Onsite Agenda · Đồng bộ dữ liệu theo thời gian thực với Google Sheets
    </div>
    """,
    unsafe_allow_html=True,
)