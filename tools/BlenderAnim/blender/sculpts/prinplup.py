# Prinplup sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/prinplup.py -- <the export's Prinplup.glb> <out.glb>
# Held to the games' own 3D picture (its head in the picture's pixels, grotle.py's Photo): one unbroken pear from a broad
# head with no neck down to wide hips on two short legs, a deep blue hood that ends on the breast in two peaks with a
# feather hung between them, an ice blue belly with four white spots, a pale mask with a zigzag on the brow round large
# scowling eyes, two broad gold lobes that spring from the beak along the brows and stand over the head like ears, long
# flat flippers with pale tips, two dark tail feathers and gold webbed feet. Empoleon takes barrel, flipper_frame and web.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("grotle"); Bird, ramp, cutout, so, solid = g.Bird, g.ramp, g.cutout, g.so, g.solid
BLUE, BLUEDK, BLUELT = "#0C5FA0", "#074072", "#136BB0"
ICE, ICEDK, WHITE, GOLD, GOLDDK, GOLDLT = "#92DDF2", "#6DB4CE", "#EAEFF4", "#EDBB42", "#C08E2C", "#F8D56A"


# ==== the penguins' helpers ==================================================================================================
def barrel(T, seg=40, per=5):
    """A round body from a table of heights: (z, the middle's y, half width, half depth), closed at both ends."""
    R = g.rows(T, per); a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    return solid(np.stack([np.outer(R[:, 2], np.sin(a)), R[:, 1:2] - np.outer(R[:, 3], np.cos(a)), np.repeat(R[:, :1], seg, 1)], -1))


def round_at(T, th, z, lift=0.0):
    """A place on such a body th degrees round from the front at a height."""
    R = g.rows(T, 5); cy, rx, ry = (np.interp(z, R[:, 0], R[:, c]) for c in (1, 2, 3)); q = np.radians(th); r = 1 / np.sqrt((np.sin(q) / rx) ** 2 + (np.cos(q) / ry) ** 2) + lift
    return np.stack([r * np.sin(q), cy - r * np.cos(q), np.broadcast_to(z, np.shape(r))], -1)


class Board:
    """A flat limb's own plane: o its root, d the way it runs, n the way its broad face looks; places are (along, across)."""

    def __init__(self, o, d, n):
        self.o, self.d = np.array(o, float), unit(*d); n = np.array(n, float); self.n = unit(*(n - self.d * (n @ self.d))); self.w = np.cross(self.n, self.d)

    def __call__(self, a, c, l=0.0):
        return self.o + np.multiply.outer(np.asarray(a, float), self.d) + np.multiply.outer(np.asarray(c, float), self.w) + np.multiply.outer(np.broadcast_to(np.asarray(l, float), np.shape(a)), self.n)


def round_off(O, per=4):
    """An outline with its corners run smooth."""
    return [tuple(q) for q in spline([(*p, 0) for p in O], per=per, closed=True)[:, :2]]


def flat_limb(at, T, stops, bow=0.0, m=9, far=1.0):
    """
    A flat limb lofted in its own plane: T is (along, near edge, far edge, half thickness) from root to tip; stops are
    (along, colour at the edge, colour in the middle), a pair of them a hair apart making a crisp line, which runs round across
    the limb as bow says. at(along, across, off) is the plane. Gives the shape and its tint.
    """
    T = np.array(T, float); cut = [s[0] for s in stops]; L = np.unique(np.round(np.concatenate([np.linspace(T[0, 0], T[-1, 0], 26), cut]), 6)); v = np.sin(np.linspace(-1, 1, m) * math.pi / 2); R, C = [], []
    smooth = g.rows(T, 6)
    for a in L:
        lo, hi, h = (np.interp(a, smooth[:, 0], smooth[:, c]) for c in (1, 2, 3)); w = bow * math.exp(-((a - cut[-1]) / 0.12) ** 2) if bow else 0.0
        for s, q in ((1, v), (-1, v[::-1][1:-1])):
            y = (lo + hi) / 2 + (hi - lo) / 2 * q; k = np.sqrt(np.clip(1 - q ** 2, 0, 1)); R.append(at(a + w * (1 - q ** 2), y, s * h * (0.12 + 0.88 * k)))
            e, c = ramp([a], [(x[0], x[1]) for x in stops])[0], ramp([a], [(x[0], x[2]) for x in stops])[0]; C.append(e + (c - e) * (k ** 1.3)[:, None])
    n = len(L); R = np.array([np.vstack([R[2 * i], R[2 * i + 1]]) for i in range(n)]); C = np.array([np.vstack([C[2 * i], C[2 * i + 1]]) for i in range(n)])
    return solid(R), np.vstack([C.reshape(-1, 3), C[0].mean(0)[None], C[-1].mean(0)[None]])


