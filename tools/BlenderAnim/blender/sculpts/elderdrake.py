# Elderdrake (No. 2780 of our own, grown from Drampa) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/elderdrake.py -- <the export's Elderdrake.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2780-Elderdrake.jpg): Drampa's old dragon grown to a sage: a long
# cream dragon risen onto four clawed legs, its neck held high, a long calm face under white brows, two pairs of antlers
# for a crown, thin whiskers; its beard and breast a great heap of cloud, its mane combed back in long locks, and the cloud
# running on along its back and the outer side of its tail to a tuft that curls round and forward; two wings of cloud
# with curls drawn in them. The drawing faces the other way; the tail comes round on the +X side here.
# Its places are the sheet's side view (0.00151 to a pixel), which puts the wings' roots and the neck's on their joints:
# body (0, 0, 0.157), head (0, -0.092, 0.231), tail (0, 0.46, 0.147), wings (+-0.06, 0, 0.315). No bone moves the legs.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl, so, gu = sibling("glacirune"), sibling("somnarna"), sibling("gulpereel")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
tress, bough = sibling("omenblade").tress, sibling("simisylvan").bough
eyes_of = sibling("excavabbit").eyes_of

CREAM, CREAM_DK, CREAM_LT, SCUTE, SCUTE2 = "#D8D0B9", "#B0A48C", "#E6DFCC", "#BFAF8C", "#A49576"
CLOUD, CLOUD_LT, CLOUD_DK, FOLD = "#C6CEDA", "#DCE1E8", "#97A5BA", "#7F8FA8"
HORN, HORN_DK, HORN_LT, CLAW, INK = "#B98E48", "#7C5A2C", "#DDB974", "#A07C46", "#3A3340"

TAIL = np.array([(0, 0.22, 0.258), (0.012, 0.33, 0.24), (0.055, 0.415, 0.178), (0.13, 0.436, 0.1), (0.212, 0.4, 0.05), (0.264, 0.315, 0.036), (0.276, 0.215, 0.042), (0.262, 0.145, 0.062)])
TAIL_R = [0.055, 0.046, 0.037, 0.031, 0.026, 0.021, 0.015, 0.009]
TL = spline(TAIL, n=90)


def shares(P, wing=0.0):
    """How much of each place goes with the head (the neck from its root up) and with the tail (from its bend on)."""
    x, y, z = P.T; j = ((P[:, None] - TL[None]) ** 2).sum(2).argmin(1); leg = (np.abs(x) < 0.155) & (z < 0.165) & (y < 0.355)
    near = (((y > 0.24) | (x > 0.165)) & ~leg) | ((x > 0.103) & (y > -0.03) & (y < 0.1) & (z < 0.14))
    t = smoothstep(0.24, 0.5, j / 89.0) * near * (P[:, 2] < 0.36); h = smoothstep(0.215, 0.37, P[:, 2]) * inside(P[:, 1] + 0.055, 0.03) * (1 - t)
    return h, t


def worn(b, **kw):
    """Builds a mesh whose weights go by the place alone, its loose pieces' too, but those of the head, which ride whole."""
    k = b.k
    def weigh(P, W, bi):
        h, t = shares(P); W = np.zeros_like(W); W[:, bi["head"]] = h; W[:, bi["tail"]] = t; W[:, bi["body"]] = 1 - h - t; return W
    k.weigh = weigh; loose = [(p["V"].copy(), "leg" if p["name"].startswith(("tuft", "fore", "hind")) else p["bone"]) for p in k.parts if not p["fuse"]]; ob = b.build(**kw); at = len(k.surfaces[kw.get("name") or k.name][0]); G = {n: ob.vertex_groups[n] for n in ("head", "tail", "body")}
    for V, bone in loose:
        if bone == "body":
            h, t = shares(V)
            for i in range(len(V)):
                for n, w in (("head", h[i]), ("tail", t[i]), ("body", 1 - h[i] - t[i])):
                    G[n].remove([at + i])
                    if w > 0.01:
                        G[n].add([at + i], float(w), "REPLACE")
        at += len(V)
    return ob


