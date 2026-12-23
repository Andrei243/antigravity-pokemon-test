# Volcamel (No. 2323 of our own, grown from Camerupt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/volcamel.py -- <the export's Volcamel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2323-Volcamel.jpg) and its three views: Camerupt grown into a great
# dark red camel that carries its head up on a shaggy neck. The two stub volcanoes have become three ribbed cones of dark
# stone, the middle one the tallest thing about it, lava standing in their craters and running down their flanks; stone
# has broken out on its shoulders, thighs, cheeks and shins; the face is a heavy brown muzzle under brows of rock with
# small burning eyes, and the tail ends in a brush of ash.
# Joints: body (0, 0, 0.264), head (0, -0.194, 0.264), leg (0.115, -0.119, 0.132), hind (0.115, 0.14, 0.132).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

Bird = sibling("glacirune").Bird
lock = sibling("bovarch").strand
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

RED, LIT, SHADE, DEEP = "#7C2D28", "#93392F", "#5E2321", "#441A1C"
SKIN, MUZZLE, LIP = "#5E4037", "#765548", "#3A2622"
ROCK, ROCK2, ROCK3, PIT = "#51443C", "#443831", "#63544A", "#2A211F"
LAVA, HOT = "#FB7A14", "#FFB02E"
ASH, ASH2, CLAW, INK = "#55524F", "#3E3C3B", "#38302D", "#1C1210"

HC = np.array([0, -0.325, 0.462])                                                    # the head


# ---- places on the hide ----------------------------------------------------------------------------------------------
def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d)))
    return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


def stone(b, name, c, n, up, w, h, t, seed, bone, mirror=False, colour=None):
    """A split of stone lying on the hide: a kite of uneven corners with a broad worn face."""
    rs = np.random.RandomState(seed)
    n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); P = []
    for a, d in ((-0.5, -1.0), (0.45, -0.95), (0.98, -0.2), (0.8, 0.55), (0.1, 1.05), (-0.75, 0.68), (-1.0, -0.15)):
        a, d = a * rs.uniform(0.86, 1.1), d * rs.uniform(0.88, 1.1)
        for g, z in ((1.0, -0.8), (1.0, 0.3), (0.62, 1.0)):
            P.append(np.array(c) + x * a * w * g + u * d * h * g + n * t * z)
    b.add(name, hull(P, merge=6), colour or (ROCK, ROCK3, ROCK2)[seed % 3], bone, fuse=False, mirror=mirror, surface="shell")


def add_body(k):
    k.add("barrel", ell((0, 0.02, 0.32), (0.166, 0.228, 0.148)), RED, "body")
    k.add("breast", ell((0, -0.15, 0.315), (0.138, 0.122, 0.158)), RED, "body")
    k.add("rump", ell((0, 0.165, 0.324), (0.146, 0.108, 0.136)), RED, "body")
    k.add("neck", tube([(0, -0.15, 0.36), (0, -0.23, 0.385), (0, -0.275, 0.43), (0, -0.29, 0.475)], [0.118, 0.105, 0.085, 0.074], seg=20), RED, "head")
    k.add("throat", ell((0, -0.24, 0.335), (0.09, 0.085, 0.1)), RED, "head")
    for nm, bone, x, y, back in (("leg", "leg{s}", 0.115, -0.125, 0), ("hind", "hind{s}", 0.112, 0.16, 1)):
        k.add(nm + "top", ell((x * 0.93, y, 0.29 if not back else 0.285), (0.074, 0.084, 0.12)), RED, bone, mirror=True)
        k.add(nm + "arm", tube([(x, y, 0.24), (x * 1.05, y + 0.012 + 0.012 * back, 0.165)], [0.076, 0.065]), RED, bone, mirror=True)
        k.add(nm + "shin", tube([(x * 1.05, y + 0.012 + 0.014 * back, 0.16), (x * 1.08, y + 0.01 + 0.024 * back, 0.095), (x * 1.09, y - 0.004, 0.054)], [0.057, 0.05, 0.052]), SKIN, bone, mirror=True, surface="skin")
        k.add(nm + "foot", ell((x * 1.1, y - 0.022, 0.03), (0.058, 0.062, 0.031)), SKIN, bone, mirror=True, surface="skin")
        for i, dx in enumerate((-0.042, -0.0145, 0.0145, 0.042)):
            t = np.array([x * 1.1 + dx, y - 0.068 + 9 * dx * dx, 0.024])
            k.add(f"{nm}toe{i}", ell(t, (0.018, 0.027, 0.023), sub=3), SKIN, bone, mirror=True, surface="skin")
            k.add(f"{nm}claw{i}", lick([t + (0, 0.0, 0.006), t + (0, -0.024, 0.006), t + (0, -0.041, -0.016)], [0.012, 0.0125, 0.003], (0, 0, 1), 0.8), CLAW, bone, fuse=False, mirror=True, surface="shell")
    k.paint(lambda P: 0.75 * inside(P[:, 2] - 0.262 - 0.06 * np.abs(P[:, 1]), 0.05), SHADE, on=["barrel", "breast", "rump"])
    k.paint(lambda P: 0.8 * inside(P[:, 2] - 0.3, 0.04) * inside(P[:, 1] + 0.13, 0.03), DEEP, on=["breast", "throat"])
    k.paint(lambda P: 0.6 * inside(0.4 - P[:, 2], 0.05), LIT, on=["barrel", "rump", "legtop", "hindtop"])


