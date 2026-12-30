# 센트라스 동쪽(111~126동) 만들기

좌표는 게임 raw(1m = 1.56), E = 카카오 스카이뷰 화면 좌표(px.py, 1E = 0.25m). 공통 코드는 `make_tenshill`, `make_tenshill2`, `make_centras`를 잘라 쓴다.

```
export NODE_DIR=node_modules가-있는-폴더 NODE_MODULES=$NODE_DIR/node_modules CE_WORK=작업폴더   # CE_WORK/mo·so = 맞춘 GLB
./glbs.sh 받은GLB폴더 작업폴더                 # 111~126동: 풀기 → morph.py로 스카이뷰 자리에 맞추기 → 압축(models/)
python3 morph_s.py 풀어놓은폴더 작업폴더/so     # 남쪽 GLB 3개(129·130동, 153타워, 베스티안). 풀기는 bake.mjs(뺄 노드는 아래)
python3 layout.py ; python3 ground.py ; python3 btex.py 간판.jpg      # 배치·땅 높이·간판 그림 확인
python3 build.py 출력폴더                     # danji shops signs samsung dosun kkot .glb + shop_slots.json
SO=작업폴더/so ./pack_all.sh 출력폴더 [signs]   # models/에 넣기. 로고를 넣은 뒤에는 signs를 붙이지 않는다
python3 apply_map.py                          # centras_east_ground_data.js, map_data.js, glb_walks.js
python3 make_editor.py 출력폴더               # centras_east_sign_editor.html
```
그다음 `hanjin_ground.js`·`neighborhood3d.js`·`index.html`의 `?v=`를 올린다.

- `layout.py` 자리·남쪽 길 마디, `ground.py` 높이(BASE0·BASES)·산책로·계단·주차장 길, `mall.py` 왕십리로길 E~H동 상가, `civic.py` 삼성교회·도선고·꽃재교회
- `foot.json`·`ramps.json`은 맞춘 GLB에서 뽑은 평면(지우면 CE_WORK에서 다시 만든다)
- 남쪽 GLB를 풀 때 뺀 노드: 129 `^(Land_|West_|NC_Planter|SubwayElev|Sign_Sang|Sign_REC|Ramp_Zebra)`, 153 `^(Land_|North_Boulders|Ramp_Zebra)`, 베스티안 `^(Land_|South_Sidewalk|East_Slope|West_Slope|Mid_Slope|East_StepRet|Ramp_Zebra)`. 원본은 b051b42의 models/에 있다
