# 래미안금호하이리버 · 금동어린이공원

> **주의(2027-01-02):** 이 폴더의 좌표는 옛 자리다. 게임 안 단지는 기준 지도(브이월드) 자리로 옮겼으니, 다시 돌리기 전에 [`tools/warp_geumho/README.md`](../warp_geumho/README.md)를 읽는다.

`px.py`(네이버 지도 px→raw) → `layout.py`(부지·도로·동 배치, 단 높이 TN/TM/TB/TP) → `ground.py`(구역과 바닥 높이) → `btex.py`(무늬) → `build.py`(단지·간판 GLB) → `pack_all.sh` → `apply_map.py`(map_data.js·hiriver_ground_data.js)

```
python3 build.py 출력폴더
PACK=pack.mjs bash pack_all.sh 출력폴더        # 간판까지 새로 만들 때만 뒤에 signs (사용자가 넣은 로고가 지워진다)
python3 apply_map.py                           # 다시 돌리면 예전 줄([하이리버])을 지우고 새로 넣는다
NODE_MODULES=… python3 make_editor.py 출력폴더 # 루트의 hiriver_sign_editor.html
```

- 배율: 단지 1.585, 동 1.4(+동마다 회전, place.json). 동·정문·후문 GLB는 사용자가 만든 것 그대로 쓴다.
- 동 1층 아래 구조물(103·104동 북쪽 등), 커뮤니티센터, 상가, 옹벽, 지하주차장 입구, 공원과 계단은 단지 GLB에 들어 있다.
- 장소 원점이 단 경계에 걸리면 모델이 가라앉으므로 apply_map이 원점 둘레 5raw의 내린 땅을 평평하게 한다.
- 고친 뒤에는 `?v=` 버전 문자열을 모두 함께 올린다.
