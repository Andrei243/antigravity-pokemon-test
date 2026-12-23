# Mephitarch (No. 2435 of our own, grown from Skuntank) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mephitarch.py -- <the export's Mephitarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2435-Mephitarch.jpg) and its three views: Skuntank grown out of its
# stoutness into a beast like a wolverine, high at the shoulder, its head carried low before it, in a coat gone from violet
# to dusky plum, charcoal over the shoulders and navy at the feet and belly. The one tail that lay over Skuntank's back has
# split into two great plumes that rise from the rump and fall open to either side like a fountain, each with a cream line
# down it, their ends wine-dark and smoking. The cream that was a forelock is a blaze from the nose up over the brow,
# parted there round a spiked mane and run down both sides of the back.
# Joints: body (0, 0.022, 0.212), tail (0, 0.242, 0.343), head (0, -0.197, 0.343), ears (0.095, -0.212, 0.515), legs (0.102, -0.136,
# 0.186), hinds (0.102, 0.181, 0.186). The plumes follow the tail's bone by half, or they would sweep the whole cell.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, frames, outward, sibling, args

beast = sibling("raitenko")
Bird, Skin, beast_leg, beast_paw = beast.Bird, beast.Skin, beast.beast_leg, beast.beast_paw
rav = sibling("ravagoose")
build_worn, lay = rav.build_worn, rav.lay
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lock = sibling("lancerow").lock
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

PLUM, PLUM2, PLUM3, COAL = "#5A4660", "#64506C", "#4F3E54", "#453E49"
NAVY, NAVY2, DEEP = "#30364D", "#3D445E", "#26273C"
CREAM, WINE, WINE2, HAZE, HAZE2 = "#DFD3B8", "#4E2350", "#6B2F66", "#7D4C92", "#9C6CB0"
CLAW, NOSE, INK, IRIS = "#A3959A", "#795D5A", "#17131C", "#F0A040"

HC, HS = np.array([0.0, -0.39, 0.4]), 0.128


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


def add_body(b):
    b.add("chest", ell((0, -0.145, 0.4), (0.15, 0.15, 0.152)), PLUM, "body")
    b.add("withers", ell((0, -0.11, 0.5), (0.122, 0.155, 0.088)), PLUM, "body")
    b.add("middle", ell((0, 0.05, 0.4), (0.134, 0.2, 0.13)), PLUM, "body")
    b.add("rump", ell((0, 0.19, 0.385), (0.142, 0.13, 0.132)), PLUM, "body")
    b.add("neck", tube([(0, -0.15, 0.475), (0, -0.25, 0.455), HC + (0, 0.02, 0.01)], [0.132, 0.122, 0.105]), PLUM, "head")
    beast_leg(b, "fore", "leg{s}", PLUM, ((0.12, -0.155, 0.37), (0.082, 0.105, 0.15)), (6, 0, 0),
              [(0.125, -0.165, 0.32), (0.14, -0.15, 0.225), (0.148, -0.19, 0.13), (0.15, -0.222, 0.06)], [0.084, 0.07, 0.058, 0.057])
    beast_leg(b, "hind", "hind{s}", PLUM, ((0.112, 0.195, 0.335), (0.086, 0.122, 0.145)), (-12, 0, 0),
              [(0.118, 0.185, 0.27), (0.128, 0.222, 0.19), (0.134, 0.272, 0.13), (0.136, 0.262, 0.055)], [0.082, 0.064, 0.052, 0.053])
    beast_paw(b, "paw", "leg{s}", NAVY, CLAW, (0.153, -0.248, 0.0), (0.068, 0.078, 0.042), claws=1.3)
    beast_paw(b, "hpaw", "hind{s}", NAVY, CLAW, (0.138, 0.235, 0.0), (0.063, 0.072, 0.039), claws=1.2)
    legs = ["fore", "hind"]
    b.paint(lambda P: inside(P[:, 2] - 0.168 - 0.018 * tri((np.arctan2(P[:, 1] + 0.18 - 0.42 * (P[:, 1] > 0.02), np.abs(P[:, 0]) - 0.145)) / 0.9), 0.004), NAVY, on=legs)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.125, 0.012) * inside(P[:, 2] - 0.318 - 0.012 * tri(P[:, 1] / 0.05), 0.005) * inside(P[:, 1] - 0.24, 0.02), DEEP, on=["chest", "middle", "rump", "foremass", "hindmass"])
    # charcoal over the shoulder, under the stripe
    b.paint(lambda P: 0.9 * inside(np.hypot((P[:, 1] + 0.085) / 0.155, (P[:, 2] - 0.475) / 0.095) - 1 + 0.12 * tri((P[:, 1] + P[:, 2]) / 0.06), 0.05), COAL, on=["withers", "chest", "middle", "foremass", "neck"])


