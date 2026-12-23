# Cresselia sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cresselia.py -- <the export's Cresselia.glb> <out.glb>
#
# From the 3D picture: the moon as a swan. A full breast and a body that runs out behind into one long flat point, blue
# above and gold beneath; a slender neck in one curve, gold down its front; a small golden face with a sharp beak under a
# magenta cap, set in the hollow of a great golden moon: a shell behind the head with three horns, one high over the crown
# and one forward and down past either cheek. Two magenta petals fold over the breast. Three veils of light: one great
# loop from flank to flank that rises behind the back, and a pointed one out and down from either side, each a broad band
# of white, rose and deep rose round an open heart.
# (Measured on the picture: were the high veil one of a pair its fellow would show over the neck; and the two lower horns
# of the moon stand at one height, a hand's breadth out to either side.)
#
# Place is dialga.py's. The export's joints: body (0, 0, 0.262), head (0, -0.163, 0.604), wings (+-0.07, 0.02, 0.272).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, srgb, inside, smoothstep, unit, spline, polygon, eye_look, outward, sibling, args

Place = sibling("dialga").Place

BLUE, GOLD, GOLD2, MAGENTA, MAGENTA2 = "#86B9EE", "#F3D980", "#D4B765", "#C76DA6", "#A9558C"
LIGHT = ("#FFF4FB", "#FBCFE8", "#F09ACD", "#FCE0F2")                                    # a veil's bands, from its rim to its heart
INK, IRIS = "#6B2A3C", "#D660A8"

BODY = (np.array([0, 0.01, 0.335]), np.array([0.13, 0.165, 0.118]))
NECK = [(0, -0.055, 0.39), (0, -0.112, 0.475), (-0.003, -0.133, 0.56), (-0.01, -0.158, 0.645), (-0.014, -0.18, 0.7)]
NECK_R = [0.096, 0.058, 0.041, 0.036, 0.036]
TAIL = [(0.0, 0.09, 0.355), (0.01, 0.22, 0.35), (0.04, 0.36, 0.338), (0.075, 0.49, 0.33)]
HEAD = dict(c=(-0.014, -0.185, 0.725), g=1.24, yaw=-20.0, pitch=0.0)


