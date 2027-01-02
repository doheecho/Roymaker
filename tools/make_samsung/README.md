# 금호삼성래미안 일대 (래미안 11개 동·단지 땅·금호로 상가·독서당로51길 주택가·하나아파트)

> **주의(2027-01-02):** 이 폴더의 좌표는 옛 자리다. 게임 안 단지는 기준 지도(브이월드) 자리로 옮겼으니, 다시 돌리기 전에 [`tools/warp_geumho/README.md`](../warp_geumho/README.md)를 읽는다.

- 동 11개는 사용자가 만든 GLB `models/place_금호신당래미안NNN.glb` 그대로(최적화만). 자리·방향은 `towers.py`(AX 스카이뷰 지붕 축, ROT 102·302동만 90도), 밑면은 `dong_foot.json`
- `houses.txt` 스카이뷰 지붕을 옮긴 집 67채, `px.py` 스카이뷰 px → raw, `layout.py` 길·블록(금호로·독서당로는 실제 자리로 옮김), `natural.json` = 만들기 전 지형
- `ground.py` 단지 마당 높이(TP 점)와 골목 바닥, `yard.py` 방음벽·옹벽·정문·남문·놀이터·나무, `houses.py` 상가(SP)·주택·하나아파트, `btex.py` 무늬·간판
- `strip.mjs` 다른 GLB에서 네모 구역 삼각형만 떼어 내는 도구(벽산단지·벽산상가간판에서 옛 하나아파트를 뺄 때 씀)
- `stops.json` 옮긴 정류장의 옛 자리 → 새 자리

```
export NODE_DIR=node_modules가 있는 폴더
./run.sh /tmp/out 20270304a signs   # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out   # samsung_sign_editor.html
```
장소 3760~3775, 도로 꼬리표 `// [래미안]`.
