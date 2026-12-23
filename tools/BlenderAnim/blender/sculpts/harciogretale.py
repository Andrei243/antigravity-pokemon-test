# Harciogre's Tale Form (plan 46 · CP12a, the hoarding sprite's tale): Harciogre's own sculpt (harciogre.py, run through
# variant()) with the tale's sack and cap:
#   blender --background --factory-startup --python sculpts/harciogretale.py -- <the export's Harciogre-Tale.glb> <out.glb>
#
# The brief (CP12a): its sack red and spilling coins, the sprite's red cap on its head. The sack is the base's own, cut from
# red cloth, heaped with gold in place of grain, coins run over its lip and down its side; the cap is knitted, drawn down
# between the ears over a rolled brim, its tip fallen over to a gold tassel. Face and eyes are the base's to the digit (its
# KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import variant, args, sibling, tube, ell, srgb, spline, smoothstep, tri, outward, unit

hg = sibling("harciogre")
mi, mix, tint = hg.mi, hg.mix, hg.tint

RED = dict(cloth="#B8332E", light="#D9584A", dark="#7E1F22", line="#8E2526", inner="#4E1518", weave=0.4)
GOLD, GOLDL, GOLDD = "#EDBE3C", "#FFE48C", "#A8761E"
CAP, CAPL, CAPD = "#C8322C", "#E25E4E", "#86201F"


def coin(k, name, c, n, r, spin):
    """A gold coin: a raised rim, a sunk field, a boss in its middle."""
    N, pro = 14, [(0.0, -0.5), (0.95, -0.5), (1.0, 0.0), (0.95, 0.5), (0.8, 0.5), (0.74, 0.3), (0.36, 0.3), (0.28, 0.55), (0.0, 0.55)]; t = np.linspace(0, 2 * math.pi, N, endpoint=False) + spin; V, C = [], []
    for q, h in pro:
        V.append(np.stack([np.cos(t) * r * q, np.sin(t) * r * q, np.full(N, h * r * 0.24)], 1)); C.append(np.tile(srgb({0.95: GOLD if h < 0 else GOLDL, 1.0: GOLDD, 0.8: GOLDL, 0.74: GOLDD, 0.36: GOLD, 0.28: GOLDL}.get(q, GOLD)), (N, 1)))
    F = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(pro) - 1) for j in range(N)]
    tint(k, name, outward((np.vstack(V) @ mi.stand(unit(*n)) + c, F)), np.vstack(C), "body", surface="metal")


def gold(k, pal):
    """Coins heaped in the mouth, over its lip and down the side the front camera sees."""
    c, n, r = hg.MOUTH; M = mi.stand(n); rs = np.random.RandomState(8); V, F = ell((0, 0, 0), (r * 0.93, r * 0.93, 0.05), sub=3); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.3, V[:, 2])
    tint(k, "goldheap", outward((V @ M + c, F)), np.tile(srgb(GOLDD), (len(V), 1)), "body", surface="metal")
    for i in range(27):
        a, q = i * 2.4 + 0.5, 0.92 * math.sqrt((i + 0.3) / 27); h = math.sqrt(max(0, 1 - q * q)); p = np.array([math.cos(a) * r * 0.93 * q, math.sin(a) * r * 0.93 * q, 0.05 * h + 0.005]); w = np.array([p[0] / r * 0.6, p[1] / r * 0.6, 1.0]) + rs.uniform(-0.45, 0.45, 3)
        coin(k, f"coin{i}", p @ M + c, w @ M, 0.0285, rs.rand() * 6)
    s = next(p for p in k.parts if p["name"] == "sack"); tree = BVHTree.FromPolygons(s["V"].tolist(), [list(f) for f in s["F"]]); toward = unit(0.62, -0.78, 0.1); side = unit(*np.cross((0, 0, 1.0), toward))
    for i, (x, z, g) in enumerate(((0.055, 0.735, 1.05), (0.012, 0.722, 1.0), (0.058, 0.645, 1.0), (0.026, 0.618, 1.05), (0.072, 0.592, 1.0), (0.045, 0.548, 1.0), (0.088, 0.532, 1.05), (0.064, 0.462, 1.0), (0.118, 0.47, 0.95), (0.1, 0.412, 1.0), (0.07, 0.335, 0.95))):
        o = np.array([hg.SACK[4][0][0], hg.SACK[4][0][1], 0]) + side * x + (0, 0, z); h = tree.ray_cast(Vector(o + toward * 0.6), Vector(-toward))
        if h[0] is None: print("HT: a coin missed", i); continue
        m = np.array(h[1]); m = m if m @ toward > 0 else -m; coin(k, f"spill{i}", np.array(h[0]) + m * (0.003 + 0.006 * (i % 3)), m + rs.uniform(-0.2, 0.2, 3), 0.031 * g, rs.rand() * 6)


