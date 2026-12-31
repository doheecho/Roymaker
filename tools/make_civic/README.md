# 성동구청·성동광진교육지원청·구의회·청소년센터·성동경찰서 블록
`layout.py`(부지·건물 윤곽·길, 카카오 스카이뷰 px) → `ground.py`(바닥 구역·높이) → `build.py`+`bldg.py`(건물)+`yard.py`(담·놀이터·나무) → `pack_all.sh` → `apply_map.py`(맵·땅 자료, 다시 돌려도 됨)

    python3 build.py 출력폴더 && NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 [signs] && python3 apply_map.py [버전]
    NODE_MODULES=… python3 make_editor.py 출력폴더      # 간판·로고 편집기(civic_sign_editor.html)
- `signs`는 간판 GLB까지 덮어쓴다. 로고를 넣은 뒤에는 붙이지 않는다
- 왕십리역 북쪽 광장은 `make_sambu`(place_서울숲삼부단지.glb)가 그린다. 여기서는 그 경계까지만
- 이름표 382·2801·3032~3034는 자리만 있고 모델은 3030(블록)·3031(간판)
- `NEAR`: 블록 밖에서 빠져 있던 길. 기존 길 가운데에 닿으면 그 길을 나눈다