def cushion(at, A, B, high, low, n=40, m=17, full=2.2):
    """
    One smooth cushion between two edges, A and B, each walked from one end of the outline to the other: a wing, a lobe, a crest.
    Its rows run evenly from edge to edge and it swells once, so its skin has no ridge and no fold for the game's ink to find.
    at(u, v, off) is the surface it lies on; it rises high off it and sinks low. Gives the shape, each point's (u, v) and how
    near the middle of its row it lies (0 at an edge, 1 in the middle).
    """
    t = 0.5 - 0.5 * np.cos(np.linspace(0.045, math.pi - 0.045, n)); Q = []
    for E in (A, B):
        L = spline([(*p, 0) for p in E], per=12)[:, :2]; c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); Q.append(np.stack([np.interp(t * c[-1], c, L[:, i]) for i in (0, 1)], 1))
    q = np.sin(np.linspace(-1, 1, m) * math.pi / 2); R, U, K = [], [], []; far = np.sqrt(np.clip(1 - np.abs(2 * t - 1) ** 4, 0, 1))
    for i in range(n):
        top = np.outer(1 - q, Q[0][i]) / 2 + np.outer(1 + q, Q[1][i]) / 2; k = np.clip(1 - np.abs(q) ** full, 0, 1) ** 0.5
        P = np.vstack([top, top[::-1][1:-1]]); l = np.concatenate([high * k * far[i], (-low * k * far[i])[::-1][1:-1]]); R.append(at(P[:, 0], P[:, 1], l)); U.append(P); K.append(np.concatenate([k, k[::-1][1:-1]]))
    U = np.array(U); return solid(np.array(R)), np.vstack([U.reshape(-1, 2), U[0].mean(0)[None], U[-1].mean(0)[None]]), np.concatenate([np.ravel(K), [0.3, 0.3]])


def web(b, at, turn, size, colour, bone="leg{s}"):
    """A broad webbed foot, heel and three pointed toes with skin between them: shapes for webs() to run into one."""
    a = math.radians(turn); d = lambda q: np.array([math.sin(q), -math.cos(q), 0]); o = np.array([*at, 0.0]); z = lambda h: np.array([0, 0, h * size])
    b.add("heel", ell(o + z(0.036), (0.077 * size, 0.08 * size, 0.0365 * size)), colour, bone, mirror=True, surface="scales")
    for i, (q, L) in enumerate(((-38, 0.2), (0, 0.2), (40, 0.19))):
        e = d(math.radians(q) + a); L *= size; b.add(f"toe{i}", tube([o + z(0.04), o + e * L * 0.4 + z(0.033), o + e * L * 0.75 + z(0.021), o + e * L + z(0.011)], np.array([0.042, 0.032, 0.022, 0.0105]) * size, seg=14, per=5), colour, bone, mirror=True, surface="scales")
    for i, q in enumerate((-19, 20)):
        e = d(math.radians(q) + a); b.add(f"skin{i}", ell(o + e * 0.062 * size + z(0.018), (0.042 * size, 0.062 * size, 0.0165 * size), rot=(0, 0, q + turn)), colour, bone, mirror=True, surface="scales")


def webs(b, dark, voxel):
    """The feet, one smooth mesh of their own, darker toward the ground."""
    b.paint(lambda P: 0.8 * smoothstep(0.022, 0.004, P[:, 2]), dark); b.build(voxel=voxel, smooth=5, band=0.006, wband=0.02, name="feet")


