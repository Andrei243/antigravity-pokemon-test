# Majesthound (No. 2676 of our own, grown from Furfrou) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/majesthound.py -- <the export's Majesthound.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2676-Majesthound.jpg): Furfrou's coat never cut again: a tall slim
# hound on bare pale legs under a mantle of cream fur that hangs in long locks from its neck and shoulders and trails on
# the ground behind it, long silken ears, a narrow white face with pale gold eyes, a tail like a feather; and what a
# player must see first, the plume of fur that stands on its head like a guardsman's and falls down its nape. Everything
# is measured in the model's own height, plume and all.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

ex = sibling("excavabbit")
Bird, ramp, eyes_of, lick, so = ex.Bird, ex.ramp, ex.eyes_of, ex.lick, ex.so
Fur = sibling("dambarel").Fur
plume = sibling("chinchillux").plume
cling = sibling("prismaria").cling

CREAM, LIGHT, SHADE, DEEP = "#E2DBCD", "#F3F0E9", "#C7BDAC", "#ABA191"
SKIN, SKINSH, FACE, NOSE, INK, CLAW = "#D6D2CE", "#B2ABA7", "#EBE7E0", "#8A7A6C", "#33291F", "#8C7F72"
COAT = [(0, CREAM), (0.4, "#E4DDD0"), (0.75, "#ECE8DE"), (1, LIGHT)]; COOL = [(0, CREAM), (0.4, "#D7CFBF"), (0.8, "#E3DCCF"), (1, "#EFECE3")]
X, FY, HY = 0.078, -0.174, 0.206
H, HR, BIG = np.array([0, -0.232, 0.786]), np.array([0.064, 0.076, 0.061]), 1.17


def add_body(b):
    b.add("chest", ell((0, -0.13, 0.47), (0.125, 0.14, 0.165)), CREAM, "body")
    b.add("barrel", ell((0, 0.03, 0.475), (0.115, 0.19, 0.128)), CREAM, "body")
    b.add("rump", ell((0, 0.155, 0.48), (0.12, 0.12, 0.128)), CREAM, "body")
    b.add("neck", tube([(0, -0.14, 0.52), (0, -0.18, 0.64), (0, -0.205, 0.75)], [0.12, 0.094, 0.07]), CREAM, "head")
    b.add("ruff", ell((0, -0.185, 0.575), (0.118, 0.105, 0.12)), CREAM, "body")
    # the legs, bare from the elbow and the stifle down, bent as a hound's are
    b.add("shoulder", ell((X - 0.006, FY + 0.012, 0.385), (0.062, 0.078, 0.11)), CREAM, "leg{s}", mirror=True)
    b.add("fore", tube([(X, FY - 0.004, 0.36), (X + 0.004, FY + 0.022, 0.25), (X + 0.005, FY + 0.01, 0.17), (X + 0.009, FY + 0.012, 0.1), (X + 0.01, FY - 0.004, 0.045)], [0.054, 0.046, 0.042, 0.037, 0.039]), SKIN, "leg{s}", mirror=True)
    b.add("thigh", ell((X - 0.004, HY - 0.018, 0.4), (0.067, 0.1, 0.13), rot=(16, 0, 0)), CREAM, "hind{s}", mirror=True)
    b.add("hind", tube([(X, HY - 0.036, 0.34), (X + 0.004, HY + 0.01, 0.255), (X + 0.005, HY + 0.05, 0.18), (X + 0.006, HY + 0.034, 0.1), (X + 0.008, HY + 0.008, 0.042)], [0.07, 0.049, 0.036, 0.033, 0.034]), SKIN, "hind{s}", mirror=True)
    for nm, bone, y in (("paw", "leg{s}", FY - 0.026), ("hpaw", "hind{s}", HY - 0.014)):
        b.add(nm, ell((X + 0.008, y, 0.027), (0.039, 0.05, 0.027)), SKIN, bone, mirror=True)
        for i, x in enumerate((-0.026, -0.009, 0.009, 0.026)):
            t = np.array([X + 0.009 + x, y - 0.043 + 16 * x * x, 0.022]); b.add(f"{nm}toe{i}", ell(t, (0.0118, 0.024, 0.0205), sub=3), SKIN, bone, mirror=True)
            b.add(f"{nm}claw{i}", lick([t + (0, -0.016, 0.0), t + (0, -0.028, -0.004), t + (0, -0.034, -0.016)], [0.0075, 0.0065, 0.001], (1, 0, 0), 0.9), CLAW, bone, fuse=False, mirror=True, surface="shell")
    legs = ["fore", "hind", "paw", "hpaw"]
    b.paint(lambda P: 0.55 * smoothstep(0.24, 0.34, P[:, 2]), SKINSH, on=legs)
    b.paint(lambda P: 0.4 * inside(np.abs(P[:, 0]) - X + 0.012, 0.014) * (P[:, 2] < 0.33), SKINSH, on=legs)
    b.paint(lambda P: 0.6 * smoothstep(0.42, 0.34, P[:, 2]), DEEP, on=["barrel", "chest"])

