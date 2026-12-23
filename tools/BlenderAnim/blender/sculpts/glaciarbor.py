# Glaciarbor (No. 2460 of our own, grown from Abomasnow) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glaciarbor.py -- <the export's Glaciarbor.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2460-Glaciarbor.jpg): Abomasnow grown old as a glacier: a hunched
# giant whose head hangs before its shoulders, a grey ape's face with pale eyes under brows of snow, a beard to its
# waist, a cloak of ice over the hump and shoulders, its hem in long points; arms to the ground ending in hands of old
# wood; bare branches through the cloak and out of its forearms, hung with icicles; for a tail a sawn log.
# For others: wood (a limb of grooved bark), icicles (hung along a limb, under a rime on its upper side), sawn (a log's
# end with its rings).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, frames, boxy, lathe, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lay_eyes = g.Bird, g.ramp, g.steady, g.lay_eyes
Fur = sibling("dambarel").Fur
rr = sibling("rimeripper"); tuft, talon, Round = rr.tuft, rr.talon, rr.Round

HIDE, HIDE2, FROST, FROST2 = "#9DBCCB", "#86A6B8", "#C6E0EA", "#B2D2DF"
CLOAK = [(0, "#BAD9E5"), (0.5, "#CAE4ED"), (0.85, "#D9EEF4"), (1, "#EDF8FB")]
CLOAK2 = [(0, "#AACEDD"), (0.5, "#BEDCE8"), (0.85, "#CDE6EF"), (1, "#E2F2F7")]
FACE, FACE2, INK, EYE = "#7B8186", "#989EA1", "#1F2329", "#D2F2FA"
BARK, BARK2, CLEFT, SAP, SAP2 = "#483F34", "#5A5042", "#282219", "#A08C70", "#6E5D48"
ICE, ICE2, ICE3 = "#8FC6DC", "#B9E0EC", "#E3F5FA"


def wood(b, name, pts, radii, bone, ridges=7, twist=0.6, seg=28, per=6, mirror=False, tones=(CLEFT, BARK, BARK2), seed=0, blunt=False):
    """A limb of old wood: ridges running along it with dark clefts between, each wandering a little; its end a point or cut flat."""
    P = spline(pts, per=per); m = len(P); t = np.linspace(0, 1, m); R = np.interp(t, np.linspace(0, 1, len(radii)), radii); T, A, B = frames(P)
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False); rs = np.random.RandomState(seed); h = rs.uniform(0, 6, 3); V, C = [], []
    for i in range(m):
        w = np.cos(ridges * (ang + twist * t[i]) + 0.9 * np.sin(2 * ang + 5 * t[i] + h[0]) + h[1]); s = np.clip(w * 0.5 + 0.5, 0, 1) ** 0.6
        r = R[i] * (0.86 + 0.18 * s + 0.05 * math.sin(t[i] * 13 + h[2]))
        V += [P[i] + r[j] * (math.cos(a) * A[i] + math.sin(a) * B[i]) for j, a in enumerate(ang)]
        C.append(ramp(s, [(0, tones[0]), (0.45, tones[1]), (1, tones[2])]))
    n = len(V); V += [P[0] - T[0] * R[0] * 0.3, P[-1] + T[-1] * (0 if blunt else R[-1] * 1.5)]; C.append(np.tile(srgb(tones[1]), (2, 1)))
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    F += [[n, (j + 1) % seg, j] for j in range(seg)] + [[n + 1, n - seg + j, n - seg + (j + 1) % seg] for j in range(seg)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.vstack(C), fuse=False, mirror=mirror, surface="shell")
    return P, R, T


