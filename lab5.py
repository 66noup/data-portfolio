import json
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Lab 5 - DP21201", page_icon="📊", layout="wide")

BASE_DIR = Path(__file__).parent          # thư mục chứa lab5.py và các file dữ liệu
TODAY = pd.Timestamp.today().normalize()
EXCLUDED_SKILLS = ["Kafka", "n8n"]   # kỹ năng không hiển thị trong portfolio

# =====================================================================
# GIAO DIỆN: MÀU SẮC & CSS
# =====================================================================
PALETTE = ["#6366F1", "#EC4899", "#10B981", "#F59E0B", "#0EA5E9", "#8B5CF6", "#EF4444"]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALETTE

CAT_COLORS = {
    "Data Analysis": "#6366F1",
    "Data Processing": "#10B981",
    "Data Visualization": "#EC4899",
    "Database": "#0EA5E9",
    "Programming": "#8B5CF6",
    "Machine Learning": "#EF4444",
    "Data Engineering & Automation": "#F59E0B",
}
CAT_ICONS = {
    "Data Analysis": "🔍",
    "Data Processing": "🧹",
    "Data Visualization": "📈",
    "Database": "🗄️",
    "Programming": "💻",
    "Machine Learning": "🤖",
    "Data Engineering & Automation": "⚙️",
}
CAT_DESC = {
    "Data Analysis": "Khám phá dữ liệu, thống kê, khai phá và tìm ra insight phục vụ ra quyết định.",
    "Data Processing": "Làm sạch, biến đổi và chuẩn hóa dữ liệu trước khi phân tích.",
    "Data Visualization": "Trình bày dữ liệu bằng biểu đồ và dashboard trực quan, dễ hiểu.",
    "Database": "Truy vấn, quản lý và khai thác dữ liệu trong hệ quản trị cơ sở dữ liệu.",
    "Programming": "Ngôn ngữ lập trình và truy vấn dùng để xử lý, phân tích dữ liệu.",
    "Machine Learning": "Xây dựng mô hình dự đoán, phân loại và phân cụm từ dữ liệu.",
    "Data Engineering & Automation": "Tự động hóa quy trình và xử lý luồng dữ liệu.",
}
SKILL_DESC = {
    "Excel": "Xử lý bảng tính, hàm, PivotTable và báo cáo nhanh.",
    "SQL": "Viết truy vấn SELECT, JOIN, GROUP BY, subquery để trích xuất dữ liệu.",
    "T-SQL": "SQL của SQL Server: biến, stored procedure, window function.",
    "SSMS": "Dùng SQL Server Management Studio để quản lý và truy vấn CSDL.",
    "DBeaver": "Công cụ quản lý nhiều loại CSDL qua một giao diện chung.",
    "MySQL": "Hệ quản trị CSDL quan hệ mã nguồn mở phổ biến.",
    "PostgreSQL": "Hệ quản trị CSDL quan hệ mạnh, hỗ trợ nhiều kiểu dữ liệu nâng cao.",
    "Power BI": "Mô hình hóa dữ liệu, viết DAX và thiết kế dashboard tương tác.",
    "Tableau": "Tạo biểu đồ và dashboard trực quan bằng kéo thả.",
    "Matplotlib": "Thư viện vẽ biểu đồ cơ bản, tùy chỉnh chi tiết trong Python.",
    "Seaborn": "Vẽ biểu đồ thống kê đẹp, nhanh trên nền Matplotlib.",
    "Plotly": "Vẽ biểu đồ tương tác (zoom, tooltip) cho web và dashboard.",
    "Python": "Ngôn ngữ lập trình chính cho xử lý và phân tích dữ liệu.",
    "R": "Ngôn ngữ chuyên cho thống kê và phân tích dữ liệu.",
    "Pandas": "Đọc, làm sạch, biến đổi và tổng hợp dữ liệu dạng bảng.",
    "NumPy": "Tính toán số học và xử lý mảng hiệu năng cao.",
    "Data Cleaning": "Xử lý giá trị thiếu, trùng lặp, sai định dạng và ngoại lai.",
    "Data Visualization": "Chọn và thiết kế biểu đồ phù hợp để truyền đạt insight.",
    "Exploratory Data Analysis": "Khám phá phân phối, xu hướng và mối quan hệ trong dữ liệu.",
    "Statistical Analysis": "Thống kê mô tả, kiểm định và đo lường tương quan.",
    "Data Mining": "Tìm mẫu và quy luật ẩn trong tập dữ liệu lớn.",
    "Regression": "Mô hình hồi quy dự đoán giá trị số (Linear Regression...).",
    "Classification": "Mô hình phân loại nhãn (Logistic Regression, Decision Tree...).",
    "Clustering": "Phân cụm dữ liệu không nhãn (K-Means...).",
    "n8n": "Tự động hóa quy trình (workflow) kết nối nhiều ứng dụng.",
    "Kafka": "Nền tảng xử lý luồng dữ liệu (streaming) theo thời gian thực.",
}
TECH_DESC = {
    "Power BI": "Power Query, mô hình dữ liệu, DAX và thiết kế dashboard",
    "DAX": "Viết measure tính CSAT, NPS, % hoàn thành KPI",
    "Power Query": "Làm sạch, biến đổi dữ liệu trước khi nạp vào mô hình",
    "Python": "Ngôn ngữ xử lý dữ liệu chính",
    "Pandas": "Đọc, làm sạch, gộp và tổng hợp dữ liệu",
    "NumPy": "Tính toán số học, xử lý mảng",
    "SQL": "Truy vấn và trích xuất dữ liệu",
    "Excel": "Nhập liệu, kiểm tra nhanh, PivotTable",
    "Matplotlib": "Vẽ biểu đồ tĩnh trong EDA",
    "PowerPoint": "Thiết kế slide thuyết trình",
    "Canva": "Thiết kế bìa báo cáo và hình ảnh",
}
METRIC_COLORS = {
    "Điểm tổng hợp": "#6366F1",
    "Kinh nghiệm": "#EC4899",
    "Độ cập nhật": "#10B981",
    "Ứng dụng dự án": "#F59E0B",
}

st.markdown(
    """
<style>
.hero {background: linear-gradient(120deg,#4F46E5 0%,#7C3AED 45%,#DB2777 100%);
       padding: 26px 32px; border-radius: 20px; margin-bottom: 1rem;
       box-shadow: 0 10px 30px rgba(79,70,229,.25);}
.hero h1 {color:#fff !important; margin:0; padding:0; font-size:2.3rem; letter-spacing:1px;}
.hero-row {display:flex; align-items:center; gap:24px; flex-wrap:wrap;}
.avatar {width:110px; height:110px; border-radius:50%; background:rgba(255,255,255,.2);
         border:4px solid rgba(255,255,255,.7); display:flex; align-items:center; justify-content:center;
         color:#fff; font-size:2.4rem; font-weight:800; object-fit:cover; flex-shrink:0;}
.hello {color:#FBCFE8; font-size:1rem; font-weight:600;}
.hero .job {color:#fff !important; font-weight:600; font-size:1.1rem; margin:.2rem 0 .4rem 0;}
.edu {color:#EDE9FE; font-size:.92rem; margin-bottom:.5rem;}
.pchips {display:flex; flex-wrap:wrap; gap:8px;}
.pchip {background:rgba(255,255,255,.18); color:#fff !important; border:1px solid rgba(255,255,255,.35);
        border-radius:999px; padding:4px 12px; font-size:.88rem; text-decoration:none;}
.plink:hover {background:rgba(255,255,255,.35);}
.about {background:#FFFFFF; color:#374151; border-radius:16px; padding:16px 20px; min-height:190px;
        border-top:5px solid #6366F1; box-shadow:0 4px 16px rgba(15,23,42,.08); margin-bottom:.8rem;}
.about.goal {border-top-color:#EC4899;}
.about h4 {color:#312E81; margin:0 0 .4rem 0;}
.kpi-card {background:#FFFFFF; color:#1F2937; border-radius:16px; padding:16px 18px; min-height:150px;
            box-shadow:0 4px 16px rgba(15,23,42,.08); margin-bottom:1rem;}
.kpi-top {display:flex; align-items:center; gap:10px;}
.kpi-icon {width:38px; height:38px; border-radius:10px; display:flex; align-items:center; justify-content:center;
           font-size:1.2rem;}
.kpi-title {font-weight:700; color:#374151; font-size:.98rem;}
.kpi-value {font-size:2.1rem; font-weight:800; margin:.35rem 0 .1rem 0; line-height:1.2;}
.kpi-desc {font-size:.85rem; color:#6B7280;}
.filter-bar {display:flex; flex-wrap:wrap; gap:8px; margin:.2rem 0 .4rem 0;}
.fchip {background:#EEF2FF; color:#3730A3; border:1px solid #C7D2FE; border-radius:999px; padding:4px 12px;
        font-size:.85rem; font-weight:600;}
button[data-baseweb="tab"] p {font-size:1.1rem; font-weight:700;}

.hero p {color:#EDE9FE !important; margin:.3rem 0 0 0; font-size:1.05rem;}
.sec-title {display:flex; align-items:center; gap:.7rem; margin:2rem 0 1rem 0;
            padding:12px 18px; border-radius:14px;
            background: linear-gradient(90deg, rgba(99,102,241,.18), rgba(236,72,153,.06));
            border-left: 6px solid #6366F1;}
.sec-title .num {background: linear-gradient(135deg,#6366F1,#EC4899); color:#fff;
                 border-radius:10px; padding:2px 12px; font-weight:800; font-size:1.2rem;}
.sec-title .txt {font-size:1.45rem; font-weight:700;}
.skill-card {background:#FFFFFF; color:#1F2937; border-radius:16px; padding:16px 18px;
             box-shadow:0 4px 16px rgba(15,23,42,.08); min-height:235px; margin-bottom:.4rem;}
.card-head {display:flex; align-items:center; gap:12px; margin-bottom:8px;}
.card-icon {width:44px; height:44px; border-radius:12px; display:flex; align-items:center;
            justify-content:center; font-size:1.4rem;}
.card-title {font-weight:700; font-size:1.08rem; color:#111827;}
.card-sub {font-size:.85rem; color:#6B7280;}
.card-desc {font-size:.9rem; color:#374151; margin:6px 0 8px 0;}
.chip {display:inline-block; padding:3px 10px; margin:3px 4px 0 0; border-radius:999px;
       font-size:.8rem; font-weight:600;}
.chip-tech {background:#E0E7FF; color:#3730A3;}
.chip-method {background:#DCFCE7; color:#166534;}
.chip-data {background:#FEF3C7; color:#92400E;}
.proj-head {background: linear-gradient(90deg,#0EA5E9,#6366F1); border-radius:12px;
            padding:12px 16px; margin-bottom:.6rem;}
.proj-head h3 {color:#fff !important; margin:0; font-size:1.15rem; padding:0;}
.proj-head small {color:#E0F2FE !important;}
.step {background:#F0FDF4; color:#14532D; border-left:5px solid #10B981; border-radius:10px;
       padding:9px 14px; margin:7px 0;}
.finding {background:#FFFBEB; color:#78350F; border-left:5px solid #F59E0B; border-radius:10px;
          padding:9px 14px; margin:7px 0;}
.viz {background:#FDF2F8; color:#831843; border-left:5px solid #EC4899; border-radius:10px;
      padding:9px 14px; margin:7px 0;}
.info-box {background:#EEF2FF; color:#1E1B4B; border-radius:12px; padding:12px 16px; margin:6px 0;}
.sample-note {background:#FEF9C3; color:#854D0E; border-radius:8px; padding:6px 12px;
              font-size:.85rem; margin-bottom:.6rem;}
div[data-testid="stMetric"] {background: linear-gradient(135deg,#EEF2FF,#FDF2F8);
       border-radius:14px; padding:12px 16px; border:1px solid #E0E7FF;}
div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {color:#312E81 !important;}
</style>
""",
    unsafe_allow_html=True,
)


# =====================================================================
# HÀM TIỆN ÍCH
# =====================================================================
def split_list(value):
    """'Python,Pandas, SQL' -> ['Python', 'Pandas', 'SQL']"""
    if pd.isna(value):
        return []
    return [x.strip() for x in str(value).split(",") if x.strip()]


def wrap(text, width=48):
    """Xuống dòng cho tooltip để không bị kéo dài một hàng."""
    return "<br>".join(textwrap.wrap(str(text), width)) or "—"


