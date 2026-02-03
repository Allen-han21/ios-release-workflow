# iOS Release Workflow
# App Store Connect 릴리스 노트 & 버전 관리
#
# 사전 준비:
#   1. App Store Connect > 사용자 및 액세스 > 통합 > API 키 생성
#   2. .p8 파일을 fastlane/AuthKey.p8 에 저장
#   3. fastlane/.env.example 을 .env 로 복사 후 값 설정
#
# 사용법:
#   make release-notes              # 3개 언어 (제출 준비 중 버전)
#   make release-notes-ko           # 한국어만
#   make release-notes VERSION=2026.128.0
#   make release-notes VERSION=2026.128.0 AUTO_RELEASE=true PHASED=true
#
#   make create-version VERSION=2026.128.0
#   make create-version VERSION=2026.128.0 AUTO_RELEASE=true PHASED=true
#
# 옵션:
#   VERSION      버전 문자열 (예: 2026.128.0)
#   AUTO_RELEASE true=심사 승인 후 자동 출시 / false=수동 출시
#   PHASED       true=7일 점진적 출시 / false=즉시 전체 출시

.PHONY: release-notes release-notes-ko create-version help

help:
	@echo "iOS Release Workflow"
	@echo ""
	@echo "릴리스 노트 업로드:"
	@echo "  make release-notes              3개 언어 (KR/EN/JP)"
	@echo "  make release-notes-ko           한국어만"
	@echo "  make release-notes VERSION=X.X.X"
	@echo ""
	@echo "버전 생성:"
	@echo "  make create-version VERSION=X.X.X"
	@echo ""
	@echo "옵션:"
	@echo "  VERSION      버전 문자열"
	@echo "  AUTO_RELEASE true=자동 출시"
	@echo "  PHASED       true=점진적 출시"

release-notes: ## 릴리스 노트 업로드 (3개 언어)
	@python3 MakeScripts/parse-release-notes.py
	@read -p "릴리스 노트를 App Store Connect에 업로드하시겠습니까? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		cd fastlane && bundle exec fastlane update_release_notes \
			$(if $(VERSION),app_version:$(VERSION)) \
			$(if $(AUTO_RELEASE),automatic_release:$(AUTO_RELEASE)) \
			$(if $(PHASED),phased_release:$(PHASED)); \
	else \
		echo "취소됨"; \
	fi

release-notes-ko: ## 릴리스 노트 업로드 (한국어만)
	@python3 MakeScripts/parse-release-notes.py --ko-only
	@read -p "릴리스 노트를 App Store Connect에 업로드하시겠습니까? (y/N): " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		cd fastlane && bundle exec fastlane update_release_notes \
			ko_only:true \
			$(if $(VERSION),app_version:$(VERSION)) \
			$(if $(AUTO_RELEASE),automatic_release:$(AUTO_RELEASE)) \
			$(if $(PHASED),phased_release:$(PHASED)); \
	else \
		echo "취소됨"; \
	fi

create-version: ## App Store Connect 버전 생성
ifndef VERSION
	$(error VERSION이 필요합니다. 예: make create-version VERSION=2026.128.0)
endif
	@cd fastlane && bundle exec fastlane create_app_version \
		app_version:$(VERSION) \
		$(if $(AUTO_RELEASE),automatic_release:$(AUTO_RELEASE)) \
		$(if $(PHASED),phased_release:$(PHASED))
