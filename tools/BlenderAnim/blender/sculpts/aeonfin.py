# Aeonfin (No. 2369 of our own, grown from Relicanth) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aeonfin.py -- <the export's Aeonfin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2369-Aeonfin.jpg) and its three views: Relicanth come up onto the land:
# the bony plate that was its head is a boulder of a face now, split into slabs, with a frown of rock over a heavy-lidded
# eye and a red mouth hung open; slabs of the same stone shingled down its back; its lobed fins grown into four thick
# limbs that end in webbed, splayed hands; brown scales in broken bands over slate skin; and on each flank, where
# Relicanth's red mark was, an ammonite's coil, the mark of its age. Its torn fins stand on its back, over its tail and
# round the tail's lobe as the old fish's did.
# The joints: body (0, 0, 0.305), tail (0, 0.22, 0.305), fins (+-0.084, -0.066, 0.242), hind fins (+-0.073, 0.132, 0.221): the
# limbs hang on the fins. Places are in the sheet's side view, in its pixels (PX: 1.3 mm each).
# Importable: loft (a solid through elliptical sections), stone (a bevelled slab of rock let down on any surface, shaded
# flat), Round (places round a body's long axis for stone and cutout), fan (a torn webbed fin or hand over its rays).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, volume, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady, lay_eyes, cutout = sibling("tripluma").steady, sibling("pincerex").lay_eyes, sibling("totemsight").cutout

STONE, STONE2, CRACK, BROWN, BROWN2, SLATE, SLATE2 = "#6C675B", "#7A7467", "#453F36", "#6F604F", "#80705D", "#394A4E", "#2A383F"
FIN, FIN2, FIN3, HAND, COIL, COIL2 = "#4E4B41", "#6A675A", "#838073", "#746A5B", "#C3AE86", "#8F7B5C"
RED, RED2, MAW, TOOTH, INK, EYE_ = "#A83A28", "#C8543A", "#6B211A", "#BDB6A0", "#1E1A17", "#F2EBCF"


def Y(x):
    return (x - 676) * 0.0013


def Zz(y):
    return (600 - y) * 0.0013


# ==== pieces ===================================================================================================================
def loft(rows, seg=24, per=4, n=2.3):
    """A solid through sections across y: (y, middle height, half width, half height) each, the ends rounded shut."""
    M = np.array(rows, float); k = len(M); t = np.linspace(0, k - 1, (k - 1) * per + 1); ext = np.vstack([2 * M[0] - M[1], M, 2 * M[-1] - M[-2]]); R = []
    for q in t:
        i = min(int(q), k - 2); f = q - i; p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        R.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    R = np.array(R); s0, s1 = np.sign(R[1, 0] - R[0, 0]), np.sign(R[-1, 0] - R[-2, 0]); A, B = R[0], R[-1]
    cap = lambda r, s, g: np.array([r[0] + s * min(r[2], r[3]) * 0.6 * math.sin(math.radians(g)), r[1], r[2] * math.cos(math.radians(g)), r[3] * math.cos(math.radians(g))])
    R = [cap(A, -s0, 72), cap(A, -s0, 40)] + list(R) + [cap(B, s1, 40), cap(B, s1, 72)]
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(th), np.sin(th); e = (np.abs(c) ** n + np.abs(s) ** n) ** (1 / n)
    V = np.vstack([np.stack([c / e * r[2], np.full(seg, r[0]), r[1] + s / e * r[3]], 1) for r in R]); m = len(R)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    return outward((V, F + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]))


class Round:
    """Places round a body's long axis, found on its skin by a ray: u metres round from the ridge of the back (at a radius
    of 0.13) toward +X, v along it, +Y back; axis gives the height of the middle at each v."""

    def __init__(self, tree, axis=lambda y: 0.3, r=0.13, pitch=0.0):
        self.tree, self.axis, self.r, self.pitch = tree, axis, r, pitch

    def __call__(self, u, v, l):
        P = []
        for a, y, h in zip(np.ravel(u), np.ravel(v), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l)):
            q = a / self.r; d = np.array([math.sin(q), 0, math.cos(q)]); d = unit(*(d + np.array([0, self.pitch, 0])))
            o = np.array([0, y, self.axis(y)]); hit = self.tree.ray_cast(Vector(o + d * 0.45), Vector(-d))
            P.append((np.array(hit[0]) if hit[0] is not None else o) + d * h)
        return np.array(P)


