# 📊 접근 및 보안 대시보드

Streamlit과 Supabase를 연동한 실시간 대시보드 애플리케이션입니다.  
접근 로그와 보안 이벤트를 시각화하여 보여줍니다.

![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-green?logo=supabase)

---

## ✨ 주요 기능

### 📈 대시보드
- **실시간 메트릭**: 총 접근 수, 보안 이벤트, 위험도 등
- **대화형 차트**:
  - 부서별 접근 통계
  - 심각도별 보안 이벤트
  - 디바이스 타입별 접근
  - 이벤트 상태 분포

### 🔍 필터링
- 날짜 범위 필터 (최근 7일, 14일, 30일, 전체)
- 부서별 필터
- 시간대별 필터 (오전, 오후, 저녁)

### 📋 상세 데이터
- 접근 로그 테이블 (타임스탬프, 사용자, 부서, 위치 등)
- 보안 이벤트 테이블 (이벤트 유형, 심각도, 상태 등)

### 🔄 실시간 업데이트
- Supabase REST API로 실시간 데이터 동기화
- 캐싱을 통한 성능 최적화

---

## 🚀 빠른 시작

### 요구사항
- Python 3.8+
- Supabase 계정
- Git

### 1. 저장소 클론

```bash
git clone https://github.com/ldhwan/test.git
cd test
git checkout streamlit
```

### 2. 환경 설정

