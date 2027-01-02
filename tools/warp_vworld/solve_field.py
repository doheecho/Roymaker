from field import *
W_ = '/home/claude/w/'; _N = json.load(open(W_ + 'nodes.json')); HU = json.load(open(W_ + 'hulls.json')); _S = open(ROOT + '/map_data.js', encoding='utf8').read() if not os.path.exists(W_ + 'map_data.old.js') else open(W_ + 'map_data.old.js', encoding='utf8').read()
TAGS = {int(m[1]): m[2] for m in re.finditer(r'\n\s*\{ id: (\d+), name[^\n]*// ?\[([^\]]+)\]', _S)}
ZS = [z for z in build(HU, TAGS) if z[1] is not None]; ALLN = np.array(_N['nodes'], float); PTS = ALLN[ALLN[:, 4] > 0]
def U1(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); a, b, _ = idw(ZS, PTS, x, z); return a.reshape(x.shape), b.reshape(x.shape)
def zone_at(x, z): return int(idw(ZS, [], [x], [z])[2][0])
