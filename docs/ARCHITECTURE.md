# 🏗️ 아키텍처 문서

Streamlit + Supabase 대시보드의 전체 시스템 아키텍처를 설명합니다.

---

## 📊 시스템 구조도

```
┌─────────────────────────────────────────────────────────────┐
│                        클라이언트                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │          웹 브라우저 (HTTP/HTTPS)                       │  │
│  │  - Chrome, Firefox, Safari 등                         │  │
│  └───────────────┬───────────────────────────────────────┘  │
└────────────────┼──────────────────────────────────────────────┘
                │
    ┌───────────┴──────────────┐
    │   Streamlit Cloud/Local   │
    │                           │
    │  ┌─────────────────────┐ │
    │  │   Streamlit App     │ │
    │  │   (app.py)          │ │
    │  │                     │ │
    │  │ - 대시보드 렌더링   │ │
    │  │ - 필터링 로직       │ │
    │  │ - 차트 시각화       │ │
    │  └──────────┬──────────┘ │
    │             │            │
    │  ┌──────────▼──────────┐ │
    │  │  캐싱 시스템         │ │
    │  │  (@st.cache_data)  │ │
    │  └──────────┬──────────┘ │
    └─────────────┼────────────┘
                  │ (REST API)
    ┌─────────────▼────────────┐
    │    Supabase Cloud        │
    │  (PostgreSQL Database)   │
    │                          │
    │  ┌────────────────────┐ │
    │  │  access 테이블      │ │
    │  │  - id              │ │
    │  │  - timestamp       │ │
    │  │  - user_id/name    │ │
    │  │  - department      │ │
    │  │  - ip_address      │ │
    │  │  - device_type     │ │
    │  │  - session_duration│ │
    │  └────────────────────┘ │
    │                          │
    │  ┌────────────────────┐ │
    │  │ security_events 테이블 │
    │  │  - id              │ │
    │  │  - timestamp       │ │
    │  │  - event_type      │ │
    │  │  - severity        │ │
    │  │  - status          │ │
    │  │  - action_taken    │ │
    │  └────────────────────┘ │
    │                          │
    └──────────────────────────┘
```

---

## 🔄 데이터 흐름

### 1. 앱 시작 시 데이터 로드

```
사용자가 앱 접속
    ↓
Streamlit 페이지 로드
    ↓
@st.cache_data 함수 실행
    ↓
Supabase REST API 호출
    ├─ GET /rest/v1/access?select=*
    └─ GET /rest/v1/security_events?select=*
    ↓
JSON 응답 받음
    ↓
pandas DataFrame으로 변환
    ↓
캐시에 저장 (재요청 시 생략)
    ↓
대시보드 렌더링
```

### 2. 필터링 시 데이터 처리

```
사용자가 필터 선택 (날짜, 부서, 시간대)
    ↓
Streamlit 리렌더링 (상태 변경)
    ↓
캐시된 데이터에서 필터링
    ├─ datetime >= start_date
    ├─ department == selected
    └─ time_period == selected
    ↓
필터된 DataFrame 생성
    ↓
차트와 테이블 업데이트
    ↓
화면 렌더링
```

### 3. 차트 생성 프로세스

```
필터된 데이터
    ↓
데이터 집계 (groupby, value_counts)
    ↓
Altair 차트 객체 생성
    ├─ mark_bar() / mark_line()
    ├─ encode() - X축, Y축, 색상
    └─ properties() - 너비, 높이
    ↓
JSON Vega-Lite 명세 생성
    ↓
JavaScript에서 렌더링
    ↓
브라우저 화면에 표시
```

---

## 📁 파일 구조 상세

### 핵심 파일들

#### `app.py` - 메인 애플리케이션

