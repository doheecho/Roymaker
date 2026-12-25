import json,re,subprocess,os,sys
sys.path.insert(0,'/home/claude/sl')
from prof import *
os.chdir('/home/claude/roymaker')
subprocess.run('git checkout -q HEAD -- map_data.js neighborhood3d.js hanjin_ground.js town_lanes.js index.html map_editor.html',shell=True,check=True)
g=json.load(open('/home/claude/sl/gen.json'));r1=lambda v:[(lambda q:int(q) if q==int(q) else q)(round(float(x),1)) for x in v]
def sub(f,*ps):
    s=open(f,encoding='utf8',newline='').read()
    for a,b in ps:
        assert s.count(a)==1,(f,s.count(a),a[:90]);s=s.replace(a,b)
    open(f,'w',encoding='utf8',newline='').write(s)
s=open('map_data.js',encoding='utf8',newline='').read();nl='\r\n' if '\r\n' in s else '\n';L=s.split(nl);print('줄바꿈',repr(nl))
out=[]
for p,q,c,d in g['R']:
    d=dict(d);n=d.pop('c');t=f"  {{ a: {json.dumps(r1(p))}, b: {json.dumps(r1(q))}, width: {d.pop('width')}"
    if c:t+=f", curve: {json.dumps(r1(c))}"
    for k,v in d.items():t+=f", {k}: {json.dumps(v)}"
    out.append(t+f" }}, // {n}")
OLD=['a: [-1875, -43.3], b: [-2051.1, -340.7]','a: [-2051.1, -340.7], b: [-2103.7, -460]','a: [-2103.7, -460], b: [-2287.7, -664.2]','a: [-2287.7, -664.2], b: [-2550.6, -781.5]','a: [-2550.6, -781.5], b: [-2795.3, -763.3]','a: [-2795.3, -763.3], b: [-2947, -927.1]','a: [-2947, -927.1], b: [-2983.3, -1483.8]','a: [-2550.6, -781.5], b: [-2611, -465]','a: [-2611, -465], b: [-2710, -333]','a: [-2710, -333], b: [-2776, -188]','a: [-2776, -188], b: [-2842, -69]','a: [-2842, -69], b: [-2928, 50]','a: [-2928, 50], b: [-2988, 222]']
ix=[]
for o in OLD:
    k=[i for i,l in enumerate(L) if o in l];assert len(k)==1,(o,k);ix.append(k[0])
