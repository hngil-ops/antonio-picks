#!/usr/bin/env bash
# 안또니오 살림·쇼핑템 → Netlify 배포 (draft 옵션 지원)
#   사용법:
#     ./tools/deploy_netlify.sh              # 운영 반영
#     DRAFT=1 ./tools/deploy_netlify.sh      # 드래프트(미리보기)만
#   - 토큰은 vault의 NETLIFY_TOKEN 항목에 저장돼 있다(값은 화면에 찍지 않음).
set -euo pipefail

SITE_ID="43a6256f-c729-442f-a4b3-3ec122b69e5c"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DRAFT="${DRAFT:-0}"

if [ -z "${NETLIFY_TOKEN:-}" ]; then
  echo "NETLIFY_TOKEN is empty. Run: NETLIFY_TOKEN=\"\$NETLIFY_TOKEN\" $0" >&2
  exit 1
fi

TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMPDIR"' EXIT
ZIP="$TMPDIR/site.zip"

python3 - "$ROOT" "$ZIP" <<'PY'
import os, sys, zipfile
root, out = sys.argv[1], sys.argv[2]
skip_dirs = {'.git', '_preview'}
skip_files = {'site.zip'}
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for f in filenames:
            if f in skip_files:
                continue
            full = os.path.join(dirpath, f)
            z.write(full, os.path.relpath(full, root))
print("zipped:", os.path.getsize(out), "bytes")
PY

Q=""
if [ "$DRAFT" = "1" ]; then Q="?draft=true"; fi

RESP="$(curl -sS -X POST \
  -H "Authorization: Bearer $NETLIFY_TOKEN" \
  -H "Content-Type: application/zip" \
  --data-binary "@$ZIP" \
  "https://api.netlify.com/api/v1/sites/$SITE_ID/deploys$Q")"

DEPLOY_ID="$(printf '%s' "$RESP" | python3 -c 'import sys,json; print(json.load(sys.stdin).get("id",""))')"
if [ -z "$DEPLOY_ID" ]; then
  echo "deploy request failed:" >&2
  printf '%s\n' "$RESP" | head -c 800 >&2
  exit 1
fi
printf '%s' "$RESP" | python3 -c 'import sys,json; d=json.load(sys.stdin); print("draft:", d.get("draft"), "| ssl_url:", d.get("deploy_ssl_url"))'
echo "deploy $DEPLOY_ID created"

for i in $(seq 1 60); do
  STATE="$(curl -sS -H "Authorization: Bearer $NETLIFY_TOKEN" \
    "https://api.netlify.com/api/v1/deploys/$DEPLOY_ID" \
    | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d.get("state",""))')"
  case "$STATE" in
    ready|current) echo "deploy ready ($STATE) id=$DEPLOY_ID → https://antonio-picks.netlify.app/"; exit 0 ;;
    error|rejected) echo "deploy failed: $STATE" >&2; exit 1 ;;
  esac
  sleep 2
done
echo "deploy still processing: https://app.netlify.com/projects/antonio-picks/deploys/$DEPLOY_ID" >&2
exit 1
