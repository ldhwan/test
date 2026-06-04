import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime, timedelta
import requests

st.set_page_config(page_title="대시보드", layout="wide")

# Supabase 연결 설정
SUPABASE_URL = "https://cxuuftjlxkjjurowiifs.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImN4dXVmdGpseGtqanVyb3dpaWZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA1NDY2MjYsImV4cCI6MjA5NjEyMjYyNn0.F8Cd-EU3nEV_pcK7LPM0qLWwlxfLUatfZkwrf8sDxoM"

# Supabase에서 데이터 로드
@st.cache_data
def load_data():
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }

    access_url = f"{SUPABASE_URL}/rest/v1/access?select=*"
    security_url = f"{SUPABASE_URL}/rest/v1/security_events?select=*"

    access_response = requests.get(access_url, headers=headers)
    security_response = requests.get(security_url, headers=headers)

    access_df = pd.DataFrame(access_response.json())
    security_df = pd.DataFrame(security_response.json())

    return access_df, security_df

try:
    access_df, security_df = load_data()
except Exception as e:
    st.error(f"Supabase 데이터 로드 오류: {str(e)}")
    access_df = pd.DataFrame()
    security_df = pd.DataFrame()

# Home&Shopping 브랜드 스타일
st.markdown("""
<style>
    /* 전체 배경 */
    .stApp {
        background-color: #f5f5f5;
    }

    /* 메인 타이틀 */
    h1 {
        color: #ff6600;
        font-weight: bold;
        margin-bottom: 30px;
    }

    /* 서브헤더 */
    h2, h3 {
        color: #333333;
        font-weight: bold;
    }

    /* 메트릭 카드 */
    [data-testid="metric-container"] {
        background-color: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }

    /* 메트릭 값 굵게 */
    [data-testid="metric-container"] > div:first-child {
        font-weight: bold;
    }

    /* 카드 스타일 */
    .card {
        background-color: white;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }

    /* 필터 영역 배경 */
    [data-testid="column"] {
        padding: 10px;
    }

    /* 차트 배경 */
    [data-testid="stVegaLiteChart"] {
        background-color: white;
        border-radius: 12px;
        padding: 15px;
    }

    /* 컬럼 간 여백 */
    .row-widget {
        margin-bottom: 20px;
    }

    /* 구분선 */
    hr {
        border-color: #ff6600;
        border-width: 2px;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 접근 및 보안 대시보드")

# 타임스탬프 파싱
if len(access_df) > 0:
    access_df['datetime'] = pd.to_datetime(access_df['timestamp'])
if len(security_df) > 0:
    security_df['datetime'] = pd.to_datetime(security_df['timestamp'])

# 시간대 구분 함수
def get_time_period(hour):
    if 6 <= hour < 12:
        return "오전"
    elif 12 <= hour < 18:
        return "오후"
    else:
        return "저녁"

if len(access_df) > 0 and 'datetime' in access_df.columns:
    access_df['time_period'] = access_df['datetime'].dt.hour.apply(get_time_period)
if len(security_df) > 0 and 'datetime' in security_df.columns:
    security_df['time_period'] = security_df['datetime'].dt.hour.apply(get_time_period)

# ============ 필터 섹션 ============
st.markdown("### 🔍 필터")

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    today = pd.to_datetime("2026-06-04")
    date_range = st.selectbox(
        "날짜 범위",
        ["최근 7일", "최근 14일", "최근 30일", "전체"],
        index=0,
        key="date_filter"
    )

    if date_range == "최근 7일":
        start_date = today - timedelta(days=7)
    elif date_range == "최근 14일":
        start_date = today - timedelta(days=14)
    elif date_range == "최근 30일":
        start_date = today - timedelta(days=30)
    else:
        start_date = pd.to_datetime("1900-01-01")

with filter_col2:
    all_categories = ["전체"] + sorted(access_df["department"].unique().tolist())
    selected_category = st.selectbox(
        "부서",
        all_categories,
        index=0,
        key="category_filter"
    )

with filter_col3:
    all_times = ["전체", "오전", "오후", "저녁"]
    selected_time = st.selectbox(
        "시간대",
        all_times,
        index=0,
        key="time_filter"
    )

# 필터 적용
filtered_access = access_df[access_df['datetime'] >= start_date].copy()
filtered_security = security_df[security_df['datetime'] >= start_date].copy()

if selected_category != "전체":
    filtered_access = filtered_access[filtered_access["department"] == selected_category]

if selected_time != "전체":
    filtered_access = filtered_access[filtered_access["time_period"] == selected_time]
    filtered_security = filtered_security[filtered_security["time_period"] == selected_time]

st.markdown("---")

# ============ 대시보드 섹션 ============
st.markdown("### 📈 주요 지표")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("총 접근 수", f"{len(filtered_access):,}")

with col2:
    st.metric("보안 이벤트", f"{len(filtered_security):,}")

with col3:
    critical_count = len(filtered_security[filtered_security["severity"] == "Critical"])
    st.metric("위험(Critical) 이벤트", critical_count)

with col4:
    resolved_count = len(filtered_security[filtered_security["status"] == "Resolved"])
    st.metric("해결된 이벤트", resolved_count)

st.markdown("")

# ============ 차트 섹션 ============
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 부서별 접근 통계")
    if len(filtered_access) > 0:
        dept_counts = filtered_access["department"].value_counts().head(10)
        chart = alt.Chart(pd.DataFrame({
            'department': dept_counts.index,
            'count': dept_counts.values
        })).mark_bar(color="#ff6600").encode(
            x=alt.X('count:Q', title='접근 수'),
            y=alt.Y('department:N', sort='-x', title='부서')
        ).interactive().properties(height=300)
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")

with col2:
    st.markdown("#### 심각도별 이벤트")
    if len(filtered_security) > 0:
        severity_counts = filtered_security["severity"].value_counts()
        colors = {"Critical": "#ff3333", "High": "#ff6600", "Medium": "#ffcc00", "Low": "#cccccc"}
        chart = alt.Chart(pd.DataFrame({
            'severity': severity_counts.index,
            'count': severity_counts.values
        })).mark_bar().encode(
            x=alt.X('count:Q', title='이벤트 수'),
            y=alt.Y('severity:N', sort='-x', title='심각도'),
            color=alt.Color('severity:N', scale=alt.Scale(domain=list(colors.keys()), range=list(colors.values())), legend=None)
        ).interactive().properties(height=300)
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")

st.markdown("")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 디바이스 타입별 접근")
    if len(filtered_access) > 0:
        device_counts = filtered_access["device_type"].value_counts()
        chart = alt.Chart(pd.DataFrame({
            'device': device_counts.index,
            'count': device_counts.values
        })).mark_bar(color="#ff6600").encode(
            x=alt.X('count:Q', title='접근 수'),
            y=alt.Y('device:N', sort='-x', title='디바이스')
        ).interactive().properties(height=300)
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")

with col2:
    st.markdown("#### 이벤트 상태")
    if len(filtered_security) > 0:
        status_counts = filtered_security["status"].value_counts()
        colors = {"Resolved": "#00cc00", "Monitoring": "#ffcc00", "Pending": "#ff6600"}
        chart = alt.Chart(pd.DataFrame({
            'status': status_counts.index,
            'count': status_counts.values
        })).mark_bar().encode(
            x=alt.X('count:Q', title='이벤트 수'),
            y=alt.Y('status:N', sort='-x', title='상태'),
            color=alt.Color('status:N', scale=alt.Scale(domain=list(colors.keys()), range=list(colors.values())), legend=None)
        ).interactive().properties(height=300)
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")

st.markdown("---")

# ============ 상세 데이터 ============
st.markdown("### 📋 상세 데이터")

tab1, tab2 = st.tabs(["접근 로그", "보안 이벤트"])

with tab1:
    st.markdown("#### 접근 로그")
    if len(filtered_access) > 0:
        display_cols = ['timestamp', 'user_name', 'department', 'device_type', 'access_location', 'session_duration_minutes']
        st.dataframe(filtered_access[display_cols].sort_values('timestamp', ascending=False), use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")

with tab2:
    st.markdown("#### 보안 이벤트 로그")
    if len(filtered_security) > 0:
        display_cols = ['timestamp', 'event_type', 'severity', 'user_id', 'status', 'action_taken']
        st.dataframe(filtered_security[display_cols].sort_values('timestamp', ascending=False), use_container_width=True)
    else:
        st.info("📊 선택한 필터에 맞는 데이터가 없습니다.")
