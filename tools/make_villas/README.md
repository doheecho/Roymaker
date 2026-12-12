# 한국 필로티 빌라 12종 GLB

"한국 필로티 빌라 초경량 3D 모델러" HTML의 빌라(지붕 형태 3 × 외벽 4)를 게임용으로 가볍게 다시 만든 것.
결과물은 `models/villas_kr.glb` 한 파일(재질·텍스처 1장 공유).

- `villa_<형태>_<외벽>`: 가까이서 보는 정밀 모델(삼각형 1.6~2.1천 개)
- `villa_lod_<형태>_<외벽>`: 멀리서 보는 간략 모델(삼각형 약 110개). 아틀라스 4번째 줄의 층 단위 외벽 타일(창 2개·난간·실외기·밤 창불)을 덩어리에 감아 정밀 모델과 비슷해 보이게 한다.

- 형태: 0 = 5층 테라스+박공, 1 = 5층 풀층+파고라, 2 = 4층 박공
- 외벽: 0 = 화이트 파벽돌, 1 = 그레이 화강석, 2 = 웜 베이지 벽돌, 3 = 크림·차콜 투톤

게임(bg_houses.js)은 도로 자동 배치의 5층 다세대 빌라 자리(type 6~8)와 위성사진 저층 주택가 자동 채우기(city_fill.js)의
빌라 자리를 이 12종 중 하나로 위치 해시에 따라 채운다. 칸 단위로는 간략 모델을 그리고, 캐릭터 둘레(VILLA_DETAIL_RANGE)의
빌라만 정밀 모델로 바꿔 그린다. 수동 `BG_HOUSES`에서는 typeIdx `100 + 형태×4 + 외벽`(100~111)으로 직접 고를 수 있다.
저장소의 GLB는 CI(glb-optimize)가 meshopt로 다시 압축한다.

```
python3 tex.py <작업폴더>                 # villa_atlas.jpg, villa_emissive.jpg
cp build_villas.mjs <작업폴더>/ && cd <작업폴더> && npm i @gltf-transform/core
node build_villas.mjs . <저장소>/models
```