# ---- the dragon ---------------------------------------------------------------------------------------------------------
def add_body(b):
    S = [((0, y, (t + l) / 2), (1, 0, 0), (0, 0, 1), w, (t - l) / 2) for y, t, l, w in ((-0.14, 0.27, 0.105, 0.066), (-0.085, 0.285, 0.105, 0.076), (-0.03, 0.29, 0.137, 0.07), (0.04, 0.308, 0.192, 0.057), (0.115, 0.32, 0.218, 0.055), (0.185, 0.316, 0.2, 0.063), (0.245, 0.292, 0.205, 0.054))]
    b.add("haunch", ell((0.052, 0.195, 0.24), (0.04, 0.062, 0.066)), CREAM, "body", mirror=True)
    b.add("trunk", gu.loft(S, seg=26, per=4, n=2.1), CREAM, "body")
    b.add("tailcore", tube(TAIL, TAIL_R, seg=16), CREAM, "body")
    b.add("neck", tube([(0, -0.1, 0.225), (0, -0.125, 0.31), (0, -0.142, 0.4), (0, -0.172, 0.475)], [0.064, 0.056, 0.052, 0.05], seg=20), CREAM, "body")
    for nm, P, R in (("fore", [(0.062, -0.1, 0.2), (0.084, -0.088, 0.135), (0.09, -0.122, 0.075), (0.091, -0.138, 0.032)], [0.05, 0.036, 0.0265, 0.024]), ("hind", [(0.05, 0.2, 0.245), (0.079, 0.17, 0.165), (0.088, 0.205, 0.095), (0.089, 0.186, 0.034)], [0.058, 0.044, 0.0265, 0.024])):
        b.add(nm, tube(P, R, seg=18), CREAM, "body", mirror=True); e = np.array(P[-1]); f = np.array([e[0], e[1] - 0.012, 0.02])
        b.add(nm + "foot", ell(f, (0.03, 0.034, 0.02)), CREAM, "body", mirror=True)
        for i, a in enumerate((-30, 2, 34)):
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); o = f + d * 0.018 - (0, 0, 0.003)
            b.add(f"{nm}toe{i}", tube([o, o + d * 0.022 + (0, 0, 0.004), o + d * 0.04 - (0, 0, 0.002)], [0.0125, 0.0128, 0.0105]), CREAM, "body", mirror=True)
            t = o + d * 0.044 + (0, 0, 0.0); V, F = outward(tube([t, t + d * 0.018 + (0, 0, 0.003), t + d * 0.034 - (0, 0, 0.012)], [0.0092, 0.007, 0.0012], seg=9, per=3)); b.add(f"{nm}claw{i}", (V, F), CLAW, "body", fuse=False, mirror=True, surface="shell")
        o = f + (0.004, 0.03, 0.006); V, F = outward(tube([o, o + (0.004, 0.018, 0.0), o + (0.006, 0.034, -0.014)], [0.0092, 0.007, 0.0012], seg=9, per=3)); b.add(nm + "spur", (V, F), CLAW, "body", fuse=False, mirror=True, surface="shell")
    # the pale scutes under its belly, up its throat and along the inside of the tail's curl
    low = lambda y: np.interp(y, [-0.14, -0.03, 0.04, 0.115, 0.185, 0.245], [0.105, 0.137, 0.192, 0.218, 0.2, 0.205])
    def belly(P):
        return inside(P[:, 2] - low(P[:, 1]) - 0.034, 0.003) * inside(np.abs(P[:, 0]) - 0.047, 0.003) * (P[:, 1] < 0.25)
    b.paint(belly, SCUTE, on=["trunk"]); b.paint(lambda P: belly(P) * inside(((P[:, 1] / 0.036) % 1.0 - 0.2) * 0.036, 0.0022), SCUTE2, on=["trunk"])
    C = np.array([0.0, -0.1, 0.0]); ax = spline([(0, -0.1, 0.225), (0, -0.125, 0.31), (0, -0.142, 0.4), (0, -0.172, 0.475)], n=40)
    def throat(P):
        j = ((P[:, None] - ax[None]) ** 2).sum(2).argmin(1); return inside(P[:, 1] - ax[j, 1] + 0.002, 0.003), j / 39.0 + 0 * C[0]
    b.paint(lambda P: throat(P)[0], SCUTE, on=["neck"]); b.paint(lambda P: throat(P)[0] * inside(((throat(P)[1] * 9 + 6 * np.abs(P[:, 0])) % 1.0 - 0.2) * 0.028, 0.0022), SCUTE2, on=["neck"])
    def curl(P):
        j = ((P[:, None] - TL[None]) ** 2).sum(2).argmin(1); G = np.gradient(TL, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); m = np.array([0.12, 0.29, 0.03]); n = m - TL; n -= G * (n * G).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1, keepdims=True); r = np.interp(np.arange(90) / 89, np.linspace(0, 1, 8), TAIL_R); return ((P - TL[j]) * n[j]).sum(1) / r[j], j / 89.0
    b.paint(lambda P: inside(0.45 - curl(P)[0], 0.08) * inside(0.13 - curl(P)[1], 0.03), SCUTE, on=["tailcore"]); b.paint(lambda P: inside(0.45 - curl(P)[0], 0.08) * inside(0.13 - curl(P)[1], 0.03) * inside(((curl(P)[1] * 20) % 1.0 - 0.2) * 0.04, 0.003), SCUTE2, on=["tailcore"])
    b.paint(lambda P: 0.7 * smoothstep(0.27, 0.315, P[:, 2]), CREAM_LT, on=["trunk"])