```python
# 1. 임포트 및 설정
import streamlit as st
import pandas as pd
import requests

# 2. 페이지 설정
st.set_page_config(...)

# 3. Supabase 연결
SUPABASE_URL = st.secrets["supabase_url"]
SUPABASE_KEY = st.secrets["supabase_key"]

# 4. 데이터 로드 함수 (캐시됨)
@st.cache_data
def load_data():
    # Supabase REST API 호출
    # DataFrame으로 변환
    # 반환

# 5. 데이터 로드 실행
access_df, security_df = load_data()

# 6. 데이터 전처리
# - timestamp 파싱
# - time_period 계산

# 7. UI 렌더링
# - 필터 섹션
# - 메트릭 표시
# - 차트 생성
# - 데이터 테이블

# 8. 상호작용 처리
# - 필터 변경 감지
# - 동적 업데이트
```

#### `.streamlit/secrets.toml` - 환경 설정

```toml
# 로컬 환경 설정 파일
# GitHub에 업로드되지 않음 (.gitignore)
supabase_url = "..."
supabase_key = "..."
```

#### `requirements.txt` - 의존성

```
streamlit>=1.28.0      # 웹 프레임워크
pandas>=2.1.0         # 데이터 처리
altair>=5.0.0         # 차트 라이브러리
```

---

## 🔐 보안 아키텍처

### API 키 관리

```
┌─────────────────────────────┐
│  로컬 개발 (.streamlit/)    │
├─────────────────────────────┤
│ secrets.toml (개발 환경)    │
│ ├─ API 키 저장             │
│ └─ .gitignore로 제외        │
└─────────────────────────────┘
            │
    ┌───────┴─────────┐
    ▼                 ▼
┌─────────────┐  ┌──────────────────┐
│ 로컬 테스트 │  │ 배포 환경        │
├─────────────┤  ├──────────────────┤
│ 직접 접근   │  │ Streamlit Cloud  │
│             │  │ - Settings       │
│             │  │ - Secrets 입력   │
└─────────────┘  └──────────────────┘
```

### 권한 관리 (RBAC)

```
Supabase (PostgreSQL)
    │
    ├─ 공개 키 (Anon Key)
    │  ├─ SELECT 권한만 허용
    │  ├─ access 테이블 읽기
    │  └─ security_events 테이블 읽기
    │
    └─ 서비스 역할 키 (Service Role)
       ├─ 관리자 전용
       └─ 사용 금지 (클라이언트)
```

---

## 🎯 컴포넌트별 책임

### 1. Streamlit 레이어
**역할**: UI/UX 제공
- 페이지 구성
- 사용자 입력 처리
- 상태 관리
- 렌더링

### 2. 비즈니스 로직 레이어
**역할**: 데이터 처리
- 필터링 로직
- 데이터 전처리
- 캐싱 관리

### 3. 데이터 접근 레이어
**역할**: API 통신
- Supabase REST API 호출
- 에러 처리
- 응답 변환

### 4. 데이터 레이어
**역할**: 데이터 저장
- PostgreSQL 데이터베이스
- 테이블 스키마
- 인덱싱

---

## 🔄 상태 관리

### Streamlit Session State

```python
# 필터 상태
st.session_state.date_range      # "최근 7일"
st.session_state.department      # "개발팀"
st.session_state.time_period     # "오전"

# 캐시된 데이터
st.cache_data → load_data()
```

### 데이터 흐름

```
User Input → Session State 변경
    ↓
Streamlit 리런
    ↓
캐시된 데이터 로드
    ↓
필터링 적용
    ↓
UI 업데이트 렌더링
```

---

## ⚡ 성능 최적화 전략

### 1. 캐싱 구조

```python
# 데이터 로드 (1시간 캐시)
@st.cache_data(ttl=3600)
def load_data():
    # API 호출 (비용 많음)
    return access_df, security_df

# 차트 생성 (변경 시마다 재생성)
def create_chart(data):
    # 빠른 연산
    return chart
```

### 2. 데이터 필터링

```
원본 데이터 (메모리에 캐시됨)
    ↓
클라이언트 측 필터링 (메모리)
    ↓
필터된 뷰
```

**장점**:
- 네트워크 호출 최소화
- 빠른 필터 응답
- 서버 부하 감소

### 3. 렌더링 최적화

```python
# 리렌더링 방지
@st.cache_resource
def initialize_session():
    # 한 번만 실행
    pass

# 조건부 렌더링
if len(filtered_df) > 0:
    st.chart()
else:
    st.info("데이터 없음")
```

