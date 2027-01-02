# 국민대학교 정릉 캠퍼스 (2027-01-02)

| 파일 | 하는 일 |
|---|---|
| layout.py | 자리. 로컬 m(x 동, z 남, 원점 37.6112, 126.9964), raw = 로컬 × 1.56 + (OX, OZ), 높이 m = raw / 1.56. 건물 윤곽 `BD`, 캠퍼스 길과 길 높이 `ROADS`, 평평한 자리 `PADS`, 계단 `ST`, 정릉로 `JR`, 정릉로9길 `R9` |
| terrain.py | 부지 땅 높이 `FG`(1m 칸). 길·광장·계단은 정한 높이, 둘레는 원래 땅, 사이는 매끈하게 이음 |
| ktex.py · facade.py | 무늬 / 입체 창이 있는 외벽, 출입구, 옥상 |
| buildings.py | 건물(북악관·조형관·본부관·법학관·형설관·경상관·국제관·콘서트홀·경영관·체육관·공학관·산학협력관·성곡도서관·글로벌센터·예술관·미래관·종합복지관·과학관·생활관·영빈관·평생교육실기관) |
| campus.py | 땅·길·운동장·코트·계단·정문·육교·나무 |
| apply_map.py | 땅 자료 `kookmin_ground_data.js`, 도로, 장소 6700~6731, 채움 구역, 차 길(`town: "kookmin"`). 꼬리표 `// [국민대]`. 다시 돌려도 된다 |
| run.sh | 전부: `NODE_DIR=node_modules가 있는 폴더 ./run.sh 버전` (원본 GLB는 `$OUT`, 기본 /tmp/kookmin) |
| natural.json | 만들기 전 땅 높이(raw, 5 간격). 다시 뽑지 않는다 |

- 모양 도구는 `../make_lottetower/kit.py`·`mtex.py`·`pack.mjs`를 같이 쓴다. numpy·shapely·scipy·Pillow·mapbox_earcut·fonttools, Noto Sans CJK 글꼴이 필요하다.
- 자리: 건물 밑동·길 가운데선은 © OpenStreetMap contributors (ODbL), `tools/basemap.py`로 옮김. 미래관·종합복지관 지붕은 카카오 스카이뷰 캡처에서 땄다.
- 겉모습: 카카오 로드뷰(캠퍼스 안 2010년 12월, 정릉로 쪽 2026년 6월).
- 벽은 땅에서 나눠 만든다(`opens`의 w1, `gwalls`, `gcyl`). 땅속부터 한 장으로 올리면 게임이 걷기 벽으로 못 봐서 건물 안으로 들어가진다.
- 어림: 층수·높이, 뒷면, 로드뷰가 없는 건물(생활관·영빈관·평생교육실기관·글로벌센터 일부), 땅 높이.
- 만들지 않은 것: 학교 상징 도안과 용두리 조형물(작품이라 표지석만), 명원민속관, 건물 안.
- main과 충돌하면 게임 파일은 main 것을 받고 `python3 apply_map.py 새버전`만 다시 돌린다.
