# 한국 필로티 빌라 12종 GLB

"한국 필로티 빌라 초경량 3D 모델러" HTML의 빌라(지붕 형태 3 × 외벽 4)를 게임용으로 가볍게 다시 만든 것.
결과물은 `models/villas_kr.glb` 한 파일(메시 `villa_<형태>_<외벽>`, 재질·텍스처 1장 공유).

- 형태: 0 = 5층 테라스+박공, 1 = 5층 풀층+파고라, 2 = 4층 박공
- 외벽: 0 = 화이트 파벽돌, 1 = 그레이 화강석, 2 = 웜 베이지 벽돌, 3 = 크림·차콜 투톤

게임(bg_houses.js)은 도로 자동 배치의 5층 다세대 빌라 자리(type 6~8)를 이 12종 중 하나로 위치 해시에 따라 채운다.
수동 `BG_HOUSES`에서는 typeIdx `9 + 형태×4 + 외벽`으로 직접 고를 수 있다.

```
python3 tex.py <작업폴더>                 # villa_atlas.jpg, villa_emissive.jpg
cp build_villas.mjs <작업폴더>/ && cd <작업폴더> && npm i @gltf-transform/core
node build_villas.mjs . <저장소>/models
```
