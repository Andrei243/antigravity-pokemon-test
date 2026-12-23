# Pastorine (No. 2241 of our own, grown from Miltank) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pastorine.py -- <the export's Pastorine.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2241-Pastorine.jpg): Miltank grown into a great calm matron of the
# herd, upright, heavy in the shoulder and the belly: the pink kept, the black hood broken up into a cow's patches over
# shoulder, arm, flank and thigh, the udder a cream belly from the throat down; long horns that curl out, up and in like
# a lyre; soft ears dipped in black, dark eyes under short brows, a peach nose; round its neck a leather collar wound
# with flowers, and at the throat its new feature, a great golden bell. Dark cloven hooves, a thin tail with a brush.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, axes, outward, sibling, args

Bird = sibling("glacirune").Bird
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

PINK, PINK2, CREAM, BLACK = "#F2A9B4", "#FBCAD0", "#F5EFD2", "#353437"
HORN, HORN2, PEACH, PEACH2, HOOF, HOOF2 = "#F4EDD0", "#DCCFAA", "#E9B69B", "#EDBBA2", "#4A393C", "#6A5558"
GOLD, GOLD2, GOLD3, HOLLOW, LEATHER = "#EDBE4C", "#F8DC86", "#C98F34", "#6A4522", "#8A5F40"
ROSE, YELLOW, SKY, LEAF, LEAF2, HEART = "#F58CB0", "#F6DB52", "#5F9AE0", "#5C8A3C", "#7AA84E", "#FFE27A"
INK, IRIS, NOSTRIL, LIPS = "#231C1F", "#4A3A3C", "#5C3A34", "#7A3C48"


def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None]
    return srgb(a)[None] * (1 - t) + srgb(b)[None] * t


# ==== the body ===================================================================================================================
def add_body(b):
    b.add("belly", ell((0, -0.022, 0.364), (0.208, 0.2, 0.208)), PINK, "body")
    b.add("chest", ell((0, 0.012, 0.52), (0.172, 0.145, 0.13)), PINK, "body")
    b.add("back", ell((0, 0.05, 0.47), (0.17, 0.14, 0.19)), PINK, "body")
    b.add("pec", ell((0.07, -0.072, 0.512), (0.078, 0.072, 0.06)), PINK, "body", mirror=True)
    b.add("pelvis", ell((0, 0.03, 0.215), (0.13, 0.13, 0.075)), PINK, "body")
    b.add("neck", tube([(0, 0.038, 0.56), (0, 0.032, 0.65), (0, -0.002, 0.745)], [0.148, 0.132, 0.096], seg=22), PINK, "head")
    # great thighs sunk in the flanks, a short shin, the fetlock ragged over the hoof
    b.add("thigh", ell((0.122, 0.022, 0.212), (0.107, 0.128, 0.13)), PINK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.13, 0.004, 0.14), (0.133, 0.002, 0.095), (0.136, -0.014, 0.05)], [0.07, 0.057, 0.055]), PINK, "leg{s}", mirror=True)
    b.add("fetlock", ell((0.136, -0.012, 0.062), (0.063, 0.066, 0.022)), PINK, "leg{s}", mirror=True)
    # the cream from the throat to under the belly, drawn in at the breast
    def cream(P):
        w = np.interp(P[:, 2], [0.17, 0.185, 0.21, 0.24, 0.28, 0.32, 0.36, 0.4, 0.435, 0.465, 0.49, 0.515, 0.54, 0.565, 0.585, 0.6], [0.0, 0.05, 0.097, 0.127, 0.147, 0.156, 0.158, 0.152, 0.141, 0.126, 0.114, 0.111, 0.108, 0.094, 0.066, 0.0])
        return inside(np.abs(P[:, 0]) - w, 0.0055) * inside(P[:, 1] + 0.02, 0.01)
    b.paint(cream, CREAM, on=["belly", "chest", "pec", "back", "pelvis"])
    # a cow's patches: each a few round lobes run together
    blots(b, ("belly", "chest", "back", "thigh", "pec"), [
        [((0.035, 0.19, 0.5), 0.05), ((0.06, 0.19, 0.45), 0.04), ((-0.01, 0.2, 0.465), 0.045)],
        [((-0.045, 0.2, 0.335), 0.055), ((0.015, 0.21, 0.345), 0.05), ((-0.03, 0.2, 0.285), 0.042)],
        [((0.19, 0.08, 0.4), 0.052), ((0.2, 0.04, 0.35), 0.04), ((0.17, 0.12, 0.45), 0.04)],
        [((-0.17, 0.11, 0.44), 0.05), ((-0.19, 0.07, 0.38), 0.05)],
        [((0.205, -0.06, 0.45), 0.036), ((0.21, -0.055, 0.4), 0.038), ((0.21, -0.03, 0.42), 0.03)],
        [((0.225, 0.03, 0.225), 0.056), ((0.215, 0.06, 0.175), 0.045), ((0.23, -0.01, 0.19), 0.036)],
        [((-0.225, -0.03, 0.225), 0.05), ((-0.215, -0.045, 0.175), 0.042)],
        [((0.09, 0.135, 0.2), 0.045), ((0.06, 0.15, 0.235), 0.034)]])
    for s in (1, -1):
        hoof(b, f"hoof{s}", (0.138 * s, -0.032, 0.0), (0.1 * s, -1, 0), 0.074, "legR" if s > 0 else "legL")


