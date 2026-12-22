# Pugilord (No. 2107 of our own, grown from Hitmonchan) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pugilord.py -- <the export's Pugilord.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2107-Pugilord.jpg): Hitmonchan turned champion and armoured. Its red
# gloves have become gauntlets of steel nearly half as long as it is tall, bound in two red bands, gold over the
# knuckles, hanging in fists beside its knees; its bare arms are a wrestler's; steel plates lie over chest and back, a
# collar stands up behind the head and dips under the chin, a gold champion's belt is as deep as the head is; the crest
# of pads is a gladiator's helmet with a gold brow and a red comb.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, sheet, loop, hull, torus, boxy, unit, axes, srgb, on_ell, spline, outward, sibling, args

steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

SKIN, SKIN2 = "#C8A58F", "#B08A74"
STEEL, STEEL2, STEEL3 = "#8699A7", "#6E8192", "#A4B4C0"
SUIT, RED, RED2, GOLD, GOLD2, INK = "#43454B", "#B13F3D", "#8C2F33", "#DEB253", "#B4863A", "#1C1A20"

H, HR = np.array([0, -0.032, 0.822]), np.array([0.093, 0.094, 0.098])                # the head within the helmet
HELM, HELMR = np.array([0, -0.022, 0.835]), np.array([0.107, 0.109, 0.103])


# ---- plates ------------------------------------------------------------------------------------------------------------
def put(shape, c, ex, ey, ez):
    """A shape made about nought set at c with its own axes."""
    V, F = shape
    return outward((np.asarray(V) @ np.stack([ex, ey, ez]) + np.array(c, float), F))


def block(c, F, half, n=4.5, sub=3):
    return put(ell((0, 0, 0), half, deform=boxy(n), sub=sub), c, *F)


def around(P, rx, ry, cy=0.0):
    """The surface of a trunk: at (a, z) - a in degrees from the front toward +X - from its half widths by height."""
    fine = np.linspace(P[0], P[-1], 161); ker = np.hanning(33); ker /= ker.sum()     # the table's corners smoothed
    rx, ry = (np.convolve(np.pad(np.interp(fine, P, r), 16, mode="reflect", reflect_type="odd"), ker, "valid") for r in (rx, ry))
    P = fine
    def S(a, z):
        a, z = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(z, float))
        X, Y = np.interp(z, P, rx), np.interp(z, P, ry)
        return np.stack([X * np.sin(a), cy - Y * np.cos(a), z], -1)
    return S


def outer(S, a, z):
    """The surface's outward normal at (a, z)."""
    d = np.cross(S(a + 1.0, z) - S(a - 1.0, z), S(a, z + 0.006) - S(a, z - 0.006))
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def plate(S, outline, lift, bevel=0.84, per=6, smooth=False, sink=0.02):
    """A plate of armour lying on a surface S(a, z): its outline (star-shaped about its middle), standing lift off the
    surface with a bevelled rim, closed behind."""
    o = np.array(outline, float)
    if smooth:
        o = spline([(*p, 0) for p in o], per=per, closed=True)[:, :2]
    else:
        o = np.concatenate([p + (q - p) * np.linspace(0, 1, per, endpoint=False)[:, None] for p, q in zip(o, np.roll(o, -1, axis=0))])
    c = o.mean(0); n = len(o)
    def ring(t, h):
        q = c + (o - c) * t
        return S(q[:, 0], q[:, 1]) + outer(S, q[:, 0], q[:, 1]) * h
    rows = [ring(0.12, lift), ring(0.5, lift), ring(bevel, lift), ring(bevel, lift), ring(1.0, lift * 0.45), ring(1.0, lift * 0.45), ring(1.0, -sink), ring(1.0, -sink), ring(0.5, -sink), ring(0.12, -sink)]
    V = np.concatenate(rows); F = []
    for i in range(len(rows) - 1):
        if i in (2, 4, 6):
            continue
        for j in range(n):
            F.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
    F.append(list(range(n))[::-1]); F.append([(len(rows) - 1) * n + j for j in range(n)])
    return outward((V, F))


