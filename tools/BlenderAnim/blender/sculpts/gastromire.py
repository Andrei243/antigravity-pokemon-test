# Gastromire (No. 2423 of our own, grown from Gastrodon) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gastromire.py -- <the export's Gastromire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2423-Gastromire.jpg) and its three views: Gastrodon grown into a deep
# teal tide slug. Its feelers are two long horns that sweep up and back, wrinkled at the root; its foot's lobes a waved
# skirt with an olive hem that opens like a cloak over an olive throat and belly; over its hump, on either side, the mantle:
# three ruffles one under another, the first standing up, each with a pale rolled hem; and rings and spots of pale sand on
# brow, neck, back and tail. Its lip hangs in lobes, as Gastrodon's foot did.
# Gastrodon's three ringed eyes are here two black beads in a thin pale ring.
# Joints: body (0, 0.24, 0.09), seg1 (0, 0.187, 0.116), seg2 (0, 0, 0.146), seg3 and head (0, -0.125, 0.262), tail (0, 0.374, 0.102).
# mark (a ring or a spot laid on the skin) and ruffle (a waved flounce with a rolled hem) are for other scripts too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, unit, on_ell, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
build_worn = sibling("scimitail").build_worn

TEAL, TEAL2, TEAL3 = "#2F6F7D", "#245866", "#4A909B"
HEM, HEM2 = "#B9CBB8", "#8FAE9F"
OLIVE, OLIVE2, OLIVE3 = "#968F6E", "#716C50", "#ADA684"
SAND, INK, BEADRING = "#DCD6B4", "#0B1C26", "#A9CCC4"

H, HR = np.array([0, -0.255, 0.478]), np.array([0.124, 0.112, 0.11])


def mark(b, tree, name, p, n, r, bone, colour, hole=0.0, lift=0.0022, mirror=False, squash=1.0, up=(0, 0, 1.0), seg=22):
    """A ring (hole: its inner radius as a share of r) or a spot, cast along -n on to the skin as a thin closed inlay."""
    p, n = np.array(p, float), unit(*n)
    h = tree.ray_cast(Vector(p + n * 0.25), Vector(-n))                    # its middle on the skin, its face with the skin's
    if h[0] is not None:
        around = [tree.find_nearest(h[0] + Vector(q) * r * 0.7)[1] for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        p, n = np.array(h[0]), unit(*(np.array(h[1]) + np.sum(around, 0)))
    x = np.cross(up, n); x /= np.linalg.norm(x); y = np.cross(n, x)
    rows = [hole, (1 + hole) / 2, 1.0] if hole else [0.5, 1.0]
    th = np.arange(seg) * 2 * math.pi / seg; G = []
    def land(u, v):
        q = p + x * u * r + y * v * r * squash; h = tree.ray_cast(Vector(q + n * 0.25), Vector(-n))
        return np.array(h[0]) if h[0] is not None and (h[0] - Vector(q)).length < r else q
    for g in rows:
        G += [land(g * math.cos(t), g * math.sin(t)) for t in th]
    G = np.array(G); m = len(rows); F = []
    q = lambda i, j: i * seg + j % seg
    top, low = G + n * lift, G - n * 0.004
    if hole:
        V = np.vstack([top, low]); o = m * seg
        for j in range(seg):
            for i in range(m - 1):
                F += [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], [o + q(i, j), o + q(i, j + 1), o + q(i + 1, j + 1), o + q(i + 1, j)]]
            F += [[q(m - 1, j), o + q(m - 1, j), o + q(m - 1, j + 1), q(m - 1, j + 1)], [q(0, j), q(0, j + 1), o + q(0, j + 1), o + q(0, j)]]
    else:
        c = land(0, 0); V = np.vstack([top, low, [c + n * lift, c - n * 0.004]]); o = m * seg
        for j in range(seg):
            F += [[2 * o, q(0, j), q(0, j + 1)], [2 * o + 1, o + q(0, j + 1), o + q(0, j)]]
            for i in range(m - 1):
                F += [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], [o + q(i, j), o + q(i, j + 1), o + q(i + 1, j + 1), o + q(i + 1, j)]]
            F += [[q(m - 1, j), o + q(m - 1, j), o + q(m - 1, j + 1), q(m - 1, j + 1)]]
    b.add(name, outward((V, F)), colour, bone, fuse=False, mirror=mirror)


