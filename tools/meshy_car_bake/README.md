# Meshy 차 모델 → 게임용(버스 수준) 변환

Meshy에서 뽑은 차 GLB(수백만 삼각형, 4K 텍스처)를 시내버스와 같은 수준(삼각형 약 1.2만 개, 텍스처 1024 WebP)으로
줄이는 순서. 2026-12-13 `car_k3.glb`를 이걸로 만들었다.

**왜 그냥 simplify하면 안 되나:** Meshy 모델은 텍스처가 아주 잘게 조각나 있어서(UV 솔기가 수십만 개), 텍스처를 지키며 줄이면
형상이 구겨지고 텍스처를 무시하고 줄이면 무늬가 뭉개진다. 그래서 **형상만 줄인 뒤 새 UV를 펴고 원본에서 색을 다시 굽는다.**

```
pip install pymeshlab xatlas scipy trimesh embreex pygltflib pillow numpy   # 리눅스면 apt install libopengl0도
python extract.py 원본.glb          # raw.npz + tex_base/mr/normal
python geo.py 12000                 # 형상만 1.2만 삼각형으로 → geo_12000.npz
python bake.py 12000                # 새 UV(xatlas) + 원본에 광선을 쏴서 색·금속/거칠기 굽기
python build2.py baked_12000.npz out.glb 12000   # 앞=+Z·길이 4.64m·바닥 y=0, 도색 마스크(알파) 포함
npx @gltf-transform/cli optimize out.glb final.glb --texture-compress webp --join false --simplify false \
  --palette false --flatten false --instance false --compress meshopt
```

* `build2.py` 뒤 인자: `[길이m] [원본 앞방향 -x|+x] [이름]` — 예) `python build2.py baked_12000.npz out.glb 12000 4.83 -x Car_santafe`. 차마다 길이·앞방향을 확인한다.
* **도색 마스크:** 밑색 텍스처 알파 = 차 색을 칠할 곳(흰 차체). 게임(`applyCarSurfaceShader`)은 재질 이름에 `PaintMask`가 있으면
  이 알파만큼만 차 색을 입힌다. 알파를 0으로 두면 WebP가 그 픽셀 색을 버려서 유리·바퀴가 깨지므로 최소값을 8로 둔다.