def edge(S, pts, r, lift, closed=False, per=5):
    """A rolled rim along points of a surface."""
    p = np.array(pts, float)
    q = S(p[:, 0], p[:, 1]) + outer(S, p[:, 0], p[:, 1]) * lift
    return loop(q, r, seg=8, per=per) if closed else outward(tube(q, [r] * len(q), seg=8, per=per))


Z = [0.32, 0.38, 0.45, 0.52, 0.58, 0.65, 0.70, 0.75]
TRUNK = around(Z, [0.128, 0.136, 0.14, 0.152, 0.174, 0.182, 0.168, 0.12], [0.098, 0.104, 0.102, 0.108, 0.124, 0.128, 0.115, 0.085])
BELT = around([0.3, 0.6], [0.147, 0.147], [0.111, 0.111])


def add_trunk(k):
    k.add("chest", ell((0, 0.0, 0.625), (0.168, 0.112, 0.1)), SUIT, "body")
    k.add("waist", tube([(0, 0, 0.58), (0, 0, 0.47), (0, 0.002, 0.385)], [0.105, 0.1, 0.1]), SUIT, "body")
    k.add("flank", ell((0.055, 0.0, 0.47), (0.082, 0.1, 0.11)), SUIT, "body", mirror=True)
    k.add("hips", ell((0, 0.005, 0.355), (0.128, 0.1, 0.07)), SUIT, "body")
    k.add("nape", tube([(0, 0.0, 0.68), (0, -0.01, 0.76)], [0.07, 0.062]), SUIT, "head")
    st = dict(fuse=False, surface="metal")
    for s in (1, -1):
        m = lambda L: [(a * s, z) for a, z in L]
        k.add(f"pec{s}", plate(TRUNK, m([(2, 0.69), (2, 0.6), (8, 0.572), (40, 0.562), (62, 0.592), (68, 0.65), (58, 0.7), (20, 0.712)]), 0.028), STEEL, "body", **st)
        k.add(f"back{s}", plate(TRUNK, m([(178.6, 0.75), (178.6, 0.575), (150, 0.552), (112, 0.572), (100, 0.64), (112, 0.705), (150, 0.75)]), 0.02), STEEL, "body", **st)
        k.add(f"side{s}", plate(TRUNK, m([(44, 0.558), (58, 0.52), (92, 0.512), (102, 0.56), (92, 0.62), (72, 0.6)]), 0.011), STEEL2, "body", **st)
        k.add(f"sideline{s}", edge(TRUNK, m([(42, 0.552), (56, 0.51), (80, 0.499), (100, 0.518), (120, 0.55), (150, 0.54), (178, 0.553)]), 0.0085, 0.008), GOLD, "body", **st)
        k.add(f"armhole{s}", edge(TRUNK, m([(74, 0.67), (76, 0.62), (100, 0.56)]), 0.008, 0.012), GOLD, "body", **st)
    k.add("belly", plate(TRUNK, [(-46, 0.572), (-40, 0.535), (-22, 0.505), (22, 0.505), (40, 0.535), (46, 0.572), (20, 0.588), (-20, 0.588)], 0.012), STEEL2, "body", **st)
    # the red yoke under the throat, to a point, rimmed in gold
    k.add("yoke", plate(TRUNK, [(-52, 0.728), (0, 0.735), (52, 0.728), (30, 0.7), (0, 0.662), (-30, 0.7)], 0.03, bevel=0.9), RED, "body", fuse=False, surface="cloth")
    k.add("yokerim", edge(TRUNK, [(-56, 0.722), (-30, 0.697), (0, 0.657), (30, 0.697), (56, 0.722)], 0.0085, 0.029, per=1), GOLD, "body", **st)
    # the straps over the shoulders
    def strap(u, v):
        q = np.radians(-14 + 208 * u)
        x = 0.128 + 0.08 * v
        return np.stack([x, -0.118 * np.cos(q) * (1 + 0.02 * v), 0.676 + (0.102 - 0.012 * v) * np.sin(q)], -1)
    k.add("strap", outward(sheet(strap, 25, 5, 0.022)), RED, "body", fuse=False, mirror=True, surface="cloth")
    for i, v in enumerate((0.0, 1.0)):
        u = np.linspace(0, 1, 13)
        k.add(f"straprim{i}", outward(tube(strap(u, np.full(13, v)), [0.0125] * 13, seg=8, per=2)), GOLD, "body", mirror=True, **st)
    for i, u in enumerate((0.0, 0.22, 0.78, 1.0)):
        k.add(f"strapbar{i}", outward(tube(strap(np.full(3, u), np.array([0, 0.5, 1.0])), [0.0125] * 3, seg=8, per=2)), GOLD, "body", mirror=True, **st)


