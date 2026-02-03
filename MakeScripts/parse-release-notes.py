#!/usr/bin/env python3
"""
구글 시트에서 복사한 릴리스 노트를 파싱하여 언어별 파일로 저장
입력: 클립보드 (탭으로 구분된 KR/EN/JP 또는 KR만)
출력: fastlane/metadata/{ko,en-US,en-AU,ja}/release_notes.txt

사용법:
  python3 parse-release-notes.py           # 기본: 3개 언어 (KR/EN/JP)
  python3 parse-release-notes.py --ko-only # 한국어만
"""
import subprocess
import csv
import os
import shutil
import sys

METADATA_BASE = 'fastlane/metadata'
ALLOWED_LANGS = ['ko', 'en-US', 'en-AU', 'ja']

def get_clipboard():
    """macOS 클립보드에서 텍스트를 가져옵니다."""
    try:
        result = subprocess.run(['pbpaste'], capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ 클립보드를 읽을 수 없습니다: {e}")
        sys.exit(1)

    content = result.stdout
    if not content.strip():
        print("❌ 클립보드가 비어 있습니다. 구글 시트에서 복사 후 다시 실행하세요.")
        sys.exit(1)

    return content

def safe_rmtree(lang):
    """안전하게 언어 디렉토리를 삭제합니다."""
    if lang not in ALLOWED_LANGS:
        return

    path = os.path.join(METADATA_BASE, lang)
    abs_path = os.path.abspath(path)
    abs_base = os.path.abspath(METADATA_BASE)

    if not abs_path.startswith(abs_base):
        print(f"⚠️  안전 검증 실패: {path}")
        return

    if os.path.exists(abs_path):
        shutil.rmtree(abs_path)
        print(f"🗑️  {lang} 디렉토리 삭제됨")

def parse_and_save(ko_only=False):
    """클립보드에서 릴리스 노트를 파싱하여 저장합니다."""
    clipboard = get_clipboard()

    if ko_only:
        # 한국어만
        ko = clipboard.strip().strip('"')

        os.makedirs(f'{METADATA_BASE}/ko', exist_ok=True)
        with open(f'{METADATA_BASE}/ko/release_notes.txt', 'w') as f:
            f.write(ko)

        # 다른 언어 디렉토리 삭제 (이전 실행에서 남은 폴더 제거)
        for lang in ['en-US', 'en-AU', 'ja']:
            safe_rmtree(lang)

        print("✅ 릴리스 노트 저장 완료 (한국어만)\n")
        print("=" * 50)
        print("[한국어]")
        print("=" * 50)
        print(ko)
        print()
        return

    # 3개 언어
    reader = csv.reader([clipboard], delimiter='\t', quotechar='"')

    for row in reader:
        if len(row) < 3:
            print(f"❌ 3개 언어가 필요합니다. 현재: {len(row)}개")
            print("구글 시트에서 KR/EN/JP 3개 셀을 선택 후 복사하세요.")
            sys.exit(1)

        ko, en, ja = row[0], row[1], row[2]

        # 따옴표 제거 (있는 경우)
        ko = ko.strip().strip('"')
        en = en.strip().strip('"')
        ja = ja.strip().strip('"')

        # 디렉토리 생성
        for lang in ALLOWED_LANGS:
            os.makedirs(f'{METADATA_BASE}/{lang}', exist_ok=True)

        # 파일 저장
        with open(f'{METADATA_BASE}/ko/release_notes.txt', 'w') as f:
            f.write(ko)
        with open(f'{METADATA_BASE}/en-US/release_notes.txt', 'w') as f:
            f.write(en)
        with open(f'{METADATA_BASE}/en-AU/release_notes.txt', 'w') as f:
            f.write(en)  # 영어(호주)는 영어(미국)와 동일
        with open(f'{METADATA_BASE}/ja/release_notes.txt', 'w') as f:
            f.write(ja)

        # 미리보기 출력
        print("✅ 릴리스 노트 저장 완료\n")
        print("=" * 50)
        print("[한국어]")
        print("=" * 50)
        print(ko)
        print()
        print("=" * 50)
        print("[English]")
        print("=" * 50)
        print(en)
        print()
        print("=" * 50)
        print("[日本語]")
        print("=" * 50)
        print(ja)
        print()

if __name__ == '__main__':
    ko_only = '--ko-only' in sys.argv
    parse_and_save(ko_only=ko_only)