def hex_to_rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def style_fig(fig, height=None):
    """Định dạng chung cho mọi biểu đồ: font, tooltip, dấu phân cách số kiểu Việt Nam."""
    fig.update_layout(
        separators=",.",  # thập phân dùng ',', hàng nghìn dùng '.'
        font=dict(family="Segoe UI, Arial, sans-serif", size=13),
        title_font=dict(size=16, color="#312E81"),
        hoverlabel=dict(bgcolor="white", bordercolor="#6366F1",
                        font=dict(size=13, color="#1F2937")),
        margin=dict(t=60, l=10, r=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    if height:
        fig.update_layout(height=height)
    return fig


def section_title(num, text):
    st.markdown(f'<div class="sec-title"><span class="num">{num}</span>'
                f'<span class="txt">{text}</span></div>', unsafe_allow_html=True)


def chips(items, kind="tech"):
    return "".join(f'<span class="chip chip-{kind}">{i}</span>' for i in items)


def fmt_int(n):
    return f"{int(n):,}".replace(",", ".") if pd.notna(n) else "—"


# =====================================================================
# ĐỌC DỮ LIỆU
# =====================================================================
@st.cache_data
def load_projects():
    projects = pd.read_csv(BASE_DIR / "projects.csv")
    details = pd.read_csv(BASE_DIR / "project_details.csv")
    df = projects.merge(details, on="project_id", how="left")
    for col in ["technologies", "methods", "data_types"]:
        df[col] = df[col].apply(split_list)
    df["tags"] = df["technologies"] + df["methods"] + df["data_types"]
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["end_date"] = pd.to_datetime(df["end_date"])
    df["duration_days"] = (df["end_date"] - df["start_date"]).dt.days
    df["short_name"] = df["project_name"].apply(lambda s: s if len(s) <= 45 else s[:45] + "…")
    return df


@st.cache_data
def load_skills():
    """Đọc skills.csv và quy đổi ra điểm 0–100.

    - Kinh nghiệm     = số tháng kinh nghiệm / 24 tháng (tối đa 100)
    - Độ cập nhật     = 100 - 0,5 điểm cho mỗi ngày chưa dùng lại kỹ năng
    - Ứng dụng dự án  = số dự án liên quan / 2 (tối đa 100)
    - Điểm tổng hợp   = 60% Kinh nghiệm + 25% Độ cập nhật + 15% Ứng dụng dự án
    """
    df = pd.read_csv(BASE_DIR / "skills.csv", parse_dates=["last_used_date"])
    df = df[~df["skill_name"].isin(EXCLUDED_SKILLS)].reset_index(drop=True)
    # Nhóm hiển thị: dùng cột skill_group nếu có, nếu không thì dùng skill_category
    df["group"] = df["skill_group"] if "skill_group" in df.columns else df["skill_category"]
    df["projects"] = df["related_projects"].apply(split_list)
    df["n_projects"] = df["projects"].str.len()
    df["days_since"] = (TODAY - df["last_used_date"]).dt.days.clip(lower=0)
    df["Kinh nghiệm"] = ((df["experience_months"] / 24).clip(upper=1) * 100).round()
    df["Độ cập nhật"] = (100 - df["days_since"] * 0.5).clip(0, 100).round()
    df["Ứng dụng dự án"] = ((df["n_projects"] / 2).clip(upper=1) * 100).round()
    df["Điểm tổng hợp"] = (0.6 * df["Kinh nghiệm"] + 0.25 * df["Độ cập nhật"]
                           + 0.15 * df["Ứng dụng dự án"]).round()
    df["description"] = df["skill_name"].map(SKILL_DESC).fillna("")
    df["related_projects"] = df["related_projects"].fillna("Chưa gắn dự án")
    return df


@st.cache_data
def load_case_studies():
    path = BASE_DIR / "project_case_studies.json"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


try:
    projects_df = load_projects()
    skills_df = load_skills()
except FileNotFoundError as e:
    st.error(f"Không tìm thấy file dữ liệu: **{e.filename}**. Hãy để các file CSV "
             "cùng thư mục với lab5.py.")
    st.stop()

CASES = load_case_studies()
PROJECT_NAMES = dict(zip(projects_df["project_id"], projects_df["short_name"]))
METRICS = list(METRIC_COLORS.keys())
CATEGORIES = list(skills_df["group"].unique())

# =====================================================================
# HỒ SƠ CÁ NHÂN (profile.json + education.csv)
# =====================================================================
@st.cache_data
def load_profile():
    path = BASE_DIR / "profile.json"
    profile = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    edu_path = BASE_DIR / "education.csv"
    edu = pd.read_csv(edu_path).iloc[0].to_dict() if edu_path.exists() else {}
    return profile, edu


profile, edu = load_profile()
full_name = profile.get("full_name", "Trần Hà Khánh Dương")
initials = "".join(w[0] for w in full_name.split()[-2:]).upper()

avatar = profile.get("avatar_url")
avatar_html = (f'<img src="{avatar}" class="avatar">' if avatar
               else f'<div class="avatar">{initials}</div>')
contact_items = [
    ("📧", profile.get("email")), ("📱", profile.get("phone")), ("📍", profile.get("address")),
    ("🎂", pd.to_datetime(profile["data_of_birth"]).strftime("%d/%m/%Y") if profile.get("data_of_birth") else None),
]
contacts = "".join(f'<span class="pchip">{icon} {val}</span>' for icon, val in contact_items if val)
links = "".join(f'<a class="pchip plink" href="{url}" target="_blank">{label}</a>'
                for label, url in [("🐙 GitHub", profile.get("github_url")),
                                   ("💼 LinkedIn", profile.get("linkedin_url")),
                                   ("🌐 Portfolio", profile.get("portfolio_url"))] if url)
edu_html = ""
if edu:
    edu_html = (f'<div class="edu">🎓 <b>{edu.get("school", "")}</b> · {edu.get("degree", "")} '
                f'{edu.get("major", "")} · GPA {edu.get("overall_gpa", "")} ({edu.get("equivalent_gpa", "")}) · '
                f'{edu.get("academic_status", "")} · Dự kiến tốt nghiệp {edu.get("expected_graduation", "")}</div>')

st.markdown(
    f'<div class="hero"><div class="hero-row">{avatar_html}<div>'
    f'<h1>{full_name.upper()}</h1>'
    f'<p class="job">{profile.get("job_title", "")}</p>{edu_html}'
    f'<div class="pchips">{contacts}{links}</div></div></div></div>',
    unsafe_allow_html=True,
)
pa, pb = st.columns(2)
pa.markdown(f'<div class="about"><h4>👩‍💻 Giới thiệu</h4>{profile.get("about_me", "")}</div>',
            unsafe_allow_html=True)
pb.markdown(f'<div class="about goal"><h4>🎯 Mục tiêu nghề nghiệp</h4>'
            f'{profile.get("career_objective", "")}</div>', unsafe_allow_html=True)

st.sidebar.markdown(f"### 👩‍💻 {full_name}")
st.sidebar.caption(profile.get("job_title", ""))
st.sidebar.header("📋 Menu")
username = st.sidebar.text_input("Enter your username")
if username:
    st.sidebar.success("Hello " + username)

tab_portfolio, tab_dash = st.tabs(["🏠 Hồ sơ & Dự án", "📊 Dashboard cá nhân"])

with tab_portfolio:
    # =====================================================================
    # PHẦN 0: CODE MẪU BAN ĐẦU
    # =====================================================================
    st.subheader("Welcome to Streamlit")
    chart_type = st.selectbox("Chọn biểu đồ", ["Bar", "Line", "Scatter"])
    months = ["Thg 1", "Thg 2", "Thg 3", "Thg 4", "Thg 5"]
    sales = [120, 240, 200, 940, 560]

    if chart_type == "Bar":
        fig = px.bar(x=months, y=sales, color=months, color_discrete_sequence=PALETTE)
        fig.update_layout(showlegend=False)
    elif chart_type == "Line":
        fig = px.line(x=months, y=sales, markers=True)
        fig.update_traces(line=dict(color="#6366F1", width=3), marker=dict(size=10, color="#EC4899"))
    else:
        fig = px.scatter(x=months, y=sales, size=sales, color=months, color_discrete_sequence=PALETTE)
        fig.update_layout(showlegend=False)

    fig.update_traces(hovertemplate="<b>%{x}</b><br>Doanh số: <b>%{y}</b><extra></extra>")
    fig.update_layout(xaxis_title="Tháng", yaxis_title="Doanh số", title="Doanh số 5 tháng đầu năm")
    st.plotly_chart(style_fig(fig, 380))

    # =====================================================================
    # PHẦN 1: TỔNG QUAN NĂNG LỰC XỬ LÝ DỮ LIỆU
    # =====================================================================
    section_title("1", "Tổng quan năng lực xử lý dữ liệu")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Nhóm kỹ năng", len(CATEGORIES))
    m2.metric("Tổng số kỹ năng", len(skills_df))
    m3.metric("Điểm trung bình", f"{skills_df['Điểm tổng hợp'].mean():.0f}/100")
    m4.metric("Kinh nghiệm TB", f"{skills_df['experience_months'].mean():.0f} tháng")

    if "selected_group" not in st.session_state:
        st.session_state.selected_group = CATEGORIES[0]


    def select_group(name):
        st.session_state.selected_group = name


    view_mode = st.radio("Kiểu hiển thị", ["Card", "Danh sách"], horizontal=True)

    if view_mode == "Card":
        for row_start in range(0, len(CATEGORIES), 4):
            cols = st.columns(4)
            for col, cat in zip(cols, CATEGORIES[row_start:row_start + 4]):
                sub = skills_df[skills_df["group"] == cat]
                color = CAT_COLORS.get(cat, "#6366F1")
                skill_chips = "".join(
                    f'<span class="chip" style="background:{hex_to_rgba(color, .12)};color:{color};'
                    f'border:1px solid {hex_to_rgba(color, .35)}">{s}</span>'
                    for s in sub["skill_name"]
                )
                with col:
                    st.markdown(
                        f'<div class="skill-card" style="border-top:6px solid {color}">'
                        f'<div class="card-head"><div class="card-icon" style="background:{hex_to_rgba(color, .15)}">'
                        f'{CAT_ICONS.get(cat, "📌")}</div><div><div class="card-title">{cat}</div>'
                        f'<div class="card-sub">{len(sub)} kỹ năng · Điểm TB '
                        f'<b style="color:{color}">{sub["Điểm tổng hợp"].mean():.0f}/100</b></div></div></div>'
                        f'<div class="card-desc">{CAT_DESC.get(cat, "")}</div>{skill_chips}</div>',
                        unsafe_allow_html=True,
                    )
                    st.button("🔎 Xem chi tiết", key=f"btn_{cat}", on_click=select_group, args=(cat,),
                              type="primary" if st.session_state.selected_group == cat else "secondary")
    else:
        rows = [
            {
                "Nhóm kỹ năng": f"{CAT_ICONS.get(cat, '')} {cat}",
                "Mô tả": CAT_DESC.get(cat, ""),
                "Kỹ năng thành phần": ", ".join(sub["skill_name"]),
                "Số kỹ năng": len(sub),
                "Điểm TB": round(sub["Điểm tổng hợp"].mean()),
            }
            for cat, sub in skills_df.groupby("group", sort=False)
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True,
                     column_config={"Điểm TB": st.column_config.ProgressColumn(
                         "Điểm TB", min_value=0, max_value=100, format="%d")})

    st.selectbox("Chọn nhóm kỹ năng để xem chi tiết", CATEGORIES, key="selected_group")
    selected = st.session_state.selected_group
    sel_df = skills_df[skills_df["group"] == selected].sort_values("Điểm tổng hợp")
    sel_color = CAT_COLORS.get(selected, "#6366F1")

    with st.expander(f"{CAT_ICONS.get(selected, '')} Chi tiết nhóm: {selected}", expanded=True):
        st.markdown(f'<div class="info-box">{CAT_DESC.get(selected, "")} '
                    f'Nhóm gồm <b>{len(sel_df)} kỹ năng</b>.</div>', unsafe_allow_html=True)
        bar = px.bar(
            sel_df, x="Điểm tổng hợp", y="skill_name", orientation="h", text="Điểm tổng hợp",
            custom_data=["description", "experience_months", "last_used_date", "related_projects"],
            title=f"Điểm năng lực các kỹ năng nhóm {selected}",
        )
        bar.update_traces(
            marker_color=sel_color, textposition="outside",
            hovertemplate=("<b>%{y}</b><br>Điểm: <b>%{x}</b>/100<br>%{customdata[0]}<br>"
                           "Kinh nghiệm: %{customdata[1]} tháng<br>"
                           "Dùng gần nhất: %{customdata[2]|%d/%m/%Y}<br>"
                           "Dự án: %{customdata[3]}<extra></extra>"),
        )
        bar.update_layout(xaxis=dict(range=[0, 110], title="Điểm (0–100)"), yaxis_title="")
        st.plotly_chart(style_fig(bar, 120 + 45 * len(sel_df)))

    # =====================================================================
    # PHẦN 2: BIỂU ĐỒ RADAR NĂNG LỰC CHUYÊN MÔN (dữ liệu: skills.csv)
    # =====================================================================
    section_title("2", "Biểu đồ Radar năng lực chuyên môn")

    with st.expander("ℹ️ Cách tính điểm từ file skills.csv"):
        st.markdown(
            "- **Kinh nghiệm** = số tháng kinh nghiệm ÷ 24 tháng × 100 (tối đa 100)\n"
            "- **Độ cập nhật** = 100 − 0,5 điểm cho mỗi ngày kể từ lần dùng gần nhất\n"
            "- **Ứng dụng dự án** = số dự án liên quan ÷ 2 × 100 (tối đa 100)\n"
            "- **Điểm tổng hợp** = 60% Kinh nghiệm + 25% Độ cập nhật + 15% Ứng dụng dự án"
        )

    c1, c2 = st.columns([1, 1])
    with c1:
        ALL_SKILLS_OPT = f"Toàn bộ {len(skills_df)} kỹ năng"
        radar_options = ["Tất cả các nhóm (điểm trung bình)", ALL_SKILLS_OPT] + CATEGORIES
        radar_group = st.selectbox("Chọn nhóm kỹ năng cho biểu đồ", radar_options, index=1)
    with c2:
        st.write("Bật/tắt bộ dữ liệu để so sánh")
        tcols = st.columns(2)
        shown = [m for i, m in enumerate(METRICS)
                 if tcols[i % 2].checkbox(m, value=(m in ("Điểm tổng hợp", "Kinh nghiệm")), key=f"chk_{m}")]

    show_values = st.toggle("Hiện giá trị trên các điểm", value=False)

    if radar_group.startswith("Tất cả"):
        grp = skills_df.groupby("group", sort=False)
        axes = CATEGORIES
        data = {m: grp[m].mean().reindex(axes).round(1).tolist() for m in METRICS}
        custom = [[wrap(CAT_DESC.get(c, "")), len(grp.get_group(c)),
                   wrap(", ".join(grp.get_group(c)["skill_name"]), 40),
                   int(grp.get_group(c)["experience_months"].sum())] for c in axes]
        hover = ("<b>%{theta}</b> · %{fullData.name}<br>Điểm TB: <b>%{r:.0f}</b>/100<br>"
                 "<span style='color:#6B7280'>%{customdata[0]}</span><br>"
                 "Số kỹ năng: %{customdata[1]}<br>Kỹ năng: %{customdata[2]}<br>"
                 "Tổng kinh nghiệm: %{customdata[3]} tháng<extra></extra>")
        chart_title = "Năng lực trung bình theo nhóm kỹ năng"
    else:
        if radar_group == ALL_SKILLS_OPT:
            # Xếp kỹ năng theo nhóm để các kỹ năng cùng nhóm nằm cạnh nhau trên radar
            order = {c: i for i, c in enumerate(CATEGORIES)}
            sub = skills_df.assign(_o=skills_df["group"].map(order)).sort_values(["_o", "skill_name"])
            chart_title = f"Toàn bộ {len(sub)} kỹ năng của {full_name}"
        else:
            sub = skills_df[skills_df["group"] == radar_group]
            chart_title = f"Năng lực nhóm {radar_group}"
        axes = sub["skill_name"].tolist()
        data = {m: sub[m].tolist() for m in METRICS}
        custom = [[wrap(r.description), r.experience_months, r.last_used_date.strftime("%d/%m/%Y"),
                   r.days_since,
                   (wrap(", ".join(f"{p} – {PROJECT_NAMES.get(p, p)}" for p in r.projects), 50) if r.projects else "Chưa gắn dự án"),
                   r.group]
                  for r in sub.itertuples()]
        hover = ("<b>%{theta}</b> · %{fullData.name}<br>Điểm: <b>%{r:.0f}</b>/100<br>"
                 "Nhóm: %{customdata[5]}<br>"
                 "<span style='color:#6B7280'>%{customdata[0]}</span><br>"
                 "Kinh nghiệm: %{customdata[1]} tháng<br>"
                 "Dùng gần nhất: %{customdata[2]} (%{customdata[3]} ngày trước)<br>"
                 "Dự án: %{customdata[4]}<extra></extra>")

    if not shown:
        st.warning("Hãy bật ít nhất một bộ dữ liệu để vẽ biểu đồ.")
    else:
        radar = go.Figure()
        for m in shown:
            values = data[m]
            color = METRIC_COLORS[m]
            radar.add_trace(go.Scatterpolar(
                r=values + [values[0]],            # lặp lại điểm đầu để khép kín đa giác
                theta=axes + [axes[0]],
                customdata=custom + [custom[0]],
                fill="toself", name=m,
                line=dict(color=color), fillcolor=hex_to_rgba(color, .25),
            ))

        radar.update_traces(
            mode="lines+markers+text" if show_values else "lines+markers",
            marker=dict(size=8), line=dict(width=2.5),
            hovertemplate=hover,
        )
        if show_values:
            for trace in radar.data:
                trace.text = [f"{v:.0f}" for v in trace.r]
                trace.textposition = "top center"

        radar.update_layout(
            title=dict(text=chart_title, x=0.5, xanchor="center"),
            polar=dict(
                bgcolor="rgba(238,242,255,.5)",
                radialaxis=dict(visible=True, range=[0, 100], tickvals=[20, 40, 60, 80, 100],
                                gridcolor="#C7D2FE"),
                angularaxis=dict(tickfont=dict(size=11 if len(axes) > 12 else 13, color="#312E81"),
                                 gridcolor="#C7D2FE"),
            ),
            legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
            margin=dict(t=80, b=80),
        )
        st.plotly_chart(style_fig(radar, 680 if len(axes) > 12 else 560))
        st.caption("💡 Rê chuột vào từng điểm để xem mô tả kỹ năng. "
                   "Bấm vào chú thích (legend) để ẩn/hiện nhanh từng bộ dữ liệu.")

        table = pd.DataFrame({"Kỹ năng / Nhóm": axes, **{m: data[m] for m in shown}})
        st.dataframe(table, hide_index=True, column_config={
            m: st.column_config.ProgressColumn(m, min_value=0, max_value=100, format="%d") for m in shown
        })


    # =====================================================================
    # DỮ LIỆU MẪU CHO TỪNG DỰ ÁN (dùng cho biểu đồ minh họa ở phần 3, 4, 5)
    # =====================================================================
    @st.cache_data
    def make_samples(pid, n=400):
        """Sinh dữ liệu mẫu (thô + đã làm sạch) theo cấu trúc cột của từng dự án."""
        rng = np.random.default_rng(int(pid[1:]) if pid[1:].isdigit() else 0)
        if pid == "P01":
            # Cấu trúc theo báo cáo Customer Voice (fact_survey_actual + dim_period/org_unit/channel/component)
            clusters = {"Cụm Hà Nội": ["Cầu Giấy", "Đống Đa", "Long Biên"],
                        "Cụm Miền Bắc": ["Hải Phòng", "Bắc Ninh"],
                        "Cụm Miền Nam": ["Quận 1", "Thủ Đức", "Bình Dương"]}
            units = [(c, u) for c, us in clusters.items() for u in us]
            pick = rng.integers(0, len(units), n)
            month = rng.integers(1, 13, n)
            component = rng.choice(["Sản phẩm", "Nhân viên", "Không gian cửa hàng", "Thanh toán", "Ưu đãi thành viên"],
                                   n, p=[.25, .25, .2, .15, .15])
            comp_shift = pd.Series(component).map({"Sản phẩm": .3, "Nhân viên": .4, "Không gian cửa hàng": .1,
                                                   "Thanh toán": .2, "Ưu đãi thành viên": -.3}).to_numpy()
            trend = (month - 6) * .03                          # trải nghiệm cải thiện dần trong năm
            csat = np.clip(np.round(rng.normal(3.9 + comp_shift + trend, .8)), 1, 5).astype(int)
            nps = np.clip(np.round(csat * 2 + rng.normal(0, 1.3, n)), 0, 10).astype(int)
            raw = pd.DataFrame({
                "response_id": [f"SV{i:05d}" for i in range(n)],
                "survey_date": pd.to_datetime({"year": 2025, "month": month, "day": rng.integers(1, 29, n)}),
                "cluster_name": [units[i][0] for i in pick],
                "unit_name": [units[i][1] for i in pick],
                "channel": rng.choice(["Tại cửa hàng", "Hotline", "App", "Website"], n, p=[.5, .15, .25, .1]),
                "component": component,
                "csat_score": csat,
                "nps_score": nps,
            })
        elif pid == "P02":
            age = np.clip(rng.normal(23, 4, n).round(), 16, 35).astype(int)
            income = np.where(age < 22, "Dưới 5 triệu", np.where(age < 28, "5–15 triệu", "Trên 15 triệu"))
            raw = pd.DataFrame({
                "respondent_id": [f"R{i:04d}" for i in range(n)],
                "age": age,
                "age_group": pd.cut(age, [15, 17, 24, 30, 40], labels=["16–17", "18–24", "25–30", "31–35"]).astype(str),
                "gender": rng.choice(["Nữ", "Nam", "Khác"], n, p=[.58, .38, .04]),
                "income_group": income,
                "preferred_channel": rng.choice(["Sàn TMĐT", "Mạng xã hội", "Cửa hàng", "Website thương hiệu"], n,
                                                p=[.38, .3, .2, .12]),
                "monthly_spend": (200_000 + age * 25_000 + rng.normal(0, 150_000, n)).clip(100_000).round(-4),
                "price_willing": (150_000 + age * 12_000 + rng.normal(0, 80_000, n)).clip(100_000).round(-4),
            })
        else:
            cats = rng.choice(["Điện tử", "Thời trang", "Gia dụng", "Mỹ phẩm", "Sách"], n, p=[.18, .3, .2, .2, .12])
            base = pd.Series(cats).map({"Điện tử": 2_500_000, "Thời trang": 350_000, "Gia dụng": 600_000,
                                        "Mỹ phẩm": 300_000, "Sách": 120_000}).to_numpy()
            unit = (base * rng.lognormal(0, .35, n)).round(-3)
            qty = rng.integers(1, 5, n)
            month = rng.choice(np.arange(1, 13), n, p=np.array([6, 5, 6, 6, 7, 7, 7, 8, 8, 10, 13, 17]) / 100)
            raw = pd.DataFrame({
                "order_id": [f"DH{i:05d}" for i in range(n)],
                "customer_id": [f"C{x:04d}" for x in rng.integers(1, 600, n)],
                "order_date": pd.to_datetime({"year": 2025, "month": month, "day": rng.integers(1, 29, n)}),
                "category": cats,
                "city": rng.choice(["Hà Nội", "TP.HCM", "Đà Nẵng", "Cần Thơ"], n, p=[.35, .4, .15, .1]),
                "payment_method": rng.choice(["COD", "Thẻ", "Ví điện tử"], n, p=[.4, .25, .35]),
                "quantity": qty,
                "unit_price": unit,
                "order_value": unit * qty,
            })

        # Làm "bẩn" dữ liệu thô: thêm giá trị thiếu và dòng trùng lặp
        dirty = raw.copy()
        num_cols = dirty.select_dtypes("number").columns
        cat_cols = [c for c in dirty.select_dtypes(exclude=["number", "datetime"]).columns if not c.endswith("_id")]
        for col in list(num_cols[-1:]) + cat_cols[:1]:
            dirty.loc[rng.choice(n, int(n * .05), replace=False), col] = np.nan
        dirty = pd.concat([dirty, dirty.sample(int(n * .03), random_state=1)], ignore_index=True)

        # Làm sạch: bỏ trùng, điền thiếu (số -> trung vị, phân loại -> mode)
        clean = dirty.drop_duplicates().copy()
        for col in clean.columns:
            if clean[col].isna().any():
                if pd.api.types.is_numeric_dtype(clean[col]):
                    clean[col] = clean[col].fillna(clean[col].median())
                else:
                    clean[col] = clean[col].fillna(clean[col].mode()[0])
        return dirty, clean.reset_index(drop=True)


    def analysis_charts(pid, df):
        """Các biểu đồ phân tích của từng dự án, có tooltip chi tiết (hover_data / customdata)."""
        charts = []
        if pid == "P01":
            d = df.assign(month=df["survey_date"].dt.month, t2b=df["csat_score"] >= 4,
                          promoter=df["nps_score"] >= 9, detractor=df["nps_score"] <= 6)
            g = d.groupby("month").agg(csat=("t2b", "mean"), n=("t2b", "size"), prom=("promoter", "mean"),
                                       det=("detractor", "mean")).reset_index()
            g["nps"] = (g["prom"] - g["det"]) * 100
            g["csat_target"], g["nps_target"] = 0.75, 40
            g["achv"] = g["csat"] / g["csat_target"]
            g["month_name"] = "Thg " + g["month"].astype(str)
            f1 = go.Figure()
            f1.add_bar(x=g["month_name"], y=g["csat"], name="CSAT Actual (T2B %)", marker_color="#6366F1",
                       customdata=g[["n", "achv", "csat_target"]],
                       hovertemplate="<b>%{x}</b><br>CSAT Actual: <b>%{y:.1%}</b><br>"
                                     "Mục tiêu: %{customdata[2]:.0%}<br>% đạt KPI: %{customdata[1]:.0%}<br>"
                                     "Số phiếu khảo sát: %{customdata[0]}<extra></extra>")
            f1.add_scatter(x=g["month_name"], y=g["csat_target"], name="CSAT Plan", mode="lines",
                           line=dict(color="#EC4899", dash="dash", width=3),
                           hovertemplate="<b>%{x}</b><br>CSAT Plan: <b>%{y:.0%}</b><extra></extra>")
            f1.update_layout(title="CSAT Actual vs CSAT Plan theo tháng", yaxis=dict(tickformat=".0%", range=[0, 1]),
                             legend=dict(orientation="h", y=-0.2))
            f2 = go.Figure()
            f2.add_scatter(x=g["month_name"], y=g["nps"], name="NPS Actual", mode="lines+markers",
                           line=dict(color="#10B981", width=3), customdata=g[["prom", "det", "n"]],
                           hovertemplate="<b>%{x}</b><br>NPS Actual: <b>%{y:.1f}</b><br>"
                                         "Promoters (9–10): %{customdata[0]:.1%}<br>"
                                         "Detractors (0–6): %{customdata[1]:.1%}<br>"
                                         "Số phiếu: %{customdata[2]}<extra></extra>")
            f2.add_scatter(x=g["month_name"], y=g["nps_target"], name="NPS Target", mode="lines",
                           line=dict(color="#F59E0B", dash="dash", width=3),
                           hovertemplate="<b>%{x}</b><br>NPS Target: <b>%{y}</b><extra></extra>")
            f2.update_layout(title="NPS Target vs NPS Actual", yaxis_title="NPS",
                             legend=dict(orientation="h", y=-0.2))
            g3 = d.groupby("component").agg(csat=("t2b", "mean"), score=("csat_score", "mean"),
                                            n=("t2b", "size")).reset_index()
            g3 = pd.concat([g3, g3.iloc[[0]]])
            f3 = go.Figure(go.Scatterpolar(
                r=g3["csat"] * 100, theta=g3["component"], fill="toself", name="CSAT T2B %",
                line=dict(color="#8B5CF6", width=3), fillcolor="rgba(139,92,246,.25)",
                customdata=g3[["score", "n"]],
                hovertemplate="<b>%{theta}</b><br>CSAT T2B: <b>%{r:.1f}%</b><br>"
                              "Điểm CSAT TB: %{customdata[0]:.2f}/5<br>Số phiếu: %{customdata[1]}<extra></extra>"))
            f3.update_layout(title="Trải nghiệm theo nhóm yếu tố",
                             polar=dict(radialaxis=dict(range=[0, 100], ticksuffix="%")))
            charts = [f1, f2, f3]
        elif pid == "P02":
            g1 = df.groupby("age_group").agg(spend=("monthly_spend", "mean"), n=("monthly_spend", "size"),
                                             price=("price_willing", "mean")).reset_index()
            f1 = px.bar(g1, x="age_group", y="spend", color="age_group", text_auto=",.0f",
                        hover_data={"age_group": False, "n": True, "price": ":,.0f", "spend": ":,.0f"},
                        labels={"age_group": "Nhóm tuổi", "spend": "Chi tiêu TB/tháng (đ)", "n": "Số người",
                                "price": "Giá sẵn sàng trả TB (đ)"},
                        title="Chi tiêu thời trang trung bình theo nhóm tuổi")
            f1.update_layout(showlegend=False)
            g2 = df["preferred_channel"].value_counts().reset_index()
            g2.columns = ["channel", "n"]
            g2["pct"] = g2["n"] / g2["n"].sum()
            f2 = px.bar(g2, x="channel", y="n", color="channel", custom_data=["pct"],
                        labels={"channel": "Kênh", "n": "Số người"}, title="Kênh mua sắm ưa thích")
            f2.update_traces(hovertemplate="<b>%{x}</b><br>Số người: <b>%{y}</b><br>"
                                           "Tỷ lệ: %{customdata[0]:.1%}<extra></extra>")
            f2.update_layout(showlegend=False)
            f3 = px.scatter(df, x="age", y="price_willing", color="gender", opacity=.7,
                            hover_data={"income_group": True, "preferred_channel": True,
                                        "monthly_spend": ":,.0f", "price_willing": ":,.0f"},
                            labels={"age": "Tuổi", "price_willing": "Giá sẵn sàng trả (đ)", "gender": "Giới tính",
                                    "income_group": "Thu nhập", "preferred_channel": "Kênh",
                                    "monthly_spend": "Chi tiêu/tháng (đ)"},
                            title="Tuổi và mức giá sẵn sàng trả")
            charts = [f1, f2, f3]
        else:
            d = df.assign(month=df["order_date"].dt.to_period("M").dt.to_timestamp())
            g1 = d.groupby("month").agg(revenue=("order_value", "sum"), orders=("order_value", "size"),
                                        aov=("order_value", "mean")).reset_index()
            f1 = px.line(g1, x="month", y="revenue", markers=True, custom_data=["orders", "aov"],
                         labels={"month": "Tháng", "revenue": "Doanh thu (đ)"}, title="Doanh thu theo tháng")
            f1.update_traces(line=dict(width=3), hovertemplate=(
                "<b>Tháng %{x|%m/%Y}</b><br>Doanh thu: <b>%{y:,.0f} đ</b><br>"
                "Số đơn: %{customdata[0]}<br>Giá trị đơn TB: %{customdata[1]:,.0f} đ<extra></extra>"))
            g2 = d.groupby("category").agg(revenue=("order_value", "sum"), orders=("order_value", "size"),
                                           qty=("quantity", "sum")).reset_index().sort_values("revenue")
            g2["share"] = g2["revenue"] / g2["revenue"].sum()
            f2 = px.bar(g2, x="revenue", y="category", orientation="h", color="category",
                        custom_data=["orders", "qty", "share"],
                        labels={"revenue": "Doanh thu (đ)", "category": "Nhóm sản phẩm"},
                        title="Doanh thu theo nhóm sản phẩm")
            f2.update_traces(hovertemplate="<b>%{y}</b><br>Doanh thu: <b>%{x:,.0f} đ</b> (%{customdata[2]:.1%})<br>"
                                           "Số đơn: %{customdata[0]}<br>Số lượng bán: %{customdata[1]}<extra></extra>")
            f2.update_layout(showlegend=False)
            f3 = px.histogram(df, x="order_value", nbins=40, labels={"order_value": "Giá trị đơn hàng (đ)"},
                              title="Phân phối giá trị đơn hàng")
            f3.update_traces(marker_color="#8B5CF6", hovertemplate=(
                "Giá trị đơn: <b>%{x}</b><br>Số đơn: <b>%{y}</b><extra></extra>"))
            f3.update_layout(yaxis_title="Số đơn")
            charts = [f1, f2, f3]
        return [style_fig(c, 380) for c in charts]


    # =====================================================================
    # PHẦN 4 (hàm dùng chung): HIỂN THỊ CHI TIẾT MỘT DỰ ÁN
    # =====================================================================
    def render_project_detail(p, prefix):
        pid = p["project_id"]
        case = CASES.get(pid, {})
        raw, clean = make_samples(pid)

        st.markdown(f'<div class="proj-head"><h3>{p["project_name"]}</h3>'
                    f'<small>{p["project_category"]} • {p["start_date"]:%d/%m/%Y} → {p["end_date"]:%d/%m/%Y}'
                    f' • Nhóm {p["team_size"]} người</small></div>', unsafe_allow_html=True)
        if case.get("is_sample"):
            st.markdown('<div class="sample-note">⚠️ Nội dung chi tiết và dữ liệu xem trước là bản mẫu. '
                        'Hãy cập nhật file project_case_studies.json theo dự án thật.</div>',
                        unsafe_allow_html=True)

        tabs = st.tabs(["🎯 Giới thiệu", "🗂️ Dataset", "🧹 Preprocessing", "🔍 EDA",
                        "📊 Visualization", "🏆 Results", "🛠️ Tools"])

        with tabs[0]:
            st.markdown(f'<div class="info-box"><b>🎯 Mục tiêu:</b> {case.get("objective", "—")}</div>',
                        unsafe_allow_html=True)
            st.markdown(f'<div class="info-box"><b>❓ Vấn đề cần giải quyết:</b> '
                        f'{case.get("problem", p["description"])}</div>', unsafe_allow_html=True)
            st.markdown(f"**Mô tả dự án:** {p['description']}")

        with tabs[1]:
            st.markdown(f"**Nguồn dữ liệu:** {p['dataset']}")
            d1, d2, d3 = st.columns(3)
            d1.metric("Số dòng", fmt_int(p["num_records"]))
            d2.metric("Số cột", fmt_int(p["num_attributes"]))
            d3.metric("Loại dữ liệu", ", ".join(p["data_types"]) or "—")
            if case.get("columns"):
                st.markdown("**Các cột chính và kiểu dữ liệu**")
                st.dataframe(pd.DataFrame(case["columns"]).rename(
                    columns={"name": "Tên cột", "type": "Kiểu dữ liệu", "desc": "Ý nghĩa"}), hide_index=True)
            if case.get("model_tables"):
                st.markdown("**Các bảng trong mô hình dữ liệu (Data Model)**")
                st.dataframe(pd.DataFrame(case["model_tables"]).rename(
                    columns={"name": "Bảng", "type": "Loại", "desc": "Vai trò"}), hide_index=True)
            st.markdown(f"**Xem Dataset mẫu** ({len(clean)} dòng minh họa)")
            st.dataframe(clean.head(20), hide_index=True)
            st.download_button("⬇️ Tải dataset mẫu (CSV)", clean.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"{pid}_sample.csv", mime="text/csv", key=f"{prefix}_dl_{pid}")
            links = {"📓 Notebook": case.get("notebook_url"), "🟠 Google Colab": case.get("colab_url"),
                     "🐙 GitHub": p.get("github_url"), "🌐 Demo": p.get("demo_url")}
            links = {k: v for k, v in links.items() if isinstance(v, str) and v.strip()}
            if links:
                link_cols = st.columns(len(links))
                for col, (label, url) in zip(link_cols, links.items()):
                    col.link_button(label, url)
            else:
                st.caption("Chưa có liên kết Notebook / Colab / GitHub. Thêm vào notebook_url, colab_url "
                           "(project_case_studies.json) hoặc github_url (projects.csv).")

        with tabs[2]:
            for i, s in enumerate(case.get("preprocessing", []), 1):
                st.markdown(f'<div class="step"><b>Bước {i}.</b> {s}</div>', unsafe_allow_html=True)
            st.markdown("**Trước và sau khi làm sạch (trên dữ liệu mẫu)**")
            b1, b2, b3 = st.columns(3)
            b1.metric("Số dòng", len(clean), delta=len(clean) - len(raw))
            b2.metric("Ô bị thiếu", int(clean.isna().sum().sum()), delta=-int(raw.isna().sum().sum()),
                      delta_color="inverse")
            b3.metric("Dòng trùng lặp", int(clean.duplicated().sum()), delta=-int(raw.duplicated().sum()),
                      delta_color="inverse")
            miss = raw.isna().sum()
            miss = miss[miss > 0].reset_index()
            miss.columns = ["Cột", "Số ô thiếu"]
            if not miss.empty:
                miss["Tỷ lệ"] = miss["Số ô thiếu"] / len(raw)
                fm = px.bar(miss, x="Cột", y="Số ô thiếu", custom_data=["Tỷ lệ"], color_discrete_sequence=["#EF4444"],
                            title="Giá trị thiếu trong dữ liệu thô")
                fm.update_traces(hovertemplate="Biến: <b>%{x}</b><br>Số ô thiếu: <b>%{y}</b><br>"
                                               "Tỷ lệ: %{customdata[0]:.1%}<br>Cách xử lý: điền trung vị / mode"
                                               "<extra></extra>")
                st.plotly_chart(style_fig(fm, 300), key=f"{prefix}_miss_{pid}")

        with tabs[3]:
            for f_ in case.get("eda_findings", []):
                st.markdown(f'<div class="finding">💡 {f_}</div>', unsafe_allow_html=True)
            num = clean.select_dtypes("number")
            st.markdown("**Thống kê mô tả**")
            st.dataframe(num.describe().T.round(1))
            if num.shape[1] >= 2:
                corr = num.corr().round(2)
                fc = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                               title="Ma trận tương quan giữa các biến số")
                fc.update_traces(hovertemplate="Biến 1: <b>%{y}</b><br>Biến 2: <b>%{x}</b><br>"
                                               "Hệ số tương quan r = <b>%{z:.2f}</b><extra></extra>")
                st.plotly_chart(style_fig(fc, 420), key=f"{prefix}_corr_{pid}")

        with tabs[4]:
            for v in case.get("visualizations", []):
                st.markdown(f'<div class="viz">📊 {v}</div>', unsafe_allow_html=True)
            img = p.get("image_path")
            if isinstance(img, str) and (BASE_DIR / img).exists():
                st.image(str(BASE_DIR / img), caption="Ảnh báo cáo / dashboard thực tế")
            for i, ch in enumerate(analysis_charts(pid, clean)):
                st.plotly_chart(ch, key=f"{prefix}_chart_{pid}_{i}")

        with tabs[5]:
            kpis = case.get("kpis", [])
            if kpis:
                kcols = st.columns(len(kpis))
                for col, k in zip(kcols, kpis):
                    col.metric(k["label"], k["value"])
            st.markdown(f'<div class="info-box"><b>🏆 Kết quả:</b> {case.get("results_summary", p["results"])}</div>',
                        unsafe_allow_html=True)
            st.markdown(f'<div class="finding"><b>📝 Nhận xét:</b> {case.get("conclusion", "—")}</div>',
                        unsafe_allow_html=True)

        with tabs[6]:
            st.markdown(chips(p["technologies"], "tech"), unsafe_allow_html=True)
            st.dataframe(pd.DataFrame({"Công cụ / Thư viện": p["technologies"],
                                       "Vai trò trong dự án": [TECH_DESC.get(t, "—") for t in p["technologies"]]}),
                         hide_index=True)
            st.markdown("**Phương pháp:** " + chips(p["methods"], "method"), unsafe_allow_html=True)
            if case.get("measures"):
                st.markdown("**Các measure DAX chính**")
                st.markdown(chips(case["measures"], "data"), unsafe_allow_html=True)


    _dialog = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)
    if _dialog:
        @_dialog("📂 Chi tiết dự án", width="large")
        def open_project_dialog(pid):
            render_project_detail(projects_df[projects_df["project_id"] == pid].iloc[0], "dlg")

    # =====================================================================
    # PHẦN 3: LỌC DỰ ÁN XỬ LÝ DỮ LIỆU THEO CÔNG NGHỆ
    # =====================================================================
    section_title("3", "Dự án xử lý dữ liệu")

    FILTER_GROUPS = {
        "Ngôn ngữ": ["Python", "R", "SQL"],
        "Công cụ": ["Pandas", "NumPy", "Excel", "Power BI", "Tableau"],
        "Phương pháp": ["Data Cleaning", "EDA", "Statistical Analysis", "Machine Learning"],
        "Loại dữ liệu": ["Structured Data", "Text Data", "Time Series", "Image Data"],
    }


    def match_group(tags, selected_items, mode):
        if not selected_items:
            return True
        if mode == "all":
            return all(s in tags for s in selected_items)
        return any(s in tags for s in selected_items)


    show_all = st.toggle("Hiển thị tất cả dự án", value=True)
    selections, mode = {}, "any"
    if not show_all:
        filter_cols = st.columns(4)
        for col, (group_name, options) in zip(filter_cols, FILTER_GROUPS.items()):
            with col:
                selections[group_name] = st.multiselect(group_name, options, key=f"filter_{group_name}")
        mode_label = st.radio("Trong cùng một nhóm, dự án phải có:",
                              ["Ít nhất một mục đã chọn (OR)", "Tất cả các mục đã chọn (AND)"], horizontal=True)
        mode = "all" if "AND" in mode_label else "any"
        st.caption("Giữa các nhóm khác nhau luôn kết hợp bằng AND. Ví dụ: Ngôn ngữ = Python **và** Phương pháp = EDA.")

    mask = projects_df["tags"].apply(lambda t: all(match_group(t, sel, mode) for sel in selections.values()))
    filtered = projects_df[mask]

    k1, k2, k3 = st.columns(3)
    k1.metric("Số dự án sau khi lọc", f"{len(filtered)} / {len(projects_df)}")
    k2.metric("Tổng số bản ghi đã xử lý", fmt_int(filtered["num_records"].fillna(0).sum()))
    k3.metric("Số công nghệ được dùng", len({t for techs in filtered["technologies"] for t in techs}))

    active = [f"{g}: {', '.join(v)}" for g, v in selections.items() if v]
    if active:
        st.info("Đang lọc theo — " + " | ".join(active))

    if filtered.empty:
        st.warning("Không có dự án nào khớp với điều kiện lọc. Hãy bỏ bớt điều kiện.")
    else:
        ov1, ov2 = st.columns(2)
        # Biểu đồ dự án 1: dòng thời gian, tooltip gồm tên, công nghệ và chỉ số chính
        tl = filtered.assign(tech_str=filtered["technologies"].apply(lambda t: wrap(", ".join(t), 40)),
                             name_wrapped=filtered["project_name"].apply(lambda s: wrap(s, 45)))
        ftl = px.timeline(tl, x_start="start_date", x_end="end_date", y="project_id", color="project_category",
                          custom_data=["name_wrapped", "tech_str", "num_records", "num_attributes",
                                       "team_size", "duration_days"],
                          title="Dòng thời gian các dự án")
        ftl.update_traces(hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "📅 %{base|%d/%m/%Y} → %{x|%d/%m/%Y} (%{customdata[5]} ngày)<br>"
            "🛠️ Công nghệ: %{customdata[1]}<br>"
            "🗂️ Dữ liệu: %{customdata[2]:,} dòng × %{customdata[3]} cột<br>"
            "👥 Nhóm: %{customdata[4]} người<extra></extra>"))
        ftl.update_layout(yaxis=dict(title="", autorange="reversed"), legend_title="Loại dự án",
                          legend=dict(orientation="h", y=-0.25))
        ov1.plotly_chart(style_fig(ftl, 340))

        # Biểu đồ dự án 2: tần suất công nghệ, tooltip liệt kê dự án dùng công nghệ đó
        ex = filtered[["project_id", "technologies"]].explode("technologies")
        tc = ex.groupby("technologies").agg(n=("project_id", "size"),
                                            projects=("project_id", lambda s: ", ".join(s))).reset_index()
        tc = tc.sort_values("n")
        ftc = px.bar(tc, x="n", y="technologies", orientation="h", color="n", custom_data=["projects"],
                     color_continuous_scale=["#C7D2FE", "#6366F1", "#DB2777"],
                     labels={"n": "Số dự án", "technologies": "Công nghệ"},
                     title="Công nghệ sử dụng trong các dự án đã lọc")
        ftc.update_traces(hovertemplate="<b>%{y}</b><br>Dùng trong <b>%{x}</b> dự án<br>"
                                        "Dự án: %{customdata[0]}<extra></extra>")
        ftc.update_layout(coloraxis_showscale=False, xaxis=dict(dtick=1))
        ov2.plotly_chart(style_fig(ftc, 340))

        for _, p in filtered.iterrows():
            with st.container(border=True):
                st.markdown(f'<div class="proj-head"><h3>{p["project_id"]} · {p["project_name"]}</h3>'
                            f'<small>{p["project_category"]} • {p["start_date"]:%d/%m/%Y} → '
                            f'{p["end_date"]:%d/%m/%Y} • Nhóm {p["team_size"]} người</small></div>',
                            unsafe_allow_html=True)
                left, right = st.columns([3, 2])
                with left:
                    st.markdown(f"**Mô tả bài toán:** {p['description']}")
                    st.markdown(f"**Nguồn dữ liệu:** {p['dataset']}")
                    r1, r2 = st.columns(2)
                    r1.metric("Số bản ghi", fmt_int(p["num_records"]))
                    r2.metric("Số thuộc tính", fmt_int(p["num_attributes"]))
                    st.markdown(f"**Công nghệ:** {chips(p['technologies'], 'tech')}", unsafe_allow_html=True)
                    st.markdown(f"**Phương pháp:** {chips(p['methods'], 'method')}", unsafe_allow_html=True)
                    st.markdown(f"**Loại dữ liệu:** {chips(p['data_types'], 'data')}", unsafe_allow_html=True)
                    st.markdown(f"**Kết quả đạt được:** {p['results']}")
                    if st.button("🔎 Xem chi tiết dự án", key=f"open_{p['project_id']}", type="primary"):
                        if _dialog:
                            open_project_dialog(p["project_id"])
                        else:
                            st.session_state["detail_project"] = p["project_id"]
                            st.info("Kéo xuống phần 4 để xem chi tiết.")
                with right:
                    img = p.get("image_path")
                    if isinstance(img, str) and (BASE_DIR / img).exists():
                        st.image(str(BASE_DIR / img), caption="Hình ảnh báo cáo")
                    else:
                        _, clean_df = make_samples(p["project_id"])
                        st.plotly_chart(analysis_charts(p["project_id"], clean_df)[0],
                                        key=f"card_{p['project_id']}")
                        st.caption(f"Biểu đồ minh họa (dữ liệu mẫu). Thêm ảnh thật vào `{img}` để thay thế.")

    # =====================================================================
    # PHẦN 4: TRANG CHI TIẾT DỰ ÁN
    # =====================================================================
    section_title("4", "Chi tiết dự án phân tích dữ liệu")
    st.caption("Chọn một dự án bên dưới, hoặc bấm **🔎 Xem chi tiết dự án** ở phần 3 để mở dạng cửa sổ (Modal).")

    pid_list = projects_df["project_id"].tolist()
    if st.session_state.get("detail_project") not in pid_list:
        st.session_state["detail_project"] = pid_list[0]
    st.selectbox("Chọn dự án", pid_list, key="detail_project",
                 format_func=lambda x: f"{x} · {PROJECT_NAMES.get(x, x)}")
    render_project_detail(projects_df[projects_df["project_id"] == st.session_state["detail_project"]].iloc[0],
                          "page")