def rough(c, w, h, k, n=7, turn=0.0):
    """The outline of a broken slab about c, w by h, no two alike (k its number)."""
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.24 * math.sin(k * 2.3 + i * 4.1)) / n + turn; r = 1 + 0.11 * math.sin(k * 1.7 + i * 2.9)
        x, y = math.cos(a), math.sin(a); e = (abs(x) ** 3.2 + abs(y) ** 3.2) ** (1 / 3.2)
        out.append((c[0] + w / 2 * r * x / e, c[1] + h / 2 * r * y / e))
    return out


def stone(b, name, at, O, lift, colour, bone, mirror=False, tip=0.0, sunk=0.012, step=0.024, tone=1.0, bevel=0.16):
    """A slab of rock on a surface: at(u, v, lift) the surface, O its outline; its rim rises to lift with a bevel, tip is how
    much higher its far end (+v) stands, as a shingle's. Each face is shaded flat and none quite the tone of the next."""
    p = [np.array(q, float) for q in O]; rim = []
    for a, c in zip(p, p[1:] + p[:1]):
        m = max(int(math.ceil(np.linalg.norm(c - a) / step)), 1); rim += [a + (c - a) * i / m for i in range(m)]
    R = np.array(rim); c = R.mean(0); n = len(R); span = max(np.ptp(R[:, 1]), 1e-6)
    size = np.linalg.norm(R - c, axis=1).mean(); g = max(1 - bevel * 0.03 / max(size, 0.01) - 0.06, 0.6)
    rows = [(1.0, -sunk), (1.0, lift * 0.45), (g, lift), (g * 0.55, lift * 1.04)]
    L = []
    for s, h in rows:
        q = c + (R - c) * s; L.append(at(q[:, 0], q[:, 1], h + (tip * (q[:, 1] - R[:, 1].min()) / span if h > 0 else 0)))
    mid = at([c[0]], [c[1]], lift * 1.05 + tip * 0.5)[0]
    V, F, C = [], [], []; base = srgb(colour) * tone; k0 = sum(map(ord, name))
    def face(q, w):
        F.append(list(range(len(V), len(V) + len(q)))); V.extend(q); C.extend([base * w] * len(q))
    for r in range(3):
        for i in range(n):
            j = (i + 1) % n; w = (0.72, 1.12, 1.0)[r] + 0.05 * math.sin(k0 + i * 1.3 + r) * (r > 0)
            face([L[r][i], L[r][j], L[r + 1][j], L[r + 1][i]], w)
    for i in range(n):
        face([L[3][i], L[3][(i + 1) % n], mid], 1.0)
    face(list(L[0][::-1]), 0.7)
    V = np.array(V); F2 = F
    if volume(V, F2) < 0:
        F2 = [f[::-1] for f in F2]
    b.add(name, (V, F2), None, bone, tint=np.clip(np.array(C), 0, 1), fuse=False, mirror=mirror, surface="shell")


def fan(b, name, bone, rays, normal, tones=(FIN, FIN2, FIN3), thick=0.012, rib=0.0075, bite=0.26, deep=5, mirror=False, ribs=FIN2):
    """A webbed fin, or a hand: the skin between rays (a root, a bend, a tip each), torn back between their tips."""
    R = [spline(r, n=deep) for r in rays]; m = len(R); n = 5; U = np.linspace(0, m - 1, (m - 1) * n + 1); G = []
    for u in U:
        i = min(int(u), m - 2); f = u - i; cut = 1 - bite * math.sin(math.pi * f) ** 0.75 * (0.8 + 0.35 * math.sin(i * 2.6 + len(name)))
        q = (R[i] + (R[i + 1] - R[i]) * f); t = np.linspace(0, cut * 0.97, deep) * (deep - 1); G.append(np.stack([np.interp(t, np.arange(deep), q[:, a]) for a in range(3)], 1))
    G = np.array(G); v = np.linspace(0, 1, deep); h = (thick / 2 * (1 - 0.6 * v))[None, :, None] * np.asarray(normal, float)[None, None]
    V = np.vstack([(G + h).reshape(-1, 3), (G - h).reshape(-1, 3)]); M = len(U); s = M * deep; g = lambda i, j: i * deep + j; F = []
    for i in range(M - 1):
        for j in range(deep - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [s + g(i, j), s + g(i, j + 1), s + g(i + 1, j + 1), s + g(i + 1, j)]]
        for j in (0, deep - 1):
            q = [g(i, j), s + g(i, j), s + g(i + 1, j), g(i + 1, j)]; F.append(q if j == 0 else q[::-1])
    for i in (0, M - 1):
        for j in range(deep - 1):
            q = [g(i, j), g(i, j + 1), s + g(i, j + 1), s + g(i, j)]; F.append(q if i == 0 else q[::-1])
    b.add(name, outward((V, F)), None, bone, tint=ramp(np.tile(np.tile(v, M), 2), [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]), fuse=False, mirror=mirror, surface="skin")
    for i, r in enumerate(R):
        b.add(f"{name}ray{i}", outward(tube(r, np.interp(np.linspace(0, 1, deep), [0, 0.6, 1], [rib, rib * 0.85, rib * 0.18]), seg=6, per=2)), ribs, bone, fuse=False, mirror=mirror, surface="skin")


