# 신평화패션타운 블록

장충단로 – 청계천로 – 마장로1길 – 마장로 안쪽: 신평화패션타운, Yogo, 남평화상가, 벽화 건물, Sh수협은행, 맥스타일, 신한빌딩, 제일평화시장, 광희패션몰, 벨포스트, 광장·주차장.

## 순서
```
NODE_DIR=<three·gltf-transform이 깔린 폴더> ./run.sh 출력폴더 버전 [signs]
NODE_MODULES=… python3 make_editor.py 출력폴더      # shinpyeong_sign_editor.html
```
- `signs`를 붙이면 `place_신평화블록간판.glb`도 새로 쓴다. **편집기로 로고를 넣어 올린 뒤에는 붙이지 말 것**(로고가 지워진다).
- `layout.py` 배치·도로 → `ground.py` 바닥 → `build.py`(`bldg.py`, `bldg2.py`, `btex.py`) 모델 → `pack_all.sh` 압축 → `apply_map.py` 게임에 넣기(여러 번 돌려도 된다).

## 좌표
- 스카이뷰(폭 2419px) → raw: x = -2181.9 + px×.275, z = -2683.5 + py×.24. 게임 world = raw×.15.
- 청계천로는 카카오, DDP의 마장로는 네이버 위성 기준이라 사이가 좁다 → 남북만 약 12% 줄였다.
- 바닥은 단 없이 원래 지형(`natural.json`, 이 블록이 없는 게임에서 잰 값)을 따른다.

## 게임에 넣은 것
- 장소 3700~3706. 옛 544(`place_남평화상가.glb`)는 줄만 뺐고 파일은 남겼다.
- 도로: `map_data.js`의 `// [신평화]` 줄. 청계천로 남쪽을 N1에서, DDP가 놓은 마장로 북쪽 차로를 M2에서 둘로 나눴다.
- `tools/make_cheonggye/roads.py`나 `tools/make_ddp/apply_map.py`를 다시 돌리면 나눈 토막이 겹친다 → 이어서 `python3 apply_map.py 버전`도 돌릴 것.

## 추정한 것
건물 높이, 뒷면·옥상, 벽화 그림(직접 그린 것). 간판은 글자만 있고 상표 도안·광고 사진은 없다.
