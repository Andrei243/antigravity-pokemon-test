# The female Prismaria: the male's script (prismaria.py, untouched) with longer brows: the same two red brows from over the
# eyes across the crown, going on where his end to some 1.4 of his length, the second point of each beside its end as his is.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/prismariaf.py -- <the export's Prismaria+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, spline, srgb, outward, sibling, args

pr = sibling("prismaria")
BROW = [(0.024, -0.178, 0.902), (0.044, -0.132, 0.937), (0.056, -0.06, 0.965), (0.085, 0.05, 0.955), (0.14, 0.16, 0.918), (0.215, 0.255, 0.888), (0.305, 0.34, 0.888), (0.385, 0.395, 0.93), (0.43, 0.42, 1.01)]
TIP = [(0.215, 0.255, 0.89), (0.29, 0.328, 0.862), (0.36, 0.375, 0.858), (0.42, 0.405, 0.9)]
his_streamers = pr.streamers


def streamers(b):
    his_streamers(b)
    b.k.parts[:] = [p for p in b.k.parts if not p["name"].startswith("brow")]
    for name, P, R, n in (("brow", BROW, [0.009, 0.0205, 0.0235, 0.0225, 0.0215, 0.0205, 0.019, 0.0145, 0.002], 42), ("browtip", TIP, [0.012, 0.015, 0.0105, 0.002], 16)):
        # his brows' making (prismaria.py's streamers)
        L = spline(P, n=n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
        V, F = outward(tube(L, W, seg=10, per=1)); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); g = np.clip(((V - L[j]) / W[j][:, None])[:, 2], -1, 1)[:, None]
        b.add(name, (V, F), None, "head", tint=np.where(g > 0.55, srgb(pr.RED_LT), np.where(g < -0.35, srgb(pr.RED_DK), srgb(pr.RED))), fuse=False, mirror=True, surface="skin")


if __name__ == "__main__":
    pr.streamers = streamers
    pr.prismaria(*args())
