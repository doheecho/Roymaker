# 서울숲푸르지오 1·2차 + 달맞이근린공원 (동 31개·단지 땅 2개·단지 상가·공원·간판)

> **좌표(2027-01-02):** 모두 브이월드 지도 자리다(실제 1m = raw 1.56, 동·땅 GLB도 배율 1.56 그대로). 다시 돌려도 된다.

- `px.py` 좌표식(D·E1·N = 카카오 지도 px → raw, VA~VJ = 브이월드 화면에서 잰 점 → raw), `outline.py` 동 윤곽(브이월드 건물 선), `junction.py` 금호로 삼거리·굴다리·뚝섬로 고가 서쪽, `layout.py` 길·블록·동 자리(DONG)·공원 산책로, `natural.json` = 만들기 전 지형
- `ground.py` 단지 안 높이(1차 T1 상가 쪽에서 113동까지 약 20m 오름, 2차 동쪽 덱 PE·서쪽 덱 T2·공원 쪽 T3)와 옹벽·계단
- `tower.py` 동 GLB, `build.py` 단지 땅·상가·공원·간판 GLB(`shop_slots.json` = 간판 자리), `btex.py` 무늬와 간판 글자
- `shops.py` 상가 가게 앞모습(1차 상가동·금호로 상가 줄)을 로드뷰 차례대로 한 집씩, `stex.py` 유리 너머 가게 안 그림과 유리 글씨·포스터, `logos/` 저장소 주인이 준 로고(PRUGIO·CU·중앙해장)
- 정문 문주(`models/place_서울숲푸르지오1차정문.glb`·`2차정문.glb`)는 저장소 주인이 준 GLB. 자리는 `layout.py`의 G1P·G2P, 여기서 다시 만들지 않는다
- `apply_map.py` 땅 높이 자료와 도로·장소·공원·나무를 게임에 넣는다(다시 돌려도 된다)

```
export NODE_DIR=node_modules가 있는 폴더
python3 tower.py /tmp/out; python3 build.py /tmp/out
./pack_all.sh /tmp/out signs     # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
python3 apply_map.py 버전
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out   # sforest_sign_editor.html
```
장소 4450~4455·4401~4419·4431~4442, 공원 15·3805, 도로 꼬리표 `// [서숲푸]`.
층수·옹벽 높이·가게 순서는 지도·항공사진·장소 사진으로 어림한 값이 섞여 있다(113~116·111·112동 4층, 212동 12층은 그림자로 본 값).

가게 차례: 1차 북쪽은 로드뷰 그대로, 1차 남쪽 CU와 2차 GS25·살롱드봉·해양·학원 자리는 호수와 지도 핀으로 어림했다.

외벽·창·벽돌·가게 앞면 무늬는 `../make_real/fac.py`(로드뷰 사진대로 그림). 금호로(금호사거리 아래)·금호로3길·삼거리·굴다리·뚝섬로(고가~옥수역 쪽)도 이 폴더가 놓는다: 힐스테이트가 처음 놓은 옛 자리 길과 땅 구역을 `apply_map.py`가 지우고 새로 넣는다. 그래서 **힐스테이트 `apply_map.py`를 돌렸으면 이 폴더 `apply_map.py`를 꼭 다시** 돌린다.

`natural.json`은 힐스테이트를 넣은 뒤·서울숲푸르지오 자료를 뺀 게임 지형(raw 3 간격)이다. 동 바닥 높이는 이 지형의 그 자리 높이에 맞춰 어림했다.

이웃 맞춤: 금호로 동쪽 보도와 힐스테이트·인문아카데미·금호스포츠센터·펌프장 사이 띠(BL3)는 2차 단지 GLB에 보도블록으로 들어 있다. 그 세 건물은 `apply_map.py`의 `MOVE`로, 금호로 서쪽 주택가의 길에 걸리던 세 건물과 힐스테이트 간판은 `neighbors.mjs`로 한 번 밀었다(다시 돌리지 않는다).