def add_head(b):
    k = b.k
    k.add("skull", ell(HC, (0.074, 0.08, 0.074)), RED, "head")
    k.add("face", ell(HC + (0, -0.045, -0.01), (0.066, 0.062, 0.062)), SKIN, "head", surface="skin")
    k.add("muzzle", ell(HC + (0, -0.118, -0.03), (0.047, 0.066, 0.043), rot=(12, 0, 0)), MUZZLE, "head", surface="skin")
    k.add("bridge", tube([HC + (0, -0.055, 0.036), HC + (0, -0.105, 0.022), HC + (0, -0.155, -0.004)], [0.036, 0.029, 0.027]), MUZZLE, "head", surface="skin")
    k.add("lips", ell(HC + (0.019, -0.164, -0.045), (0.028, 0.027, 0.031)), MUZZLE, "head", mirror=True, surface="skin")
    k.add("jaw", ell(HC + (0, -0.112, -0.08), (0.037, 0.05, 0.023)), SKIN, "head", surface="skin")
    k.add("chin", ell(HC + (0, -0.15, -0.086), (0.025, 0.021, 0.018)), SKIN, "head", surface="skin")
    # the mask of bare hide, ragged against the fur
    def bare(P):
        Q = P - HC
        return inside(Q[:, 1] + 0.026 + 0.006 * tri(Q[:, 2] / 0.03) - 0.25 * np.clip(-Q[:, 2], 0, 0.05), 0.004) * inside(Q[:, 2] - 0.046, 0.004) * inside(-0.105 - Q[:, 2], 0.004) * inside(np.abs(P[:, 0]) - 0.09, 0.01)
    k.paint(bare, SKIN, on=["skull", "neck", "throat"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - HC[2] + 0.064, 0.008) * inside(P[:, 1] - HC[1] + 0.08, 0.02), LIP, on=["jaw", "chin"])
    L = [HC + np.array(p) for p in ((-0.043, -0.112, -0.071), (-0.037, -0.15, -0.0715), (-0.02, -0.176, -0.074), (0, -0.178, -0.069), (0.02, -0.176, -0.074), (0.037, -0.15, -0.0715), (0.043, -0.112, -0.071))]
    k.add("mouth", tube(L, [0.004] + [0.006] * 5 + [0.004], seg=8), INK, "head", fuse=False)
    k.decal(HC + (0.02, -0.184, -0.022), unit(0.45, -1, 0.3), (0.0125, 0.007), INK, up=(0.5, 0, 1), eps=0.003, rings=6, segs=28, mirror=True)
    # the ears, out to the sides, a dark hollow to the front
    for s, nm in ((1, "R"), (-1, "L")):
        o, d = HC + np.array([0.056 * s, 0.018, 0.042]), unit(0.9 * s, 0.1, 0.42)
        k.add("ear" + nm, lick([o - d * 0.01, o + d * 0.022, o + d * 0.05, o + d * 0.082], [0.015, 0.025, 0.021, 0.003], (0, 1, 0), 0.5), SKIN, "head", fuse=False, surface="skin")
        k.add("earpit" + nm, lick([o + d * 0.008 + (0, -0.009, 0), o + d * 0.026 + (0, -0.0105, 0), o + d * 0.046 + (0, -0.009, 0), o + d * 0.066 + (0, -0.004, 0)], [0.006, 0.0135, 0.0115, 0.002], (0, 1, 0), 0.4), LIP, "head", fuse=False, surface="skin")


