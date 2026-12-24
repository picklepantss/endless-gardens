"""Signed volume of every closed shell in a GLB: negative means somebody is inside out."""
import json, struct, sys, os, numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; return np.frombuffer(bin_, '<' + t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    for m in j['meshes']:
        for p_ in m['primitives']: yield m['name'], j['materials'][p_['material']]['name'], acc(p_['attributes']['POSITION']).astype(float), acc(p_['indices']).reshape(-1, 3).astype(int)
def shells(V, F):
    _, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); G = inv.ravel()[F]; n = G.max() + 1; e = np.vstack([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); fl = lab[G[:, 0]]
    for k in np.unique(fl):
        q = F[fl == k]; g = G[fl == k]; T = V[q] - V[q].mean((0, 1)); vol = np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6
        ed = np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); u, c = np.unique(np.sort(ed, 1), axis=0, return_counts=True); yield len(q), vol, (c == 1).mean()
if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]:
        for name, mat, V, F in read(p):
            L = [(n, v, o) for n, v, o in shells(V, F) if n > 60 and o < .015]; neg = [x for x in L if x[1] < 0]; bad += len(neg)
            if neg: print(f'{os.path.basename(p):12s} {name:14s} {mat:9s} closed shells {len(L):3d}  inside-out {len(neg):3d}  largest {max(x[0] for x in neg)} tris')
    print('inside-out shells:', bad)