# ==== the body =================================================================================================================
BODY = [(560, 371, 100, 106), (640, 371, 100, 113), (700, 378, 94, 108), (760, 376, 79, 90), (805, 368, 62, 70), (850, 366, 49, 56), (900, 366, 40, 49), (945, 365, 24, 32), (962, 365, 12, 16)]
AXIS = lambda y: float(np.interp(y, [Y(560), Y(700), Y(805), Y(962)], [Zz(372), Zz(376), Zz(368), Zz(365)]))


def add_body(b):
    k = 0.0013
    b.add("trunk", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in BODY[:6]]), SLATE, "body")
    b.add("stalk", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in BODY[4:]]), SLATE, "tail")


def add_limbs(b):
    for tag, bone, mass, P, R in (("arm", "fin{s}", ((0.088, -0.062, 0.232), (0.052, 0.066, 0.07)), [(0.086, -0.06, 0.225), (0.136, -0.046, 0.163), (0.158, -0.076, 0.095), (0.166, -0.1, 0.05)], [0.057, 0.049, 0.038, 0.034]),
                                  ("leg", "hindFin{s}", ((0.078, 0.128, 0.222), (0.05, 0.062, 0.068)), [(0.078, 0.13, 0.215), (0.124, 0.152, 0.158), (0.142, 0.13, 0.095), (0.15, 0.106, 0.05)], [0.053, 0.046, 0.036, 0.032])):
        b.add(tag + "mass", ell(*mass), SLATE, bone, mirror=True)
        b.add(tag, tube(P, R, seg=18), SLATE, bone, mirror=True)
        foot = np.array(P[-1]) * (1, 1, 0); turn = 28 if tag == "arm" else 38
        rays = []
        for i, a in enumerate((-66, -34, 0, 34, 66)):                     # the splayed hand: five fingers and the web between
            q = math.radians(a + turn); d = np.array([math.sin(q), -math.cos(q), 0]); L = (0.084, 0.098, 0.106, 0.1, 0.082)[i] * (1 if tag == "arm" else 0.92)
            o = foot + d * 0.012 + (0, 0, 0.044)
            rays.append([o, foot + d * L * 0.55 + (0, 0, 0.025), foot + d * L + (0, 0, 0.002)])
        fan(b, tag + "hand", bone, rays, (0, 0, 1.0), tones=(HAND, FIN2, FIN3), thick=0.011, rib=0.0118, bite=0.2, mirror=True, ribs=HAND)
        b.add(tag + "palm", ell(foot + (0.004, -0.008, 0.038), (0.034, 0.036, 0.024)), HAND, bone, mirror=True)
    # brown below the elbow and in a broken patch over it; the skin's slate between
    def brown(P):
        x = np.abs(P[:, 0]); w = 0.012 * np.sin(38 * P[:, 1] + 3) + 0.01 * np.sin(61 * x + 21 * P[:, 1])
        return inside(P[:, 2] - 0.142 - w, 0.004) * inside(0.1 - x, 0.004)
    b.paint(brown, BROWN, on=["arm", "leg"])


