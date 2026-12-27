#!/usr/bin/env python3
"""청계천(청계광장~중랑천) 뼈대 — 단면·물·둔치·길가 땅·도로·다리 자리를 정한다.
입력: sections.npz(카카오맵에서 2m마다 잰 물·둔치 폭), dem.json(8m마다 옆으로 ±90 raw 땅 높이)
출력: layout.json(모델 만들기용), out_pieces.json(지형 조각), out_roads.json(도로)
자리 s = 청계광장에서 하류로 잰 실제 거리(m), u = 물길 가운데에서 옆으로(raw, + = 남쪽)"""
import json,os,math
import numpy as np
from scipy.ndimage import grey_closing,gaussian_filter1d as gf,median_filter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
z=np.load('sections.npz');s,C,T,n,a,b,gl,gr=[z[k].copy() for k in('s','C','T','n','a','b','gl','gr')]
D=json.load(open('dem.json'));H=np.array(D['h']);off=np.array(D['off'],float)
M=len(s);I=np.arange(M);ix=lambda S:int(round(np.clip(S/2,0,M-1)))
def dem(i,o):
    k=np.clip(i/4,0,len(H)-1.001);j=int(k);t=k-j;return (1-t)*np.interp(o,off,H[j])+t*np.interp(o,off,H[j+1])
END=5350   # 여기까지 도심형(돌벽), 그 뒤는 비탈 둔치
NATEND=8060
cl=lambda v,w:grey_closing(v,size=w,mode='nearest');E=ix(END)
gl[:E]=cl(gl[:E],75);gr[:E]=cl(gr[:E],75)
gl=gf(median_filter(gl,15),6);gr=gf(median_filter(gr,15),6)
a=gf(np.maximum(cl(a,41),4.6),5);b=gf(np.maximum(cl(b,41),4.6),5)
WN=gl.copy();WS=gr.copy()
# 하류: 북쪽 비탈 끝 최대 58, 남쪽(내부순환로 밑)은 최소 30
t=np.clip((s-END)/120,0,1)
WN=np.where(s>END-60,(1-t)*np.maximum(WN[ix(END-70)],0)+t*np.clip(gf(median_filter(np.maximum(gl,46),81),20),46,60),WN)
WS=np.where(s>END-60,(1-t)*WS[ix(END-70)]+t*np.clip(gf(median_filter(np.maximum(gr,b+16),81),20),b+16,60),WS)
WN=np.maximum(WN,a+15);WS=np.maximum(WS,b+10.5)
# 고산자교 앞에서 길이 물가로 다가오는 곳: 벽이 길을 파고들지 않게
WN=np.minimum(WN,np.interp(s,[5270,5280,5300,5320,5340,5365,5400],[99,41.8,38.9,36.4,38.4,45,99]))
WS=np.minimum(WS,np.interp(s,[5320,5340,5358,5382,5398,5415],[99,36.5,29.6,27.9,33,99]))
WN=gf(WN,3);WS=gf(WS,3)
gN=np.array([dem(i,-(min(gl[i],60)+12)) for i in I]);gS=np.array([dem(i,min(gr[i],60)+12) for i in I])
G=gf((gN+gS)/2,60);L=np.minimum.accumulate(gf(G-7.8,40));L=np.maximum(L,-55.0);L=gf(L,30)
GN=gf(G+np.clip(gN-G,-1.2,1.2),12);GS=gf(G+np.clip(gS-G,-1.2,1.2),12)
OD={sd:gf(np.array([dem(i,(-WN[i] if sd=='N' else WS[i])) for i in I]),8) for sd in 'NS'}
_f=np.maximum(np.clip((s-(END-140))/140,0,1),np.clip(1-s/50,0,1))   # 양 끝에서는 원래 땅 높이로 돌아간다
GN=GN+(OD['N']-GN)*_f;GS=GS+(OD['S']-GS)*_f
WALK=L+1.0
def at(S): # 보간한 값 묶음
    k=np.clip(S/2,0,M-1.001);i=int(k);f=k-i
    return {q:((1-f)*v[i]+f*v[i+1]) for q,v in dict(C=C,n=n,T=T,a=a,b=b,WN=WN,WS=WS,GN=GN,GS=GS,L=L).items()}
def pt(S,u): q=at(S);v=q['C']+q['n']*u;return [round(float(v[0]),2),round(float(v[1]),2)]
def proj(p):
    p=np.array(p,float);i=int(np.argmin(((C-p)**2).sum(1)));return float(s[i]),float((p-C[i])@n[i])