def icicles(b, name, P, R, rows, bone, mirror=False, rime=(0.35, 1.0), fat=1.0):
    """Rime along the upper side of a limb from rime[0] to rime[1] of its length, and ice hung under it: (where along, how long)."""
    m = len(P); i0, i1 = int(rime[0] * (m - 1)), int(rime[1] * (m - 1)); Q = P[i0:i1 + 1] + np.array([0, 0, 1.0]) * (R[i0:i1 + 1] * 0.5)[:, None]
    q = np.linspace(0, 1, len(Q)); r = (R[i0:i1 + 1] * 0.7 + 0.002) * np.interp(q, [0, 0.12, 0.8, 1], [0.35, 1, 1, 0.7])
    b.k.add(f"{name}rime", tube(Q, r, seg=10, per=2), ICE2, bone, fuse=False, mirror=mirror, surface="shell")
    for i, (t, L) in enumerate(rows):
        j = t * (m - 1); a = int(min(j, m - 2)); p = P[a] * (1 - j + a) + P[a + 1] * (j - a); w = (0.011 + 0.07 * L) * fat; top = min(w * 0.8, R[a] * 0.8)
        V, F = tube([p + (0, 0, R[a] * 0.3), p - (0, 0, R[a] * 0.9), p - (0, 0, L * 0.45), p - (0, 0, L)], [top, w, w * 0.6, 0.0016], seg=8, per=3)
        b.add(f"{name}ice{i}", outward((V, F)), None, bone, tint=ramp((p[2] - V[:, 2]) / L, [(0, ICE2), (0.4, ICE), (1, ICE3)]), fuse=False, mirror=mirror, surface="shell")


def sawn(b, name, c, d, r, bone, rings=4):
    """A log's sawn end: a pale face with its rings, a lip of bark round it."""
    d = unit(*d); c = np.array(c, float)
    for i in range(rings * 2):
        q = r * (0.93 - 0.115 * i); b.k.add(f"{name}{i}", lathe(c, d, [(0, -0.01), (q, -0.01), (q, 0.004 + 0.0014 * i), (0, 0.004 + 0.0014 * i)], seg=28), (SAP, SAP2)[i % 2], bone, fuse=False, surface="shell")


HC = np.array([0, -0.165, 0.8])


def add_body(k):
    k.add("hump", ell((0, 0.055, 0.765), (0.27, 0.212, 0.215)), FROST, "body")
    k.add("chest", ell((0, -0.005, 0.6), (0.232, 0.19, 0.185)), HIDE, "body")
    k.add("belly", ell((0, 0.0, 0.42), (0.205, 0.178, 0.17)), HIDE, "body")
    k.add("hips", ell((0, 0.025, 0.31), (0.185, 0.155, 0.11)), HIDE, "body")
    k.add("thigh", ell((0.14, -0.008, 0.24), (0.112, 0.122, 0.13), rot=(0, 10, 0)), HIDE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.158, -0.02, 0.2), (0.168, -0.015, 0.115)], [0.1, 0.083]), HIDE, "leg{s}", mirror=True)
    k.add("foot", ell((0.176, -0.052, 0.036), (0.083, 0.105, 0.037), deform=boxy(2.3)), BARK, "leg{s}", mirror=True)
    for i, (dx, y) in enumerate(((-0.057, -0.128), (-0.017, -0.15), (0.026, -0.147), (0.064, -0.122))):
        k.add(f"toe{i}", ell((0.178 + dx, y, 0.03), (0.0235, 0.036, 0.027)), BARK, "leg{s}", mirror=True)
    # the head, hung forward of the shoulders: a cap of fur, a grey ape's face let into it
    k.add("neck", ell((0, -0.07, 0.755), (0.135, 0.13, 0.125)), FROST, "head")
    k.add("skull", ell(HC + (0, 0.0, 0.022), (0.128, 0.118, 0.12)), FROST, "head")
    k.add("face", ell(HC + (0, -0.064, -0.012), (0.094, 0.066, 0.086)), FACE, "head")
    k.add("socket", ell(HC + (0.046, -0.094, 0.012), (0.04, 0.034, 0.032)), FACE, "head", mirror=True)
    k.add("muzzle", ell(HC + (0, -0.108, -0.056), (0.073, 0.052, 0.048)), FACE, "head")
    k.add("nose", ell(HC + (0, -0.134, -0.014), (0.026, 0.026, 0.027)), FACE, "head")
    k.add("nostril", ell(HC + (0.026, -0.132, -0.023), (0.018, 0.021, 0.0155)), FACE, "head", mirror=True)
    k.add("lip", ell(HC + (0, -0.126, -0.082), (0.056, 0.035, 0.018)), FACE2, "head")



