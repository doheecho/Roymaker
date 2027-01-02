# 한남더힐·코트빌라·말레이시아대사관 블록

독서당로 서쪽 ~ 한남대로20길 북쪽. 한남더힐 101~132동, 더줌아트센터, 뒤 숲, 독서당로35·37·39길 집들(코트빌라 등), 대사관·서울독일학교·리플레이스 한남·독서당로 상가.

순서(O = 출력 폴더, NODE_DIR = `@gltf-transform`·`meshoptimizer`·`sharp`가 든 node_modules의 위 폴더)

```
python3 tower.py O; python3 near.py O; python3 build.py O
NODE_DIR=... ./pack_all.sh O [signs]     # signs를 붙이면 간판 GLB와 thehill_sign_editor.html도 새로 만든다(넣어 둔 로고가 지워진다)
python3 apply_map.py 20270334a           # map_data·hanjin_ground·town_lanes·버전. 다시 돌려도 된다
python3 check_paths.py                   # 산책길 높이 점검
```

- `layout.py` 평면(카카오 스카이뷰 2560×1600 px 좌표). raw = (-2662.6 + .5199·px, 2613.3 + .5199·py), 1 m = 1.56 raw
- `ground.py` 높이(raw, 우리집 = 0). `natural.json`은 공사 전 지형이라 다시 뽑지 않는다
- `mesh.py` 무늬, `bld.py` 벽·창·난간·지붕
- 번호: 5800 땅, 5801 숲, 5802 간판, 5803 더줌아트센터, 5804~5809 주변 건물, 5740+동번호(5841~5872) = 101~132동, 5810~5817 이름표, 공원 5820. 지형 구역값 -37000대
- 북쪽은 옥수동 블록(`tools/make_oksudong`)과 맞물린다: 독서당로39길은 그쪽, 그 남쪽 비탈과 윗길(37길)은 이쪽. 경계와 높이는 `gil39.json`(옥수동 `seam.py`가 만든다). **이쪽 `apply_map.py`를 먼저, 옥수동 것을 나중에** 돌린다. 윗길 서쪽 옹벽은 옥수동이 세운다
- 어림값: 층수·높이, 사진에 안 보이는 뒷면과 안뜰 쪽, 단지 안 조형물(실제 작품 대신 단순한 모양)
