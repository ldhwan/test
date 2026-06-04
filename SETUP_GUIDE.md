# Streamlit + Supabase 통합 설정 가이드

이 문서는 Streamlit 대시보드를 Supabase 데이터베이스와 연결하는 전체 과정을 기록합니다.

## 📋 목차
1. [Supabase 환경 설정](#supabase-환경-설정)
2. [데이터 업로드](#데이터-업로드)
3. [Streamlit 환경 설정](#streamlit-환경-설정)
4. [로컬 개발 환경 구성](#로컬-개발-환경-구성)
5. [배포](#배포)

---

## Supabase 환경 설정

### 1. Supabase 프로젝트 생성

1. [Supabase 대시보드](https://supabase.com/dashboard) 접속
2. 새 프로젝트 생성
3. 프로젝트 정보 저장:
   - **프로젝트 ID**: `cxuuftjlxkjjurowiifs`
   - **리전**: `ap-northeast-2` (서울)
   - **프로젝트 URL**: `https://cxuuftjlxkjjurowiifs.supabase.co`

### 2. API 키 생성

1. Supabase 대시보드 → Settings → API
2. **Anon Key** (공개 API 키) 복사:
   ```
   eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImN4dXVmdGpseGtqanVyb3dpaWZzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA1NDY2MjYsImV4cCI6MjA5NjEyMjYyNn0.F8Cd-EU3nEV_pcK7LPM0qLWwlxfLUatfZkwrf8sDxoM
   ```

---

## 데이터 업로드

### 1. 접근 로그 데이터 (`access` 테이블)

#### SQL을 사용한 테이블 생성

Supabase 대시보드의 SQL 에디터에서 실행:

```sql
CREATE TABLE access (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP,
  user_id TEXT,
  user_name TEXT,
  department TEXT,
  ip_address TEXT,
  access_location TEXT,
  device_type TEXT,
  login_status TEXT,
  session_duration_minutes INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

GRANT SELECT ON public.access TO anon;
```

#### CSV 파일 데이터 업로드

`access_logs.csv` 파일의 데이터를 INSERT 문으로 삽입:

```sql
INSERT INTO access (timestamp, user_id, user_name, department, ip_address, access_location, device_type, login_status, session_duration_minutes) 
VALUES 
('2026-06-04 08:15:00', 'USR001', '김철수', '개발팀', '203.0.113.45', '서울 강남', 'Desktop', 'Success', 480),
('2026-06-04 08:30:00', 'USR002', '이영희', '마케팅팀', '203.0.113.67', '서울 송파', 'Laptop', 'Success', 420),
-- ... 나머지 데이터
('2026-06-04 18:45:00', 'USR013', '강미영', '영업팀', '203.0.113.278', '서울 은평', 'Mobile', 'Success', 90);
```

### 2. 보안 이벤트 데이터 (`security_events` 테이블)

#### SQL을 사용한 테이블 생성

```sql
CREATE TABLE security_events (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP,
  event_id TEXT,
  event_type TEXT,
  severity TEXT,
  monitoring_company TEXT,
  ip_address TEXT,
  user_id TEXT,
  description TEXT,
  action_taken TEXT,
  status TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

GRANT SELECT ON public.security_events TO anon;
```

#### CSV 파일 데이터 업로드

`security_events.csv` 파일의 데이터를 INSERT 문으로 삽입 (위와 동일한 방식)

#### 권한 설정

Supabase에서 REST API 접근 권한 부여:

```sql
GRANT SELECT ON public.access TO anon;
GRANT SELECT ON public.security_events TO anon;
```

---

## Streamlit 환경 설정

### 1. 프로젝트 구조

```
project_root/
├── app.py                          # Streamlit 메인 앱
├── requirements.txt                # Python 의존성
├── .streamlit/
│   ├── secrets.toml               # 로컬 환경 설정 (GitHub에 업로드 X)
│   └── secrets.toml.example       # 설정 템플릿
├── .gitignore                     # Git 제외 파일 목록
├── access_logs.csv                # 샘플 데이터 (참고용)
├── security_events.csv            # 샘플 데이터 (참고용)
└── SETUP_GUIDE.md                 # 이 문서
```

### 2. 의존성 설치

#### `requirements.txt` 생성

```
streamlit>=1.28.0
pandas>=2.1.0
altair>=5.0.0
```

#### 설치 명령어

```bash
pip install -r requirements.txt
```

### 3. 환경 변수 설정

#### `.streamlit/secrets.toml` 생성

1. `.streamlit` 디렉토리 생성:
```bash
mkdir .streamlit
```

2. `secrets.toml` 파일 생성:
```bash
# .streamlit/secrets.toml
supabase_url = "https://cxuuftjlxkjjurowiifs.supabase.co"
supabase_key = "YOUR_ANON_API_KEY"
```

**중요**: 이 파일은 로컬에서만 사용하며 GitHub에 업로드하지 않습니다.

#### `.streamlit/secrets.toml.example` (템플릿)

GitHub에 업로드할 템플릿 파일:

```bash
# .streamlit/secrets.toml.example
supabase_url = "YOUR_SUPABASE_URL"
supabase_key = "YOUR_SUPABASE_API_KEY"
```

---

## 로컬 개발 환경 구성

### 1. Python 가상 환경 생성

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 2. Streamlit 앱 코드

#### `app.py` 주요 부분

```python
import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime, timedelta
import requests

st.set_page_config(page_title="대시보드", layout="wide")

# Supabase 연결 (secrets.toml에서 읽기)
SUPABASE_URL = st.secrets["supabase_url"]
SUPABASE_KEY = st.secrets["supabase_key"]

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

# 나머지 대시보드 구현...
```

### 3. Streamlit 앱 실행

```bash
streamlit run app.py
```

**접속 주소**: `http://localhost:8501`

---

## 배포

### Streamlit Cloud에 배포

#### 1. GitHub에 코드 푸시

```bash
git add app.py requirements.txt .streamlit/secrets.toml.example .gitignore
git commit -m "Connect Streamlit dashboard to Supabase"
git push origin main
```

#### 2. Streamlit Cloud 배포

1. [Streamlit Cloud](https://streamlit.io/cloud) 접속
2. GitHub 저장소 선택
3. 환경 변수 설정:
   - **Settings** → **Secrets**
   - 다음 내용 추가:
   ```toml
   supabase_url = "https://cxuuftjlxkjjurowiifs.supabase.co"
   supabase_key = "YOUR_ANON_API_KEY"
   ```

---

## 🔍 문제 해결

### 1. "permission denied for table access" 오류

**해결책**: Supabase에서 테이블 권한 부여

```sql
GRANT SELECT ON public.access TO anon;
GRANT SELECT ON public.security_events TO anon;
```

### 2. "KeyError: 'supabase_url'"

**해결책**: `.streamlit/secrets.toml` 파일이 존재하고 올바른 위치에 있는지 확인

```
.streamlit/
└── secrets.toml  ← C:\dhlee\.streamlit\secrets.toml (Windows)
```

### 3. Streamlit 데이터 캐시 문제

캐시 초기화:

```bash
streamlit cache clear
```

---

## 📚 참고 자료

### Supabase
- [Supabase 공식 문서](https://supabase.com/docs)
- [Supabase REST API](https://supabase.com/docs/reference/api/introduction)

### Streamlit
- [Streamlit 공식 문서](https://docs.streamlit.io)
- [Streamlit Secrets 관리](https://docs.streamlit.io/deploy/streamlit-cloud/deploy-your-app#secrets-management)

### 관련 기술
- [pandas 문서](https://pandas.pydata.org/docs/)
- [Altair 차트](https://altair-viz.github.io/)

---

## ✅ 체크리스트

이 가이드를 따라 설정할 때 확인할 항목:

- [ ] Supabase 프로젝트 생성 및 API 키 확보
- [ ] `access` 테이블 생성 및 데이터 로드
- [ ] `security_events` 테이블 생성 및 데이터 로드
- [ ] 테이블 SELECT 권한 설정
- [ ] Python 가상 환경 생성
- [ ] `requirements.txt`에서 패키지 설치
- [ ] `.streamlit/secrets.toml` 파일 생성 및 설정
- [ ] Streamlit 앱 로컬 실행 확인
- [ ] 필터링 및 차트 기능 정상 작동 확인
- [ ] GitHub에 코드 푸시
- [ ] (선택) Streamlit Cloud 배포

---

**작성일**: 2026-06-04  
**최종 업데이트**: 2026-06-04