def add_cloak(b, tree):
    """Rows of long points of ice over the hump, each row under the next, the hem's the longest."""
    fur = Fur(b, tree); rs = np.random.RandomState(4); C = np.array([0, 0.05, 0.74])
    rows = [(-0.05, 25, 47, 0.27, 0.094, 0.045), (0.16, 22, 44, 0.26, 0.096, 0.02), (0.4, 18, 50, 0.25, 0.096, 0.016), (0.66, 14, 62, 0.23, 0.092, 0.016), (0.9, 8, 84, 0.2, 0.09, 0.022)]
    for r, (e, n, a0, L, w, fl) in enumerate(rows):
        for i in range(n):
            a = math.radians(a0 + (360 - 2 * a0) * (i + 0.5 * (r % 2) * (i < n - 1)) / (n - 1)); h = math.asin(e)
            d = np.array([math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)]); q = tree.ray_cast(Vector(C + d * 0.8), Vector(-d))
            if q[0][1] < -0.1 and abs(q[0][0]) < 0.15:
                continue
            side = abs(math.sin(a)); o = np.array([math.sin(a), -math.cos(a), 0])
            way = o * (0.25 + 0.9 * e) + (0, 0, -1)
            fur.tuft("cloak", q[0], way, L * rs.uniform(0.82, 1.18) * (1.12 if side > 0.75 and r == 0 else 1), w * rs.uniform(0.92, 1.12), CLOAK if (i + r) % 3 else CLOAK2, "body", flick=fl, bend=rs.uniform(-0.3, 0.3), sink=0.018, thick=0.32)
    # a few points standing off the hump's crest
    for i, (x, y, z, d) in enumerate(((0.0, 0.05, 0.965, (0.1, 0.55, 0.75)), (0.075, 0.09, 0.945, (0.4, 0.7, 0.55)), (-0.07, 0.085, 0.945, (-0.4, 0.7, 0.55)), (0.02, 0.16, 0.92, (0.1, 1, 0.3)), (0.13, 0.13, 0.9, (0.7, 0.8, 0.2)), (-0.13, 0.13, 0.9, (-0.7, 0.8, 0.2)), (0.03, -0.03, 0.97, (0.1, 0.4, 0.8)))):
        tuft(b, f"crest{i}", (x, y, z), d, 0.1, 0.085, (0, 0.2, 1), CLOAK, "body", flick=0.1)


