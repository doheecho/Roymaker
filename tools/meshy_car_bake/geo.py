import pymeshlab as ml, numpy as np, sys, time
tgt = int(sys.argv[1])
d = np.load("raw.npz"); P = d["P"].astype(np.float64); I = d["I"].astype(np.int32)
t = time.time()
ms = ml.MeshSet(); ms.add_mesh(ml.Mesh(vertex_matrix=P, face_matrix=I))
ms.meshing_merge_close_vertices(threshold=ml.PercentageValue(0.0001))
ms.meshing_remove_unreferenced_vertices()
for step in [600000, 150000, 40000, tgt]:
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=step, qualitythr=0.4, preserveboundary=True, boundaryweight=2, optimalplacement=True, preservenormal=True, planarquadric=True, autoclean=True)
    print("->", ms.current_mesh().face_number(), round(time.time() - t), "s", flush=True)
m = ms.current_mesh()
np.savez(f"geo_{tgt}.npz", V=m.vertex_matrix(), F=m.face_matrix())
