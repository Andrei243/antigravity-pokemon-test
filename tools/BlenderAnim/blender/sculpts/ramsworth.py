# Ramsworth (No. 2832 of our own, grown from Dubwool) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ramsworth.py -- <the export's Ramsworth.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2832-Ramsworth.jpg) and its three views: Dubwool grown into a moorland
# ram, heavy in the shoulder: a black scowling face under a plate of horn like a helmet's brow, from which two great ringed
# horns of grey gold curl once and half again beside it, the dark ears seen through them; its wool, no longer puffs, hangs in
# long thick ropes with round ends from the spine almost to the ground, and four short black legs stand out of it on cloven
# hooves.
# Joints: body (0, 0, 0.356), head (0, -0.21, 0.454), tail (0, 0.231, 0.41), leg (0.077, -0.105, 0.281), hind (0.077, 0.136, 0.281).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, frames, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")

WOOL, WOOLL, WOOLD = "#CFD0D9", "#DEDFE7", "#9998AC"
BLACK, BLACKL, INK = "#2B2B2E", "#46464A", "#101012"
HOOF = ("#0E0E10", "#1B1B1E", "#3A3A40")
HORN, HORNL, HORND, LINE = "#9C9675", "#BDB690", "#706B55", "#4E4A3A"


# ==== the body and the legs =====================================================================================================
def add_body(b):
    b.add("barrel", ell((0, 0.02, 0.285), (0.158, 0.222, 0.165), deform=boxy(2.2)), WOOL, "body")
    b.add("hump", ell((0, -0.085, 0.385), (0.142, 0.135, 0.135)), WOOL, "body")
    b.add("breast", ell((0, -0.13, 0.3), (0.138, 0.105, 0.13)), WOOL, "body")
    b.add("poll", ell((0, -0.125, 0.478), (0.078, 0.085, 0.078)), WOOL, "body")
    b.paint(lambda P: smoothstep(0.26, 0.15, P[:, 2]), WOOLD, on=["barrel", "breast"])


def add_legs(b):
    for nm, bone, y, dy in (("leg", "leg{s}", -0.112, -0.004), ("hind", "hind{s}", 0.142, 0.018)):
        b.add(nm, tube([(0.066, y, 0.28), (0.08, y, 0.19), (0.09, y + dy, 0.125), (0.093, y + dy * 0.6, 0.07), (0.094, y - 0.004, 0.045)], [0.05, 0.05, 0.0415, 0.033, 0.035]), BLACK, bone, mirror=True)
        b.add(nm + "knee", ell((0.09, y + dy - (0.012 if nm == "leg" else -0.014), 0.118), (0.037, 0.034, 0.036)), BLACK, bone, mirror=True)
        b.add(nm + "cuff", ell((0.095, y + 0.004, 0.05), (0.042, 0.043, 0.02)), BLACK, bone, mirror=True)
        c = np.array([0.095, y - 0.012, 0])
        for i, s in enumerate((1, -1)):
            P = [c + (s * a * 0.041 + s * 0.003, d * 0.05, z) for a, d, z in ((0.02, -1.12, 0), (0.62, -1.02, 0), (1.04, -0.3, 0), (0.95, 0.72, 0), (0.02, 0.8, 0), (0.02, -0.72, 0.03), (0.5, -0.74, 0.031), (0.88, -0.2, 0.041), (0.84, 0.62, 0.043), (0.02, 0.7, 0.043))]
            V, F = hull(P); b.add(f"{nm}hoof{i}", (V, F), None, bone, tint=ex.lit(V, F, HOOF), fuse=False, mirror=True, surface="shell")


# ==== the wool in ropes ===========================================================================================================
def rope(b, name, pts, r, bone, tone, seed):
    """One rope of wool along a curve, round-ended, a little lumpy, dark in its clefts and along its underside."""
    rs = np.random.RandomState(seed); L = spline(pts, n=max(len(pts) * 3, 12)); n = len(L); t = np.linspace(0, 1, n)
    R = r * np.interp(t, [0, 0.12, 0.75, 1], [0.45, 0.86, 1.0, 1.08]) * (1 + 0.05 * np.sin(t * 17 + rs.uniform(0, 6))); V, F = outward(tube(L, R, seg=8, per=1))
    c = L[np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1)]; N = V - c; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); o = V * (1, 1, 0) - (0, 0.0, 0); o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    face = N @ np.array([0, 0, 1.0]) * 0.35 + (N * o).sum(1) * 0.8; C = ramp(face * 0.75 + tone + 0.12 * (V[:, 2] - 0.25) / 0.2, [(-0.35, WOOLD), (0.3, WOOL), (0.95, WOOLL)])
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="fur")