def blots(b, on, all_):
    def mask(P):
        m = np.zeros(len(P))
        for lobes in all_:
            f = sum(np.exp(-(np.linalg.norm(P - np.array(c), axis=1) / r) ** 2 * 0.9) for c, r in lobes)
            m = np.maximum(m, smoothstep(0.335, 0.485, f))
        return m
    b.paint(mask, BLACK, on=list(on))


def hoof(b, name, at, d, size, bone, turn=None, grow=1.0):
    """A cloven hoof standing on the ground: two round-shouldered toes pointed ahead, flat below, a cleft between them."""
    at, d = np.array(at, float), unit(*d); x = np.cross((0, 0, 1.0), d) * -1
    for i in (1, -1):
        def toe(V):
            V = V.copy(); f = np.clip(V[:, 1], 0, 1)
            V[:, 2] = np.where(V[:, 2] < -0.35, -0.35 - 0.12 * (-V[:, 2] - 0.35), V[:, 2] * (1 - 0.45 * f))
            V[:, 0] = V[:, 0] * (1 - 0.35 * f ** 2) - i * 0.25 * f ** 2
            return V
        V, F = ell((0, 0, 0), (0.47, 0.98, 0.84), deform=toe, sub=3)
        V[:, 2] -= V[:, 2].min(); V[:, 0] += i * 0.44
        P = at + (V[:, :1] * x + V[:, 1:2] * d) * size + V[:, 2:] * np.array([0, 0, 1.0]) * size * 0.86
        b.add(f"{name}{i}", outward((P, F)), None, bone, tint=mix(HOOF, HOOF2, (V[:, 2] - 0.5) * 1.4), fuse=False, surface="shell")


