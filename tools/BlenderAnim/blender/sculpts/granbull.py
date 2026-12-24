# Granbull sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/granbull.py -- <the export's Granbull.glb> <out.glb>
# From its 3D picture, read in a mirror so that it looks the game's way, and laid out in its pixels on the plane the front camera
# sees (hypno.py's View): a bulldog reared up and roaring. A pear of a body, broadest at the hips, on short bowed legs; arms
# flung wide, black bands at the wrists; a black kerchief under a head that is all jaw: a small angry brow and a stub of
# a snout over a gaping mouth, and under it an underjaw like a scoop that comes out past everything, two tusks of its
# own hide rising from its corners higher than the eyes; ears like two rolled blankets flung off the crown.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

hy = sibling("hypno"); lx, lock, so, ball, limb, blob, cutout, Z = hy.lx, hy.lock, hy.so, hy.ball, hy.limb, hy.blob, hy.cutout, hy.Z
cloth = sibling("gardevoir").cloth
ROSE, ROSEDK, ROSELT, BLACK, MAW, MAWDK, TONGUE, WHITE, NOSE, INK = "#D29FDA", "#AF7CB9", "#E2B8E8", "#262A2B", "#A62F3C", "#6E1A28", "#E4736E", "#EDF0F1", "#6B6058", "#1D1518"
V = hy.View(0.00165, 262, 489, flip=True)


def add_body(b):
    b.add("trunk", hy.turned(V, [(192, 0), (200, 32), (222, 46), (250, 53), (280, 62), (310, 74), (340, 87), (368, 94), (390, 90), (406, 72), (417, 38), (420, 0)], lambda y: 264 - 17 * smoothstep(240, 370, y), deep=0.86), ROSE, "body")
    limb(b, V, "tail", "body", [(186, 340, -0.1, 24), (158, 332, -0.13, 14), (136, 326, -0.14, 5)], ROSE)
    limb(b, V, "legR", "legR", [(196, 372, 0.02, 52), (178, 402, 0.05, 40), (172, 434, 0.05, 27), (170, 462, 0.05, 25)], ROSE)
    limb(b, V, "legL", "legL", [(302, 368, -0.02, 46), (322, 388, -0.03, 38), (316, 416, -0.07, 28), (312, 434, -0.085, 25)], ROSE)
    hy.foot(b, "footR", V(170, 480, -0.01), V(155, 500, 0.135), 0.06, 0.062, ROSE, "legR"); hy.foot(b, "footL", V(308, 442, -0.13), V(350, 466, -0.02), 0.056, 0.058, ROSE, "legL")
    # the arms, flung out and down; paws with their knuckles to the ground, a black band behind each
    limb(b, V, "armR", "armR", [(236, 240, 0.0, 26), (198, 236, 0.03, 22), (160, 234, 0.05, 23), (128, 248, 0.065, 26)], ROSE)
    limb(b, V, "armL", "armL", [(290, 226, -0.02, 24), (330, 208, -0.06, 19), (366, 196, -0.075, 17), (392, 202, -0.075, 18)], ROSE)
    for t, c, w, r, cu in (("R", V(118, 258, 0.07), V.way(-0.62, -0.72, 0.25), 0.048, (136, 243, 0.063, 0.058, 0.78)), ("L", V(404, 211, -0.07), V.way(0.62, -0.75, 0.2), 0.04, (386, 200, -0.075, 0.032, -0.36))):
        side = np.cross(w, V.N); b.add("paw" + t, ball(c, (r * 0.92, r * 0.95, r * 1.0), side, w), ROSE, "arm" + t)
        for i in range(4):
            q = (i - 1.5) / 1.5; b.add(f"paw{t}{i}", ball(c + w * r * (0.72 - 0.12 * q * q) + side * q * r * 0.7 + V.N * r * 0.1, (r * 0.31, r * 0.62, r * 0.66), side, w), ROSE, "arm" + t)
    band(b, "bandR", (143, 241, 0.058), (0.86, 0.5, 0.0), 30, 20, "armR"); band(b, "bandL", (385, 199, -0.075), (-0.95, 0.1, 0.0), 21, 15, "armL")
    # the kerchief, painted: a scoop of black under the jaw
    O = [(214, 236), (228, 262), (244, 288), (262, 308), (280, 320), (294, 321), (305, 311), (313, 292), (317, 262), (318, 230)]
    b.paint(lambda P: lx.poly_mask(*V.pic(P), O, edge=1.6) * inside(-(P @ V.N) - 0.0, 0.004), BLACK, on=["trunk", "neck", "arm"])
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.462) - 0.02 * np.clip(1.15 - ((P @ V.E) / 0.095) ** 2, 0, 1), 0.0035) * ((P @ V.N) < 0.0) * (np.abs(P @ V.E) < 0.105), BLACK, on=["trunk", "neck", "arm"])
    b.paint(lambda P: 0.7 * smoothstep(0.3, 0.13, P[:, 2]) * smoothstep(0.05, 0.1, P[:, 2]), ROSEDK, on=["trunk", "leg"])
    b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (240, 335)) / (45, 40)) ** 2).sum(1)) * ((P @ V.N) > 0), ROSELT, on=["trunk"])