# #####################################################################
#                      TAB 2: DASHBOARD CÁ NHÂN
# Dữ liệu: grades.csv, skill_history.csv, goals.csv, certificates_data_v2.csv
#          + skills.csv, projects.csv, project_details.csv (dùng chung với tab 1)
# #####################################################################
GRADE_SCALE = [(8.5, "A", 4.0), (8.0, "B+", 3.5), (7.0, "B", 3.0), (6.5, "C+", 2.5),
               (5.5, "C", 2.0), (5.0, "D+", 1.5), (4.0, "D", 1.0), (0, "F", 0.0)]
PASS_SCORE, GOOD_SCORE = 5.0, 8.0
STATUS_COLORS = {"Đạt": "#10B981", "Chưa đạt": "#EF4444", "Đang học": "#94A3B8",
                 "Còn hiệu lực": "#10B981", "Sắp hết hạn": "#F59E0B", "Hết hạn": "#EF4444",
                 "Đang theo học": "#6366F1", "Hoàn thành": "#10B981", "Đang thực hiện": "#F59E0B"}
IMPROVE_TIPS = {
    "Lập trình & xử lý dữ liệu": "luyện thêm bài tập Pandas/SQL trên Kaggle, LeetCode SQL",
    "Phân tích & khai phá dữ liệu": "làm thêm dự án EDA với dữ liệu thật và viết insight rõ ràng",
    "Trực quan hóa dữ liệu": "thiết kế thêm dashboard, học nguyên tắc chọn biểu đồ",
    "Xây dựng mô hình Machine Learning": "hoàn thành một dự án ML trọn vẹn (Regression/Classification) và đưa lên GitHub",
    "Nghiên cứu & giải quyết vấn đề": "chọn bài toán thực tế, đặt câu hỏi phân tích và kiểm chứng bằng số liệu",
    "Làm việc nhóm & quản lý dự án": "tham gia thêm dự án nhóm, thử vai trò điều phối và lập kế hoạch",
}


