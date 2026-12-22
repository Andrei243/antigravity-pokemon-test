# Ferrisle (No. 2131 of our own, grown from Lapras) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ferrisle.py -- <the export's Ferrisle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2131-Ferrisle.jpg): Lapras grown old and vast in cold water: its blue
# deepened to the teal of a fjord, its cream to plates of pale ice down a longer neck, the button of a horn to a lance of
# ice, frost standing in blades along its nape, its jaw and the edges of its flippers. The knobbled shell has become an
# island: a deck of split grey rock wider than the beast, with drifts of snow on it, a crest of ice down its middle and
# small pines of ice in groves; and it has a tail now, studded with ice. It rests on its flippers' tips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, hull, slab, srgb, inside, smoothstep, unit, on_ell, spline, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

TEAL, DEEP, LIGHT = "#1F8191", "#1A5C74", "#3C9FA8"
PLATE, FOAM, SEA, SLATE, LINE = "#DCF1F4", "#C3E6E9", "#7FC0C6", "#7E9DB8", "#6FA9B8"
ICE, ICE2, ICE3 = "#D9EEF5", "#B5D8E6", "#8DBCD1"
ROCK = ("#8F8C86", "#7F7C77", "#9C9993", "#77757A")
TOP, SNOW, INK = "#A5A39D", "#DFECF1", "#10242E"

SC = 1.27                                                                             # the head's measure
H = np.array([0, -0.35, 0.955])


def at(x, y, z):
    return H + np.array([x, y, z]) * SC


def chip(k, name, p, d, L, w, n, colour, bone, mirror=False, t=0.4, sunk=0.25):
    """A shard of ice: flat-faced, broad where it is sunk, drawn to one point."""
    p, d = np.array(p, float), unit(*d)
    n = np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    b, m = p - d * L * sunk, p + d * L * 0.28
    P = [b + s * w * 0.75, b - s * w * 0.75, b + n * w * t, b - n * w * t, m + s * w, m - s * w * 0.8, m + n * w * t * 1.1, m - n * w * t, p + d * L]
    k.add(name, hull(P, merge=1), colour, bone, fuse=False, mirror=mirror, surface="shell")


# ---- the beast --------------------------------------------------------------------------------------------------------------
NECK = [(0, -0.17, 0.35), (0, -0.285, 0.45), (0, -0.325, 0.57), (0, -0.295, 0.7), (0, -0.265, 0.82), (0, -0.29, 0.92)]
NRAD = [0.165, 0.135, 0.108, 0.09, 0.082, 0.08]
NC = spline(NECK, n=121); NT = np.gradient(NC, axis=0); NT /= np.linalg.norm(NT, axis=1, keepdims=True)
NS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(NC, axis=0), axis=1))])


