# Mastiffdon (No. 2943 of our own, grown from Mabosstiff) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mastiffdon.py -- <the export's Mastiffdon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2943-Mastiffdon.jpg) and its three views: Mabosstiff grown into the old
# head of the family: the beard and the silver crest are gone and what is left is a bare grey mastiff's head, a third of its
# height, all brow and hanging flews, a scar drawn down through one heavy-lidded eye; its dark saddle has become a fur
# coat worn over the shoulders in two lengths, grey-green above and near black below; bare grey legs with dark claws; and
# what a player must see first, a heavy chain round the neck with a gold plate on the breast.
# The sheet's side view is written in its own pixels through at(X, Z, x).
# Joints: body (0, 0.053, 0.324), head (0, -0.159, 0.41), leg (0.106, -0.127, 0.259), hind (0.106, 0.212, 0.259),
# tail (0, 0.297, 0.378).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, loop, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl, ra, so = sibling("glacirune"), sibling("raitenko"), sibling("somnarna")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
tier = sibling("huggrizzle").tier
Fur = sibling("dambarel").Fur
gt = sibling("guillotyne")

GREY, GREYD, GREYL, WARM = "#7B818B", "#5C616E", "#8D939C", "#6C6C73"
COAT, COATL, COATD = "#465053", "#59646A", "#353D40"
LOW, LOWL, LOWD = "#2F3236", "#3D4146", "#212327"
EAR, NOSE, CLAW, INK, PUPIL, WHITE, SCAR, SCARD = "#303338", "#25272B", "#26282B", "#1D1F26", "#16171B", "#EDEBE4", "#C98C86", "#8C5A5C"
IRON, GOLD = ("#585D63", "#A9AFB6", "#26292D"), ("#C9A548", "#F3DC92", "#80652A")

PX = 0.591 / 463


def at(X, Z, x=0.0):
    y = (708 - X) * PX
    return np.array([x, y * (1.09 if y > 0 else 1.0), (633 - Z) * PX])


def rot_back(p, a):
    """A place at the back swung about the rump toward +X."""
    c = at(570, 0); d = p - c; r = math.radians(a)
    return np.array([c[0] + d[0] * math.cos(r) + d[1] * math.sin(r), c[1] + d[1] * math.cos(r) - d[0] * math.sin(r), p[2]])


def add_trunk(b):
    b.add("chest", ell(at(806, 372), (0.146, 0.118, 0.163)), LOW, "body")
    b.add("breast", ell(at(846, 410), (0.108, 0.066, 0.115), rot=(-14, 0, 0)), LOW, "body")
    b.add("withers", ell(at(776, 312), (0.108, 0.115, 0.1), rot=(-12, 0, 0)), LOW, "body")
    b.add("mid", ell(at(692, 394), (0.132, 0.15, 0.128)), LOW, "body")
    b.add("rump", ell(at(594, 398), (0.13, 0.095, 0.105)), LOW, "body")
    b.add("neck", tube([at(800, 318), at(842, 275), at(868, 240)], [0.118, 0.1, 0.085]), GREY, "head")


def add_legs(b):
    x = 0.108
    b.add("shoulder", ell(at(804, 440, x - 0.012), (0.056, 0.066, 0.084)), GREY, "leg{s}", mirror=True)
    b.add("leg", tube([at(800, 450, x), at(796, 505, x + 0.008), at(797, 552, x + 0.012), at(806, 592, x + 0.013)], [0.061, 0.054, 0.047, 0.047]), GREY, "leg{s}", mirror=True)
    b.add("elbow", ell(at(779, 488, x + 0.008), (0.034, 0.03, 0.036)), GREY, "leg{s}", mirror=True)
    ra.beast_paw(b, "paw", "leg{s}", GREY, CLAW, at(822, 633, x + 0.016), (0.058, 0.058, 0.039), claws=0.9)
    b.add("ham", ell(at(592, 432, x - 0.008), (0.053, 0.077, 0.088), rot=(16, 0, 0)), GREY, "hind{s}", mirror=True)
    b.add("shank", tube([at(588, 470, x), at(560, 512, x + 0.008), at(547, 540, x + 0.01), at(551, 595, x + 0.01)], [0.06, 0.052, 0.045, 0.045]), GREY, "hind{s}", mirror=True)
    ra.beast_paw(b, "hpaw", "hind{s}", GREY, CLAW, at(574, 633, x + 0.012), (0.054, 0.056, 0.036), claws=0.88)


TAIL = [at(560, 352), at(520, 378), at(497, 420), at(478, 462), at(444, 488), at(412, 470)]
TAIL = [rot_back(p, a) for p, a in zip(TAIL, (0, 4, 10, 16, 24, 32))]


