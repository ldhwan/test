# 🔧 문제 해결 가이드

Streamlit + Supabase 통합 시 발생할 수 있는 문제와 해결 방법을 정리했습니다.

---

## 📋 목차
1. [Supabase 관련 문제](#supabase-관련-문제)
2. [Streamlit 관련 문제](#streamlit-관련-문제)
3. [환경 설정 문제](#환경-설정-문제)
4. [배포 관련 문제](#배포-관련-문제)
5. [성능 문제](#성능-문제)

---

## Supabase 관련 문제

### 문제 1: "permission denied for table access"

**증상**: Supabase에서 데이터를 가져올 수 없음  
**오류 메시지**: 
```
{"code":"42501","message":"permission denied for table access"}
```

**원인**: 테이블에 대한 SELECT 권한이 없음

**해결 방법**:
```bash
# Supabase 대시보드의 SQL 에디터에서 실행
GRANT SELECT ON public.access TO anon;
GRANT SELECT ON public.security_events TO anon;
```

### 문제 2: "Invalid API key"

**증상**: API 키가 유효하지 않다는 오류  
**오류 메시지**:
```
401 Unauthorized
```

**원인**: 잘못된 API 키 또는 만료된 키

**해결 방법**:
1. Supabase 대시보드 → Settings → API 접속
2. 올바른 Anon Key 복사
3. `.streamlit/secrets.toml` 업데이트
4. Streamlit 앱 재시작

```bash
streamlit cache clear
streamlit run app.py
```

### 문제 3: "No data returned"

**증상**: 데이터가 로드되지 않음  
**원인**: 
- 테이블이 비어있음
- 필터링이 모든 데이터를 제외함
- 테이블이 존재하지 않음

**확인 방법**:
```bash
# Supabase 대시보드 SQL 에디터에서
SELECT COUNT(*) FROM access;
SELECT COUNT(*) FROM security_events;
```

**해결 방법**:
1. 데이터가 테이블에 존재하는지 확인
2. 필터 조건 확인
3. 테이블 이름 확인 (공백, 오타 등)

### 문제 4: "Connection timeout"

**증상**: Supabase 연결이 시간 초과됨  
**원인**: 
- 네트워크 연결 문제
- Supabase 서버 다운
- 방화벽 차단

**해결 방법**:
```bash
# 인터넷 연결 확인
ping supabase.com

# Supabase 상태 확인
# https://status.supabase.com/

# 로컬 방화벽 확인 (Windows)
netsh advfirewall show allprofiles
```

---

## Streamlit 관련 문제

### 문제 5: "KeyError: 'supabase_url'"

**증상**: Streamlit이 secrets를 찾을 수 없음  
**오류 메시지**:
```
KeyError: 'supabase_url'
```

**원인**: `.streamlit/secrets.toml` 파일이 없거나 잘못된 위치

**확인 방법**:
```bash
# 파일 존재 확인
ls -la .streamlit/secrets.toml

# Windows PowerShell
Test-Path ".streamlit\secrets.toml"
```

**해결 방법**:
```bash
# 파일 생성
mkdir -p .streamlit
cat > .streamlit/secrets.toml << EOF
supabase_url = "YOUR_URL"
supabase_key = "YOUR_KEY"
EOF
```

### 문제 6: "ModuleNotFoundError: No module named 'streamlit'"

**증상**: Streamlit이 설치되지 않음  
**원인**: 의존성 미설치 또는 잘못된 Python 환경

**해결 방법**:
```bash
# 가상 환경 활성화 확인
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

### 문제 7: "StreamlitAPIException: Secrets not found"

**증상**: Streamlit이 secrets 파일을 읽을 수 없음  
**원인**: 파일 경로 오류 또는 권한 문제

**해결 방법**:
```bash
# 파일 권한 확인
ls -l .streamlit/secrets.toml

# 파일 내용 확인
cat .streamlit/secrets.toml

# 파일 다시 생성
rm .streamlit/secrets.toml
cat > .streamlit/secrets.toml << EOF
supabase_url = "YOUR_URL"
supabase_key = "YOUR_KEY"
EOF
```

### 문제 8: "Page not responding"

**증상**: 페이지가 응답하지 않음  
**원인**: 
- 메모리 부족
- 무한 루프
- 캐시 문제

**해결 방법**:
```bash
# 캐시 초기화
streamlit cache clear

# Streamlit 재시작
streamlit run app.py --logger.level=debug

# 포트 변경 (기본 8501)
streamlit run app.py --server.port 8502
```

---

## 환경 설정 문제

### 문제 9: "Python version not supported"

**증상**: Python 버전이 맞지 않음  
**요구사항**: Python 3.8+

**확인 방법**:
```bash
python --version
python3 --version
```

**해결 방법**:
1. Python 3.8 이상 설치
2. 가상 환경 다시 생성
3. 패키지 재설치

### 문제 10: "requirements.txt not found"

**증상**: requirements 파일이 없음  
**원인**: 파일 위치 오류

**해결 방법**:
```bash
# 파일 위치 확인
ls -la requirements.txt

# 파일 생성
cat > requirements.txt << EOF
streamlit>=1.28.0
pandas>=2.1.0
altair>=5.0.0
EOF

# 설치
pip install -r requirements.txt
```

### 문제 11: "Port already in use"

**증상**: 포트 8501이 이미 사용 중  
**오류 메시지**:
```
OSError: [Errno 98] Address already in use
```

**해결 방법**:
```bash
# 방법 1: 다른 포트 사용
streamlit run app.py --server.port 8502

# 방법 2: 기존 프로세스 종료 (Windows)
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# 방법 3: 기존 프로세스 종료 (macOS/Linux)
lsof -i :8501
kill -9 <PID>
```

---

## 배포 관련 문제

### 문제 12: "App failed to load"

**증상**: 배포된 앱이 로드되지 않음  
**원인**: 
- Secrets 미설정
- requirements.txt 오류
- 환경 변수 누락

**해결 방법**:

#### Streamlit Cloud
1. Dashboard → Settings → Secrets 확인
2. 로그 확인: 앱 이름 클릭 → "Manage app" → "Logs"

#### Heroku
```bash
heroku logs --tail
heroku config  # 환경 변수 확인
```

#### AWS EC2
```bash
journalctl -u streamlit -f
tail -f /var/log/syslog
```

### 문제 13: "Deployment stuck"

**증상**: 배포가 진행 중에서 멈춤  
**원인**: 
- 큰 파일 업로드
- 의존성 설치 시간 초과
- 네트워크 오류

**해결 방법**:
```bash
# Streamlit Cloud: 재배포
# Dashboard → 앱 → Reboot app

# Heroku: 빌드 취소 후 다시 시작
heroku builds:cancel
git push heroku main

# AWS: CloudWatch 로그 확인
```

### 문제 14: "High memory usage"

**증상**: 배포된 앱이 메모리 부족  
**원인**: 
- 캐싱되지 않은 데이터 로드
- 큰 DataFrame 처리
- 세션 누수

**해결 방법**:
```python
# 캐싱 추가
@st.cache_data
def load_data():
    # 데이터 로드
    pass

# 세션 상태 정리
for key in list(st.session_state.keys()):
    del st.session_state[key]
```

---

## 성능 문제

### 문제 15: "Slow data loading"

**증상**: 데이터 로드가 느림  
**원인**: 
- 캐싱 미사용
- 큰 데이터셋
- 네트워크 지연

**해결 방법**:
```python
# 캐싱 추가
@st.cache_data(ttl=3600)  # 1시간
def load_data():
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
    }
    response = requests.get(url, headers=headers)
    return pd.DataFrame(response.json())

# 데이터 필터링 (클라이언트 측)
filtered_data = data[data['column'] == value]
```

### 문제 16: "Chart rendering is slow"

**증상**: 차트가 천천히 렌더링됨  
**원인**: 
- 큰 데이터셋
- 복잡한 차트

**해결 방법**:
```python
# 데이터 샘플링
display_data = data.sample(min(len(data), 1000))

# 간단한 차트 사용
# mark_bar() 대신 mark_point()

# 캐싱
@st.cache_data
def create_chart(data):
    return alt.Chart(data).mark_bar().encode(...)
```

---

## 디버깅 팁

### 로그 레벨 설정

```bash
# DEBUG 모드로 실행
streamlit run app.py --logger.level=debug

# INFO 모드
streamlit run app.py --logger.level=info
```

### 콘솔 출력 추가

```python
# 데이터 확인
st.write(df.head())
st.write(df.info())

# 타입 확인
st.write(type(df))

# 에러 스택 확인
import traceback
try:
    # 코드
except Exception as e:
    st.error(f"Error: {e}")
    st.error(traceback.format_exc())
```

### Supabase 직접 테스트

```python
import requests

headers = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
}

response = requests.get(
    f"{SUPABASE_URL}/rest/v1/access?select=*",
    headers=headers
)

print(f"Status: {response.status_code}")
print(f"Data: {response.json()}")
```

---

## 빠른 해결 체크리스트

- [ ] 인터넷 연결 확인
- [ ] Supabase 서비스 상태 확인
- [ ] API 키 유효성 확인
- [ ] secrets.toml 파일 존재 확인
- [ ] 가상 환경 활성화 확인
- [ ] 의존성 설치 확인
- [ ] 파일 인코딩 확인 (UTF-8)
- [ ] 포트 충돌 확인
- [ ] 방화벽 설정 확인

---

## 추가 리소스

- [Streamlit 트러블슈팅](https://docs.streamlit.io/support/troubleshooting)
- [Supabase 지원](https://supabase.com/support)
- [GitHub Issues](https://github.com/ldhwan/test/issues)

---

**작성일**: 2026-06-04