def round_neck(P):
    """The nearest place along the neck, and how far round from its front (radians)."""
    j = np.concatenate([((P[a:a + 3000, None, :] - NC[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P), 3000)])
    q = P - NC[j]; q = q - NT[j] * (q * NT[j]).sum(1, keepdims=True); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9
    f = np.array([0, -1.0, 0])[None] - NT[j] * (NT[j] @ np.array([0, -1.0, 0]))[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True)
    return j, np.arccos(np.clip((q * f).sum(1), -1, 1))


def add_body(k):
    k.add("trunk", ell((0, 0.1, 0.295), (0.205, 0.33, 0.135)), TEAL, "body")
    k.add("breast", ell((0, -0.14, 0.315), (0.175, 0.17, 0.155)), TEAL, "body")
    k.add("neck", tube(NECK, NRAD, seg=28, per=10), TEAL, "neck")
    T = [(0, 0.34, 0.29), (0.03, 0.465, 0.295), (0.075, 0.555, 0.245), (0.115, 0.605, 0.165), (0.13, 0.62, 0.1)]
    k.add("tail", tube(T, [0.1, 0.07, 0.05, 0.034, 0.012]), TEAL, "body")
    L = spline(T, n=41)
    for i, j in enumerate((9, 15, 21, 27)):
        d = np.cross(np.cross(L[j + 1] - L[j - 1], (0, 0, 1.0)), L[j + 1] - L[j - 1]); d = unit(*(unit(*d) + (0.25, 0.3, 0)))
        r = np.interp(j / 40, np.linspace(0, 1, 5), [0.1, 0.07, 0.05, 0.034, 0.012])
        chip(k, f"stud{i}", L[j] + d * r * 0.8, d, 0.062 - 0.006 * i, 0.021, (1, -0.4, 0), ICE, "body", t=0.8)
    # the pale plates: under the body, and up the front of the neck in chevrons
    neck = ["neck", "breast"]
    wide = lambda j: np.interp(NS[j] / NS[-1], [0, 0.3, 0.7, 1], [1.0, 0.98, 0.9, 0.95])
    def front(P):
        j, a = round_neck(P)
        return inside((a - wide(j)) * 0.1, 0.004) * (P[:, 1] < -0.12) * (P[:, 2] > 0.24)
    k.paint(lambda P: inside(P[:, 2] - 0.232, 0.005) * (P[:, 1] < 0.4), SLATE, on=["trunk", "breast", "tail"])
    k.paint(front, PLATE, on=neck)
    k.paint(lambda P: front(P) * smoothstep(0.47, 0.33, P[:, 2]), SEA, on=neck)
    k.paint(lambda P: front(P) * smoothstep(0.33, 0.25, P[:, 2]), SLATE, on=neck)
    k.paint(lambda P: 0.7 * front(P) * smoothstep(0.72, 0.86, P[:, 2]), SLATE, on=neck)
    def lines(P):
        j, a = round_neck(P)
        f = ((NS[j] + 0.055 * a) / 0.066) % 1.0
        return front(P) * inside(np.minimum(f, 1 - f) * 0.066 - 0.0055, 0.0075)
    k.paint(lines, LINE, on=neck)
    def back(P):
        j, a = round_neck(P)
        return 0.75 * smoothstep(1.9, 2.7, a) * (P[:, 2] > 0.42)
    k.paint(back, DEEP, on=["neck"])
    # frost along the edge between them
    for i, j in enumerate((26, 36, 46, 56, 66, 76, 86, 96)):
        r = np.interp(j / 120, np.linspace(0, 1, 6), NRAD); a = wide(np.array([j]))[0] + 0.06
        f = np.array([0, -1.0, 0]) - NT[j] * (NT[j] @ np.array([0, -1.0, 0])); f /= np.linalg.norm(f)
        o = f * math.cos(a) + np.array([1.0, 0, 0]) * math.sin(a)
        chip(k, f"frost{i}", NC[j] + o * (r + 0.001), -NT[j] + o * 0.28 + np.array([0, 0.25, 0]), 0.062, 0.016, o, (ICE, ICE2)[i % 2], "neck", mirror=True, t=0.5)
    # the blades down its nape, two rows leaning apart
    for i, j in enumerate((116, 107, 98, 89, 80, 71, 62, 53)):
        r = np.interp(j / 120, np.linspace(0, 1, 6), NRAD)
        b = np.array([0, 1.0, 0]) - NT[j] * NT[j][1]; b /= np.linalg.norm(b)
        o = unit(*(b + (0.5, 0, 0)))
        chip(k, f"blade{i}", NC[j] + o * r * 0.9, o * 0.9 - NT[j] * 0.55, 0.115 - 0.008 * i, 0.03 - 0.0015 * i, (1, -0.3, 0.3), (ICE, ICE2)[i % 2], "head" if j > 100 else "neck", mirror=True, t=0.35)


def add_flippers(k):
    for tag, bone, P, R, n, m in (("fore", "leg{s}", [(0.13, -0.13, 0.275), (0.225, -0.16, 0.225), (0.315, -0.15, 0.145), (0.39, -0.1, 0.085), (0.435, -0.04, 0.045)], [0.062, 0.082, 0.086, 0.062, 0.014], (0.62, -0.42, 0.68), 7),
                                 ("hind", "hind{s}", [(0.12, 0.25, 0.255), (0.195, 0.31, 0.215), (0.27, 0.365, 0.15), (0.325, 0.41, 0.085), (0.35, 0.44, 0.05)], [0.05, 0.062, 0.062, 0.043, 0.01], (0.6, -0.3, 0.74), 5)):
        n = unit(*n)
        k.add(tag + "root", ell(np.array(P[0]) + (0.02, 0, 0.0), (0.085 if tag == "fore" else 0.07, 0.085 if tag == "fore" else 0.07, 0.06)), TEAL, bone, mirror=True)
        k.add(tag, blade(P, R, n, 0.3), TEAL, bone, mirror=True)
        L = spline(P, n=41); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        w = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 5), R)
        # ice: long feathers along the trailing edge, chips along the leading one, and slate beneath
        for i in range(m):
            j = int(np.interp(i, [0, m - 1], [13, 38])); s = np.cross(n, T[j]); s = s if s[1] > 0 else -s
            g = w[j] / 0.086
            chip(k, f"{tag}quill{i}", L[j] + s * w[j] * 0.5 + n * 0.004, T[j] * 0.95 + s * 0.42, (0.15 if tag == "fore" else 0.105) * (0.75 + 0.35 * g), 0.0265 if tag == "fore" else 0.021, n, (ICE, ICE2)[i % 2], bone, mirror=True, t=0.34)
            if i < m - 1:
                j2 = min(j + 1, 36)
                chip(k, f"{tag}rime{i}", L[j2] - s * w[j2] * 0.8, T[j2] * 0.9 - s * 0.55, 0.062, 0.0185, n, (ICE2, ICE)[i % 2], bone, mirror=True, t=0.55)
        k.paint(lambda P_, n=n, L=L: (lambda j: inside(((P_ * np.where(P_[:, :1] < 0, -1, 1) ** np.array([1, 0, 0])[None] - L[j]) @ n) + 0.004, 0.005))(
            np.concatenate([(((P_[a:a + 3000] * np.where(P_[a:a + 3000, :1] < 0, -1, 1) ** np.array([1, 0, 0])[None])[:, None, :] - L[None]) ** 2).sum(2).argmin(1) for a in range(0, len(P_), 3000)])), SLATE, on=[tag])


