# Majordomee (No. 2876 of our own, grown from Indeedee; the male) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/majordomee.py -- <the export's Majordomee.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2876-Majordomee.jpg): Indeedee grown tall and slim into a majordomo.
# The ram's curls of the forebear are drawn out into two long purple feelers that rise, dip and roll up into black
# spirals; the round bell of its body has become a tailcoat of purple and black, open over a white waistcoat with a gold
# chain, parted behind from the hips and swept back along the ground to two curled tips; a great collar of white fur; the
# white mask of the face about two large eyes. One white hand is offered, palm up, the other kept behind the back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sheet, cord, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
Fur = sibling("dambarel").Fur
tinted = sibling("raitenko").tinted
share = sibling("carillone").share
eyes_of = sibling("excavabbit").eyes_of
stroke = sibling("somnarna").stroke
ear = sibling("dryadeon").ear

PURPLE, DEEP, LILAC, SLEEVE = "#57325F", "#3A2045", "#74507E", "#3A2545"
BLACK, INK = "#211D27", "#1C1424"
FUR, FURD, MASK = "#D0D0E2", "#A9A6C4", "#D6D8E8"
GOLD, GOLDD = "#E2B848", "#A87A2A"

HC, HR = np.array([0, -0.022, 0.562]), np.array([0.093, 0.090, 0.084])


# ==== the body ================================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.004, 0.375), (0.058, 0.046, 0.07)), MASK, "body")
    b.add("waist", tube([(0, -0.002, 0.36), (0, 0.0, 0.31), (0, 0.004, 0.27)], [0.05, 0.0465, 0.054]), MASK, "body")
    b.add("belly", ell((0, -0.004, 0.232), (0.072, 0.066, 0.056)), MASK, "body")
    b.add("neck", tube([(0, -0.004, 0.41), (0, -0.012, 0.50)], [0.042, 0.044]), MASK, "head")
    # long black legs, heavy at the hip, bent a little, on small round paws
    b.add("thigh", ell((0.047, 0.002, 0.193), (0.044, 0.054, 0.068), rot=(4, -6, 0)), BLACK, "leg{s}", mirror=True)
    b.add("leg", tube([(0.050, -0.008, 0.19), (0.052, -0.012, 0.125), (0.051, 0.010, 0.066), (0.052, 0.006, 0.026)], [0.042, 0.032, 0.0235, 0.0245]), BLACK, "leg{s}", mirror=True)
    b.add("foot", ell((0.053, -0.018, 0.016), (0.025, 0.036, 0.0165)), BLACK, "leg{s}", mirror=True)
    for i, x in enumerate((-0.013, 0.0, 0.013)):
        b.add(f"toe{i}", ell((0.053 + x, -0.045, 0.0125), (0.0085, 0.012, 0.0115), sub=3), BLACK, "leg{s}", mirror=True)
    # the white of the belly comes down between the thighs to a round point
    edge = lambda P: 0.186 + 0.7 * np.clip(np.abs(P[:, 0]) - 0.012, 0, 1) ** 0.9 + 0.09 * smoothstep(0.055, 0.09, np.abs(P[:, 0]))
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.0045), BLACK, on=["belly", "waist", "thigh", "leg"])
    b.paint(lambda P: inside(edge(P) - P[:, 2], 0.0045) * inside(P[:, 1] - 0.0, 0.004), MASK, on=["thigh", "belly"])


def add_head(b):
    b.add("head", ell(HC, HR), PURPLE, "head")
    b.add("muzzle", ell((0, -0.093, 0.521), (0.043, 0.036, 0.029)), PURPLE, "head")
    b.add("jaw", ell((0, -0.055, 0.512), (0.066, 0.052, 0.038)), PURPLE, "head")
    b.add("hornroot", ell((0.046, -0.006, 0.628), (0.032, 0.031, 0.026), rot=(0, 30, 0)), PURPLE, "head", mirror=True)