def add_head(b):
    # narrow, the brow running straight into a long muzzle
    q = lambda *p: H + np.array(p)
    b.add("skull", ell(H, HR), FACE, "head")
    b.add("snout", tube([q(0, -0.03, 0.0), q(0, -0.09, -0.017), q(0, -0.15, -0.037)], [0.05, 0.036, 0.0255]), FACE, "head")
    b.add("jaw", tube([q(0, 0.0, -0.036), q(0, -0.07, -0.043), q(0, -0.134, -0.052)], [0.038, 0.027, 0.018]), FACE, "head")
    b.add("cheek", ell(q(0.036, -0.02, -0.018), (0.032, 0.044, 0.032)), FACE, "head", mirror=True)
    for p in b.k.parts:                                                          # a small head on a tall body, made larger about its middle
        if p["name"].startswith(("skull", "snout", "jaw", "cheek")):
            p["V"] = b.out(H + (b.back(p["V"]) - H) * BIG)
    b.paint(lambda P: 0.65 * inside(P[:, 2] - H[2] + 0.052 * BIG - 0.1 * (P[:, 1] - H[1]), 0.006) * (P[:, 1] < H[1] + 0.03), SKINSH, on=["jaw", "snout"])


EYE, EYEN = H + np.array([0.047, -0.048, 0.015]) * BIG, (0.66, -0.74, 0.12)


def add_face(b, tree):
    q = lambda *p: H + np.array(p) * BIG; land = lambda p: np.array(tree.find_nearest(Vector(q(*p)))[0])
    b.add("nose", ell(q(0, -0.174, -0.032), (0.0245, 0.0205, 0.02), sub=3), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(q(0.0105 * s, -0.187, -0.033), (0.0062, 0.0062, 0.005), sub=2), "#4A3D34", "head", fuse=False, surface="skin")
        L = [(0.004 * s, -0.172, -0.053), (0.02 * s, -0.14, -0.05), (0.03 * s, -0.1, -0.043), (0.042 * s, -0.062, -0.034)]
        b.add(f"mouth{s}", outward(tube(spline([land(p) for p in L], n=12), np.interp(np.linspace(0, 1, 12), [0, 0.6, 0.9, 1], [0.0026, 0.0034, 0.0048, 0.0015]), seg=6, per=1)), "#4C3E34", "head", fuse=False, surface="skin")
        g = so.Face(tree, q(0.032, -0.055, 0.047), (0.4, -0.75, 0.55), s); b.add(f"spot{s}", so.cutout(g.at, so.oval(0.0125, 0.0085), 0.002, 0.007, 0.01), "#D0C5B0", "head", fuse=False)