def add_brows(b):
    """The stones of the brow, low at the nose, and those of the cheek."""
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        q = [(0.012, -0.112, 0.026), (0.015, -0.1, 0.05), (0.04, -0.088, 0.062), (0.072, -0.052, 0.05), (0.078, -0.036, 0.034), (0.066, -0.066, 0.024), (0.04, -0.1, 0.0205),
             (0.018, -0.12, 0.036), (0.045, -0.106, 0.042), (0.075, -0.064, 0.041), (0.04, -0.05, 0.05), (0.07, -0.02, 0.04)]
        b.add(f"brow{s}", hull(np.array([HC + np.array(p) * m for p in q]), merge=8), ROCK3, "head", fuse=False, surface="shell")
        for i, (p, w, h, sd) in enumerate((((0.075, -0.012, -0.045), 0.021, 0.026, 4), ((0.066, -0.036, -0.066), 0.018, 0.021, 9), ((0.054, -0.062, -0.082), 0.014, 0.015, 5))):
            stone(b, f"cheek{s}{i}", HC + np.array(p) * m, (s, -0.4, -0.25), (0.2 * s, 0.5, 1), w, h, 0.013, sd + (s < 0), "head")


# ---- the volcanoes ---------------------------------------------------------------------------------------------------
def cone(b, tree, name, at, top, rt, rx, ry, seed, runs, lean=0.0, dip=2.2, low=0.4):
    """
    A cone of ribbed stone standing on the back: its foot is let down onto the hide wherever that is, its rim is broken
    and lowest at dip (radians from the front toward +X), lava stands in it and runs down from it.
    """
    rs = np.random.RandomState(seed); n, m = 84, 13
    A = np.sort(rs.uniform(0, 2 * math.pi, 7)); A = (A * 0.35 + 0.65 * np.arange(7) * 2 * math.pi / 7)
    H = rs.uniform(0.7, 1.15, 7)
    def rib(a):                                               # 1 on a buttress, 0 in the gully between two
        d = (a[..., None] - A + math.pi) % (2 * math.pi) - math.pi
        return (H * np.exp(-np.abs(d / 0.3) ** 1.6)).max(-1)
    def rim(a):
        return top - 0.022 * (0.5 + 0.5 * np.cos(a - dip)) ** 2 + 0.005 * np.sin(5 * a + seed) + 0.003 * np.sin(11 * a)
    def surf(a, v, off=0.0):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
        g = rib(a + 0.12 * np.sin(5 * v + seed)); q = v ** 1.25
        w = 1 + (0.02 + 0.2 * v) * (g - 0.55) + 0.02 * np.sin(17 * a + 9 * v)
        X = at[0] + np.sin(a) * ((rt + (rx - rt) * q) * w + off); Y = at[1] + lean * v - np.cos(a) * ((rt + (ry - rt) * q) * w + off)
        Z = np.empty_like(X)
        for i in np.ndindex(X.shape):
            p, _ = cast(tree, (X[i], Y[i], 1.0), (0, 0, -1)); foot = max(p[2] if p is not None else 0.3, low) - 0.014
            z1 = rim(a[i])
            Z[i] = z1 + (foot - z1) * v[i]
        return np.stack([X, Y, Z], -1), g
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V, C = [], []
    for v in np.linspace(0, 1, m):
        P, g = surf(a, np.full(n, v)); V.append(P)
        t = np.clip(0.25 + 0.75 * g, 0, 1)[:, None]
        C.append(srgb(PIT) * (1 - t) + srgb(ROCK3 if v < 0.3 else ROCK) * t)
    inner = []
    for r, dz in ((0.84, 0.0), (0.72, -0.012), (0.7, -0.05)):   # over the lip into the crater
        P = np.stack([at[0] + np.sin(a) * rt * r, at[1] - np.cos(a) * rt * r, rim(a) + dz], -1); inner.append(P); C.insert(0, np.tile(srgb(ROCK2 if dz == 0 else PIT), (n, 1)))
    V = np.concatenate(inner[::-1] + V + [[(at[0], at[1], top - 0.07)]]); k = m + 3
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)]
    F += [[len(V) - 1, (j + 1) % n, j] for j in range(n)] + [[(k - 1) * n + j for j in range(n)]]
    C = np.concatenate(C + [[srgb(PIT)]])
    b.add(name, outward((V, F)), None, "body", tint=C, fuse=False, surface="shell")
    b.add(name + "pool", ell((at[0], at[1], top - 0.021), (rt * 0.82, rt * 0.82, 0.011), sub=3), HOT, "body", fuse=False, glow=HOT)
    for i, (a0, L, w) in enumerate(runs):
        t = np.linspace(0, 1, 10); way = a0 + 0.13 * np.sin(5 * t + i + seed)
        P, _ = surf(way, 0.004 + L * t, 0.002)
        c = np.array([at[0], at[1], P[0][2]])
        P = np.concatenate([[c + (P[0] - c) * 0.6 - (0, 0, 0.005)], [c + (P[0] - c) * 0.86 - (0, 0, w * 0.55)], P[1:] + (P[1:] - c) * (1, 1, 0) * -0.02])
        R = np.concatenate([[w * 1.3, w * 1.15], np.interp(t[1:], [0, 0.3, 1], [w * 1.1, w * 0.75, 0.0025])])
        b.add(f"{name}run{i}", outward(tube(P, R, seg=8, per=2)), LAVA, "body", fuse=False, glow=LAVA)
        if L > 0.45:
            u = np.linspace(0, 1, 6); s = 1 if i % 2 else -1
            P, _ = surf(way[4] + 0.42 * s * u, L * (0.44 + 0.62 * u), 0.002)
            b.add(f"{name}fork{i}", outward(tube(P, np.linspace(w * 0.7, 0.0022, 6), seg=8, per=2)), LAVA, "body", fuse=False, glow=LAVA)