# ==== the coat ================================================================================================================
# the +X half as a net: down it from the shoulder to the curled tip, across it from the front edge to the seam behind
NET = np.array([
    [(0.030, -0.052, 0.425), (0.060, -0.034, 0.425), (0.071, 0.004, 0.425), (0.050, 0.042, 0.425), (0.000, 0.054, 0.425)],
    [(0.035, -0.052, 0.370), (0.057, -0.034, 0.370), (0.068, 0.002, 0.370), (0.047, 0.042, 0.370), (0.000, 0.054, 0.370)],
    [(0.037, -0.047, 0.312), (0.054, -0.030, 0.312), (0.062, 0.003, 0.312), (0.043, 0.041, 0.312), (0.000, 0.052, 0.312)],
    [(0.064, -0.054, 0.255), (0.088, -0.032, 0.255), (0.098, 0.012, 0.256), (0.068, 0.062, 0.258), (0.000, 0.078, 0.262)],
    [(0.092, -0.034, 0.198), (0.114, -0.004, 0.196), (0.122, 0.044, 0.196), (0.088, 0.096, 0.202), (0.006, 0.112, 0.208)],
    [(0.104, 0.014, 0.132), (0.128, 0.046, 0.130), (0.136, 0.092, 0.132), (0.106, 0.140, 0.140), (0.026, 0.154, 0.148)],
    [(0.100, 0.072, 0.068), (0.124, 0.104, 0.064), (0.134, 0.146, 0.066), (0.112, 0.186, 0.076), (0.050, 0.196, 0.086)],
    [(0.094, 0.140, 0.020), (0.110, 0.160, 0.016), (0.124, 0.190, 0.017), (0.114, 0.220, 0.024), (0.076, 0.232, 0.036)],
    [(0.108, 0.206, 0.012), (0.114, 0.214, 0.010), (0.122, 0.226, 0.011), (0.120, 0.240, 0.016), (0.106, 0.250, 0.022)],
    [(0.122, 0.250, 0.038), (0.127, 0.252, 0.036), (0.132, 0.257, 0.036), (0.132, 0.263, 0.040), (0.128, 0.266, 0.044)],
    [(0.127, 0.258, 0.074), (0.1275, 0.2585, 0.074), (0.128, 0.259, 0.074), (0.1285, 0.2595, 0.074), (0.129, 0.260, 0.074)]])
