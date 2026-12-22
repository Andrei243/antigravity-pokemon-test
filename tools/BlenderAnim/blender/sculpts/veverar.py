# Veverar (Carpathia No. 10092), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/veverar.py -- <the export's Veverar.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10092-Veverar.jpg) and its brief: Veverel grown into a keeper of the
# forest's stores. A tall red squirrel standing on its haunches, a hollow like an old tree's in its breast, heaped with
# acorns; tall ears with long dark brushes; hands that hang half curled. Behind it, higher than its head, the brush it is
# known by, grown over with boughs of fir that lie along it and stand out all round its edge, golden leaves caught among
# them; at its foot and in its curl its own russet fur still shows, carved with spirals.
#
# The frame, the tail's plane and the spirals are Veverel's (sibling("veverel")). A bough is a stem with two rows of
# needles of four corners each, so that forty of them cost what one tail of locks would.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

vl = sibling("veverel")
hz, lu, m, Fur, loft, mix, tint, lick, sail, R_, B_ = vl.hz, vl.lu, vl.m, vl.Fur, vl.loft, vl.mix, vl.tint, vl.lick, vl.sail, vl.R_, vl.B_
COAT, COATD, COATL, BELLY, BELLYD = "#D5562D", "#A33C22", "#E0683E", "#F4E0B4", "#D3B083"
vl.COAT, vl.COATD, vl.COATL, vl.BELLY = COAT, COATD, COATL, BELLY
FIR, FIRD, FIRL, STEM = "#456440", "#2A3F2D", "#64874F", "#4A3A28"
LEAF, LEAFD, LEAFL = "#D9A345", "#A87432", "#E8BC62"
HOLLOW, RIM, ACORN, ACORNL, CAP = "#33211A", "#B98F68", "#995A34", "#B87A4B", "#5E3F2C"
RUSSET, RUSSETD, SPIRAL = "#8E3A25", "#6B2A1D", "#4C1B16"


class Old(vl.Young):
    """Veverar's measures."""
    YAW, VOXEL, K = -4, 0.0098, 1.9
    TORSO = ((0.09, 0.028, 0.11, 0.105, 0.115), (0.15, 0.018, 0.148, 0.14, 0.145), (0.235, 0.0, 0.14, 0.135, 0.138), (0.33, -0.02, 0.122, 0.12, 0.122), (0.42, -0.045, 0.108, 0.104, 0.108), (0.5, -0.07, 0.088, 0.084, 0.09))
    HEAD, SIZE, HYAW, HPITCH = (-0.006, -0.115, 0.6), 0.125, -4, 0
    HAUNCH = ((0.135, 0.0, 0.135), (0.08, 0.115, 0.125))
    HSTEP = dict(R=(-0.006, 0.0), L=(-0.004, -0.02))
    FOOT = dict(at=(0.125, -0.09), w=0.036, L=0.046, r=0.0145, h=0.042, long=0.058)
    EARS = dict(R=((0.05, -0.105, 0.69), (0.095, -0.075, 0.9), (0.5, -1.0, 0.05)), L=((-0.055, -0.12, 0.695), (-0.105, -0.07, 0.885), (-1.0, -0.42, 0.0)))
    EARW, TUFTL = 0.045, 0.165