HC = (0, -0.185, 0.48)


def add_head(b):
    b.add("skull", ell((0, -0.205, 0.512), (0.037, 0.045, 0.036)), CREAM, "head")
    b.add("muzzle", gu.loft([((0, -0.215, 0.503), (1, 0, 0), (0, -0.4, 0.92), 0.034, 0.03), ((0, -0.25, 0.488), (1, 0, 0), (0, -0.45, 0.9), 0.0275, 0.0235), ((0, -0.28, 0.474), (1, 0, 0), (0, -0.45, 0.9), 0.0245, 0.0195), ((0, -0.302, 0.466), (1, 0, 0), (0, -0.4, 0.92), 0.0275, 0.0205)], seg=22, n=2.3), CREAM, "head")
    b.add("jaw", tube([(0, -0.205, 0.488), (0, -0.25, 0.466), (0, -0.29, 0.448)], [0.03, 0.022, 0.016]), CREAM, "head")
    b.add("cheek", ell((0.024, -0.208, 0.496), (0.018, 0.028, 0.024)), CREAM, "head", mirror=True)
    b.add("browbone", ell((0.02, -0.228, 0.5265), (0.017, 0.016, 0.0095), rot=(20, -12, 0)), CREAM, "head", mirror=True)
    b.add("nostril", ell((0.0155, -0.311, 0.4805), (0.0112, 0.0125, 0.0095)), CREAM, "head", mirror=True)
    for s, side in ((1, "R"), (-1, "L")):                                    # ears, laid back and out
        P = np.array([(0.03, -0.192, 0.522), (0.056, -0.172, 0.532), (0.084, -0.15, 0.54)]) * (s, 1, 1); V, F = tube(P, [0.0125, 0.0165, 0.0015], seg=14, per=6); L = spline(P, per=12); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); a = unit(0.25 * s, -0.7, 0.5); d = (V - L[j]) @ a
        V = V - np.outer(d * 0.62, a); C = np.where((d > 0.002)[:, None] & (np.abs((V - L[j]) @ np.cross(a, unit(*(P[2] - P[0])))) < 0.0105)[:, None], srgb("#B08D78"), srgb(CREAM)); b.add("ear" + side, outward((V, F)), None, "head", tint=C, fuse=False, surface="skin")
        # the crown: a great branching antler and a lesser one behind and under it, on each side
        m = np.array([s, 1, 1.0]); w = lambda i, P, R, n=22, seg=12: bough(b, f"horn{side}{i}", np.array(P) * m, R, "head", ribs=4, twist=0.8, deep=0.07, n=n, seg=seg, tones=(HORN_DK, HORN, HORN_LT), phase=i * 1.3)
        w(0, [(0.02, -0.205, 0.538), (0.032, -0.19, 0.572), (0.05, -0.165, 0.605), (0.064, -0.14, 0.642), (0.082, -0.108, 0.69)], [0.0125, 0.0115, 0.0098, 0.0072, 0.0014], n=30, seg=13)
        w(1, [(0.031, -0.19, 0.57), (0.036, -0.205, 0.594), (0.034, -0.206, 0.622)], [0.0085, 0.0066, 0.0012], n=14, seg=9); w(2, [(0.05, -0.165, 0.605), (0.045, -0.166, 0.632), (0.05, -0.158, 0.66)], [0.0078, 0.006, 0.0012], n=14, seg=9); w(3, [(0.06, -0.147, 0.628), (0.082, -0.134, 0.64), (0.098, -0.112, 0.652)], [0.0068, 0.0055, 0.0012], n=14, seg=9)
        w(4, [(0.03, -0.182, 0.535), (0.054, -0.155, 0.556), (0.079, -0.128, 0.57), (0.105, -0.1, 0.59)], [0.0098, 0.0085, 0.0062, 0.0012], n=22, seg=10); w(5, [(0.06, -0.15, 0.56), (0.068, -0.142, 0.584), (0.072, -0.13, 0.602)], [0.0062, 0.005, 0.0011], n=12, seg=8)
        # its brows: cloud too, heavy, their ends flicked up and out
        P = np.array([(0.007, -0.2525, 0.5135), (0.0145, -0.2525, 0.517), (0.0235, -0.2465, 0.5215), (0.0325, -0.2365, 0.527), (0.0405, -0.2225, 0.533), (0.0475, -0.207, 0.541), (0.0505, -0.193, 0.556)]) * m; V, F = tube(P, [0.0056, 0.0088, 0.0082, 0.0096, 0.0078, 0.005, 0.0008], seg=14, per=5)
        L = spline(P, per=10); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); b.add(f"brow{side}", outward((V, F)), None, "head", tint=ramp(np.clip(0.5 + (V[:, 2] - L[j, 2]) / 0.016, 0, 1), [(0, CLOUD_DK), (0.45, CLOUD_LT), (1, CLOUD_LT)]), fuse=False, surface="fur")
        b.add(f"whisker{side}", outward(tube(np.array([(0.02, -0.298, 0.462), (0.045, -0.306, 0.45), (0.062, -0.298, 0.42), (0.076, -0.276, 0.392), (0.1, -0.252, 0.388), (0.122, -0.232, 0.402)]) * m, [0.0042, 0.0046, 0.0044, 0.004, 0.0032, 0.0012], seg=8, per=5)), CREAM_LT, "head", fuse=False, surface="skin")
    b.paint(lambda P: 0.8 * inside(np.linalg.norm((P - (0, -0.316, 0.4745)) * (0.62, 1, 1), axis=1) - 0.0135, 0.004), "#C9A894", on=["muzzle", "nostril"])