def add_tail(b):
    b.add("tail", tube(TAIL, [0.044, 0.048, 0.044, 0.041, 0.031, 0.006]), COAT, "tail")


HO = at(845, 262)                                                              # what the head is grown about


def add_head(b):
    b.add("skull", ell(at(872, 226), (0.086, 0.088, 0.07)), GREY, "head")
    b.add("cheek", ell(at(884, 262, 0.052), (0.038, 0.058, 0.058)), GREY, "head", mirror=True)
    b.add("muzzle", ell(at(926, 256), (0.056, 0.053, 0.046)), GREY, "head")
    b.add("flew", tube([at(938, 246, 0.026), at(936, 275, 0.049), at(928, 306, 0.056), at(922, 324, 0.054)], [0.034, 0.039, 0.039, 0.031]), WARM, "head", mirror=True)
    b.add("chin", ell(at(932, 298), (0.042, 0.043, 0.035)), GREY, "head")
    b.add("throat", ell(at(880, 300), (0.066, 0.052, 0.05)), GREYD, "head")
    # the brow: a heavy roll over each eye that comes down to the bridge, and a pouch under it
    b.add("brow", tube([at(896, 208, 0.082), at(921, 203, 0.058), at(934, 206, 0.034), at(936, 214, 0.02)], [0.013, 0.018, 0.018, 0.011]), GREY, "head", mirror=True)
    b.add("pouch", tube([at(903, 231, 0.076), at(921, 236, 0.062), at(932, 232, 0.046)], [0.008, 0.011, 0.008]), GREY, "head", mirror=True)
    grown = b.grow(HO, 1.1, keep=("neck",))
    return grown


def paint_coat(b):
    """The two lengths of the coat over the trunk; the loose falls carry their hems."""
    # up to the chain, from behind it
    c, n = at(838, 296), unit(0, -math.cos(math.radians(36)), math.sin(math.radians(36)))
    b.paint(lambda P: inside((P - c) @ n + 0.004, 0.003), COAT, on=["neck", "withers", "chest", "breast"])
    b.paint(lambda P: smoothstep(at(0, 352)[2], at(0, 336)[2], P[:, 2]) * inside((P - c) @ n + 0.004, 0.003), COAT, on=["mid", "rump", "withers", "chest"])
    # the belly is bare
    b.paint(lambda P: inside(P[:, 2] - at(0, 432)[2], 0.004) * inside(P[:, 1] - at(600, 0)[1], 0.01) * inside(at(772, 0)[1] - P[:, 1], 0.006), GREY, on=["mid", "rump", "chest"])
    b.paint(lambda P: inside(P[:, 2] - at(0, 458)[2], 0.004) * inside(at(620, 0)[1] - P[:, 1], 0.01), GREY, on=["rump", "mid"])
    b.paint(lambda P: inside(at(0, 446)[2] - P[:, 2], 0.004), LOW, on=["ham", "shoulder"])
    # shade: under the flews, inside the legs, the muzzle's front a warmer grey
    b.paint(lambda P: 0.75 * inside(np.abs(P[:, 0]) - 0.075, 0.02) * inside(P[:, 2] - 0.23, 0.02), GREYD, on=["shoulder", "leg", "ham", "shank"])


def around(tree, turn=0.0):
    """The trunk's outside: u right round it, from behind on the -X side past the breast to behind on the +X side; s a height."""
    a, e = 0.17, 0.3; cy = at(706, 0)[1] - 0.008
    G = np.linspace(-math.pi, math.pi, 721); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(np.sin(G) * a), np.diff(np.cos(G) * e)))]); L /= L[-1]      # evenly by length
    def S(u, s):
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); P = np.empty(u.shape + (3,))
        for i in np.ndindex(u.shape):
            t = float(np.interp(u[i] % 1.0, L, G)); p = np.array([math.sin(t) * a * 1.02, cy - math.cos(t) * e, s[i]]); d = unit(math.sin(t) / a, -math.cos(t) / e * 1.0, 0); d = unit(d[0], d[1] * 1.0, 0)
            o = p + d * 0.1; q = tree.ray_cast(Vector(o), Vector(-d), 0.3)
            P[i] = np.array(q[0]) if q[0] is not None else np.array(tree.find_nearest(Vector(p - d * 0.03))[0])
        return P
    return S, (lambda X, s=1: float(np.interp(s * math.acos(np.clip((cy - at(X, 0)[1]) / e, -1, 1)), G, L)))