def score_info(score):
    """Điểm hệ 10 -> (điểm chữ, điểm hệ 4)."""
    if pd.isna(score):
        return "—", np.nan
    for threshold, letter, point in GRADE_SCALE:
        if score >= threshold:
            return letter, point
    return "F", 0.0


def weighted_gpa(df):
    d = df.dropna(subset=["score"])
    return (d["score"] * d["credits"]).sum() / d["credits"].sum() if d["credits"].sum() else np.nan


def weighted_gpa4(df):
    d = df.dropna(subset=["score"])
    return (d["gpa4"] * d["credits"]).sum() / d["credits"].sum() if d["credits"].sum() else np.nan


def cert_status(row):
    if str(row["status"]).strip().lower() in ("in progress", "đang học", "đang theo học"):
        return "Đang theo học"
    if pd.isna(row["expiry_date"]):
        return "Còn hiệu lực"
    days = (row["expiry_date"] - TODAY).days
    return "Hết hạn" if days < 0 else ("Sắp hết hạn" if days <= 60 else "Còn hiệu lực")


@st.cache_data
def load_dashboard_data():
    grades = pd.read_csv(BASE_DIR / "grades.csv", parse_dates=["semester_start"])
    grades[["letter", "gpa4"]] = grades["score"].apply(lambda s: pd.Series(score_info(s)))
    hist = pd.read_csv(BASE_DIR / "skill_history.csv")
    hist["month"] = pd.to_datetime(hist["month"])
    certs = pd.read_csv(BASE_DIR / "certificates_data_v2.csv", parse_dates=["issue_date", "expiry_date"])
    goals = pd.read_csv(BASE_DIR / "goals.csv")
    return grades, hist, certs, goals


