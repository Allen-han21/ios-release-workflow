# iOS Release Workflow

App Store Connect 릴리스 노트 업로드 및 버전 관리 자동화 도구입니다.

Jenkins/CI 의존 없이 개발자가 직접:
- 구글 시트에서 릴리스 노트 복사 → 터미널 명령어로 업로드
- App Store Connect에서 새 버전 생성
- 자동/수동 출시, 점진적 출시 설정

## 동작 방식

```
구글 시트 복사 → Makefile 명령어 → Python 파싱 → fastlane deliver → App Store Connect
```

1. **Makefile**: `make release-notes` 명령어 실행
2. **Python 스크립트**: 클립보드에서 탭 구분된 텍스트 파싱 → `fastlane/metadata/{언어}/release_notes.txt` 저장
3. **Fastlane**: `update_release_notes` lane 실행 → App Store Connect API Key로 인증 → 메타데이터 업로드

## 사전 준비 (최초 1회)

### 1. App Store Connect API 키 생성

1. [App Store Connect](https://appstoreconnect.apple.com) > 사용자 및 액세스 > 통합 > API 키
2. "+" 버튼으로 새 키 생성 (권한: Admin 또는 App Manager)
3. 생성된 `.p8` 파일 다운로드

### 2. 파일 설정

```bash
# 1. .p8 파일을 fastlane 폴더에 저장
cp ~/Downloads/AuthKey_XXXXXXXXXX.p8 fastlane/AuthKey.p8

# 2. 환경변수 설정
cp fastlane/.env.example fastlane/.env
```

### 3. fastlane/.env 수정

```bash
# App Store Connect API Key 설정
ASC_KEY_ID=YOUR_KEY_ID          # 키 ID (App Store Connect에서 확인)
ASC_ISSUER_ID=YOUR_ISSUER_ID    # 발급자 ID (App Store Connect에서 확인)
ASC_KEY_FILEPATH=./AuthKey.p8

# 앱 Bundle Identifier
APP_IDENTIFIER=com.example.myapp
```

## 사용법

### 릴리스 노트 업로드

1. 구글 시트에서 릴리스 노트 셀 복사 (KR/EN/JP 3개 또는 KR 1개)
2. 터미널에서 명령어 실행

```bash
# 3개 언어 (한국어/영어/일본어)
make release-notes

# 한국어만
make release-notes-ko

# 특정 버전에 업로드 (없으면 자동 생성)
make release-notes VERSION=2026.128.0

# 옵션 포함
make release-notes VERSION=2026.128.0 AUTO_RELEASE=true PHASED=true
```

### 버전만 생성 (릴리스 노트 없이)

```bash
make create-version VERSION=2026.128.0
make create-version VERSION=2026.128.0 AUTO_RELEASE=true PHASED=true
```

### 옵션 설명

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `VERSION` | 버전 문자열 (예: 2026.128.0) | 제출 준비 중 버전 |
| `AUTO_RELEASE` | `true`=심사 승인 후 자동 출시 | - |
| `PHASED` | `true`=7일 점진적 출시 | - |

## 버전 감지

- fastlane deliver가 App Store Connect에서 **"제출 준비 중"인 버전을 자동 감지**하여 업로드
- `VERSION` 옵션으로 특정 버전 지정 가능 (없으면 자동 생성)

## 구글 시트 형식

### 3개 언어 (탭으로 구분)
```
한국어 내용    영어 내용    일본어 내용
```

### 한국어만
```
한국어 내용
```

## 파일 구조

```
├── Makefile                           # 메인 명령어
├── MakeScripts/
│   └── parse-release-notes.py         # 클립보드 파싱 스크립트
└── fastlane/
    ├── Fastfile                       # fastlane 설정
    ├── .env                           # 환경변수 (gitignore)
    ├── .env.example                   # 환경변수 예시
    └── AuthKey.p8                     # API 키 (gitignore)
```

## 프로젝트에 통합하기

1. 이 저장소의 파일들을 프로젝트에 복사
2. Makefile 내용을 기존 Makefile에 병합 (또는 include)
3. Fastfile 내용을 기존 Fastfile에 추가

## 여러 앱 지원

여러 앱을 관리하는 경우 `fastlane/.env`에 앱별 Bundle ID 추가:

```bash
# 앱 1
APP1_IDENTIFIER=com.example.app1

# 앱 2
APP2_IDENTIFIER=com.example.app2
```

Makefile과 Fastfile에서 `target` 파라미터로 앱 구분:

```bash
make release-notes TARGET=app1
make release-notes TARGET=app2
```

## 요구사항

- macOS (클립보드 접근에 `pbpaste` 사용)
- Python 3
- [fastlane](https://fastlane.tools/)
- Ruby + Bundler

## 라이선스

MIT License