def stripe_line(t):
    """The cream line's middle on the back: (u metres round from the spine, y), from the brow to the tail."""
    y = np.interp(t, [0, 1], [-0.375, 0.262]); u = np.interp(t, [0, 0.12, 0.35, 0.6, 0.85, 1.0], [0.066, 0.068, 0.086, 0.094, 0.066, 0.03])
    return u, y


def add_stripes(b, tree):
    S = Skin(tree)
    at = S.trunk(z=0.4, r=0.13)
    t = np.linspace(0, 1, 34); u, y = stripe_line(t)
    w = np.interp(t, [0, 0.1, 0.45, 0.8, 1], [0.022, 0.026, 0.029, 0.021, 0.004])
    up = [(a - q * (1 + 0.32 * tri(i * 0.31)), c) for i, (a, q, c) in enumerate(zip(u, w, y))]
    lo = [(a + q * (1 + 0.4 * tri(i * 0.27 + 0.3)), c) for i, (a, q, c) in enumerate(zip(u, w, y))]
    b.add("stripe", cutout(at, up + lo[::-1], 0.0055, 0.014, 0.022), CREAM, "body", fuse=False, mirror=True)
    # the blaze: from the nose up between the eyes, and out to meet them
    face = S.of(lambda x, q: (h(x, 0.1, 0.05) + np.array([0, -math.cos(q), math.sin(q)]) * 0.34, -np.array([0, -math.cos(q), math.sin(q)])))
    half = [(0.13, -0.13), (0.15, 0.05), (0.13, 0.22), (0.2, 0.42), (0.32, 0.62), (0.36, 0.68), (0.4, 0.9), (0.5, 0.98), (0.54, 1.25), (0.63, 1.32), (0.68, 1.75), (0.36, 1.78), (0.28, 1.5), (0.2, 1.42), (0.13, 1.2), (0.0, 1.05)]
    b.add("blaze", cutout(face, half + [(-x, q) for x, q in half[-2::-1]], 0.0045, 0.012, 0.13), CREAM, "head", fuse=False)


