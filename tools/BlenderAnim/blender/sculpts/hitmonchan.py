# Hitmonchan sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hitmonchan.py -- <the export's Hitmonchan.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): the boxer behind his
# jab. A lean body in a lilac tunic, a black belt and a pleated skirt; one great red glove driven out to the full length of
# the arm, the other tucked under the chin over a bent elbow; he steps through the punch on long legs, one crossing behind
# the other, in soft round shoes. The shoulders flare like cut sleeves of his own hide, and the head is a hand flung up:
# a wedge of a face with a scowl, its crown split into five flat fingers cut off square.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, slab, lathe, outward, args, sibling

hy = sibling("hypno"); lx, so, ball, limb, blob, cutout, Z = hy.lx, hy.so, hy.ball, hy.limb, hy.blob, hy.cutout, hy.Z
cloth = sibling("gardevoir").cloth
SKIN, SKINDK, SKINLT, TUNIC, TUNICDK, BELT, GLOVE, GLOVEDK, GLOVELT = "#CDA35F", "#A67F43", "#DDB873", "#CDB9D8", "#A997B8", "#262B2A", "#D93424", "#AE2415", "#EA5742"
SHOE, SHOEDK, INK, WHITE = "#C9B2D0", "#A892B2", "#1A1512", "#F0F2F2"
V = hy.View(0.00218, 293, 492)


def add_body(b):
    b.add("trunk", hy.turned(V, [(166, 0), (171, 24), (186, 40), (206, 48), (226, 47), (244, 38), (260, 31), (275, 34), (300, 36), (318, 26), (326, 0)], lambda y: 306 - 6 * smoothstep(200, 262, y), deep=0.8), TUNIC, "body")
    b.paint(lambda P: 0.75 * smoothstep(V(0, 212)[2], V(0, 252)[2], P[:, 2]), TUNICDK, on=["trunk"])
    # the front leg and the one that crosses behind it
    limb(b, V, "legR", "legR", [(294, 306, 0.03, 23), (289, 340, 0.062, 22), (284, 376, 0.08, 17.5), (287, 412, 0.065, 16), (291, 446, 0.05, 14.5)], SKIN)
    limb(b, V, "legL", "legL", [(275, 306, -0.03, 22), (260, 342, -0.045, 20.5), (268, 378, -0.075, 16.5), (296, 408, -0.125, 14.5), (314, 432, -0.155, 13.5)], SKIN)
    limb(b, V, "shoeR", "legR", [(290, 447, 0.05, 18), (294, 466, 0.05, 20), (283, 482, 0.07, 19), (262, 485, 0.11, 17)], SHOE); blob(b, V, "toeR", "legR", 250, 484, 0.135, (18, 16, 0.045), SHOE)
    limb(b, V, "shoeL", "legL", [(314, 430, -0.155, 17), (319, 446, -0.16, 18), (312, 460, -0.14, 16)], SHOE); blob(b, V, "toeL", "legL", 303, 467, -0.11, (15, 13, 0.04), SHOE)
    b.paint(lambda P: 0.7 * smoothstep(0.045, 0.0, P[:, 2]), SHOEDK, on=["shoe", "toe"])
    b.paint(lambda P: 0.7 * smoothstep(V(0, 345)[2], V(0, 318)[2], P[:, 2]), SKINDK, on=["leg"])


def ring(b, name, X, Y, r, high, colour, bone):
    a = np.linspace(0, 2 * math.pi, 44, endpoint=False); c = V(X, Y, 0.0)
    b.add(name, outward(hy.ex.solid(np.array([[c + (V.E * math.cos(t) + V.N * math.sin(t) * 0.84) * r * V.q * q + Z * (h * high * V.q + 0.012 * math.cos(t + 0.35)) for t in a] for q, h in ((0.7, -0.5), (0.96, -0.5), (1.0, -0.36), (1.0, 0.36), (0.96, 0.5), (0.7, 0.5))]))), colour, bone, fuse=False, surface="cloth")