def add_ropes(b, tree):
    rs = np.random.RandomState(2832); k = 0
    def skin(o, d, h):
        q = tree.ray_cast(Vector(np.array(o) + np.array(d) * 0.5), Vector(-np.array(d))); return None if q[0] is None else np.array(q[0]) + np.array(d) * h
    def over(y, s, stop, z1, r, lift, tone, a0=3, lean=0.0):
        """From the spine down over the flank at one place along it; past the widest of the body it hangs."""
        nonlocal k; P = []; w = rs.uniform(-0.014, 0.014, 9)
        for i, a in enumerate(np.linspace(a0, stop, 5)):
            q = math.radians(a); d = np.array([math.sin(q) * s, 0, math.cos(q)]); p = skin((0, y + w[i] + lean * a / 90, 0.27), d, (lift + 0.3 * r) * min(i / 2, 1) - 0.014 * (i == 0))
            if p is None:
                return
            P.append(p)
        e = P[-1]
        if e[2] > z1 + 0.02:
            m = np.linspace(e[2], z1, 4)[1:]; P += [np.array([e[0] - s * 0.006 * j, e[1] + w[5 + j] * 0.8 + lean * 0.2 * (j + 1), z]) for j, z in enumerate(m)]
        rope(b, f"rope{k}", P, r, "body", tone, k); k += 1
    def round_(cy, a, z0, z1, r, lift, tone, bone="body"):
        """From a height on the breast or the rump down before it."""
        nonlocal k; q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); P = []
        for z in np.linspace(z0, 0.25, 4):
            p = skin((0, cy, z), d, lift + 0.3 * r)
            if p is not None:
                P.append(p)
        e = P[-1]; w = rs.uniform(-0.01, 0.01, 3)
        P += [e + np.array([d[1] * w[j], -d[0] * w[j], z - e[2]]) - d * 0.005 * j for j, z in enumerate(np.linspace(e[2], z1, 4)[1:])]
        rope(b, f"rope{k}", P, r, bone, tone, k); k += 1
    for s in (1, -1):
        for i, y in enumerate(np.linspace(-0.135, 0.165, 11)):                                  # the long ones, to the knees
            over(y + rs.uniform(-0.004, 0.004), s, 98, rs.uniform(0.075, 0.135), rs.uniform(0.0155, 0.019), 0.0, 0.0 if i % 2 else 0.12, a0=rs.uniform(16, 44))
        for i, y in enumerate(np.linspace(-0.13, 0.15, 7)):                                      # shorter ones over them from the shoulder and the back
            over(y + rs.uniform(-0.01, 0.01), s, rs.uniform(66, 96), rs.uniform(0.17, 0.3), rs.uniform(0.0165, 0.02), 0.014, 0.2, a0=rs.uniform(10, 34), lean=0.045)
        for i, a in enumerate((8, 25, 42, 59, 76)):
            round_(-0.1, a * s, 0.365 + 0.0008 * a, rs.uniform(0.085, 0.13), 0.0172, 0.0, 0.0 if i % 2 else 0.12)
        for i, a in enumerate((16, 36, 60)):
            round_(-0.1, a * s, 0.38 + 0.001 * a, rs.uniform(0.18, 0.25), 0.0175, 0.014, 0.2)
        for i, a in enumerate((176, 158, 141, 124, 108)):
            round_(0.09, a * s, 0.36 + 0.02 * (i % 2), rs.uniform(0.085, 0.125), 0.0172, 0.0, 0.0 if i % 2 else 0.12)
    # the wool of the poll falls back between the horns
    for i, (x, l) in enumerate(((0.0, 0.17), (0.034, 0.15), (-0.034, 0.155), (0.064, 0.13), (-0.064, 0.13))):
        P = []
        for a in np.linspace(18, -62, 5):
            q = math.radians(a); d = np.array([0, -math.sin(q), math.cos(q)]); p = skin((x, -0.1, 0.42), d, 0.008)
            if p is not None:
                P.append(p)
        rope(b, f"rope{k}", P, 0.0185, "body", 0.2, k); k += 1
    # the tail, a bunch of short ropes
    for i, (x, l) in enumerate(((0.0, 0.1), (0.024, 0.085), (-0.024, 0.088), (0.012, 0.066), (-0.012, 0.062))):
        y = 0.012 * (i > 2); rope(b, f"tailrope{i}", [(x * 0.4, 0.215, 0.392), (x * 0.8, 0.262 + y, 0.385), (x, 0.282 + y, 0.352), (x * 1.1, 0.28 + y, 0.392 - l)], 0.0175, "tail", 0.12, 200 + i)


