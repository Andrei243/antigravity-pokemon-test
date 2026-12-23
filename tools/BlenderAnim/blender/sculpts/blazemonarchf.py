# The female Blazemonarch: the lioness. The male's script (blazemonarch.py, untouched) without his mane: no locks round
# her neck, her breast or her cheeks, so that her tan neck and chest are bare, and no rank of dark points behind the
# crown; in its place, as Pyroar's female has, one long lock of flame that rises at the brow behind the crown, goes over
# her head and falls down her back like a cape to beyond the rump, gold down its middle, orange and then dark red to its
# edges. The crown's own points are LOW of his. Body, face, eyes, gem, gold bands and the tail's flame are his.
#   blender --background --factory-startup --python sculpts/blazemonarchf.py -- <the export's Blazemonarch+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, spline, smoothstep, inside, outward, unit, sibling, args

bm = sibling("blazemonarch")
share = sibling("carillone").share
LOW = 0.5
COAT, CREAM, BELLY, RED, DEEP, ORANGE, AMBER, GOLD = bm.COAT, bm.CREAM, bm.BELLY, bm.RED, bm.DEEP, bm.ORANGE, bm.AMBER, bm.GOLD
his_body, his_face, his_crown, his_tail, his_tongue = bm.add_body, bm.add_face, bm.add_crown, bm.add_tail, bm.tongue

# ==== the lock: its middle line, half its width, and how far its edges fall under its middle (a share of that width) ====
LINE = [(0, -0.405, 0.742), (0, -0.385, 0.800), (0, -0.320, 0.838), (0, -0.225, 0.815), (0, -0.125, 0.725), (0, -0.02, 0.640), (0.004, 0.09, 0.606), (0.014, 0.20, 0.606), (0.030, 0.30, 0.612), (0.052, 0.39, 0.640), (0.075, 0.455, 0.690)]
HALF = [0.046, 0.062, 0.078, 0.096, 0.122, 0.146, 0.156, 0.150, 0.124, 0.084, 0.050]
FALL = [0.25, 0.3, 0.4, 0.5, 0.6, 0.66, 0.66, 0.6, 0.5, 0.4, 0.3]
N = 90
P_ = spline([np.array(p, float) for p in LINE], n=N); _t = np.linspace(0, len(LINE) - 1, N)
W_, F_ = np.interp(_t, np.arange(len(LINE)), HALF), np.interp(_t, np.arange(len(LINE)), FALL)
T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
X_ = np.stack([-T_[:, 1], T_[:, 0], np.zeros(N)], 1); X_ = np.where(np.abs(T_[:, 1:2]) < 0.2, np.array([[1.0, 0, 0]]), X_); X_ *= np.sign(X_[:, :1]); X_ /= np.linalg.norm(X_, axis=1, keepdims=True)
U_ = np.cross(X_, T_)                                                      # up off the back


def strand(b, name, q, s0, s1, wide, thick, stops, over=0.0, wave=0.0, ph=0.0, flick=0.0, n=34, seg=10):
    """One tress of the lock: q across it (-1 to 1), from s0 to s1 along it, wide a share of the lock's half width at each
    place, tapering to a point; over lifts it off the lock, flick throws its end outward."""
    s = np.linspace(s0, s1, n); i = s * (N - 1); at = lambda A: np.stack([np.interp(i, np.arange(N), A[:, j]) for j in range(3)], 1)
    P, X, U = at(P_), at(X_), at(U_); W, F = np.interp(i, np.arange(N), W_), np.interp(i, np.arange(N), F_); t = np.linspace(0, 1, n)
    o = q + wave * np.sin(2 * math.pi * 1.4 * t + ph) + flick * smoothstep(0.7, 1.0, t) * np.sign(q if q else 1)
    C = P + X * (o * W)[:, None] + U * (over - F * o * o * W + 0.35 * abs(flick) * W * smoothstep(0.75, 1, t))[:, None]
    E = X - U * (2 * F * o)[:, None]; E /= np.linalg.norm(E, axis=1, keepdims=True); M = np.cross(np.gradient(C, axis=0), E); M /= np.linalg.norm(M, axis=1, keepdims=True)
    k = np.interp(t, [0, 0.08, 0.5, 0.8, 0.93, 1], [0.35, 0.85, 1.0, 0.8, 0.42, 0.02]); a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    R = C[:, None] + E[:, None] * (np.cos(a)[None] * (wide * W * k)[:, None])[..., None] + M[:, None] * (np.sin(a)[None] * (thick * np.maximum(k, 0.1) ** 0.6 * (t < 0.999) + 0.0008)[:, None])[..., None]
    V = np.vstack([R.reshape(-1, 3), C[:1], C[-1:]]); m = n * seg
    Q = [[r * seg + j, r * seg + (j + 1) % seg, (r + 1) * seg + (j + 1) % seg, (r + 1) * seg + j] for r in range(n - 1) for j in range(seg)] + [[m, (j + 1) % seg, j] for j in range(seg)] + [[m + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    b.add(name, outward((V, Q)), None, "body", tint=bm.ramp(np.concatenate([np.repeat(t, seg), [0, 1]]), stops), fuse=False, surface="fur")


def add_lock(b):
    gold = [(0, AMBER), (0.12, GOLD), (0.7, GOLD), (0.9, AMBER), (1, ORANGE)]; hot = [(0, RED), (0.15, ORANGE), (0.6, "#CC5A2E"), (0.85, AMBER), (1, GOLD)]
    red = [(0, DEEP), (0.3, RED), (0.7, "#A02E2A"), (0.9, ORANGE), (1, AMBER)]; dark = [(0, DEEP), (0.6, "#84222A"), (0.88, RED), (1, ORANGE)]
    strand(b, "lockcore", 0.0, 0.0, 0.93, 0.86, 0.022, dark, over=-0.012, seg=16)
    for i, (q, s0, s1, w, st, ov, wv, fl) in enumerate((
            (0.0, 0.0, 1.0, 0.23, gold, 0.014, 0.03, 0.0),
            (0.33, 0.01, 0.95, 0.24, hot, 0.010, 0.035, 0.12), (-0.33, 0.01, 0.97, 0.24, hot, 0.010, 0.035, 0.12),
            (0.64, 0.03, 0.88, 0.25, red, 0.006, 0.03, 0.30), (-0.64, 0.03, 0.91, 0.25, red, 0.006, 0.03, 0.30),
            (0.92, 0.12, 0.72, 0.22, red, 0.004, 0.025, 0.34), (-0.92, 0.12, 0.75, 0.22, red, 0.004, 0.025, 0.34),
            # the lower tresses at its edges, that leave it one behind the other
            (0.94, 0.26, 0.56, 0.20, dark, -0.002, 0.02, 0.10), (-0.94, 0.26, 0.58, 0.20, dark, -0.002, 0.02, 0.10),
            (0.84, 0.50, 0.99, 0.22, dark, -0.004, 0.02, 0.42), (-0.84, 0.50, 0.96, 0.22, dark, -0.004, 0.02, 0.42),
            (0.48, 0.34, 0.80, 0.12, gold, 0.018, 0.05, 0.1), (-0.48, 0.30, 0.76, 0.12, gold, 0.018, 0.05, 0.1))):
        strand(b, f"lock{i}", q, s0, s1, w, 0.0175, st, over=ov, wave=wv, ph=1.7 * i, flick=fl)


# ==== the bare neck and head his mane hid ========================================================================================
def add_body(b):
    red, bm.RED = bm.RED, COAT                                             # his throat, red under the mane, is of her coat
    his_body(b); bm.RED = red
    b.add("neck", tube([(0, -0.10, 0.455), (0, -0.185, 0.525), (0, -0.262, 0.600), (0, -0.318, 0.655)], [0.128, 0.116, 0.098, 0.082]), COAT, "head")
    b.add("bust", ell((0, -0.225, 0.445), (0.106, 0.098, 0.115)), COAT, "body")
    b.add("cheekf", ell(bm.H + (0.066, 0.012, -0.035), (0.045, 0.06, 0.055)), COAT, "head", mirror=True)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.060 - 0.25 * np.clip(P[:, 2] - 0.45, 0, 1) + 0.010 * np.sin(P[:, 2] * 70), 0.012) * inside(P[:, 1] + 0.225 + 0.55 * np.clip(P[:, 2] - 0.42, 0, 1), 0.012) * (P[:, 2] > 0.36) * inside(P[:, 2] - 0.60, 0.01), BELLY, on=["bust", "chest", "neck", "throat"])