def add_skirt(b):
    """Thirteen knife pleats that stand out from the belt, each cut a little longer than the next one's edge."""
    n = 13; c = V(300, 268, 0.0)
    def at(u, v):
        a = 2 * math.pi * u; w = np.mod(u * n, 1.0); step = (w - 0.5) * smoothstep(0.05, 1.0, v)
        r = (0.066 + 0.094 * v ** 0.8) + 0.02 * step; z = -0.127 * v ** 1.15 - 0.012 * step * v - 0.01 * np.sin(a * 2 + 0.7) * v
        return c + (r * np.cos(a))[..., None] * V.E + (r * np.sin(a) * 0.98)[..., None] * V.N + z[..., None] * Z
    def over(u, v):
        w = np.mod(u * n, 1.0); s = (0.85 * smoothstep(0.22, 0.0, w) * smoothstep(0.1, 0.5, v) + 0.35 * smoothstep(0.2, 0.0, v))[:, None]; s = np.clip(s, 0, 1); return srgb(TUNIC) * (1 - s) + srgb(TUNICDK) * s
    cloth(b, "skirt", at, n * 10 + 1, 12, 0.011, over, lambda u, v: np.tile(srgb(TUNICDK), (len(u), 1)), "body", centre=(c[0], c[1]), surface="cloth")


def flare(b, name, p, q, r, bone):
    """A shoulder: a short sleeve of hide, wide open toward the arm that comes out of it."""
    p, q = V(*p), V(*q); d = q - p; h = np.linalg.norm(d); r = r * V.q
    b.add(name, outward(lathe(p, d, [(0, -0.12 * h), (r * 0.5, -0.1 * h), (r * 0.78, 0.25 * h), (r * 0.94, 0.65 * h), (r * 1.02, 0.97 * h), (r * 0.98, 1.02 * h), (r * 0.88, 0.95 * h), (r * 0.72, 0.62 * h), (r * 0.5, 0.45 * h), (0, 0.4 * h)], seg=40)), SKIN, bone, fuse=False, surface="skin")


def glove(b, t, bone, c, r, way, thumb, cuff):
    """A boxing glove: one great padded mass, longest along way, a thumb laid on it and a short cuff."""
    c = V(*c); w = V.way(*way); s = unit(*np.cross(w, V.N)); f = lambda A: A * np.stack([1 - 0.1 * smoothstep(0.2, -1, A[:, 2]), np.ones(len(A)), np.ones(len(A))], 1)
    q = V.q; b.add("glove" + t, ball(c, (r[1] * q, r[2], r[0] * q), s, w, deform=f), GLOVE, bone)
    limb(b, V, "thumb" + t, bone, thumb, GLOVE); limb(b, V, "cuff" + t, bone, cuff, GLOVE)


def add_arms(b):
    limb(b, V, "armL", "armL", [(264, 186, 0.0, 19), (226, 178, 0.035, 19), (196, 164, 0.075, 15.5), (172, 152, 0.105, 13.5)], SKIN)
    glove(b, "L", "armL", (133, 129, 0.16), (45, 40, 0.09), (-1, 0.16, 0.25), [(180, 140, 0.165, 11), (172, 150, 0.2, 13), (160, 158, 0.215, 10)], [(182, 152, 0.1, 17), (160, 144, 0.12, 24)])
    flare(b, "sleeveL", (272, 184, -0.01), (227, 162, 0.02), 27, "armL")
    limb(b, V, "armR", "armR", [(348, 200, -0.01, 19), (386, 222, 0.005, 17), (381, 262, 0.03, 15), (374, 277, 0.065, 15), (373, 252, 0.12, 12.5)], SKIN)
    glove(b, "R", "armR", (364, 211, 0.165), (35, 33, 0.076), (-0.18, 1, 0.1), [(348, 236, 0.2, 9), (338, 228, 0.215, 9.5), (334, 218, 0.215, 7)], [(373, 255, 0.13, 14), (370, 238, 0.145, 19)])
    flare(b, "sleeveR", (352, 192, -0.03), (398, 208, -0.03), 26, "armR")
    for t, c in (("L", V(133, 129, 0.16)), ("R", V(364, 211, 0.165))):
        b.paint(lambda P, c=c: 0.65 * smoothstep(0.012, -0.066, (P - c) @ Z), GLOVEDK, on=["glove" + t, "thumb" + t, "cuff" + t])
    for at in (V(126, 108, 0.24), V(360, 192, 0.235)):
        b.paint(lambda P, at=at: 0.8 * np.exp(-(((P - at) / 0.055) ** 2).sum(1)), GLOVELT, on=["glove"])


