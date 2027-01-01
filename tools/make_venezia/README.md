# 베네치아메가몰·황학동 롯데캐슬 베네치아 (상가, 101~106동, 부지, 둘레 길)
```
export NODE_DIR=node_modules가 있는 폴더      # gltf-transform·meshoptimizer·three·esbuild·sharp
./run.sh /tmp/out 20270314a signs             # 편집기에서 로고를 넣은 뒤에는 signs를 빼고 돌린다(덮어쓰면 로고가 사라진다)
NODE_MODULES=$NODE_DIR/node_modules python3 make_editor.py /tmp/out      # venezia_sign_editor.html
```
- `px.py` 스카이뷰 px → raw, `layout.py` 길·부지·상가·동 윤곽, `ground.py` 바닥 높이(뒤쪽 계산은 make_sdhd 것), `natural.json` 만들기 전 지형(지우지 않는다)
- `art.py` 돌·유리·창 무늬(1024px), `signart.py` 간판 그림(글꼴 `fonts/`, 모두 OFL — 쓰는 글자만 남긴 것), `kit.py` 창·루버·난간·입체 글자·나무·GLB 쓰기
- `build.py` 땅·데크 → `mall.py` 북쪽 외벽·원통 → `mall_gate.py` 정문 → `mall_south.py` 남쪽·난계로 쪽·문루·옥상·간판 자리 → `towers.py` 동
- 높이(아랫길 바닥 0, 실제 m. 거리뷰 카메라를 되짚어 잰 값): 윗길·데크 10.0, 가운데층 4.9, 상가 처마 약 29, 모서리 원판 33.5~35.1, 정문 꼭대기 38, 문루 꼭대기 28.4, 동 남쪽 날개 밑 22.7, 동 꼭대기 108~114. raw = −40.9 + m × 1.56
- 길(`map_data.js`의 `// [베네치아]`): 마장로9길, 롯데캐슬 윗길, 난계로21길, 난계로23길, 청계천로 오른쪽 길. 난계로(황학교 남쪽~황학사거리)와 청계천로 남쪽 마지막 토막은 만나는 자리에서 나눴다. `make_cheonggyecheon/roads.py`를 다시 돌리면 청계천로 토막이 겹치므로 이어서 `apply_map.py`도 돌린다
- 상가 뒤 아랫길은 모델 안 길이라 걷기만 된다. 길 토막은 14 raw보다 길게 둔다(짧으면 교차로로 묶인다)
- 장소 3800(땅)·3801(상가)·3802·3804·3806~3809(101~106동, GLB 하나씩)·3803(간판). 상표 도안(VA·독수리·방패·은행 등)은 그리지 않고 편집기의 `로고 자리`로 비워 두었다