def add_coat(b, tree):
    S, place = around(tree)
    def hem(rows):
        U = [place(X, s) for s in (-1, 1) for X, _ in rows]; Z = [at(0, z)[2] for s in (-1, 1) for _, z in rows]; o = np.argsort(U); U, Z = np.array(U)[o], np.array(Z)[o]
        return lambda u: np.interp(u, U, Z)
    def sunk(top, low):
        """The fall's root goes under the skin, so that no scallops stand along it."""
        def T(u, s):
            u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); P = S(u, s); q = P - np.array([0, 0.03, 0]) * 1.0; q[..., 1] *= 0.32; q[..., 2] = 0
            n = q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-6); f = (top(u) - s) / np.maximum(top(u) - low(u), 1e-3)
            return P - n * (0.02 * (1 - smoothstep(0.0, 0.4, f)))[..., None]
        return T
    lo0 = hem([(400, 352), (560, 350), (720, 340), (800, 350), (900, 380)])
    lo1 = hem([(400, 470), (552, 484), (600, 462), (634, 432), (656, 414), (700, 434), (742, 440), (772, 468), (806, 456), (838, 440), (862, 470), (880, 500), (930, 516)])
    tier(b, "low", sunk(lo0, lo1), 28, lo0, lo1, "body", (LOWD, LOW, LOWL), deep=0.3, bump=0.009, thick=0.014, rise=0.006, per=6, nv=9, seed=3, closed=True, mix=0.3)
    up0 = hem([(400, 318), (560, 330), (640, 318), (720, 280), (770, 268), (820, 300), (860, 345), (930, 388)])
    up1 = hem([(400, 380), (552, 378), (596, 396), (640, 384), (690, 362), (716, 348), (764, 350), (806, 356), (838, 384), (864, 424), (884, 456), (930, 476)])
    tier(b, "up", sunk(up0, up1), 25, up0, up1, "body", (COATD, COAT, COATL), deep=0.34, bump=0.01, thick=0.014, rise=0.013, per=6, nv=9, seed=8, closed=True, mix=0.35)
    f = Fur(b, tree)
    # over the back a few locks lie to the rear, so that its line breaks
    for X, Z, x, l in ((768, 238, 0.02, 0.1), (764, 240, -0.03, 0.09)):
        f.tuft("back", at(X, Z, x), (x * 1.0, 1, -0.15), l, 0.042, [(0, COAT), (1, COAT)], "body", flick=0.012, thick=0.2, stem=0.35, sink=0.014)
    # the tail's under side
    L = spline(TAIL, n=40)
    for i, (j, sx, l) in enumerate(((8, 1, 0.07), (10, -1, 0.07), (15, 1, 0.075), (17, -1, 0.075), (22, 1, 0.075), (24, -1, 0.07), (29, 1, 0.06), (31, -1, 0.055))):
        t = unit(*(L[j + 1] - L[j])); f.tuft("tl", L[j] + np.array([0.03 * sx, 0, -0.02]), t + np.array([0, 0, -0.35]), l, 0.044, [(0, COAT), (0.5, COATD), (1, LOW)], "tail", flick=0.014, thick=0.35, stem=0.6)


CHC, CHN = at(838, 294), unit(0, -math.cos(math.radians(36)), math.sin(math.radians(36)))
CHD = np.cross((1.0, 0, 0), CHN)                                                # down the ring to the front
CHD = CHD * (1 if CHD[2] < 0 else -1)