def add_arms(k):
    """Heavy arms hung forward, a mesh of their own so that no web of skin follows them, three hooves to the hand."""
    b = Bird(k)
    b.add("shoulder", ell((0.182, 0.026, 0.525), (0.098, 0.108, 0.112)), PINK, "arm{s}", mirror=True)
    b.add("arm", tube([(0.195, 0.022, 0.52), (0.248, 0.006, 0.44), (0.264, -0.034, 0.365), (0.25, -0.088, 0.3)], [0.092, 0.081, 0.071, 0.058], seg=20), PINK, "arm{s}", mirror=True)
    b.add("wrist", ell((0.248, -0.095, 0.296), (0.062, 0.06, 0.05)), PINK, "arm{s}", mirror=True)
    blots(b, ("shoulder", "arm", "wrist"), [
        [((0.235, 0.06, 0.565), 0.062), ((0.265, 0.02, 0.53), 0.05), ((0.27, 0.055, 0.49), 0.05), ((0.2, 0.1, 0.54), 0.05)],
        [((0.33, -0.015, 0.41), 0.042), ((0.33, -0.03, 0.355), 0.045), ((0.315, 0.02, 0.38), 0.04)],
        [((-0.235, 0.05, 0.57), 0.06), ((-0.265, 0.01, 0.52), 0.052), ((-0.21, 0.1, 0.52), 0.052)],
        [((-0.33, -0.03, 0.4), 0.044), ((-0.325, -0.02, 0.345), 0.044)]])
    for i, (x, y, z, d, g) in enumerate(((0.272, -0.13, 0.266, (0.1, -0.42, -1), 1.0), (0.235, -0.138, 0.262, (-0.02, -0.46, -1), 1.0), (0.2, -0.108, 0.282, (-0.28, -0.4, -1), 0.8))):
        d = unit(*d); n = unit(0.15, -1, -0.3)
        L = np.array((x, y, z)); V, F = tube([L - d * 0.012, L + d * 0.022 * g, L + d * 0.045 * g, L + d * 0.058 * g + n * 0.004], np.array([0.022, 0.0265, 0.0245, 0.013]) * g, seg=12, per=4)
        b.add(f"nail{i}", outward((V, F)), HOOF, "arm{s}", fuse=False, mirror=True, surface="shell")
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.03, name="arms")


# ==== the head: in the drawing's measures, then grown a little ======================================================================
def add_head(b):
    b.add("skull", ell((0, -0.04, 0.772), (0.09, 0.094, 0.082)), PINK, "head")
    b.add("poll", ell((0, -0.02, 0.834), (0.066, 0.052, 0.028)), PINK, "head")
    b.add("hornroot", ell((0.062, -0.018, 0.822), (0.032, 0.034, 0.03)), PINK, "head", mirror=True)
    b.add("cheekf", ell((0.05, -0.062, 0.722), (0.058, 0.085, 0.062)), PINK, "head", mirror=True)
    b.add("muzzle", tube([(0, -0.09, 0.765), (0, -0.155, 0.74), (0, -0.196, 0.727)], [0.074, 0.062, 0.051], seg=20), PINK, "head")
    b.add("jaw", tube([(0, -0.04, 0.688), (0, -0.13, 0.683), (0, -0.182, 0.692)], [0.075, 0.056, 0.04], seg=18), PINK, "head")
    b.add("pad", ell((0, -0.212, 0.735), (0.0585, 0.042, 0.043)), PEACH, "head")
    b.paint(lambda P: inside(np.linalg.norm((P - (0, -0.226, 0.737)) / (0.0645, 0.058, 0.048), axis=1) - 1, 0.04), PEACH)
    # the ears: out to the side and a little down, dipped in black, peach within
    root, d = np.array([0.086, 0.0, 0.782]), unit(1, 0.05, -0.07)
    up = unit(*(np.array([0.05, -0.2, 1]) - d * (np.array([0.05, -0.2, 1]) @ d))); f = np.cross(up, d) * 1.0
    f = f if f[1] < 0 else -f
    for nm, g, off, colour in (("ear", 1.0, 0.0, None), ("earin", 0.7, 0.0105, PEACH2)):
        def lap(V):
            V = V.copy(); t = (V[:, 0] + 1) / 2
            w = np.sin(np.pi * np.clip(t, 0.03, 0.985) ** 0.85) ** 0.75 + 0.22 * (1 - t)
            V[:, 2] *= w; V[:, 1] = V[:, 1] * (0.35 + 0.65 * w) + 0.0
            return V
        V, F = ell((0, 0, 0), (1, 1, 1), deform=lap, sub=3)
        t = (V[:, 0] + 1) / 2; L = 0.132 * (1.0 if nm == "ear" else 0.74)
        x = t * L + (0.0 if nm == "ear" else 0.027)
        P = root + np.outer(x, d) + np.outer(V[:, 2] * 0.0385 * g - 0.12 * x ** 2 / 0.13 - (0.004 if nm != "ear" else 0), up) + np.outer(V[:, 1] * (0.0145 if nm == "ear" else 0.009) + off, f)
        if nm == "ear":
            wav = t + 0.09 * np.sin(V[:, 2] * 5 + 1.0) + 0.16 * V[:, 2]
            b.add(nm, outward((P, F)), None, "ear{s}", tint=mix(PINK, BLACK, (wav - 0.45) * 22), fuse=False, mirror=True)
        else:
            b.add(nm, outward((P, F)), colour, "ear{s}", fuse=False, mirror=True)
    # the horns: out of the crown to the side, a wide bow up, in again, and the points turned out
    L = spline([(0.052, -0.018, 0.822), (0.105, -0.02, 0.818), (0.152, -0.018, 0.842), (0.16, -0.012, 0.882), (0.13, -0.006, 0.913), (0.112, -0.002, 0.936), (0.124, 0.0, 0.96)], n=40)
    t = np.linspace(0, 1, 40); V, F = tube(L, np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.029, 0.0285, 0.0225, 0.0125, 0.0025]), seg=14, per=1)
    q = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), 1) / 39
    b.add("horn", outward((V, F)), None, "head", tint=mix(HORN2, HORN, 0.35 + q * 1.6), fuse=False, mirror=True, surface="shell")