# ==== the head ====================================================================================================================
def add_head(b):
    b.add("skull", ell((0, -0.205, 0.452), (0.062, 0.07, 0.062)), BLACK, "head")
    b.add("face", tube([(0, -0.215, 0.45), (0, -0.262, 0.418), (0, -0.298, 0.387)], [0.058, 0.049, 0.037], seg=20), BLACK, "head")
    b.add("nosebridge", tube([(0, -0.25, 0.452), (0, -0.304, 0.408)], [0.03, 0.027]), BLACK, "head")
    b.add("jaw", tube([(0, -0.215, 0.405), (0, -0.285, 0.368)], [0.045, 0.031]), BLACK, "head")
    b.add("jowl", ell((0.036, -0.222, 0.415), (0.026, 0.042, 0.042)), BLACK, "head", mirror=True)
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 0]) - 0.016, 0.012) * inside(P[:, 1] + 0.245, 0.02) * inside(0.4 - P[:, 2], 0.01), BLACKL, on=["nosebridge", "face", "skull"])
    b.paint(lambda P: 0.55 * inside(np.hypot((np.abs(P[:, 0]) - 0.05) / 0.02, (P[:, 2] - 0.415) / 0.03) - 1, 0.4), BLACKL, on=["face", "jowl"])


def add_muzzle(b, tree):
    d = unit(0, 0.93, -0.12); at = caster(tree, lambda u, v: (np.array([u, -0.42, v]) - d * 0.0, d))
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, so.stroke([(0.0015 * s, 0.392), (0.011 * s, 0.401), (0.0235 * s, 0.406), (0.027 * s, 0.4)], 0.0085), 0.002, 0.006, 0.006), INK, "head", fuse=False)
        b.add(f"lip{s}", cutout(at, so.stroke([(0.0, 0.3765), (0.007 * s, 0.3765), (0.0135 * s, 0.374), (0.0185 * s, 0.37)], 0.007), 0.002, 0.006, 0.006), INK, "head", fuse=False)
    b.add("philtrum", cutout(at, so.stroke([(0, 0.394), (0.0004, 0.385), (0, 0.373)], 0.0055), 0.002, 0.006, 0.006), INK, "head", fuse=False)


def add_plate(b):
    """The boss of horn that joins the two over the brow, a ridge down its middle and a lip over each eye."""
    b.add("boss", ell((0, -0.212, 0.508), (0.064, 0.052, 0.04)), HORN, "head")
    b.add("ridge", tube([(0, -0.205, 0.546), (0, -0.25, 0.512), (0, -0.279, 0.468), (0, -0.292, 0.446)], [0.022, 0.03, 0.023, 0.009], seg=14), HORN, "head")
    b.add("lip", tube([(0.0, -0.285, 0.46), (0.03, -0.276, 0.472), (0.058, -0.25, 0.487), (0.074, -0.214, 0.49)], [0.0145, 0.0165, 0.0165, 0.013], seg=14), HORN, "head", mirror=True)
    b.paint(lambda P: 0.8 * inside(np.abs(np.abs(P[:, 0]) - 0.02 - 0.45 * np.clip(P[:, 2] - 0.48, 0, 1)) - 0.002, 0.004) * inside(0.478 - P[:, 2], 0.006) * inside(P[:, 1] + 0.225, 0.01), HORND)
    b.paint(lambda P: 0.55 * smoothstep(0.505, 0.55, P[:, 2]), HORNL)


