# 잠실 롯데월드타워·롯데월드몰·월드파크·송파나루지하차도 (2027-01-02)

| 파일 | 하는 일 |
|---|---|
| layout.py | 자리. 로컬 m(x 동, z 남, 원점 = 타워 한가운데 37.51254, 127.102655), raw = 로컬 × 1.56 + (OX, OZ), 로컬 y 0 = raw −45 |
| kit.py · mtex.py | 모양 만들기 도구, 무늬 |
| tower.py | 롯데월드타워(555m). 높이마다의 폭은 로드뷰에서 잰 값 `PROF` |
| avenuel.py · mall.py | 에비뉴엘동 / 쇼핑몰동(북쪽 긴 건물·콘서트홀·시네마동·연결다리) |
| park.py | 광장·월드파크·승하차장·지하차도·버스 내리막·시네마동 옆 주차장 내리막, 나무 |
| apply_map.py | 땅 높이 `lottetower_ground_data.js`, 도로(`// [잠실]` 줄), 장소 5250~5264, 공원 5270, 차 길(`town: "lottetower"`). 다시 돌려도 된다 |
| run.sh | 전부: `NODE_DIR=node_modules가 있는 폴더 ./run.sh 버전` (NODE_DIR에 @gltf-transform, meshoptimizer, @fontsource/montserrat. 글꼴 자리는 `FONT_DIR`) |
| natural.json | 만들기 전 땅 높이(raw) |
| removed_roads.json | 걷어 낸 옛 도로 26줄(되돌릴 때 본다) |

- 자리는 브이월드 영상에 맞췄다. 건물 밑동·길 가운데선은 © OpenStreetMap contributors (ODbL) 윤곽을 영상에 겹쳐 확인하고 썼다. 공원 안 화단·길은 카카오 스카이뷰 px에서 땄다(`F`, `Z1`, `Z2`).
- **상표는 그리지 않았다.** 이름은 일반 글꼴 글자이고, 로고 자리는 비워 뒀다(`avenuel.SLOTS`, `mall.SLOTS`에 자리와 크기가 있다).
- 지하차도: 길바닥은 게임 도로(`deckA`/`deckB`), 벽·천장·난간은 GLB. 부지 안 땅은 GLB 밑으로 내려 두었으니 지하차도 깊이(`UD`)를 바꾸면 apply_map.py도 다시 돌린다.
- 타워는 N서울타워처럼 1500(raw) 안이면 멀리서도 보인다(`LOTTETOWER_PLACE_ID`).
- 아직 없는 것: 석촌호수, 롯데백화점 잠실점, 롯데월드, 잠실역 지하, 부지 남쪽(잠실로 건너) 호숫가.
- 나무 규칙은 만들 때부터 지켰다(20면 덩어리, 소나무 원뿔 3단, 약 8~9m 간격). `simple_trees.mjs`로 바뀔 것이 없다.