def add_hide(b, tree):
    """The slabs of the back, the scales in broken bands, the bare flank with its coil."""
    at = Round(tree, AXIS); n = 0
    W = math.radians(1) * 0.13
    # the back: a ridge of slabs and two rows down each side, each shingled over the one behind it
    for r, (deg, w, y0, y1, count) in enumerate(((0, 0.062, -0.135, 0.105, 5), (31, 0.066, -0.11, 0.128, 5), (60, 0.058, -0.095, 0.118, 5))):
        for i in range(count):
            y = y0 + (y1 - y0) * i / (count - 1); L = 0.066 - 0.009 * abs(i - 1.6) * 0.6; g = np.interp(y, [-0.13, 0.05, 0.13], [1, 1, 0.8])
            for s in ((1,) if deg == 0 else (1, -1)):
                O = rough((0, 0), w * g * 1.1, L * 1.22, 3 * r + i + (0 if s > 0 else 7), n=6, turn=0.5); O = [(deg * W * s + u, y + v) for u, v in O]
                stone(b, f"slab{n}", at, O, 0.0145 - 0.0025 * r, STONE2 if (i + r) % 2 else STONE, "body", tip=-0.006, tone=1.0 - 0.05 * ((i * 2 + r) % 3)); n += 1
    # the flank's bare patch of brown hide, its edge broken, and the coil on it
    c = (92 * W, Y(712)); P = []
    for i in range(22):
        a = 2 * math.pi * i / 22; r = 1 + 0.09 * math.sin(i * 2.4) + 0.05 * math.sin(i * 5.1); P.append((c[0] + 0.094 * r * math.cos(a), c[1] + 0.098 * r * math.sin(a)))
    for s in (1, -1):
        b.add(f"flank{s}", cutout(at, [(u * s, v) for u, v in P], 0.0035, 0.012, 0.03), BROWN2, "body", fuse=False)
        coil(b, f"coil{s}", at, (c[0] * s * 0.97, c[1] + 0.002), 0.072, s)
    # the tail's scales, in bands that leave the slate between them
    for j, (x, count, w) in enumerate(((800, 7, 0.044), (832, 6, 0.044), (886, 5, 0.044), (916, 4, 0.042))):
        for i in range(count):
            for s in (1, -1):
                deg = 14 + 150 * (i + 0.5 * (j % 2)) / count
                if (i * 3 + j) % 7 == 5:
                    continue
                O = rough((deg * W * s, Y(x)), 0.13 * math.radians(150) / count * 0.98, w, j * 5 + i + 20, n=6, turn=0.4)
                stone(b, f"scale{n}", at, O, 0.0065, BROWN if (i + j) % 2 else BROWN2, "tail" if x > 805 else "body", step=0.04, tip=0.004, tone=0.96 + 0.06 * (i % 3)); n += 1
    # a few on the slate above the limbs and low on the flank, and the broad ones of the belly
    for i, (deg, y, w, h, c_) in enumerate(((122, -0.005, 0.04, 0.042, BROWN), (128, 0.04, 0.042, 0.046, BROWN2), (124, 0.085, 0.04, 0.042, BROWN), (82, 0.142, 0.05, 0.05, BROWN), (112, 0.138, 0.044, 0.046, BROWN2), (60, 0.15, 0.044, 0.048, BROWN2),
                                            (152, -0.06, 0.05, 0.058, STONE), (152, 0.0, 0.052, 0.058, STONE), (152, 0.058, 0.05, 0.056, STONE), (150, 0.112, 0.046, 0.05, STONE))):
        for s in (1, -1):
            stone(b, f"scale{n}", at, rough((deg * W * s, y), w, h, i + 40, n=6, turn=0.4), 0.0065, c_, "body", step=0.04, tip=0.003, tone=0.92 + 0.05 * (i % 3)); n += 1


