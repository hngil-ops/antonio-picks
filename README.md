# 안또니오 살림·쇼핑템

숏폼(유튜브 쇼츠 · 인스타 릴스 · 네이버 클립 · 틱톡)에 나온 제품을 **번호·이름으로 바로 찾는** 모바일 링크 페이지입니다.
상품은 `data/products.json` 한 곳에서만 관리합니다.

- 배포 주소: **https://hngil-ops.github.io/antonio-picks/**
- 호스팅: GitHub Pages — 저장소 `hngil-ops/antonio-picks` (Public · `main` 브랜치 `/` · 무료)
  - 2026-12-20 Netlify(`antonio-picks.netlify.app`) 무료 크레딧 소진으로 GitHub Pages로 이전했습니다.
- 인포크링크: https://link.inpock.co.kr/ant_onio_k

## 구조

```
index.html            화면 뼈대 (상단 제휴 고지 띠 · 프로필 · 검색 · 목록)
assets/style.css      스타일 (크림 베이지 · 흰 카드 · max-width 480px)
assets/app.js         목록 렌더 · 실시간 검색 · 링크 복사/공유
assets/profile.jpg    원형 프로필 이미지 (420×420)
assets/thumbs/NN.jpg  제품 썸네일 (320×320, 저장소 안 로컬 이미지)
data/products.json    상품 데이터 (여기만 고치면 됨)
tools/add_product.py  상품 1건 추가 도우미 (JSON + 썸네일 자동 처리 + GitHub Pages 배포)
tools/deploy_netlify.sh  (미사용) 예전 Netlify 배포 스크립트
```

## 상단 퍼널 허브 (2026-12-14 개편)

`index.html`의 프로필 아래 두 섹션이 퍼널 허브입니다. 상품 목록(`data/products.json`)과 분리돼 있어 **HTML만 고치면** 됩니다.

1. **🍊 민키 산지직송 제철과일** — 쿠팡 윙 판매중 4종(사과·감귤·한라봉·배) 카드 + 「설 청도 반건시 곶감 선물세트」 1월 오픈 예고.
   - 한라봉은 2026-12-15 파트너스 간편링크가 풀려(정식 productId `9871769391`, 기본 링크 `https://link.coupang.com/a/ju1Ccq2v2i`) 단축링크로 교체했습니다.
   - 곶감은 2027-01-10 등록 예정 → 실제 판매가 열리면 예고 배너를 링크 카드로 바꿉니다.
2. **📘 실무·수익화 자료 & 전자책** — 크몽 `#903691`·`#897351`(판매중), KDP 『Cozy Forest Bakery』(ASIN `B0HVTXKB5K`), `#915021`·`#915083`은 심사 중이라 링크 없이 배지로만 표시. 승인되면 `#915021`·`#915083` 카드를 `<a href="https://kmong.com/gig/…">`로 바꿉니다.
   - **확인된 URL만** 넣습니다. `www.coupang.com`·`kmong.com`은 서버에서 403/미공개(404)일 수 있으니 새 링크는 실제로 열리는지 먼저 확인하세요.

검색어를 입력하면 `body.is-searching`이 붙어 두 허브는 접히고 목록만 남습니다(app.js).

## 새 상품 추가하는 법 (숏폼 발행할 때마다)

### 1) 도우미 스크립트로 추가 (권장)

```bash
python3 tools/add_product.py \
  --title "무선 미니 전동 다지기 350ml" \
  --url  "https://link.coupang.com/a/XXXXXXXX" \
  --price "1만 원대" \
  --date  "12.13" \
  --tag   "다지기 마늘 주방" \
  --thumb downloads/inpock_thumb_bofu_20261213_eve.png \
  --deploy
```

- `--thumb` 이미지는 자동으로 정사각 크롭 → 320×320 → `assets/thumbs/NN.jpg` 로 저장됩니다.
- 번호는 기존 최대 번호 + 1 로 자동 부여되고, 페이지에서는 **최신 번호가 맨 위**에 옵니다.
- `--thumb` 을 생략하면 썸네일 없이 추가되니, 발행할 때 만든 860×860 인포크 썸네일을 그대로 넘기면 됩니다.
- `--deploy` 를 붙이면 `data/products.json` 과 새 썸네일을 `git add` → 커밋 → `origin main` 으로 푸시까지 합니다. GitHub Pages가 1~2분 안에 자동 반영합니다.

### 2) JSON 직접 편집

`data/products.json` 의 `products` 배열 **맨 앞**에 한 덩어리만 추가하고 `git push` 하면 됩니다.

```json
{
  "num": 19,
  "title": "제품 이름",
  "price": "1만 원대",
  "date": "12.13",
  "tag": "검색 보조 키워드",
  "url": "https://link.coupang.com/a/XXXXXXXX",
  "thumb": "assets/thumbs/19.jpg"
}
```

- `num` 은 겹치지 않게(최대 + 1), `thumb` 은 `assets/thumbs/` 안의 로컬 파일만 사용하세요(외부 이미지 핫링크 금지).
- 검색은 **번호(예: `16`, `05`)** 와 **이름·태그(예: `곰팡이`, `한라봉`, `다지기`)** 둘 다 됩니다.

### 3) 반영 확인

```bash
git push origin main
curl -s https://hngil-ops.github.io/antonio-picks/data/products.json | head -20
```

GitHub Pages는 `main` 브랜치에 푸시하면 자동으로 다시 빌드합니다(보통 30~120초).
`data/products.json` 은 캐시 없이 읽으므로, 상품만 추가할 때는 아래 버전 쿼리를 건드릴 필요가 없습니다.

> **CSS/JS를 고칠 때만** `index.html` 의 `assets/style.css?v=20261214` · `assets/app.js?v=20261214`
> 뒤 숫자를 오늘 날짜로 바꿔 주세요. 그래야 방문자 브라우저가 예전 파일을 쓰지 않습니다.

## 지켜야 할 것

- 상단 띠의 제휴 고지 문구는 **고정**입니다(쿠팡 파트너스 · 네이버 쇼핑커넥트 · 컬리큐레이터).
- 제품명은 영상에서 쓴 표현(상황어) 위주로, 브랜드·모델명은 넣지 않는 기존 원칙을 유지합니다.
- 가격은 `1만 원대` 같은 **가격대**로만 적습니다(판매처에서 수시로 바뀜).
- 썸네일은 저장소 안 로컬 이미지만. 외부 URL을 넣으면 깨질 수 있습니다.
- 이 저장소는 **Public** 입니다. 토큰·비밀번호·개인 이메일·계정 ID를 파일에 적지 마세요.
