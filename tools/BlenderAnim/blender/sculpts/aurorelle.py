# Aurorelle (No. 2124 of our own, grown from Jynx) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurorelle.py -- <the export's Aurorelle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2124-Aurorelle.jpg): Jynx, whose gown touched the ground and whose
# hair hid her back, become a queen of the polar night: tall and narrow, a pale lilac mask with long shining eyes under
# a crown of ice, a gown of crystal shards laid like feathers from the hip to the ground, more of them standing at the
# shoulders. The hair is as wide as she is tall and falls to the floor in waves of blue-white, and in the hollows
# between its streams, before and behind, the bands of an aurora burn green and violet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, ribbon, srgb, inside, smoothstep, unit, on_ell, spline, polygon, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

HAIR, HAIR2, HAIR3, DUSK, DUSK2 = "#CDE6F2", "#AFD0E8", "#8DB4DC", "#6470BE", "#5560AE"
SKIN, SKIN2, LIPS, INK = "#DFD5F6", "#C5BAEA", "#8E82C4", "#443A78"
ICE = ("#B4E3EE", "#94CBE6", "#CDF3F6", "#7FB2DE")
DEEP = ("#8C86D6", "#7FA6DC", "#7468C6", "#9FC4E8")
CROWN, CROWN2, GEM = "#BFE4F1", "#93C6E2", "#7CA4E6"
GREEN, VIOLET, MINT = "#2FE08A", "#9A5CF0", "#6FEFC0"

H, HR = np.array([0, -0.03, 0.862]), np.array([0.083, 0.078, 0.101])                    # the head