def band(b, name, at, way, r, wide, bone):
    c, d = V(*at), V.way(*way); r, w = r * V.q, wide * V.q; x = unit(*np.cross(d, V.N)); y = np.cross(d, x); a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    b.add(name, outward(hy.ex.solid(np.array([[c + d * h * w + (x * math.cos(t) + y * math.sin(t)) * r * q for t in a] for q, h in ((0.7, -0.5), (0.95, -0.5), (1.0, -0.38), (1.0, 0.38), (0.95, 0.5), (0.7, 0.5))]))), BLACK, bone, fuse=False, surface="cloth")


# ---- the head: its own axes, F the way it roars (out of the picture and to its side), S across it -----------------------------------
YAW = math.radians(24)
F = V.N * math.cos(YAW) - V.E * math.sin(YAW); S = V.E * math.cos(YAW) + V.N * math.sin(YAW)          # S: toward the model's +X
C = V(287, 172, 0.045)
hd = lambda s, f, z: C + S * s + F * f + Z * z


def add_head(b):
    e = lambda name, c, r, **kw: b.add(name, ball(hd(*c), r, S, Z), ROSE, "head", **kw)
    b.add("neck", tube([V(266, 238, -0.01), hd(0, -0.04, -0.05)], [0.085, 0.098], seg=24), ROSE, "body")
    e("skull", (0, -0.02, 0.058), (0.092, 0.092, 0.078)); e("cheeks", (0, -0.03, -0.04), (0.118, 0.088, 0.088))
    e("lip", (0, 0.05, 0.026), (0.087, 0.07, 0.03)); e("snout", (0, 0.094, 0.038), (0.045, 0.045, 0.028))
    # the scoop of the underjaw: from the cheeks forward and round, its rim a thick roll, its chin past the nose
    R = [(math.radians(t), 0.128 + 0.012 * math.cos(math.radians(t))) for t in np.linspace(-118, 118, 9)]
    P = [hd(r * math.sin(t), 0.03 + r * 0.98 * math.cos(t), -0.092 - 0.012 * math.cos(t)) for t, r in R]
    b.add("rim", tube(P, [0.03, 0.036, 0.04, 0.042, 0.043, 0.042, 0.04, 0.036, 0.03], seg=20), ROSE, "head")
    b.add("floor", ball(hd(0, 0.045, -0.108), (0.115, 0.125, 0.035), S, Z), ROSE, "head")
    for s, t in ((1, "R"), (-1, "L")):
        lock(b, "tusk" + t, [hd(0.108 * s, 0.075, -0.085), hd(0.128 * s, 0.092, -0.03), hd(0.133 * s, 0.09, 0.035), hd(0.12 * s, 0.075, 0.1)], [0.036, 0.029, 0.02, 0.003], S * s, ROSE, "head", f=0.85)
    # inside: what lies under the upper lip and behind the rim is the mouth
    def maw(P):
        q = P - C; s, f, z = q @ S, q @ F, q @ Z; r = np.hypot(s / 0.112, (f - 0.03) / 0.122); return inside(r - 0.86, 0.045) * inside(z - 0.004 + 0.0 * f, 0.004) * inside(-0.098 - z, 0.004) * inside(0.0 - f, 0.006)
    b.paint(maw, MAW, on=["floor", "rim", "cheeks", "lip", "neck", "skull"]); b.paint(lambda P: 0.85 * maw(P) * smoothstep(0.07, 0.03, (P - C) @ F), MAWDK, on=["floor", "cheeks", "lip", "neck", "skull"])


