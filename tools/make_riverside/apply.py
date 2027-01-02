# 강변(중랑천·한강) 결과를 게임 자료에 넣는다: python3 apply.py j(중랑천) | h(한강)
# out_roads_*.json·out_bike_*.json·out_riv_*.json·out_park_*.json → map_data.js·river_data.js·riverside_data.js
# 다시 돌려도 된다: 전에 넣은 줄은 placed_*.json의 좌표로 찾아 지운다(맵 에디터로 저장하면 주석이 사라지므로 좌표로 찾는다).
import json,re,os,sys
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(H,'../..');k=sys.argv[1];TAG={'j':'중랑천','h':'한강'}[k]
J=lambda f:json.load(open(os.path.join(H,f),encoding='utf8')) if os.path.exists(os.path.join(H,f)) else None
num=lambda l:tuple(round(float(v),1) for q in (re.search(r'\ba: \[([^\]]+)\]',l),re.search(r'\bb: \[([^\]]+)\]',l)) for v in q[1].split(','))
ro=J(f'out_roads_{k}.json');bk=J(f'out_bike_{k}.json') or [];new=ro['new']+bk;old=J(f'placed_{k}.json') or []
kill={tuple(q) for q in old}|{tuple(round(float(v),1) for v in a+b) for a,b in ro['rm']}
p=os.path.join(R,'map_data.js');L=open(p,encoding='utf8').read().split('\n');i0=next(i for i,l in enumerate(L) if l.startswith('export const ROAD_SEGMENTS'));i1=next(i for i in range(i0,len(L)) if L[i].startswith('];'))
body=[];n=0
for l in L[i0+1:i1]:
    if re.search(r'\ba: \[',l) and num(l) in kill: n+=1;continue
    body.append(l)
if body and body[-1].strip() and not body[-1].rstrip().endswith(',') and '//' not in body[-1]: body[-1]+=','
body+=[f'  {l}, // [{TAG}]' for l in new];open(p,'w',encoding='utf8').write('\n'.join(L[:i0+1]+body+L[i1:]))
json.dump([num(l) for l in new],open(os.path.join(H,f'placed_{k}.json'),'w'))
print('도로 지움',n,'/',len(kill),'넣음',len(new))
# 강 조각: 지울 것은 첫 꼭짓점 세 값으로 찾는다
rv=J(f'out_riv_{k}.json');p=os.path.join(R,'river_data.js');T=open(p,encoding='utf8').read();a=T.index('export const RIVERS');b=T.index('[',a);e=T.rindex(']');A=[json.loads(l.rstrip().rstrip(',')) for l in T[b+1:e].split('\n') if l.startswith('{')]
key=lambda r:(r['n'],r['k'],tuple(r['p'][:6]));rm={(q[0],q[1],tuple(q[2])) for q in rv['rmkeys']}
B=[r for r in A if key(r) not in rm and r.get('jn')!={'j':1,'h':2}[k]];print('강 지움',len(A)-len(B),'넣음',len(rv['add']))
C=rv['add'];i=0   # 지류보다 먼저(뒤 조각이 이긴다)
B=C+B;open(p,'w',encoding='utf8').write(T[:b]+'[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in B)+'\n]'+T[e+1:])
# 공원
P={}
for q in 'jh':
    d=J(f'out_park_{q}.json')
    if d:
        for kk,v in d.items(): P.setdefault(kk,[]).extend(v)
o='// 자동 생성 — tools/make_riverside/apply.py. 손으로 고치지 않는다.\n// WALKS 보행로 {p:[x,z,…], w 폭, s 땅 쪽(+1/-1)} · EDGES 물가 · COURTS 운동장 [x,z,길이,폭,각도,종류] · LOTS 주차장 [x,z,길이,폭,각도] · DRIVES 둔치 찻길 {p, w} · PEDS 걷는 사람 길 {p:[x,z,y,…], w}\n'
for kk in('WALKS','EDGES','COURTS','LOTS','PEDS','DRIVES'): o+=f'export const {kk} = '+json.dumps(P.get(kk,[]),ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';\n'
open(os.path.join(R,'riverside_data.js'),'w',encoding='utf8').write(o);print({kk:len(v) for kk,v in P.items()},len(o))
# 워커힐 둘레(강변북로·아차산로·천호대교 일대)의 브이월드 자리를 다시 입힌다. 빼면 옛 물가와 길이 되살아난다
import subprocess
subprocess.run([sys.executable,os.path.join(H,'../make_walkerhill/apply_east.py')],check=True)