# ---- shards ------------------------------------------------------------------------------------------------------------------
def shard(k, name, b, d, n, L, w, t, colour, bone, wide=0.6, mirror=False):
    """A crystal: from b along d, widest some way along, drawn to a point, ridged on its outer face n."""
    b, d = np.array(b, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    at = lambda s, u, v: b + d * L * s + x * w * u + n * t * v
    k.add(name, hull([at(0, 0.34, 0), at(0, -0.34, 0), at(0, 0.1, 0.8), at(0, 0, -0.5), at(wide, 1, 0), at(wide, -1, 0), at(wide * 0.94, 0.22, 1), at(wide, 0, -0.5), at(1, 0, 0.1)], merge=1), colour, bone, fuse=False, mirror=mirror, surface="shell")


BELL = lambda z: np.interp(z, [0.0, 0.1, 0.22, 0.34, 0.44, 0.52, 0.575], [0.272, 0.232, 0.186, 0.142, 0.106, 0.08, 0.062])


DEPTH = lambda a: np.where(np.cos(a) > 0, 0.86, 0.6)                                    # flatter behind, where the hair falls over it


def add_gown(k):
    ang = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    for nm, z0, z1, c in (("low", 0.045, 0.24, DEEP[2]), ("high", 0.235, 0.575, ICE[3])):
        Z = np.linspace(z0, z1, 8); m = len(Z)
        V = np.concatenate([np.stack([(BELL(z) - 0.014) * np.sin(ang), -(BELL(z) - 0.014) * DEPTH(ang) * np.cos(ang), np.full(40, z)], 1) for z in Z])
        F = [[i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j] for i in range(m - 1) for j in range(40)]
        k.add("gown" + nm, outward((V, F + [list(range(40))[::-1], [(m - 1) * 40 + j for j in range(40)]])), c, "body", fuse=False, surface="shell")
    # shards laid like feathers, five rows and none of them level
    rs = np.random.RandomState(7); n = 0
    for r, (z0, L, w, t, count, tones) in enumerate(((0.215, 0.235, 0.062, 0.024, 18, DEEP), (0.3, 0.215, 0.055, 0.022, 16, ICE), (0.385, 0.19, 0.048, 0.02, 14, ICE), (0.465, 0.165, 0.041, 0.018, 12, ICE), (0.54, 0.15, 0.034, 0.016, 10, ICE), (0.6, 0.12, 0.026, 0.014, 9, ICE))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + rs.uniform(-0.14, 0.14)) / count
            z = z0 + rs.uniform(-0.024, 0.024); l = L * rs.uniform(0.88, 1.14)
            o = np.array([math.sin(a), -math.cos(a) * float(DEPTH(a)), 0]); p = o * (BELL(z) + 0.002 + 0.003 * r) + (0, 0, z)
            zz = max(z - l, 0.004); q = o * (BELL(zz) + 0.016 + 0.004 * r) + (0, 0, zz)
            d = q - p; l = np.linalg.norm(d)
            shard(k, f"shard{n}", p, d, o + (0, 0, 0.35), l, w * rs.uniform(0.9, 1.1), t, tones[(i * 3 + r) % 4], "body", wide=0.56)
            n += 1


def add_body(k):
    k.add("waist", tube([(0, 0, 0.56), (0, -0.002, 0.62)], [0.056, 0.053]), ICE[1], "body", surface="shell")
    k.add("chest", ell((0, -0.004, 0.672), (0.078, 0.055, 0.06)), SKIN, "body")
    k.add("bust", ell((0.031, -0.034, 0.662), (0.035, 0.029, 0.032)), SKIN, "body", mirror=True)
    k.add("neck", tube([(0, 0.0, 0.7), (0, -0.008, 0.76), (0, -0.018, 0.82)], [0.041, 0.031, 0.034]), SKIN, "head")
    # the bodice of ice under a deep neckline
    k.paint(lambda P: inside(P[:, 2] - 0.655 - 0.62 * np.abs(P[:, 0]), 0.004) * (np.abs(P[:, 0]) < 0.1), ICE[1], on=["chest", "bust", "waist"])
    for i, (x, z, dx, L, w, c) in enumerate(((0.0, 0.655, 0.0, 0.125, 0.021, ICE[2]), (0.036, 0.655, -0.18, 0.12, 0.022, ICE[0]), (0.064, 0.645, -0.3, 0.115, 0.02, ICE[1]))):
        y = -0.066 + 9 * x * x
        shard(k, f"bodice{i}", (x, y, z), (dx, 0.12, -1), (x * 12, -1, 0.1), L, w, 0.011, c, "body", wide=0.35, mirror=x > 0)
    # along the neckline small shards like leaves, and at the shoulder the great ones, fanned
    for i, (p, d, L, w, c) in enumerate((((0.012, -0.07, 0.652), (0.42, -0.1, 0.9), 0.05, 0.0135, ICE[0]), ((0.028, -0.066, 0.67), (0.62, -0.1, 0.8), 0.06, 0.0155, ICE[2]), ((0.05, -0.056, 0.688), (0.85, -0.1, 0.72), 0.07, 0.0175, ICE[1]),
                                         ((0.045, -0.06, 0.672), (1.0, -0.12, 0.15), 0.066, 0.0165, ICE[0]))):
        shard(k, f"leaf{i}", p, d, (0.2, -1, 0.15), L, w, 0.011, c, "body", wide=0.5, mirror=True)
    for i, (p, d, L, w, c) in enumerate((((0.076, 0.03, 0.7), (0.4, 0.3, 1), 0.16, 0.026, ICE[3]), ((0.082, 0.006, 0.704), (0.72, 0.08, 1), 0.182, 0.029, ICE[0]), ((0.088, -0.012, 0.7), (1, 0.0, 0.72), 0.185, 0.029, ICE[2]), ((0.09, -0.004, 0.692), (1, 0.1, 0.3), 0.165, 0.026, ICE[1]),
                                         ((0.088, 0.012, 0.686), (1, 0.2, -0.05), 0.12, 0.021, ICE[3]), ((0.074, -0.034, 0.7), (0.8, -0.18, 0.95), 0.118, 0.022, ICE[1]))):
        shard(k, f"spire{i}", p, d, (0.25, -1, 0.3), L, w, 0.016, c, "body", wide=0.58, mirror=True)


def add_arms(k):
    S, E, W = np.array([0.086, 0.0, 0.692]), np.array([0.142, -0.018, 0.59]), np.array([0.196, -0.085, 0.492])
    k.add("upper", tube([S, (S + E) / 2 + (0.004, 0, 0.002), E], [0.029, 0.0235, 0.0215]), SKIN, "arm{s}", mirror=True)
    k.add("fore", tube([E, (E + W) / 2, W], [0.0215, 0.023, 0.0175]), SKIN, "arm{s}", mirror=True)
    d = unit(*(W - E)); P = W + d * 0.022
    k.add("palm", ell(P, (0.021, 0.0165, 0.026), rot=(35, -25, 0)), SKIN2, "arm{s}", mirror=True)
    for i, (dx, dy, dz, L) in enumerate(((-0.12, -0.75, -0.75, 0.066), (0.24, -0.72, -0.72, 0.074), (0.6, -0.62, -0.68, 0.071), (0.95, -0.45, -0.6, 0.06), (-0.85, -0.6, -0.35, 0.05))):
        e = unit(dx, dy, dz); b = P + e * 0.01                                          # loose, or the fuse webs them together
        k.add(f"finger{i}", outward(tube([b, b + e * L * 0.5, b + e * L * 0.85 + (0, -0.002, 0.004), b + e * L + (0, -0.002, 0.01)], [0.0105, 0.0095, 0.0078, 0.0045], seg=10, per=3)), SKIN2, "arm{s}", fuse=False, mirror=True)
    # gauntlets: long shards bound along the forearm, their points past the elbow
    x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(d, x)
    for i, (a, s, L, w, c) in enumerate(((-90, 0.92, 0.135, 0.018, ICE[2]), (-30, 0.88, 0.115, 0.017, ICE[0]), (30, 0.9, 0.12, 0.017, ICE[1]), (90, 0.92, 0.1, 0.017, ICE[0]), (150, 0.9, 0.12, 0.018, ICE[3]), (210, 0.9, 0.15, 0.019, ICE[1]))):
        q = math.radians(a); o = x * math.cos(q) + y * math.sin(q); p = E + (W - E) * s + o * 0.0165
        shard(k, f"gauntlet{i}", p, -d + o * 0.17, o, L, w, 0.01, c, "arm{s}", wide=0.45, mirror=True)


# ---- the hair ------------------------------------------------------------------------------------------------------------------
EDGE = [(0.075, 0.045, 0.95), (0.142, 0.085, 0.86), (0.2, 0.112, 0.75), (0.238, 0.125, 0.65), (0.25, 0.132, 0.555), (0.312, 0.14, 0.45), (0.368, 0.145, 0.34), (0.352, 0.15, 0.22), (0.328, 0.148, 0.125), (0.362, 0.142, 0.062), (0.425, 0.136, 0.064), (0.462, 0.13, 0.118), (0.452, 0.128, 0.165)]
EDGER = [0.07, 0.074, 0.074, 0.07, 0.064, 0.07, 0.074, 0.068, 0.058, 0.047, 0.036, 0.021, 0.003]
HEADTO = 0.79                                                                          # above this the hair goes with the head


def stream(k, name, P, R, colour, mirror=False):
    """A stream of hair: a thick lock along a line, its upper part on the head's bone and the rest on the body's."""
    L = spline(P, per=6); W = np.interp(np.linspace(0, len(P) - 1, len(L)), np.arange(len(P)), R)
    j = max(int(np.argmin(np.abs(L[:, 2] - HEADTO))), 2)
    if L[0, 2] > HEADTO:
        k.add(name + "a", tube(L[:j + 1], W[:j + 1], seg=16, per=1), colour, "head", mirror=mirror, surface="hair")
        k.add(name + "b", tube(L[j - 1:], W[j - 1:], seg=16, per=1), colour, "body", mirror=mirror, surface="hair")
    else:
        k.add(name, tube(L, W, seg=16, per=1), colour, "body", mirror=mirror, surface="hair")


def add_hair(k):
    k.add("cap", ell((0, 0.052, 0.925), (0.108, 0.122, 0.12), rot=(-12, 0, 0)), HAIR, "head", surface="hair")
    k.add("brow", ell((0, -0.02, 0.955), (0.082, 0.075, 0.062)), HAIR2, "head", surface="hair")
    stream(k, "edge", EDGE, EDGER, HAIR, mirror=True)
    # locks of a deeper blue that ride on it, before and behind, and part it into strands
    L = spline(EDGE, n=25); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 25), np.linspace(0, 1, len(EDGER)), EDGER)
    S = np.cross(T, (0, -1.0, 0)); S *= np.sign(S[:, :1])                                # outward, across it
    for i, (a, b, i0, i1, r, c) in enumerate(((-0.35, -0.86, 1, 17, 0.3, HAIR2), (0.42, -0.78, 4, 21, 0.26, HAIR3), (0.98, -0.1, 3, 15, 0.24, HAIR2), (0.1, 0.92, 2, 18, 0.32, HAIR3), (-0.62, 0.66, 5, 20, 0.28, HAIR2), (0.72, 0.6, 1, 14, 0.28, HAIR2))):
        J = np.arange(i0, i1 + 1); w = np.sin(np.pi * (J - i0 + 0.6) / (i1 - i0 + 1.2)) ** 0.5
        P = [L[j] + S[j] * R[j] * (a + 0.13 * math.sin(j * 0.75 + i)) * 0.98 + np.array([0, 1.0, 0]) * R[j] * b * 0.98 for j in J]
        stream(k, f"strand{i}", P, [max(R[j] * r * q, 0.006) for j, q in zip(J, w)], c, mirror=True)
    # a second point to each curl
    k.add("flick", tube([(0.345, 0.15, 0.075), (0.4, 0.16, 0.086), (0.425, 0.158, 0.13), (0.418, 0.155, 0.17)], [0.04, 0.026, 0.015, 0.002]), HAIR2, "body", mirror=True, surface="hair")
    # down the back: one broad fall and two beside it, waving apart and together
    stream(k, "fall0", [(0, 0.12, 0.98), (0.004, 0.185, 0.86), (-0.012, 0.205, 0.72), (0.014, 0.212, 0.56), (-0.012, 0.218, 0.4), (0.012, 0.222, 0.24), (0.0, 0.215, 0.08)], [0.06, 0.074, 0.076, 0.072, 0.08, 0.084, 0.07], HAIR)
    for i, (x, r, c) in enumerate(((-0.036, 0.019, HAIR3), (0.03, 0.022, HAIR2), (0.002, 0.016, HAIR3))):
        z = np.linspace((0.9, 0.86, 0.6)[i], (0.16, 0.22, 0.12)[i], 9)
        P = np.stack([x + 0.014 * np.sin(z * 21 + i * 1.4), np.interp(-z, [-0.98, -0.86, -0.72, -0.56, -0.4, -0.24, -0.08], [0.18, 0.252, 0.276, 0.279, 0.292, 0.3, 0.28]) - 0.004, z], 1)
        stream(k, f"fallline{i}", P, [0.006] + [r] * 7 + [0.006], c)
    stream(k, "fall1", [(0.055, 0.105, 0.97), (0.088, 0.165, 0.85), (0.1, 0.182, 0.72), (0.086, 0.19, 0.58), (0.112, 0.195, 0.44), (0.142, 0.198, 0.31), (0.128, 0.198, 0.18), (0.135, 0.19, 0.07)], [0.05, 0.056, 0.056, 0.05, 0.053, 0.056, 0.052, 0.042], HAIR2, mirror=True)
    k.add("hemcurl", tube([(0.1, 0.2, 0.085), (0.18, 0.205, 0.072), (0.25, 0.2, 0.078), (0.278, 0.195, 0.125)], [0.05, 0.046, 0.034, 0.003]), HAIR2, "body", mirror=True, surface="hair")
    # the hollow between the streams: dusk, seen from before beside the gown and from behind in the partings
    z = np.array([0.83, 0.75, 0.65, 0.555, 0.45, 0.34, 0.22, 0.1]); w = np.array([0.13, 0.19, 0.228, 0.24, 0.3, 0.352, 0.34, 0.27])
    def hollow(y0):
        def at(u, v):
            zz = 0.83 - 0.75 * v; ww = np.interp(-zz, -z, w)
            return np.stack([(2 * u - 1) * ww, y0 + 0.012 * np.cos((2 * u - 1) * 9), zz], -1)
        return at
    k.add("hollow", outward(sheet(hollow(0.118), 41, 33, 0.018)), DUSK, "body", fuse=False, surface="hair")
    k.add("hollowback", outward(sheet(hollow(0.158), 41, 33, 0.018)), DUSK2, "body", fuse=False, surface="hair")