trail = lambda y: y + 0.38 * np.maximum(y - 0.10, 0)                                               # the train drawn out along the ground
NET[..., 1] = trail(NET[..., 1])
NU, NV = 33, 61
_m = np.stack([spline(NET[:, j], n=NV) for j in range(5)], 1)                                      # NV x 5 x 3
GRID = np.stack([spline(_m[i], n=NU) for i in range(NV)], 0).transpose(1, 0, 2)                    # NU x NV x 3
_du, _dv = np.gradient(GRID, axis=0), np.gradient(GRID, axis=1)
NORM = np.cross(_dv, _du); NORM /= np.maximum(np.linalg.norm(NORM, axis=2, keepdims=True), 1e-9)
if NORM[NU // 2, 12, 0] < 0:
    NORM = -NORM


def on_coat(u, v, l):
    """u across the half coat (0 its front edge, 1 the seam), v down it, both in shares."""
    x, y = np.clip(np.ravel(u), 0, 1) * (NU - 1), np.clip(np.ravel(v), 0, 1) * (NV - 1)
    i, j = np.minimum(x.astype(int), NU - 2), np.minimum(y.astype(int), NV - 2); f, h = (x - i)[:, None], (y - j)[:, None]
    q = lambda G: (G[i, j] * (1 - f) + G[i + 1, j] * f) * (1 - h) + (G[i, j + 1] * (1 - f) + G[i + 1, j + 1] * f) * h
    return q(GRID) + q(NORM) * np.ravel(np.broadcast_to(l, np.shape(u)))[:, None]


def add_coat(b):
    V, F = sheet(lambda u, v: GRID, NU, NV, 0.011)
    n = NU * NV; same = ((V[:n] - V[n:]) * NORM.reshape(-1, 3)).sum() > 0                          # which half of the points looks out
    v = np.tile(np.linspace(0, 1, NV), NU); outer = ramp(v, [(0, PURPLE), (0.8, PURPLE), (1, LILAC)]); lining = ramp(v, [(0, DEEP), (1, DEEP)])
    b.add("coat", outward((V, F)), None, "body", tint=np.vstack([outer, lining] if same else [lining, outer]), fuse=False, mirror=True, surface="cloth")
    st = dict(fuse=False, mirror=True, surface="cloth")
    # the black lapel down each front edge, the long black panel from the hip to the hem, a flame of purple left at the tip
    b.add("lapel", cutout(on_coat, [(0.012, 0.0), (0.26, 0.0), (0.25, 0.075), (0.17, 0.15), (0.012, 0.2)], 0.0085, 0.006, 0.05), BLACK, "body", **st)
    P = [(0.30, 0.262), (0.40, 0.34), (0.56, 0.44), (0.70, 0.55), (0.80, 0.66), (0.86, 0.755), (0.70, 0.735), (0.60, 0.70), (0.52, 0.775), (0.42, 0.735), (0.30, 0.79), (0.02, 0.80), (0.02, 0.67), (0.05, 0.56), (0.13, 0.44), (0.21, 0.35)]
    b.add("panel", cutout(on_coat, P, 0.0085, 0.006, 0.04), BLACK, "body", **st)
    # a second small curl beside each tip
    b.add("curl", lick([(x, trail(y), z) for x, y, z in ((0.100, 0.196, 0.030), (0.094, 0.226, 0.034), (0.092, 0.244, 0.052), (0.096, 0.246, 0.076))], [0.015, 0.0145, 0.010, 0.0015], (0, 0.5, 0.8), 0.6), PURPLE, "body", **st)


# ==== the waistcoat ===========================================================================================================
def add_vest(b, tree):
    from mathutils import Vector
    def at(x, z, l):
        R = []
        for a, c, h in zip(np.ravel(x), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(x)))):
            t = tree.ray_cast(Vector((a, -0.4, c)), Vector((0, 1.0, 0))); R.append(np.array(t[0]) + (0, -h, 0) if t[0] is not None else np.array([a, -0.02, c]))
        return np.array(R)
    st = dict(fuse=False, surface="cloth"); K = lambda n, O, f=0.012: b.add(n, cutout(at, O, 0.0032, 0.006, f), BLACK, "body", **st)
    K("vee", [(-0.046, 0.400), (0, 0.342), (0.046, 0.400), (0.046, 0.374), (0, 0.318), (-0.046, 0.374)])
    K("seam", [(-0.0022, 0.325), (0.0022, 0.325), (0.0022, 0.262), (-0.0022, 0.262)])
    b.add("button", ell(at([0.013], [0.322], 0.002)[0], (0.0065, 0.004, 0.009), sub=3), BLACK, "body", **st)
    for s in (1, -1):                                                                              # the waistcoat's two points, edged in black
        K(f"hem{s}", [(s * x, z) for x, z in ((0.001, 0.281), (0.024, 0.243), (0.062, 0.268), (0.064, 0.250), (0.024, 0.222), (0.001, 0.259))])
        b.add(f"stud{s}", ell(at([0.041 * s], [0.302], 0.020)[0], (0.0125, 0.0095, 0.0125), sub=3), GOLD, "body", fuse=False, surface="metal")
    x = np.array([-0.038, -0.024, -0.009, 0.009, 0.024, 0.038]); z = 0.298 - 0.024 * (1 - (x / 0.041) ** 2)
    L = at(x, z, 0.0085)
    for i, s in enumerate(cord(L, 0.0082, strands=2, turns=5, seg=7, per=5)):
        b.add(f"chain{i}", s, (GOLD, GOLDD)[i], "body", fuse=False, surface="metal")