def add_ears(b):
    """Long silken ears: a flat mass of locks from the temple to under the jaw, on the outer side of the neck."""
    for i, (x0, y0, x1, y1, l, w, st) in enumerate(((0.052, -0.215, 0.118, -0.235, 0.225, 0.04, COOL), (0.05, -0.18, 0.13, -0.18, 0.25, 0.046, COAT), (0.046, -0.15, 0.118, -0.125, 0.225, 0.042, COOL), (0.056, -0.2, 0.142, -0.205, 0.195, 0.04, COAT), (0.056, -0.165, 0.142, -0.155, 0.185, 0.038, COAT))):
        p = np.array([x0, y0, 0.836 - 0.004 * i]); e = np.array([x1, y1, 0.838 - l])
        P = [p, np.array([x0 * 0.4 + x1 * 0.6, y0 * 0.6 + y1 * 0.4, 0.822]), np.array([x1 * 0.99, y1, 0.838 - l * 0.42]), np.array([x1 * 1.0, y1 - 0.004, 0.838 - l * 0.78]), e + (0.012, -0.008, -0.02)]
        V, F = lick(P, [w * 0.45, w * 0.85, w, w * 0.62, 0.0015], (1, -0.25, 0.1), 0.5); k = np.clip((0.838 - V[:, 2]) / l, 0, 1); b.add(f"ear{i}", (V, F), None, "ear{s}", tint=ramp(k, st), fuse=False, mirror=True)