def add_belt(k):
    st = dict(fuse=False, surface="metal")
    def band(z0, z1, off):
        def at(u, v):
            a = 180 + 360 * u
            return BELT(a, 0.45) * (1, 1, 0) + np.stack([np.sin(np.radians(a)) * off, -np.cos(np.radians(a)) * off, z0 + (z1 - z0) * v], -1)
        return at
    k.add("beltred", outward(sheet(band(0.378, 0.502, 0.0), 73, 3, 0.02)), RED, "body", fuse=False, surface="leather")
    k.add("beltgold", outward(sheet(band(0.4, 0.48, 0.006), 73, 3, 0.02)), GOLD, "body", **st)
    for i, a in enumerate((58, 88, 118, 150)):
        for s in (1, -1):
            w = 11 if a > 60 else 10
            k.add(f"stud{s}{i}", plate(BELT, [(s * a + x * w, 0.44 + y * 0.029) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0285, bevel=0.76, sink=0), GOLD, "body", **st)
            k.add(f"studrim{s}{i}", edge(BELT, [(s * a + x * (w + 2.5), 0.44 + y * 0.035) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.0045, 0.0165, closed=True, per=3), GOLD2, "body", **st)
    # the great plate before it: an octagon in a red border, a groove, a ring of blocks, a shield in its middle
    O = [(math.cos(t), math.sin(t)) for t in np.radians(np.arange(8) * 45 + 22.5)]
    big = lambda r, q=1.0: [(x * r * 47, 0.435 + y * r * 0.096 * q) for x, y in O]
    k.add("platered", plate(BELT, big(1.1), 0.03, sink=0), RED, "body", fuse=False, surface="leather")
    k.add("plate", plate(BELT, big(1.0), 0.042, bevel=0.88, sink=0), GOLD, "body", **st)
    k.add("groove", edge(BELT, big(0.7), 0.0065, 0.0425, closed=True, per=3), GOLD2, "body", **st)
    for i in range(8):
        t = math.radians(45 * i); x, y = math.cos(t), math.sin(t)
        q = [(x * r * 47 - y * w * 47, 0.435 + y * r * 0.096 + x * w * 0.096) for r, w in ((0.79, -0.21), (0.92, -0.24), (0.92, 0.24), (0.79, 0.21))]
        k.add(f"tooth{i}", plate(BELT, q, 0.0485, bevel=0.7, sink=0), GOLD, "body", **st)
    k.add("shieldrim", plate(BELT, [(-21, 0.473), (21, 0.473), (21, 0.43), (0, 0.394), (-21, 0.43)], 0.049, bevel=0.86, sink=0), GOLD2, "body", **st)
    k.add("shield", plate(BELT, [(-15.5, 0.465), (15.5, 0.465), (15.5, 0.433), (0, 0.407), (-15.5, 0.433)], 0.057, bevel=0.82, sink=0), GOLD, "body", **st)


def add_legs(k):
    st = dict(fuse=False, mirror=True, surface="metal")
    HIP, KNEE, ANK = np.array([0.082, 0.004, 0.35]), np.array([0.132, -0.03, 0.225]), np.array([0.152, 0.008, 0.075])
    k.add("thigh", ell((HIP + KNEE) / 2 + (0.002, 0.004, 0.006), (0.066, 0.07, 0.082), rot=(8, -18, 0)), SUIT, "leg{s}", mirror=True)
    k.add("knee", ell(KNEE, (0.05, 0.05, 0.045)), SUIT, "leg{s}", mirror=True)
    k.add("ankle", tube([KNEE, ANK, ANK + (0.002, -0.014, -0.03)], [0.045, 0.046, 0.042]), SUIT, "leg{s}", mirror=True)
    d = unit(*(KNEE - HIP))
    k.add("cuisse", lathe(HIP, d, [(0, 0.0), (0.062, 0.0), (0.0795, 0.03), (0.08, 0.07), (0.069, 0.112), (0.058, 0.118), (0, 0.118)], seg=30), STEEL, "leg{s}", **st)
    # the skirt of the hips: a plate over each thigh from under the belt, rimmed in gold below
    T = around([0.24, 0.4], [0.198, 0.14], [0.132, 0.11])
    L = [(34, 0.392), (40, 0.33), (58, 0.282), (92, 0.268), (120, 0.29), (132, 0.392)]
    k.add("tasset", plate(T, L, 0.012, bevel=0.88), STEEL, "body", **st)
    k.add("tassetrim", edge(T, [(36, 0.392), (42, 0.325), (60, 0.275), (92, 0.261), (122, 0.285), (134, 0.392)], 0.0095, 0.006, per=3), GOLD, "body", **st)
    # greaves, flaring over the ankle, and red pads on the knees
    u = unit(*(KNEE - ANK))
    k.add("greave", lathe(ANK - u * 0.004, u, [(0, 0), (0.066, 0.0), (0.073, 0.007), (0.073, 0.013), (0.063, 0.021), (0.0585, 0.033), (0.0675, 0.068), (0.0715, 0.1), (0.063, 0.128), (0.045, 0.134), (0, 0.134)], seg=30), STEEL, "leg{s}", **st)
    f = unit(0.18, -1, 0.12); x = unit(*np.cross((0, 0, 1.0), f)); up = np.cross(f, x); K = KNEE + (0.004, -0.045, 0.012)
    hexa = [(0.0, 1.0), (0.82, 0.72), (0.95, -0.1), (0.5, -1.0), (-0.5, -1.0), (-0.95, -0.1), (-0.82, 0.72)]
    pad = lambda r, a, b: [K + x * p * 0.046 * r + up * q * 0.056 * r + f * h for h in (a, b) for p, q in hexa]
    k.add("padrim", hull(pad(1.22, -0.03, 0.006) + pad(1.08, 0.0, 0.017), merge=8), GOLD, "leg{s}", **st)
    k.add("pad", hull(pad(0.98, 0.0, 0.017) + pad(0.6, 0.02, 0.034), merge=8), RED, "leg{s}", fuse=False, mirror=True, surface="shell")
    # the feet: a dark boot, a domed plate over the instep, three square toes
    B = np.array([0.156, -0.03, 0.0]); q = math.radians(9)
    fw, sd, zz = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0]), np.array([0, 0, 1.0])
    k.add("boot", ell(B + (0, 0.014, 0.036), (0.058, 0.082, 0.036), rot=(0, 0, 9)), SUIT, "leg{s}", mirror=True)
    k.add("heel", block(B - fw * 0.05 + (0, 0, 0.038), (sd, fw, zz), (0.061, 0.053, 0.0385), 3.4), STEEL2, "leg{s}", **st)
    def instep(U, V):
        a = np.radians(-92 + 184 * U)
        w, h = 0.066 + 0.004 * V, 0.078 - 0.03 * V
        o = -0.004 + 0.062 * V
        return B[None, None] + sd * (w * np.sin(a))[..., None] + fw * o[..., None] + zz * (0.006 + h * np.cos(a) * 1.0)[..., None]
    k.add("instep", outward(sheet(instep, 17, 5, 0.014)), STEEL, "leg{s}", **st)
    for i, t in enumerate((-0.045, 0.0, 0.045)):
        k.add(f"toe{i}", block(B + sd * t * 1.04 + fw * (0.088 - 6 * t * t) + (0, 0, 0.0265), (unit(*(sd + fw * -t * 3)), unit(*(fw + sd * t * 3)), zz), (0.0245, 0.036, 0.0265), 4), STEEL if i % 2 else STEEL3, "leg{s}", **st)