```bash
# 가상 환경 생성
python -m venv .venv

# 가상 환경 활성화 (Windows)
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. Supabase 설정

`.streamlit/secrets.toml` 파일 생성:

```toml
supabase_url = "YOUR_SUPABASE_URL"
supabase_key = "YOUR_SUPABASE_API_KEY"
```

> 자세한 설정 방법은 [SETUP_GUIDE.md](./SETUP_GUIDE.md) 참고

### 5. 앱 실행

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

---

## 📁 프로젝트 구조

```
.
├── app.py                      # Streamlit 메인 앱
├── requirements.txt            # Python 의존성
├── README.md                   # 이 파일
├── SETUP_GUIDE.md             # 상세 설정 가이드
├── .streamlit/
│   ├── secrets.toml           # 로컬 환경 설정 (Git 제외)
│   └── secrets.toml.example   # 설정 템플릿
├── .gitignore                 # Git 제외 파일
├── access_logs.csv            # 샘플 접근 로그 데이터
└── security_events.csv        # 샘플 보안 이벤트 데이터
```

---

## 🗄️ 데이터베이스 스키마

### access 테이블
```sql
CREATE TABLE access (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP,          -- 접근 시간
  user_id TEXT,                -- 사용자 ID
  user_name TEXT,              -- 사용자 이름
  department TEXT,             -- 부서
  ip_address TEXT,             -- IP 주소
  access_location TEXT,        -- 접근 위치
  device_type TEXT,            -- 디바이스 타입 (Desktop/Laptop/Mobile)
  login_status TEXT,           -- 로그인 상태 (Success/Failed)
  session_duration_minutes INTEGER,  -- 세션 지속 시간
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### security_events 테이블
```sql
CREATE TABLE security_events (
  id BIGSERIAL PRIMARY KEY,
  timestamp TIMESTAMP,          -- 이벤트 발생 시간
  event_id TEXT,               -- 이벤트 ID
  event_type TEXT,             -- 이벤트 유형
  severity TEXT,               -- 심각도 (Low/Medium/High/Critical)
  monitoring_company TEXT,     -- 감시 회사
  ip_address TEXT,             -- IP 주소
  user_id TEXT,                -- 사용자 ID
  description TEXT,            -- 설명
  action_taken TEXT,           -- 취한 조치
  status TEXT,                 -- 상태 (Pending/Monitoring/Resolved)
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔧 환경 설정

### Supabase 설정

1. [Supabase 대시보드](https://supabase.com/dashboard) 접속
2. 새 프로젝트 생성
3. API 키 및 URL 확보
4. 테이블 생성 (위의 스키마 참고)
5. 테이블 권한 설정:
   ```sql
   GRANT SELECT ON public.access TO anon;
   GRANT SELECT ON public.security_events TO anon;
   ```

### Streamlit 설정

`.streamlit/secrets.toml`:
```toml
supabase_url = "https://YOUR_PROJECT.supabase.co"
supabase_key = "YOUR_ANON_API_KEY"
```

---

## 📚 자세한 가이드

- **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** - 전체 설정 과정 상세 가이드
- **[DEPLOYMENT.md](./docs/DEPLOYMENT.md)** - Streamlit Cloud 배포 가이드
- **[TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)** - 문제 해결 가이드

---

## 🎨 UI/UX

### 대시보드 특징
- 반응형 디자인 (모바일 친화적)
- Home&Shopping 브랜드 컬러 (주황색)
- 대화형 Altair 차트
- 실시간 필터링

### 필터 기능
- 드롭다운 셀렉트박스
- 실시간 필터 적용
- 여러 필터 동시 사용 가능

---

## 🔐 보안

### API 키 관리
- ✅ API 키를 `.streamlit/secrets.toml`에 저장 (로컬만)
- ✅ `.gitignore`에 `secrets.toml` 추가 (GitHub에 업로드 안 함)
- ✅ 환경 변수를 통한 안전한 관리

### Supabase 보안
- ✅ Row Level Security (RLS) 활용 가능
- ✅ Anon 키로 제한된 접근
- ✅ SELECT 권한만 부여

---

## 📊 데이터 샘플

### 포함된 샘플 데이터
- 접근 로그: 20개 레코드
- 보안 이벤트: 20개 레코드
- 다양한 부서 및 이벤트 타입 포함

### 데이터 로드 방법

```bash
# CSV를 Supabase에 업로드하기 위한 SQL 생성
python scripts/csv_to_sql.py access_logs.csv
```

---

## 🚀 배포

### Streamlit Cloud 배포

1. GitHub에 코드 푸시
2. [Streamlit Cloud](https://streamlit.io/cloud) 접속
3. 저장소 연결
4. Secrets 설정 (Supabase URL 및 API 키)
5. 배포 완료

자세한 방법은 [DEPLOYMENT.md](./docs/DEPLOYMENT.md) 참고

---

## 🐛 문제 해결

### 자주 발생하는 문제

#### 1. "permission denied for table access"
```sql
GRANT SELECT ON public.access TO anon;
GRANT SELECT ON public.security_events TO anon;
```

#### 2. "KeyError: 'supabase_url'"
`.streamlit/secrets.toml` 파일 확인

#### 3. 데이터가 안 나타남
캐시 초기화:
```bash
streamlit cache clear
```

더 자세한 내용은 [TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md) 참고

---

## 📦 의존성

| 패키지 | 버전 | 용도 |
|--------|------|------|
| streamlit | ≥1.28.0 | 웹 프레임워크 |
| pandas | ≥2.1.0 | 데이터 처리 |
| altair | ≥5.0.0 | 차트 시각화 |
| requests | (내장) | HTTP 요청 |

---

## 🌟 커스터마이징

### 대시보드 스타일 변경
`app.py`의 스타일 섹션 수정:
```python
st.markdown("""
<style>
    h1 {
        color: #YOUR_COLOR;
    }
</style>
""", unsafe_allow_html=True)
```

### 차트 커스터마이징
Altair 차트 설정 수정:
```python
chart = alt.Chart(data).mark_bar(color="#YOUR_COLOR").encode(...)
```

### 필터 추가
`app.py`의 필터 섹션에 새로운 selectbox 추가

---

## 📝 변경 이력

### v1.0.0 (2026-06-04)
- ✅ Streamlit + Supabase 통합
- ✅ 기본 대시보드 기능
- ✅ 필터링 기능
- ✅ 차트 시각화

---

## 📞 지원

### 도움말
- [Streamlit 문서](https://docs.streamlit.io)
- [Supabase 문서](https://supabase.com/docs)
- [GitHub Issues](https://github.com/ldhwan/test/issues)

---

## 📄 라이선스

MIT License - 자유롭게 사용, 수정, 배포 가능

---

## 👨‍💻 개발자

- **작성**: dhlee
- **이메일**: ldhwan4285@gmail.com
- **GitHub**: [ldhwan](https://github.com/ldhwan)

---

**마지막 업데이트**: 2026-06-04
