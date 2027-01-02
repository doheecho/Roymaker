# 바뀐 .js를 부르는 모든 곳의 ?v= 를 새 버전으로 올린다: python3 bump.py 20270423a [비교할 커밋]
import re, subprocess, sys, glob, os; V = sys.argv[1]; REV = sys.argv[2] if len(sys.argv) > 2 else 'origin/main'; os.chdir(os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'))
ch = {f for f in subprocess.run(['git', 'diff', '--name-only', REV, '--', '*.js'], capture_output=True, text=True).stdout.split() if '/' not in f}; done = set()
F = {f: open(f, encoding='utf8', newline='').read() for f in glob.glob('*.js') + glob.glob('*.html')}; N = dict(F)
while ch - done:
    c = (ch - done).pop(); done.add(c); n = 0
    for f in F:
        t, k = re.subn(rf'((?<![\w-]){re.escape(c)}\?v=)[\w.]+', rf'\g<1>{V}', N[f])
        if k and t != N[f]: N[f] = t; n += 1; f.endswith('.js') and ch.add(f)
    print(c, '부르는 곳', n)
for f in F:
    if N[f] != F[f]: open(f, 'w', encoding='utf8', newline='').write(N[f])