# ==== the collar of fur =======================================================================================================
def add_collar(b):
    # one ring of soft masses, heaviest behind, meeting before the breast in a point
    n = 12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; s, c = math.sin(a), -math.cos(a)
        back = (c + 1) / 2; r = 0.044 + 0.006 * back
        b.add(f"ruff{i}", ell((s * 0.082, 0.012 + c * (0.064 + 0.004 * back), 0.438 + 0.012 * back), (r, r, r * 1.2), sub=3), FUR, "body")
    b.add("breast", ell((0.030, -0.066, 0.424), (0.044, 0.034, 0.052), rot=(-6, 24, 0)), FUR, "body", mirror=True)
    b.add("point", tube([(0, -0.068, 0.415), (0, -0.068, 0.380), (0, -0.060, 0.352)], [0.036, 0.023, 0.005]), FUR, "body")
    b.paint(lambda P: inside(P[:, 2] - 0.402, 0.02) * inside(-P[:, 1] - 0.02, 0.02), "#C2BAD2")
    # broad locks that lie on it and lift only at their tips: along the lower edge, over the shoulders, a few up behind
    fur = Fur(b, b.skin(0.0068, 6)); LIT, MID = [(0, "#D2D2E3"), (0.6, "#D5D6E6"), (1, "#D9DBE9")], [(0, "#CAC8DC"), (0.7, "#C6C4DA"), (1, "#CFCEE0")]
    at = lambda a, z, r=0.14: np.array([math.sin(math.radians(a)) * r, 0.010 - math.cos(math.radians(a)) * r * 0.95, z])
    for s in (1, -1):
        for i, (a, z, L, w) in enumerate(((36, 0.420, 0.054, 0.042), (55, 0.420, 0.060, 0.042), (78, 0.420, 0.062, 0.043), (102, 0.422, 0.062, 0.043), (126, 0.424, 0.062, 0.043), (150, 0.424, 0.064, 0.043), (171, 0.420, 0.066, 0.040))):
            q = math.radians(a) * s; fur.tuft("lock", at(a * s, z + 0.010 * (i % 2)), (math.cos(q) * 0.45 * s, math.sin(q) * 0.45 * s, -1), L * (1.12 if i % 2 else 0.95), w * 1.35, MID if i % 2 else LIT, "body", flick=0.012, thick=0.22, stem=0.7)
        for i, (a, z, L) in enumerate(((88, 0.462, 0.050), (138, 0.462, 0.050))):
            q = math.radians(a) * s; fur.tuft("mid", at(a * s, z), (math.cos(q) * 0.8 * s, math.sin(q) * 0.8 * s, -0.7), L, 0.036, LIT, "body", flick=0.014, thick=0.34, stem=0.6)
        for i, (a, z, L) in enumerate(((72, 0.474, 0.040), (112, 0.478, 0.042), (156, 0.478, 0.042))):
            q = math.radians(a) * s; p = at(a * s, z, 0.095); o = np.array([math.sin(q), -math.cos(q), 0]); d = unit(*(o * 0.75 + np.array([math.cos(q) * 0.5 * s, math.sin(q) * 0.5 * s, 0.5])))
            b.add(f"up{i}{s}", lick([p - d * 0.03, p, p + d * L * 0.6, p + d * L], [0.017, 0.018, 0.0105, 0.0015], o, 0.6), "#D2D2E3", "body", fuse=False, surface="fur")