i0=min(ix)
for i in sorted(ix,reverse=True):del L[i]
L[i0:i0]=['  // ── 신라호텔·장충체육관 둘레(카카오맵에서 잰 중심선과 폭): 동호로, 장충단로 ──']+out
i=next(i for i,l in enumerate(L) if '{ id: 542, name: "장충체육관"' in l)
D=json.loads(open('shilla_ground_data.js').read().split('SHILLA_GROUND = ')[1].rstrip().rstrip(';'))
import base64,gzip
I=np.cumsum(np.frombuffer(gzip.decompress(base64.b64decode(D['I'])),np.int16).reshape(D['i'][4],D['i'][3]),axis=1)/100
low=I[-D['i'][1],-D['i'][0]];y=round(Y0+.45-low,2);print('place.y',y,'low',low)
L[i]=f'  {{ id: 542, name: "신라호텔·장충체육관", floors: 20, type: "기타", x: {OX}, y: {y}, z: {OZ}, model: "models/place_신라호텔_장충체육관.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }}, // 호텔 언덕 전체(본관·영빈관·면세점·주차타워·정문)와 체육관'
i=next(i for i,l in enumerate(L) if '{ id: 570, name: "동대입구역"' in l);assert 'z: -763.4' in L[i];L[i]=L[i].replace('x: -2591.1, z: -763.4','x: -2600, z: -746')
i=next(i for i,l in enumerate(L) if l.startswith('export const FILL_ZONES'));j=next(j for j in range(i,len(L)) if L[j]=='];')
Z=shapely.Polygon(g['U']).buffer(3).simplify(2);L[j:j]=['  { name: "신라호텔·장충체육관", style: "empty", pts: '+json.dumps([r1(p) for p in Z.exterior.coords[:-1]])+' },']
open('map_data.js','w',encoding='utf8',newline='').write(nl.join(L))
# 차 길
Q=lambda a:[r1(m2r(*px(*p[:2]))) for p in a];R=P['RD'];A0=[1462,552];U1=[1676,692]
sm=lambda k:[p[:2] for p in R[k][0]]
app,up,rmp,st=[sm(k)[::2]+([sm(k)[-1]] if len(sm(k))%2==0 else []) for k in('app','up','rmp','st')]
iu=min(range(len(up)),key=lambda i:abs(up[i][0]-1676)+abs(up[i][1]-692));U1=up[iu]
lanes=[app[:-1]+[A0],[A0]+up[1:iu+1],up[iu:]+[[1500,926],[1440,938],[1385,958],[1335,985],[1290,1010]],[[1290,1010]]+rmp[::-1][1:]+[[1490,600],A0],[U1,[1694,697]]+st[::-1]]
lanes=[[tuple(p) for p in l] for l in lanes];end=[r1(p) for p in(g['R'][-2][1],g['R'][-1][1])];ln=[Q(l) for l in lanes];ln[0][0]=end[0];ln[4][-1]=end[1]
sub('town_lanes.js') if 0 else None
s=open('town_lanes.js',encoding='utf8',newline='').read();n2='\r\n' if '\r\n' in s else '\n';T=s.split(n2);e=max(i for i,l in enumerate(T) if l.startswith('];'));T[e:e]=['  { town: "shilla", pts: '+json.dumps(l)+' },' for l in ln];open('town_lanes.js','w',encoding='utf8',newline='').write(n2.join(T))
V='20261227s'
sub('hanjin_ground.js',
('import { GEUMBUK_GROUND','import { SHILLA_GROUND as SL } from "./shilla_ground_data.js?v='+V+'"; // 신라호텔·장충체육관(부지 안쪽 + 둘레 장충단로·동호로)\nimport { GEUMBUK_GROUND'),
('["N서울타워", N]];','["N서울타워", N], ["신라호텔", SL]];'),
('// 금북초 블록(place_금북초블록.glb): 둘레 안쪽 땅을 통째로 정한다','''// 신라호텔·장충체육관: 90m 격자 지형이 호텔 언덕보다 5~12m 낮거나 높아서, 둘레 비탈과 장충단로·동호로 높이를 네모 안에서 통째로 정한다
// (SL.ring 밖은 원래 지형과 같은 값이라 이음매가 없다)
const [slx, slz, slc, slcols, slrows] = SL.o;
let SLO = null;
try { if (INNER.some((t) => t.name === "신라호텔")) SLO = await grid(SL.O, slcols); } catch (e) { console.warn("[신라호텔] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); }
const SHILLA_BOX = SLO ? [slx, slz, slx + (slcols - 1) * slc, slz + (slrows - 1) * slc] : null; // raw
const inShilla = (x, z) => {
  if (!SHILLA_BOX || x <= SHILLA_BOX[0] || x >= SHILLA_BOX[2] || z <= SHILLA_BOX[1] || z >= SHILLA_BOX[3]) return false;
  let c = false; const P = SL.ring;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c;
  return c;
};
const shillaY = (x, z) => bil(SLO, slcols, slrows, (x - slx) / slc, (z - slz) / slc);
// 땅 메시를 나누는 영역 번호: 비탈은 높이 0.6m마다 다른 번호, 부지 안은 null(옹벽 안쪽 규칙을 따른다)
const shillaRegion = (x, z) => (!inShilla(x, z) || INNER.some((t) => t.inside(x, z)) ? null : -9000 - Math.round((shillaY(x, z) + 60) / 0.6));

// 금북초 블록(place_금북초블록.glb): 둘레 안쪽 땅을 통째로 정한다'''),
('return banyanRegion(x, z) ?? hyattRegion(x, z);','return banyanRegion(x, z) ?? hyattRegion(x, z) ?? shillaRegion(x, z);'),
('NAMSAN_BOX, BANYAN_BOX, HYATT_BOX]','NAMSAN_BOX, BANYAN_BOX, HYATT_BOX, SHILLA_BOX]'),
('banyanInside(x, z) || hyattInside(x, z)) return 1;','banyanInside(x, z) || hyattInside(x, z) || inShilla(x, z)) return 1;'),
('  if (inNamsan(x, z)) return namsanY(x, z, base);\n','  if (inNamsan(x, z)) return namsanY(x, z, base);\n  if (inShilla(x, z)) return shillaY(x, z);\n'),
('  if (inNamsan(x, z)) return namsanY(x, z, base) - (','  if (inShilla(x, z)) return shillaY(x, z);\n  if (inNamsan(x, z)) return namsanY(x, z, base) - ('),
)
sub('neighborhood3d.js',('/place_(옥수역|반얀트리|그랜드하얏트)/','/place_(옥수역|반얀트리|그랜드하얏트|신라호텔)/'),('642: 700, 663: 1550','642: 700, 542: 1100, 663: 1550'),('new Set(["eungbong"])','new Set(["eungbong", "shilla"])'))
def ver(f,ns):
    s=open(f,encoding='utf8',newline='').read()
    for n in ns:s,c=re.subn(r'('+re.escape(n)+r'\?v=)\w+',r'\g<1>'+V,s);assert c,(f,n)
    open(f,'w',encoding='utf8',newline='').write(s)
ver('neighborhood3d.js',['./map_data.js','./town_lanes.js','./hanjin_ground.js']);ver('index.html',['neighborhood3d.js'])
sub('neighborhood3d.js',('const ASSET_VERSION = "20261227a"','const ASSET_VERSION = "'+V+'"'))
