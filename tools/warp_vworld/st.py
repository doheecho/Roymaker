from rails import *; from solve_field import U1
md=json.load(open('/home/claude/md.json')); R={r['name']:r for r in md['RAILWAYS']}
def ends(a,b): return np.array(R[a]['pts'][-1 if a in('용산~이촌역 선로 (2선)','서빙고역~한남역 선로 (2선)','남영역~용산역 경부선 (6선)','서울역~남영역 경부선 (6선)','이촌~서빙고역 선로 (2선)','옥수역~한남역 선로') else 0],float),np.array(R[b]['pts'][0],float)
for nm,p,q,w in [('이촌',R['용산~이촌역 선로 (2선)']['pts'][-1],R['이촌~서빙고역 선로 (2선)']['pts'][0],2),('서빙고',R['이촌~서빙고역 선로 (2선)']['pts'][-1],R['서빙고역~한남역 선로 (2선)']['pts'][0],2),('한남',R['서빙고역~한남역 선로 (2선)']['pts'][-1],R['옥수역~한남역 선로']['pts'][-1],2),('남영',R['서울역~남영역 경부선 (6선)']['pts'][-1],R['남영역~용산역 경부선 (6선)']['pts'][0],6),('용산',R['남영역~용산역 경부선 (6선)']['pts'][-1],R['용산역~한강철교 경부선 (6선)']['pts'][0],6),('옥수',R['옥수역~응봉역 선로']['pts'][0],R['옥수역~한남역 선로']['pts'][0],2)]:
    p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.hypot(*(q-p)); n=np.array([-d[1],d[0]])
    print(nm,p,q,'법선',n.round(2)); print('   ',[[round(v,1) for v in crossings('rail',p+(q-p)*t,d,60)] for t in (0,.1,.25,.4,.5,.6,.75,.9,1)])