GROW, ABOUT = 1.13, np.array([0, 0.02, 0.7])


def add_face(b, g):
    """What lies on the face in every state: the smile, the nostrils, the brows, a touch of light on the cheek."""
    tree = b.skin(0.0078)
    from mathutils import Vector
    def on(p, n, lift):
        p, n = np.array(p, float), unit(*n); q = tree.ray_cast(Vector(p + n * 0.12), Vector(-n))
        return (np.array(q[0]) if q[0] is not None else p) + n * lift
    n = unit(0.72, -0.68, -0.1)
    L = [on(g(p), n, 0.0015) for p in spline([(0.05, -0.226, 0.694), (0.06, -0.19, 0.692), (0.072, -0.155, 0.698), (0.084, -0.125, 0.716), (0.09, -0.112, 0.732)], n=14)]
    b.add("smile", outward(tube(np.array(L), 0.0046 * np.interp(np.linspace(0, 1, 14), [0, 0.2, 0.85, 1], [0.5, 1, 1, 0.5]), seg=8, per=2)), LIPS, "head", fuse=False, mirror=True)
    n = unit(0.42, -0.85, 0.32)
    L = [on(g(p), n, 0.0) for p in ((0.021, -0.25, 0.738), (0.03, -0.248, 0.75), (0.039, -0.24, 0.757))]
    b.add("nostril", outward(tube(L, [0.0075, 0.0085, 0.0045], seg=10, per=4)), NOSTRIL, "head", fuse=False, mirror=True)
    n = unit(0.5, -0.8, 0.35)
    L = [on(g(p), n, 0.001) for p in ((0.036, -0.12, 0.829), (0.052, -0.115, 0.833), (0.068, -0.1, 0.825))]
    b.add("brow", outward(tube(L, [0.0085, 0.0105, 0.0065], seg=10, per=4)), BLACK, "head", fuse=False, mirror=True)
    return on


def look(u, v):
    C = np.tile(srgb("#FFFFFF"), (len(u), 1))
    r = np.hypot((u + 0.12) / 0.8, (v - 0.02) / 1.08)
    C[r < 1] = srgb(IRIS)
    C[r < 0.62] = srgb(INK)
    C[np.hypot((u + 0.36) / 0.24, (v - 0.26) / 0.24) < 1] = 1
    return C


# ==== the collar, its flowers and the bell ===========================================================================================
def ring(a, out=0.0, up=0.0):
    """A place on the collar, a degrees round from straight ahead toward +X: it hangs lower at the throat."""
    q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
    c = np.array([0, 0.022, 0.62])
    return c + d * (np.array([0.148, 0.15, 0]) + out) + np.array([0, 0, -0.03 * math.cos(q) + up]), unit(d[0], d[1], 0.55)