def add_chain(b, tree):
    """The heavy chain, a loop that lies on the coat from the nape to the breast, and its gold plate."""
    def skin(a, h):
        d = np.array([1.0, 0, 0]) * math.sin(a) + CHD * math.cos(a); q = tree.ray_cast(Vector(CHC + d * 0.3), Vector(-d))
        return np.array(q[0]) + d * h, d
    A = np.linspace(-math.pi, math.pi, 121); R = np.array([np.linalg.norm(skin(a, 0)[0] - CHC) for a in A[:-1]]); R = np.array([np.mean(R[(i + np.arange(-6, 7)) % 120]) for i in range(120)]); R = np.append(R, R[0])
    place = lambda a, h: (CHC + (np.array([1.0, 0, 0]) * math.sin(a) + CHD * math.cos(a)) * (np.interp(a, A, R) + h + 0.016 * max(0.0, math.cos(a)) ** 6), np.array([1.0, 0, 0]) * math.sin(a) + CHD * math.cos(a))
    mid = math.radians(7)                                                       # the plate, a little toward the front camera
    w = 0.064
    P = np.array([place(a, 0.014)[0] for a in np.linspace(mid + 0.42, mid + 2 * math.pi - 0.42, 300) - 0.0 if True for a in [((a + math.pi) % (2 * math.pi)) - math.pi]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = 17; q = np.linspace(0, s[-1], n); Q = np.stack([np.interp(q, s, P[:, j]) for j in range(3)], 1)
    T = np.gradient(Q, axis=0); step = s[-1] / (n - 1); link = step * 1.42
    for i in range(n):
        t = unit(*T[i]); o = Q[i] - CHC; o = unit(*(o - t * (o @ t))); a = np.cross(t, o); g = 0.42 if i % 2 else -0.95; x = a * math.cos(g) + o * math.sin(g)
        ring = [Q[i] + o * 0.003 + t * (np.sign(math.cos(e)) * link * 0.2 + math.cos(e) * link * 0.24) + x * math.sin(e) * link * 0.27 for e in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        V, F = loop(ring, 0.0082, seg=8, per=1); b.add(f"link{i}", (V, F), None, "body", tint=gt.tone(V, F, IRON), fuse=False, surface="metal")
    # the plate: a bent bar of gold, its edge rolled, a nick or two
    def gold(u, v, l):
        r = [place(mid + a / 0.13, h + 0.024)[0] + (unit(0, -0.3, 1) * c) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))]
        return np.array(r)
    H = 0.031; O = [(-w, H * 0.75), (-w * 0.86, H), (-0.012, H * 0.94), (w * 0.86, H), (w, H * 0.75), (w * 1.02, -H * 0.55), (w * 0.84, -H * 0.92), (0.0, -H * 1.08), (-w * 0.84, -H * 0.92), (-w * 1.02, -H * 0.55)]
    V, F = outward(cutout(gold, O, 0.0, 0.016, 0.02)); b.add("plate", (V, F), None, "body", tint=gt.tone(V, F, (GOLD[2], GOLD[0], "#5E4A20")), fuse=False, surface="metal")
    V, F = outward(cutout(gold, [(u * 0.88, v * 0.76) for u, v in O], 0.0045, 0.008, 0.02)); C = gt.tone(V, F, GOLD)
    b.add("face", (V, F), None, "body", tint=C, fuse=False, surface="metal")
    b.add("gleam", cutout(gold, [(-0.004, H * 0.7), (0.016, H * 0.7), (-0.008, -H * 0.72), (-0.026, -H * 0.68)], 0.006, 0.003, 0.02), GOLD[1], "body", fuse=False, surface="metal")
    for e in (-1, 1):
        b.add(f"hole{e}", cutout(gold, so.oval(0.0085, 0.0085, (e * w * 0.82, 0.0), n=14), 0.0062, 0.003, 0.02), "#4A3A1C", "body", fuse=False, surface="metal")


def add_ears(b, g):
    """Flaps folded down from the skull's corners, broad above and drawn to a blunt point."""
    O = [((852, 190), 0.056), ((855, 194), 0.083), ((861, 214), 0.098), ((869, 243), 0.1), ((878, 272), 0.096)]
    P = np.array([g(at(X, Z, x)) for (X, Z), x in O]); W = np.array([0.022, 0.034, 0.033, 0.022, 0.005]) * 1.12
    from sculptkit import blade
    L = spline(P, n=14); w = np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, 5), W); V = []; m = 12
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.array([0.42, 0.9, 0.0])
    for i in range(14):
        s_ = unit(*(side - T[i] * (side @ T[i]))); n_ = np.cross(T[i], s_); n_ = n_ * (1 if n_[0] > 0 else -1); h = 0.0085 * min(1, w[i] / 0.012)
        for e in np.linspace(0, 2 * math.pi, m, endpoint=False):
            c = math.cos(e); V.append(L[i] + s_ * w[i] * c + n_ * (h * math.sin(e) + 0.012 * c * c * -1.0 * w[i] / 0.034))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(13) for j in range(m)] + [list(range(m))[::-1], [13 * m + j for j in range(m)]]
    b.add("ear", outward((np.array(V), F)), EAR, "head", fuse=False, mirror=True)