def kpi_card(icon, title, value, desc, color):
    return (f'<div class="kpi-card" style="border-top:5px solid {color}">'
            f'<div class="kpi-top"><span class="kpi-icon" style="background:{hex_to_rgba(color, .15)}">{icon}</span>'
            f'<span class="kpi-title">{title}</span></div>'
            f'<div class="kpi-value" style="color:{color}">{value}</div>'
            f'<div class="kpi-desc">{desc}</div></div>')


def evaluate_goals(goals, grades, hist_latest, certs, n_projects, n_skills):
    """Tính giá trị hiện tại của từng mục tiêu từ dữ liệu -> tự cập nhật khi dữ liệu thay đổi."""
    graded = grades.dropna(subset=["score"])
    failed = set(graded.loc[graded["status"] == "Chưa đạt", "course_code"])
    passed = set(graded.loc[graded["status"] == "Đạt", "course_code"].str.rstrip("R"))
    auto = {
        "gpa": round(weighted_gpa(grades), 2),
        "credits": int(graded.loc[graded["status"] == "Đạt", "credits"].sum()),
        "failed_open": len([c for c in failed if c not in passed]),
        "certificates": int((certs["cert_status"] != "Đang theo học").sum()),
        "projects": n_projects,
        "skills": n_skills,
    }
    rows = []
    for g in goals.itertuples():
        metric = str(g.metric) if pd.notna(g.metric) else ""
        if metric in auto:
            cur = auto[metric]
        elif metric.startswith("skill:"):
            cur = hist_latest.loc[hist_latest["skill_name"] == metric[6:], "proficiency"].mean()
        elif metric.startswith("group:"):
            cur = hist_latest.loc[hist_latest["group"] == metric[6:], "proficiency"].mean()
        else:
            cur = g.manual_current
        cur = round(float(cur), 1) if pd.notna(cur) else np.nan
        if g.direction == "lower":
            achieved = pd.notna(cur) and cur <= g.target
            progress = 1.0 if achieved else (g.target / cur if g.target and cur else 0.0)
        else:
            achieved = pd.notna(cur) and cur >= g.target
            progress = min(cur / g.target, 1.0) if pd.notna(cur) and g.target else 0.0
        rows.append({"Mục tiêu": g.goal_name, "Nhóm": g.category, "Hiện tại": cur, "Mục tiêu đặt ra": g.target,
                     "Đơn vị": g.unit, "Hạn": g.deadline, "Tiến độ": round(progress * 100),
                     "Trạng thái": "✅ Đạt" if achieved else "⏳ Chưa đạt"})
    return pd.DataFrame(rows)