def add_body(k):
    def swan(V):
        """Full before, drawn out behind."""
        V = V.copy(); t = np.clip(V[:, 1], 0, 1); s = 1 - 0.34 * t ** 1.5
        V[:, 0] *= s; V[:, 2] = V[:, 2] * s + 0.12 * t
        return V
    k.add("body", ell(*BODY, deform=swan, sub=5), BLUE, "body")
    k.add("tail", blade(TAIL, [0.092, 0.066, 0.036, 0.004], (0, 0, 1), 0.58), BLUE, "body")
    k.add("root", tube(NECK[:3], NECK_R[:3], seg=22), BLUE, "body")
    k.add("neck", tube(NECK[2:], NECK_R[2:], seg=22), BLUE, "head")
    # the gold: the breast's and belly's front, the tail's underside, the neck's front
    c, r = BODY
    k.paint(lambda P: inside(0.5 - ((P - c) / r / np.linalg.norm((P - c) / r, axis=1)[:, None]) @ unit(0, -0.72, -0.7), 0.02) * inside(P[:, 2] - 0.42, 0.01), GOLD, on=["body", "root"])
    L = spline(TAIL, n=60)
    k.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], L[:, 1], L[:, 2]) + 0.012, 0.003) * inside(0.155 - P[:, 1], 0.003), GOLD, on=["tail", "body"])
    N = spline(NECK, n=120)
    def front(P):
        j = np.concatenate([((P[a:a + 4000, None] - N[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P), 4000)]); d = P - N[j]
        return inside(0.66 + d[:, 1] / (np.linalg.norm(d, axis=1) + 1e-9), 0.03) * inside(0.31 - P[:, 2], 0.004) * inside(np.linalg.norm(d, axis=1) - 0.12, 0.004)
    k.paint(front, GOLD, on=["root", "neck", "body"])
    # the two petals folded over the breast
    sh = dict(fuse=False, mirror=True, surface="skin")
    q = np.linspace(0, 1, 15)
    k.add("petal", blade(spline([(0.006, -0.142, 0.446), (0.05, -0.15, 0.404), (0.092, -0.112, 0.348), (0.116, -0.05, 0.305), (0.122, -0.005, 0.285)], n=15), 0.049 * np.sin(math.pi * np.clip(q * 0.94 + 0.05, 0, 1)) ** 0.62, unit(0.72, -0.68, 0.12), 0.5), MAGENTA, "body", **sh)


# ---- the head and its moon ---------------------------------------------------------------------------------------------------
SKULL = (np.array([0, -0.004, 0.0]), np.array([0.05, 0.06, 0.056]))
HORNS = [np.array(p) for p in ((0.0, -0.055, 0.225), (0.142, -0.112, -0.098), (-0.142, -0.112, -0.098))]
SIDES = [np.array(p) for p in ((0.063, -0.008, 0.045), (0.0, 0.03, -0.085), (-0.063, -0.008, 0.045))]           # where the rim runs between two horns
BACK = np.array([0, 0.112, 0.045])


def add_head(k):
    h = Place(k, **HEAD)
    h.add("skull", ell(*SKULL), GOLD)
    h.add("beak", tube([(0, -0.03, -0.012), (0, -0.075, -0.028), (0, -0.115, -0.05), (0, -0.15, -0.073)], [0.043, 0.03, 0.017, 0.003]), GOLD)
    h.add("cap", outward(ell((0, -0.02, 0.036), (0.045, 0.062, 0.046), rot=(38, 0, 0))), MAGENTA, fuse=False, surface="skin")
    # the moon: a shell whose rim runs from horn to horn, each side a hollow curve, thick at the back, thin at the rim
    E = []
    for i in range(3):
        a, b, m = HORNS[i], HORNS[(i + 1) % 3], SIDES[i]
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]; q = (m - 0.25 * (a + b)) * 2
        E.append((1 - t) ** 2 * a + 2 * t * (1 - t) * q + t ** 2 * b)
    E = np.concatenate(E); n = len(E); rows = 13
    def shell(depth):
        R = []
        for t in np.linspace(0.06, 1, rows):
            P = BACK + (E - BACK) * np.array([math.sin(t * math.pi / 2), 1 - math.cos(t * math.pi / 2), math.sin(t * math.pi / 2)])       # round as a bowl
            o = P - np.array([0, -0.05, 0.0]); o /= np.linalg.norm(o, axis=1, keepdims=True)
            R.append(P - o * (depth * (1 - t ** 2.2) + 0.004 * (depth > 0)))
        return np.concatenate(R)
    A, B = shell(0.0), shell(0.03); V = np.concatenate([A, B]); m = len(A); F = []
    for i in range(rows - 1):
        for j in range(n):
            p = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]
            F += [p, [m + q for q in p[::-1]]]
    F += [[(rows - 1) * n + j, (rows - 1) * n + (j + 1) % n, m + (rows - 1) * n + (j + 1) % n, m + (rows - 1) * n + j] for j in range(n)]
    F += [list(range(n))[::-1], [m + j for j in range(n)]]
    h.add("moon", outward((V, F)), GOLD, fuse=False, surface="skin")
    return h


# ---- the veils ------------------------------------------------------------------------------------------------------------------
def veil(k, name, o, along, across, L, W, hole, bone, full=0.55, cup=0.0, thick=0.017, mirror=False, cuts=(0.0, 0.24, 0.52, 0.78, 1.0), n=72, sharp=0.0):
    """
    A veil of light: a drop-shaped band about an open heart, in the plane of along and across from its root o: L long, W
    half its width, full how much of that width it keeps toward its root; hole: (where the heart begins and ends along
    it, and its half width); cup bows it. sharp draws its far end to a point. Four bands of light, a piece to each.
    """
    d = unit(*along); b = np.array(across, float); b = unit(*(b - d * (b @ d))); c = np.cross(d, b); o = np.array(o, float)
    f = np.linspace(0, 2 * math.pi, n, endpoint=False)
    def drop(a0, a1, w):
        s = (1 - np.cos(f)) / 2; keep = full + (1 - full) * s
        if sharp:                                                                           # a point at its far end
            s = 1 - np.abs(1 - f / math.pi)
            return a0 + (a1 - a0) * s, w * np.where(f < math.pi, 1, -1) * s ** 1.3 * (1 - s) ** 0.85 / 0.2355
        return a0 + (a1 - a0) * s, w * np.sin(f) * keep
    (A0, B0), (A1, B1) = drop(0.0, L, W), drop(*hole)
    def at(v, lift):
        a, y = A0 + (A1 - A0) * v, B0 + (B1 - B0) * v
        return o + a[:, None] * d + y[:, None] * b + (cup * (y / W) ** 2 * W + lift)[:, None] * c
    for i in range(4):
        v0, v1 = cuts[i], cuts[i + 1]; g = [(0.25, 0.9), (0.9, 1.0), (1.0, 0.9), (0.9, 0.25)][i]
        P = [at(v0, np.full(n, thick / 2 * g[0])), at(v1, np.full(n, thick / 2 * g[1])), at(v1, np.full(n, -thick / 2 * g[1])), at(v0, np.full(n, -thick / 2 * g[0]))]
        V = np.concatenate(P); F = [[q * n + j, q * n + (j + 1) % n, ((q + 1) % 4) * n + (j + 1) % n, ((q + 1) % 4) * n + j] for q in range(4) for j in range(n)]
        k.add(f"{name}{i}", outward((V, F)), LIGHT[i], bone, fuse=False, mirror=mirror, surface="glow")