SH, EL = np.array([0.212, 0.004, 0.672]), np.array([0.302, 0.016, 0.52])
D = unit(0.09, -0.3, -1.0)                                                             # down the gauntlet to the fist
G0 = np.array([0.31, 0.004, 0.532])                                                    # its mouth, at the upper band


def add_arms(k):
    k.add("deltoid", ell(SH, (0.083, 0.086, 0.09), rot=(0, 14, 0)), SKIN, "arm{s}", mirror=True)
    k.add("biceps", ell((SH + EL) / 2 + (0.012, -0.012, -0.004), (0.062, 0.067, 0.082), rot=(0, -30, 0)), SKIN, "arm{s}", mirror=True)
    k.add("arm", tube([SH, EL, G0 + D * 0.05], [0.066, 0.055, 0.055]), SKIN, "arm{s}", mirror=True)
    st = dict(fuse=False, mirror=True, surface="metal")
    f = unit(*(np.array([0, -1.0, 0]) - D * (D @ (0, -1.0, 0)))); o = np.cross(f, D); o = o if o[0] > 0 else -o
    R = 0.1
    k.add("barrel", lathe(G0, D, [(0, 0.012), (R * 0.72, 0.012), (R * 0.95, 0.0), (R, 0.012), (R * 0.985, 0.075), (R * 0.93, 0.155), (R * 0.8, 0.185), (0, 0.185)], seg=40), STEEL, "arm{s}", **st)
    k.add("mouth", lathe(G0 - D * 0.004, D, [(0, 0.0), (R * 0.8, 0.0), (R * 0.8, 0.02), (0, 0.02)], seg=32), INK, "arm{s}", fuse=False, mirror=True)
    for i, (t, r) in enumerate(((0.02, 1.18), (0.118, 1.12))):
        h = 0.024 if i == 0 else 0.02
        k.add(f"band{i}", lathe(G0 + D * t, D, [(0, -h), (R * r * 0.93, -h), (R * r, -h * 0.72), (R * r, h * 0.72), (R * r * 0.93, h), (0, h)], seg=44), RED, "arm{s}", fuse=False, mirror=True, surface="shell")
    # the guard that stands up from the mouth behind the elbow, on the outer side
    g = unit(*(o * 0.92 - f * 0.38)); g2 = np.cross(D, g)
    def guard(u, v):
        a = np.radians(-62 + 124 * u)
        t = 0.03 - (0.052 + 0.088 * np.clip(np.cos(np.radians((-62 + 124 * u) * 1.25)), 0, 1) ** 0.6) * v
        r = R * (1.0 + 0.03 * v)
        return G0 + D * t[..., None] + (g * np.cos(a)[..., None] + g2 * np.sin(a)[..., None]) * r[..., None]
    k.add("guard", outward(sheet(guard, 21, 6, 0.024)), STEEL, "arm{s}", **st)
    # the hand: a slab of steel, its knuckles plated in gold, four fingers curled in under it, the thumb laid before
    C = G0 + D * 0.225
    F = (o, f, D)
    at = lambda a, b, c: C + o * a + f * b + D * c
    k.add("palm", block(at(0, 0, 0.004), F, (0.082, 0.098, 0.074), 3.6), STEEL, "arm{s}", **st)
    k.add("handback", block(at(0.03, -0.004, -0.004), F, (0.064, 0.078, 0.058), 5), STEEL3, "arm{s}", **st)
    k.add("grip", block(at(-0.02, 0, 0.07), F, (0.06, 0.088, 0.034), 3), INK, "arm{s}", fuse=False, mirror=True)
    k.add("inset", block(at(-0.052, 0.012, 0.05), F, (0.034, 0.05, 0.02), 4), RED, "arm{s}", fuse=False, mirror=True)
    for i in range(4):
        b = 0.0765 - 0.051 * i; w = 0.0235; q = 0.006 * (i in (0, 3))
        k.add(f"knuckle{i}", block(at(0.07 - q, b, 0.057 - q), (unit(*(o + D * 0.5)), f, unit(*(D - o * 0.5))), (0.025, w * 0.95, 0.032), 4.5), GOLD, "arm{s}", **st)
        k.add(f"finger{i}", block(at(0.042 - q, b, 0.096 - q), (unit(*(o - D * 0.45)), f, unit(*(D + o * 0.45))), (0.037, w, 0.029), 4), STEEL, "arm{s}", **st)
        k.add(f"tip{i}", block(at(-0.024 - q, b, 0.1 - q), (unit(*(o + D * 0.3)), f, unit(*(D - o * 0.3))), (0.034, w * 0.94, 0.0265), 3.6), STEEL2, "arm{s}", **st)
    t0, t1 = unit(*(D + o * -0.32 + f * 0.12)), unit(*(D + o * 0.62 - f * 0.1))
    k.add("thumbroot", lathe(at(-0.012, 0.08, -0.01), f, [(0, 0), (0.044, 0.0), (0.044, 0.03), (0.036, 0.038), (0, 0.038)], seg=22), STEEL2, "arm{s}", **st)
    k.add("thumb0", block(at(-0.028, 0.114, 0.024), (unit(*np.cross(f, t0)), f, t0), (0.031, 0.029, 0.037), 3.6), STEEL, "arm{s}", **st)
    k.add("thumbjoint", block(at(-0.038, 0.113, 0.062), F, (0.025, 0.024, 0.018), 3, sub=2), INK, "arm{s}", fuse=False, mirror=True)
    k.add("thumb1", block(at(-0.018, 0.114, 0.092), (unit(*np.cross(f, t1)), f, t1), (0.0275, 0.027, 0.036), 3.6), STEEL3, "arm{s}", **st)


