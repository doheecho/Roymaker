# 응봉동 대림1차·광희중·응봉초 일대

- `px.py` 카카오 스카이뷰 px → raw, `natural.json` = 만들기 전 지형(적용 뒤 다시 뽑지 않는다), `houses.txt` 지붕을 옮긴 집 49채
- `layout.py` 길·블록·건물 윤곽(독서당로 동쪽 절반·62길·고산자로 옆길을 실제 자리로 옮김), `ground.py` 마당 높이(TPA 단지·TPB 학교, 점 추가로 조절)
- `daelim.py` 대림1차 10개 동, `shops.py` 아이온 건물·주민센터·노선상가·파리바게뜨 건물, `schools.py` 광희중·응봉초, `houses.py` 주택, `yard.py` 담·정문·주차·나무·응봉역 앞 진입로, `btex.py` 무늬·간판

```
export NODE_DIR=node_modules가 있는 폴더
./run.sh /tmp/out 버전 signs e2   # 간판에 로고를 넣은 뒤에는 signs를 ""로. 모델을 바꾸면 모델판(e1)을 올린다
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out   # eungbong_sign_editor.html
```
장소 6100~6130, 공원 6140, 도로 꼬리표 `// [응봉동]`.
- 독서당로는 `tools/make_eungbong4`(응봉네단지)가 놓은 자리·높이를 그대로 쓴다(`dokseo.json`). 그 길이 바뀌면 `dokseo.json`과 `natural.json`을 다시 뽑고 run.sh를 돌린다
- 좌표: 브이월드 영상에 직접 겹쳐 확인(2027-01-02, 특징점 5화면 417개, 차이 1m 안). 건물은 벽 밑동, 길은 찻길 가운데를 브이월드에서 짚음
- 학교 동쪽 끝은 응봉역 GLB의 나무띠를 덮는다(`layout.py`의 EXT). 응봉역 자리는 `tools/make_eungbong_station`이 정하고, 바꾸면 STN·EXT도 같이 고친다
