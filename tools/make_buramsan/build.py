# 불암산 힐링타운 — python3 build.py 출력폴더 → park·gal·bf·cafe·heal·kids·pic·gong .glb (부품은 장충단공원 build.py 것을 같이 쓴다)
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE0, '../make_xi'))
exec(open(os.path.join(HERE0, '../make_jangchung/build.py'), encoding='utf8').read().split("import sys, os\n", 1)[1])