def add_collar(k):
    def wall(u, v):
        a = 180 + 360 * u; q = np.radians(a)
        c = np.cos(q)                                                                  # 1 before the throat
        away = np.abs((a + 180) % 360 - 180)
        dip = 0.03 * np.clip((30 - away) / 9, 0, 1)
        lo = 0.725 - 0.027 * c
        hi = 0.815 - 0.052 * c + 0.03 * np.clip(-c, 0, 1) - dip
        r = 1 + 0.1 * v
        return np.stack([0.15 * r * np.sin(q), -0.006 - (0.133 + 0.01 * v) * r * c, lo + (hi - lo) * v], -1)
    k.add("collar", outward(sheet(wall, 121, 7, 0.024)), STEEL, "body", fuse=False, surface="metal")
    k.add("collarfoot", outward(loop([wall(np.array([[u]]), np.array([[0.0]]))[0, 0] * (1.05, 1.05, 1) for u in np.linspace(0, 1, 24, endpoint=False)], 0.017, seg=10, per=3)), STEEL2, "body", fuse=False, surface="metal")
    k.add("well", lathe((0, -0.002, 0.722), unit(0, -0.14, 1), [(0, -0.02), (0.138, -0.02), (0.138, 0.0), (0, 0.0)], seg=36), SUIT, "body", fuse=False)


