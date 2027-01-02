# 응봉역·응봉교를 브이월드 자리로 (2027-01-02)

- `place.mjs` 옛 모델 좌표 → 새 자리 식. 역 전체 약 11m 북동쪽, 0.5° 돌림, 역 앞 주차장·찻길 폭을 실제대로(최대 4m). 배율 1.585는 스크린도어·열차 길이와 묶여 있어 그대로
- `build.mjs` 옛 GLB의 꼭짓점을 그 식으로 옮긴다. 옛 GLB는 `git show 37f17d0:models/place_응봉역.glb > 옛.glb`. 이미 옮긴 GLB에 다시 돌리지 않는다
- `apply_map.mjs` 역 자리·평지 구역·선로 이음새·응봉교 마디와 상판 높이·역 선로 자리표(railway.js)·역 앞 차 길. 다시 돌려도 된다

```
NODE_DIR=node_modules가 있는 폴더; cp build.mjs $NODE_DIR/_b.mjs; (cd $NODE_DIR && PLACE=$OLDPWD/place.mjs node _b.mjs 옛.glb 새.glb)   # → models/place_응봉역.glb
node tools/make_eungbong_station/apply_map.mjs 버전 v1
tools/make_eungbong/run.sh /tmp/out 버전 signs e3      # 역 둘레 땅·진입로(평지 구역이 바뀌면 layout.py의 STN도 같이)
```
- 독서당로를 바꿀 때: `tools/make_eungbong4` build(land shops)·pack·apply_map → `tools/make_eungbong`의 `dokseo.json`·`natural.json` 다시 뽑기 → run.sh
