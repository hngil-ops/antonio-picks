#!/usr/bin/env python3
"""안또니오 살림·쇼핑템 — 상품 1건 추가 도우미.

data/products.json 에 항목을 넣고, 썸네일 이미지를 320x320 정사각 JPEG 로
assets/thumbs/NN.jpg 에 저장합니다. 번호는 기존 최대 + 1 로 자동 부여.

--deploy 를 붙이면 변경분(data/products.json + 새 썸네일)을 커밋해
GitHub(hngil-ops/antonio-picks) main 브랜치로 푸시합니다.
GitHub Pages 가 자동으로 다시 빌드해 https://hngil-ops.github.io/antonio-picks/ 에 반영됩니다.

사용 예:
  python3 tools/add_product.py \
    --title "무선 미니 전동 다지기 350ml" \
    --url https://link.coupang.com/a/XXXXXXXX \
    --price "1만 원대" --date 12.13 --tag "다지기 마늘 주방" \
    --thumb downloads/inpock_thumb_bofu_20261213_eve.png \
    --deploy
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "data", "products.json")
THUMB_DIR = os.path.join(ROOT, "assets", "thumbs")
REPO_SLUG = "hngil-ops/antonio-picks"
REPO_URL = f"https://github.com/{REPO_SLUG}.git"
PAGES_URL = "https://hngil-ops.github.io/antonio-picks/"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", ROOT, *args], text=True, capture_output=True)


def deploy_github_pages(files: list[str], message: str) -> int:
    """files 를 커밋해 origin main 으로 푸시한다. 실패하면 0이 아닌 값을 돌려준다."""
    if _git("rev-parse", "--is-inside-work-tree").returncode != 0:
        print(f"git 저장소가 아닙니다: {ROOT}", file=sys.stderr)
        return 1

    rel_files = [os.path.relpath(os.path.abspath(f), ROOT) for f in files]

    r = _git("add", "--", *rel_files)
    if r.returncode != 0:
        print("git add 실패:", r.stderr.strip(), file=sys.stderr)
        return 1

    r = _git("diff", "--cached", "--quiet")
    if r.returncode == 0:
        print("커밋할 변경분이 없습니다(이미 반영됨).")
    else:
        r = _git("commit", "-m", message)
        if r.returncode != 0:
            print("git commit 실패:", (r.stderr or r.stdout).strip(), file=sys.stderr)
            return 1
        print("커밋:", (r.stdout.strip().splitlines() or [""])[0])

    # origin 이 없거나 다른 주소면 이 저장소 주소로 맞춘다.
    origin = _git("remote", "get-url", "origin")
    if origin.returncode != 0:
        r = _git("remote", "add", "origin", REPO_URL)
    else:
        url = origin.stdout.strip()
        if REPO_SLUG not in url:
            r = _git("remote", "set-url", "origin", REPO_URL)
        else:
            r = subprocess.CompletedProcess([], 0, "", "")
    if r.returncode != 0:
        print("git remote 설정 실패:", r.stderr.strip(), file=sys.stderr)
        return 1

    r = _git("push", "origin", "HEAD:main")
    if r.returncode != 0:
        print("git push 실패:", (r.stderr or r.stdout).strip(), file=sys.stderr)
        print("  로컬 커밋은 남아 있습니다. 네트워크·인증 확인 후 다시 push 하세요.", file=sys.stderr)
        return 1

    print(f"GitHub 푸시 완료 → {REPO_SLUG} (main)")
    print(f"GitHub Pages 반영(약 30~120초): {PAGES_URL}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True, help="제품 이름 (브랜드·모델명 제외)")
    ap.add_argument("--url", required=True, help="제휴 링크")
    ap.add_argument("--price", default="", help="가격대 예: 1만 원대")
    ap.add_argument("--date", default="", help="표시용 날짜 예: 12.13")
    ap.add_argument("--tag", default="", help="검색 보조 키워드 (공백 구분)")
    ap.add_argument("--thumb", default="", help="썸네일 원본 이미지 경로")
    ap.add_argument(
        "--deploy",
        action="store_true",
        help="추가 후 GitHub Pages(hngil-ops/antonio-picks)에 커밋·푸시",
    )
    args = ap.parse_args()

    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    products = data.get("products", [])
    num = max([p.get("num", 0) for p in products], default=0) + 1
    thumb_rel = ""

    if args.thumb:
        src = args.thumb
        if not os.path.isabs(src) and not os.path.exists(src):
            # 작업 폴더 기준 경로가 없으면 현재 디렉터리 기준으로도 찾아본다.
            cwd_candidate = os.path.abspath(src)
            src = cwd_candidate if os.path.exists(cwd_candidate) else os.path.join(ROOT, src)
        if not os.path.exists(src):
            print(f"썸네일 파일을 찾지 못했습니다: {args.thumb}", file=sys.stderr)
            return 1
        try:
            from PIL import Image
        except ImportError:
            print("Pillow 가 필요합니다: pip install Pillow", file=sys.stderr)
            return 1
        os.makedirs(THUMB_DIR, exist_ok=True)
        out_rel = f"assets/thumbs/{num:02d}.jpg"
        out_abs = os.path.join(ROOT, out_rel)
        im = Image.open(src).convert("RGB")
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        im = im.resize((320, 320), Image.LANCZOS)
        im.save(out_abs, "JPEG", quality=86, optimize=True, progressive=True)
        thumb_rel = out_rel

    entry = {
        "num": num,
        "title": args.title,
        "price": args.price,
        "date": args.date,
        "tag": args.tag,
        "url": args.url,
        "thumb": thumb_rel,
    }
    products.insert(0, entry)
    data["products"] = products

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"추가 완료: {num}. {args.title}")
    print(f"  링크   : {args.url}")
    print(f"  썸네일 : {thumb_rel or '(없음)'}")

    if args.deploy:
        files = [JSON_PATH] + ([os.path.join(ROOT, thumb_rel)] if thumb_rel else [])
        date_part = f"({args.date})" if args.date else ""
        message = f"feat: {num}번 {args.title} 추가{date_part}"
        print("\nGitHub Pages 배포 중…")
        return deploy_github_pages(files, message)

    print("\n다음 명령으로 배포하세요:")
    print("  git add -A && git commit -m \"feat: 상품 추가\" && git push origin main")
    print(f"  다음부터는 스크립트 실행 시 --deploy 를 붙이면 자동 배포됩니다 → {PAGES_URL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