# ---- the head ----------------------------------------------------------------------------------------------------------
def dome(a, z, lift=0.0):
    """The helmet's shell at an angle from the front and a height over its middle (a share of its radius)."""
    a = np.radians(a); w = np.sqrt(np.clip(1 - z * z, 0.0004, 1))
    r = HELMR + lift
    return HELM + np.stack([r[0] * w * np.sin(a), -r[1] * w * np.cos(a), r[2] * z], -1)


def add_head(k):
    st = dict(fuse=False, surface="metal")
    k.add("head", ell(H, HR), SKIN, "head")
    k.add("jaw", ell(H + (0, -0.03, -0.052), (0.066, 0.064, 0.044)), SKIN, "head")
    # the shell: down to the brow before, to the jaw at the cheeks, to the nape behind
    def shell(u, v):
        a = 180 + 360 * u; away = np.abs((a + 180) % 360 - 180)
        foot = np.interp(away, [0, 44, 52, 70, 95, 180], [0.3, 0.3, -0.62, -0.78, -0.6, -0.75])
        t = np.radians(4) + (np.arccos(foot) - np.radians(4)) * v
        q = np.radians(a); w = np.where(t > np.pi / 2, 1 - 0.1 * np.clip(-np.cos(t), 0, 1), np.sin(t))
        return HELM + np.stack([HELMR[0] * w * np.sin(q), -HELMR[1] * w * np.cos(q), HELMR[2] * np.cos(t)], -1)
    k.add("helm", outward(sheet(shell, 145, 17, 0.013)), STEEL, "head", **st)
    # the brow of gold: a six-sided boss and two wings that climb to the temples, and the bar down the nose
    for s in (1, -1):
        for j in range(2):
            lo = np.array([(3, 0.2), (36, 0.31), (70, 0.53)]); hi = np.array([(3, 0.5), (34, 0.58), (68, 0.76)])
            a, b = (lo[0], lo[1]) if j == 0 else (lo[1], lo[2]); c, d = (hi[0], hi[1]) if j == 0 else (hi[1], hi[2])
            P = []
            for p in (a, a + (b - a) * 0.5, b, c, c + (d - c) * 0.5, d):
                P += [dome(p[0], p[1], 0.0), dome(p[0], p[1] + (0.03 if p[1] in (a[1], b[1]) else -0.03), 0.017)]
            P = [np.asarray(p) * (s, 1, 1) for p in P]
            k.add(f"brow{s}{j}", hull(P, merge=12), GOLD, "head", **st)
    hx = [(math.cos(t), math.sin(t)) for t in np.radians(np.arange(6) * 60 + 30)]
    bc, n = dome(0, 0.37, 0.004), unit(0, -1, 0.35); up = np.cross(n, (1.0, 0, 0)); up = up if up[2] > 0 else -up
    k.add("boss", hull([bc + np.array([1.0, 0, 0]) * x * r + up * y * r * 1.1 + n * h for r, h in ((0.03, 0.0), (0.03, 0.018), (0.021, 0.027)) for x, y in hx], merge=8), GOLD, "head", **st)
    k.add("nose", hull([H + (x * w, y, z) for x in (1, -1) for w, y, z in ((0.0125, -0.088, 0.045), (0.0125, -0.112, 0.045), (0.0165, -0.088, -0.018), (0.0145, -0.118, -0.016), (0.012, -0.088, -0.026))], merge=6), STEEL2, "head", **st)
    # the red crown between two gold lines, and the comb: a gold block before, a red sickle behind
    def crown(u, v):
        t = np.radians(-60 + 205 * u); x = -0.05 + 0.1 * v
        w = np.sqrt(1 - (x / HELMR[0]) ** 2)
        return HELM + np.stack([x * np.ones_like(t), -(HELMR[1] + 0.006) * w * -np.sin(t) * 1.0, (HELMR[2] + 0.006) * w * np.cos(t)], -1)
    k.add("crown", outward(sheet(crown, 33, 7, 0.012)), RED, "head", fuse=False, surface="shell")
    for i, v in enumerate((0.0, 1.0)):
        u = np.linspace(0, 1, 17)
        k.add(f"crownrim{i}", outward(tube(crown(u, np.full(17, v)), [0.0085] * 17, seg=8, per=2)), GOLD, "head", **st)
    yz = lambda r, t: HELM + np.array([0, r * math.sin(math.radians(t)), r * math.cos(math.radians(t))])
    P = []
    for t, r in ((-34, 0.146), (-12, 0.156), (12, 0.157), (38, 0.15), (64, 0.137), (88, 0.12)):
        P.append((yz(0.09, t), yz(r, t), 0.0265))
    V, F = [], []
    for a, b, w in P:
        V += [a + (w, 0, 0), b + (w, 0, 0) - (b - a) * 0.12, b + (w * 0.6, 0, 0), b - (w * 0.6, 0, 0), b - (w, 0, 0) - (b - a) * 0.12, a - (w, 0, 0)]
    m = 6
    for i in range(len(P) - 1):
        for j in range(m):
            F.append([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j])
    F += [list(range(m))[::-1], [(len(P) - 1) * m + j for j in range(m)]]
    k.add("comb", outward((np.array(V), F)), RED, "head", fuse=False, surface="shell")
    ring = [yz(0.09, -50), yz(0.09, -22), yz(0.148, -43), yz(0.163, -21), yz(0.172, -25), yz(0.172, -37)]
    k.add("combfront", hull([p + (s * w, 0, 0) for s in (1, -1) for w, sh in ((0.0285, 0.94), (0.02, 1.0)) for p in [HELM + (q - HELM) * sh for q in ring]], merge=6), GOLD, "head", **st)
    k.add("ear", lathe(HELM + (HELMR[0] - 0.012, 0.022, -0.012), (1, 0, 0), [(0, 0), (0.032, 0.0), (0.032, 0.018), (0.026, 0.026), (0.017, 0.026), (0.013, 0.02), (0, 0.02)], seg=24), STEEL2, "head", mirror=True, **st)
    # a chin guard of gold
    k.add("chin", hull([H + np.array(p) for x in (1, -1) for p in ((0.03 * x, -0.082, -0.052), (0.034 * x, -0.082, -0.092), (0.022 * x, -0.108, -0.056), (0.026 * x, -0.108, -0.088), (0.016 * x, -0.09, -0.102))], merge=6), GOLD, "head", **st)
    k.add("mouth", outward(tube([H + (x, -0.0925 + 9 * x * x, -0.0365 - 7 * x * x) for x in (-0.034, -0.018, 0, 0.018, 0.034)], [0.0025, 0.0042, 0.0045, 0.0042, 0.0025], seg=7, per=4)), INK, "head", fuse=False)


