# 대현산배수지공원과 모노레일
- `px.py` 카카오맵 좌표 → raw, `zone.json` 공원이 차지하는 자리(신당현대 `layout.py`도 읽어 비워 둔다), `layout.py` 부지·모노레일 노선·GLB 기준점, `ground.py` 길·광장·코트·계단 높이, `btex.py` 무늬·글자, `build.py` 공원 GLB 둘(북·남), `mono.py` 궤도·승강장·차량 GLB와 `monorail_data.js`
- 순서: `python3 build.py 출력폴더` → `NODE_DIR=… ./pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js `// [대현산]` 줄, PARKS 6번, daehyun_ground_data.js) → 버전 문자열 올리기
- 신당현대(`make_sdhd`)의 땅 자료를 읽어 비탈을 잇는다. `make_sdhd/apply_map.py`를 다시 돌렸으면 이 폴더도 이어서 다시 돌린다
- 높이(raw, 우리집 = 0): 윗공원 20.0(잔디운동장·광장·둘레길) / 수도사업소 19.2 / 남쪽 공원 17.6 / 남서쪽 둘레길 가장 낮은 곳 11.2 / 금북초 북문길 끝 17.2 → 계단·경사로로 20.0
- 모노레일 차 바닥: 시점 -20.4 / 신당현대 -6.6 / 공원 20.05. 노선 167 raw(실제 약 106m)
- 산책로 선은 카카오 로드뷰 촬영 지점을 이은 것이고, 위성은 1레벨(1px = 0.21m)에서 읽었다
- 게임 쪽 코드: `monorail3d.js`(차량 움직임), `monorail.js`(탑승 창·안내판), `neighborhood3d.js`의 `start3DMonorailRide`(태우기·카메라·시계). 역 사이 시간은 `mono.py`의 `minutes`와 `monorail.js`의 `MONORAIL_MIN`을 같이 고친다
