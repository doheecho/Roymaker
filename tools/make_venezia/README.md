# 베네치아메가몰·황학동 롯데캐슬 베네치아 (상가, 101~106동, 부지, 둘레 길)
```
export NODE_DIR=node_modules가 있는 폴더      # gltf-transform·meshoptimizer·three·esbuild
./run.sh /tmp/out 20270305a signs             # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다(덮어쓰면 로고가 사라진다)
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out      # venezia_sign_editor.html
```
- `px.py` 스카이뷰 px → raw, `layout.py` 길·부지·상가·동 윤곽, `ground.py` 바닥 높이(뒤쪽 계산은 make_sdhd 것), `btex.py` 무늬·간판, `kit.py` 면·GLB 쓰기, `build.py` 땅 → `mall.py` 상가 → `towers.py` 동, `apply_map.py` 게임에 넣기(여러 번 돌려도 된다)
- 높이(raw, 1m = 1.56): 상가 1층 -40.5, 뒤쪽 아랫길 -40.9, 윗길·데크 -33(실제 약 5m 위). 상가 높이 22m, 동 꼭대기 101m(눈대중)
- 길(`map_data.js`의 `// [베네치아]`): 마장로9길, 롯데캐슬 윗길, 난계로21길, 난계로23길, 청계천로 오른쪽 길. 난계로(황학교 남쪽~황학사거리)와 청계천로 남쪽 마지막 토막은 모양은 그대로 두고 만나는 자리에서 나눴다. `make_cheonggyecheon/roads.py`를 다시 돌리면 청계천로 토막이 겹치므로 이어서 여기 `apply_map.py`도 돌린다
- 상가 뒤 아랫길은 모델 안 길이라 걷기만 된다. 길 토막은 14 raw보다 길게 둔다(짧으면 교차로로 묶인다)
- 장소 3800(땅)·3801(상가)·3802(동)·3803(간판)