# ==== Prinplup ===============================================================================================================
M = g.Photo(17, 6, 0.003, 228, 471)
BODY = [(0.085, 0.01, 0.06, 0.05), (0.11, 0.01, 0.165, 0.15), (0.16, 0.01, 0.222, 0.205), (0.25, 0.005, 0.252, 0.236), (0.35, -0.002, 0.258, 0.24), (0.46, -0.004, 0.243, 0.224), (0.57, 0.0, 0.222, 0.2), (0.67, 0.0, 0.208, 0.182), (0.78, -0.004, 0.186, 0.18),
        (0.88, -0.008, 0.187, 0.186), (0.97, -0.008, 0.176, 0.178), (1.045, -0.004, 0.142, 0.146), (1.09, 0.0, 0.088, 0.09), (1.108, 0.0, 0.03, 0.03)]
W = Board((0.185, 0.01, 0.665), (0.66, -0.1, -0.75), (0.42, -0.86, 0.3))
FLIP = [(-0.05, -0.05, 0.05, 0.04), (0.05, -0.098, 0.082, 0.045), (0.16, -0.125, 0.1, 0.042), (0.28, -0.13, 0.102, 0.036), (0.4, -0.108, 0.09, 0.028), (0.5, -0.058, 0.066, 0.02), (0.56, -0.01, 0.045, 0.014), (0.59, 0.014, 0.03, 0.006)]


def add_body(b):
    b.add("body", barrel(BODY), BLUE, "body")
    b.add("thigh", tube([(0.112, 0.0, 0.21), (0.122, -0.012, 0.13), (0.128, -0.022, 0.088)], [0.105, 0.088, 0.072]), ICE, "leg{s}", mirror=True)
    # the hood's edge, by how far round from the front: two peaks on the breast, down behind to the tail
    def edge(P):
        th = np.degrees(np.arctan2(np.abs(P[:, 0]), -P[:, 1])); return np.interp(th, [0, 11, 14, 50, 80, 110, 150, 180], [0.735, 0.722, 0.716, 0.632, 0.555, 0.44, 0.29, 0.25])
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.008), ICE)
    b.paint(lambda P: 0.75 * smoothstep(0.3, 0.12, P[:, 2]) * inside(P[:, 2] - edge(P), 0.008), ICEDK)
    b.paint(lambda P: 0.55 * smoothstep(-0.02, 0.17, P[:, 1]) * inside(edge(P) - P[:, 2], 0.008), BLUEDK)
    for i, (x, top) in enumerate(((0.052, 0.36), (-0.052, 0.36))):
        b.add(f"tail{i}", outward(blade([(x * 0.7, 0.15, top), (x * 1.0, 0.232, 0.25), (x * 1.5, 0.285, 0.15), (x * 1.9, 0.315, 0.055)], [0.05, 0.085, 0.075, 0.006], (0.0, 0.93, 0.36), 0.32)), BLUEDK, "body", fuse=False)


