# The female Maestrikket: the male's script (maestrikket.py, untouched) through the kit's variant(), with a smaller
# moustache: his sweep and its rolled ends drawn in to SMALL of their size about the lip, a little less thin than
# that makes it (THICK of his). Nothing else differs.
#   blender --background --factory-startup --python sculpts/maestrikketf.py -- <the export's Maestrikket+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, spline, unit, outward, smoothstep, sibling, args

ma = sibling("maestrikket")
SMALL, THICK = 0.6, 0.78
DROP = 0.034                                       # how much lower her rolled ends hang: nearer in than his, they would stand before the eyes


def moustache(k):
    # his moustache (maestrikket.py's add_head), her size. Bird.build has listed the loose pieces with their tints by
    # now, so his are given her places and shades where they stand: they have as many points
    L = np.array([(0.008, -0.096, 0.893), (0.045, -0.108, 0.882), (0.092, -0.104, 0.866), (0.147, -0.088, 0.866), (0.193, -0.072, 0.892),
                  (0.202, -0.066, 0.932), (0.18, -0.064, 0.957), (0.153, -0.066, 0.948), (0.149, -0.068, 0.925), (0.163, -0.07, 0.916)])
    L = L[0] + (L - L[0]) * SMALL
    L[:, 2] -= DROP * smoothstep(0.02, 0.07, L[:, 0])
    at, face = [0, 0.12, 0.45, 0.75, 0.95, 1], unit(0.3, -0.92, 0.25)
    wide = lambda w: np.interp(np.linspace(0, 1, 54), at, w) * THICK
    S = spline(L, n=54)
    body = ma.vane(S, *[wide((0.008, 0.0185, 0.0185, 0.0125, 0.008, 0.002))] * 2, face, 0.026 * THICK)[0]
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.cross(T, face); D *= -np.sign(D[10, 2])
    w = wide((0.006, 0.0175, 0.0175, 0.012, 0.008, 0.002))
    edge = tube(S + D * w[:, None] * 0.86, np.maximum(w * 0.46, 0.002), seg=7, per=1)
    for name, shape, metal in (("moustache", body, ma.CRIM), ("moustacheedge", edge, ma.STEEL)):
        V, F = outward(shape); tint = ma.tone(V, F, metal)
        for p in k.parts:
            if p["name"] in (name + "R", name + "L"):
                assert p["V"].shape == V.shape, "his moustache is not laid as maestrikket.py laid it"
                p["V"], p["tint"] = ma.headed(V) * ((1 if p["name"][-1] == "R" else -1), 1, 1), tint


if __name__ == "__main__":
    variant("maestrikket", "maestrikket", *args(), own=moustache)