def add_scales(b, tree):
    """Scales let down on the outer side of the limbs, brown on the slate and dark on the brown."""
    for tag, bone, P in (("arm", "fin{s}", [(0.086, -0.06, 0.225), (0.136, -0.046, 0.163), (0.158, -0.076, 0.095), (0.166, -0.1, 0.05)]), ("leg", "hindFin{s}", [(0.078, 0.13, 0.215), (0.124, 0.152, 0.158), (0.142, 0.13, 0.095), (0.15, 0.106, 0.05)])):
        L = spline(P, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); long = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()

        def at(u, v, l):
            Q = []
            for a, t, h in zip(np.ravel(u), np.ravel(v), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l)):
                i = int(np.clip(t / long * 59, 0, 59)); f = np.array([0.72, -0.7, 0.1]); f = unit(*(f - T[i] * (f @ T[i]))); s = np.cross(T[i], f); q = a / 0.045
                d = f * math.cos(q) + s * math.sin(q); hit = tree.ray_cast(Vector(L[i] + d * 0.09), Vector(-d)); Q.append((np.array(hit[0]) if hit[0] is not None else L[i] + d * 0.04) + d * h)
            return np.array(Q)
        for i, (u, v, w, h, c) in enumerate(((-0.02, 0.05, 0.036, 0.042, BROWN2), (0.022, 0.07, 0.034, 0.04, BROWN), (-0.012, 0.094, 0.036, 0.034, BROWN2), (0.03, 0.112, 0.03, 0.034, BROWN2), (-0.03, 0.128, 0.03, 0.034, BROWN2), (0.004, 0.138, 0.032, 0.034, "#8A7A66"), (-0.055, 0.075, 0.032, 0.038, BROWN), (0.062, 0.09, 0.034, 0.04, BROWN2), (0.075, 0.13, 0.03, 0.036, BROWN2))):
            stone(b, f"{tag}scale{i}", at, rough((u, v), w, h, i + 80, n=6, turn=0.4), 0.0055, c, bone, mirror=True, step=0.05, tip=0.002)


def coil(b, name, at, c, R, s):
    """An ammonite: a band that winds out from its heart, swelling, its outer edge ribbed, dark notches between the ribs."""
    T = np.linspace(0, 1, 84); turns = 2.35; a = 2 * math.pi * turns * T + 0.6; r = R * (0.1 + 0.9 * T ** 0.92); w = R * (0.045 + 0.085 * T) * np.minimum(1, (1 - T) / 0.03 + 0.25)
    rib = 1 + 0.16 * np.abs(np.sin(a * 5.5)) * T
    P = [(c[0] + s * (r_ + w_ * k_) * math.cos(q), c[1] + (r_ + w_ * k_) * math.sin(q)) for r_, w_, k_, q in zip(r, w, rib, a)]
    I = [(c[0] + s * (r_ - w_) * math.cos(q), c[1] + (r_ - w_) * math.sin(q)) for r_, w_, q in zip(r, w, a)]
    b.add(name, cutout(at, P + I[::-1], 0.0072, 0.008, 0.02), COIL, "body", fuse=False)
    for i in range(18):
        t = 0.34 + 0.63 * i / 17; q = 2 * math.pi * turns * t + 0.6; r_ = R * (0.1 + 0.9 * t ** 0.92); w_ = R * (0.045 + 0.085 * t); d = np.array([s * math.cos(q), math.sin(q)]); e = np.array([-d[1], d[0]])
        p = np.array(c); O = [p + d * (r_ + w_ * 1.05) + e * 0.0022, p + d * (r_ + w_ * 1.05) - e * 0.0022, p + d * (r_ - w_ * 0.1)]
        b.add(f"{name}rib{i}", cutout(at, [tuple(q_) for q_ in O], 0.0082, 0.005, 0.03), COIL2, "body", fuse=False)


# ==== the head =================================================================================================================
UPPER = [(612, 352, 98, 92), (565, 354, 107, 88), (515, 352, 104, 66), (478, 350, 90, 46), (448, 354, 68, 31), (430, 360, 46, 20)]
LOWER = [(600, 420, 92, 62), (560, 441, 98, 44), (515, 450, 92, 28), (475, 447, 78, 19), (443, 440, 56, 13)]


def add_head(b):
    k = 0.0013
    b.add("skull", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in UPPER], n=2.5), "#4E493F", "body")
    b.add("jaw", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in LOWER], n=2.5), STONE, "body")
    b.add("maw", ell((0, Y(520), Zz(414)), (0.108, 0.085, 0.036)), MAW, "body")
    b.add("tongue", ell((0, Y(490), Zz(424)), (0.07, 0.066, 0.012), rot=(4, 0, 0)), RED2, "body")

    def red(P):                                                             # the roof and the floor of the mouth
        y = (P[:, 1] / 0.0013) + 676; z = 600 - P[:, 2] / 0.0013
        w = np.interp(y, [430, 448, 478, 515, 565], [46, 68, 90, 104, 107]) * 0.0013
        return inside(np.abs(P[:, 0]) - w * 0.86, 0.003) * inside(z - np.interp(y, [430, 443, 478, 515, 560], [428, 430, 432, 426, 412]), 2) * inside(np.interp(y, [430, 478, 515], [379, 394, 408]) - z, 3) * inside(y - 540, 4)
    b.paint(red, RED)
    b.paint(lambda P: inside(P[:, 1] - Y(460), 0.004) * inside(Zz(398) - P[:, 2], 0.004), STONE, on=["skull"])