def add_mouth(b):
    T = [hd(0, 0.02, -0.072), hd(0, 0.07, -0.062), hd(0, 0.115, -0.068)]; W, G = tube(T, [0.062, 0.07, 0.045], seg=20); m = np.array(T).mean(0); W = W - np.outer((W - m) @ Z * 0.62, Z); b.add("tongue", outward((W, G)), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"fang{s}", outward(tube([hd(0.052 * s, 0.098, 0.008), hd(0.052 * s, 0.102, -0.008), hd(0.05 * s, 0.103, -0.026)], [0.0105, 0.009, 0.001], seg=10, per=4)), WHITE, "head", fuse=False, surface="shell")
    b.add("nose", ball(hd(0, 0.137, 0.053), (0.025, 0.015, 0.0165), S, Z), NOSE, "head", fuse=False, surface="skin")


def add_ears(b):
    """A thick sheet bent like a roof over nothing: from the head's corner out, its front edge hanging, open below."""
    for t, root, tip, drop in (("R", V(256, 122, 0.02), V(176, 112, 0.03), 1.0), ("L", V(318, 112, -0.03), V(374, 92, -0.06), 1.0)):
        d = unit(*(tip - root)); L = np.linalg.norm(tip - root); y = V.N; up = unit(*np.cross(y, d)); up = up if up[2] > 0 else -up; y = np.cross(d, up); y = y if y @ V.N > 0 else -y
        def at(u, v):
            a = math.radians(-118) + math.radians(236) * u; r = 0.034 + 0.052 * smoothstep(0, 0.9, v)
            return root + v[..., None] * L * 1.06 * d + (r * np.sin(a))[..., None] * y * 0.95 + (r * np.cos(a) * 1.12 - 0.012 * v)[..., None] * up
        col = lambda c: (lambda u, v: np.tile(srgb(c), (len(u), 1)))
        cloth(b, "ear" + t, at, 40, 14, 0.017, col(ROSE), col(ROSEDK), "ear" + t, centre=(root[0], root[1]), surface="skin")


GLARE = [(-1.0, -0.62), (-0.95, -0.2), (-0.2, 0.35), (1.0, 1.0), (1.02, 0.1), (0.82, -0.72), (0.0, -0.86)]


def places():
    R = []
    for s in (1, -1):
        a = math.radians(34) * s; R.append((hd(0.088 * math.sin(a), -0.02 + 0.092 * math.cos(a), 0.068), unit(*(S * math.sin(a) + F * math.cos(a) + Z * 0.12))))
    return R


def granbull(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_body(b); add_head(b); tree = b.skin(0.0066); add_mouth(b); add_ears(b)
    b.build(voxel=0.0066, smooth=4, band=0.005, wband=0.045)
    T = lx.g.BVHTree.FromPolygons(*(lambda s: (s[0].tolist(), s[1]))(ball(hd(0, -0.02, 0.058), (0.0945, 0.095, 0.0805), S, Z)))      # one smooth curve just off the skull
    hy.gaze(b, T, places(), (0.036, 0.0235), GLARE, [(None, WHITE, None), (so.oval(0.16, 0.42, (-0.42, -0.22)), INK, None), (so.oval(0.06, 0.12, (-0.47, -0.04)), "#FFFFFF", None)], INK, brow=(0.0, 0.62), rim=1.13, line=0.32, fine=0.012, base=0.003)
    k.export(out)


if __name__ == "__main__":
    granbull(*args())
