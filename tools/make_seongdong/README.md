# 성동고등학교 일대 (성동고·신당초·중구보훈회관·퇴계로 상가·신당동 주택가)

- `houses.txt` 스카이뷰 지붕을 옮긴 집 약 360채(자리·지붕색·층수·`#이름`). 층수·색을 바꾸거나 집을 더할 때 여기만 고친다
- `px.py` 스카이뷰 px → raw, 골목 방향으로 돌린 좌표(FS 학교, FC·FA·FN·FE·FF·FG·FW 골목)
- `layout.py` 길·블록·집 다각형(길에 걸치거나 겹친 곳은 자동으로 깎는다), `natural.json` = 만들기 전 지형
- `ground.py` 학교 단 높이(TI 정문, TM 본관, TF 운동장, TN 농구장, TS 신당초)와 골목 바닥
- `yard.py` 담·운동장·나무·전봇대, `schools.py` 학교·보훈회관, `houses.py` 주택과 특색 상가(SP), `btex.py` 무늬·간판
- `glbs.sh` 사용자가 만든 신당역하나은행 GLB를 지붕 크기에 맞춰 `place_신영빌딩하나은행.glb`로

```
export NODE_DIR=node_modules가 있는 폴더
./glbs.sh; ./run.sh /tmp/out 20270214a signs   # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out   # seongdong_sign_editor.html
```
장소 519·520·3740~3747, 도로 꼬리표 `// [성동고]`. 하이베르의 퇴계로88가길 동쪽 세 토막과 세로길·옆길 북쪽 끝도 여기서 다시 만든다.