# ---- the eyes: its forebear's fierce whites, cut on a slope by the gold brow -------------------------------------------
ALMOND = [(-1.0, -0.42), (-0.6, 0.16), (0.1, 0.62), (0.75, 0.92), (1.05, 0.7), (1.0, 0.0), (0.62, -0.68), (0.0, -0.92), (-0.65, -0.82)]


def eye(u, v):
    c = np.tile(srgb("#F6F4F0"), (len(u), 1))
    c[np.hypot((u + 0.16) / 0.44, (v + 0.1) / 0.66) < 1] = srgb("#5E7F9A")
    c[np.hypot((u + 0.18) / 0.22, (v + 0.1) / 0.44) < 1] = srgb(INK)
    c[np.hypot((u - 0.02) / 0.15, (v - 0.16) / 0.19) < 1] = (1, 1, 1)
    return c


def pugilord(src, out):
    k = Kit(src, coat="skin")
    add_trunk(k)
    add_belt(k)
    add_legs(k)
    add_arms(k)
    add_collar(k)
    add_head(k)
    k.build(voxel=0.0078, smooth=4, band=0.006, wband=0.025)
    n = unit(0.42, -0.9, 0.05)
    p = on_ell(H, HR, (0.42, -0.9, 0.09))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0305, 0.0235), ALMOND, eye, SKIN, INK, rimwide=1.2, shut=1.0, line=0.2))
    k.export(out)


if __name__ == "__main__":
    pugilord(*args())