def add_fur(b, tree):
    S = Skin(tree)
    # the mane: spikes of plum thrown back between the two lines, from the brow over the shoulders
    n = 0
    for j, (y, z0) in enumerate(((-0.4, 0.5), (-0.365, 0.52), (-0.325, 0.535), (-0.285, 0.55), (-0.24, 0.565), (-0.195, 0.575), (-0.145, 0.58), (-0.095, 0.578), (-0.045, 0.565), (0.005, 0.548), (0.055, 0.53))):
        for g in ((0,) if j == 0 else (-1, 1) if j % 2 else (0,)):
            x = g * 0.028; p = S.cast((x, y, 0.9), (0, 0, -1.0), 0.0)
            f = j / 10; L = 0.115 + 0.055 * math.sin(math.pi * min(f * 1.15, 1)) + 0.02 * math.sin(3 * j)
            d = unit(g * 0.22, 1, 0.62 - 0.5 * f + 0.1 * math.sin(2.1 * j))
            b.add(f"mane{n}", lock(p - d * 0.045 - (0, 0, 0.012), d, L, 0.062, 0.05, up=(0, -0.4, 1), flick=0.1), (PLUM2, PLUM, PLUM2, PLUM3)[n % 4], "head" if j < 5 else "body", fuse=False); n += 1
    F = lambda nm, p, nr, d, L, w, c, bone, **kw: lay(b, nm, p, nr, d, L, w, c, bone, mirror=True, **kw)
    side = lambda y, z: S.cast((0.6, y, z), (-1.0, 0, 0), 0.0)
    # points along the shoulder's hind edge, the elbow, the haunch and the hock, each lying on the coat
    for i, (y, z, d, L) in enumerate(((-0.06, 0.42, (0, 0.75, -0.7), 0.085), (-0.05, 0.36, (0, 0.7, -0.7), 0.085), (-0.062, 0.3, (0, 0.7, -0.75), 0.085), (-0.11, 0.43, (0, 0.6, -0.8), 0.08), (-0.17, 0.4, (0, 0.3, -1), 0.08), (-0.13, 0.35, (0, 0.5, -0.9), 0.08), (-0.185, 0.33, (0, 0.2, -1), 0.075))):
        F(f"shoulder{i}", side(y, z), (1, 0.2, 0.1), d, L, 0.025, (PLUM, PLUM2, PLUM3)[i % 3], "leg{s}", flick=0.12)
    for i, (y, z, d, L) in enumerate(((-0.1, 0.235, (0, 0.8, -0.6), 0.085), (-0.108, 0.205, (0, 0.7, -0.7), 0.075), (-0.128, 0.17, (0, 0.7, -0.75), 0.07))):
        p = S.cast((0.143, y + 0.3, z), (0, -1.0, 0), 0.0)
        F(f"elbow{i}", p, (0, 1, 0.1), d, L, 0.026, (PLUM, PLUM3, NAVY)[i], "leg{s}", flick=0.16)
    for i, (y, z, d, L) in enumerate(((0.3, 0.42, (0, 0.8, -0.6), 0.08), (0.315, 0.36, (0, 0.6, -0.8), 0.085), (0.31, 0.3, (0, 0.5, -0.9), 0.085), (0.295, 0.25, (0, 0.5, -0.9), 0.08))):
        for g, x in enumerate((0.07, 0.125)):
            p = S.cast((x, 0.7, z), (0, -1.0, 0), 0.0)
            F(f"haunch{i}{g}", p, (0.3, 1, 0.1), (0.15 * g, *d[1:]), L, 0.027, (PLUM, PLUM2, PLUM3)[(i + g) % 3], "hind{s}", flick=0.16)
    for i, (z, L) in enumerate(((0.165, 0.07), (0.135, 0.06))):
        F(f"hock{i}", S.cast((0.134, 0.7, z), (0, -1.0, 0), 0.0), (0, 1, 0.2), (0, 0.75, -0.55), L, 0.026, (NAVY2, NAVY)[i], "hind{s}", flick=0.2)
    for i, (y, z, d, L) in enumerate(((0.15, 0.255, (0, -0.35, -1), 0.07), (0.2, 0.24, (0, -0.1, -1), 0.07), (0.11, 0.3, (0, -0.5, -1), 0.07), (0.24, 0.24, (0, 0.2, -1), 0.065))):
        F(f"knee{i}", side(y, z), (1, 0, 0), d, L, 0.024, (PLUM, PLUM2, PLUM3, PLUM)[i], "hind{s}", flick=0.1)
    # a navy fringe under the breast, and the ragged edge of the plum over the navy feet
    for i, (x, y, z, L) in enumerate(((0.0, -0.27, 0.32, 0.1), (0.05, -0.262, 0.325, 0.09), (-0.05, -0.262, 0.325, 0.09), (0.025, -0.235, 0.29, 0.085), (-0.025, -0.235, 0.29, 0.085), (0.0, -0.19, 0.265, 0.075), (0.05, -0.18, 0.27, 0.07), (-0.05, -0.18, 0.27, 0.07))):
        b.add(f"breast{i}", lock((x, y, z), (x * 2, 0.25, -1), L, 0.055, 0.034, up=(x * 4, -1, 0), flick=0.05), (DEEP, NAVY)[i % 2], "body", fuse=False)
    for tag, bone, x, y, z in (("cuff", "leg{s}", 0.146, -0.172, 0.18), ("hcuff", "hind{s}", 0.13, 0.247, 0.18)):
        for i, a in enumerate((-60, -15, 30, 75)):
            o = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a)), 0]); p = S.cast(np.array([x, y, z]) + o * 0.13, -o, 0.0)
            F(f"{tag}{i}", p, o, (0, -0.1, -1), 0.055, 0.022, (PLUM, PLUM3)[i % 2], bone, flick=0.06)