# ── 다리 ── s, 폭(m), 종류
BR=[('모전교',140,11.5,'car'),('광통교',292,12.5,'ped'),('광교',448,35,'car'),('장통교',710,9.5,'car'),('삼일교',892,38,'car'),('수표교',1108,7.5,'ped'),('관수교',1308,13,'car'),('세운교',1568,30,'ped'),('배오개다리',1804,13,'car'),('새벽다리',2004,8,'ped'),('마전교',2174,30,'car'),('나래교',2398,6,'ped'),('버들다리',2584,11,'car'),('오간수교',2852,40,'car'),('맑은내다리',3096,12,'ped'),('다산교',3398,30,'car'),('영도교',3708,14,'car'),('황학교',4120,24,'car'),('비우당교',4424,15,'car'),('무학교',4768,22,'car'),('두물다리',5086,9,'ped'),('고산자교',5526,31,'car')]
# ── 물가로 내려가는 곳 ── (쪽, 시작 s, 끝 s, 종류). 시작 = 길 높이
STAIR_M=13.5/1.56+5.1     # 계단이 차지하는 길이(m)
ACC=[('N',104,150,'ramp'),('S',104,150,'ramp')]
def st(side,S,down=1): ACC.append((side,S,S+down*STAIR_M,'stair'))
for S in (330,470,735,940,1125,1330,1610,1830,2030,2215,2420,2610,2905,3130,3440,3735,4160,4460,4800,5120): st('N',S)
for S in (260,425,690,850,1090,1285,1530,1780,1985,2125,2375,2560,2790,3070,3350,3680,4085,4395,4735,5060): st('S',S,-1)
for S0 in (560,1210,1700,2270,2700,3250,3560,4300,4600,4980): ACC.append(('N',S0,S0+52,'ramp'))
def inacc(side,S): # (종류, 0~1 진행) 
    for sd,p,q,k in ACC:
        lo,hi=min(p,q),max(p,q)
        if sd==side and lo-1e-6<=S<=hi+1e-6: return k,abs(S-p)/abs(q-p)
    return None
# ── 단면 띠 ── 낮은 길 띠(물가~낮은 벽), 화단 띠(낮은 벽~위 벽)
def lowW(side,S):
    q=at(S);w=q['WN'] if side=='N' else q['WS'];e=q['a'] if side=='N' else q['b'];land=w-e
    if S>END: return None
    if side=='N':
        base=8.2 if S<3950 else 8.2+min(1,(S-3950)/120)*6
        return min(base,land-4.4)
    base=6.0 if S<3950 else 6.0+min(1,(S-3950)/120)*7
    return min(base,land-4.4)
def terH(side,S,edge,mid): # 화단 높이: 안쪽 낮은 벽 위, 바깥쪽 위 벽 밑
    q=at(S);g=q['GN'] if side=='N' else q['GS'];w=q['L']+1
    if 150<mid<620: return w+(3.0 if edge=='in' else g-w-1.3)      # 모전교~광교: 화단이 길까지 비스듬히
    return w+(2.6 if edge=='in' else 3.5)
def slope_top(sd,S): # 하류 비탈 위 끝 높이(물길을 따라 고르게)
    return float(np.interp(S/2,I,OD[sd]))
pieces=[] # {k,n,p:[x,z,h..],ew}
def piece(k,name,A,B,ew_in='1',ew_out='1',ew0='0',ew1='0',gap=0):
    # A: 안쪽 선 [[x,z,h]] (s 증가), B: 바깥 선. 고리 = A 앞으로 + B 거꾸로
    ring=A+B[::-1];na=len(A);nb=len(B)
    ew=ew_in*(na-1)+ew1+ew_out*(nb-1)+ew0
    pieces.append(dict(n=name,k=k,gap=gap,p=[round(v,2) for q in ring for v in q],ew=ew))
W0=104
def grid(S0,S1,step=9): 
    m=max(1,round((S1-S0)/step));return [S0+(S1-S0)*i/m for i in range(m+1)]
def P3(S,u,h): p=pt(S,u);return [p[0],p[1],float(h)]
sg={'N':-1,'S':1}
# 물
cuts=[W0]+list(range(200,8000,100))+[NATEND]
for S0,S1 in zip(cuts,cuts[1:]):
    g=grid(S0,S1);piece('w','청계천',[P3(S,-at(S)['a'],at(S)['L']) for S in g],[P3(S,at(S)['b'],at(S)['L']) for S in g],ew0='1' if S0==W0 else '0')