---

## 📈 확장성

### 더 많은 데이터 처리

1. **데이터베이스 인덱싱**
   ```sql
   CREATE INDEX idx_access_timestamp 
   ON access(timestamp DESC);
   
   CREATE INDEX idx_access_department 
   ON access(department);
   ```

2. **쿼리 최적화**
   ```sql
   -- 필터링된 데이터만 가져오기
   SELECT * FROM access 
   WHERE timestamp >= NOW() - INTERVAL '7 days'
   LIMIT 1000;
   ```

3. **페이지네이션**
   ```python
   @st.cache_data
   def load_data(limit=1000, offset=0):
       # 페이지별 데이터 로드
       pass
   ```

### 새로운 기능 추가

1. **새로운 테이블 추가**
   - Supabase에 테이블 생성
   - `load_data()` 함수 수정
   - UI에 새로운 섹션 추가

2. **새로운 필터 추가**
   - selectbox 추가
   - 필터링 로직 추가
   - 데이터 재검증

3. **실시간 업데이트**
   - Supabase Realtime 라이브러리 통합
   - WebSocket 연결
   - 자동 새로고침

---

## 🔌 통합 포인트

### Supabase 통합

```
REST API Endpoint
    ↓
인증: Authorization: Bearer {API_KEY}
    ↓
쿼리: GET /rest/v1/{table}?select={columns}
    ↓
응답: JSON 형식
    ↓
pandas DataFrame 변환
```

### Streamlit 통합

```
UI 컴포넌트
    ↓
사용자 입력 감지
    ↓
상태 변경
    ↓
함수 재실행
    ↓
화면 업데이트
```

---

## 📊 데이터 모델

### Access 테이블

| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | BIGSERIAL | PK |
| timestamp | TIMESTAMP | 접근 시간 |
| user_id | TEXT | 사용자 ID |
| user_name | TEXT | 사용자 이름 |
| department | TEXT | 부서 |
| ip_address | TEXT | IP 주소 |
| access_location | TEXT | 접근 위치 |
| device_type | TEXT | 디바이스 (Desktop/Laptop/Mobile) |
| login_status | TEXT | 상태 (Success/Failed) |
| session_duration_minutes | INTEGER | 세션 시간 |
| created_at | TIMESTAMP | 생성 시간 |

### Security_Events 테이블

| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | BIGSERIAL | PK |
| timestamp | TIMESTAMP | 발생 시간 |
| event_id | TEXT | 이벤트 ID |
| event_type | TEXT | 이벤트 유형 |
| severity | TEXT | 심각도 (Low/Medium/High/Critical) |
| monitoring_company | TEXT | 감시 회사 |
| ip_address | TEXT | IP 주소 |
| user_id | TEXT | 사용자 ID |
| description | TEXT | 설명 |
| action_taken | TEXT | 취한 조치 |
| status | TEXT | 상태 (Pending/Monitoring/Resolved) |
| created_at | TIMESTAMP | 생성 시간 |

---

## 🚀 배포 아키텍처

### Streamlit Cloud

```
GitHub 저장소
    ↓
Streamlit Cloud (자동 감지)
    ↓
Docker 이미지 빌드
    ↓
requirements.txt 설치
    ↓
Secrets 주입
    ↓
앱 실행
    ↓
CDN을 통해 제공 (streamlit.app)
```

### EC2 배포

```
EC2 인스턴스
    ├─ Python 환경
    ├─ Streamlit 앱
    └─ Nginx (리버스 프록시)
         ↓
    Port 8501
         ↓
    Nginx Port 80/443
         ↓
    클라이언트
```

---

## 📝 설계 원칙

1. **단순성**: 최소한의 의존성, 명확한 코드
2. **성능**: 캐싱 활용, 네트워크 호출 최소화
3. **보안**: API 키 격리, HTTPS 사용
4. **확장성**: 모듈화된 구조, 쉬운 기능 추가
5. **유지보수성**: 문서화, 명확한 네이밍

---

**작성일**: 2026-06-04
