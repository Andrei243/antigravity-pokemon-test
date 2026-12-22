# Ursabrun's Tale Form (plan 46 · CP12a, the bear of the mountain's tale): Ursabrun's own sculpt (ursabrun.py,
# untouched, run through variant()) of the mountain:
#   blender --background --factory-startup --python sculpts/ursabruntale.py -- <the export's Ursabrun-Tale.glb> <out.glb>
#
# The brief (CP12a): its mane of granite slabs. So: the falls of the silver mane are gone, and where each of their locks
# lay (part["locks"] of ursabrun.py's mane falls) lies a slab of granite, thick, flat-faced and broken off short at its
# end, each over the next like a roof of stone, in four greys with a few grown over with lichen. The moss and the fir are
# the base's, and so are the face and the eyes to the digit (its KIT: eyes.* lines). The form's export has the species'
# skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, hull, srgb, unit

GRANITE = ("#99948C", "#7B766F", "#AFAAA1", "#68635D")
LICHEN = "#82826A"


def slab(P, out, w, rs):
    """A slab along a lock's line: narrow where it is rooted, broadest near its broken end, a flat back and a flat face
    with a bevel round it."""
    P = np.array(P, float); L = np.linalg.norm(P[3] - P[0]); d = unit(*(P[3] - P[0])); n = unit(*(np.array(out) - d * (np.array(out) @ d))); a = np.cross(d, n)
    L *= rs.uniform(1.0, 1.22); w *= 1.42; h = rs.uniform(0.017, 0.024); cut = rs.uniform(-0.16, 0.16)
    edge = [(0.0, -0.62), (0.0, 0.62), (0.55, 0.95 + rs.uniform(-0.1, 0.1)), (0.9 + cut, 0.78), (1.0, rs.uniform(-0.2, 0.2)), (0.9 - cut, -0.78), (0.5, -0.95 + rs.uniform(-0.1, 0.1))]
    at = lambda t, u, z: P[0] + d * L * t + a * w * u + n * z
    return hull([at(t, u, -0.006 + 0.012 * t) for t, u in edge] + [at(0.03 + t * 0.93, u * 0.8, h + 0.012 * t + 0.005 * u * cut * 6) for t, u in edge])


def own(k):
    locks = [(p["bone"], q) for p in k.parts if "locks" in p for q in p["locks"]]
    k.parts[:] = [p for p in k.parts if not p["name"].startswith("mane")]
    rs = np.random.RandomState(4)
    for i, (bone, (P, out, w)) in enumerate(locks):
        k.add(f"slab{i}", slab(P, out, w, rs), LICHEN if i % 17 == 5 else GRANITE[rs.randint(4)], bone, fuse=False, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("ursabrun", "ursabrun", src, out, own=own)
