# 동부간선도로·중랑천을 브이월드 자리로 (2027-01-02)

`make_riverside`의 중랑천 좌표식(`src/kgeo.py`)에는 브이월드 보정(`VWORLD_SHIFT` −2, −23 raw)이 빠져 있어
성동교 북쪽 전체가 남쪽으로 약 15m 밀려 있었다. 성동교 남쪽은 네이버 그림으로 잰 자리라 옆으로 따로 어긋나 있었다.

- `offsets.json` 본선을 따라 잰 옆 어긋남(raw). `W` 강 쪽 차로, `E` 안쪽 차로, `W+` 두 번째로 잰 덧보정.
- `field.py` 자리 옮김 값. 본선 = 통째 이동 + 옆 보정, 램프·다리·나란한 길은 도시 쪽 마디를 고정하고 사이를 고르게 나눈다.
- `apply.py` `map_data.js`(도로·정류장), `river_data.js`(`jn:1`, 우이천·당현천 어귀), `riverside_data.js`,
  `make_riverside`의 `out_*_j.json`·`placed_j.json`을 함께 옮긴다.

**`apply.py`는 이미 적용했다. 다시 돌리면 두 번 밀린다.**
`make_riverside/apply.py j`는 그대로 돌려도 된다. `build_j.py`를 다시 돌리면 옛 자리로 돌아간다.

확인: 주인 Chrome 맵 에디터의 브이월드 배경에 겹쳐 본선을 펴 놓고 봄(두 차로 모두 1~2m 안).
창동교~상계교는 영상이 지하차도 공사 중이라 옆 어긋남을 재지 못하고 통째 이동만 했다.
