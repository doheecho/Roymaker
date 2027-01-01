# 평창동 블록(벽산평창힐스 · 크래스빌 · 형우럭스빌 · 종로써밋39 아레나 · 평창7교 · 서쪽 식당가)

로드뷰 사진 48장과 카카오 지도 윤곽으로 만든 모델 12개. 좌표는 로컬 m(x 동, z 남, y 위), 원점은 섬진강민물장어 앞벽 가운데(raw -7071.7, -9263, y 0 = raw 57.6), 1m = raw 1.56.

- `layout.py` 건물 윤곽·길·개울 위치(지도 px) → `ground.py` 땅 높이·옹벽·계단(`/tmp/pc_ground.json`, `/tmp/pc_hgrid.bin`)
- `hills.mjs` 벽산평창힐스 101~103동, `apts.mjs` 나머지 아파트·빌라, `shops.mjs` 식당가, `site.mjs` 바닥·개울·평창7교·담·입구·나무
- `lib.mjs` 모양 도구, `art.js` 간판 그림, `glyphs.py` 입체 글자 윤곽(→ `glyphs.json`)
- `natural.json`은 만들기 전 게임 지형이다. 다시 뽑지 않는다(이미 바뀐 땅이 섞인다)

```
export NODE_MODULES=…/node_modules      # three, playwright-core, @gltf-transform/*, sharp, @fontsource/{black-han-sans,nanum-pen-script,jua,do-hyeon}
python3 ground.py && node build.mjs ../../models [이름 일부…]
python3 apply_map.py 20270318b          # 땅 자료·길·장소·차 길. 다시 돌려도 된다(모델 ver와 버전도 함께 올라간다)
```

섬진강민물장어(377)는 `tools/make_seomjingang` 모델을 그대로 쓴다. 그 둘레 땅과 평창문화로는 이제 이 폴더가 맡는다.

어림한 곳: 동남빌라·그 아래 집·식당 뒤 빌라들, 모든 건물의 뒷면과 높이, 개울 바닥 높이. 더코너키친 3층 체육관 이름은 사진에서 읽히지 않아 뺐다.
