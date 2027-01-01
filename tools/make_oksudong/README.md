# 옥수동 블록(옥수극동·극동그린·옥수삼성·한남하이츠·한남하이츠아파트·옥수하이츠·시범아파트·옥정중·옥정초·둘레 주택가)

독서당로·한림말길·한림말3길로 나뉜 네 블록. GLB 75개(아파트 50동은 동마다 하나, 집 6묶음, 큰 건물 9, 바닥 9장, 간판). 좌표는 로컬 m(x 동, z 남, y 위 = raw 높이 ÷ 1.56), 원점 raw (-1500, 2250), 1 m = raw 1.56.

```
python3 build.py O                                   # O = 나올 폴더. 땅 높이 풀이는 /tmp/oksu_H.pkl에 남긴다
NODE_DIR=… bash pack_all.sh O [signs]                # NODE_DIR = @gltf-transform·meshoptimizer가 든 node_modules의 위 폴더
python3 make_editor.py O                             # oksudong_sign_editor.html
python3 apply_map.py 버전 O                          # 땅 자료·길·장소·정류장·차 길·버전. 다시 돌려도 된다
```

- `layout.py` 평면(카카오 스카이뷰 2560 px 좌표 → raw: x = .5208·px − 2233.24, z = .5208·py + 1641.08. `tools/basemap.py`와 같은 식), 새로 놓은 큰길, 단지 길, 단(플랫폼) 높이
- `ground.py` 땅 높이, `textures.py` 무늬, `kit.py` GLB 쓰기, `towers.py` 아파트 동, `houses.py` 주택·가게, `landmarks.py` 학교·성당·주유소 등, `site.py` 바닥·옹벽·나무·차, `signs.py` 간판 95칸
- `natural.json`은 만들기 전 게임 지형이다. 다시 뽑지 않는다
- 간판에 로고를 넣은 뒤에는 `pack_all.sh`에 `signs`를 붙이지 않는다(로고가 지워진다)
- main과 부딪히면 게임 파일은 main 것을 받고 `apply_map.py`만 다시 돌린다
- 번호: 모델 5400~5474, 이름표 5490~5502, 땅 구역값 -39000대, 꼬리표 `// [옥수동]`
- 한남더힐(`tools/make_thehill`)과 남서쪽 끝 약 2,200㎡(raw x -1859~-1707, z 2586~2686)와 독서당로 남쪽 구간(z 2478~2847)이 겹친다. 둘을 함께 넣을 때 한쪽을 잘라야 한다
