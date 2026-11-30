# 쿠팡 파트너스 링크 검증 (매일, 게시 전 필수)

운영자 규칙: 쿠팡 바로가기는 **쿠팡 파트너스로 연결되는지 확인**하고, 연결이 안 되거나 **엉뚱한 페이지**가 열리거나 **페이지 정보를 열 수 없으면 추천 제품에서 무조건 뺀다**.

> **우선 규칙(운영자 요청 11-30, 쿠팡 IP 차단 대응):** 아래 '쿠팡 접속 차단이면 즉시 중단'과 '접속량 줄이기(하루 최대 30번·8~10초 간격·최근 3일 통과 링크는 생략)' 규칙은 예약 작업 지시문의 "모든 cp 를 매일 하나씩 연다"보다 우선한다.

## 방법 (Claude in Chrome, 사용자의 실제 크롬)
1. 오늘 호 picks 의 cp 를 하나씩 새 탭에서 연다(navigate). 4~5초 기다린다.
2. 같은 탭에서 아래 스크립트를 실행한다.

```js
(() => {
  const u = location.href;
  const el = document.querySelector('.prod-buy-header__title, h1.prod-buy-header__title, h2.prod-buy-header__title, .product-title, h1');
  const title = ((el && el.innerText) || document.title || '').trim().slice(0, 160);
  const body = (document.body && document.body.innerText || '').slice(0, 6000);
  const blocked = /사용권한이 없습니다|사용권한이 제한된|Access Denied|You don't have permission|Reference #?\s*\d/i.test(body + ' ' + document.title);
  const err = !blocked && /페이지를 찾을 수 없|존재하지 않는 상품|판매 ?중지|판매 ?종료|품절|접근이 거부|일시적인 오류/.test(body);
  return { u, product: /coupang\.com\/vp\/products\/\d+/.test(u), partner: /[?&]lptag=AF/i.test(u), title, err, blocked };
})()
```

### 먼저 확인: 쿠팡 접속 차단(blocked=true)이면 즉시 중단 — 링크 탓이 아님
'요청하신 페이지의 사용권한이 없습니다'(Ref … 끝에 IP 주소) 화면은 링크 문제가 아니라, 짧은 시간에 접속이 몰려 쿠팡이 **이 PC의 인터넷 주소(IP)를 일시 차단**한 것이다(보통 1시간~2일 뒤 저절로 풀림). 이때는:
- 그 자리에서 쿠팡 접속(링크 검증·partners.coupang.com 검색·링크 생성·이미지 받기)을 **모두 멈춘다**. 다시 열어 보거나 새로고침하지 않는다(차단이 길어짐).
- cpcheck.json 은 **건드리지 않는다**(ok=false 로 바꾸지 않음, 새 링크도 만들지 않음). 오늘 열어 본 링크 중 차단 전에 통과한 것만 ok=true 로 기록한다.
- 제품을 picks 에서 지우거나 다른 모델로 바꾸지 않는다. 오늘 호는 클라우드판 규칙(cpcheck.json 기존 기록 기준)으로 게시한다.
- 보고에 "쿠팡 접속 차단(IP) 감지 — 링크 검증 중단, 다음 실행에서 이어서 검증"을 적는다.

### 접속량 줄이기 (차단 예방)
- 링크와 링크 사이에 **8~10초** 쉰다. 한 번 실행에서 쿠팡 페이지(링크 검증 + 파트너스 검색 합계)는 **최대 30번**까지만 연다.
- 우선순위: ① why 가 "운영자 보고(11-30)"로 시작하는 링크 ② 오늘 새로 넣는 링크 ③ 마지막 ok=true 날짜가 가장 오래된 링크. 30번을 넘는 나머지는 다음 날 이어서 검증한다.
- 최근 3일 안에 ok=true 로 통과한 링크는 다시 열지 않아도 된다(그대로 노출 가능).
- 같은 링크를 연달아 두 번 열지 않는다.

3. 판정 — (blocked=false 일 때만) 아래 중 하나라도 해당하면 **ok=false**:
   - product=false (상품 페이지가 아님) 또는 partner=false (lptag=AF… 없음)
   - err=true (없는 상품·판매 종료·품절·오류 페이지)
   - title 이 picks 의 제품명·모델명과 같은 모델이 아님(용량·크기·세대·색상 코드까지 비교)
   - 15초 안에 열리지 않음
4. 결과를 tools/cpcheck.json 의 links 에 기록한다:
   `"<cp>": {"ok": true|false, "date": "YYYY-MM-DD", "id": "<pick id>", "title": "<쿠팡 상품명>", "why": "<실패 이유>"}`
5. ok=false 인 제품은 오늘 호 picks 에서도 지운다(build.py·메일·클라이언트도 cpcheck.json 을 보고 한 번 더 걸러 냄).
   카테고리 최소 개수(TV 4종·로봇 6종 등)가 모자라면 쿠팡 파트너스에서 같은 모델이 확인되는 다른 인기 모델로 채운다.

크롬을 쓸 수 없는 날(클라우드판)은 새 링크를 만들거나 검증할 수 없으므로, cpcheck.json 에서 ok=false 인 제품을 빼고 지난 검증이 통과한 제품만 유지한다.

## 재검증 대기 (2026-11-30~)
운영자가 "쿠팡 파트너스 연결이 다 막혔다"고 보고해(11-30), 그때까지의 링크 59개를 모두 ok=false(why: "운영자 보고(11-30) … 재검증 전까지 노출 중지")로 막아 두었다.
- 크롬을 쓸 수 있는 첫 실행에서는 오늘 호 링크만이 아니라 cpcheck.json 에서 why 가 "운영자 보고(11-30)"로 시작하는 링크를 **모두** 위 1~3 절차로 다시 연다.
- 통과하면 ok=true·date·title 로 덮어쓰고, 실패하면 why 를 실제 실패 이유로 바꾼다. 실패한 제품은 쿠팡 파트너스(partners.coupang.com) 링크 생성으로 같은 모델의 새 링크를 만들어 다시 검증하고, 그것도 안 되면 뺀다.
- 재검증 전에는 이 59개 제품을 issues/*.json 에서 지우지 않는다(build.py 가 노출만 막는다). 클라우드판도 지우지 않는다.
- 위 '쿠팡 접속 차단이면 즉시 중단'·'접속량 줄이기'(하루 최대 30번, 8~10초 간격) 규칙이 이 재검증보다 우선한다. 59개를 하루에 다 못 열면 며칠에 걸쳐 나눠 검증한다.
- 참고(11-30 밤): 운영자 화면의 오류는 '사용권한이 없습니다'(IP 일시 차단) 화면이었다. 링크 형식(https://link.coupang.com/a/…, 새 창·rel="noopener sponsored nofollow")에는 문제가 없었다.