def add_face(b, tree):
    his_face(b, tree)
    lick = bm.lick
    for s in (1, -1):                                                      # a lioness's short cheek fur, in the coat's own tan
        for i, (x, y, z, L, w, dx) in enumerate(((0.080, -0.385, 0.625, 0.060, 0.050, 0.25), (0.101, -0.352, 0.648, 0.070, 0.054, 0.45), (0.105, -0.330, 0.682, 0.066, 0.048, 0.70))):
            p = np.array(tree.find_nearest(bm.Vector((x * s, y, z)))[0]); d = unit(dx * s, 0.12, -1)
            b.add(f"cheekfur{s}{i}", lick([p - d * 0.028, p, p + d * L * 0.55, p + d * L], [w * 0.42, w * 0.55, w * 0.42, 0.0015], (0.4 * s, -1, 0), 0.5), COAT, "head", fuse=False)
    for i, (x, z, L, w) in enumerate(((0.0, 0.392, 0.085, 0.048), (0.036, 0.410, 0.066, 0.040), (-0.036, 0.410, 0.066, 0.040))):    # and a point of it on the breast
        hit = tree.ray_cast(bm.Vector((x, -0.8, z)), bm.Vector((0, 1, 0)))[0]; p = np.array(hit) + (0, 0.004, 0)
        b.add(f"breast{i}", lick([p + (0, 0.004, 0.03), p, p + (x * 0.3, 0.0, -L * 0.55), p + (x * 0.2, 0.012, -L)], [w * 0.4, w * 0.55, w * 0.42, 0.0015], (0, -1, 0.1), 0.45), BELLY, "body", fuse=False)


def add_crown(b):
    def low(b_, name, pts, radii, stops, bone, **kw):
        if name.startswith("back"):                                        # the dark rank behind is his mane's
            return
        p = [np.array(q, float) for q in pts]; o = p[0] if name.startswith("point") else low.o
        low.o = o; his_tongue(b_, name, [o + (q - o) * LOW for q in p], [r * 0.82 for r in radii], stops, bone, **kw)
    low.o = None; bm.tongue = low; his_crown(b); bm.tongue = his_tongue


def add_tail(b):
    his_tail(b); add_lock(b); LAID.append([p for p in b.k.parts if not p["fuse"]])


LAID = []


def share_lock(b, *_):
    """In place of his mane: the lock follows the head at the brow and the body down the back, its turn eased along the neck."""
    import bpy
    ob = next(o for o in bpy.data.objects if o.type == "MESH" and o.name == b.k.name)
    head = lambda V: smoothstep(-0.10, -0.30, V[:, 1]); share(b, ob, LAID[0], ("lock",), {"head": head, "body": lambda V: 1 - head(V)})


if __name__ == "__main__":
    bm.add_body, bm.add_face, bm.add_crown, bm.add_tail, bm.add_mane = add_body, add_face, add_crown, add_tail, share_lock
    bm.blazemonarch(*args())