HEAD = [(114, 0), (117, 26), (127, 41), (142, 45), (160, 43.5), (178, 39), (193, 31), (204, 19), (210, 0)]
PRONGS = (([(279, 150), (280, 108), (285, 87), (293, 85), (293, 110), (300, 150)], -0.012, 0.05), ([(286, 146), (291, 106), (298, 76), (316, 69), (314, 100), (313, 146)], 0.02, 0.056), ([(311, 146), (321, 104), (334, 63), (358, 68), (349, 104), (341, 146)], 0.02, 0.058),
          ([(332, 150), (350, 114), (373, 85), (389, 101), (377, 124), (358, 156)], 0.0, 0.054), ([(338, 158), (368, 136), (390, 112), (399, 128), (386, 150), (354, 182)], -0.018, 0.052))


def add_head(b):
    b.add("neck", tube([V(306, 188, -0.02), V(313, 172, 0.02)], [0.055, 0.062]), SKIN, "body")
    b.add("head", hy.turned(V, HEAD, lambda y: 324 - 11 * smoothstep(120, 165, y) + 3 * smoothstep(165, 208, y), deep=0.92, d=0.055), SKIN, "head")
    for i, (O, d, thick) in enumerate(PRONGS):
        c = V(np.mean([p[0] for p in O]), np.mean([p[1] for p in O]), d + 0.03); o = c - c * 0; m = np.mean(O, axis=0)
        b.add(f"prong{i}", outward(slab([((X - m[0]) * V.q, (m[1] - Y) * V.q) for X, Y in O], o, V.E, Z, thick)), SKIN, "head")
    b.add("mouth", tube([V(289, 190, 0.106), V(301, 194, 0.13), V(315, 197, 0.133), V(329, 197, 0.12)], [0.008, 0.0115, 0.0115, 0.008], seg=14), SKIN, "head")
    b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (316, 128)) / (26, 24)) ** 2).sum(1)) * (P @ V.N > 0), SKINLT, on=["head", "prong"])
    b.paint(lambda P: 0.6 * smoothstep(V(0, 186)[2], V(0, 208)[2], P[:, 2]), SKINDK, on=["head", "mouth", "neck"])


SCOWL = [(-1.08, -1.0), (-0.92, -0.05), (0.0, 0.5), (1.05, 1.1), (0.98, 0.2), (0.68, -0.95), (-0.2, -1.05)]


def places(tree):
    from mathutils import Vector
    R = []
    for a in (35.0, -47.0):
        a = math.radians(a); d = V.N * math.cos(a) + V.E * math.sin(a); o = V(312, 170, 0.0) * (1, 1, 0) + V.N * 0.055 + Z * V(312, 165, 0.12)[2]; h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); R.append((np.array(h[0]), unit(*(d + Z * 0.02))))
    return R


def add_face(b, tree):
    p = V(308, 194, 0.145); f = so.Face(tree, p, V.way(-0.12, -0.1, 1)); b.add("frown", cutout(f.at, so.stroke([(-0.042, -0.012), (-0.017, 0.002), (0.01, 0.003), (0.036, -0.011)], 0.0052), 0.003, 0.01, 0.009), "#6E4F22", "head", fuse=False, surface="skin")


def hitmonchan(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); tree = b.skin(0.0064); E = places(tree); add_face(b, tree)
    add_body(b); add_arms(b); add_skirt(b); ring(b, "belt", 300, 262, 34, 19, BELT, "body")
    # what the skirt hides of the thighs goes with the body, or a bow drives them through the pleats
    shared = sibling("ponyta").shared; up = lambda P: smoothstep(0.335, 0.425, P[:, 2]); R, L = (shared(up, "leg" + t, "body", 0.92) for t in "RL"); k.weigh = lambda P, W, bi: L(P, R(P, W, bi), bi)
    b.build(voxel=0.0064, smooth=3, band=0.005, wband=0.04)
    hy.gaze(b, tree, E, (0.0345, 0.0295), SCOWL, [(None, WHITE, None), (so.oval(0.27, 0.74, (-0.52, -0.3)), INK, None), (so.oval(0.1, 0.2, (-0.58, 0.02)), "#FFFFFF", None)], INK, brow=(-0.05, 0.6), rim=1.12, line=0.28, fine=0.012)
    k.export(out)


if __name__ == "__main__":
    hitmonchan(*args())