def add_beard(b):
    """The beard: long locks hung from the cheeks and the chin to a point at the waist."""
    rs = np.random.RandomState(6); n = 0
    pale, cool = [(0, "#B9D9E6"), (0.35, "#DCEFF5"), (0.8, "#E6F5F9"), (1, "#BFDFEA")], [(0, "#8FB9CD"), (0.4, "#B5D6E4"), (1, "#A2CADB")]
    for r, (y, items) in enumerate(((-0.2, ((-0.135, 0.79, 0.27), (-0.108, 0.755, 0.33), (-0.072, 0.72, 0.36), (-0.03, 0.71, 0.4), (0.012, 0.71, 0.41), (0.052, 0.715, 0.38), (0.092, 0.735, 0.34), (0.125, 0.775, 0.29))),
                                    (-0.226, ((-0.122, 0.8, 0.22), (-0.092, 0.745, 0.27), (-0.05, 0.71, 0.33), (-0.008, 0.704, 0.37), (0.034, 0.708, 0.35), (0.074, 0.727, 0.29), (0.112, 0.775, 0.24))),
                                    (-0.25, ((-0.098, 0.755, 0.19), (-0.066, 0.708, 0.25), (-0.024, 0.694, 0.3), (0.02, 0.694, 0.31), (0.06, 0.705, 0.26), (0.096, 0.75, 0.2))))):
        for x, z, L in items:
            tuft(b, f"beard{n}", (x, y + 1.6 * x * x, z), (-x * 0.35 + rs.uniform(-0.04, 0.04), -0.05 + 0.1 * (r == 0), -1), L * rs.uniform(0.95, 1.05), 0.074, (x * 3, -1, 0), pale if (n + r) % 3 else cool, "head", flick=0.03, thick=0.5); n += 1
    # whiskers back over the cheeks and the cap's own locks
    for i, (x, y, z, d, L) in enumerate(((0.108, -0.17, 0.83, (0.5, 0.1, -1), 0.13), (0.126, -0.13, 0.86, (0.55, 0.3, -1), 0.14), (0.128, -0.1, 0.79, (0.4, 0.2, -1), 0.16))):
        tuft(b, f"whisker{i}", (x, y, z), d, L, 0.066, (1, -0.4, 0.1), CLOAK, "head", flick=0.12, mirror=True)
    for i, (x, y, z, d, L) in enumerate(((0.0, -0.235, 0.905, (0, 0.8, 0.6), 0.12), (0.05, -0.225, 0.9, (0.3, 0.8, 0.5), 0.12), (-0.05, -0.225, 0.9, (-0.3, 0.8, 0.5), 0.12), (0.03, -0.17, 0.935, (0.1, 1, 0.3), 0.13), (-0.035, -0.165, 0.935, (-0.1, 1, 0.3), 0.13), (0.09, -0.17, 0.905, (0.6, 0.9, 0.1), 0.12), (-0.09, -0.17, 0.905, (-0.6, 0.9, 0.1), 0.12))):
        tuft(b, f"cap{i}", (x, y, z), d, L, 0.075, (0, -0.2, 1), CLOAK if i % 2 else CLOAK2, "head", flick=0.1)


def add_brows(b):
    for i, (p, d, L, w) in enumerate((((0.008, -0.287, 0.818), (1, 0.2, 0.38), 0.125, 0.042), ((0.05, -0.266, 0.846), (1, 0.4, 0.62), 0.095, 0.04), ((0.03, -0.268, 0.852), (0.8, 0.3, 0.95), 0.08, 0.04))):
        tuft(b, f"brow{i}", p, d, L, w, (-0.1, -1, 0.5), [(0, "#C9E3EC"), (0.4, "#E8F6FA"), (1, "#F4FBFD")], "head", flick=0.05, thick=0.62, mirror=True)


def add_branches(b):
    """Bare branches: two from the cloak behind each shoulder and one behind the head's side, two small ones on the brow."""
    big = [(0.15, 0.13, 0.775), (0.262, 0.165, 0.845), (0.335, 0.175, 0.935), (0.415, 0.18, 1.062)]
    P, R, _ = wood(b, "bough", big, [0.052, 0.044, 0.033, 0.013], "body", mirror=True, seed=1)
    icicles(b, "bough", P, R, ((0.62, 0.1), (0.76, 0.125), (0.88, 0.16), (0.96, 0.09)), "body", mirror=True, rime=(0.5, 1))
    Q, S, _ = wood(b, "twig", [(0.305, 0.172, 0.9), (0.315, 0.165, 0.965), (0.342, 0.16, 1.02)], [0.024, 0.018, 0.008], "body", ridges=5, seg=16, mirror=True, seed=2)
    P, R, _ = wood(b, "low", [(0.2, 0.14, 0.7), (0.315, 0.17, 0.708), (0.385, 0.175, 0.715), (0.45, 0.17, 0.765)], [0.036, 0.03, 0.022, 0.009], "body", ridges=5, seg=18, mirror=True, seed=3)
    icicles(b, "low", P, R, ((0.6, 0.075), (0.75, 0.1), (0.9, 0.06)), "body", mirror=True, rime=(0.55, 1))
    P, R, _ = wood(b, "back", [(0.06, 0.17, 0.88), (0.1, 0.245, 0.94), (0.155, 0.285, 1.0), (0.2, 0.29, 1.072)], [0.04, 0.034, 0.024, 0.009], "body", ridges=5, seg=18, seed=5)
    icicles(b, "back", P, R, ((0.66, 0.08), (0.84, 0.11), (0.95, 0.06)), "body", rime=(0.55, 1))
    for i, (pts, r) in enumerate((([(0.066, -0.165, 0.9), (0.098, -0.172, 0.938), (0.118, -0.176, 0.985)], [0.02, 0.017, 0.007]), ([(0.092, -0.17, 0.93), (0.078, -0.178, 0.962), (0.076, -0.18, 0.982)], [0.012, 0.01, 0.005]))):
        P, R, _ = wood(b, f"horn{i}", pts, r, "head", ridges=4, seg=14, mirror=True, seed=6)
        icicles(b, f"horn{i}", P, R, (((0.8, 0.055),), ())[i], "head", mirror=True, rime=(0.45, 1), fat=0.8)