def tress(b, name, pts, wide, thick, bone, stops=COAT, ridges=5, face=(0, -1, 0.2), n=30, m=30, seed=0.0, deep=0.13, tone=1.0, mirror=False):
    """A thick lock of combed hair along a curve: wide and thick half its size at each point (nought draws it to a point),
    ridges the strands that run down it, darker in the furrows between them; stops its colours along it."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); f = lambda q: np.maximum(np.interp(t, np.linspace(0, 1, len(q)), q), 0.0012); w, h = f(wide), f(thick)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); p = ridges * a[None] + 0.8 * np.sin(2 * a[None] + 3 * t[:, None] + seed) + 1.6 * t[:, None] + seed; r = np.abs(np.cos(p / 2)) ** 0.8; g = 1 - deep + deep * 1.3 * r
    V, F = ex.solid(L[:, None] + A[:, None] * (np.cos(a)[None] * w[:, None] * g)[..., None] + B[:, None] * (np.sin(a)[None] * h[:, None] * g)[..., None])
    C = ramp(np.repeat(t, m), stops) * (0.86 + 0.17 * r.ravel())[:, None]; C = np.vstack([C, C[:1], C[-1:]]) * tone
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="hair", mirror=mirror)


def add_plume(b):
    """The plume: combed hair that rises from the brow, rolls back over the head and falls down the nape, and before it a
    quiff that stands up and curls forward at its points."""
    b.add("pcore", ell((0, -0.13, 0.885), (0.07, 0.09, 0.07)), "#D4CBBB", "head", fuse=False); b.add("pcore2", ell((0, -0.065, 0.83), (0.066, 0.06, 0.085)), "#D4CBBB", "head", fuse=False)
    st = [(0, "#D4CBBB"), (0.3, "#E7E1D5"), (0.6, "#EEEBE2"), (1, "#F5F2EC")]; dk = [(0, "#C9C0AE"), (0.35, "#DBD3C4"), (0.7, "#E4DED1"), (1, "#EFECE3")]
    for i, (x, top, end, y1, w, s) in enumerate(((0.0, 1.0, 0.665, 0.03, 0.044, 0), (0.042, 0.99, 0.7, 0.034, 0.042, 1), (-0.042, 0.992, 0.69, 0.036, 0.042, 1), (0.078, 0.955, 0.72, 0.012, 0.038, 0), (-0.078, 0.955, 0.715, 0.014, 0.038, 0), (0.022, 0.975, 0.73, 0.06, 0.036, 1), (-0.024, 0.975, 0.745, 0.062, 0.036, 0))):
        k = top - 0.03; g = 1 if x > 0 else -1 if x < 0 else 0
        P = [(x * 0.35, -0.235, 0.835), (x * 0.85, -0.215, 0.835 + (k - 0.835) * 0.72), (x * 1.0, -0.15, k), (x * 1.08, -0.075, k - 0.012), (x * 1.1, y1 - 0.045, 0.875), (x * 0.95, y1 - 0.02, (0.875 + end) / 2), (x * 0.75 + 0.01 * g, y1 + 0.032, end)]
        tress(b, f"roll{i}", P, [w * 0.6, w, w * 1.1, w * 1.1, w, w * 0.72, 0], [w * 0.5, w * 0.8, w * 0.85, w * 0.8, w * 0.7, w * 0.5, 0], "head", stops=dk if s else st, face=(0.4 * g, -0.4, 1), seed=i * 1.3, ridges=5)
    for i, (x, lx, z1, dy, w, s) in enumerate(((0.0, 0.012, 1.03, 0.0, 0.036, 0), (0.034, 0.075, 1.005, 0.012, 0.034, 1), (-0.032, -0.055, 1.012, 0.012, 0.034, 1), (0.056, 0.098, 0.985, 0.03, 0.031, 0), (-0.056, -0.086, 0.99, 0.03, 0.031, 0))):      # the quiff
        P = [(x * 0.7, -0.248 + dy * 0.6, 0.832), (x * 0.95, -0.252 + dy, 0.832 + (z1 - 0.832) * 0.35), (x * 0.5 + lx * 0.5, -0.24 + dy, 0.832 + (z1 - 0.832) * 0.68), (lx * 0.9, -0.262 + dy, z1 - 0.02), (lx * 1.15, -0.3 + dy, z1)]
        tress(b, f"quiff{i}", P, [w * 0.72, w * 1.05, w, w * 0.55, 0], [w * 0.55, w * 0.8, w * 0.75, w * 0.42, 0], "head", stops=dk if s else st, face=(0.2, -1, 0.3), seed=i * 2.1, ridges=4, n=24)
    for i, (x, y, z, dx, dy, dz, l) in enumerate(((0.06, 0.0, 0.9, 0.3, 0.9, -0.6, 0.08), (-0.055, 0.002, 0.89, -0.3, 0.9, -0.6, 0.08))):      # points that leave its outline
        p, d = np.array([x, y, z]), unit(dx, dy, dz); b.add(f"wisp{i}", lick([p - d * l * 0.5 - (0, 0, 0.018), p - (0, 0, 0.006), p + d * l * 0.5, p + d * l], [0.018, 0.022, 0.015, 0.0015], (-dz, 0, dx + 0.01) if abs(dx) > 0.2 else (1, 0, 0), 0.7), "#ECE9E0", "head", fuse=False)


def add_coat(b, tree):
    F = Fur(b, tree); n = 0
    def put(p, way, L, w, bone="body", st=None, **kw):
        nonlocal n
        F.tuft("coat", p, way, L * (1 + 0.14 * math.sin(n * 2.3)), w * 1.25, st or (COAT if n % 3 else COOL), bone, **{**dict(flick=0.014, bend=0.5 * math.sin(n * 1.7), stem=0.9, thick=0.22, sink=0.018, n=9), **kw}); n += 1
    # the shag of the belly, the elbows and the thighs, hanging a little, lying close
    for i, y in enumerate(np.linspace(-0.09, 0.09, 5)):
        for s in (1, -1):
            put((s * 0.1, y, 0.4), (-0.12 * s, 0.25, -1), 0.19, 0.064, st=COOL, flick=0.012)
    for s in (1, -1):
        for x, y, z, L in ((0.15, -0.19, 0.38, 0.17), (0.15, -0.13, 0.4, 0.18), (0.12, -0.25, 0.4, 0.17)):
            put((s * x, y, z), (0, 0.12, -1), L, 0.062, "body", flick=0.014)
        for x, y, z, L in ((0.16, 0.16, 0.45, 0.17), (0.16, 0.22, 0.44, 0.17), (0.15, 0.1, 0.46, 0.15), (0.16, 0.19, 0.53, 0.18), (0.16, 0.12, 0.55, 0.17), (0.15, 0.25, 0.51, 0.18)):
            put((s * x, y, z), (0, 0.42, -1), L, 0.066, "body", flick=0.016)
    # the back and the flanks
    for r, (y, c, L) in enumerate(((0.14, 5, 0.2), (0.07, 5, 0.22), (0.0, 6, 0.22))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; a = u * 1.45; put((math.sin(a) * 0.2, y, 0.48 + math.cos(a) * 0.2), (u * 0.5, 1, -0.55 * abs(u)), L, 0.068)
    # the mantle: three tiers of long locks round the neck, sweeping down and back over the shoulders, down before
    for r, (z, R, c, L, w, y0) in enumerate(((0.46, 0.17, 12, 0.22, 0.066, -0.13), (0.53, 0.17, 13, 0.25, 0.066, -0.16), (0.6, 0.15, 13, 0.25, 0.062, -0.18), (0.67, 0.13, 11, 0.23, 0.056, -0.19), (0.735, 0.1, 8, 0.2, 0.05, -0.2))):
        for i in range(c):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / c; o = np.array([math.sin(a), -math.cos(a), 0]); back = 0.5 - 0.5 * math.cos(a)
            put(np.array([0, y0, z]) + o * R, o * 0.3 + np.array([0, 0.9 * back, -1 + 0.55 * back]), L, w, "body" if r < 3 else "head", flick=0.045 if back > 0.15 else 0.02)


def add_train(b):
    """The mantle's train: one wide fall of fur from the croup, down behind the hind legs and out along the ground, drawn
    into long strands that part at its end."""
    rs = np.random.RandomState(76); nu, nv = 97, 26; m = 15; ku = np.linspace(0, 1, m); ku[1:-1] += rs.uniform(-0.2, 0.2, m - 2) / m; kv = np.where(np.arange(m) % 2 == 0, 0.86 + 0.06 * rs.rand(m), 0.97 + 0.03 * rs.rand(m)); kv[0] = kv[-1] = 0.72
    path = np.array([(0.12, 0.6), (0.2, 0.585), (0.275, 0.51), (0.318, 0.38), (0.35, 0.23), (0.4, 0.1), (0.475, 0.042), (0.56, 0.026)]); L = spline([(0, *p) for p in path], n=80)[:, 1:]
    def at(u, v):
        w = np.clip(v * np.interp(u, ku, kv), 0, 1); y, z = (np.interp(w * 79, np.arange(80), L[:, i]) for i in (0, 1)); q = u * 2 - 1
        half = np.interp(w, [0, 0.15, 0.35, 0.6, 0.85, 1], [0.05, 0.1, 0.142, 0.168, 0.185, 0.17]); wrap = np.interp(w, [0, 0.2, 0.45, 0.75, 1], [0.03, 0.12, 0.13, 0.09, 0.02])
        ridge = 0.0095 * np.sin(q * 13 + 2.2 * np.sin(w * 3 + q * 2)) * np.interp(w, [0, 0.25, 1], [0.2, 1, 1]) + 0.005 * np.sin(q * 29 + 5 * w)
        x = np.sin(q * 1.25) / math.sin(1.25) * half - 0.05 * w ** 2; y = y - wrap * q ** 2 + ridge * np.interp(w, [0, 0.6, 1], [1, 1, 0.15]); z = z - 0.05 * q ** 2 * np.interp(w, [0, 0.3, 0.7, 1], [1.2, 1, 0.3, 0]) + ridge * np.interp(w, [0.55, 1], [0.1, 0.9])
        return np.stack([x, y, np.maximum(z, 0.012)], -1)
    V, F = sheet(at, nu, nv, 0.02); u, v = (g.ravel() for g in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); q = u * 2 - 1
    k = 0.5 + 0.5 * np.sin(q * 13 + 2.2 * np.sin(v * 3 + q * 2)); k2 = 0.5 + 0.5 * np.sin(q * 29 + 5 * v); C = ramp(np.clip(0.62 * k + 0.25 * k2 + 0.18 * v, 0, 1), [(0, SHADE), (0.35, CREAM), (0.7, "#EBE7DD"), (1, LIGHT)])
    A, B_ = C, np.tile(srgb("#B3A996"), (len(u), 1)) * (0.8 + 0.3 * k)[:, None]                            # which face is the outer one: by its own normal
    P = at(*np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); nrm = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]).reshape(-1, 3).sum(0); back = nrm[1] + nrm[2] > 0
    V[:, 2] = np.maximum(V[:, 2], 0.002)
    b.add("train", outward((V, F)), None, "body", tint=np.vstack([A, B_] if back else [B_, A]), fuse=False)
    for i, (u0, v0, l, w) in enumerate(((0.2, 0.3, 0.4, 0.032), (0.36, 0.24, 0.45, 0.034), (0.52, 0.3, 0.42, 0.034), (0.66, 0.25, 0.45, 0.034), (0.82, 0.32, 0.38, 0.032), (0.28, 0.55, 0.42, 0.034), (0.45, 0.58, 0.42, 0.036), (0.6, 0.55, 0.44, 0.036), (0.74, 0.58, 0.4, 0.034))):      # long locks lying down it
        t = np.linspace(0, 1, 7); P = at(np.array(u0 + 0.03 * np.sin(t * 5 + i))[:, None], np.minimum(v0 + l * t, 1.08)[:, None])[:, 0]; n = np.gradient(P, axis=0); n = np.stack([0 * t, n[:, 2] * -1, n[:, 1]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign(n[:, 1] + n[:, 2] + 1e-6)[:, None]
        P = P + n * np.interp(t, [0, 0.15, 0.8, 1], [-0.012, 0.007, 0.009, 0.014])[:, None]; V, Fc = lick(P, w * np.array([0.35, 0.8, 1, 0.95, 0.75, 0.42, 0.03]), n[3], 0.42)
        b.add(f"trainlock{i}", (V, Fc), None, "body", tint=ramp(np.clip((V[:, 1] - P[0, 1]) / max(P[-1, 1] - P[0, 1], 0.05), 0, 1), COAT if i % 2 else [(0, CREAM), (0.6, "#EEEBE2"), (1, "#F8F6F1")]), fuse=False)


def add_tail(b):
    tone = lambda t, k, up: np.clip(ramp(k, [(0, "#D9D1C2"), (0.35, "#E2DBCE"), (0.75, "#EDEAE0"), (1, "#F7F5EF")]) * (0.95 + 0.07 * np.clip(up, -1, 1))[:, None], 0, 1)
    P = [(0.02, 0.24, 0.5), (0.11, 0.335, 0.4), (0.19, 0.41, 0.31), (0.265, 0.475, 0.29), (0.3, 0.51, 0.36), (0.29, 0.515, 0.47)]
    b.add("tailbone", outward(tube([(0, 0.2, 0.52), P[0], P[1], P[2]], [0.034, 0.028, 0.024, 0.02], seg=12, per=5)), CREAM, "tail", fuse=False)
    plume(b, "tail", P, [0.02, 0.036, 0.055, 0.062, 0.05, 0.014], "tail", tone, [(0.1 + 0.115 * i, 5, 0.75 * i) for i in range(7)], 0.24, 0.032, lean=0.08)


NOBLE = [(-1.2, -0.62), (-0.65, 0.05), (0.0, 0.48), (0.6, 0.58), (1.2, 0.34), (0.75, -0.42), (0.1, -0.84), (-0.65, -0.88)]


def majesthound(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.806)
    add_body(b); trunk = b.skin(0.0092); add_head(b); tree = b.skin(0.0092)
    add_face(b, tree); add_ears(b); add_coat(b, trunk); add_train(b); add_tail(b); add_plume(b)
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.055); cling(b, ob, parts, ("coat",))
    eyes_of(b, tree, EYE, EYEN, (0.0345, 0.0285), NOBLE,
            [(None, "#F6EFDC", None), (so.oval(0.62, 0.95, (0.0, -0.06), n=18), lambda u, v: ramp(v, [(-0.9, "#F2DE9C"), (0.1, "#D2B25C"), (0.7, "#806330")]), None), (so.oval(0.28, 0.48, (0.0, -0.06), n=14), "#241A12", None), (so.oval(0.15, 0.2, (0.16, 0.2), n=10), "#FFFFFF", None)], INK, brow=(0.12, 0.45), line=0.34, rim=1.2)
    k.export(out)


if __name__ == "__main__":
    majesthound(*args())