def add_stones(b, tree):
    # a cluster on the shoulder, one on the thigh, and strays about the cones' feet; (y, z) as seen from the side
    n = 0
    for bone, group in (("leg{s}", ((-0.135, 0.388, 0.03, 0.037), (-0.112, 0.33, 0.032, 0.036), (-0.165, 0.33, 0.026, 0.034), (-0.148, 0.275, 0.025, 0.031), (-0.08, 0.3, 0.015, 0.018), (-0.085, 0.36, 0.013, 0.015))),
                        ("hind{s}", ((0.135, 0.205, 0.024, 0.03), (0.17, 0.222, 0.02, 0.027), (0.16, 0.178, 0.018, 0.02))),
                        ("body", ((-0.045, 0.405, 0.02, 0.016),))):
        for y, z, w, h in group:
            p, nr = cast(tree, (0.5, y, z), (-1, 0, 0))
            stone(b, f"plate{n}", p + nr * 0.004, nr, (0, -0.25, 1), w, h, 0.0165, n * 7 + 3, bone, mirror=True); n += 1
    # the shins: broad plates down the front and the outer side of each leg
    for bone, y0 in (("leg{s}", -0.125), ("hind{s}", 0.16)):
        for j, (a, z, w, h) in enumerate(((12, 0.158, 0.034, 0.034), (62, 0.122, 0.03, 0.033), (-14, 0.1, 0.029, 0.029), (40, 0.066, 0.03, 0.026))):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); o = np.array([0.122, y0 + 0.01, z])
            p, nr = cast(tree, o + d * 0.2, -d)
            if p is not None:
                stone(b, f"shin{n}", p + nr * 0.002, nr, (0, 0, 1), w, h, 0.0135, n * 5 + 1, bone, mirror=True)
            n += 1