def face_marks(b, tree, G):
    fr = caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0])))
    for s in (1, -1):
        p = G((0.0145 * s, -0.33, 0.481)); b.add(f"hole{s}", cutout(fr, so.oval(0.0052, 0.0036, (p[0], p[2]), n=10), 0.0025, 0.005, 0.008), INK, "head", fuse=False, surface="skin")
        # the mouth: a long calm line from under the nose to the cheek, turned up at its end
        L = [G(q) for q in ((0.0, -0.33, 0.4565), (0.012 * s, -0.33, 0.4545), (0.034 * s, -0.292, 0.459), (0.036 * s, -0.262, 0.468), (0.04 * s, -0.24, 0.4805), (0.042 * s, -0.232, 0.4875))]; P = []
        for q in spline(L, per=5):
            h = tree.find_nearest(Vector(q)); P.append(np.array(h[0]) + np.array(h[1]) * 0.0004)
        b.add(f"mouth{s}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.8, 1], [0.0022, 0.0024, 0.0008]), seg=6, per=1)), "#6E5548", "head", fuse=False, surface="skin")


# ---- cloud ----------------------------------------------------------------------------------------------------------------
class Cloud:
    """A heap of puffs, no two alike, fused in one mesh; each lit above and blue beneath, the folds between them drawn."""

    def __init__(self, b, tag, bone):
        self.b, self.tag, self.bone, self.C, self.R, self.flat = b, tag, bone, [], [], []

    def puff(self, c, r, flat=None, sub=3):
        """flat: a direction the puff is thin along, and by how much."""
        i = len(self.C); c = np.array(c, float); V, F = ell((0, 0, 0), (r * (1 + 0.13 * math.sin(i * 2.4)), r * (1 + 0.12 * math.sin(i * 1.3 + 1)), r * (0.95 + 0.13 * math.sin(i * 3.1 + 2))), sub=sub)
        if flat is not None:
            n = unit(*flat[0]); V = V - np.outer((V @ n) * (1 - flat[1]), n)
        self.b.add(f"{self.tag}{len(self.C)}", (V + c, F), CLOUD, self.bone); self.C.append(c); self.R.append(r); self.flat.append((unit(*flat[0]), flat[1]) if flat is not None else (np.zeros(3), 1.0))

    def flick(self, pts, r):
        self.b.add(f"{self.tag}flick{len(self.b.k.parts)}", tube(pts, [r, r * 0.78, r * 0.45, 0.003], seg=12, per=5), CLOUD, self.bone)

    def shade(self, light=0.2, dark=-0.02, fold=0.5, gap=0.0034):
        C, R = np.array(self.C), np.array(self.R); N, f = np.array([q[0] for q in self.flat]), np.array([q[1] for q in self.flat])
        def D(P):
            d = P[:, None] - C[None]; a = (d * N[None]).sum(2); d = d + N[None] * (a * (1 / f[None] - 1))[..., None]; return (np.linalg.norm(d, axis=2) / R[None] - 1) * R[None]
        def own(P):
            i = D(P).argmin(1); return (P[:, 2] - C[i, 2]) / R[i]
        def folds(P):
            q = np.sort(D(P), axis=1); return fold * inside(q[:, 1] - q[:, 0] - gap, gap * 1.7)
        on = [self.tag]; self.b.paint(lambda P: 0.85 * smoothstep(dark, -0.8, own(P)), CLOUD_DK, on=on); self.b.paint(lambda P: 0.95 * smoothstep(light, 0.8, own(P)), CLOUD_LT, on=on); self.b.paint(folds, FOLD, on=on)


def curls(b, at, rows, bone, colour=FOLD, fine=0.016):
    """The curls drawn in it: a spiral of shade with a paler one inside its turn."""
    for i, (u, v, r, turn, hand) in enumerate(rows):
        t = np.linspace(0, 1, 26); a = math.radians(turn) + hand * 2 * math.pi * 1.35 * t; q = r * (0.16 + 0.84 * t); L = [(u + x * math.cos(y), v + x * math.sin(y)) for x, y in zip(q, a)]
        w = r * 0.25; T = np.gradient(np.array(L), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * np.interp(t, [0, 0.25, 0.75, 1], [0.6, 1, 0.9, 0.12]))[:, None]
        O = [tuple(p) for p in np.array(L) + N] + [tuple(p) for p in (np.array(L) - N)[::-1]]; b.add(f"curl{len(b.k.parts)}", cutout(at, O, 0.0026, 0.007, fine), colour, bone, fuse=False, surface="fur")


def add_cloud(b, G):
    c = Cloud(b, "cloud", "body")
    # the beard: from the jaw's sides and the chin down in a heap over the breast
    for x, y, z, r in ((0.0, -0.305, 0.414, 0.034), (0.042, -0.275, 0.43, 0.032), (-0.042, -0.275, 0.43, 0.032), (0.058, -0.225, 0.462, 0.033), (-0.058, -0.225, 0.462, 0.033), (0.06, -0.185, 0.492, 0.028), (-0.06, -0.185, 0.492, 0.028), (0.066, -0.24, 0.4, 0.046), (-0.066, -0.24, 0.4, 0.046), (0.014, -0.29, 0.36, 0.064), (-0.05, -0.285, 0.345, 0.05), (0.084, -0.262, 0.332, 0.05), (-0.09, -0.25, 0.32, 0.044),
                       (0.03, -0.312, 0.272, 0.06), (-0.036, -0.31, 0.268, 0.053), (0.088, -0.285, 0.258, 0.04), (-0.086, -0.278, 0.25, 0.04), (0.0, -0.27, 0.31, 0.075), (0.0, -0.21, 0.27, 0.07), (0.0, -0.3, 0.215, 0.036)):
        c.puff((x, y, z), r)
    # the ruff on breast and shoulders, up to the wings' roots
    for x, y, z, r in ((0.02, -0.235, 0.18, 0.066), (-0.055, -0.235, 0.186, 0.057), (0.0, -0.2, 0.128, 0.05), (0.05, -0.215, 0.138, 0.043), (-0.052, -0.2, 0.134, 0.046), (0.088, -0.2, 0.192, 0.059), (-0.098, -0.19, 0.2, 0.05), (0.084, -0.17, 0.138, 0.036), (-0.09, -0.175, 0.15, 0.038), (0.114, -0.15, 0.246, 0.044), (-0.112, -0.14, 0.25, 0.05),
                       (0.102, -0.098, 0.285, 0.05), (-0.1, -0.09, 0.3, 0.044), (0.072, -0.05, 0.325, 0.045), (-0.07, -0.05, 0.328, 0.042), (0.03, -0.045, 0.33, 0.042), (-0.03, -0.045, 0.33, 0.042), (0.0, -0.07, 0.35, 0.04)):
        c.puff((x, y, z), r)
    # behind the neck, under the mane
    for x, y, z, r in ((0.0, -0.075, 0.41, 0.045), (0.0, -0.09, 0.47, 0.05), (0.026, -0.105, 0.52, 0.045), (-0.026, -0.105, 0.52, 0.045), (0.0, -0.14, 0.56, 0.036)):
        c.puff((x, y, z), r)
    # along the back and the tail's outer side to its tuft
    rs = np.random.RandomState(2780); g = np.gradient(TL, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); m = np.array([0.12, 0.29, 0.03])
    for i, (y, z, r) in enumerate(((0.0, 0.335, 0.043), (0.055, 0.345, 0.04), (0.11, 0.352, 0.043), (0.165, 0.348, 0.041), (0.215, 0.335, 0.044))):
        c.puff((0.012 * (-1) ** i, y, z), r)
        if i:
            c.puff((0.036 * (-1) ** i, y - 0.02, z - 0.018), r * 0.72)
    for i, s in enumerate(np.linspace(0.1, 0.8, 14)):
        j = int(s * 89); o = TL[j] - m; o -= g[j] * (o @ g[j]); up = np.array([0, 0, 1.0]) - g[j] * g[j][2]; k = smoothstep(0.0, 0.42, s); o = unit(*(unit(*o) * k + unit(*up) * (1 - 0.55 * k))); e = np.cross(g[j], o); r0 = np.interp(s, np.linspace(0, 1, 8), TAIL_R); r = np.interp(s, [0.1, 0.3, 0.55, 0.8], [0.046, 0.05, 0.043, 0.026]) * rs.uniform(0.78, 1.2)
        for q, w in ((0.35 * math.sin(i * 2.2), 1.0), (-1.0 * np.sign(math.sin(i * 2.2) + 0.01), rs.uniform(0.55, 0.85))):
            p = TL[j] + unit(*(o + e * q)) * (r0 * 0.8 + r * 0.42 * w); p[2] = max(p[2], r * w * 0.9); c.puff(p, r * w)
        if i in (2, 5):
            p = TL[j] + o * (r0 + r * 0.8); c.flick([p, p + g[j] * 0.03 + o * 0.012, p + g[j] * 0.055 + o * 0.026, p + g[j] * 0.072 + o * 0.046], 0.019)
    for x, y, z, r in ((0.258, 0.14, 0.062, 0.052), (0.222, 0.1, 0.05, 0.047), (0.268, 0.085, 0.045, 0.043), (0.232, 0.14, 0.1, 0.036), (0.186, 0.075, 0.036, 0.034), (0.232, 0.055, 0.032, 0.031), (0.29, 0.12, 0.04, 0.034)):
        c.puff((x, y, z), r)
    c.flick([(0.19, 0.06, 0.036), (0.158, 0.03, 0.022), (0.132, 0.008, 0.026), (0.118, -0.006, 0.05)], 0.024)
    for s in (1, -1):                                                        # tufts behind the elbows and the hocks, and the beard's flicks
        for p, d in (((0.092, -0.066, 0.13), (0.25, 0.8, 0.75)), ((0.094, 0.232, 0.11), (0.25, 0.75, 0.8))):
            p = np.array(p) * (s, 1, 1)
            for i, (a, L) in enumerate((((0.5, 0.75, 0.75), 0.072), ((0.1, 1.0, 0.45), 0.062), ((0.5, 0.8, 0.0), 0.05))):
                tress(b, f"tuft{s}{p[1]:.1f}{i}", p, (a[0] * s, a[1], a[2]), L * 1.25, 0.046, (0.7 * s, 0.5, 0.4), "body", tones=(CLOUD_DK, CLOUD, CLOUD_LT), bend=1.2, flick=0.16, thick=0.6)
        c.flick([(0.098 * s, -0.275, 0.35), (0.12 * s, -0.262, 0.342), (0.134 * s, -0.244, 0.35), (0.14 * s, -0.232, 0.366)], 0.021); c.flick([(0.06 * s, -0.3, 0.268), (0.074 * s, -0.325, 0.246), (0.09 * s, -0.336, 0.24), (0.108 * s, -0.338, 0.25)], 0.02)
        c.flick([(0.085 * s, -0.215, 0.45), (0.106 * s, -0.196, 0.452), (0.122 * s, -0.176, 0.462), (0.132 * s, -0.162, 0.48)], 0.018)
    c.shade()
    tree = b.skin(0.0085, 3)
    # the beard's own locks, combed down from the lip and the cheeks over the cloud
    for i, (x, y, z, dx, L, w) in enumerate(((0.0, -0.318, 0.432, 0.02, 0.15, 0.05), (0.03, -0.305, 0.438, 0.16, 0.15, 0.048), (-0.03, -0.305, 0.438, -0.16, 0.15, 0.048), (0.054, -0.268, 0.452, 0.26, 0.15, 0.048), (-0.054, -0.268, 0.452, -0.26, 0.15, 0.048), (0.07, -0.225, 0.482, 0.3, 0.14, 0.046), (-0.07, -0.225, 0.482, -0.3, 0.14, 0.046))):
        q = np.array([x + dx * 0.55 * L, y - 0.02, z - L * 0.8]); h = tree.find_nearest(Vector(q)); e = np.array(h[0]) + np.array(h[1]) * 0.012; p = np.array([x, y, z]); d = e - p
        tress(b, f"beard{i}", p, d, np.linalg.norm(d) * 1.08, w, (np.sign(x) * 0.5, -1, 0.35), "head", tones=(CLOUD, CLOUD_LT, CLOUD_LT), bend=2.2, flick=0.05, thick=0.4, side=0.05 * math.sin(i * 2.0 + 0.5))
    for s in (1, -1):
        f = so.Face(tree, (0.1, -0.21, 0.205), (0.86, -0.5, 0.05), s); curls(b, f.at, [(0.0, 0.0, 0.034, 20, 1)], "body"); f = so.Face(tree, (0.056, -0.33, 0.31), (0.5, -0.86, 0.0), s); curls(b, f.at, [(0.004, -0.006, 0.03, 160, -1)], "body")
    f = so.Face(tree, (0.23, 0.1, 0.06), (0.25, -0.9, 0.35)); curls(b, f.at, [(0.0, 0.0, 0.034, 0, 1)], "body")


def add_mane(b):
    """Long locks combed back from the crown and down the neck, on both sides of it, their points lifting clear."""
    tones = ("#B9C4D2", CLOUD, CLOUD_LT); n = 0
    for s in (1, -1):
        for (x, y, z), d, L, w, up in (((0.014, -0.222, 0.588), (0.18, 0.75, 0.42), 0.14, 0.042, (0, -0.3, 1)), ((0.034, -0.19, 0.585), (0.35, 0.85, 0.1), 0.16, 0.046, (0.3, 0, 1)), ((0.05, -0.17, 0.56), (0.42, 0.85, -0.12), 0.16, 0.046, (0.6, 0, 0.8)), ((0.055, -0.15, 0.53), (0.4, 0.8, -0.35), 0.165, 0.046, (0.8, 0.1, 0.5)),
                                        ((0.055, -0.13, 0.49), (0.35, 0.75, -0.55), 0.16, 0.046, (0.9, 0.2, 0.3)), ((0.052, -0.115, 0.45), (0.3, 0.68, -0.72), 0.15, 0.044, (0.9, 0.3, 0.2)), ((0.046, -0.1, 0.41), (0.28, 0.6, -0.8), 0.13, 0.042, (0.9, 0.4, 0.2)), ((0.018, -0.08, 0.56), (0.1, 0.8, -0.35), 0.15, 0.046, (0, 0.5, 0.8)), ((0.024, -0.06, 0.5), (0.14, 0.7, -0.62), 0.15, 0.048, (0, 0.8, 0.5)), ((0.022, -0.045, 0.44), (0.12, 0.6, -0.75), 0.13, 0.046, (0, 0.9, 0.4))):
            tress(b, f"mane{n}", (x * s, y, z), (d[0] * s, d[1], d[2]), L * 1.02, w * 1.45, (up[0] * s, up[1], up[2]), "head", tones=tones, bend=2.4, flick=0.06 + 0.05 * math.sin(n * 1.7), thick=0.42, side=0.09 * math.sin(n * 2.3)); n += 1
    tress(b, "maneforelock", (0.0, -0.235, 0.572), (0.12, 0.3, 1), 0.075, 0.036, (0, -1, 0.3), "head", tones=tones, bend=1.2, flick=0.12); tress(b, "manemid", (0.0, -0.17, 0.598), (0, 0.9, 0.12), 0.17, 0.05, (0, 0, 1), "head", tones=tones, bend=1.1, flick=0.08)


# ---- the wings ------------------------------------------------------------------------------------------------------------
PSI = math.radians(60)
LEAD = [(668, 362, 27), (684, 326, 34), (696, 280, 41), (712, 226, 50), (752, 178, 54), (804, 146, 44), (846, 125, 33), (880, 113, 24), (906, 108, 16), (922, 111, 10)]
REST = [(742, 268, 50), (790, 214, 50), (842, 168, 32), (722, 326, 34), (766, 316, 30), (803, 280, 28), (832, 240, 25), (856, 206, 21), (880, 172, 18), (748, 350, 20), (788, 306, 17), (822, 262, 15), (850, 228, 13), (900, 140, 14), (690, 372, 24)]


def add_wing(b, s, bone):
    """One wing: puffs in the sheet's own pixels on a plane that runs out and back from the shoulder, thin across it."""
    q = 0.00151 * 0.98; d = np.array([math.sin(PSI) * s, math.cos(PSI), 0]); n = np.array([math.cos(PSI) * s, -math.sin(PSI), 0]) * 1.0; o = np.array([0.05 * s, 0.0, 0.318]); c = Cloud(b, "wing", bone)
    at = lambda X, Z, h=0.0: o + d * (X - 668) * q * 0.88 + np.array([0, 0, 1.0]) * (362 - Z) * q + n * h
    for i, (X, Z, r) in enumerate(LEAD + REST):
        c.puff(at(X, Z, (0.006 if i % 2 else -0.004)), r * q * 1.05, flat=(n, 0.6 if i < len(LEAD) else 0.52))
    for P, r in (([(700, 226), (683, 205), (680, 186), (692, 168)], 15), ([(690, 296), (672, 282), (664, 262), (668, 244)], 13), ([(790, 335), (812, 334), (830, 326), (842, 308)], 13)):
        c.flick([at(X, Z) for X, Z in P], r * q)
    c.shade()
    tree = b.skin(0.0088, 3)
    for face, hand in ((1, 1), (-1, -1)):
        A = caster(tree, lambda u, v, face=face: (at(u, v, 0.2 * face), -n * face)); curls(b, lambda u, v, l, A=A: A(u, v, l), [(748, 192, 31, 200, 1), (716, 270, 22, 150, 1), (796, 218, 24, 200, 1)], bone, fine=11.0)


# ---- the eyes ---------------------------------------------------------------------------------------------------------------
ALMOND = [(-1.0, -0.36), (-0.55, 0.02), (0.0, 0.3), (0.55, 0.4), (1.0, 0.16), (0.6, -0.42), (0.0, -0.66), (-0.6, -0.6)]


def elderdrake(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); add_body(b); add_head(b); G = b.grow(HC, 1.36, keep=("mane",))
    tree = b.skin(0.0062, 3); face_marks(b, tree, G); add_mane(b)
    worn(b, voxel=0.0062, smooth=3, band=0.004)
    add_cloud(b, G); worn(b, voxel=0.0104, smooth=3, band=0.006, name="cloud")
    for s, bone, nm in ((1, "wingR", "wingR.cloud"), (-1, "wingL", "wingL.cloud")):
        add_wing(b, s, bone); k.weigh = None; ob = b.build(voxel=0.0108, smooth=3, band=0.006, name=nm)
        body, wing = ob.vertex_groups["body"], ob.vertex_groups[bone]; I = list(range(len(ob.data.vertices))); body.add(I, 0.5, "REPLACE"); wing.add(I, 0.5, "REPLACE")
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); p = G((0.0295, -0.2375, 0.5095)); n = unit(0.72, -0.68, 0.12)
    iris = lambda u, v: np.where((np.hypot(u - 0.0, (v + 0.02) * 0.62) < 0.2)[:, None], srgb("#17151C"), np.where((np.hypot(u, (v + 0.02) * 0.62) < 0.36)[:, None], srgb("#55606E"), srgb("#8C9AA6")))
    eyes_of(b, T, p, n, (0.0205, 0.0165), ALMOND, [(None, "#F3EDDC", None), ([(0.42 * math.cos(t), -0.14 + 0.6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], iris, None), ([(-0.16 + 0.12 * math.cos(t), 0.04 + 0.16 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], "#FFFFFF", None)], INK, brow=(0.12, 0.35), line=0.34, fine=0.006, rim=1.25)
    k.export(out)


if __name__ == "__main__":
    elderdrake(*args())