# ---- the two plumes ------------------------------------------------------------------------------------------------------------------
PATH = [(0.012, 0.215, 0.405), (0.034, 0.3, 0.5), (0.062, 0.335, 0.63), (0.1, 0.322, 0.775), (0.17, 0.29, 0.9), (0.265, 0.255, 0.945), (0.345, 0.23, 0.89), (0.385, 0.215, 0.785)]
RAD = [0.075, 0.093, 0.104, 0.112, 0.116, 0.112, 0.092, 0.045]
N = 121
LINE = spline(PATH, n=N); LR = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(RAD)), RAD)
LT, LA, LB = frames(LINE, face=(0.12, -1.0, 0.12))           # B looks at whoever stands before it, A across


def on_plume(a, t, lift=0.0):
    """The plume's surface: a degrees round from the front toward its outer, upper side; t along it, 0 to 1."""
    a, t, lift = np.radians(np.ravel(a)), np.ravel(t) * (N - 1), np.ravel(lift)
    g = lambda M: np.stack([np.interp(t, np.arange(N), M[:, j]) for j in range(3)], 1)
    return g(LINE) + (g(LB) * np.cos(a)[:, None] - g(LA) * np.sin(a)[:, None]) * (np.interp(t, np.arange(N), LR) + lift)[:, None]


def add_plumes(b):
    k = b.k
    b.add("plume", tube(PATH, RAD, seg=22), PLUM, "tail", mirror=True)
    b.add("root", ell((0, 0.23, 0.42), (0.11, 0.085, 0.09)), PLUM, "body")
    def place(P):
        Q = P * np.array([1, 1, 1.0]); Q[:, 0] = np.abs(Q[:, 0])
        j = ((Q[:, None] - LINE[None, ::3]) ** 2).sum(2).argmin(1) * 3; o = Q - LINE[j]
        return j / (N - 1), np.degrees(np.arctan2(-(o * LA[j]).sum(1), (o * LB[j]).sum(1)))
    # navy up its inner, under side, wine at its end
    def under(P):
        t, a = place(P)
        d = np.abs((a - 90 + 180) % 360 - 180)
        return 0.92 * inside(d - 56 - 14 * tri(t * 11), 7) * (t > 0.06)
    b.paint(under, DEEP, on=["plume"])
    b.paint(lambda P: 0.9 * smoothstep(0.74, 0.9, place(P)[0]), WINE, on=["plume"])
    # its fur: points along the outer edge that lift, on the faces that lie, a ragged fringe under the fall
    rs = np.random.RandomState(2435); n = 0
    for a, t0, t1, count, rise, L in ((90, 0.05, 0.93, 13, 0.34, 0.13), (125, 0.08, 0.95, 10, 0.24, 0.13), (58, 0.12, 0.95, 9, 0.16, 0.125), (180, 0.1, 0.95, 8, 0.12, 0.13), (150, 0.05, 0.9, 7, 0.14, 0.13), (-90, 0.12, 0.97, 9, 0.26, 0.12), (-55, 0.3, 0.97, 7, 0.14, 0.12), (-125, 0.3, 0.97, 7, 0.16, 0.12), (12, 0.55, 0.97, 4, 0.1, 0.12)):
        for i in range(count):
            t = t0 + (t1 - t0) * (i + 0.5 * (int(a) % 2)) / count; q = a + rs.uniform(-9, 9)
            p = on_plume([q], [t])[0]; c = LINE[int(t * (N - 1))]; o = unit(*(p - c)); d = unit(*(LT[int(t * (N - 1))] + o * (rise + rs.uniform(-0.05, 0.05))))
            inner = abs((q - 90 + 180) % 360 - 180) < 48
            col = (WINE, WINE2)[n % 2] if t > 0.8 else (DEEP, NAVY)[n % 2] if inner else (PLUM, PLUM2, PLUM3)[n % 3]
            b.add(f"fur{n}", lock(p - o * 0.012 - d * 0.03, d, L * 1.12 * rs.uniform(0.85, 1.15), 0.056, 0.04, up=o, flick=0.1), col, "tail", fuse=False, mirror=True); n += 1
    e, d = LINE[-1], LT[-1]                                          # the end drawn out to dripping points
    for i, (x, y, L) in enumerate(((0.0, 0.0, 0.15), (0.03, -0.012, 0.12), (-0.03, -0.01, 0.125), (0.0, 0.03, 0.12), (0.045, 0.02, 0.09), (-0.05, 0.02, 0.09))):
        b.add(f"end{i}", lock(e + np.array([x, y, 0.02]), d + np.array([x * 3, y * 3, -0.25]), L, 0.058, 0.044, up=(x, y - 0.02, 0.01), flick=0.12), (WINE, WINE2, WINE)[i % 3], "tail", fuse=False, mirror=True)
    # the cream line, on the face that looks forward, broken-edged, drawn out before the fall
    t = np.linspace(0.05, 0.72, 30); w = np.interp(t, [0.05, 0.2, 0.5, 0.72], [9, 13, 11, 1.5]); m = np.interp(t, [0.05, 0.3, 0.72], [-12, 6, 40])
    f = [(a - q * (1 + 0.35 * tri(i * 0.31)), s) for i, (a, q, s) in enumerate(zip(m, w, t))] + [(a + q * (1 + 0.4 * tri(i * 0.27 + 0.3)), s) for i, (a, q, s) in enumerate(zip(m, w, t))][::-1]
    b.add("line", cutout(lambda u, v, l: on_plume(np.asarray(u) * 60, v, l), [(a / 60, s) for a, s in f], 0.008, 0.02, 0.06), CREAM, "tail", fuse=False, mirror=True)
    # the haze: a few tongues of violet smoke curling up off each end
    for i, (p, L, r, s, c) in enumerate((((0.4, 0.2, 0.925), 0.155, 0.024, 1, HAZE), ((0.345, 0.19, 0.965), 0.11, 0.02, -1, HAZE2), ((0.45, 0.2, 0.845), 0.13, 0.02, -1, HAZE2), ((0.44, 0.215, 0.74), 0.09, 0.017, 1, HAZE))):
        p = np.array(p)
        b.add(f"haze{i}", lick([p - (0.03, 0, 0.02), p + (0.012 * s, 0, L * 0.22), p + (-0.012 * s, 0, L * 0.5), p + (0.014 * s, 0, L * 0.76), p + (-0.006 * s, 0, L)], [r * 0.8, r, r * 0.85, r * 0.5, 0.002], (0, 1, 0), 0.75), c, "tail", fuse=False, mirror=True, glow=(0.24, 0.1, 0.46))