def bloom(b, name, c, n, r, petals, colour, turn, heart=HEART):
    """A flower as one small piece: petals round a raised heart, cupped a little."""
    n = unit(*n); x, y = axes(n); m = petals * 6
    th = np.arange(m) * 2 * math.pi / m
    R = 0.5 + 0.5 * np.abs(np.cos(petals * th / 2)) ** 0.55
    V, C = [], []
    for g, h, col in ((1.0, 0.16, colour), (0.62, 0.17, colour), (0.27, 0.13, colour), (0.25, 0.26, heart), (0.13, 0.33, heart)):
        w = R if g > 0.3 else np.ones(m)
        V.append(np.outer(np.cos(th + turn) * w * g, x) + np.outer(np.sin(th + turn) * w * g, y) + n * h)
        C += [srgb(col) * (0.86 if g == 0.27 else 1)] * m
    V.append(np.outer(np.cos(th + turn) * R * 0.98, x) + np.outer(np.sin(th + turn) * R * 0.98, y) + n * 0.02)
    C += [srgb(colour) * 0.8] * m
    V = np.vstack(V + [n[None] * 0.35, n[None] * -0.06]); C += [srgb(heart), srgb(colour) * 0.8]
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(4) for j in range(m)]
    F += [[4 * m + j, 4 * m + (j + 1) % m, 6 * m] for j in range(m)] + [[j, 5 * m + j, 5 * m + (j + 1) % m, (j + 1) % m] for j in range(m)]
    F += [[5 * m + j, 6 * m + 1, 5 * m + (j + 1) % m] for j in range(m)]
    b.add(name, outward((np.array(c) + V * r, F)), None, "body", tint=np.array(C), fuse=False, surface="leaf")


def add_garland(b):
    P = np.array([ring(a)[0] for a in range(0, 360, 10)])
    from sculptkit import loop
    V, F = loop(P, 0.021, seg=10, per=2)
    b.add("collar", (V, F), LEATHER, "body", fuse=False, surface="leather")
    rs = np.random.RandomState(2241)
    # leaves, out of the ring every way but the throat's
    n = 0
    for a in np.arange(27, 334, 7.4):
        for row, (tilt, L) in enumerate(((0.75, 0.052), (-0.75, 0.056))):
            p, o = ring(a + rs.uniform(-3, 3), out=0.008); q = math.radians(a); t = np.array([math.cos(q), math.sin(q), 0])
            d = unit(*(o * (0.75, 0.75, 0.2) + np.array([0, 0, tilt]) + t * rs.uniform(-0.7, 0.7)))
            L *= rs.uniform(0.85, 1.15)
            b.add(f"leaf{n}", lick([p, p + d * L * 0.45 + o * 0.006, p + d * L], [0.009, 0.0155, 0.0015], o, 0.35), LEAF if (n * 7) % 3 else LEAF2, "body", fuse=False, surface="leaf")
            n += 1
    kinds = ((0.036, 5, ROSE, HEART), (0.03, 8, YELLOW, "#F0A050"), (0.026, 7, SKY, HEART))
    # large ones in a line, small ones above and below between them
    seq = [(31, 1), (56, 0), (81, 1), (106, 2), (131, 0), (156, 1), (181, 2), (206, 0), (231, 1), (256, 2), (281, 0), (306, 1), (330, 0)]
    for i, (a, kind) in enumerate(seq):
        r, m, col, h = kinds[kind]
        p, o = ring(a, out=0.034, up=0.008 * (-1) ** i + 0.004)
        bloom(b, f"bloom{i}", p, o, r * 1.22, m, col, 0.4 * i, h)
        p, o = ring(a + 12.5, out=0.034, up=0.03 * (-1) ** i + 0.004)
        if a < 325:
            bloom(b, f"small{i}", p, o, 0.0225, 5, SKY if kind != 2 else YELLOW, 0.7 * i, HEART if kind != 2 else "#F0A050")


