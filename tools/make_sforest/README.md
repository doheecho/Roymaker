# 서울숲푸르지오 1·2차 + 달맞이근린공원 (동 31개·단지 땅 2개·단지 상가·공원·간판)

> **주의(2027-01-02):** 이 폴더의 좌표는 옛 자리다. 게임 안 단지는 기준 지도(브이월드) 자리로 옮겼으니, 다시 돌리기 전에 [`tools/warp_geumho/README.md`](../warp_geumho/README.md)를 읽는다.

- `px.py` 카카오 지도 px → raw, `layout.py` 길·블록·동 자리(DONG)·공원 산책로, `natural.json` = 만들기 전 지형
- `ground.py` 단지 안 높이(1차 T1 상가 쪽에서 113동까지 약 20m 오름, 2차 동쪽 덱 PE·서쪽 덱 T2·공원 쪽 T3)와 옹벽·계단
- `tower.py` 동 GLB, `build.py` 단지 땅·상가·공원·간판 GLB(`shop_slots.json` = 간판 자리), `btex.py` 무늬와 간판 글자
- `shops.py` 상가 가게 앞모습(1차 상가동·금호로 상가 줄)을 로드뷰 차례대로 한 집씩, `stex.py` 유리 너머 가게 안 그림과 유리 글씨·포스터, `logos/` 저장소 주인이 준 로고(PRUGIO·CU·중앙해장)
- 정문 문주(`models/place_서울숲푸르지오1차정문.glb`·`2차정문.glb`)는 저장소 주인이 준 GLB. 자리는 `layout.py`의 G1P·G2P, 여기서 다시 만들지 않는다
- `apply_map.py` 땅 높이 자료와 도로·장소·공원·나무를 게임에 넣는다(다시 돌려도 된다)

```
export NODE_DIR=node_modules가 있는 폴더
python3 tower.py /tmp/out; python3 build.py /tmp/out
./pack_all.sh /tmp/out signs     # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
python3 apply_map.py 20270321b
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out   # sforest_sign_editor.html
```
장소 4450~4455·4401~4419·4431~4442, 공원 15·3805, 도로 꼬리표 `// [서숲푸]`.
층수·옹벽 높이·가게 순서는 지도·항공사진·장소 사진으로 어림한 값이 섞여 있다(113~116·111·112동 4층, 212동 12층은 그림자로 본 값).

가게 차례: 1차 북쪽은 로드뷰 그대로, 1차 남쪽 CU와 2차 GS25·살롱드봉·해양·학원 자리는 호수와 지도 핀으로 어림했다.

외벽·창·벽돌·가게 앞면 무늬는 `../make_real/fac.py`(로드뷰 사진대로 그림). 금호로·금호로3길·뚝섬로·입체교차는 힐스테이트 자료가 놓으므로 **힐스테이트 `apply_map.py`를 먼저, 이 폴더 `apply_map.py`를 나중에** 돌린다. `natural.json`은 힐스테이트를 넣은 뒤·서울숲푸르지오를 넣기 전의 게임 지형이다.