def add_face(b, tree, g):
    front = caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0])))
    p = lambda x, Z: (x * 1.1, g(at(900, Z))[2])
    # the nose, a broad blunt wedge with its nostrils, and the dark line from it that parts over the chin
    N = g(at(958, 236))
    V, F = ell(N, (0.034, 0.022, 0.0235), deform=lambda V: np.stack([V[:, 0] * (1 + 0.32 * V[:, 2]), V[:, 1], np.where(V[:, 2] > 0, V[:, 2] * 0.8, V[:, 2])], 1), sub=3)
    b.add("nose", (V, F), None, "head", tint=ramp(np.clip((V[:, 2] - N[2]) / 0.02, 0, 1), [(0, NOSE), (0.4, "#33363B"), (1, "#5A5E66")]), fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(N + (0.0165 * s, -0.0185, -0.001), (0.0068, 0.005, 0.0075), sub=2), "#0E0F11", "head", fuse=False, surface="shell")
    b.add("philtrum", cutout(front, [p(x, z) for x, z in ((-0.003, 246), (0.003, 246), (0.0035, 266), (-0.0035, 266))], 0.003, 0.006, 0.01), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        O = [(0.0, 266), (0.02, 271), (0.034, 286), (0.041, 303), (0.044, 315)]
        b.add(f"lip{s}", cutout(front, so.stroke([p(x * s, z) for x, z in O], 0.0075), 0.003, 0.006, 0.01), INK, "head", fuse=False, surface="skin")
        for x, z in ((0.047, 262), (0.057, 272), (0.045, 280), (0.06, 256)):
            b.add(f"dot{s}{x}{z}", cutout(front, so.oval(0.0027, 0.0027, p(x * s, z), n=8), 0.0026, 0.004, 0.01), GREYD, "head", fuse=False, surface="skin")
    # the scar, on the front camera's side: down the brow and on under the eye
    f = so.Face(tree, g(at(916, 214, 0.056)), (0.45, -1, 0.12))
    up_ = [(-0.022, 0.06), (-0.0135, 0.044), (-0.013, 0.038), (-0.0065, 0.029), (-0.001, 0.0105), (0.0085, 0.011), (0.0045, 0.03), (-0.002, 0.041), (-0.007, 0.052)]
    b.add("fold", cutout(caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0]))), so.stroke([p(x, z) for x, z in ((0.03, 226), (0.048, 236), (0.062, 256), (0.072, 282))], 0.006), 0.0026, 0.006, 0.01), GREYD, "head", fuse=False, mirror=True, surface="skin")
    b.add("frown", cutout(caster(tree, lambda u, v: (np.array([u, -0.6, v]), np.array([0, 1.0, 0]))), so.stroke([p(x, z) for x, z in ((0.012, 196), (0.009, 204), (0.011, 212))], 0.0055), 0.0026, 0.006, 0.01), GREYD, "head", fuse=False, mirror=True, surface="skin")
    lo_ = [(0.0085, -0.0285), (0.0175, -0.027), (0.021, -0.037), (0.0275, -0.044), (0.033, -0.066), (0.019, -0.048), (0.0145, -0.04)]
    for i, O in enumerate((up_, lo_)):
        c = np.mean(O, 0); big = [tuple(c + (np.array(q) - c) * 1.16 + np.sign(np.array(q) - c) * 0.0012) for q in O]
        b.add(f"scare{i}", cutout(f.at, big, 0.0035, 0.006, 0.006), SCARD, "head", fuse=False, surface="skin")
        b.add(f"scar{i}", cutout(f.at, O, 0.008, 0.006, 0.006), SCAR, "head", fuse=False, surface="skin")


# the eye: heavy-lidded, its top a straight line that falls to the nose
HALF = (0.0245, 0.0235)
EYE = [(-1.0, -0.08), (-0.5, 0.05), (0.1, 0.15), (0.7, 0.2), (1.02, 0.13), (0.84, -0.4), (0.3, -0.84), (-0.3, -0.84), (-0.82, -0.45)]


def mastiffdon(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b); trunk = b.skin(0.009)
    add_legs(b); add_tail(b); g = add_head(b)
    paint_coat(b)
    tree = b.skin(0.0068)
    body = trunk
    add_coat(b, tree); add_chain(b, body); add_ears(b, g); add_face(b, tree, g)
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.04)
    P, F, _ = k.surfaces[k.name]
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromPolygons(P.tolist(), F); a, h = HALF
    big = lambda O, q: [(u * a * q, v * h * q) for u, v in O]
    E = [(so.Face(skin, g(at(917, 219, 0.05)), (0.4, -1, 0.0), s), "RL"[s < 0]) for s in (1, -1)]
    def lay(state):
        for f, s in E:
            rim = [(u * a * 1.14, v * h * 1.2 + (0.0042 if v > -0.2 else 0)) for u, v in EYE]
            iris = so.clip(so.oval(a * 0.4, h * 0.52, (-a * 0.06, h * -0.12), n=20), h * 0.13, 0.1)
            so.eye(b, f, "eye" + s, state, [(rim, INK, None, 0.003), (big(EYE, 1.0), WHITE, None, 0.0046), (iris, PUPIL, None, 0.0062)], (a, h * 1.2), INK, brow=(-0.02, 0.3), line=0.24, fine=0.008)
    ra.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    mastiffdon(*args())