def add_face(b, tree):
    """The slabs its face is split into, the frown, the cheek's great plate, the teeth."""
    at = Round(tree, lambda y: Zz(372)); W = math.radians(1) * 0.13; n = 0
    top = [  # (degrees round from the ridge, sheet x, width, length, lift, tone)
        (0, 582, 0.082, 0.072, 0.014, 1.0), (0, 528, 0.09, 0.076, 0.0135, 1.04), (0, 474, 0.07, 0.066, 0.0125, 0.98), (0, 440, 0.052, 0.03, 0.012, 1.02)]
    side = [(39, 588, 0.066, 0.064, 0.0135, 0.95), (39, 540, 0.062, 0.062, 0.0125, 1.0), (36, 495, 0.056, 0.054, 0.012, 1.04), (40, 455, 0.05, 0.05, 0.0115, 0.97),
            (68, 566, 0.05, 0.05, 0.012, 1.0)]
    for d, x, w, L, h, t in top:
        stone(b, f"face{n}", at, rough((d * W, Y(x)), w, L, n + 3, n=7, turn=0.3), h, STONE2 if n % 2 else STONE, "body", tone=t); n += 1
    for d, x, w, L, h, t in side:
        for s in (1, -1):
            stone(b, f"face{n}", at, [(u * s, v) for u, v in rough((d * W, Y(x)), w, L, n // 2 + 9, n=7, turn=0.3)], h, STONE2 if (n // 2) % 2 else STONE, "body", tone=t); n += 1
    # the cheek and the great plate of the gill behind it, which overhangs the neck
    for s in (1, -1):
        stone(b, f"cheek{s}", at, [(u * s, v) for u, v in rough((94 * W, Y(548)), 0.084, 0.06, 31, n=8, turn=0.2)], 0.0135, STONE2, "body", tone=0.98)
        O = [(66, 580), (60, 606), (74, 634), (96, 641), (120, 634), (138, 612), (143, 580), (128, 568), (100, 577)]
        stone(b, f"gill{s}", at, [(d * W * s, Y(x)) for d, x in O], 0.021, STONE, "body", tone=1.0, tip=0.004, sunk=0.03)
        # the frown: two blocks that lean down to the nose over the eye
        for j, (O, h, t) in enumerate((([(57, 468), (52, 490), (55, 516), (69, 519), (77, 500), (77, 478), (68, 464)], 0.027, 1.08), ([(54, 517), (52, 538), (66, 545), (76, 533), (71, 518)], 0.022, 1.0), ([(58, 446), (55, 465), (68, 463), (77, 474), (81, 462), (72, 447)], 0.02, 1.02))):
            stone(b, f"brow{j}{s}", at, [(d * W * s, Y(x)) for d, x in O], h, STONE2, "body", tone=t)
        # the lip's edge under the eye and the corner of the mouth
        stone(b, f"corner{s}", at, [(d * W * s, Y(x)) for d, x in ((112, 516), (108, 545), (126, 552), (134, 530), (124, 514))], 0.011, STONE2, "body", tone=0.95)
    for i, (d, x, w, L) in enumerate(((150, 575, 0.06, 0.06), (152, 520, 0.056, 0.058), (141, 489, 0.03, 0.05))):
        for s in (1, -1):
            stone(b, f"chin{i}{s}", at, [(u * s, v) for u, v in rough((d * W, Y(x)), w, L, i + 60, n=7)], 0.009, STONE if i % 2 else STONE2, "body", tone=0.92)
    # the blunt upper lip, one broad slab across the front and one at each side of it
    lip = lambda u, v, l: np.array([(lambda h, o: (np.array(h[0]) if h[0] is not None else o) - np.array([0, q_, 0]))(tree.ray_cast(Vector((a, -0.8, c)), Vector((0, 1, 0))), np.array([a, Y(440), c])) for a, c, q_ in zip(np.ravel(u), np.ravel(v), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l))])
    stone(b, "lip0", lip, [(-0.036, Zz(379)), (-0.044, Zz(362)), (-0.03, Zz(346)), (0.026, Zz(344)), (0.042, Zz(360)), (0.038, Zz(380)), (0.004, Zz(374))], 0.011, STONE2, "body", tone=1.04)
    for s in (1, -1):
        stone(b, f"lipside{s}", at, [(d * W * s, Y(x)) for d, x in ((64, 440), (62, 452), (80, 462), (92, 478), (98, 472), (96, 452), (86, 440))], 0.011, STONE, "body", tone=1.02)
    for j, (x, z, w, h_) in enumerate(((0.024, 449, 0.05, 0.021), (-0.032, 450, 0.046, 0.02))):
        stone(b, f"jawslab{j}", lip, rough((x, Zz(z)), w, h_, j + 70, n=6, turn=0.3), 0.008, STONE2, "body", tone=1.0, sunk=0.008)
    # few teeth, blunt points of the stone itself
    up = [(0.05, 442, 380, 0.021), (0.085, 463, 389, 0.02)]
    low = [(0.034, 443, 430, 0.027), (0.09, 468, 430, 0.025)]
    for g, row in ((-1, up), (1, low)):
        for i, (x, y, z, L) in enumerate(row):
            for s in ((1, -1) if x else (1,)):
                p = np.array([x * s * 0.93, Y(y) + 0.006, Zz(z)]); w = 0.0105; o = unit(x * s * 6, -0.6, 0); e = np.array([-o[1], o[0], 0])
                b.add(f"tooth{g}{i}{s}", hull([p + e * w, p - e * w, p + o * w * 0.7, p - o * w, p + np.array([0, 0, g * L]) + o * 0.002, p + e * w - (0, 0, g * 0.01), p - e * w - (0, 0, g * 0.01)]), TOOTH, "body", fuse=False, surface="shell")
    for s in (1, -1):
        c = at([31 * W * s], [Y(434)], 0.0)[0]; b.add(f"nostril{s}", ell(c, (0.0065, 0.006, 0.0035), sub=2), CRACK, "body", fuse=False)


# ==== the fins =================================================================================================================
def plane(o, yaw, lean=0.0):
    """A midline fin's plane turned yaw degrees toward +X about its root o: gives places by (back, up) in the sheet's pixels."""
    t = math.radians(yaw); f = np.array([math.sin(t), math.cos(t), 0]); o = np.array(o, float); n = np.array([math.cos(t), -math.sin(t), 0])
    return (lambda x, y: o + f * x * 0.0013 + np.array([0, 0, 1.0]) * y * 0.0013 + n * y * lean), n


def add_fins(b):
    # the sail on its back
    at, n = plane((0, Y(660), Zz(285)), 24)
    fan(b, "sail", "body", [[at(-42, 0), at(-14, 42), at(28, 84)], [at(-22, 0), at(8, 52), at(48, 108)], [at(4, 0), at(30, 46), at(62, 88)], [at(30, 0), at(48, 34), at(72, 62)], [at(56, -2), at(66, 18), at(80, 34)]], n, thick=0.018, rib=0.0115, bite=0.2)
    # the lobed fin behind it, its fleshy stem slate
    at, n = plane((0, Y(790), Zz(318)), 34)
    b.add("lobe", tube([at(-8, -10), at(28, 20), at(56, 34)], [0.027, 0.022, 0.013], seg=12), SLATE, "body")
    fan(b, "lobefin", "body", [[at(22, 26), at(48, 56), at(84, 76)], [at(36, 28), at(66, 48), at(106, 62)], [at(42, 24), at(74, 32), at(108, 38)], [at(34, 14), at(62, 14), at(92, 10)]], n, thick=0.013, rib=0.009)
    # and the one under the tail's root
    at, n = plane((0, Y(800), Zz(428)), 34)
    b.add("vent", tube([at(-6, 10), at(18, -10), at(40, -22)], [0.026, 0.02, 0.012], seg=12), SLATE, "body")
    fan(b, "ventfin", "body", [[at(26, -8), at(54, -14), at(86, -14)], [at(28, -16), at(56, -32), at(88, -42)], [at(20, -22), at(40, -44), at(64, -60)], [at(8, -20), at(18, -38), at(32, -52)]], n, thick=0.013, rib=0.009)
    # the tail: a torn fan above and below the lobe, which runs out to a point between them
    at, n = plane((0, Y(905), Zz(366)), 30)
    up = [[at(-26, 34), at(6, 70), at(34, 96)], [at(-6, 32), at(30, 66), at(70, 102)], [at(14, 28), at(48, 54), at(82, 72)], [at(32, 18), at(66, 36), at(92, 44)], [at(44, 6), at(72, 14), at(102, 14)]]
    fan(b, "tailup", "tail", up, n, thick=0.015, rib=0.0105, bite=0.22)
    low = [[at(44, 4), at(72, 4), at(100, 0)], [at(32, -16), at(60, -32), at(84, -42)], [at(12, -26), at(42, -56), at(74, -86)], [at(-8, -32), at(16, -62), at(42, -92)], [at(-28, -34), at(-8, -56), at(10, -70)]]
    fan(b, "taillow", "tail", low, n, thick=0.015, rib=0.0105, bite=0.22)
    # a small pair under the gills
    for s in (1, -1):
        o = np.array([0.075 * s, Y(556), Zz(472)]); d = lambda x, y, z: o + np.array([x * s, y, z])
        fan(b, f"chinfin{s}", "body", [[d(0, 0.02, 0.01), d(0.03, 0.025, -0.02), d(0.055, 0.02, -0.036)], [d(0, 0, 0.005), d(0.028, 0, -0.032), d(0.05, -0.012, -0.062)], [d(-0.005, -0.018, 0.005), d(0.012, -0.025, -0.03), d(0.022, -0.042, -0.055)]], unit(0.8 * s, 0.1, 0.55), thick=0.011, rib=0.008)


def steadied(b, share=0.5, **kw):
    """Builds the body with the forelimbs following their bones only in part: a fin's clips fling it 40 degrees out, a leg
    that bears weight may lift by half of that. Skin and loose pieces alike."""
    k = b.k
    def weigh(P, W, bones):
        for f in ("finL", "finR"):
            W[:, bones["body"]] += W[:, bones[f]] * (1 - share); W[:, bones[f]] *= share
        return W
    k.weigh = weigh; loose = [(p["bone"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = b.build(**kw); at = len(k.surfaces[k.name][0])
    for bone, n in loose:
        if bone in ("finL", "finR"):
            i = list(range(at, at + n)); ob.vertex_groups[bone].add(i, share, "REPLACE"); ob.vertex_groups["body"].add(i, 1 - share, "REPLACE")
        at += n


OUT = [(-1.0, -0.42), (-0.6, 0.05), (0.0, 0.34), (0.6, 0.5), (1.0, 0.42), (0.95, -0.1), (0.55, -0.62), (0.0, -0.85), (-0.6, -0.78)]


def look(u, v):
    C = np.tile(srgb(EYE_), (len(u), 1)); C[v < -0.5] = srgb("#B9B096")
    C[np.hypot((u + 0.1) / 0.34, (v + 0.12) / 0.58) < 1] = srgb(INK)
    return C


def aeonfin(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b)
    tree = b.skin(0.006)                                                   # the trunk's and the head's own skin, before the limbs
    add_limbs(b); add_scales(b, b.skin(0.006)); add_hide(b, tree); add_face(b, tree); add_fins(b)
    steadied(b, voxel=0.0066, smooth=4, band=0.005, wband=0.04)
    G = []
    for s in (1, -1):
        n = unit(0.76 * s, -0.64, 0.1); hit = tree.ray_cast(Vector(np.array([0.112 * s, Y(486), Zz(373)]) + n * 0.2), Vector(-n)); G.append((steady(k, np.array(hit[0]), n, reach=0.0022), n))

    def lay(state):
        lay_eyes(k, state, G, (0.0275, 0.0215), OUT, look, "#4E493F", INK if state in ("Open", "Fierce") else "#CFC6A8", rimwide=1.26, shut=1.05, line=0.2 if state == "Squeeze" else 0.24, lift=0.002)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    aeonfin(*args())