def add_front(b):
    at = lambda u, v, l: round_at(BODY, u, v, l)
    b.add("feather", cutout(at, round_off([(-12, 0.74), (-13, 0.69), (-10.5, 0.635), (-3, 0.588), (3, 0.566), (8, 0.6), (12.5, 0.655), (13, 0.705), (12, 0.74), (0, 0.75)], 3), 0.005, 0.016, 3.0), BLUE, "body", fuse=False)
    for i, (z, th, h) in enumerate(((0.52, 27, 0.056), (0.33, 28, 0.056))):
        b.add(f"spot{i}", cutout(at, [(th + 8.6 * math.cos(q), z + h * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.004, 0.008, 3.0), WHITE, "body", fuse=False, mirror=True)


def add_flippers(b):
    """Each a long flat board, thick along its middle, dark with a pale end cut round."""
    s, C = flat_limb(lambda a, c, l: W(a, c, np.asarray(l) + 0.12 * np.asarray(a) ** 2), FLIP, [(0.0, BLUE, BLUE), (0.2, BLUEDK, BLUE), (0.4185, BLUEDK, BLUELT), (0.42, ICEDK, ICE)], bow=0.055)
    b.add("flipper", s, None, "wing{s}", tint=C, fuse=False, mirror=True)
    b.add("shoulder", tube([(0.095, 0.0, 0.73), (0.146, 0.004, 0.68), W(0.03, -0.006, -0.012), W(0.13, -0.012, -0.006)], [0.07, 0.07, 0.062, 0.04]), BLUE, "wing{s}", mirror=True)


def add_head(b, t):
    mask = [(206, 188), (204, 121), (210, 117), (216, 110), (221, 130), (230, 121), (247, 119), (258, 126), (264, 143), (265, 166), (260, 188), (248, 198), (234, 194), (221, 184)]
    b.paint(M.area(mask, 0.0075, near=(0, 0.0, 0.9)), ICE)
    # the gold lobes: from the beak along each brow, out broad over the head and round its side
    A = [(211, 173), (216, 152), (226, 130), (238, 107), (254, 85), (268, 70), (279, 64)]
    B = [(211, 173), (222, 166), (231, 146), (241, 131), (252, 121), (264, 118), (273, 127), (280, 136), (287, 118), (290, 96), (287, 75), (279, 64)]
    def lobe(u, v, l):
        u, v = np.asarray(u, float), np.asarray(v, float); z = v; x = u
        for _ in range(4):
            y = np.interp(z, [0.86, 0.93, 1.0, 1.08, 1.25], [-0.214, -0.206, -0.178, -0.128, -0.06]) + 2.4 * np.maximum(x - 0.075, 0) ** 1.6 * np.interp(z, [0.95, 1.1, 1.25], [1.5, 1.0, 0.5])
            x = (u - y * M.r[1]) / M.r[0]; z = (v - x * M.u[0] - y * M.u[1]) / M.u[2]
        return np.stack([x, y, z], -1) + np.multiply.outer(np.broadcast_to(np.asarray(l, float), np.shape(u)), unit(0.25, -0.85, 0.45))
    s, uv, d = cushion(lobe, M.flat(A), M.flat(B), 0.016, 0.014, n=44, m=15)
    b.add("lobe", s, None, "head", tint=ramp(uv[:, 1] + 0.03 * d, [(0.88, GOLD), (1.02, GOLDLT), (1.14, GOLD), (1.26, GOLDDK)]), fuse=False, mirror=True, surface="shell")
    b.add("beak", outward(tube([(0, -0.15, 0.935), (0, -0.2, 0.915), (0, -0.243, 0.893), (0, -0.268, 0.872)], [0.05, 0.052, 0.042, 0.018], seg=20)), GOLDLT, "head", fuse=False, surface="shell")
    b.add("lowbeak", outward(tube([(0, -0.16, 0.876), (0, -0.21, 0.862), (0, -0.245, 0.858)], [0.044, 0.041, 0.02], seg=18)), GOLDDK, "head", fuse=False, surface="shell")
    b.add("ridge", outward(blade([(0, -0.19, 0.93), (0, -0.196, 0.965), (0, -0.19, 1.005)], [0.028, 0.02, 0.001], (0, 1, 0.2), 0.7)), GOLD, "head", fuse=False, surface="shell")


EYE = [(-1.0, 0.28), (-0.4, 0.44), (0.3, 0.7), (0.98, 0.98), (1.0, 0.2), (0.74, -0.5), (0.2, -0.92), (-0.42, -0.84), (-0.86, -0.32)]


def prinplup(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); t = b.skin(0.0095, 4); add_front(b); add_head(b, t); add_flippers(b)
    b.build(voxel=0.0088, smooth=4, band=0.006, wband=0.03)
    g.follow(k.ob, lambda P: smoothstep(0.64, 0.84, P[:, 2]))
    web(b, (0.135, -0.035), 14, 1.0, GOLD); webs(b, GOLDDK, 0.0085)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = M.hit(tree, 239, 169)
    g.eyes_of(b, tree, p, unit(*(n + (0, 0, 0.05))), (0.058, 0.0545), EYE, [(None, WHITE, None), (so.oval(0.35, 0.68, (-0.08, -0.08), n=24), "#1766B8", None), (so.oval(0.17, 0.42, (-0.08, -0.06), n=18), "#0A0E18", None), (so.oval(0.09, 0.16, (-0.2, 0.2), n=10), "#FFFFFF", None)],
              "#13202E", brow=(0.2, 0.42), line=0.25, fine=0.014, rim=1.08, lashes=([(-1.12, 0.26), (0.0, 0.62), (1.2, 1.12)], 0.0125))
    k.export(out)


if __name__ == "__main__":
    prinplup(*args())
