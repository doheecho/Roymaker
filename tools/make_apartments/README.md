# 간이 아파트 모델 만들기

위성사진(지형 GLB 우리집 조각)에서 따낸 동 배치로 단순한 아파트 GLB를 만든다. 거리뷰를 못 보고 만든 거라
외벽 색·창 무늬·층수는 어림값이다. 실제 모델(Blender 등)이 생기면 `map_data.js`의 `model`만 바꾸면 된다.

```
cd tools/make_apartments
python3 tex.py                 # facade.png·base.png·roof.png (외벽·저층부·옥상 무늬)
python3 spec.py                # spec.json (동마다 가운데·방향·모양·층수 — 여기서 고친다)
npm i @gltf-transform/core earcut   # 처음 한 번(이 폴더나 상위에)
node build_apts.mjs . ../../models   # models/place_<이름>_NN.glb
```

- 모델 단위는 raw 미터, 원점 = 동 가운데 바닥, 긴 축 = +x. 배치 방향은 `map_data.js`의 `rotationDeg`(= -spec의 ang).
- 한 층 4.2 raw — 옆 단지 모델(극동미라주·풍림아이원, scaleRatio 1.2~1.3)과 키를 맞춘 값.
- 바닥 아래로 8 raw 기단을 내려 경사지에서 떠 보이지 않게 했다.
- `map_data.js`의 PLACES 줄은 spec.json을 보고 손으로(또는 짧은 스크립트로) 넣는다. 단지마다 한 동만 이름표, 나머지는 `noLabel: true`.