def add_mouth(k, voxel, smooth):
    """The mouth's long mild line, laid along the very surface of the lips."""
    tree = sibling("kirinine").surface_of(k, voxel, smooth)
    for sg in (1, -1):
        L = [np.array(tree.find_nearest(Vector(at(sg * x, y, z)))[0]) for x, y, z in ((0.0, -0.2, -0.032), (0.016, -0.195, -0.034), (0.034, -0.165, -0.037), (0.046, -0.125, -0.036), (0.06, -0.08, -0.034), (0.076, -0.04, -0.02), (0.08, -0.018, -0.006))]
        k.add(f"lip{sg}", tube(L, [0.005, 0.0055, 0.0055, 0.0055, 0.0055, 0.005, 0.0015], seg=8, per=4), "#17414F", "head", fuse=False, surface="skin")


# ---- the island ---------------------------------------------------------------------------------------------------------------
DC, DTOP = np.array([0, 0.13]), 0.545


def shore(a, f=1.0):
    """The deck's edge a degrees round from the front toward +X: long, blunt before, ragged."""
    q = math.radians(a)
    r = 1 + 0.05 * math.sin(3 * q + 0.6) + 0.045 * math.sin(5 * q + 2.0) + 0.03 * math.sin(9 * q)
    return DC + np.array([math.sin(q) * 0.285, -math.cos(q) * 0.335]) * r * f