def add_tail(b):
    P, R, T = wood(b, "log", [(0.0, 0.09, 0.32), (0.07, 0.2, 0.255), (0.16, 0.295, 0.235), (0.245, 0.365, 0.275), (0.3, 0.405, 0.325)], [0.09, 0.09, 0.087, 0.086, 0.09], "tail", ridges=11, seg=44, twist=0.35, seed=7, blunt=True)
    sawn(b, "ring", P[-1], T[-1], 0.088, "tail")
    wood(b, "stub", [(0.17, 0.29, 0.29), (0.175, 0.28, 0.355), (0.18, 0.272, 0.39)], [0.034, 0.028, 0.024], "tail", ridges=5, seg=16, seed=8, blunt=True)
    for i, (x, z, L) in enumerate(((-0.09, 0.39, 0.11), (-0.04, 0.42, 0.12), (0.015, 0.43, 0.13), (0.07, 0.425, 0.12), (0.12, 0.395, 0.11))):
        tuft(b, f"skirt{i}", (x, 0.16, z), (x * 0.8, 0.45, -1), L, 0.082, (0, 1, 0.3), [(0, HIDE), (0.6, FROST2), (1, FROST)], "body", flick=0.08)


ARM = [(0.232, 0.03, 0.725), (0.312, 0.01, 0.6), (0.352, -0.012, 0.46), (0.362, -0.05, 0.32), (0.362, -0.072, 0.24)]
AR = [0.115, 0.098, 0.093, 0.1, 0.082]


