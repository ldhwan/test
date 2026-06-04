# 🚀 배포 가이드

Streamlit 대시보드를 Streamlit Cloud 또는 다른 플랫폼에 배포하는 방법을 설명합니다.

---

## 📋 목차
1. [Streamlit Cloud 배포](#streamlit-cloud-배포)
2. [Heroku 배포](#heroku-배포)
3. [AWS 배포](#aws-배포)
4. [환경 변수 설정](#환경-변수-설정)
5. [모니터링](#모니터링)

---

## Streamlit Cloud 배포

### 1단계: GitHub 저장소 준비

```bash
# 로컬 변경사항 커밋
git add .
git commit -m "Prepare for deployment"
git push origin main
```

**필수 파일 확인:**
- ✅ `app.py`
- ✅ `requirements.txt`
- ✅ `.gitignore` (secrets.toml 제외)
- ✅ `.streamlit/secrets.toml.example`

### 2단계: Streamlit Cloud 연결

1. [Streamlit Cloud](https://streamlit.io/cloud) 접속
2. GitHub 계정으로 로그인
3. "New app" 클릭
4. 저장소 선택:
   - Repository: `ldhwan/test`
   - Branch: `streamlit`
   - Main file path: `app.py`

### 3단계: Secrets 설정

1. Deploy 후 "Advanced settings" → "Secrets" 클릭
2. 다음 내용 추가:

```toml
supabase_url = "https://cxuuftjlxkjjurowiifs.supabase.co"
supabase_key = "YOUR_ANON_API_KEY"
```

### 4단계: 배포 확인

- 앱이 자동으로 빌드 및 배포됨
- `https://<username>-<app-name>.streamlit.app/` 에서 접속 가능

---

## Heroku 배포

### 1단계: Heroku 계정 생성

[Heroku](https://www.heroku.com) 가입

### 2단계: Heroku CLI 설치

```bash
# macOS
brew tap heroku/brew && brew install heroku

# Windows (Chocolatey)
choco install heroku-cli

# 로그인
heroku login
```

### 3단계: 필요한 파일 생성

#### `Procfile` 생성
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

#### `setup.sh` 생성
```bash
mkdir -p ~/.streamlit/

echo "\
[server]\n\
port = $PORT\n\
enableCORS = false\n\
headless = true\n\
" > ~/.streamlit/config.toml
```

### 4단계: 앱 배포

```bash
# Heroku 앱 생성
heroku create your-app-name

# 환경 변수 설정
heroku config:set SUPABASE_URL="https://cxuuftjlxkjjurowiifs.supabase.co"
heroku config:set SUPABASE_KEY="YOUR_ANON_API_KEY"

# 배포
git push heroku main
```

### 5단계: 앱 확인

```bash
heroku open
```

---

## AWS 배포

### EC2를 사용한 배포

#### 1단계: EC2 인스턴스 생성

1. AWS Management Console 접속
2. EC2 → "Launch Instance"
3. Ubuntu 20.04 LTS 선택
4. 인스턴스 타입: t2.micro (프리 티어)
5. Security Group: HTTP(80), HTTPS(443) 허용

#### 2단계: 서버 설정

```bash
# SSH 연결
ssh -i your-key.pem ec2-user@your-instance-ip

# Python 및 필수 패키지 설치
sudo yum update -y
sudo yum install python3 python3-pip git -y

# 저장소 클론
git clone https://github.com/ldhwan/test.git
cd test
git checkout streamlit

# 의존성 설치
pip3 install -r requirements.txt
```

#### 3단계: Streamlit 설정

```bash
# secrets.toml 생성
mkdir -p ~/.streamlit
cat > ~/.streamlit/secrets.toml << EOF
supabase_url = "https://cxuuftjlxkjjurowiifs.supabase.co"
supabase_key = "YOUR_ANON_API_KEY"
EOF
```

#### 4단계: Nginx 역프록시 설정

```bash
sudo yum install nginx -y
sudo systemctl start nginx

# Nginx 설정 편집
sudo nano /etc/nginx/sites-available/default
```

다음 설정 추가:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 5단계: Systemd 서비스 생성

```bash
sudo cat > /etc/systemd/system/streamlit.service << EOF
[Unit]
Description=Streamlit Dashboard
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/home/$USER/test
ExecStart=/usr/local/bin/streamlit run app.py --server.port=8501 --server.address=127.0.0.1
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable streamlit
sudo systemctl start streamlit
```

#### 6단계: SSL 인증서 설정 (선택)

```bash
sudo apt-get install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

---

## 환경 변수 설정

### Streamlit Cloud
1. Dashboard → Settings → Secrets
2. TOML 형식으로 입력:
```toml
supabase_url = "..."
supabase_key = "..."
```

### Heroku
```bash
heroku config:set VAR_NAME=value
heroku config:get VAR_NAME  # 확인
```

### 로컬 개발
`.streamlit/secrets.toml`:
```toml
supabase_url = "..."
supabase_key = "..."
```

---

## 모니터링

### Streamlit Cloud 모니터링

1. Dashboard → App analytics 확인
2. 실시간 메트릭 (User sessions, Performance)
3. 에러 로그 확인

### 로그 확인

```bash
# Streamlit Cloud
streamlit logs app-name

# Heroku
heroku logs --tail

# EC2
tail -f /var/log/streamlit.log
```

### 성능 최적화

1. **캐싱 활용**
   ```python
   @st.cache_data
   def load_data():
       # 데이터 로드
       pass
   ```

2. **세션 상태 관리**
   ```python
   if 'key' not in st.session_state:
       st.session_state.key = value
   ```

3. **이미지 최적화**
   - 필요시 이미지 압축
   - 적절한 이미지 포맷 선택

---

## 배포 후 체크리스트

- [ ] 앱이 정상 로드되는지 확인
- [ ] 필터링 기능 테스트
- [ ] 차트 표시 확인
- [ ] 데이터 로드 확인
- [ ] 모바일 반응형 테스트
- [ ] SSL 인증서 확인 (HTTPS)
- [ ] 에러 로그 확인
- [ ] 성능 모니터링 설정

---

## 문제 해결

### 앱이 로드되지 않음
1. 로그 확인
2. 환경 변수 설정 확인
3. Supabase 연결 확인

### 데이터가 나타나지 않음
1. Supabase 테이블 권한 확인
2. API 키 유효성 확인
3. 네트워크 연결 확인

### 성능 저하
1. 캐싱 재검토
2. 데이터 쿼리 최적화
3. 이미지/파일 최적화

---

**작성일**: 2026-06-04