def own(k):
    """The cap: knitted ribs about a line that rises from the crown and falls over, a rolled brim, a tassel of threads."""
    o = hg.CROWN; L = spline([o + (0, 0.004, -0.045), o + (-0.002, 0.006, 0.02), o + (-0.024, 0.004, 0.07), o + (-0.078, -0.012, 0.085), o + (-0.126, -0.03, 0.05), o + (-0.146, -0.042, 0.004)], n=30)
    s = np.linspace(0, 1, 30); R = np.interp(s, [0, 0.12, 0.3, 0.5, 0.7, 0.88, 1.0], [0.121, 0.118, 0.092, 0.066, 0.042, 0.023, 0.012]); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = 60; t = np.linspace(0, 2 * math.pi, N, endpoint=False)
    A = np.cross((0, 1.0, 0), T); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); rib = np.cos(t * 15); fold = np.exp(-((s - 0.42) / 0.12) ** 2)
    G = R[:, None] * (1 + 0.03 * rib + 0.07 * fold[:, None] * np.cos(t * 5 + 1)); V = (L[:, None] + A[:, None] * (G * np.cos(t))[..., None] + B[:, None] * (G * np.sin(t))[..., None]).reshape(-1, 3); q = np.tile(rib, 30)
    C = mix(mix(np.tile(srgb(CAP), (len(V), 1)), CAPD, smoothstep(-0.4, -0.95, q) * 0.8), CAPL, smoothstep(0.6, 1.0, q) * 0.5); F = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(29) for j in range(N)] + [list(range(N))[::-1], [29 * N + j for j in range(N)]]
    tint(k, "talecap", outward((V, F)), C, "head", surface="cloth")
    c = o + (0, 0.004, -0.03); ring = [c + (math.cos(a) * 0.119, math.sin(a) * 0.119, 0.004 * math.sin(a * 3)) for a in np.linspace(0, 2 * math.pi, 41)]; V, F = tube(ring, [0.026] * 41, seg=12, per=2); a = np.arctan2(V[:, 1] - c[1], V[:, 0] - c[0]); q = np.cos(a * 26 + (V[:, 2] - c[2]) * 60)
    tint(k, "talebrim", outward((V, F)), mix(mix(np.tile(srgb(CAPL), (len(V), 1)), CAPD, smoothstep(-0.4, -0.95, q) * 0.7), "#F08A74", smoothstep(0.6, 1.0, q) * 0.4), "head", surface="cloth")
    e = L[-1]; d = unit(-0.2, -0.1, -1); k.add("taleknot", ell(e + d * 0.008, (0.021, 0.021, 0.021), sub=3), GOLD, "head", fuse=False, surface="cloth"); k.add("talewrap", outward(tube([e + d * 0.022, e + d * 0.032], [0.0155, 0.0155], seg=14)), GOLDD, "head", fuse=False, surface="cloth")
    for i in range(9):
        a = 2 * math.pi * i / 8; w = np.array([math.cos(a), math.sin(a), 0]) * (0 if i == 8 else 1); k.add(f"talethread{i}", outward(tube([e + d * 0.028 + w * 0.008, e + d * 0.05 + w * 0.018, e + d * (0.078 + 0.006 * (i % 2)) + w * 0.021], [0.0095, 0.0105, 0.006], seg=8)), GOLD if i % 2 else GOLDL, "head", fuse=False, surface="cloth")


if __name__ == "__main__":
    src, out = args()
    variant("harciogre", "harciogre", src, out, recolor={}, own=own, pal=RED, hoard=gold)