def add_fur(b, tree):
    n = 0
    def tuft(o, d, way, L, r, colour, bone, flick=0.08, mirror=True):
        nonlocal n
        p, nr = cast(tree, o, d)
        if p is None:
            return
        lock(b, f"fur{n}", p - nr * r * 0.25, nr, way, L, r, colour, bone, flick=flick, f=0.5, mirror=mirror); n += 1
    rs = np.random.RandomState(2323)
    # the flanks' coat, lying back and down in loose rows
    for y, z in ((-0.02, 0.35), (0.045, 0.375), (0.025, 0.295), (0.085, 0.32), (0.135, 0.38), (0.15, 0.3), (0.21, 0.35)):
        for q in range(3):                                    # three points to a tuft
            tuft((0.5, y + 0.017 * q, z + 0.008 * (q % 2)), (-1, 0, 0), (0, 0.75, -1), 0.05 + 0.02 * rs.rand(), 0.0105, (SHADE, LIT, RED)[q], "hind{s}" if y > 0.12 else "body", 0.05)
    # the hem of the belly
    for y in np.linspace(-0.06, 0.12, 11):
        tuft((0.5, y, 0.235 + 0.01 * (abs(y) > 0.05)), (-1, 0, 0.12), (-0.15, 0.3, -1), 0.05 + 0.03 * rs.rand(), 0.0155, (SHADE, DEEP)[n % 2], "body", 0.1)
    # skirts round the top of each shin
    for bone, y0 in (("leg{s}", -0.125), ("hind{s}", 0.17)):
        for a in range(0, 360, 30):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
            tuft(np.array([0.118, y0 + 0.006, 0.192]) + d * 0.2, -d, d * 0.12 + (0, 0, -1), 0.05 + 0.03 * rs.rand(), 0.0165, (RED, SHADE)[(a // 30) % 2], bone, 0.12, True)
    # the neck and the breast: long locks in rows that fall and overlap, the lowest a beard
    for r, (z, L, c) in enumerate(((0.225, 0.075, (DEEP, SHADE)), (0.275, 0.085, (SHADE, DEEP)), (0.32, 0.085, (SHADE, RED)), (0.365, 0.08, (RED, SHADE)), (0.41, 0.07, (RED, LIT)))):
        for j, a in enumerate((0, 19, 38, 58, 79, 100) if r % 2 else (9, 28, 48, 68, 90)):
            if r > 2 and a < (30, 60)[r - 3]:
                continue                                      # the muzzle stands before it there
            t = math.radians(a); d = np.array([math.sin(t), -math.cos(t), 0]); o = np.array([0, -0.2 if r < 3 else -0.235, z])
            tuft(o + d * 0.4, -d, d * 0.1 + (0, 0, -1), L * (0.85 + 0.4 * rs.rand()), 0.0175, c[j % 2], "head" if r > 0 else "body", 0.1, a > 0)
    for x, z in ((0.03, 0.36), (0.075, 0.37), (0.11, 0.335), (0.055, 0.31), (0.095, 0.285)):              # behind
        for q in range(2):
            tuft((x + 0.014 * q, 0.6, z), (0, -1, 0), (0.25, 0, -1), 0.055 + 0.02 * rs.rand(), 0.0125, (SHADE, LIT)[q], "body" if x < 0.05 else "hind{s}", 0.08)
    for z, y in ((0.44, -0.2), (0.4, -0.16), (0.475, -0.225)):        # the nape
        tuft((0.4, y, z), (-1, 0, 0), (0, 1, -0.5), 0.07, 0.022, LIT, "head", 0.14)
    # the shock of hair over the crown, thrown back
    for i, (x, y, z, L, up) in enumerate(((0, -0.045, 0.055, 0.075, 0.5), (0.028, -0.038, 0.052, 0.07, 0.45), (0.05, -0.02, 0.04, 0.066, 0.3), (0.014, -0.012, 0.066, 0.075, 0.35), (0.04, 0.01, 0.055, 0.07, 0.2), (0.0, 0.025, 0.066, 0.075, 0.1), (0.03, 0.04, 0.05, 0.075, -0.2), (0.055, 0.035, 0.02, 0.07, -0.4), (0.0, 0.06, 0.045, 0.08, -0.5), (0.036, 0.062, 0.02, 0.08, -0.7))):
        lock(b, f"crown{i}", HC + (x, y, z), unit(x * 8, y * 4, 1), (x * 1.5, 1, up), L, 0.022, (LIT, RED)[i % 2], "head", flick=0.3, f=0.6, mirror=x > 0)


def add_tail(b):
    P = [(0.0, 0.25, 0.375), (0.022, 0.281, 0.34), (0.046, 0.288, 0.28), (0.07, 0.296, 0.222), (0.098, 0.306, 0.185)]
    b.add("tail", outward(tube(P, [0.032, 0.027, 0.021, 0.018, 0.016], seg=12)), RED, "body", fuse=False)
    c = np.array(P[-1]); d = unit(0.62, 0.2, -0.68)
    for i, (o, L) in enumerate((((0, 0, 0), 0.115), ((0.35, 0, 0.25), 0.095), ((-0.3, 0.2, -0.3), 0.1), ((0.1, 0.35, 0.3), 0.085), ((-0.1, -0.35, -0.1), 0.09), ((0.3, -0.2, -0.25), 0.08))):
        w = unit(*(d + np.array(o) * 0.9))
        b.add(f"brush{i}", lick([c - d * 0.02, c + w * L * 0.3, c + w * L * 0.62, c + w * L + (0, 0, 0.012)], [0.014, 0.0235, 0.018, 0.002], (0, 1, 0), 0.8), (ASH, ASH2)[i % 2], "body", fuse=False)


EYE = [(-1.0, -0.35), (-0.5, 0.1), (0.0, 0.42), (0.5, 0.66), (0.95, 0.8), (1.0, 0.2), (0.75, -0.5), (0.25, -0.85), (-0.35, -0.85), (-0.8, -0.65)]


def look(u, v):
    r = np.hypot(u, v + 0.05)[:, None]
    C = srgb("#FFD24A") * np.clip(1 - r, 0, 1) + srgb("#FF9A1E") * np.clip(r, 0, 1)
    C[np.hypot((u + 0.05) / 0.2, (v + 0.1) / 0.26) < 1] = srgb("#A8480C")
    return C


def volcamel(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    add_head(b)
    tree = b.skin(0.0072)
    cone(b, tree, "mid", (0, 0.03), 0.672, 0.047, 0.128, 0.142, 5, ((0.55, 0.62, 0.0085), (-0.25, 0.35, 0.007), (1.5, 0.5, 0.0085), (2.6, 0.4, 0.007), (3.6, 0.62, 0.0085), (4.9, 0.5, 0.0085)), dip=0.9)
    cone(b, tree, "fore", (0, -0.128), 0.572, 0.035, 0.088, 0.075, 8, ((0.8, 0.5, 0.007), (1.9, 0.35, 0.006), (4.8, 0.45, 0.007)), dip=0.9)
    cone(b, tree, "hind", (0, 0.195), 0.585, 0.036, 0.094, 0.082, 11, ((1.4, 0.45, 0.007), (2.9, 0.55, 0.0075), (4.6, 0.45, 0.007)), dip=2.6)
    add_stones(b, tree); add_fur(b, tree); add_tail(b); add_brows(b)
    b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.045)
    n = unit(0.68, -0.73, 0.05); p = HC + (0.048, -0.076, 0.011)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0215, 0.0165), EYE, look, SKIN if state != "Fierce" else INK, INK, rimwide=1.28, shut=1.0, line=0.22, rings=40, segs=128))
    k.export(out)


if __name__ == "__main__":
    volcamel(*args())
