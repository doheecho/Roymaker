# python3 camr.py 시트 'n:x,z,dy>x,z,dy,fov' … (raw, 높이는 그 자리 땅 기준)
import sys,subprocess
sheet=sys.argv[1];J=[];N=[];last=None
for a in sys.argv[2:]:
    n,r=a.split(':');p,t=r.split('>');p=[float(v) for v in p.split(',')];t=[float(v) for v in t.split(',')];fov=t[3] if len(t)>3 else 65
    if last is None or abs(last[0]-p[0])+abs(last[1]-p[1])>120: J.append(f"await tp({p[0]},{p[1]},{9000 if last is None else 6500});");last=p
    J.append(f"o['{n}']=shot([{p[0]},Y({p[0]},{p[1]})+{p[2]},{p[1]}],[{t[0]},Y({t[0]},{t[1]})+{t[2]},{t[1]}],{fov});");N.append(n)
open('cam_tmp.js','w').write(open('pre.js').read()+"const Y=(x,z)=>window.__nbDebug.getTerrainY(x*.15,z*.15)/.15;const o={};"+''.join(J)+"return {shot:o}})()")
print(subprocess.run(['./run.sh','cam_tmp.js','8124'],capture_output=True,text=True).stdout.strip()[:300])
subprocess.run(['python3','sheet.py',sheet,'2',*N])