def add_deck(k):
    rs = np.random.RandomState(2131)
    A = [0, 27, 58, 84, 117, 148, 180, 207, 240, 268, 299, 330, 360]
    low = lambda a: 0.365 - 0.035 * math.cos(math.radians(2 * a))                       # it hangs lower at its sides than over the neck
    for i, (a0, a1) in enumerate(zip(A, A[1:])):
        out_, P = 1.0 + rs.uniform(-0.03, 0.035), []
        a0 += 0.9; a1 -= 0.9
        for a in (a0, (a0 + a1) / 2, a1):
            top = DTOP + rs.uniform(-0.012, 0.008)
            for f, z in ((0.985, top), (0.6, DTOP - 0.004), (1.03, top - 0.03), (0.96 + rs.uniform(-0.05, 0.05), 0.46), (0.74, low(a)), (0.45, low(a) + 0.005)):
                P.append((*shore(a, f * out_), z))
        k.add(f"cliff{i}", hull(P, merge=5), ROCK[i % 4], "body", fuse=False, surface="shell")
        # a lower block set against it, so the face breaks in steps
        a = (a0 + a1) / 2 + rs.uniform(-5, 5); h = rs.uniform(0.07, 0.1); w = (a1 - a0) * 0.33
        z = 0.375 + rs.uniform(0, 0.03) + 0.02 * (math.cos(math.radians(a)) > 0.5)
        P = [(*shore(a + s * w, f), zz) for s in (-1, 1) for f, zz in ((0.99, z + h), (0.75, z + h * 1.05), (1.0, z + h * 0.45), (0.8, z - 0.01), (0.65, z))]
        k.add(f"ledge{i}", hull(P, merge=5), ROCK[(i + 2) % 4], "body", fuse=False, surface="shell")
    k.add("floor", hull([(*shore(a, 0.8), z) for a in range(0, 360, 24) for z in (DTOP - 0.05, DTOP + 0.003)], merge=3), TOP, "body", fuse=False, surface="shell")
    # snow lying on it
    for i, (x, y, rx, ry, a) in enumerate(((0.03, 0.03, 0.1, 0.075, 0.3), (-0.08, 0.2, 0.09, 0.07, 1.0), (0.09, 0.27, 0.095, 0.075, 2.0), (0.17, 0.08, 0.055, 0.07, 0.0), (-0.17, 0.05, 0.06, 0.055, 2.5), (0.0, 0.385, 0.1, 0.05, 1.4), (-0.15, 0.33, 0.055, 0.05, 0.8))):
        pts = [(x + rx * (1 + 0.16 * math.sin(3 * t + a) + 0.1 * math.sin(5 * t + 2 * a)) * math.cos(t), y + ry * (1 + 0.16 * math.sin(3 * t + a) + 0.1 * math.sin(5 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
        k.add(f"snow{i}", slab(pts, (0, 0, DTOP + 0.006), (1, 0, 0), (0, 1, 0), 0.012), SNOW, "body", fuse=False, surface="skin")
    # the crest: a wall of ice down the middle whose peaks lean to the tail
    Y = [-0.15, -0.075, 0.005, 0.085, 0.165, 0.245, 0.32]
    for i, y in enumerate(Y):
        h = (0.065, 0.1, 0.112, 0.1, 0.082, 0.064, 0.044)[i]; x = 0.018 * math.sin(i * 1.3)
        P = [(x + sx * 0.034, y + dy, DTOP - 0.01) for sx in (-1, 1) for dy in (-0.05, 0.055)] + [(x + sx * 0.02, y + dy, DTOP + h * 0.42) for sx in (-1, 1) for dy in (-0.028, 0.05)] + [(x + 0.004, y + 0.055, DTOP + h), (x, y + 0.01, DTOP + h * 0.72)]
        k.add(f"crest{i}", hull(P, merge=2), (ICE2, ICE, ICE3)[i % 3], "body", fuse=False, surface="shell")


def pine(k, name, x, y, h, turn=0.0):
    """A small pine of ice: three skirts of ragged boughs, each narrower and paler than the one below, to a point."""
    p = np.array([x, y, DTOP - 0.004]); r = h * 0.36
    for i, (z0, z1, w, c) in enumerate(((0.0, 0.52, 1.0, ICE3), (0.27, 0.77, 0.76, ICE2), (0.54, 1.0, 0.5, ICE))):
        m = 14; V = [p + (0, 0, h * z1)]
        for j in range(m):
            q = turn + i * 0.4 + 2 * math.pi * j / m; g = (1.0 if j % 2 == 0 else 0.66) * w * r
            V.append(p + np.array([math.cos(q) * g, math.sin(q) * g, h * (z0 + (0.0 if j % 2 == 0 else 0.055))]))
        V.append(p + (0, 0, h * (z0 + 0.1)))
        Fc = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [[m + 1, 1 + (j + 1) % m, 1 + j] for j in range(m)]
        U, G = [], []
        for f in Fc:                                                                      # each face its own corners: ice, not wax
            G.append(list(range(len(U), len(U) + 3))); U += [V[q] for q in f]
        k.add(f"{name}_{i}", outward((np.array(U), G)), c, "body", fuse=False, surface="shell")


def add_head(k):
    s = SC
    k.add("skull", ell(H, (0.076 * s, 0.092 * s, 0.068 * s)), TEAL, "head")
    k.add("cheek", ell(at(0.036, -0.03, -0.026), (0.045 * s, 0.06 * s, 0.04 * s)), TEAL, "head", mirror=True)
    k.add("snout", tube([at(0, -0.04, -0.004), at(0, -0.115, -0.012), at(0, -0.16, -0.018)], [0.062 * s, 0.05 * s, 0.038 * s]), TEAL, "head")
    k.add("nostril", ell(at(0.022, -0.178, 0.006), (0.018 * s, 0.02 * s, 0.015 * s)), TEAL, "head", mirror=True)
    k.add("jaw", tube([at(0, -0.01, -0.052), at(0, -0.1, -0.05), at(0, -0.162, -0.044)], [0.046 * s, 0.038 * s, 0.028 * s]), PLATE, "head")
    # the pale jaw runs up the cheek in one long mild line
    k.paint(lambda P: inside(P[:, 2] - (H[2] - 0.036 * s + 0.0 * P[:, 1] + 0.32 * np.clip(P[:, 1] - (H[1] - 0.05), 0, 0.09)), 0.004) * (P[:, 1] < H[1] + 0.05) * (P[:, 2] > H[2] - 0.12), PLATE, on=["skull", "cheek", "snout", "jaw"])
    k.paint(lambda P: 0.6 * smoothstep(H[1] - 0.02, H[1] + 0.07, P[:, 1]) * (P[:, 2] > H[2] - 0.02), DEEP, on=["skull"])
    for sg in (1, -1):
        k.decal(at(0.03 * sg, -0.19, 0.012), unit(0.6 * sg, -0.8, 0.35), (0.0075, 0.005), INK, up=(0.4 * sg, 0, 1), eps=0.003, rings=4, segs=20)
    # frost on the jaw's corner and under the chin
    for i, (p, d, L) in enumerate((((0.075, -0.012, -0.03), (0.35, 1, 0.0), 0.085), ((0.066, -0.02, -0.055), (0.3, 1, -0.35), 0.085), ((0.05, -0.04, -0.075), (0.2, 0.7, -0.8), 0.07), ((0.022, -0.08, -0.08), (0.1, 0.5, -1), 0.055))):
        chip(k, f"beard{i}", at(*p), d, L, 0.0195, (1, -0.2, 0.2), (ICE, ICE2)[i % 2], "head", mirror=True, t=0.5)
    # the brows: a ridge of ice over each eye, drawn out behind in a long spike
    B = [at(*p) for p in ((0.03, -0.112, 0.036), (0.054, -0.082, 0.05), (0.072, -0.03, 0.062), (0.086, 0.045, 0.072), (0.1, 0.115, 0.09))]
    k.add("brow", lick(B, [0.005, 0.019, 0.022, 0.016, 0.0015], (0.3, -0.3, 1), 0.5), ICE, "head", fuse=False, mirror=True, surface="shell")
    for i, (p, d, L) in enumerate((((0.05, -0.062, 0.055), (0.2, 0.7, 0.8), 0.055), ((0.064, -0.02, 0.064), (0.2, 0.8, 0.65), 0.065), ((0.03, 0.0, 0.066), (0.1, 0.9, 0.6), 0.085), ((0.05, 0.045, 0.055), (0.25, 1, 0.3), 0.09))):
        chip(k, f"crown{i}", at(*p), d, L, 0.02, (1, 0, 0.3), (ICE2, ICE)[i % 2], "head", mirror=True, t=0.45)
    # the lance: a shaft of clear planes, broken once on its way up, a splinter beside it
    b, d = at(0, -0.075, 0.052), unit(0, -0.62, 1); a = np.array([1.0, 0, 0]); c = np.cross(d, a)
    ring = lambda t, r, off=(0, 0), n=5, q=0.3: [b + d * t + a * (r * math.cos(q + 2 * math.pi * i / n) + off[0]) + c * (r * math.sin(q + 2 * math.pi * i / n) + off[1]) for i in range(n)]
    k.add("lance", hull(ring(-0.03, 0.036) + ring(0.045, 0.036) + ring(0.15, 0.0235, (0.0, 0.004)) + [b + d * 0.27], merge=1), ICE, "head", fuse=False, surface="shell")
    k.add("lance2", hull(ring(-0.02, 0.028, (0.012, -0.012)) + ring(0.06, 0.028, (0.013, -0.012), q=0.9) + [b + d * 0.155 + a * 0.024 - c * 0.012], merge=1), ICE2, "head", fuse=False, surface="shell")
    k.add("splinter", hull(ring(-0.03, 0.022, (-0.008, 0.028)) + ring(0.03, 0.019, (-0.01, 0.034)) + [b + d * 0.11 - a * 0.014 + c * 0.052], merge=1), ICE3, "head", fuse=False, surface="shell")


def eye(u, v):
    """Pale as the ice, dark at its edge, a tall pupil."""
    c = np.tile(srgb("#CFE6EE"), (len(u), 1))
    c[np.hypot(u / 0.98, (v + 0.02) / 0.92) > 0.84] = srgb("#5F93A8")
    c[np.hypot((u - 0.04) / 0.24, (v - 0.04) / 0.72) < 1] = srgb(INK)
    c[np.hypot((u + 0.28) / 0.17, (v - 0.32) / 0.2) < 1] = (1, 1, 1)
    return c


CALM = [(-1.0, -0.45), (-0.5, 0.25), (0.0, 0.52), (0.55, 0.6), (1.0, 0.45), (0.85, -0.15), (0.4, -0.62), (-0.1, -0.78), (-0.6, -0.7)]


def ferrisle(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_flippers(k)
    add_deck(k)
    for i, (x, y, h) in enumerate(((0.165, -0.035, 0.2), (0.215, 0.035, 0.125), (0.135, 0.3, 0.215), (0.205, 0.255, 0.14), (0.085, 0.385, 0.13), (-0.16, -0.02, 0.165), (-0.21, 0.05, 0.115), (-0.14, 0.31, 0.2), (-0.205, 0.255, 0.13), (-0.08, 0.39, 0.12))):
        pine(k, f"pine{i}", x, y, h * 0.8, turn=i * 0.7)
    add_head(k)
    add_mouth(k, 0.0105, 4)
    k.build(voxel=0.0105, smooth=4, band=0.007, wband=0.05)
    n = unit(0.8, -0.58, 0.14)
    p = at(0.0665, -0.052, 0.013)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0028), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.043, 0.034), CALM, eye, TEAL, INK, rimwide=1.2, shut=1.08, line=0.19, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    ferrisle(*args())