def add_arms(b):
    k = b.k; rs = np.random.RandomState(9)
    k.add("arm", tube(ARM, AR, seg=20), HIDE, "arm{s}", mirror=True)
    k.paint(lambda P: smoothstep(0.52, 0.42, P[:, 2]), FROST, on=["arm"])
    tree = b.skin(0.0095, 3); fur = Fur(b, tree)
    for r, (z, n, L, w) in enumerate(((0.295, 16, 0.155, 0.05), (0.35, 15, 0.165, 0.05), (0.41, 14, 0.165, 0.05), (0.475, 12, 0.17, 0.05), (0.54, 9, 0.17, 0.052))):   # the shaggy forearm, its cuff in points
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / n; y = np.interp(z, [0.24, 0.32, 0.46, 0.6], [-0.072, -0.05, -0.012, 0.01]); x = np.interp(z, [0.24, 0.32, 0.46, 0.6], [0.362, 0.362, 0.352, 0.312])
            o = np.array([math.sin(a), -math.cos(a), 0]); q = tree.ray_cast(Vector(np.array([x, y, z]) + o * 0.13), Vector(-o))
            if q[0] is None or (r >= 3 and o[0] < -0.3):
                continue
            for s in (1, -1):
                fur.tuft("shag", np.array(q[0]) * (s, 1, 1), o * (0.12 * s, 0.12, 0) + (0, 0, -1), L * rs.uniform(0.85, 1.2), w * rs.uniform(0.85, 1.2), (CLOAK if (i + r) % 3 else CLOAK2) if r < 2 else [(0, FROST2), (0.6, FROST), (1, "#D9EDF4")], "arm" + "LR"[s > 0], flick=0.02, sink=0.014, thick=0.34, bend=0.3 * s * math.sin(i * 2.7))
    # hands of wood: a palm and four fingers bent under, each with its hook, a thumb before them
    k.add("palm", ell((0.362, -0.088, 0.188), (0.07, 0.062, 0.062)), BARK, "arm{s}", mirror=True)
    for i, (dx, dy, l) in enumerate(((-0.048, -0.03, 0.88), (-0.012, -0.046, 1.0), (0.027, -0.038, 0.97), (0.06, -0.012, 0.85))):
        p = np.array([0.362 + dx, -0.09 + dy, 0.172]); o = np.array([dx * 0.35, -0.03, 0])
        F = [p, p + o + (0, -0.012, -0.055 * l), p + o * 1.1 + (0, 0.006, -0.105 * l), p + o * 0.7 + (0, 0.045, -0.13 * l)]
        wood(b, f"finger{i}", F, [0.028, 0.026, 0.0215, 0.012], "arm{s}", ridges=4, seg=14, per=4, mirror=True, seed=20 + i)
        if i % 2:
            k.add(f"drip{i}", ell(p + o * 1.1 + (0, -0.026, -0.05 * l), (0.012, 0.009, 0.028), sub=2), ICE2, "arm{s}", fuse=False, mirror=True, surface="shell")
    p = np.array([0.3, -0.11, 0.2])
    wood(b, "thumb", [p, p + (-0.028, -0.025, -0.045), p + (-0.028, -0.034, -0.09), p + (-0.006, -0.03, -0.122)], [0.026, 0.024, 0.019, 0.01], "arm{s}", ridges=4, seg=14, per=4, mirror=True, seed=30)
    # the branches out of the forearms
    P, R, _ = wood(b, "spar", [(0.4, 0.0, 0.33), (0.447, 0.035, 0.415), (0.468, 0.06, 0.505), (0.482, 0.08, 0.635)], [0.041, 0.035, 0.026, 0.01], "arm{s}", ridges=6, seg=20, mirror=True, seed=11)
    icicles(b, "spar", P, R, ((0.62, 0.085), (0.78, 0.12), (0.92, 0.1)), "arm{s}", mirror=True, rime=(0.5, 1))
    wood(b, "sprig", [(0.455, 0.045, 0.45), (0.44, 0.05, 0.52), (0.445, 0.05, 0.565)], [0.02, 0.016, 0.007], "arm{s}", ridges=4, seg=14, mirror=True, seed=12)
    P, R, _ = wood(b, "sparlow", [(0.41, 0.0, 0.285), (0.462, 0.03, 0.335), (0.49, 0.045, 0.395)], [0.027, 0.022, 0.009], "arm{s}", ridges=5, seg=16, mirror=True, seed=13)
    icicles(b, "sparlow", P, R, ((0.7, 0.06), (0.92, 0.055)), "arm{s}", mirror=True, rime=(0.5, 1))


GLARE = [(-1.0, -0.5), (-0.5, 0.0), (0.05, 0.36), (0.6, 0.66), (1.0, 0.72), (0.96, 0.05), (0.6, -0.56), (0.0, -0.82), (-0.65, -0.86)]


def look(u, v):
    f = smoothstep(-0.6, 0.6, v)[:, None]; c = srgb(EYE) * (1 - f) + srgb("#7FC4DC") * f        # pale ice, shaded by the brow
    c[np.hypot(u - 0.0, (v + 0.2) * 0.85) < 0.21] = srgb(INK)
    return c