def add_horn(b, s):
    m = np.array([s, 1, 1.0]); n = unit(0.78, -0.62, 0); v = unit(0.62, 0.78, 0); C = np.array([0.136, -0.17, 0.454])
    A = np.radians([128, 100, 65, 30, -5, -40, -75, -110, -145, -180, -215, -250, -285]); rho = np.array([0.112, 0.113, 0.112, 0.11, 0.108, 0.105, 0.1, 0.094, 0.087, 0.078, 0.069, 0.06, 0.05]); off = np.array([0, 0, 0, 0, 0, 0, 0, 0.004, 0.012, 0.022, 0.032, 0.04, 0.046])
    P = [np.array([0.026, -0.212, 0.518])] + [C + (v * math.cos(a) + np.array([0, 0, 1.0]) * math.sin(a)) * r + n * o for a, r, o in zip(A, rho, off)]
    L = spline(P, n=112); t = np.linspace(0, 1, 112); T, X, Y = frames(L, face=n); R = np.interp(t, [0, 0.08, 0.3, 0.55, 0.75, 0.9, 1], [0.036, 0.0415, 0.0405, 0.034, 0.0255, 0.0155, 0.002]); a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); ring = np.cumsum(np.gradient(s_) / (0.012 + 0.42 * R)); f = ring - np.floor(ring); g = 1 - 0.07 * np.exp(-((f - 0.5) / 0.16) ** 2)
    V, F = ex.solid(L[:, None] + (X[:, None] * np.cos(a)[None, :, None] + Y[:, None] * np.sin(a)[None, :, None]) * (R * g)[:, None, None])
    c = np.array([C + n * o for o in np.interp(t, np.linspace(0, 1, 13), off)]); out_ = L - c; out_ /= np.linalg.norm(out_, axis=1, keepdims=True); N = X[:, None] * np.cos(a)[None, :, None] + Y[:, None] * np.sin(a)[None, :, None]
    q = (N * out_[:, None]).sum(2) * 0.55 + N[..., 2] * 0.4 + (N @ n) * 0.12; K = ramp(q.ravel(), [(-0.7, HORND), (0.0, HORN), (0.8, HORNL)]); dark = np.repeat(np.exp(-((f - 0.5) / 0.11) ** 2), 16)[:, None] * 0.72; K = K * (1 - dark) + srgb(LINE) * dark
    b.add(f"horn{s}", outward((V * m, F)), None, "head", tint=np.vstack([K, K[:1], K[-1:]]), fuse=False, surface="shell")


def add_ears(b):
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); P = np.array([(0.05, -0.19, 0.463), (0.085, -0.182, 0.466), (0.122, -0.172, 0.456), (0.155, -0.165, 0.438)]) * m
        V, F = lick(P, [0.0155, 0.024, 0.02, 0.002], (0.35 * s, -1, 0.3), 0.5); b.add(f"ear{s}", (V, F), None, "head", tint=ex.lit(V, F, (INK, BLACK, BLACKL)), fuse=False, surface="skin")


GLARE = [(-1.0, -0.5), (-0.55, -0.12), (0.0, 0.2), (0.55, 0.48), (1.0, 0.62), (0.96, 0.02), (0.6, -0.56), (0.05, -0.84), (-0.6, -0.84)]


def ramsworth(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); trunk = b.skin(0.0075)
    add_head(b); add_legs(b); tree = b.skin(0.0068)
    add_ropes(b, trunk); add_muzzle(b, tree); add_ears(b); add_horn(b, 1); add_horn(b, -1)
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.035)
    ex.eyes_of(b, tree, (0.041, -0.262, 0.4475), (0.5, -0.86, 0.12), (0.0225, 0.0185), GLARE,
               [(None, "#F2F0EE", None), (so.oval(0.42, 0.56, (-0.16, -0.2), n=18), "#1A1618", None), (so.oval(0.13, 0.16, (-0.02, 0.0), n=10), "#FFFFFF", None)], INK,
               brow=(-0.1, 0.5), line=0.34, fine=0.009, rim=1.16, shut="#A6A6AE")
    add_plate(b); b.build(voxel=0.0062, smooth=5, band=0.005, wband=0.03, name="plate")
    k.export(out)


if __name__ == "__main__":
    ramsworth(*args())
