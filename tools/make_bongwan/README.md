# 삼성본관 일대 (세종대로 – 서소문로 – 세종대로7길 – 칠패로)

자료: 사용자가 준 카카오 로드뷰 7장(2026.09, 상공회의소·신한은행·부영 둘레)과 스카이뷰·범위 그림, 카카오맵 일반지도 건물 윤곽. 로드뷰가 없는 건물은 공개 사진과 지도만 보고 만들었다.

- `px.py` 지도 px → raw, `layout.py` 길·건물 바닥(그냥 돌리면 지도에 겹친 그림), `natural.json` 새 길까지 놓은 땅 높이, `ground.py` 바닥 구역·높이, `tex.py` 벽·바닥 무늬, `signs.py` 간판 그림, `build.py` 모델, `apply_map.py` map_data.js(`// [삼성본관]` 줄, 장소 3900~3911), `stops.json` 옮긴 정류장 자리
- 글자·나무 함수는 `../make_xi`의 signs.py·kit.py를 쓴다

```
python3 build.py 출력폴더
NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 signs     # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
python3 apply_map.py [버전]
NODE_MODULES=노드폴더/node_modules python3 make_editor.py 출력폴더   # bongwan_sign_editor.html
```