def glaciarbor(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    k.paint(lambda P: 0.55 * smoothstep(0.55, 0.42, np.abs(P[:, 2] - 0.62) + 0.35) * (P[:, 1] < 0), HIDE2, on=["chest"])
    k.paint(lambda P: 0.6 * smoothstep(0.075, 0.03, P[:, 0] ** 2 / 0.4 + (P[:, 2] - 0.5) ** 2), "#B4D0DC", on=["belly"])
    # the mouth, set down at its corners, and the furrows of the face
    tree = b.skin(0.009, 4); on = Round(tree)
    L = [on.front([x], [z], [0.0015])[0] for x, z in ((-0.058, 0.712), (-0.042, 0.73), (-0.02, 0.74), (0, 0.742), (0.02, 0.74), (0.042, 0.73), (0.058, 0.712))]
    k.add("mouth", tube(L, [0.004, 0.007, 0.0078, 0.0078, 0.0078, 0.007, 0.004], seg=8, per=4), INK, "head", fuse=False)
    for s in (1, -1):
        for i, pts in enumerate((((0.016, 0.79), (0.034, 0.772), (0.055, 0.768)), ((0.05, 0.765), (0.063, 0.748), (0.068, 0.728)))):
            k.add(f"furrow{s}{i}", tube([on.front([x * s], [z], [0.001])[0] for x, z in pts], [0.002, 0.0034, 0.0015], seg=6, per=4), "#34393F", "head", fuse=False)
        k.decal(on.front([0.0185 * s], [0.768], [0.0])[0], unit(0.25 * s, -1, -0.4), (0.0105, 0.006), "#2E3338", eps=0.003, rings=6, segs=24)
    n0 = len(k.parts); k.add("cover", tube(ARM[:3], [r * 1.12 for r in AR[:3]]), HIDE, "body", mirror=True); over = b.skin(0.0095, 3); del k.parts[n0:]
    tuft(b, "ear", HC + (0.108, 0.0, 0.025), (0.85, 0.35, 0.42), 0.09, 0.07, (0.2, -1, 0.3), [(0, FACE), (0.6, FACE), (1, "#565C62")], "head", flick=0.06, mirror=True)
    add_cloak(b, over); add_beard(b); add_brows(b); add_branches(b); add_tail(b)
    grown = b.grow(HC + (0, 0.06, -0.05), 1.12)                                             # the face must read at the game's size
    for i, (dx, y) in enumerate(((-0.057, -0.152), (-0.017, -0.176), (0.026, -0.172), (0.064, -0.146))):
        r = np.array([0.178 + dx, y, 0.036]); talon(b, f"claw{i}", [r + (0, 0.015, 0.004), r + (dx * 0.1, -0.02, 0.0), r + (dx * 0.2, -0.042, -0.03)], 0.034, (0, -0.5, 1), "leg{s}", [(0, CLEFT), (1, "#4A4136")], mirror=True)
    for i in range(9):                                                                      # the fringe over each foot
        a = 2 * math.pi * i / 9; o = np.array([math.sin(a), -math.cos(a), 0])
        tuft(b, f"anklet{i}", np.array([0.168, -0.018, 0.12]) + o * 0.074, o * 0.3 + (0, 0, -1), 0.09 * (1 + 0.15 * (i % 2)), 0.066, o, [(0, HIDE), (0.6, FROST2), (1, FROST)], "leg{s}", flick=0.06, mirror=True)
    b.build(voxel=0.0088, smooth=4, band=0.007, wband=0.05)
    n = unit(0.3, -0.95, 0.05); p = grown(on.front([0.047], [0.803], [0.0])[0])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.034, 0.026), GLARE, look, FACE, INK, rimwide=1.34, line=0.17))
    add_arms(b); b.build(name="arms", voxel=0.0095, smooth=3)
    k.export(out)


if __name__ == "__main__":
    glaciarbor(*args())
