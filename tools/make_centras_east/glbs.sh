#!/bin/bash
# glbs.sh 받은GLB폴더 작업폴더 [동…]: 풀기(bake) → 맞추기(morph) → 압축(models/)
S=$1; O=$2; shift 2; H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:?node_modules가 있는 폴더}; mkdir -p $O/bk $O/mo
cp $H/bake.mjs $ND/_bake.mjs; cp $H/../make_byeoksan/pack.mjs $ND/_p.mjs
for k in ${@:-111 112 113 114 115 116 117 118 119 120 121 122 123 124 125 126}; do [ $O/bk/$k.glb -nt "$S/센트라스$k.glb" ] || (cd $ND && node _bake.mjs "$S/센트라스$k.glb" $O/bk/$k.glb "$(python3 -c "import re;s=open('$H/morph.py').read();print(re.search(r\"r'(\^\(MC_.*?)' for k\",s)[1] + ('|^MD_B1F' if '$k'=='123' else '') if '$k' in ('123','124','125','126') else '')")" | grep 노드); done
(cd $H && python3 morph.py $O/bk $O/mo "$@") && [ -n "$NOPACK" ] || for k in ${@:-111 112 113 114 115 116 117 118 119 120 121 122 123 124 125 126}; do (cd $ND && node _p.mjs $O/mo/$k.glb "$H/../../models/place_센트라스$k.glb"); done
rm -f $ND/_bake.mjs $ND/_p.mjs