def render_dashboard():
    try:
        grades, hist, certs, goals = load_dashboard_data()
    except FileNotFoundError as e:
        st.error(f"Không tìm thấy file dữ liệu: **{e.filename}**. Hãy để grades.csv, skill_history.csv, "
                 "goals.csv, certificates_data_v2.csv cùng thư mục với lab5.py.")
        return

    certs = certs.copy()
    certs["cert_status"] = certs.apply(cert_status, axis=1)
    certs["year"] = certs["issue_date"].dt.year
    hist = hist.merge(skills_df[["skill_name", "group"]], on="skill_name", how="inner")  # bỏ kỹ năng bị loại
    proj = projects_df.copy()
    proj["status"] = np.where(proj["end_date"] < TODAY, "Hoàn thành", "Đang thực hiện")
    sem_order = grades.drop_duplicates("semester_id").sort_values("semester_start")
    sem_names = sem_order["semester_name"].tolist()
    sem_label = dict(zip(sem_order["semester_name"], sem_order["semester_id"] + " · " + sem_order["semester_name"]))

    # =================================================================
    # PHẦN 6: BỘ LỌC (đặt ở sidebar, áp dụng cho toàn bộ Dashboard)
    # =================================================================
    filter_keys = ["f_years", "f_sems", "f_dates", "f_groups", "f_pcats", "f_techs"]

    def reset_filters():
        for k in filter_keys:
            st.session_state.pop(k, None)

    min_date = min(certs["issue_date"].min(), grades["semester_start"].min(), hist["month"].min()).date()
    max_date = TODAY.date()
    with st.sidebar:
        st.markdown("---")
        st.markdown("## 🎛️ Bộ lọc Dashboard")
        years_all = sem_order["academic_year"].unique().tolist()
        f_years = st.multiselect("📅 Năm học", years_all, default=years_all, key="f_years")
        sem_options = sem_order.loc[sem_order["academic_year"].isin(f_years), "semester_name"].tolist()
        f_sems = st.multiselect("🗓️ Học kỳ", sem_options, default=sem_options, key="f_sems",
                                format_func=lambda s: sem_label[s])
        dates = st.date_input("⏱️ Khoảng thời gian theo dõi", value=(min_date, max_date),
                              min_value=min_date, max_value=max_date, key="f_dates", format="DD/MM/YYYY")
        f_groups = st.multiselect("🧩 Nhóm kỹ năng", CATEGORIES, default=CATEGORIES, key="f_groups")
        f_pcats = st.multiselect("📂 Lĩnh vực dự án", sorted(proj["project_category"].unique()), key="f_pcats",
                                 placeholder="Tất cả lĩnh vực")
        f_techs = st.multiselect("🛠️ Công nghệ dự án", sorted({t for ts in proj["technologies"] for t in ts}),
                                 key="f_techs", placeholder="Tất cả công nghệ")
        st.button("↺ Đặt lại bộ lọc", on_click=reset_filters)

    d_start, d_end = (dates if isinstance(dates, (list, tuple)) and len(dates) == 2 else (min_date, max_date))
    d_start, d_end = pd.Timestamp(d_start), pd.Timestamp(d_end)

    g_f = grades[grades["semester_name"].isin(f_sems)]
    skills_f = skills_df[skills_df["group"].isin(f_groups)]
    h_f = hist[hist["group"].isin(f_groups) & hist["month"].between(d_start, d_end)]
    c_f = certs[certs["issue_date"].between(d_start, d_end) | (certs["cert_status"] == "Đang theo học")]
    p_f = proj[(proj["start_date"] <= d_end) & (proj["end_date"] >= d_start)]
    if f_pcats:
        p_f = p_f[p_f["project_category"].isin(f_pcats)]
    if f_techs:
        p_f = p_f[p_f["technologies"].map(lambda ts: any(t in ts for t in f_techs)).astype(bool)]

    section_title("6", "Bộ lọc & tương tác Dashboard")
    active = [f"📅 {len(f_years)}/{len(years_all)} năm học", f"🗓️ {len(f_sems)}/{len(sem_names)} học kỳ",
              f"⏱️ {d_start:%d/%m/%Y} → {d_end:%d/%m/%Y}", f"🧩 {len(f_groups)}/{len(CATEGORIES)} nhóm kỹ năng",
              f"📂 {', '.join(f_pcats) if f_pcats else 'Tất cả lĩnh vực'}",
              f"🛠️ {', '.join(f_techs) if f_techs else 'Tất cả công nghệ'}"]
    st.markdown('<div class="filter-bar">' + "".join(f'<span class="fchip">{a}</span>' for a in active)
                + '</div>', unsafe_allow_html=True)
    st.caption("Chỉnh bộ lọc ở thanh bên trái (sidebar). Mọi KPI và biểu đồ bên dưới tự cập nhật theo bộ lọc. "
               "Di chuột lên biểu đồ để xem chi tiết.")

    # =================================================================
    # PHẦN 1: KPI CÁ NHÂN
    # =================================================================
    section_title("1", "Tổng quan KPI cá nhân")
    latest_month = hist["month"].max()
    hist_latest = hist[hist["month"] == latest_month]
    goal_df = evaluate_goals(goals, grades, hist_latest, certs, len(projects_df), len(skills_df))
    n_goal_ok = (goal_df["Trạng thái"] == "✅ Đạt").sum()

    graded_f = g_f.dropna(subset=["score"])
    gpa_f, gpa4_f = weighted_gpa(g_f), weighted_gpa4(g_f)
    credits_done = graded_f.loc[graded_f["status"] == "Đạt", "credits"].sum()
    credits_now = g_f.loc[g_f["status"] == "Đang học", "credits"].sum()
    c_done = c_f[c_f["cert_status"] != "Đang theo học"]
    cards = [
        ("🧠", "Tổng số kỹ năng", len(skills_f),
         f"Kỹ năng đã học và tích lũy, thuộc {skills_f['group'].nunique()} nhóm chuyên môn", "#6366F1"),
        ("📁", "Tổng số dự án", len(p_f),
         f"{(p_f['status'] == 'Hoàn thành').sum()} hoàn thành · {(p_f['status'] == 'Đang thực hiện').sum()} đang thực hiện",
         "#0EA5E9"),
        ("🏅", "Tổng số chứng chỉ", len(c_done),
         f"{(c_done['cert_status'] == 'Còn hiệu lực').sum()} còn hiệu lực · "
         f"{(c_f['cert_status'] == 'Đang theo học').sum()} đang theo học", "#F59E0B"),
        ("🎓", "GPA", f"{gpa_f:.2f}" if pd.notna(gpa_f) else "—",
         f"Thang 10 · quy đổi ≈ {gpa4_f:.2f}/4 · {graded_f['semester_id'].nunique()} học kỳ đã chọn"
         if pd.notna(gpa_f) else "Chưa có điểm trong học kỳ đã chọn", "#EC4899"),
        ("📚", "Số tín chỉ", int(credits_done),
         f"Tín chỉ đã hoàn thành (môn đạt) · {int(credits_now)} tín chỉ đang học", "#10B981"),
        ("🎯", "Tỷ lệ hoàn thành mục tiêu", f"{n_goal_ok / len(goal_df):.0%}" if len(goal_df) else "—",
         f"{n_goal_ok}/{len(goal_df)} mục tiêu học tập & kỹ năng đã đạt · tiến độ TB {goal_df['Tiến độ'].mean():.0f}%",
         "#8B5CF6"),
    ]
    for row in (cards[:3], cards[3:]):
        cols = st.columns(3)
        for col, c in zip(cols, row):
            col.markdown(kpi_card(*c), unsafe_allow_html=True)

    with st.expander("🎯 Chi tiết các mục tiêu (tự tính lại khi dữ liệu thay đổi)"):
        st.dataframe(goal_df, hide_index=True, column_config={
            "Tiến độ": st.column_config.ProgressColumn("Tiến độ", min_value=0, max_value=100, format="%d%%")})
        st.caption("Sửa mục tiêu trong goals.csv. Cột metric = gpa / credits / failed_open / certificates / projects / "
                   "skills / skill:<tên kỹ năng> / group:<tên nhóm> thì giá trị hiện tại được tính tự động; "
                   "để trống metric thì lấy cột manual_current.")

    # =================================================================
    # PHẦN 2: KẾT QUẢ HỌC TẬP
    # =================================================================
    section_title("2", "Thống kê & đánh giá kết quả học tập")
    st.markdown('<div class="sample-note">⚠️ grades.csv hiện là bảng điểm mẫu, khớp GPA 8.0 trong education.csv. '
                'Hãy thay bằng bảng điểm thật của bạn.</div>', unsafe_allow_html=True)
    if graded_f.empty:
        st.warning("Không có môn nào đã có điểm trong học kỳ đã chọn.")
    else:
        n_pass = (graded_f["status"] == "Đạt").sum()
        n_fail = (graded_f["status"] == "Chưa đạt").sum()
        n_good = (graded_f["score"] >= GOOD_SCORE).sum()
        a1, a2, a3, a4, a5 = st.columns(5)
        a1.metric("GPA (thang 10)", f"{gpa_f:.2f}")
        a2.metric("Tín chỉ hoàn thành", int(credits_done))
        a3.metric("Môn đạt", int(n_pass))
        a4.metric("Môn chưa đạt", int(n_fail))
        a5.metric("Tỷ lệ môn tốt (≥ 8.0)", f"{n_good / len(graded_f):.0%}")

        sem_rows = []
        for (sid, sname, ay), x in graded_f.groupby(["semester_id", "semester_name", "academic_year"]):
            sem_rows.append({"semester_id": sid, "semester_name": sname, "academic_year": ay,
                             "gpa": weighted_gpa(x), "gpa4": weighted_gpa4(x), "credits": x["credits"].sum(),
                             "n_courses": len(x), "n_good": int((x["score"] >= GOOD_SCORE).sum()),
                             "best": x.loc[x["score"].idxmax(), "course_name"]})
        sem_stats = pd.DataFrame(sem_rows).sort_values("semester_id").reset_index(drop=True)
        cum = []
        for sid in sem_stats["semester_id"]:
            cum.append(weighted_gpa(graded_f[graded_f["semester_id"] <= sid]))
        sem_stats["cum_gpa"] = cum

        b1, b2 = st.columns(2)
        fb = px.bar(sem_stats, x="semester_name", y="gpa", color="gpa", text_auto=".2f",
                    color_continuous_scale=["#FBCFE8", "#EC4899", "#7C3AED"],
                    custom_data=["academic_year", "gpa4", "credits", "n_courses", "n_good", "best"],
                    title="So sánh GPA giữa các học kỳ")
        fb.update_traces(hovertemplate=(
            "<b>%{x}</b> (năm học %{customdata[0]})<br>GPA: <b>%{y:.2f}</b>/10 · ≈ %{customdata[1]:.2f}/4<br>"
            "Tín chỉ: %{customdata[2]} · Số môn: %{customdata[3]}<br>Môn ≥ 8.0: %{customdata[4]}<br>"
            "Môn điểm cao nhất: %{customdata[5]}<extra></extra>"))
        fb.update_layout(coloraxis_showscale=False, yaxis=dict(range=[0, 10], title="GPA"), xaxis_title="")
        b1.plotly_chart(style_fig(fb, 380))

        fl = go.Figure()
        fl.add_scatter(x=sem_stats["semester_name"], y=sem_stats["gpa"], name="GPA học kỳ", mode="lines+markers",
                       line=dict(color="#6366F1", width=3), marker=dict(size=9),
                       hovertemplate="<b>%{x}</b><br>GPA học kỳ: <b>%{y:.2f}</b><extra></extra>")
        fl.add_scatter(x=sem_stats["semester_name"], y=sem_stats["cum_gpa"], name="GPA tích lũy",
                       mode="lines+markers", line=dict(color="#EC4899", width=3, dash="dot"),
                       hovertemplate="<b>%{x}</b><br>GPA tích lũy: <b>%{y:.2f}</b><extra></extra>")
        fl.add_hline(y=GOOD_SCORE, line_dash="dash", line_color="#10B981", annotation_text="Mức Giỏi 8.0")
        fl.update_layout(title="Xu hướng GPA theo thời gian", yaxis=dict(range=[5, 10], title="GPA"),
                         legend=dict(orientation="h", y=-0.2))
        b2.plotly_chart(style_fig(fl, 380))

        b3, b4 = st.columns([2, 3])
        status_cnt = g_f["status"].value_counts().reindex(["Đạt", "Chưa đạt", "Đang học"]).dropna()
        fd = go.Figure(go.Pie(labels=status_cnt.index, values=status_cnt.values, hole=.55, sort=False,
                              marker=dict(colors=[STATUS_COLORS[s] for s in status_cnt.index]),
                              hovertemplate="<b>%{label}</b><br>Số môn: %{value}<br>Tỷ lệ: %{percent}<extra></extra>"))
        fd.update_layout(title="Tỷ lệ môn đạt / chưa đạt",
                         annotations=[dict(text=f"{len(g_f)}<br>môn", showarrow=False, font_size=18)])
        b3.plotly_chart(style_fig(fd, 380))

        hm_mode = b4.radio("Heatmap theo", ["Nhóm môn học", "Từng môn học"], horizontal=True, key="hm_mode")
        hm_col = "course_group" if hm_mode == "Nhóm môn học" else "course_name"
        pv = (graded_f.groupby([hm_col, "semester_name"])["score"].mean().unstack()
              .reindex(columns=[s for s in sem_names if s in graded_f["semester_name"].unique()]))
        fh = px.imshow(pv, text_auto=".1f", color_continuous_scale="RdYlGn", zmin=4, zmax=10, aspect="auto",
                       labels=dict(color="Điểm"), title=f"Điểm số theo {hm_mode.lower()} và học kỳ")
        fh.update_traces(hovertemplate="Học kỳ: <b>%{x}</b><br>" + ("Nhóm môn" if hm_col == "course_group" else "Môn học")
                         + ": <b>%{y}</b><br>Điểm TB: <b>%{z:.2f}</b><extra></extra>")
        fh.update_layout(xaxis_title="", yaxis_title="")
        b4.plotly_chart(style_fig(fh, 330 if hm_col == "course_group" else 640))

        cs = graded_f.sort_values("score")
        fc = px.bar(cs, x="score", y="course_name", orientation="h", color="status", text="score",
                    color_discrete_map=STATUS_COLORS,
                    custom_data=["semester_name", "course_code", "credits", "letter", "course_group"],
                    title="Điểm của từng môn học", labels={"status": "Kết quả"})
        fc.update_traces(texttemplate="%{x:.1f}", textposition="outside", hovertemplate=(
            "<b>%{y}</b> (%{customdata[1]})<br>Học kỳ: %{customdata[0]}<br>Nhóm: %{customdata[4]}<br>"
            "Điểm: <b>%{x:.1f}</b> · Điểm chữ: %{customdata[3]}<br>Tín chỉ: %{customdata[2]}<extra></extra>"))
        fc.add_vline(x=PASS_SCORE, line_dash="dash", line_color="#EF4444", annotation_text="Đạt 5.0")
        fc.update_layout(xaxis=dict(range=[0, 10.8], title="Điểm"), yaxis_title="",
                         legend=dict(orientation="h", y=-0.08))
        st.plotly_chart(style_fig(fc, 160 + 26 * len(cs)))

        st.markdown("#### 🔄 So sánh hai học kỳ")
        graded_sems = [s for s in sem_names if s in graded_f["semester_name"].unique()]
        if len(graded_sems) < 2:
            st.info("Cần chọn ít nhất 2 học kỳ đã có điểm để so sánh.")
        else:
            s1c, s2c = st.columns(2)
            s1 = s1c.selectbox("Học kỳ A", graded_sems, index=len(graded_sems) - 2, key="cmp_a",
                               format_func=lambda s: sem_label[s])
            s2 = s2c.selectbox("Học kỳ B", graded_sems, index=len(graded_sems) - 1, key="cmp_b",
                               format_func=lambda s: sem_label[s])
            A, B = graded_f[graded_f["semester_name"] == s1], graded_f[graded_f["semester_name"] == s2]
            m = st.columns(4)
            m[0].metric(f"GPA {s2}", f"{weighted_gpa(B):.2f}", delta=f"{weighted_gpa(B) - weighted_gpa(A):+.2f} so với {s1}")
            m[1].metric("Tín chỉ", int(B["credits"].sum()), delta=int(B["credits"].sum() - A["credits"].sum()))
            m[2].metric("Số môn", len(B), delta=len(B) - len(A))
            gA, gB = (A["score"] >= GOOD_SCORE).mean(), (B["score"] >= GOOD_SCORE).mean()
            m[3].metric("Tỷ lệ môn ≥ 8.0", f"{gB:.0%}", delta=f"{(gB - gA) * 100:+.0f} điểm %")
            cmp = (pd.concat([A, B]).groupby(["semester_name", "course_group"])
                   .agg(score=("score", "mean"), n=("score", "size"),
                        courses=("course_name", lambda s: "<br>• ".join(s))).reset_index())
            fcmp = px.bar(cmp, x="course_group", y="score", color="semester_name", barmode="group", text_auto=".1f",
                          custom_data=["n", "courses"], color_discrete_sequence=["#94A3B8", "#6366F1"],
                          labels={"course_group": "Nhóm môn", "score": "Điểm TB", "semester_name": "Học kỳ"},
                          title=f"Điểm trung bình theo nhóm môn: {s1} và {s2}")
            fcmp.update_traces(hovertemplate="<b>%{fullData.name}</b> · %{x}<br>Điểm TB: <b>%{y:.2f}</b><br>"
                                             "Số môn: %{customdata[0]}<br>• %{customdata[1]}<extra></extra>")
            fcmp.update_layout(yaxis=dict(range=[0, 10]))
            st.plotly_chart(style_fig(fcmp, 380))

        with st.expander("📋 Bảng điểm chi tiết"):
            view_sem = st.selectbox("Chọn học kỳ", ["Tất cả"] + f_sems, key="grade_table_sem",
                                    format_func=lambda s: s if s == "Tất cả" else sem_label[s])
            tbl = g_f if view_sem == "Tất cả" else g_f[g_f["semester_name"] == view_sem]
            st.dataframe(tbl[["semester_id", "semester_name", "course_code", "course_name", "course_group",
                              "credits", "score", "letter", "status"]].rename(columns={
                "semester_id": "HK", "semester_name": "Học kỳ", "course_code": "Mã môn", "course_name": "Môn học",
                "course_group": "Nhóm", "credits": "Tín chỉ", "score": "Điểm", "letter": "Điểm chữ",
                "status": "Kết quả"}), hide_index=True)

    # =================================================================
    # PHẦN 3: PHÁT TRIỂN KỸ NĂNG
    # =================================================================
    section_title("3", "Phân tích mức độ phát triển kỹ năng")
    st.markdown('<div class="sample-note">⚠️ skill_history.csv là số liệu ước tính theo tháng, suy ra từ số tháng '
                'kinh nghiệm, ngày dùng gần nhất và các dự án trong skills.csv. Bạn chỉnh lại theo tự đánh giá của mình.</div>',
                unsafe_allow_html=True)
    if h_f.empty:
        st.warning("Không có dữ liệu kỹ năng trong khoảng thời gian hoặc nhóm kỹ năng đã chọn.")
    else:
        last_m = h_f["month"].max()
        h_last = h_f[h_f["month"] == last_m]
        usage = h_f.groupby(["skill_name", "group"]).agg(usage=("usage_frequency", "mean"),
                                                        prof=("proficiency", "last")).reset_index()
        first = h_f.sort_values("month").groupby("skill_name").first()
        last = h_f.sort_values("month").groupby("skill_name").last()
        growth = pd.DataFrame({"start": first["proficiency"], "end": last["proficiency"],
                               "from": first["month"], "to": last["month"]})
        growth["delta"] = growth["end"] - growth["start"]
        growth = growth.join(skills_df.set_index("skill_name")["group"])

        c1, c2 = st.columns(2)
        cnt = skills_f.groupby("group").agg(n=("skill_name", "size"),
                                            names=("skill_name", lambda s: ", ".join(s))).reset_index()
        fcnt = px.bar(cnt.sort_values("n"), x="n", y="group", orientation="h", color="group", text="n",
                      color_discrete_map=CAT_COLORS, custom_data=["names"],
                      labels={"n": "Số kỹ năng", "group": ""}, title="Số lượng kỹ năng theo nhóm")
        fcnt.update_traces(hovertemplate="<b>%{y}</b><br>Số kỹ năng: <b>%{x}</b><br>%{customdata[0]}<extra></extra>")
        fcnt.update_layout(showlegend=False, xaxis=dict(dtick=1))
        c1.plotly_chart(style_fig(fcnt, 380))

        grp = usage.groupby("group").agg(usage=("usage", "mean"), prof=("prof", "mean"),
                                         n=("skill_name", "size")).reindex(
            [g for g in CATEGORIES if g in usage["group"].unique()])
        if len(grp) >= 3:
            fr = go.Figure()
            for col_name, label, color in [("usage", "Mức độ sử dụng", "#EC4899"), ("prof", "Mức thành thạo", "#6366F1")]:
                vals = grp[col_name].round(1).tolist()
                fr.add_trace(go.Scatterpolar(
                    r=vals + [vals[0]], theta=grp.index.tolist() + [grp.index[0]], fill="toself", name=label,
                    line=dict(color=color, width=2.5), fillcolor=hex_to_rgba(color, .2),
                    customdata=grp["n"].tolist() + [grp["n"].iloc[0]],
                    hovertemplate="<b>%{theta}</b><br>" + label + ": <b>%{r:.0f}</b>/100<br>"
                                  "Số kỹ năng: %{customdata}<extra></extra>"))
            fr.update_layout(title="Mức độ sử dụng và thành thạo theo nhóm kỹ năng",
                             polar=dict(radialaxis=dict(range=[0, 100])), legend=dict(orientation="h", y=-0.15))
            c2.plotly_chart(style_fig(fr, 380))
        else:
            c2.info("Cần chọn ít nhất 3 nhóm kỹ năng để vẽ radar.")

        trend_mode = st.radio("Theo dõi phát triển", ["Theo nhóm kỹ năng", "Theo từng kỹ năng"], horizontal=True,
                              key="trend_mode")
        if trend_mode == "Theo nhóm kỹ năng":
            tr = h_f.groupby(["month", "group"]).agg(prof=("proficiency", "mean"), use=("usage_frequency", "mean"),
                                                     n=("skill_name", "nunique")).reset_index()
            ft = px.line(tr, x="month", y="prof", color="group", color_discrete_map=CAT_COLORS, markers=True,
                         custom_data=["use", "n"], labels={"month": "Tháng", "prof": "Mức thành thạo", "group": "Nhóm"},
                         title="Sự phát triển của các nhóm kỹ năng theo tháng")
            ft.update_traces(hovertemplate="<b>%{fullData.name}</b> · %{x|%m/%Y}<br>Thành thạo TB: <b>%{y:.0f}</b>/100"
                                           "<br>Mức độ sử dụng TB: %{customdata[0]:.0f}/100<br>"
                                           "Số kỹ năng: %{customdata[1]}<extra></extra>")
        else:
            opts = sorted(h_f["skill_name"].unique())
            default = [s for s in growth.sort_values("end", ascending=False).index if s in opts][:5]
            pick = st.multiselect("Chọn kỹ năng", opts, default=default, key="trend_skills")
            tr = h_f[h_f["skill_name"].isin(pick)]
            ft = px.line(tr, x="month", y="proficiency", color="skill_name", markers=True,
                         custom_data=["usage_frequency", "group"],
                         labels={"month": "Tháng", "proficiency": "Mức thành thạo", "skill_name": "Kỹ năng"},
                         title="Sự phát triển của từng kỹ năng theo tháng")
            ft.update_traces(hovertemplate="<b>%{fullData.name}</b> (%{customdata[1]}) · %{x|%m/%Y}<br>"
                                           "Thành thạo: <b>%{y}</b>/100<br>Mức độ sử dụng: %{customdata[0]}/100"
                                           "<extra></extra>")
        ft.update_layout(yaxis=dict(range=[0, 100]), legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(style_fig(ft, 430))

        fu = px.bar(usage.sort_values("usage"), x="usage", y="skill_name", orientation="h", color="group",
                    color_discrete_map=CAT_COLORS, custom_data=["prof", "group"],
                    labels={"usage": "Mức độ thường xuyên sử dụng (0–100)", "skill_name": "", "group": "Nhóm"},
                    title=f"Mức độ thường xuyên sử dụng từng kỹ năng (TB {d_start:%m/%Y} → {d_end:%m/%Y})")
        fu.update_traces(hovertemplate="<b>%{y}</b> · %{customdata[1]}<br>Mức độ sử dụng: <b>%{x:.0f}</b>/100<br>"
                                       "Thành thạo hiện tại: %{customdata[0]}/100<extra></extra>")
        fu.update_layout(xaxis=dict(range=[0, 100]), legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(style_fig(fu, 160 + 24 * len(usage)))

        top_up = growth.sort_values("delta", ascending=False).head(3)
        weak = growth.sort_values("end").head(3)
        u1, u2 = st.columns(2)
        with u1:
            st.markdown("#### 🚀 Kỹ năng tiến bộ nhiều nhất")
            for name, r in top_up.iterrows():
                st.markdown(f'<div class="step"><b>{name}</b> ({r["group"]}): {r["start"]:.0f} → <b>{r["end"]:.0f}</b>'
                            f' <span style="color:#059669">(+{r["delta"]:.0f} điểm)</span> · '
                            f'{r["from"]:%m/%Y} → {r["to"]:%m/%Y}</div>', unsafe_allow_html=True)
        with u2:
            st.markdown("#### 🛠️ Kỹ năng cần cải thiện")
            for name, r in weak.iterrows():
                st.markdown(f'<div class="finding"><b>{name}</b> ({r["group"]}): mức thành thạo hiện tại '
                            f'<b>{r["end"]:.0f}/100</b>. {SKILL_DESC.get(name, "")}</div>', unsafe_allow_html=True)

    # =================================================================
    # PHẦN 4 (BONUS): NHÓM NĂNG LỰC NỔI BẬT
    # =================================================================
    section_title("4", "Các nhóm năng lực nổi bật (Bonus)")
    prof_now = hist_latest.set_index("skill_name")["proficiency"]
    graded_all = grades.dropna(subset=["score"])
    certs_ok = certs[certs["cert_status"] != "Đang theo học"]

    def skill_avg(groups=None, names=None):
        s = skills_df
        s = s[s["group"].isin(groups)] if groups else s[s["skill_name"].isin(names)]
        v = prof_now.reindex(s["skill_name"]).dropna()
        return v.mean() if len(v) else 0

    def course_avg(keywords):
        m = graded_all["course_name"].str.contains("|".join(keywords), case=False, regex=True)
        return graded_all.loc[m, "score"].mean() * 10 if m.any() else 0

    def cert_pts(cats, full=3):
        return min(certs_ok["cert_category"].isin(cats).sum() / full, 1) * 100

    def proj_pts(cond, full=2):
        return min(projects_df.apply(cond, axis=1).sum() / full, 1) * 100

    leader = projects_df["description"].str.contains("nhóm trưởng|trưởng nhóm|leader", case=False).any()
    COMPETENCIES = {
        "Lập trình & xử lý dữ liệu": [
            ("Kỹ năng Programming + Data Processing", .50, skill_avg(["Programming", "Data Processing"])),
            ("Điểm môn Python / Pandas / SQL", .20, course_avg(["Python", "Pandas", "SQL"])),
            ("Chứng chỉ Programming / Database / Data Engineering (3 = tối đa)", .15,
             cert_pts(["Programming", "Database", "Data Engineering"])),
            ("Dự án dùng Python hoặc Pandas (2 = tối đa)", .15,
             proj_pts(lambda p: bool({"Python", "Pandas"} & set(p["technologies"])))),
        ],
        "Phân tích & khai phá dữ liệu": [
            ("Kỹ năng Data Analysis", .50, skill_avg(["Data Analysis"])),
            ("Điểm môn EDA / Khai phá / Thống kê", .20, course_avg(["EDA", "Khai phá", "thống kê"])),
            ("Chứng chỉ Data Analysis / BI", .15, cert_pts(["Data Analysis", "Business Intelligence"])),
            ("Dự án có EDA / Statistical Analysis", .15,
             proj_pts(lambda p: bool({"EDA", "Statistical Analysis"} & set(p["methods"])))),
        ],
        "Trực quan hóa dữ liệu": [
            ("Kỹ năng Data Visualization", .50, skill_avg(["Data Visualization"])),
            ("Điểm môn Trực quan hóa / Power BI / Tableau", .20, course_avg(["Trực quan", "Power BI", "Tableau"])),
            ("Chứng chỉ Data Visualization / BI", .15, cert_pts(["Data Visualization", "Business Intelligence"])),
            ("Dự án thuộc lĩnh vực Visualization / BI", .15,
             proj_pts(lambda p: "Visualization" in p["project_category"] or "Business Intelligence" in p["project_category"],
                      full=1)),
        ],
        "Xây dựng mô hình Machine Learning": [
            ("Kỹ năng Machine Learning", .50, skill_avg(["Machine Learning"])),
            ("Điểm môn Học máy", .20, course_avg(["Học máy"])),
            ("Chứng chỉ Machine Learning (1 = tối đa)", .15, cert_pts(["Machine Learning"], full=1)),
            ("Dự án có Machine Learning", .15, proj_pts(lambda p: "Machine Learning" in p["methods"], full=1)),
        ],
        "Nghiên cứu & giải quyết vấn đề": [
            ("GPA tích lũy (thang 10 × 10)", .35, weighted_gpa(grades) * 10),
            ("Kỹ năng EDA + Statistical Analysis", .25,
             skill_avg(names=["Exploratory Data Analysis", "Statistical Analysis"])),
            ("Số dự án dữ liệu đã làm (3 = tối đa)", .20, min(len(projects_df) / 3, 1) * 100),
            ("Tổng số chứng chỉ (10 = tối đa)", .20, min(len(certs_ok) / 10, 1) * 100),
        ],
        "Làm việc nhóm & quản lý dự án": [
            ("Dự án làm theo nhóm (2 = tối đa)", .40, proj_pts(lambda p: p["team_size"] > 1)),
            ("Từng giữ vai trò nhóm trưởng", .30, 100 if leader else 0),
            ("Điểm môn Làm việc nhóm / Khởi sự / Dự án", .30, course_avg(["làm việc nhóm", "Khởi sự", "Dự án"])),
        ],
    }
    crit_rows, comp_rows = [], []
    for comp, crits in COMPETENCIES.items():
        total = sum(w * s for _, w, s in crits)
        weakest = min(crits, key=lambda c: c[2])
        strongest = max(crits, key=lambda c: c[2])
        comp_rows.append({"comp": comp, "score": round(total, 1), "weak": weakest[0], "weak_s": weakest[2],
                          "strong": strongest[0], "strong_s": strongest[2],
                          "detail": "<br>".join(f"• {n} ({w:.0%}): {s:.0f}" for n, w, s in crits)})
        crit_rows += [{"Nhóm năng lực": comp, "Tiêu chí": n, "Trọng số": f"{w:.0%}", "Điểm tiêu chí": round(s)}
                      for n, w, s in crits]
    comp_df = pd.DataFrame(comp_rows).sort_values("score", ascending=False).reset_index(drop=True)
    comp_df["rank"] = comp_df.index + 1

    medals = ["🥇", "🥈", "🥉"]
    mcols = st.columns(3)
    for i, col in enumerate(mcols):
        r = comp_df.iloc[i]
        color = ["#F59E0B", "#94A3B8", "#B45309"][i]
        col.markdown(kpi_card(medals[i], f"Top {i + 1}: {r['comp']}", f"{r['score']:.0f}/100",
                              f"Mạnh nhất ở: {r['strong']} ({r['strong_s']:.0f})", color), unsafe_allow_html=True)

    frk = px.bar(comp_df.sort_values("score"), x="score", y="comp", orientation="h", text="score",
                 color="score", color_continuous_scale=["#FDE68A", "#F59E0B", "#7C3AED"],
                 custom_data=["rank", "detail"], labels={"score": "Điểm tổng hợp", "comp": ""},
                 title="Xếp hạng các nhóm năng lực")
    frk.update_traces(texttemplate="%{x:.0f}", textposition="outside", hovertemplate=(
        "<b>#%{customdata[0]} · %{y}</b><br>Điểm tổng hợp: <b>%{x:.1f}</b>/100<br>%{customdata[1]}<extra></extra>"))
    frk.update_layout(coloraxis_showscale=False, xaxis=dict(range=[0, 110]))
    st.plotly_chart(style_fig(frk, 380))

    with st.expander("📐 Tiêu chí đánh giá và trọng số"):
        st.dataframe(pd.DataFrame(crit_rows), hide_index=True, column_config={
            "Điểm tiêu chí": st.column_config.ProgressColumn("Điểm tiêu chí", min_value=0, max_value=100, format="%d")})
        st.caption("Điểm nhóm = Σ (trọng số × điểm tiêu chí). Điểm kỹ năng lấy mức thành thạo tháng gần nhất "
                   "trong skill_history.csv; điểm môn học = điểm hệ 10 × 10.")

    top3 = comp_df.head(3)
    bottom = comp_df.tail(2)
    n1, n2 = st.columns(2)
    n1.markdown('<div class="info-box"><b>💪 Ưu điểm</b><br>' + "<br>".join(
        f"{medals[i]} <b>{r.comp}</b> ({r.score:.0f}/100): mạnh nhất ở {r.strong.lower()} ({r.strong_s:.0f})."
        for i, r in enumerate(top3.itertuples())) + "</div>", unsafe_allow_html=True)
    n2.markdown('<div class="finding"><b>📈 Năng lực cần cải thiện</b><br>' + "<br>".join(
        f"• <b>{r.comp}</b> ({r.score:.0f}/100): tiêu chí thấp nhất là {r.weak.lower()} ({r.weak_s:.0f}). "
        f"Gợi ý: {IMPROVE_TIPS.get(r.comp, '')}."
        for r in bottom.itertuples()) + "</div>", unsafe_allow_html=True)

    # =================================================================
    # PHẦN 5: CHỨNG CHỈ & DỰ ÁN
    # =================================================================
    section_title("5", "Thống kê chứng chỉ & dự án cá nhân")
    st.markdown("#### 🏅 Chứng chỉ")
    if c_f.empty:
        st.warning("Không có chứng chỉ nào trong khoảng thời gian đã chọn.")
    else:
        k = st.columns(5)
        k[0].metric("Đã đạt", int((c_f["cert_status"] != "Đang theo học").sum()))
        k[1].metric("Còn hiệu lực", int((c_f["cert_status"] == "Còn hiệu lực").sum()))
        k[2].metric("Sắp hết hạn (≤ 60 ngày)", int((c_f["cert_status"] == "Sắp hết hạn").sum()))
        k[3].metric("Hết hạn", int((c_f["cert_status"] == "Hết hạn").sum()))
        k[4].metric("Đang theo học", int((c_f["cert_status"] == "Đang theo học").sum()))

        e1, e2 = st.columns(2)
        cc = c_f.groupby("cert_category").agg(n=("cert_name", "size"),
                                              names=("cert_name", lambda s: "<br>• ".join(s))).reset_index()
        fcc = go.Figure(go.Pie(labels=cc["cert_category"], values=cc["n"], hole=.5, customdata=cc["names"],
                               marker=dict(colors=PALETTE),
                               hovertemplate="<b>%{label}</b><br>%{value} chứng chỉ (%{percent})<br>"
                                             "• %{customdata}<extra></extra>"))
        fcc.update_layout(title="Cơ cấu chứng chỉ theo lĩnh vực")
        e1.plotly_chart(style_fig(fcc, 420))

        cy = c_f.groupby(["year", "cert_status"]).agg(n=("cert_name", "size"),
                                                      names=("cert_name", lambda s: "<br>• ".join(s))).reset_index()
        cy["year"] = cy["year"].astype("Int64").astype(str)
        fcy = px.bar(cy, x="year", y="n", color="cert_status", color_discrete_map=STATUS_COLORS,
                     custom_data=["names"], labels={"year": "Năm đạt", "n": "Số chứng chỉ", "cert_status": "Trạng thái"},
                     title="Số chứng chỉ theo năm đạt được")
        fcy.update_traces(hovertemplate="<b>Năm %{x}</b> · %{fullData.name}<br>%{y} chứng chỉ<br>• %{customdata[0]}"
                                        "<extra></extra>")
        fcy.update_layout(yaxis=dict(dtick=1), legend=dict(orientation="h", y=-0.2))
        e2.plotly_chart(style_fig(fcy, 420))

        org = c_f.groupby("issuing_organization").agg(n=("cert_name", "size"),
                                                      names=("cert_name", lambda s: "<br>• ".join(s))).reset_index()
        forg = px.bar(org.sort_values("n"), x="n", y="issuing_organization", orientation="h", text="n",
                      color="n", color_continuous_scale=["#C7D2FE", "#6366F1"], custom_data=["names"],
                      labels={"n": "Số chứng chỉ", "issuing_organization": ""}, title="Đơn vị cấp chứng chỉ")
        forg.update_traces(hovertemplate="<b>%{y}</b><br>%{x} chứng chỉ<br>• %{customdata[0]}<extra></extra>")
        forg.update_layout(coloraxis_showscale=False, xaxis=dict(dtick=1))
        st.plotly_chart(style_fig(forg, 140 + 32 * len(org)))

        with st.expander("📜 Danh sách chứng chỉ"):
            st.dataframe(c_f[["cert_name", "issuing_organization", "cert_category", "issue_date", "expiry_date",
                              "cert_status", "credential_url"]].sort_values("issue_date", ascending=False),
                         hide_index=True, column_config={
                             "cert_name": "Chứng chỉ", "issuing_organization": "Đơn vị cấp", "cert_category": "Lĩnh vực",
                             "issue_date": st.column_config.DateColumn("Ngày cấp", format="DD/MM/YYYY"),
                             "expiry_date": st.column_config.DateColumn("Hết hạn", format="DD/MM/YYYY"),
                             "cert_status": "Trạng thái",
                             "credential_url": st.column_config.LinkColumn("Xác minh", display_text="Mở link")})
            st.caption("Trạng thái được tính lại theo ngày hôm nay. Để theo dõi chứng chỉ đang học, thêm một dòng vào "
                       "certificates_data_v2.csv với status = In Progress.")

    st.markdown("#### 📁 Dự án")
    if p_f.empty:
        st.warning("Không có dự án nào khớp bộ lọc.")
    else:
        k = st.columns(4)
        k[0].metric("Tổng số dự án", len(p_f))
        k[1].metric("Hoàn thành", int((p_f["status"] == "Hoàn thành").sum()))
        k[2].metric("Đang thực hiện", int((p_f["status"] == "Đang thực hiện").sum()))
        k[3].metric("Thời gian TB", f"{p_f['duration_days'].mean():.0f} ngày")

        q1, q2 = st.columns(2)
        tm = p_f.assign(n=1, tech_str=p_f["technologies"].apply(", ".join))
        ftm = px.treemap(tm, path=[px.Constant("Tất cả dự án"), "project_category", "project_id"], values="n",
                         color="project_category", color_discrete_sequence=PALETTE,
                         title="Phân bố dự án theo lĩnh vực")
        ftm.update_traces(hovertemplate="<b>%{label}</b><br>Số dự án: %{value}<br>"
                                        "Chiếm %{percentRoot:.0%} tổng số<extra></extra>",
                          texttemplate="<b>%{label}</b><br>%{value} dự án")
        q1.plotly_chart(style_fig(ftm, 400))

        ex = p_f[["project_id", "short_name", "technologies"]].explode("technologies")
        tc = ex.groupby("technologies").agg(n=("project_id", "size"),
                                            names=("short_name", lambda s: "<br>• ".join(s))).reset_index()
        ftc = px.bar(tc.sort_values("n"), x="n", y="technologies", orientation="h", text="n", color="n",
                     color_continuous_scale=["#FBCFE8", "#EC4899", "#7C3AED"], custom_data=["names"],
                     labels={"n": "Số dự án", "technologies": ""}, title="Số lượng dự án theo công nghệ")
        ftc.update_traces(hovertemplate="<b>%{y}</b><br>Dùng trong %{x} dự án<br>• %{customdata[0]}<extra></extra>")
        ftc.update_layout(coloraxis_showscale=False, xaxis=dict(dtick=1))
        q2.plotly_chart(style_fig(ftc, 400))

        tl = p_f.assign(name_w=p_f["project_name"].apply(lambda s: wrap(s, 45)),
                        tech_str=p_f["technologies"].apply(lambda t: wrap(", ".join(t), 40)))
        ftl = px.timeline(tl, x_start="start_date", x_end="end_date", y="project_id", color="status",
                          color_discrete_map=STATUS_COLORS,
                          custom_data=["name_w", "tech_str", "team_size", "duration_days", "project_category"],
                          title="Quá trình tham gia và hoàn thành dự án", labels={"status": "Trạng thái"})
        ftl.update_traces(hovertemplate=(
            "<b>%{customdata[0]}</b><br>📂 %{customdata[4]}<br>📅 %{base|%d/%m/%Y} → %{x|%d/%m/%Y} "
            "(%{customdata[3]} ngày)<br>🛠️ %{customdata[1]}<br>👥 Nhóm %{customdata[2]} người<extra></extra>"))
        ftl.add_vline(x=TODAY, line_dash="dash", line_color="#EF4444")
        ftl.update_layout(yaxis=dict(title="", autorange="reversed"), legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(style_fig(ftl, 320))

        fdu = px.bar(p_f.sort_values("start_date"), x="project_id", y="duration_days", color="project_category",
                     text="duration_days", custom_data=["short_name", "start_date", "end_date", "team_size"],
                     color_discrete_sequence=PALETTE,
                     labels={"duration_days": "Số ngày thực hiện", "project_id": "", "project_category": "Lĩnh vực"},
                     title="Thời gian thực hiện từng dự án")
        fdu.update_traces(hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]|%d/%m/%Y} → "
                                        "%{customdata[2]|%d/%m/%Y}<br>Thời gian: <b>%{y} ngày</b><br>"
                                        "Nhóm: %{customdata[3]} người<extra></extra>")
        fdu.update_layout(legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(style_fig(fdu, 360))


with tab_dash:
    render_dashboard()