def bough(rs, pts, L, w0, count, off=-B_, lean=0.62, flat=1.0):
    """A bough of fir along pts: stem and two rows of needles, L long at its middle, laid flat across off. Shape and colours."""
    P = spline(pts, n=count); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); V, F, C = [], [], []
    a, b, c = srgb(FIR), srgb(FIRD), srgb(FIRL); st = outward(tube(P[::max(1, count // 8)], np.linspace(w0 * 1.5, w0 * 0.6, len(P[::max(1, count // 8)])), seg=5, per=1)); V.append(st[0]); F += [list(f) for f in st[1]]; C.append(np.tile(srgb(STEM), (len(st[0]), 1))); at = len(st[0])
    for i in range(count):
        x = np.cross(D[i], off); x /= np.linalg.norm(x); t = i / (count - 1); l = L * (0.72 + 0.45 * math.sin(math.pi * min(1, 0.25 + 0.75 * t))) * (1 if t < 0.85 else 0.85)
        for s in (1, -1, 0) if i % 2 == 0 and flat > 0.5 else (1, -1):
            d = unit(*(D[i] * (lean + 0.7 * t) + x * s * (1.0 - 0.35 * t) + off * (0.42 if s == 0 else rs.uniform(0.02, 0.2) * flat) + rs.uniform(-0.09, 0.09, 3))); n = unit(*np.cross(d, x if s == 0 else off)); u = np.cross(d, n); w = w0 * 1.7; p = P[i]
            V.append(np.array([p + n * w, p - n * w * 0.5 + u * w * 0.5, p - n * w * 0.5 - u * w * 0.5, p + d * l * rs.uniform(0.85, 1.1)])); q = [[at, at + 1, at + 3], [at + 1, at + 2, at + 3], [at + 2, at, at + 3], [at + 2, at + 1, at]]; F += q; at += 4
            e = (a, c, a, b)[rs.randint(4)]; C.append(np.stack([e * 0.62, e * 0.62, e * 0.62, e * 1.15]))
    V = np.vstack(V); G = []
    for f in F:                                              # each face looks out of its own needle
        G.append(f)
    return V, G, np.vstack(C)


def wound(V, F):
    """Needles of four corners, each wound outward."""
    out = []
    for i in range(0, len(F)):
        out.append(F[i])
    return out


def leaf(k, name, c, d, face, L, colour, bone, curl=0.2):
    """A leaf with notched lobes: two halves folded a little along its rib, the rib drawn, a stalk."""
    d = unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); c = np.array(c, float); H = [(0, 0), (0.1, 0.22), (0.22, 0.14), (0.36, 0.38), (0.45, 0.2), (0.62, 0.34), (0.68, 0.15), (0.82, 0.18), (1.0, 0.0)]; S = []
    P = lambda u, v: c + d * L * (u - 0.4) + x * L * v + n * L * (0.16 * abs(v) + curl * (u - 0.4) ** 2)
    for s in (1, -1):
        V, F = [], []
        for (u, v) in H:
            V += [P(u, 0) + n * L * 0.012, P(u, v * s) + n * L * 0.012, P(u, 0) - n * L * 0.012, P(u, v * s) - n * L * 0.012]
        for i in range(len(H) - 1):
            a, b = 4 * i, 4 * i + 4; F += [[a, a + 1, b + 1, b], [a + 2, b + 2, b + 3, a + 3], [a + 1, a + 3, b + 3, b + 1], [a, b, b + 2, a + 2]]
        S.append(outward((np.array(V), F)))
    V, F = m.join(S); t = (V - c) @ d / L + 0.4; q = np.abs((V - c) @ x) / L; C = mix(np.tile(srgb(colour), (len(V), 1)), LEAFD, 0.55 * smoothstep(0.1, 0.0, q)); tint(k, name, (V, F), mix(C, LEAFL, 0.4 * smoothstep(0.1, 0.3, q)), bone, surface="leaf")
    R = [P(u, 0) + n * L * 0.02 for u in (-0.22, 0.0, 0.3, 0.6, 0.92)]; k.add(name + "rib", outward(tube(R, [L * 0.018, L * 0.022, L * 0.018, L * 0.012, L * 0.004], seg=5, per=2)), LEAFD, bone, fuse=False)


def acorn(k, name, c, d, r, cap):
    """An acorn, or its cup with the nut's end showing, along d."""
    d = unit(*d); c = np.array(c, float); V, F = outward(m.lathe(c, d, [(0, -0.95 * r), (0.6 * r, -0.75 * r), (0.92 * r, -0.2 * r), (0.85 * r, 0.45 * r), (0.45 * r, 1.0 * r), (0.12 * r, 1.22 * r), (0, 1.35 * r)], seg=14)); h = (V - c) @ d / r
    tint(k, name, (V, F), mix(np.tile(srgb(ACORN), (len(V), 1)), ACORNL, 0.8 * smoothstep(0.2, 1.1, h)), "body", surface="shell")
    if cap:
        V, F = outward(m.lathe(c, d, [(0, -1.22 * r), (0.7 * r, -1.0 * r), (1.12 * r, -0.4 * r), (1.12 * r, -0.05 * r), (0.95 * r, 0.02 * r), (0, 0.0)], seg=14)); a = np.arctan2((V - c) @ unit(*np.cross(d, (0.3, 0.1, 1))), (V - c) @ np.cross(d, unit(*np.cross(d, (0.3, 0.1, 1))))); h = (V - c) @ d / r
        tint(k, name + "cap", (V, F), mix(np.tile(srgb(CAP), (len(V), 1)), "#8F6A4C", 0.6 * (np.sin(a * 7 + h * 6) > 0.2)), "body", surface="shell")


def veverar(src, out):
    k = Kit(src, coat="fur"); b = vl.Squirrel(k, Old); T, F, S = b.T, b.F, b.S; g = F.g; rs = np.random.RandomState(12)
    b.body(); b.head()
    F.add("cheek", ell((0.56, -0.38, -0.42), (0.54, 0.6, 0.42), rot=(0, 16, 0)), BELLY, both=True); F.add("snout", ell((0, -0.82, -0.24), (0.42, 0.42, 0.3)), BELLY); F.add("lip", ell((0.18, -1.08, -0.34), (0.22, 0.18, 0.15)), BELLY, both=True); F.add("bridge", ell((0, -0.86, 0.02), (0.26, 0.34, 0.22)), COAT); F.add("chin", ell((0, -0.86, -0.58), (0.28, 0.28, 0.14)), BELLY)
    # the arms, hanging before the belly, the hands half curled
    A_ = dict(R=((0.082, -0.075, 0.475), (0.146, -0.082, 0.39), (0.13, -0.175, 0.335), (0.098, -0.224, 0.312)), L=((0.086, -0.085, 0.47), (0.14, -0.1, 0.38), (0.142, -0.172, 0.325), (0.128, -0.21, 0.302)))
    for s, B in ((1, "R"), (-1, "L")):
        L = A_[B]; share = lambda P, B=B: {f"arm{B}": np.full(len(P), 0.55), "body": np.full(len(P), 0.45)}
        k.add(f"arm{B}", loft([(T(x * s, y, z), r, r * 1.05, r * 1.1) for (x, y, z), r in zip(L, (0.054, 0.05, 0.038, 0.026))], T.way(0, 1, 0), side=tuple(T.way(1, 0, 0)), seg=18), COAT, f"arm{B}")
        q = T(L[3][0] * s - 0.006 * s, L[3][1] - 0.014, L[3][2] - 0.012); V, Q = ell(q, (0.026, 0.024, 0.025), sub=3); tint(k, f"palm{B}", (V, Q), np.tile(srgb(vl.PAW), (len(V), 1)), f"arm{B}")
        for i, x in enumerate((-0.021, -0.007, 0.007, 0.021)):
            o = q + T.way(1, 0, 0) * x; f = [o + (0, 0, 0.002), o + T.way(0.3 * x / 0.02, -1, -0.7) * 0.028, o + T.way(0.35 * x / 0.02, -0.72, -1.2) * 0.046, o + T.way(0.3 * x / 0.02, -0.25, -1.4) * 0.057]
            k.add(f"finger{B}{i}", outward(tube(f, [0.0115, 0.0105, 0.01, 0.0085], seg=10, per=4)), vl.PAW, f"arm{B}", fuse=False); e = f[-1]; k.add(f"claw{B}{i}", outward(tube([e + (0, 0, 0.003), e + T.way(0, 0.1, -1) * 0.012, e + T.way(0, 0.55, -1) * 0.022], [0.0068, 0.0048, 0.0006], seg=8, per=3)), vl.PAWD, f"arm{B}", fuse=False, surface="shell")
    # the hollow in its breast: a well cut in, its rim, and the acorns heaped in it
    HC = np.array((-0.012, -0.155, 0.405)); ow = lambda x, y, z: T(*(HC + np.array((x, y, z))))
    k.add("hollow", T.put(ell(HC + (0, -0.005, 0), (0.056, 0.062, 0.088))), HOLLOW, "body", carve=True)
    k.add("well", T.put(ell(HC + (0, 0.062, 0), (0.066, 0.05, 0.096))), HOLLOW, "body", fuse=False)
    b.ear("R"); b.ear("L")
    fur = Fur(k, Old.VOXEL, 4, 3)
    ring = []
    for a in np.linspace(0, 2 * math.pi, 25)[:-1]:
        p, w = 0.055 * math.sin(a), 0.094 * math.cos(a) * (1.06 if math.cos(a) > 0 else 1.0); h = fur.tree.ray_cast(Vector(ow(p * 1.06, -0.3, w * 1.04)), Vector(T.way(0, 1, 0))); ring.append(np.array(h[0]) + T.way(0, 1, 0) * 0.001)
    ring = np.array(ring); ring = 0.5 * ring + 0.25 * (np.roll(ring, 1, 0) + np.roll(ring, -1, 0)); k.add("rim", outward(tube(list(ring) + [ring[0]], [0.0095] * 25, seg=9, per=2)), RIM, "body", fuse=False, surface="skin")
    for i, (x, z, y, r, d, cap) in enumerate(((-0.03, -0.055, -0.012, 0.0185, (-0.5, -1, 0.4), 0), (0.002, -0.066, -0.014, 0.019, (0.4, -1, -0.3), 1), (0.031, -0.05, -0.01, 0.018, (0.6, -1, 0.3), 0), (-0.018, -0.027, -0.018, 0.0195, (-0.2, -1, -0.5), 1), (0.018, -0.024, -0.02, 0.0195, (0.3, -1, 0.5), 0), (-0.036, -0.004, -0.004, 0.018, (-0.7, -0.8, 0.2), 0), (0.0, 0.008, -0.008, 0.0195, (0.0, -1, 0.7), 0), (0.034, 0.004, -0.006, 0.0185, (0.6, -0.9, -0.2), 1), (-0.018, 0.034, 0.006, 0.018, (-0.4, -0.8, 0.7), 1), (0.018, 0.033, 0.008, 0.0175, (0.4, -0.8, 0.6), 0))):
        acorn(k, f"acorn{i}", ow(x * 0.9, y + 0.012 + 0.3 * max(z, -0.02), z * 1.12 + 0.012), T.way(*d) if not cap else -T.way(*d), r * 1.08, cap)

    # ==== the tail ====
    U = 0.0012; pl = lambda px, py, d=0.155: sail((px - 470) * U, (930 - py) * U, d)
    CORE = [pl(545, 815, 0.115), pl(640, 790, 0.13), pl(712, 715), pl(705, 600), pl(660, 490), pl(650, 390), pl(700, 310), pl(790, 285), pl(860, 325), pl(895, 400)]; RAD = [0.04, 0.075, 0.1, 0.1, 0.095, 0.092, 0.085, 0.078, 0.068, 0.045]
    shp, tree, on, P, D, A, R = vl.plume(k, "tail", CORE, RAD, 0.6, "tail", lambda t, c: mix(np.tile(srgb(FIRD), (len(t), 1)), "#1E2C22", 0.6 * smoothstep(0.2, 0.9, np.abs(c))), nu=60, nv=24)
    # its curl, russet, wound in on itself
    CUR = [pl(880, 350), pl(885, 440, 0.15), pl(862, 520, 0.142), pl(808, 545, 0.13), pl(765, 500, 0.118), pl(772, 440, 0.108), pl(818, 420, 0.1), pl(842, 460, 0.096), pl(815, 482, 0.094)]
    vl.plume(k, "tailcurl", CUR, [0.052, 0.068, 0.07, 0.064, 0.055, 0.044, 0.032, 0.02, 0.007], 0.66, "tail", lambda t, c: mix(mix(np.tile(srgb(RUSSET), (len(t), 1)), "#A5472E", 0.5 * smoothstep(0.0, 0.8, c)), SPIRAL, 0.8 * smoothstep(0.35, 1.0, -c) * smoothstep(0.2, 0.4, t)), nu=54, nv=20)
    k.add("curlheart", ell(pl(818, 478, 0.13), (0.062, 0.03, 0.062)), SPIRAL, "tail", fuse=False)
    k.add("tailfill", ell(pl(778, 402, 0.165), (0.07, 0.03, 0.06)), FIRD, "tail", fuse=False)
    # the russet flame at its foot, standing before the boughs on both faces
    for f in (1, -1):
        dd = (lambda px: np.interp(px, [600, 720], [0.055, 0.075])) if f > 0 else (lambda px: np.interp(px, [600, 720], [0.215, 0.235]))
        FL = [pl(592, 805, dd(592) + 0.02 * f), pl(640, 745, dd(640)), pl(672, 670, dd(672)), pl(655, 590, dd(655)), pl(624, 492, dd(624) + 0.012 * f)]
        s2, t2, o2, P2, D2, A2, R2 = vl.plume(k, f"tailflame{f}", FL, [0.035, 0.066, 0.074, 0.052, 0.003], 0.34, "tail", lambda t, c: mix(np.tile(srgb(RUSSET), (len(t), 1)), RUSSETD, 0.7 * smoothstep(0.4, 0.95, np.abs(c))), nu=36, nv=20)
        for j, (t, s, L, w) in enumerate(((0.12, 1, 0.09, 0.024), (0.24, 1, 0.1, 0.026), (0.36, 1, 0.1, 0.026), (0.5, 1, 0.09, 0.024), (0.64, 1, 0.075, 0.02), (0.3, -1, 0.08, 0.022), (0.45, -1, 0.08, 0.022), (0.6, -1, 0.07, 0.02))):
            vl.point(k, f"tailpoint{f}{j}", P2, D2, A2, R2, t, -s, L * 0.95, w * 0.85, (RUSSET, RUSSETD)[j % 2], out=0.2)
        for j, (px, py, r, tr, st, hd, tl, tw) in enumerate(((676, 700, 0.05, 1.5, 0.6, 1, 0.09, (-0.5, 0, -1)), (640, 578, 0.04, 1.45, 2.2, -1, 0.09, (0.5, 0, -1)))):
            vl.spiral(k, f"spiral{f}{j}", t2, pl(px, py), r, tr, 0.0145, SPIRAL, "tail", side=f, start=st, hand=hd, tail=tl, tailway=tw)
    # the boughs: along both edges, their ends standing out, and over both faces, along the flow
    V, Q, C = [], [], []; at = 0
    def add(pts, L, count, off, flat=1.0):
        nonlocal at
        v, q, c = bough(rs, pts, L * 1.06, 0.0042, int(count * 0.62), off=off, flat=flat); V.append(v); Q.extend([[i + at for i in f] for f in q]); C.append(c); at += len(v)
    n = len(P) - 1
    def along(t, a, side, h):                                # a place over the core: a across (-1 to 1), h off its face
        j = min(max(t, 0), 1) * n; i = int(min(j, n - 1)); f = j - i; p, x, r = (Y[i] * (1 - f) + Y[i + 1] * f for Y in (P, A, R)); return p + x * r * a - B_ * side * (r * 0.6 * math.sqrt(max(1 - min(abs(a), 1) ** 2, 0)) + h)
    for s, ts in ((1, np.arange(0.08, 0.97, 0.062)), (-1, np.arange(0.05, 0.6, 0.062))):
        for i, t in enumerate(ts):
            side = 1 if i % 2 else -1; j = int(t * n); e = 0.44 if s > 0 else 0.36
            p0 = along(t, 0.45 * s, side, 0.0); p1 = along(t + 0.05, 0.95 * s, side, 0.0); p2 = p1 + A[j] * s * R[j] * e + D[min(j + 3, n)] * 0.075; p3 = p2 + A[j] * s * R[j] * 0.32 + D[min(j + 4, n)] * 0.07
            add([p0, p1, p2, p3], 0.058, 18, -B_ * side)
    for side in (1, -1):
        for i, (t, a, l) in enumerate(((0.26, -0.1, 0.16), (0.36, 0.75, 0.16), (0.44, -0.75, 0.16), (0.58, 0.8, 0.16), (0.6, -0.65, 0.14), (0.74, 0.75, 0.15), (0.78, -0.2, 0.13), (0.18, 0.05, 0.15), (0.14, 0.7, 0.16), (0.04, 0.0, 0.14),(0.3, 0.5, 0.17), (0.34, -0.5, 0.17), (0.42, 0.05, 0.17), (0.5, 0.6, 0.17), (0.52, -0.5, 0.17), (0.6, 0.1, 0.17), (0.66, 0.65, 0.16), (0.68, -0.35, 0.15), (0.76, 0.3, 0.15), (0.84, 0.6, 0.13), (0.86, 0.0, 0.12), (0.12, -0.5, 0.15), (0.2, -0.65, 0.16), (0.1, 0.3, 0.14))):
            add([along(t + l * u, a * (1 - 0.1 * u), side, 0.005) for u in (0, 0.35, 0.7, 1.05)], 0.058, 16, -B_ * side, 0.1)
        for y0, y1 in ((0, 0), (-26, 6)):                    # and over the fill inside the curl
            d = lambda u: 0.165 - side * (0.03 + 0.012 * u); add([pl(728 + 8 * u * 12, 446 + y0 - 20 * u * 2.2 + y1 * u, d(u)) for u in (0, 0.35, 0.7, 1.05)], 0.05, 12, -B_ * side)
        add([along(u * 0.14, 0.35 * side, side, 0.006 + 0.02 * u) for u in (0, 0.35, 0.7, 1.05)], 0.055, 13, -B_ * side)
    needles = (np.vstack(V), Q); k_ = np.vstack(C); tint(k, "tailfir", rewind(needles), k_, "tail", surface="leaf")
    # golden leaves among them
    for i, (px, py, L, dx, dz, side) in enumerate(((548, 398, 0.1, -0.5, 0.9, 1), (612, 330, 0.115, 0.05, 1, 1), (616, 262, 0.068, 0.15, 1, 1), (722, 398, 0.13, 0.75, 0.6, 1), (662, 425, 0.078, 0.2, 1, 1), (714, 294, 0.072, 0.9, 0.35, 1), (800, 268, 0.12, 0.9, 0.42, 1), (846, 236, 0.075, 1, 0.12, 1), (806, 326, 0.072, 1, -0.2, 1), (884, 408, 0.1, 0.55, -0.85, 1), (946, 430, 0.085, 0.55, -0.85, 1), (828, 655, 0.085, 0.85, 0.5, 1), (778, 716, 0.082, 0.9, 0.45, 1), (780, 594, 0.055, 0.1, 1, 1), (728, 856, 0.09, 0.95, 0.1, 1),
                                                   (612, 330, 0.115, 0.1, 1, -1), (722, 398, 0.13, 0.7, 0.6, -1), (800, 268, 0.12, 0.9, 0.42, -1), (884, 408, 0.1, 0.55, -0.85, -1), (778, 690, 0.095, 0.9, 0.45, -1), (640, 470, 0.09, -0.4, 1, -1))):
        c = pl(px, py); q, nr, _, _ = tree.find_nearest(Vector(c - B_ * side * 0.3)); e = abs((np.array(q) - c) @ B_); c = c - B_ * side * (min(max(e, 0.012), 0.06) + 0.036)
        leaf(k, f"tailleaf{i}", c, R_ * dx + np.array((0, 0, dz)), -B_ * side + R_ * rs.uniform(-0.3, 0.3) + np.array((0, 0, rs.uniform(0, 0.3))), L, (LEAF, LEAFL, LEAF)[i % 3], "tail")

    # fur: cheeks, shoulders, elbows, the breast round the hollow
    for s in (1, -1):
        fur.tier(f"cheekf{s}", [F.at((0.9 * s, 0.1, 0.0)), F.at((0.92 * s, 0.14, -0.35)), F.at((0.72 * s, 0.1, -0.72))], F.way((0.35 * s, 0.6, -0.7)), 5, 0.32 * g, 0.08 * g, COAT, "head", lift=0.002, flick=0.24, wild=0.4, thick=0.0035)
        for j, (z, a) in enumerate(((0.075, 0.9), (0.045, 1.2), (0.01, 1.5), (-0.03, 1.8), (-0.065, 2.2), (-0.09, 2.7))):                       # the fur that parts round the hollow
            h = fur.tree.ray_cast(Vector(ow(0.066 * math.sin(a) * s, -0.3, z)), Vector(T.way(0, 1, 0))); p = np.array(h[0]); fur.lay(f"breast{s}{j}", p, T.way(0.75 * s * math.sin(a), 0, -0.9), 0.05, 0.0125, (BELLY, "#E8CF9E")[j % 2], "body", flick=0.06, free=0.4, f=0.3, lift=0.05)
    for i, (x, d) in enumerate(((-0.1, (-0.4, 0.1, 1)), (0.06, (-0.1, 0.15, 1)), (0.2, (0.3, 0.2, 1)))):
        fur.lay(f"crown{i}", F.at((x, -0.25, 1.0)), F.way(d), 0.3 * g, 0.08 * g, COAT if i != 1 else COATD, "head", flick=0.0, free=0.75)
    k.add("nose", outward(loft([(F.at((0, -1.22, -0.08)), 0.19 * g, 0.08 * g, 0.08 * g), (F.at((0, -1.27, -0.16)), 0.14 * g, 0.08 * g, 0.08 * g), (F.at((0, -1.25, -0.25)), 0.03 * g, 0.03 * g, 0.03 * g)], F.way((0, 1, 0)), side=tuple(F.way((1, 0, 0))), seg=16)), "#8A564A", "head", fuse=False)
    for s in (1, -1):
        for nm, L, r, c in (("mouth", ((0.0, -0.27), (0.04, -0.42), (0.2, -0.5), (0.42, -0.42), (0.52, -0.3)), 0.026, vl.LINE), ("chinline", ((0.0, -0.62), (0.12, -0.61), (0.2, -0.55)), 0.02, BELLYD), ("brow", ((0.32, 0.63), (0.48, 0.73), (0.68, 0.69)), 0.042, "#7A2A1A")):
            P3 = [np.array(h[0]) + np.array(h[1]) * 0.003 * g for h in (fur.tree.ray_cast(Vector(F.at((x * s, -2.2, z))), Vector(F.way((0, 1, 0)))) for x, z in spline([(p, q, 0) for p, q in L], n=11)[:, :2]) if h[0] is not None]
            k.add(f"{nm}{s}", tube(P3, np.sin(np.linspace(0.3, math.pi - 0.3, len(P3))) ** 0.6 * r * g, seg=6, per=1), c, "head", fuse=False)

    def skin(P_, C):
        q, t = F.back(P_), T.back(P_); A2_ = np.array(C); hd = smoothstep(1.62, 1.55, np.linalg.norm(q - (0, 0, -0.05), axis=1)) * (t[:, 2] > 0.485); x = np.abs(q[:, 0]); keep = np.abs(A2_ - srgb(HOLLOW)).max(1) < 0.03
        B2 = A2_.copy()
        for s in (1, -1):
            B2 = mix(B2, BELLY, hd * inside(np.linalg.norm((q - (0.54 * s, -0.78, 0.2)) / (0.34, 0.62, 0.42), axis=1) - 1, 0.07) * (q[:, 1] < -0.2))
        B2 = mix(B2, BELLY, hd * smoothstep(-0.32, -0.42, q[:, 2] + 0.12 * x) * smoothstep(0.1, -0.05, q[:, 1])); B2 = mix(B2, BELLYD, hd * 0.5 * smoothstep(-0.7, -0.9, q[:, 2]) * smoothstep(0.1, -0.05, q[:, 1]))
        body = 1 - hd; cy = np.interp(t[:, 2], [z for z, *_ in S.TORSO], [y for _, y, *_ in S.TORSO]); wide = np.interp(t[:, 2], [0.1, 0.2, 0.32, 0.42, 0.5], [0.075, 0.1, 0.088, 0.078, 0.066]); front = smoothstep(0.006, -0.006, np.abs(t[:, 0]) - wide + 0.006 * np.sin(t[:, 2] * 140)) * smoothstep(-0.05, -0.075, t[:, 1] - cy)
        B2 = mix(B2, BELLY, body * front); B2 = mix(B2, BELLYD, body * front * 0.5 * smoothstep(0.14, 0.09, t[:, 2])); foot = t[:, 2] < 0.05
        B2 = mix(B2, COATD, body * (1 - front) * ~foot * 0.45 * smoothstep(0.13, 0.06, t[:, 2])); return np.where(keep[:, None], A2_, B2)
    vl.build(k, skin, voxel=Old.VOXEL, smooth=4, band=0.0088, wband=0.05)
    W_, K_ = srgb("#FFFFFF"), srgb(vl.INK)
    def look(u, v):
        c = np.tile(srgb("#FBF5E8"), (len(u), 1)); e = np.hypot((u + 0.02) / 0.86, (v + 0.02) / 0.95); c[e < 1] = K_; i = e < 0.84; c[i] = mix(np.tile(srgb(vl.IRISD), (len(u), 1)), vl.IRIS, smoothstep(0.35, -0.7, v))[i]; c[np.hypot(u + 0.02, v) < 0.45] = K_
        c[np.hypot((u + 0.24) / 0.26, (v - 0.34) / 0.26) < 1] = W_; c[np.hypot(u, v) > 0.985] = K_; c[v > 0.72 - 0.3 * u * u + 0.12 * u] = K_; return c
    b.eyes((0.55, -0.8, 0.2), (0.6, -0.8, 0.02), (0.2, 0.235), look)
    k.export(out)


def rewind(shape):
    """Each needle's faces turned out of it: the four corners of one are its own hull."""
    V, F = np.asarray(shape[0], float), shape[1]; out = []
    i = 0
    while i < len(F):
        f = F[i]
        if len(f) == 3 and i + 3 < len(F) and len(F[i + 3]) == 3 and len(set(F[i]) | set(F[i + 1]) | set(F[i + 2]) | set(F[i + 3])) == 4 and max(f) - min(f) == 3:
            q = sorted(set(F[i]) | set(F[i + 1])); c = V[q].mean(0)
            for g in F[i:i + 4]:
                n = np.cross(V[g[1]] - V[g[0]], V[g[2]] - V[g[0]]); out.append(list(g) if n @ (V[g].mean(0) - c) > 0 else list(g)[::-1])
            i += 4
        else:
            out.append(list(f)); i += 1
    return V, out


if __name__ == "__main__":
    veverar(*args())
