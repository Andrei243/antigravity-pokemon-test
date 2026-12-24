# Avalugg (No. 713) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/avalugg.py -- <the export's Avalugg.glb> <out.glb>
# From its two pictures: an iceberg that walks. A broad slab of an ice field for a back, its rim broken and its top crossed
# by violet crevasses into plates that step up behind; below it a wedge of a head like a snow plough, with a jagged jaw,
# an ember of an eye and white tusks; four faceted pillars of legs, cuffed in violet and flared into claws. All of it is
# loose cut ice on the model's own axes, with small plates of a fused core behind the eyes (kyurem.py's way).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); C, D, g = L_.C, L_.D, L_.g
ICE, ICELT, ICEDK, VIOLET, VIOLETDK, TUSK, EMBER, SOCKET, INK = "#94C6E4", "#CBE7F5", "#6492C2", "#7E5AA0", "#5A3E78", "#F6FAFC", "#F0A428", "#574A78", "#1C1A2A"
UP = unit(-0.3, -0.45, 0.95)


def tone(V, F, lo=ICEDK, mid=ICE, hi=ICELT):
    c = np.zeros((len(V), 3))
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); c[f] = D.ramp([n @ UP], [(-0.6, lo), (0.15, mid), (0.95, hi)])[0]
    return np.clip(c, 0, 1)


def ice(k, name, P, bone, merge=4.0, **kw):
    V, F = hull([np.array(p, float) + (0, 0.03 if bone == "head" else 0, 0) for p in P], merge=merge); k.bird.add(name, (V, F), None, bone, tint=tone(V, F, **kw), fuse=False, surface="shell"); return V, F


def floe(k, name, O, z, h, slope, bone="body"):
    """A plate of the ice field: its rim outline O (x, y) counter-clockwise, cut in facets, z the top's height, h its
    thickness, slope how much the top rises toward the back; the top breaks to a few ridge points."""
    n = len(O); O = np.array(O, float); c = O.mean(0); rng = np.random.RandomState(len(name) * 7 + n + int(abs(c[1]) * 1000)); top = lambda p: z + slope * p[1]
    R = [np.array([p[0], p[1], top(p) - 0.006 - 0.012 * rng.rand()]) for p in O]; I = [np.array([*(c + (p - c) * 0.72), top(p) + 0.004 + 0.007 * rng.rand()]) for p in O]; L = [np.array([*(c + (p - c) * (0.86 + 0.1 * rng.rand())), top(p) - h * (0.8 + 0.4 * rng.rand())]) for p in O]; m = np.array([*c, top(c) + 0.008]); d = np.array([*c, top(c) - h])
    V, F = [], []
    def face(*p):
        F.append(list(range(len(V), len(V) + len(p)))); V.extend(p)
    for i in range(n):
        j = (i + 1) % n; face(L[i], L[j], R[j], R[i]); face(R[i], R[j], I[j]); face(R[i], I[j], I[i]); face(I[i], I[j], m); face(L[j], L[i], d)
    V, F = outward((np.array(V), F)); k.bird.add(name, (V, F), None, bone, tint=tone(V, F), fuse=False, surface="shell")


