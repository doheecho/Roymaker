# 섬진강민물장어 GLB 만들기 (id 377, 평창문화로 108)

사진과 같게 만드는 것이 목표라 가볍게 줄이지 않는다(저장소 주인 요청).

1. `letters.py` — 간판 글자. 네온이 켜진 정면 사진을 m 좌표로 펴서 글자마다 네온관 가운데 선을 땄다 → `letters.json`(채널 글자 몸통·네온관, 띠 간판·부동산 입체 글자). 계단탑 손글씨는 `hand.json`. 고칠 때만 다시 돌린다(shapely·fonttools).
2. `art.js` — 크롬 캔버스로 그리는 그림: 간판 그림 2048, 앞벽 전용 그림 2048(돌판 줄눈·빗물 자국, 1m = 208px), 창 커튼, 물빛 시트 유리, 대리석 판, 재질 타일.
3. `build.mjs` — 모양. `NODE_MODULES=…/node_modules node tools/make_seomjingang/build.mjs`
   단위 m, X = 가게를 볼 때 오른쪽, Z = 길 쪽, 원점 = 앞벽 가운데. 창·문·기둥 자리는 로드뷰를 편 정면도(1px = 1cm)에서 쟀다.
4. 자리·땅은 `layout.mjs`, 지도 줄은 `apply_map.mjs`. 모델만 바꿨으면 `map_data.js` 377번 줄의 `ver`만 올린다.

- `optimize_glb.py`의 `TEXTURE_SIZE_OVERRIDE`에 2048로 적혀 있다(지우면 글자·벽 그림이 흐려진다).
- 가게 안이 실제로 비어 있어서 `neighborhood3d.js`의 `FENCE_COLLIDERS` 바로 아래에 창 안쪽 선을 그어 통과를 막는다. 화단 관목은 높이 0.8m보다 낮추지 않는다(밟고 올라선다).
- 카페 가림판 `Couple.net`의 캐릭터 그림은 저작물이라 하트로 바꿨다.
