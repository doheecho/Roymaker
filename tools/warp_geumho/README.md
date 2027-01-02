# 벽산~금호사거리를 기준 지도 자리로 옮긴 기록 (2027-01-02에 한 번 적용함)

`make_byeoksan`의 좌표식이 남북으로 1.08배 늘어나 있어 남쪽으로 갈수록 밀렸고(금호사거리에서 약 60m),
래미안금호하이리버·금호삼성래미안·힐스테이트·서울숲푸르지오가 그 도로에 맞춰 놓이며 함께 밀렸다.
이것을 브이월드 영상지도(= `tools/basemap.py`) 자리로 한꺼번에 옮겼다. 동·건물은 모양 그대로 자리만, 땅·상가·도로는 부드럽게 옮겼다.

- `field.py`·`field.json`: 예전 raw → 새 raw 이동장. `W`(옮기기) `Wi`(거꾸로) `W1`(점 하나). 바깥(`ZL` 밖)은 0이다.
- `rigid.json`·`nudge.json`: 모양을 지킨 건물과, 좁아지며 겹쳐서 조금 더 민 양. `places.json`: 옮긴 장소 번호 → 새 x, z.
- `ground.py`(땅 자료) `models.py`+`glb.mjs`(GLB) `mapdata.py`(map_data.js) `editors.py`(간판 편집기) `shift.py`(기본 지형 → `geumho_shift_ground_data.js`).

**이미 적용했다. 다시 돌리면 두 번 옮겨진다.**

## 옛 도구를 다시 돌릴 때

`make_sforest`는 2027-01-02에 브이월드 자리로 다시 만들었으니 그대로 돌려도 된다.

`make_byeoksan`·`make_hiriver`·`make_samsung`의 `px.py`·`layout.py`·`natural.json`·`shop_slots.json`은 옛 자리 그대로다.
그 폴더의 `build.py`·`apply_map.py`·`pack_all.sh`를 그냥 돌리면 단지가 옛 자리로 돌아간다. 다시 만들어야 하면:

1. 동 하나만 바꿀 때는 그 동 GLB만 갈아 끼운다(자리는 map_data.js가 정하므로 영향 없음).
2. 땅·상가·간판 GLB를 다시 뽑을 때는 뽑은 파일에 `glb.mjs`를 한 번 돌려 옮기고, `places.json`의 x, z를 쓴다. `apply_map.py`는 돌리지 않는다.
3. 크게 고칠 때는 `tools/basemap.py`로 좌표식을 새로 잡는 편이 낫다.

`make_hillstate`는 새 자리로 고쳐 두었으니 그대로 쓰면 된다.

## 남은 차이
금호로 삼거리는 raw (30, 1655)로 옮겨 실제 자리에 맞췄다(`make_sforest/junction.py`, 굴다리·뚝섬로 고가 서쪽 끝 포함). 그 밖은 대체로 5m 안, 몇 곳은 10m 안쪽이다. 독서당로 57길 네거리 동쪽은 `make_eungbong4`가 실제 자리로 다시 놓았다.
