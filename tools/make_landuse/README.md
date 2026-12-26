# 위성사진 토지이용 마스크 (landuse_core)

`models/GameMap_ngii.glb`의 위성사진 코어 타일(NGII_TERRAIN_CORE, 4096² webp)을 읽어
저층 주택가·숲을 대략 나눈 마스크를 만든다. 게임의 `city_fill.js`가 이 마스크를 보고
캐릭터 둘레 칸(300 raw)마다 빌라·근생 상가·숲 나무·전봇대·주차 차를 그때그때 채운다.

결과물
- `img/landuse_core.png` (1024², 칸 하나 = 위성 4px ≈ raw 7.6): 120 = 저층 주택가, 240 = 숲, 0 = 그 밖
- `img/landuse_core.json`: `{ cell, size, cu, cv }` — raw(x, z) → 위성 픽셀 변환 계수
  (u = cu[0]·x + cu[1]·z + cu[2], v = cv[0]·x + cv[1]·z + cv[2])

분류 기준(24px 창 기준 비율)
- 저층: 어두운 픽셀(그림자·큰 건물) < 0.12, 넓은 창(72px) 어두움 < 0.11, 초록 < 0.22,
  잔무늬(밝기 − 3px 흐림) > 2.6, 평균 밝기 > 58 → 열고 닫기로 정리
- 숲: 초록 ≥ 0.5 이고 잔무늬 > 0.5

```
# @gltf-transform/core, @gltf-transform/extensions, meshoptimizer가 깔린 폴더에서
node extract.mjs <저장소>/models/GameMap_ngii.glb <작업폴더>   # core.webp, core_fit.json
python3 classify.py <작업폴더> <저장소>/img                    # numpy, pillow, scipy 필요
```

## 넓힌 마스크 (landuse_seoul, 2026-12-27)
`landuse_core`는 동네 가운데(±3900 raw)만 덮어서 용산·이촌·서빙고·종로에 그린 주택가 구역이 비어 있었다.
`classify_wide.py`가 네이버 위성(`img/editor_naver` sat_wide)에서 가운데 마스크를 정답으로 배워 바깥까지 분류하고,
가운데는 `landuse_core`를 그대로 붙여 `img/landuse_seoul.png/json`(1700×1479칸)을 만든다. 게임과 맵 에디터는 이 파일을 쓴다.