def add_aurora(k):
    """Bands of light in the hollows: ribbons that wander as the hair does, broad at their middles."""
    st = dict(fuse=False, mirror=True)
    F = [(GREEN, [(0.165, 0.7), (0.178, 0.6), (0.17, 0.5), (0.215, 0.4), (0.268, 0.31), (0.262, 0.21), (0.27, 0.12)], 0.047), (VIOLET, [(0.128, 0.72), (0.142, 0.62), (0.132, 0.52), (0.168, 0.42), (0.216, 0.32), (0.21, 0.2)], 0.04),
         (MINT, [(0.196, 0.6), (0.202, 0.52), (0.238, 0.44), (0.306, 0.35), (0.302, 0.26), (0.305, 0.17)], 0.021)]
    B = [(GREEN, [(0.158, 0.74), (0.164, 0.65), (0.152, 0.55), (0.19, 0.45), (0.236, 0.35), (0.222, 0.24), (0.232, 0.12)], 0.034), (VIOLET, [(0.176, 0.7), (0.19, 0.6), (0.182, 0.51), (0.226, 0.42), (0.274, 0.33), (0.264, 0.22), (0.268, 0.13)], 0.026),
         (VIOLET, [(0.132, 0.6), (0.148, 0.5), (0.182, 0.4), (0.2, 0.31), (0.19, 0.2)], 0.018)]
    for tag, L, y, f in (("fore", F, 0.1, (0, -1, 0)), ("back", B, 0.182, (0, 1, 0))):
        for i, (c, P, w) in enumerate(L):
            n = len(P)
            k.add(f"aurora{tag}{i}", ribbon([(x, y - 0.004 * i * (1 if f[1] < 0 else -1), z) for x, z in P], [0.002] + [w * (0.75 + 0.25 * math.sin(2.4 * j)) for j in range(1, n - 1)] + [0.002], thick=0.012, face=f), c, "body", glow=c, **st)