# ==== the face ================================================================================================================
def add_face(b, tree):
    from mathutils import Vector
    def at(u, v, l):
        """u: metres round the head from the front toward +X; v: height."""
        R = []
        for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
            q = a / 0.092; d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([0, -0.02, z]); t = tree.ray_cast(Vector(o + d * 0.3), Vector(-d)); R.append(np.array(t[0]) + np.array(t[1]) * h)
        return np.array(R)
    half = [(0.008, 0.538), (0.016, 0.556), (0.023, 0.578), (0.036, 0.598), (0.058, 0.608), (0.080, 0.602), (0.096, 0.584), (0.102, 0.560), (0.098, 0.540), (0.086, 0.524), (0.060, 0.517), (0.078, 0.506), (0.074, 0.494), (0.05, 0.484)]
    O = [(0, 0.532)] + half + [(0, 0.482)] + [(-u, v) for u, v in half[::-1]]
    b.add("mask", cutout(at, O, 0.0030, 0.006, 0.011), MASK, "head", fuse=False, surface="fur")
    for s in (1, -1):
        b.add(f"brow{s}", cutout(at, [(s * (0.036 + 0.0085 * math.cos(t) + 0.004 * math.sin(t)), 0.592 + 0.0085 * math.sin(t) - 0.003 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0048, 0.006, 0.01), DEEP, "head", fuse=False, surface="fur")
    b.add("nose", cutout(at, [(-0.0125, 0.5345), (0, 0.537), (0.0125, 0.5345), (0.005, 0.524), (0, 0.522), (-0.005, 0.524)], 0.0062, 0.008, 0.01), INK, "head", fuse=False, surface="skin")
    b.add("mouth", cutout(at, stroke([(-0.026, 0.5105), (-0.013, 0.5045), (0, 0.5085), (0.013, 0.5045), (0.026, 0.5105)], 0.0040), 0.0042, 0.006, 0.008), INK, "head", fuse=False, surface="skin")
    return at


def add_feelers(b):
    """Up off the crown, out and back in a long dip, then rolled up into a black spiral."""
    L = [(0.036, -0.010, 0.622), (0.052, -0.006, 0.664), (0.078, 0.006, 0.686), (0.106, 0.026, 0.672), (0.132, 0.048, 0.648), (0.160, 0.068, 0.640), (0.186, 0.082, 0.652)]
    c = np.array([0.178, 0.080, 0.694]); e = unit(0.95, 0.30, 0); a = np.radians(np.linspace(-52, 300, 12)); r = np.linspace(0.043, 0.011, 12)
    L += [tuple(c + (e * math.cos(q) + np.array([0, 0, 1.0]) * math.sin(q)) * w) for q, w in zip(a, r)]
    R = [0.027, 0.0265, 0.0255, 0.0245, 0.0235, 0.0225, 0.0205] + list(np.linspace(0.0185, 0.0075, 12))
    P, K, H = srgb(PURPLE), srgb(BLACK), srgb(LILAC)
    def colour(t, q):
        C = np.where((t > 0.485 + 0.05 * np.cos(q * 2 * math.pi))[:, None], K, P); lit = np.exp(-(((q + 0.5) % 1 - 0.5) / 0.09) ** 2)[:, None] * 0.0
        return C + (H - C) * lit
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); tinted(b, f"feeler{s}", np.array(L) * m, R, colour, "head", seg=14, n=96, surface="skin")


def add_ears(b):
    F, D, B = srgb(PURPLE), srgb(DEEP), srgb(PURPLE)
    ear(b, [(0.078, -0.004, 0.570), (0.108, 0.002, 0.582), (0.140, 0.008, 0.594), (0.172, 0.012, 0.598)], [(0, 0.011), (0.25, 0.023), (0.5, 0.027), (0.78, 0.018), (1, 0.001)], (0.12, -0.9, 0.1), 0.5,
        lambda a, t: np.where((np.abs(a) < 0.62)[:, None], D, F), lambda a, t: np.tile(B, (len(a), 1)), bone="head", nu=23, nv=25, thick=0.010)


# ==== the arms ================================================================================================================
def add_arms(b):
    A = {-1: [(-0.056, 0.004, 0.402), (-0.096, 0.006, 0.352), (-0.114, -0.030, 0.328), (-0.128, -0.078, 0.340)], 1: [(0.056, 0.004, 0.402), (0.108, 0.022, 0.356), (0.112, 0.048, 0.330), (0.080, 0.084, 0.316)]}
    for s, side in ((1, "R"), (-1, "L")):
        P = A[s]; b.add("sleeve" + side, tube(P, [0.031, 0.0265, 0.0245, 0.021]), SLEEVE, "arm" + side)
        w, d = np.array(P[-1], float), unit(*(np.array(P[-1]) - np.array(P[-2]))); x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(x, d)
        for i in range(6):                                                                         # the cuff of fur
            q = i * math.pi / 3 + 0.3; b.add(f"cuff{side}{i}", ell(w + d * 0.004 + (x * math.cos(q) + y * math.sin(q)) * 0.0155, (0.0175, 0.0175, 0.0175), sub=3), FUR, "arm" + side)
        if s < 0:                                                                                  # the hand held out, palm up, its thumb raised
            f = unit(-0.42, -0.90, 0.10); h = unit(*np.cross(f, (0, 0, 1.0))); b.add("palm", tube([w + d * 0.012, w + f * 0.030, w + f * 0.050], [0.015, 0.0185, 0.0175]), MASK, "armL")
            for i, (o, l) in enumerate(((-0.0145, 0.040), (0.0, 0.047), (0.0145, 0.040))):
                p = w + f * 0.050 + h * o; b.add(f"finger{i}", tube([p, p + f * l * 0.55 + (0, 0, -0.001), p + f * l + (0, 0, 0.008)], [0.0098, 0.0094, 0.0078], seg=10, per=4), MASK, "armL", fuse=False)
            p = w + f * 0.028 - h * 0.012; b.add("thumb", tube([p, p + f * 0.012 - h * 0.010 + (0, 0, 0.018), p + f * 0.022 - h * 0.012 + (0, 0, 0.034)], [0.0105, 0.0098, 0.0078], seg=10, per=4), MASK, "armL", fuse=False)
        else:
            b.add("fist", ell(w + d * 0.032 + (0, 0.004, -0.004), (0.022, 0.017, 0.019)), MASK, "armR")
    b.build(voxel=0.0055, smooth=4, band=0.005, wband=0.02, name="arms")


OUT = [(-1.0, -0.42), (-0.86, 0.10), (-0.5, 0.62), (0.0, 0.86), (0.5, 0.80), (0.86, 0.52), (1.0, 0.18), (0.88, -0.42), (0.5, -0.84), (0.0, -0.98), (-0.55, -0.90)]
IRIS = [(0.04 + 0.66 * math.cos(t), -0.06 + 0.90 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]


def iris(u, v):
    C = ramp((v + 1.0) / 1.85, [(0, "#8FDCEB"), (0.30, "#7FC4E6"), (0.52, "#C07FCB"), (0.66, "#6E6BA6"), (1, "#474676")]); r = np.hypot((u - 0.04) / 0.30, (v + 0.02) / 0.46)
    C[r < 1] = srgb("#3A3764")
    return C


def majordomee(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0058)
    add_vest(b, tree); face = add_face(b, tree); add_feelers(b); add_ears(b); add_coat(b)
    parts = [p for p in k.parts if not p["fuse"]]
    def weigh(P, W, bi):                                                                           # the leg's joint lies at the shin: the thigh goes with the body
        up = smoothstep(0.10, 0.20, P[:, 2])
        for s in "LR":
            w = W[:, bi["leg" + s]].copy(); W[:, bi["leg" + s]] = w * (1 - up); W[:, bi["body"]] += w * up
        return W
    k.weigh = weigh
    ob = b.build(voxel=0.0055, smooth=4, band=0.005, wband=0.035)
    tail = lambda V: 0.55 * smoothstep(0.20, 0.03, V[:, 2])
    share(b, ob, parts, ("coat", "panel", "curl"), {"tail": tail, "body": lambda V: 1 - tail(V)})
    add_collar(b); b.build(voxel=0.0068, smooth=6, band=0.006, wband=0.03, name="collar")
    add_arms(b)
    GL = [[(-0.30 + 0.19 * math.cos(t), 0.36 + 0.24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], [(0.30 + 0.10 * math.cos(t), -0.44 + 0.13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]]
    p = face([0.0545], [0.557], 0.0)[0]
    eyes_of(b, tree, p, unit(0.55, -0.83, 0.02), (0.0325, 0.0262), OUT, [(None, "#E6E8F2", None), (IRIS, iris, None), (GL[0], "#FFFFFF", None), (GL[1], "#FFFFFF", None)], INK, brow=(0.42, 0.42), rim=1.10, base=0.0018,
            lashes=([(-1.12, -0.05), (-0.62, 0.66), (0.0, 0.98), (0.62, 0.86), (1.05, 0.46), (1.46, 0.62)], 0.0085))
    k.export(out)


if __name__ == "__main__":
    majordomee(*args())