# 둔치·화단·길가 땅
for sd in 'NS':
    w=lambda S:at(S)['W'+sd];e=lambda S:at(S)['a' if sd=='N' else 'b'];g_=lambda S:at(S)['G'+sd]
    brk=set([W0,END,620]);
    for q,p0,p1,k in ACC:
        if q==sd: brk|={min(p0,p1),max(p0,p1)}
    brk|=set(range(200,END,100));brk=sorted(brk);br=[brk[0]]
    for v in brk[1:]:
        if v-br[-1]<3 and v%100==0 and v not in(END,620): continue
        if v-br[-1]<3 and br[-1]%100==0: br[-1]=v;continue
        br.append(v)
    for S0,S1 in zip(br,br[1:]):
        g=grid(S0,S1);mid=(S0+S1)/2;acc=inacc(sd,mid)
        lw=lambda S:e(S)+lowW(sd,S)
        walk=lambda S:at(S)['L']+1
        if acc and acc[0]=='ramp' and min(S0,S1)<151 and S0<151: # 청계광장 끝: 띠 전체가 비탈
            hh=lambda S:g_(S)+(walk(S)-g_(S))*inacc(sd,S)[1]
            piece('h','청계천 둔치',[P3(S,sg[sd]*e(S),hh(S)) for S in g],[P3(S,sg[sd]*w(S),hh(S)) for S in g]);continue
        piece('h','청계천 둔치',[P3(S,sg[sd]*e(S),walk(S)) for S in g],[P3(S,sg[sd]*lw(S),walk(S)) for S in g])
        if acc:
            if acc[0]=='ramp': hh=lambda S:g_(S)+(walk(S)-g_(S))*inacc(sd,S)[1];hi=ho=hh
            else: hi=ho=walk
        else: hi=lambda S,m=mid:terH(sd,S,'in',m);ho=lambda S,m=mid:terH(sd,S,'out',m)
        piece('h','청계천 화단',[P3(S,sg[sd]*lw(S),hi(S)) for S in g],[P3(S,sg[sd]*w(S),ho(S)) for S in g],ew0='1',ew1='1',gap=1 if acc else 0)
    # 길가 땅(도로·보도 자리)
    cs=[0]+list(range(100,END,100))+[END]
    for S0,S1 in zip(cs,cs[1:]):
        g=grid(S0,S1,12);o=lambda S:w(S)+1+33*min(1,(END-S)/100,S/60+.02)   # 양 끝은 뾰족하게 줄여 원래 땅과 턱이 지지 않게
        piece('s','청계천로 터',[P3(S,sg[sd]*w(S),g_(S)) for S in g],[P3(S,sg[sd]*o(S),dem(S/2,sg[sd]*o(S))) for S in g],ew_out='0')
    # 하류 비탈
    cs=list(range(END,8000,100))+[NATEND]
    for S0,S1 in zip(cs,cs[1:]):
        g=grid(S0,S1);f=lambda S:min(e(S)+(13 if sd=='N' else 8),w(S)-6);walk=lambda S:at(S)['L']+1
        piece('b','청계천',[P3(S,sg[sd]*e(S),at(S)['L']) for S in g],[P3(S,sg[sd]*f(S),at(S)['L']) for S in g],ew_out='0')
        tt=lambda S:min(1,max(0,(S-END)/90))
        go=lambda S:slope_top(sd,S)
        piece('h','청계천 비탈',[P3(S,sg[sd]*f(S),walk(S)) for S in g],[P3(S,sg[sd]*w(S),go(S)) for S in g],ew_in='0',ew0='1' if S0==END else '0')
json.dump(pieces,open('out_pieces.json','w'))
STN=[dict(s=float(S),**{k:(v.round(4).tolist() if hasattr(v,'shape') and v.shape else round(float(v),3)) for k,v in at(S).items()},dN=round(float(dem(S/2,-(at(S)['WN']+34))),2),dS=round(float(dem(S/2,at(S)['WS']+34)),2),oN=round(float(slope_top('N',S)),2),oS=round(float(slope_top('S',S)),2),ln=lowW('N',S) and round(float(lowW('N',S)),2),ls=lowW('S',S) and round(float(lowW('S',S)),2)) for S in range(0,NATEND+1,4)]
json.dump(dict(end=END,natend=NATEND,w0=W0,st=STN,br=BR,acc=ACC),open('layout.json','w'))
if __name__=='__main__':
    print(len(pieces),'조각');from collections import Counter;print(Counter(p['k'] for p in pieces))
    for S in range(100,8100,400): q=at(S);print(S,{k:round(float(q[k]),1) for k in('a','b','WN','WS','GN','GS','L')},lowW('N',S),lowW('S',S))