def eased(ob, bone, to, share):
    """A mesh that follows bone by share alone, and to by the rest."""
    g, o = ob.vertex_groups[bone], ob.vertex_groups[to]
    for v in ob.data.vertices:
        W = {q.group: q.weight for q in v.groups}; w = W.get(g.index, 0.0)
        if w > 0:
            g.add([v.index], w * share, "REPLACE"); o.add([v.index], W.get(o.index, 0.0) + w * (1 - share), "REPLACE")


# ---- the head -------------------------------------------------------------------------------------------------------------------------
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.06), (0.96, 0.98, 0.84)), PLUM)
    A("cheek", ell((0.52, -0.05, -0.28), (0.5, 0.62, 0.52)), PLUM, mirror=True)
    A("snout", tube([(0, -0.55, 0.0), (0, -1.0, -0.12), (0, -1.42, -0.25)], [0.54, 0.42, 0.32], seg=18), PLUM)
    A("lipside", ell((0.2, -1.12, -0.36), (0.24, 0.42, 0.2), rot=(12, 0, 0)), PLUM, mirror=True)
    A("jaw", tube([(0, -0.35, -0.56), (0, -0.85, -0.62), (0, -1.22, -0.58)], [0.38, 0.27, 0.18], seg=14), PLUM)
    A("brow", tube([(0.17, -0.98, 0.2), (0.46, -0.86, 0.36), (0.78, -0.52, 0.5)], [0.11, 0.15, 0.1], seg=12), PLUM2, mirror=True)
    b.paint(lambda P: 0.85 * inside(np.hypot((np.abs(P[:, 0]) / HS - 0.48) / 0.36, ((P[:, 2] - HC[2]) / HS - 0.0) / 0.28) - 1, 0.3) * (P[:, 1] < HC[1] - 0.05), "#35283A", on=["skull", "cheek", "snout"])
    A("nose", ell((0, -1.72, -0.16), (0.21, 0.13, 0.16), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, fuse=False, surface="shell")
    for s in (1, -1):
        A(f"nostril{s}", ell((0.09 * s, -1.83, -0.18), (0.045, 0.03, 0.055), sub=2), INK, fuse=False, surface="shell")
    # ears small and round, tufted within
    A("ear", ell((0.84, 0.12, 0.66), (0.29, 0.14, 0.36), rot=(-6, 30, 16)), PLUM2, mirror=True)
    A("earin", ell((0.87, -0.01, 0.68), (0.18, 0.05, 0.24), rot=(-6, 30, 16), sub=3), DEEP, fuse=False, mirror=True)
    for i, (x, L) in enumerate(((0.7, 0.36), (0.86, 0.34))):
        A(f"eartuft{i}", lock((x, -0.06, 0.42), (x * 0.4, -0.05, 1), L, 0.17, 0.1, up=(0, -1, 0.1), flick=0.1), PLUM, fuse=False, mirror=True)
    # the ruff of its cheeks, thrown back
    for i, (x, y, z, d, L) in enumerate(((0.85, 0.1, 0.2, (0.75, 1, 0.1), 0.62), (0.92, 0.0, -0.1, (0.8, 0.9, -0.25), 0.7), (0.9, -0.1, -0.42, (0.75, 0.7, -0.6), 0.7), (0.7, -0.25, -0.66, (0.5, 0.5, -0.9), 0.62), (0.45, -0.4, -0.8, (0.25, 0.4, -1), 0.5))):
        d = unit(*d)
        A(f"ruff{i}", lock(np.array((x, y, z)) - d * 0.25, d, L * 1.2, 0.42, 0.26, up=(0.6, -1, 0.2), flick=0.1), (PLUM2, PLUM, PLUM3)[i % 3], fuse=False, mirror=True)


def add_mouth(b, tree):
    S = Skin(tree)
    L = spline([(0.0, -2.6, -0.42), (0.24, -2.4, -0.4), (0.9, -1.9, -0.37), (1.5, -1.4, -0.37), (1.7, -1.12, -0.43), (1.72, -0.96, -0.55)], n=26)
    A_ = np.array([(0, -1.25, 0), (0, -1.2, 0), (0, -1.1, 0), (0, -0.95, 0), (0, -0.82, 0), (0, -0.72, 0)]); T = np.linspace(0, 5, 26)
    P = []
    for q, t in zip(L, T):
        c = np.array([np.interp(t, range(6), A_[:, j]) for j in range(3)]) + (0, 0, q[2])
        P.append(S.cast(h(*q), unit(*(c - q)), 0.0008))
    P = np.array(P); P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    b.add("lip", outward(tube(P, np.interp(np.linspace(0, 1, 26), [0, 0.85, 1], [0.005, 0.005, 0.0025]), seg=8, per=1)), INK, "head", fuse=False, mirror=True)


EYE = [(-1.0, -0.5), (-0.5, -0.05), (0.0, 0.28), (0.5, 0.52), (0.98, 0.66), (1.0, 0.15), (0.72, -0.45), (0.2, -0.78), (-0.35, -0.82), (-0.78, -0.72)]


def look(u, v):
    r = np.hypot((u - 0.02) / 0.95, (v + 0.12) / 0.85)[:, None]
    C = srgb("#FFC468") * np.clip(1 - r, 0, 1) + srgb(IRIS) * np.clip(r, 0, 1)
    C[v > 0.12 + 0.42 * u] = srgb("#B5602A")
    C[np.hypot((u + 0.05) / 0.24, (v + 0.08) / 0.3) < 1] = srgb("#1E1016")
    return C


def mephitarch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0098)
    add_stripes(b, tree); add_fur(b, tree); add_mouth(b, tree)
    build_worn(b, ("stripe",), voxel=0.0098, smooth=4, band=0.006, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(0.5 * s, -0.85, 0.1); p = h(0.48 * s, -0.86, 0.04)
        E.append((steady(k, p, n, reach=0.0025), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.034, 0.0265), EYE, look, "#3E3044", INK if st in ("Open", "Fierce") else "#D99A4C", rimwide=1.28, shut=1.08, line=0.15 if st == "Squeeze" else 0.19, cut=True, lift=0.002))
    add_plumes(b)
    ob = b.build(voxel=0.0125, smooth=3, band=0.01, wband=0.06, name="plumes")
    eased(ob, "tail", "body", 0.5)
    k.export(out)


if __name__ == "__main__":
    mephitarch(*args())