def ruffle(b, name, base, dirs, long, waves, amp, bone, stops, hem, ph=0.0, droop=0.0, thick=0.011, roll=0.0085, mirror=True, nv=6, per=15, scallop=0.2, down=(0, 0, -1.0)):
    """
    A waved flounce: its root along base, falling along dirs by long (each at the base's own points), its free edge swung
    to and fro in waves of amp and drooping a little, coloured from root to edge, with a rolled hem of its own colour.
    """
    nu = int(waves * per) + 1; t = np.linspace(0, 1, nu); B = spline(base, n=nu); T = np.gradient(B, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    k = np.linspace(0, 1, len(base)); D = np.stack([np.interp(t, k, np.array(dirs, float)[:, i]) for i in range(3)], 1); D /= np.linalg.norm(D, axis=1, keepdims=True)
    L = np.interp(t, np.linspace(0, 1, len(long)), long); N = np.cross(T, D); N /= np.linalg.norm(N, axis=1, keepdims=True)
    w = 2 * math.pi * waves * t + ph; a = amp * np.clip(L / max(long), 0.35, 1) * (1 + 0.2 * np.sin(0.37 * w + 1))
    def at(u, v):
        s = v[0]; G = np.zeros((nu, nv, 3))
        for j, q in enumerate(s):
            G[:, j] = B + D * (L * q * (1 + scallop * q * np.cos(w + 0.9)))[:, None] + N * (a * q ** 1.25 * np.sin(w))[:, None] + T * (a * 0.5 * q ** 2 * np.sin(2 * w))[:, None] + np.array(down) * (droop * L * q * q)[:, None]
        return G
    V, F = outward(sheet(at, nu, nv, thick)); v = np.tile(np.linspace(0, 1, nv), nu)
    fold = 0.9 + 0.13 * np.repeat(np.sin(w), nv) * v
    b.add(name, (V, F), None, bone, tint=np.tile(ramp(v, stops) * fold[:, None], (2, 1)), fuse=False, mirror=mirror, surface="skin")
    E = at(None, np.linspace(0, 1, nv)[None])[:, -1]
    b.add(name + "hem", outward(tube(E, np.full(nu, roll), seg=6, per=1)), hem, bone, fuse=False, mirror=mirror, surface="skin")


def add_body(b):
    k = b.k
    def sole(V):
        V = V.copy(); V[:, 2] = np.maximum(V[:, 2], -0.9); return V
    k.add("trunk", ell((0, 0.12, 0.195), (0.185, 0.35, 0.2), deform=sole), TEAL, "seg2")
    k.add("rear", ell((0, 0.3, 0.165), (0.16, 0.255, 0.185), rot=(-18, 0, 0)), TEAL, "body")
    k.add("tail", ell((0, 0.43, 0.085), (0.12, 0.165, 0.09), deform=sole), TEAL, "tail")
    k.add("hump", ell((0, 0.15, 0.36), (0.142, 0.235, 0.232), rot=(-16, 0, 0)), TEAL, "seg1")
    k.add("cloak", tube([(0, -0.07, 0.17), (0, -0.13, 0.3), (0, -0.19, 0.41)], [0.185, 0.162, 0.13], seg=32), TEAL, "seg3")
    k.add("belly", tube([(0, -0.185, 0.137), (0, -0.215, 0.24), (0, -0.25, 0.35)], [0.142, 0.13, 0.093], seg=36, per=12), OLIVE, "seg3")
    k.add("skull", ell(H, HR), TEAL, "head")
    # the lip hangs over the olive mouth in lobes, a long one at each corner
    k.add("muzzle", ell((0, -0.318, 0.437), (0.106, 0.062, 0.05)), TEAL, "head")
    k.add("lobe", ell((0.036, -0.356, 0.412), (0.042, 0.026, 0.03)), TEAL, "head", mirror=True)
    k.add("drip", tube([(0.086, -0.322, 0.425), (0.099, -0.336, 0.385), (0.102, -0.34, 0.352)], [0.032, 0.023, 0.02]), TEAL, "head", mirror=True)
    k.add("mouth", ell((0, -0.325, 0.372), (0.062, 0.043, 0.026)), OLIVE3, "head")
    # the horns, wrinkled where they leave the brow
    P = [(0.058, -0.255, 0.545), (0.088, -0.272, 0.62), (0.108, -0.262, 0.705), (0.12, -0.215, 0.79), (0.126, -0.14, 0.862), (0.124, -0.085, 0.892)]
    k.add("horn", tube(P, [0.056, 0.044, 0.036, 0.028, 0.018, 0.0125], seg=18), TEAL, "head", mirror=True)
    L = spline(P, n=60)[4:32]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(T, (0, 1.0, 0)); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(T, X)
    for i, ph in enumerate((0.0, 2.1, 4.2)):
        q = ph + np.linspace(0, 2.4, 28); r = np.interp(np.arange(28), [0, 16, 27], [0.049, 0.038, 0.029])
        k.add(f"wrinkle{i}", tube((L + (X * np.cos(q)[:, None] + Y * np.sin(q)[:, None]) * r[:, None])[::3], np.interp(np.linspace(0, 1, 10), [0, 0.4, 1], [0.008, 0.0115, 0.003]), seg=8, per=2), TEAL, "head", mirror=True)
    for p in k.parts:
        p["V"][:, 2] = np.maximum(p["V"][:, 2], -0.004)
    soft = lambda x: np.clip(x, 0, 1)
    k.paint(lambda P: 0.55 * soft((0.2 - P[:, 2]) / 0.12) * soft((P[:, 1] + 0.14) / 0.05), TEAL2, on=["trunk", "rear", "tail", "cloak"])
    k.paint(lambda P: 0.5 * soft((P[:, 2] - 0.62) / 0.2), TEAL3, on=["horn", "wrinkle"])
    k.paint(lambda P: 0.75 * soft((0.075 - P[:, 2]) / 0.05), OLIVE2, on=["belly"])
    k.paint(lambda P: 0.8 * soft(1 - np.abs(P[:, 2] - 0.352) / 0.014) * soft((0.105 - np.abs(P[:, 0])) / 0.02), OLIVE2, on=["belly", "mouth"])      # the shade under the lip


def add_marks(b, tree):
    M = lambda *a, **kw: mark(b, tree, *a, SAND, **kw)
    R = 0.58
    # down the neck and on to the flank, a line of them on either side
    for i, (y, z, r, hole, bone) in enumerate(((-0.152, 0.512, 0.015, 0, "head"), (-0.142, 0.452, 0.034, R, "seg3"), (-0.11, 0.402, 0.014, 0, "seg3"), (-0.152, 0.395, 0.0125, 0, "seg3"), (-0.118, 0.342, 0.033, R, "seg3"),
                                               (-0.07, 0.31, 0.018, 0, "seg2"), (-0.105, 0.288, 0.011, 0, "seg3"), (-0.052, 0.245, 0.036, R, "seg2"), (0.004, 0.215, 0.015, 0, "seg2"), (-0.03, 0.188, 0.01, 0, "seg2"))):
        M(f"mark_n{i}", (0.15, y, z), (1.0, 0.0, 0.0), r, bone, hole=hole, mirror=True)
    # along the back and the tail, none level with another
    for i, (x, y, r, hole, bone) in enumerate(((0.022, 0.028, 0.032, R, "seg1"), (-0.03, 0.068, 0.017, 0, "seg1"), (0.03, 0.098, 0.014, 0, "seg1"), (-0.018, 0.145, 0.044, R, "seg1"), (0.046, 0.172, 0.022, 0, "seg1"), (0.018, 0.212, 0.013, 0, "seg1"), (0.03, 0.272, 0.04, R, "seg1"),
                                              (-0.042, 0.25, 0.017, 0, "seg1"), (-0.045, 0.325, 0.025, 0, "body"), (0.045, 0.352, 0.013, 0, "body"), (0.0, 0.372, 0.015, 0, "body"), (-0.036, 0.405, 0.036, R, "tail"), (0.05, 0.48, 0.027, R, "tail"), (0.03, 0.42, 0.014, 0, "tail"), (0.0, 0.47, 0.012, 0, "tail"))):
        M(f"mark_b{i}", (x, y, 0.5 if y < 0.3 else 0.3), (0, 0.1, 1.0), r, bone, hole=hole, up=(0, -1.0, 0))
    # on the brow
    for i, (x, z, r, hole) in enumerate(((0.008, 0.572, 0.024, R), (0.047, 0.553, 0.0105, 0), (-0.036, 0.545, 0.009, 0), (0.022, 0.532, 0.0085, 0))):
        M(f"brow{i}", (x, -0.32, z), (0.0, -0.75, 0.66), r, "head", hole=hole)


def add_skirt(b):
    base = [(0.074, -0.272, 0.372), (0.108, -0.232, 0.275), (0.135, -0.19, 0.17), (0.16, -0.12, 0.1), (0.172, 0.0, 0.085), (0.172, 0.14, 0.085), (0.155, 0.28, 0.08), (0.11, 0.41, 0.075), (0.045, 0.52, 0.07), (0.0, 0.54, 0.068)]
    dirs = [(0.8, -0.6, 0.05), (0.8, -0.6, -0.1), (0.8, -0.55, -0.35), (0.9, -0.1, -0.5), (0.9, 0, -0.5), (0.9, 0.05, -0.5), (0.85, 0.3, -0.45), (0.7, 0.7, -0.4), (0.3, 1, -0.38), (0.0, 1, -0.38)]
    ruffle(b, "skirt", base, dirs, [0.045, 0.066, 0.092, 0.105, 0.095, 0.098, 0.095, 0.095, 0.09, 0.09], 7.5, 0.017, "seg2", [(0, TEAL2), (0.35, TEAL), (0.86, TEAL), (0.9, OLIVE), (1, OLIVE)], OLIVE, thick=0.016, roll=0.0115, scallop=0.1, ph=0.8)


def add_mantle(b):
    root = [(0.105, -0.045, 0.42), (0.12, 0.05, 0.445), (0.125, 0.15, 0.445), (0.12, 0.26, 0.41), (0.11, 0.35, 0.345), (0.1, 0.4, 0.29)]
    lower = lambda dz, dx=0.0: [(x + dx, y + 0.004, z - dz) for x, y, z in root]
    S = [(0, TEAL2), (0.3, TEAL), (0.75, TEAL), (1, TEAL3)]
    # the lowest first: it hangs down the flank, spotted; the next stands out over it; the first stands up beside the hump
    ruffle(b, "ruffle3", lower(0.075, 0.018), [(0.75, -0.25, -0.5), (0.85, -0.05, -0.75), (0.85, 0, -0.75), (0.85, 0.1, -0.7), (0.8, 0.3, -0.6), (0.7, 0.6, -0.4)], [0.05, 0.13, 0.165, 0.165, 0.135, 0.09], 5.0, 0.021, "seg1", S, HEM, ph=0.4, droop=0.12)
    ruffle(b, "ruffle2", lower(0.02, 0.01), [(0.8, -0.3, 0.1), (0.95, -0.1, 0.0), (0.97, 0, -0.02), (0.95, 0.1, -0.02), (0.9, 0.35, 0.0), (0.8, 0.6, 0.0)], [0.05, 0.13, 0.17, 0.17, 0.145, 0.09], 4.5, 0.025, "seg1", S, HEM, ph=2.4, droop=0.22)
    ruffle(b, "ruffle1", root, [(0.35, -0.3, 0.8), (0.5, -0.12, 0.95), (0.55, 0.0, 0.95), (0.62, 0.15, 0.9), (0.75, 0.4, 0.75), (0.8, 0.6, 0.5)], [0.04, 0.115, 0.175, 0.19, 0.165, 0.085], 4.5, 0.024, "seg1", S, HEM, ph=0.9, droop=-0.02)


def add_eyes(b):
    k = b.k
    p, n = on_ell(H, HR, (0.46, -0.87, 0.17)); places = []
    for s in (1, -1):
        q = p * (s, 1, 1); m = unit(n[0] * s * 0.95, n[1], 0.04)
        places.append((steady(k, q, m, reach=0.0026), m))
    black, white, blue = srgb("#0A141C"), np.array([1.0, 1.0, 1.0]), srgb("#1C3C4C")
    def look(u, v):
        c = np.tile(black, (len(u), 1))
        c[(u / 0.62) ** 2 + ((v + 0.52) / 0.3) ** 2 < 1] = blue
        c[((u + 0.2) / 0.33) ** 2 + ((v - 0.4) / 0.3) ** 2 < 1] = white
        return c
    oval = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def lay(state):
        # a fierce bead is the open one, ring and all, cut off by the brow
        shape = [(u, min(v, 0.22 + 0.5 * u)) for u, v in oval] if state == "Fierce" else oval
        lay_eyes(k, "Open" if state == "Fierce" else state, places, (0.0235, 0.0295), shape, look, TEAL, BEADRING if state in ("Open", "Fierce") else INK, rimwide=1.2, line=0.2)
    k.eye_states(lay)


def gastromire(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); tree = b.skin(0.0075, smooth=4)
    add_marks(b, tree); add_skirt(b); add_mantle(b)
    # the line of the mouth on the olive under the lip
    P = []
    for x in np.linspace(-0.052, 0.052, 9):
        h = tree.ray_cast(Vector((x, -0.6, 0.366 + 7.0 * x * x)), Vector((0, 1, 0))); P.append(np.array(h[0]) + (0, -0.001, 0))
    k.add("mouthline", tube(P, [0.002, 0.004, 0.0045, 0.0045, 0.0045, 0.0045, 0.0045, 0.004, 0.002], seg=6, per=2), "#4A4632", "head", fuse=False)
    build_worn(b, ("mark", "ruffle", "skirt"), voxel=0.0075, smooth=4, band=0.006)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    gastromire(*args())