def add_veils(k):
    veil(k, "train", (0, 0.075, 0.375), (0.09, 0.62, 0.72), (1, -0.1, 0), 0.6, 0.255, (0.13, 0.42, 0.105), "body", full=0.42, cup=-0.22)
    veil(k, "wing", (0.075, -0.01, 0.35), (0.86, 0.14, -0.41), (0.45, 0.35, 0.82), 0.5, 0.112, (0.13, 0.355, 0.041), "wing{s}", full=0.8, cup=0.1, mirror=True, sharp=1.0)


def soften(k, ob, loose):
    """The great veil hangs on both wings' bones and the body's, each side more on its own, so it beats like a sheet and is
    never torn down its middle."""
    at = len(k.surfaces[k.name][0]); g = {q.name: q for q in ob.vertex_groups}
    for name, n in loose:
        if name.startswith("train"):
            for i in range(at, at + n):
                x = ob.data.vertices[i].co[0]; r = float(smoothstep(-0.2, 0.2, x))
                g["body"].add([i], 0.6, "REPLACE"); g["wingR"].add([i], 0.4 * r, "REPLACE"); g["wingL"].add([i], 0.4 * (1 - r), "REPLACE")
        at += n


ALMOND = [(-1.0, -0.55), (-0.62, 0.1), (0.0, 0.6), (0.6, 0.82), (1.0, 0.72), (0.86, 0.05), (0.42, -0.52), (-0.15, -0.8), (-0.68, -0.8)]


def eye(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[np.hypot((u - 0.12) / 0.42, (v - 0.1) / 0.5) < 1] = srgb("#8E2A6C")
    c[np.hypot((u - 0.2) / 0.22, (v - 0.26) / 0.24) < 1] = (1, 1, 1)
    return c


def cresselia(src, out):
    k = Kit(src, coat="skin")
    add_body(k)
    h = add_head(k)
    add_veils(k)
    for s in (1, -1):                                                                      # the blue mark under each eye
        k.decal(h.at((0.044 * s, -0.012, -0.028)), h.way((s, -0.25, -0.1)), (0.02, 0.016), BLUE, up=h.way((0, 0, 1)), eps=0.003, rings=8, segs=48,
                outline=polygon([(-1, 0.05), (0.9, 0.95), (0.9, -0.95)] if s > 0 else [(1, 0.05), (-0.9, 0.95), (-0.9, -0.95)]))
    loose = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = k.build(voxel=0.0052, smooth=4, band=0.005, wband=0.05)
    soften(k, ob, loose)
    steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
    E = []
    for s in (1, -1):
        n = h.way((0.8 * s, -0.6, 0.02)); p = h.at((0.04 * s, -0.036, -0.004))
        E.append((steady(k, p, n, reach=0.002), n))
    lid = [tuple(p[:2]) for p in spline([(*p, 0) for p in ALMOND], per=4, closed=True)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.036, 0.029), lid, eye, GOLD, INK, rimwide=1.2, shut=1.0, line=0.19, rings=24, segs=80))
    k.export(out)


if __name__ == "__main__":
    cresselia(*args())
