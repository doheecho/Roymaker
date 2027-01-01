# 흥인지문(동대문) 정밀 모델

    NODE_DIR=노드폴더 ./run.sh 출력폴더 [모델버전]

- 비례·색·여장·현판은 공개 사진(위키미디어 공용 "Heunginjimun" 분류, 2013~2024)을 보고 맞췄다. 사진은 넣지 않았다
- 기와·공포·서까래·단청 부재는 `../make_seoulstation_front/sungnye.py`(숭례문)와 함께 쓴다. 바꾸면 둘 다 다시 만든다
- 자리는 `../make_jonghap/layout.py`의 `GT`(x -2028, z -2878, 9°). `make_jonghap/run.sh`를 다시 돌렸으면 이 `run.sh`도 이어서 돌린다
- 사용자 GLB(예전 것)는 `models/place_흥인지문.glb`에 그대로 있다
- 옹성 자리 `ONG`, 둘레 잔디·철책은 종합시장 블록(3720)에 들어 있다