# ---- the head ------------------------------------------------------------------------------------------------------------------
def add_head(k):
    def mask(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.42 * t ** 1.4; V[:, 1] *= 1 - 0.1 * t
        return V
    k.add("face", ell(H, HR, deform=mask), SKIN, "head", surface="skin")
    k.add("nose", tube([H + (0, -0.0725, 0.0), H + (0, -0.0785, -0.03)], [0.0065, 0.0095]), SKIN, "head", surface="skin")
    p, n = on_ell(H, HR, (0, -0.8, -0.56))
    k.decal(p, n, (0.0205, 0.0095), LIPS, eps=0.004, rings=6, segs=48, outline=polygon([(-1, 0.15), (-0.4, 0.8), (0, 0.5), (0.4, 0.8), (1, 0.15), (0.5, -0.8), (0, -1.0), (-0.5, -0.8)]))
    # shade under the crown and beside the eyes
    k.paint(lambda P: 0.55 * smoothstep(0.045, 0.068, np.abs(P[:, 0])) * (P[:, 2] > 0.77) * (P[:, 1] < 0.02), SKIN2, on=["face"])


def add_crown(k):
    def at(a, z, l=0.012):
        q = np.radians(a); r = np.sqrt(np.clip(1 - ((z - H[2] - 0.012) / 0.112) ** 2, 0.03, 1))
        return np.stack([(HR[0] + l) * r * np.sin(q), H[1] - (HR[1] + l) * r * np.cos(q), z], -1)
    lo = lambda a: np.interp(np.abs(a), [0, 6, 20, 36, 52, 66, 80, 96], [0.888, 0.899, 0.922, 0.92, 0.888, 0.844, 0.812, 0.83])
    hi = lambda a: np.interp(np.abs(a), [0, 20, 40, 60, 80, 96], [0.957, 0.952, 0.955, 0.945, 0.92, 0.9])
    def band(u, v):
        a = -96 + 192 * u; z = lo(a) + (hi(a) - lo(a)) * v
        return at(a, z)
    k.add("crown", outward(sheet(band, 65, 7, 0.013)), CROWN, "head", fuse=False, surface="shell")
    A = np.linspace(-96, 96, 49)
    k.add("crownlip", outward(tube(at(A, lo(A), 0.015), [0.0052] * 49, seg=8, per=1)), CROWN2, "head", fuse=False, surface="shell")
    # its points: the tall one before, two pairs beside it, and barbs that sweep back over the ears
    for i, (a, z, d, L, w, c) in enumerate(((0, 0.93, (0, 0.12, 1), 0.118, 0.018, CROWN), (24, 0.935, (0.3, 0.12, 1), 0.08, 0.0145, CROWN2), (46, 0.935, (0.62, 0.15, 1), 0.112, 0.0175, CROWN),
                                            (68, 0.915, (1, 0.35, 0.62), 0.08, 0.0155, CROWN2), (82, 0.875, (1, 0.5, 0.2), 0.07, 0.015, CROWN), (84, 0.836, (0.85, 0.6, -0.22), 0.056, 0.0135, CROWN2))):
        p = at(np.array(float(a)), np.array(z), 0.012); q = math.radians(a)
        shard(k, f"point{i}", p, d, (math.sin(q) * 0.8, -1, 0.15), L, w, 0.011, c, "head", wide=0.42, mirror=a > 0)
    g = at(np.array(0.0), np.array(0.922), 0.021)
    k.add("gem", hull([g + p for p in ((0, 0.002, 0.024), (0, 0.002, -0.026), (0.0115, 0.002, 0), (-0.0115, 0.002, 0), (0, -0.0085, 0), (0, 0.01, 0))]), GEM, "head", fuse=False, surface="shell")


# ---- the eyes: long and lit from within, a dark lash over them -------------------------------------------------------------------
ALMOND = [(-1.0, -0.34), (-0.68, 0.34), (-0.15, 0.76), (0.4, 0.86), (0.92, 0.78), (0.95, 0.15), (0.62, -0.48), (0.1, -0.8), (-0.55, -0.76)]
ALMOND = [tuple(p[:2]) for p in spline([(*p, 0) for p in ALMOND], per=5, closed=True)]


def eye(u, v):
    r = np.hypot((u + 0.02) / 0.95, (v + 0.05) / 0.85)[:, None]
    a, b = np.clip((r - 0.3) / 0.25, 0, 1), np.clip((r - 0.68) / 0.3, 0, 1)
    return (srgb("#FAFFFF") * (1 - a) + srgb("#9FE2F5") * a) * (1 - b) + srgb("#A88BEC") * b


def aurorelle(src, out):
    k = Kit(src, coat="skin")
    add_gown(k)
    add_body(k)
    add_arms(k)
    add_head(k)
    add_crown(k)
    k.build(voxel=0.0066, smooth=4, band=0.005, wband=0.03)
    # the hair is a mesh of its own, coarser, so that the eyes are cast on the face alone
    add_hair(k)
    add_aurora(k)
    k.build(voxel=0.0098, smooth=4, band=0.005, wband=0.07, name="Hair")
    n = unit(0.45, -0.89, 0.04)
    p = on_ell(H, HR, (0.5, -0.86, 0.05))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        if state in ("Open", "Fierce"):                                                # a lash: heavy above and at the outer corner, nothing below
            for s, (q, m) in zip((1, -1), E):
                k.decal(q + (0.0022 * s, 0, 0.0036), m, (0.0375, 0.0275), INK, eps=0.003, rings=8, segs=72, outline=polygon([(s * u, v) for u, v in ALMOND][::s]))
        lay_eyes(k, state, E, (0.0335, 0.0255), ALMOND, eye, SKIN, INK, rimwide=1.04, shut=1.0, line=0.2, rings=24, segs=72, lift=0.0012)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    aurorelle(*args())