def avalugg(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k)
    # the core under the ice, violet, seen only in the crevasses
    V, F = hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.2, -0.17, 0.335), (0.215, 0.0, 0.352), (0.19, 0.17, 0.4), (0.1, 0.25, 0.42), (0.17, -0.17, 0.25), (0.17, 0.2, 0.27))], merge=4); k.add("violet", (V, F), VIOLET, "body", fuse=False, surface="shell")
    ice(k, "hull", [(x * s, y, z) for s in (1, -1) for x, y, z in ((0.215, -0.16, 0.318), (0.23, 0.02, 0.33), (0.2, 0.2, 0.36), (0.13, -0.14, 0.19), (0.15, 0.04, 0.175), (0.12, 0.2, 0.2), (0.08, -0.2, 0.24))], "body")
    # the plates of the back, from the brow to the peak behind
    floe(k, "floe0", [(-0.25, -0.13), (-0.215, -0.215), (-0.1, -0.235), (0.02, -0.255), (0.14, -0.225), (0.235, -0.205), (0.27, -0.12), (0.12, -0.105), (-0.02, -0.12), (-0.14, -0.098)], 0.402, 0.075, 0.16)
    floe(k, "floe1", [(-0.275, 0.03), (-0.285, -0.055), (-0.255, -0.118), (-0.14, -0.083), (-0.02, -0.105), (0.12, -0.09), (0.272, -0.105), (0.3, -0.02), (0.27, 0.05), (0.13, 0.058), (0.0, 0.036), (-0.13, 0.052)], 0.436, 0.09, 0.16)
    floe(k, "floe2", [(-0.215, 0.165), (-0.262, 0.1), (-0.265, 0.044), (-0.13, 0.066), (0.0, 0.05), (0.13, 0.072), (0.262, 0.064), (0.245, 0.14), (0.19, 0.18), (0.08, 0.166), (-0.05, 0.182)], 0.456, 0.1, 0.18)
    floe(k, "floe3", [(-0.12, 0.262), (-0.2, 0.225), (-0.205, 0.178), (-0.05, 0.195), (0.08, 0.18), (0.18, 0.192), (0.165, 0.245), (0.05, 0.29), (-0.03, 0.3)], 0.47, 0.1, 0.24)
    for i, (L, z, sl) in enumerate((([(-0.255, -0.118), (-0.14, -0.083), (-0.02, -0.105), (0.12, -0.09), (0.272, -0.105)], 0.436, 0.16), ([(-0.265, 0.044), (-0.13, 0.066), (0.0, 0.05), (0.13, 0.072), (0.262, 0.064)], 0.456, 0.18), ([(-0.205, 0.178), (-0.05, 0.195), (0.08, 0.18), (0.18, 0.192)], 0.47, 0.24))):
        for j, (p, q) in enumerate(zip(L, L[1:])):
            V, F = hull([(x * 0.955, y + e, z + sl * y + h) for x, y in (p, q) for e, h in ((-0.009, -0.021), (-0.012, -0.07), (0.03, -0.021), (0.03, -0.07))], merge=4); k.add(f"rift{i}{j}", (V, F), VIOLET if j % 2 == 0 else "#8C68AE", "body", fuse=False, surface="shell")
    ice(k, "rump", [(-0.2, 0.2, 0.41), (0.2, 0.2, 0.41), (0.17, 0.262, 0.4), (-0.17, 0.262, 0.4), (0.16, 0.262, 0.31), (-0.15, 0.266, 0.3), (0.13, 0.22, 0.21), (-0.13, 0.22, 0.2), (0.0, 0.285, 0.36), (0.02, 0.27, 0.27), (0.21, 0.12, 0.34), (-0.21, 0.12, 0.34)], "body")
    ice(k, "peak", [(-0.12, 0.2, 0.505), (0.1, 0.2, 0.505), (0.075, 0.262, 0.52), (-0.09, 0.265, 0.52), (-0.02, 0.236, 0.578), (0.03, 0.228, 0.55)], "body")
    # the legs: a facet of a knee, a violet cuff, a flared foot with its claws
    for n, x, y, dx, dy, s in (("legR", 0.17, -0.12, 0.026, -0.03, 1.0), ("legL", -0.17, -0.12, -0.026, -0.035, 1.0), ("hindR", 0.165, 0.14, 0.026, 0.02, 0.95), ("hindL", -0.165, 0.14, -0.026, 0.02, 0.95)):
        ring = lambda cx, cy, z, r, a0=0.2, m=7: [(cx + r * math.cos(a0 + 2 * math.pi * i / m), cy + r * math.sin(a0 + 2 * math.pi * i / m), z) for i in range(m)]
        ice(k, "knee" + n, ring(x, y, 0.27, 0.07 * s) + ring(x + dx * 0.5, y + dy * 0.5, 0.21, 0.079 * s, 0.5) + ring(x + dx * 0.7, y + dy * 0.7, 0.15, 0.055 * s), n); V, F = hull(ring(x + dx * 0.72, y + dy * 0.72, 0.158, 0.06 * s) + ring(x + dx * 0.76, y + dy * 0.76, 0.137, 0.062 * s), merge=4); k.add("cuff" + n, (V, F), VIOLET, n, fuse=False, surface="shell")
        cx, cy = x + dx, y + dy; V, F = hull(ring(x + dx * 0.76, y + dy * 0.76, 0.137, 0.05 * s) + ring(cx, cy, 0.018, 0.066 * s), merge=4); k.add("sole" + n, (V, F), VIOLETDK, n, fuse=False, surface="shell")
        for i in range(6):                                                           # staves of ice down the foot, violet between them
            a = -math.pi / 2 + 2 * math.pi * i / 6; w = 0.4; T, U = (x + dx * 0.76, y + dy * 0.76), (cx, cy)
            P = [(T[0] + r * math.cos(a + t), T[1] + r * math.sin(a + t), 0.14) for r in (0.045 * s, 0.063 * s) for t in (-w, w)] + [(U[0] + r * math.cos(a + t), U[1] + r * math.sin(a + t), z) for r, z in ((0.06 * s, 0.004), (0.083 * s, 0.022)) for t in (-w * 0.92, w * 0.92)] + [(U[0] + 0.075 * s * math.cos(a), U[1] + 0.075 * s * math.sin(a), 0.0)]; ice(k, f"stave{n}{i}", P, n)
    # the head: a plough of ice, split on the brow, the jagged jaw, the tusks
    HEAD = [(0.0, -0.405, 0.2), (0.0, -0.4, 0.176), (0.085, -0.3, 0.25), (-0.085, -0.3, 0.25), (0.116, -0.25, 0.225), (-0.116, -0.25, 0.225), (0.0, -0.3, 0.282), (0.05, -0.2, 0.3), (-0.05, -0.2, 0.3), (0.1, -0.19, 0.255), (-0.1, -0.19, 0.255), (0.095, -0.28, 0.15), (-0.095, -0.28, 0.15), (0.09, -0.19, 0.15), (-0.09, -0.19, 0.15)]
    HV, HF = ice(k, "head", HEAD, "head"); ice(k, "crown", [(0.0, -0.418, 0.21), (0.062, -0.33, 0.262), (-0.062, -0.33, 0.262), (0.108, -0.262, 0.252), (-0.108, -0.262, 0.252), (0.075, -0.2, 0.312), (-0.075, -0.2, 0.312), (0.0, -0.3, 0.3), (0.0, -0.19, 0.325), (0.098, -0.2, 0.275), (-0.098, -0.2, 0.275)], "head"); V, F = hull([(x * s, y + 0.03, z) for s in (1, -1) for x, y, z in ((0.009, -0.412, 0.196), (0.112, -0.268, 0.236), (0.112, -0.262, 0.248), (0.009, -0.412, 0.208), (0.08, -0.2, 0.25))], merge=4); k.add("seam", (V, F), VIOLET, "head", fuse=False, surface="shell")
    for i, (x, y, z, r, h) in enumerate(((0.0, -0.385, 0.182, 0.024, 0.05), (0.036, -0.362, 0.178, 0.022, 0.062), (-0.036, -0.362, 0.178, 0.022, 0.062), (0.064, -0.33, 0.176, 0.021, 0.05), (-0.064, -0.33, 0.176, 0.021, 0.05), (0.02, -0.34, 0.17, 0.022, 0.055), (-0.02, -0.34, 0.17, 0.022, 0.055), (0.088, -0.298, 0.17, 0.02, 0.054), (-0.088, -0.298, 0.17, 0.02, 0.054))):
        ice(k, f"fang{i}", [(x + r * math.cos(a), y + r * math.sin(a), z) for a in (0.3, 1.9, 3.5, 5.0)] + [(x, y, z - h)], "head")
    for s in (1, -1):
        ice(k, f"tusk{s}", [(0.104 * s, -0.262, 0.232), (0.128 * s, -0.24, 0.242), (0.098 * s, -0.226, 0.236), (0.132 * s, -0.27, 0.19), (0.152 * s, -0.246, 0.186), (0.128 * s, -0.232, 0.18), (0.13 * s, -0.27, 0.105)], "head", lo="#C9D8E6", mid=TUSK, hi="#FFFFFF")
    # the eyes, on dark plates of the fused core that lie on the cheeks
    shell = BVHTree.FromPolygons([tuple(v) for v in HV], HF); where = []
    for s in (1, -1):
        d = unit(0.82 * s, -0.56, 0.12); p, m, _, _ = shell.ray_cast(Vector(np.array([0.062 * s, -0.288, 0.206]) + d * 0.3), Vector(-d)); p, m = np.array(p), unit(*m); x_ = unit(*np.cross((0, 0, 1.0), m)); y_ = np.cross(m, x_); S = ell((0, 0, 0), (0.034, 0.0195, 0.0105), sub=5); b.add(f"socket{s}", (p + S[0][:, :1] * x_ + S[0][:, 1:2] * y_ + S[0][:, 2:3] * m, S[1]), SOCKET, "head"); where.append((p + m * 0.0105, m))
    ob = b.build(voxel=0.0055, smooth=4, band=0.004, wband=0.03); EYE = [(-1.0, -0.6), (-0.4, 0.05), (0.3, 0.5), (1.0, 0.85), (0.95, 0.0), (0.4, -0.7), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb(EMBER), (len(u), 1)); r = np.hypot((u - 0.05) / 0.9, (v + 0.05) / 0.8); c = c + (srgb("#F8D060") - c) * np.clip(1 - 1.4 * r, 0, 1)[:, None]; c[np.hypot((u - 0.02) / 0.15, (v + 0.08) / 0.34) < 1] = srgb(INK); return c
    D.eyes5(b, k.name, where, (0.029, 0.0165), EYE, look, SOCKET, ICELT, rim=INK, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    avalugg(*args())