def add_bell(b):
    """The bell: four-sided, shoulders rounded, flared to a thick lip, hollow, its clapper showing under it."""
    top = np.array([0, -0.172, 0.567]); d = unit(0, -0.46, -1.0); x = np.array([1.0, 0, 0]); y = np.cross(d, x)
    m = 40; th = np.arange(m) * 2 * math.pi / m
    sq = lambda e: 1 / (np.abs(np.cos(th)) ** e + np.abs(np.sin(th)) ** e) ** (1 / e)
    prof = ((0.012, 0.0, 3), (0.034, 0.002, 4), (0.041, 0.012, 5), (0.051, 0.085, 6), (0.0585, 0.112, 7), (0.0595, 0.121, 7), (0.052, 0.122, 7), (0.045, 0.1, 6), (0.034, 0.03, 5), (0.01, 0.028, 3))
    V, C = [], []
    for i, (r, s, e) in enumerate(prof):
        R = sq(e) * r
        V.append(top + np.outer(np.cos(th) * R, x) + np.outer(np.sin(th) * R * 0.86, y) + d * s)
        for j in range(m):
            shine = 0.0 if i > 5 else max(0.0, 1 - abs(th[j] - (math.pi * 1.5 + 0.55 - s * 6)) / 0.32)
            C.append(srgb(HOLLOW) if i >= 7 else srgb(GOLD3) if i in (4, 6) else srgb(GOLD) * (1 - shine) + srgb(GOLD2) * shine)
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(len(prof) - 1) for j in range(m)]
    F += [list(range(m))[::-1], [(len(prof) - 1) * m + j for j in range(m)]]
    b.add("bell", outward((np.vstack(V), F)), None, "body", tint=np.array(C), fuse=False, surface="metal")
    c = top + d * 0.128
    b.add("clapper", ell(c, (0.0185, 0.0185, 0.0185), sub=3), GOLD, "body", fuse=False, surface="metal")
    b.add("clapperstem", outward(tube([top + d * 0.035, c], [0.007, 0.007], seg=8, per=2)), GOLD3, "body", fuse=False, surface="metal")
    from sculptkit import loop
    b.add("shackle", loop([top + x * 0.021 * math.cos(q) + (0, -0.004, 0.018 + 0.03 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.0085, seg=8, per=3), GOLD, "body", fuse=False, surface="metal")


def add_tail(b):
    P = [(0.012, 0.165, 0.27), (0.055, 0.232, 0.212), (0.135, 0.27, 0.178), (0.222, 0.262, 0.187), (0.27, 0.247, 0.226)]
    b.add("tail", outward(tube(P, [0.026, 0.0165, 0.0145, 0.0135, 0.013], seg=12, per=6)), PINK, "tail", fuse=False)
    o = np.array(P[-1]); f = unit(0.52, -0.85, 0.17)
    s = unit(*np.cross((0, 0, 1.0), f))
    for i, (a, c, L, r) in enumerate(((0.0, 0.0, 0.15, 0.033), (0.24, 0.3, 0.13, 0.027), (-0.24, 0.2, 0.118, 0.027), (0.12, -0.75, 0.118, 0.026), (-0.14, -0.6, 0.124, 0.026), (0.42, -0.1, 0.095, 0.024), (-0.42, -0.1, 0.09, 0.024))):
        d = unit(*(np.array([0.05, 0, 1.0]) + s * a + f * c * 0.5))
        L_ = [o - (0, 0, 0.012), o + d * L * 0.28 + s * a * 0.014, o + d * L * 0.6, o + d * L + s * (0.016 if a >= 0 else -0.014)]
        V, F = lick(L_, [0.012, r, r * 0.7, 0.0015], f, 0.8)
        q = (V - o) @ d / L
        b.add(f"brush{i}", (V, F), None, "tail", tint=mix(PINK, BLACK, (q - 0.36 - 0.06 * (i % 3)) * 20), fuse=False)


def pastorine(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_arms(k)
    add_body(b)
    add_head(b)
    g = b.grow(ABOUT, GROW, keep=("neck",))
    add_face(b, g)
    add_garland(b); add_bell(b); add_tail(b)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.05)
    p, n = g((0.076, -0.098, 0.785)), unit(0.62, -0.77, 0.12)
    E = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); E.append((steady(k, p * m, n * m, reach=0.0025), n * m))
    O = [(math.cos(a), min(math.sin(a), 0.86)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]     # an easy lid over the top of it
    def lay(state):
        lay_eyes(k, state, E, (0.0318, 0.034), O, look, PINK, INK, rimwide=1.14, shut=1.0, line=0.2 if state == "Squeeze" else 0.3)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    pastorine(*args())
