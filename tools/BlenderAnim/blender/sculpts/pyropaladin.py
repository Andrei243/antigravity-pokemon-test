# Pyropaladin (No. 2936 of our own, grown from Armarouge) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyropaladin.py -- <the export's Pyropaladin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2936-Pyropaladin.jpg): Armarouge grown into a paladin: crimson plate
# edged in gold, a great helm with a slit of a visor and violet eyes under a branching golden crest with a flame behind it,
# great round pauldrons, a breastplate with a burning gem, a belt and a skirt of plates, golden knees, clawed feet; the
# cannons of both arms become one long one on its right arm (-X), and on the other forearm a shield as long as its leg,
# red with a golden spire; and down its back from shoulder to shin a mantle of flame.
# To be imported: brush (the outline of a line of varying width), sheen (three tones of metal by the light), gild (an
# outline laid on a surface twice, a rim of gold round a field of colour), claw, mantle's way (flame as one great closed
# mass under broad waved locks).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, axes, outward, boxy, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
normals = sibling("atlascross").normals
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on
swell = sibling("bossquawk").swell
ease = sibling("aurelias").ease

RED = ("#4A151E", "#762530", "#9C3843")
GOLD = ("#6E4E1C", "#AE8936", "#DDBC6C")
SUIT, SUITLT, DARK = "#331A20", "#4A252C", "#1D0E12"
FIRE, FIRELT, FIREDK, FIRERED = "#FB9A3C", "#FFD36A", "#F27A2A", "#E0581F"
LIT = "#FFB050"
VIOLET, VIOLETLT = "#C83CE0", "#F6B4FF"


# --- shared with the lot -------------------------------------------------------------------------------------------------------
def brush(P, w, prof=(0.25, 1.0, 0.8, 0.08), n=None):
    """The outline of a line of varying width through (u, v) points: w its half width at the widest, prof its shape along it."""
    P = np.array(P, float)
    if n:
        P = spline([(*p, 0) for p in P], n=n)[:, :2]
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); W = w * np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(prof)), prof)
    return [tuple(p + q * h) for p, q, h in zip(P, N, W)] + [tuple(p - q * h) for p, q, h in list(zip(P, N, W))[::-1]]


def sheen(V, F, tones, way=(0.32, -0.5, 0.8)):
    """Metal in three tones by how each point's skin looks at the light, with a band of glare."""
    q = normals(np.asarray(V, float), F) @ unit(*way); C = ramp(q, [(-0.75, tones[0]), (0.0, tones[1]), (0.55, tones[1]), (0.95, tones[2])])
    return C + (srgb(tones[2]) - C) * (0.45 * np.exp(-((q - 0.42) / 0.07) ** 2))[:, None]


def metal(b, name, shape, tones, bone, **kw):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=sheen(V, F, tones), fuse=False, **{"surface": "metal", **kw})


def shrink(O, by):
    """An outline drawn in by a distance along its corners' own bisectors."""
    P = np.array(O, float); a = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); s = 1 if a > 0 else -1; Q = []
    for i in range(len(P)):
        e, f = P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]; e, f = e / max(np.linalg.norm(e), 1e-9), f / max(np.linalg.norm(f), 1e-9); m = np.array([-e[1], e[0]]) + np.array([-f[1], f[0]]); m = m / max(np.linalg.norm(m), 1e-9); k = max(m @ np.array([-e[1], e[0]]), 0.45)
        Q.append(P[i] + m * s * by / k)
    return [tuple(q) for q in Q]


def gild(b, name, at, O, rim, bone, field=RED, edge=GOLD, lift=0.004, sunk=0.012, fine=0.035, **kw):
    """A plate with a raised rim: the outline in the rim's metal, drawn in by rim and laid over it in the field's."""
    metal(b, name + "e", cutout(at, O, lift + 0.003, sunk, fine), edge, bone, **kw); metal(b, name + "f", cutout(at, shrink(O, rim), lift + 0.0052, sunk, fine), field, bone, **kw)


def hem(at, A, lo, hi, lift, thick, rows=4):
    """A clean band on a surface: at every station of A it reaches from lo to hi (numbers or one a station), its two edges
    drawn in, so that a waved or pointed hem has no triangles to wrinkle. A closed piece, its ends shut."""
    A = np.asarray(A, float); n = len(A); lo, hi = np.broadcast_to(lo, n), np.broadcast_to(hi, n); s = np.linspace(0, 1, rows); Z = lo[:, None] + (hi - lo)[:, None] * s[None]; a = np.repeat(A[:, None], rows, 1); up = np.where((s == 0) | (s == 1), lift - thick * 0.35, lift)[None] * np.ones_like(Z)
    R = np.concatenate([at(a, Z, up), at(a, Z, np.full_like(Z, lift - thick))[:, ::-1]], 1); m = 2 * rows
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    return outward((R.reshape(-1, 3), F))


def claw(P, w, h=1.0, up=(0, 0, 1.0)):
    """A horned claw along P, broad at its root."""
    V, F = tube(P, [w, w * 0.9, w * 0.55, 0.001][: len(P)] if len(P) == 4 else [w, w * 0.7, 0.001], seg=9, per=4); return V, F


# ==== the body: a dark frame in plate ==========================================================================================
SHO = np.array([0.205, 0.004, 0.86])
LEG = [np.array(p) for p in ((0.088, 0.0, 0.555), (0.13, -0.022, 0.365), (0.156, 0.018, 0.12), (0.163, -0.02, 0.04))]
ELR, WRR = np.array([0.272, 0.012, 0.662]), np.array([0.286, -0.075, 0.545])
ELL_, MUZ = np.array([-0.262, 0.0, 0.69]), np.array([-0.415, -0.285, 0.36])


def add_body(b):
    B = lambda n, c, r, col, bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    B("chest", (0, -0.012, 0.79), (0.14, 0.112, 0.12), RED[1], deform=boxy(2.5)); B("upper", (0, 0.01, 0.862), (0.15, 0.085, 0.055), RED[1])
    B("waist", (0, 0.0, 0.645), (0.098, 0.08, 0.08), SUIT); B("pelvis", (0, 0.004, 0.555), (0.118, 0.09, 0.07), SUIT)
    b.add("neck", tube([(0, 0.004, 0.88), (0, -0.008, 0.95)], [0.062, 0.056]), DARK, "head")
    b.add("arm", tube([SHO, (SHO + ELR) / 2 + (0.006, 0, 0), ELR], [0.066, 0.06, 0.05]), RED[1], "armR"); b.add("fore", tube([ELR, WRR], [0.046, 0.044]), RED[1], "armR")
    m = np.array([-1, 1, 1.0]); b.add("armL", tube([SHO * m, (SHO * m + ELL_) / 2 - (0.006, 0, 0), ELL_], [0.066, 0.06, 0.05]), RED[1], "armL")
    b.add("thigh", tube([LEG[0], (LEG[0] + LEG[1]) / 2 + (0.004, 0.004, 0), LEG[1]], [0.085, 0.08, 0.06]), RED[1], "leg{s}", mirror=True)
    b.add("shin", tube([LEG[1], LEG[1] * 0.68 + LEG[2] * 0.32 + (0.002, 0.016, 0), LEG[2]], [0.058, 0.068, 0.045]), RED[1], "leg{s}", mirror=True)
    b.add("foot", ell((0.165, -0.032, 0.04), (0.05, 0.082, 0.042), deform=boxy(2.3)), RED[1], "leg{s}", mirror=True)
    # light and shade on the red, the dark of the joints
    b.paint(lambda P: 0.7 * smoothstep(0.03, 0.11, P[:, 1]), RED[0], on=["chest", "thigh", "shin", "arm", "upper"])
    b.paint(lambda P: 0.45 * inside(np.abs(P[:, 0] - np.interp(P[:, 2], [0.1, 0.36, 0.55], [0.176, 0.152, 0.11])) - 0.013, 0.012) * (P[:, 1] < 0), RED[2], on=["thigh", "shin"])
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.352) - 0.03, 0.006) * (P[:, 1] > -0.03) * (P[:, 2] < 0.45), SUIT, on=["thigh", "shin"])
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.668) - 0.03, 0.006) * (np.abs(P[:, 0]) > 0.2), SUIT, on=["arm", "fore"])


def add_breast(b, tree):
    """The breastplate's gold and its burning gem, the ribs of plate under it, the collar."""
    at = cast_on(tree, (0, -1, 0.0)); both = lambda O: [(-u, v) for u, v in O]
    G = lambda n, O, l=0.004, t=GOLD: metal(b, n, cutout(at, O, l, 0.01, 0.03), t, "body")
    pair = lambda n, O, l=0.004, t=GOLD: (G(n + "r", O, l, t), G(n + "l", both(O), l, t))
    # its lower edge, an arch that drops to the flanks, and two chevrons below
    G("arch", brush([(-0.128, 0.7), (-0.09, 0.722), (-0.045, 0.748), (0, 0.757), (0.045, 0.748), (0.09, 0.722), (0.128, 0.7)], 0.0085, (1, 1, 1), 21), 0.008)
    G("abdomen", [(-0.075, 0.735), (0, 0.755), (0.075, 0.735), (0.07, 0.655), (0.05, 0.605), (-0.05, 0.605), (-0.07, 0.655)], 0.004, RED)
    for i, z in enumerate((0.7, 0.652)):
        G(f"chev{i}", [(-0.066, z + 0.03), (0, z), (0.066, z + 0.03), (0.066, z + 0.016), (0, z - 0.015), (-0.066, z + 0.016)], 0.009)
    # the brace about the gem: up to the collar, flames to either side
    pair("brace", [(0.0, 0.848), (0.012, 0.862), (0.04, 0.884), (0.044, 0.874), (0.021, 0.848), (0.019, 0.835), (0.03, 0.822), (0.05, 0.83), (0.066, 0.852), (0.064, 0.828), (0.082, 0.842), (0.07, 0.812), (0.044, 0.801), (0.026, 0.79), (0.03, 0.774), (0.05, 0.77), (0.032, 0.758), (0.012, 0.766), (0, 0.756), (0, 0.774), (0.011, 0.798), (0, 0.824)], 0.007)
    V, F = hull([at([x], [z], [l])[0] for x, z, l in ((0, 0.83, 0.004), (0.017, 0.8, 0.004), (0, 0.766, 0.004), (-0.017, 0.8, 0.004), (0, 0.8, 0.018))]); b.add("gem", (V, F), "#FFA24A", "body", fuse=False, glow=LIT)
    V, F = hull([at([x], [z], [l])[0] for x, z, l in ((0, 0.814, 0.014), (0.008, 0.8, 0.014), (0, 0.783, 0.014), (-0.008, 0.8, 0.014), (0, 0.8, 0.0205))]); b.add("gemlit", (V, F), "#FFE7A6", "body", fuse=False, glow=LIT)
    for s in (1, -1):
        for j, (L, w) in enumerate((([(0.035, 0.775), (0.06, 0.768), (0.085, 0.776), (0.1, 0.796), (0.096, 0.815)], 0.0075), ([(0.06, 0.77), (0.088, 0.758), (0.112, 0.765), (0.122, 0.785)], 0.0065), ([(0.085, 0.776), (0.08, 0.79), (0.086, 0.803)], 0.0045))):
            b.add(f"flame{s}{j}", cutout(at, brush([(s * u, v) for u, v in L], w, (0.3, 1, 0.8, 0.05), 11), 0.0055, 0.008, 0.03), "#F58A34", "body", fuse=False, glow=LIT)
    # the gorget: a plate at the throat and a turned-up collar round the neck
    gild(b, "gorget", at, [(-0.05, 0.915), (0.05, 0.915), (0.038, 0.862), (0, 0.85), (-0.038, 0.862)], 0.007, "body", lift=0.008)
    def ring(a, v, l):
        a, v, l = np.radians(np.asarray(a, float) * 1000), np.asarray(v, float), np.asarray(l, float); r = 0.074 + 0.3 * (v - 0.885) + l; return np.stack([r * 1.12 * np.sin(a), 0.004 - r * np.cos(a), v], -1)
    for s in (1, -1):
        O = [(s * a / 1000, z) for a, z in ((24, 0.885), (28, 0.918), (45, 0.946), (75, 0.968), (120, 0.982), (180, 0.985), (180, 0.875), (90, 0.875), (40, 0.878))]
        metal(b, f"collare{s}", cutout(ring, O, 0.004, 0.01, 0.02), GOLD, "body"); metal(b, f"collarf{s}", cutout(ring, [(a, min(z, max(z - 0.011, 0.879))) for a, z in O], 0.0062, 0.0145, 0.02), RED, "body")


# ==== the skirt of plates ======================================================================================================
def skirt(a, z, l):
    """The cone the skirt hangs on: a thousandths of a degree round from the front, a height, a lift."""
    a, z, l = np.radians(np.asarray(a, float) * 1000), np.asarray(z, float), np.asarray(l, float); r = 0.112 + 0.42 * np.clip(0.592 - z, 0, 1) - 0.35 * np.clip(0.592 - z, 0, 1) ** 2 + l; return np.stack([r * 1.16 * np.sin(a), 0.004 - r * 0.98 * np.cos(a), z], -1)


def add_skirt(b):
    q = lambda P, s=1: [(s * a / 1000, z) for a, z in P]
    for s in (1, -1):
        gild(b, f"hip{s}", skirt, q([(34, 0.592), (40, 0.5), (52, 0.445), (74, 0.415), (100, 0.41), (112, 0.45), (114, 0.592)], s), 0.0075, "body", lift=0.008, fine=0.028)
        for j, (L, w) in enumerate((([(52, 0.575), (66, 0.57), (74, 0.545), (68, 0.522), (58, 0.52)], 0.0065), ([(70, 0.56), (84, 0.545), (90, 0.515), (80, 0.488), (66, 0.487)], 0.0075), ([(88, 0.53), (98, 0.505), (98, 0.47), (86, 0.45)], 0.0065))):
            P = [(s * a / 1000, z) for a, z in L]; b.add(f"hipflame{s}{j}", cutout(skirt, brush(P, w * 0.95, (0.4, 1, 0.85, 0.08), 11), 0.0155, 0.004, 0.03), "#F07F30", "body", fuse=False, glow=LIT)
        gild(b, f"strip{s}", skirt, q([(11, 0.585), (29, 0.585), (28, 0.44), (20, 0.405), (12.5, 0.415)], s), 0.006, "body", lift=0.001, fine=0.03)
        gild(b, f"rear{s}", skirt, q([(122, 0.592), (128, 0.43), (150, 0.4), (178, 0.42), (178, 0.592)], s), 0.007, "body", lift=0.002, fine=0.03)
    gild(b, "tab", skirt, q([(-12, 0.585), (12, 0.585), (12.5, 0.415), (0, 0.345), (-12.5, 0.415)]), 0.0068, "body", lift=0.007, fine=0.03)
    metal(b, "tabtip", cutout(skirt, q([(0, 0.4), (1.6, 0.385), (5.5, 0.4), (4.5, 0.38), (0, 0.355), (-4.5, 0.38), (-5.5, 0.4), (-1.6, 0.385)]), 0.014, 0.008, 0.03), GOLD, "body")
    # the belt, its studs, the buckle with its flame and the heart that hangs from it
    V, F = lathe((0, 0.004, 0.572), (0, 0, 1), [(0, 0), (0.118, 0), (0.126, 0.004), (0.126, 0.009), (0.119, 0.01), (0.119, 0.034), (0.126, 0.035), (0.126, 0.04), (0.118, 0.044), (0, 0.044)], seg=44); V = (V - (0, 0.004, 0)) * (1.12, 0.96, 1) + (0, 0.004, 0); z = V[:, 2] - 0.572
    C = sheen(V, F, GOLD); mid = (z > 0.0095) & (z < 0.0345); C[mid] = sheen(V, F, ("#3A1218", "#6A222C", "#8E3842"))[mid]; b.add("belt", (V, F), None, "body", tint=C, fuse=False, surface="metal")
    for a in (28, 44, 60, 76, -28, -44, -60, -76):
        t = math.radians(a); p = np.array([0.1335 * math.sin(t), 0.004 - 0.1145 * math.cos(t), 0.594]); metal(b, f"stud{a}", ell(p, (0.0075,) * 3, sub=2), GOLD, "body")
    Z = lambda P: q(P)
    gild(b, "heart", skirt, Z([(-14, 0.57), (14, 0.57), (15, 0.53), (0, 0.462), (-15, 0.53)]), 0.0068, "body", lift=0.013, fine=0.03)
    b.add("heartfire", cutout(skirt, Z([(0, 0.488), (6.5, 0.526), (7, 0.552), (3, 0.538), (0, 0.55), (-3, 0.538), (-7, 0.552), (-6.5, 0.526)]), 0.022, 0.006, 0.03), "#F58A34", "body", fuse=False, glow=LIT)
    gild(b, "buckle", skirt, Z([(-7, 0.627), (7, 0.627), (16, 0.605), (16, 0.58), (0, 0.548), (-16, 0.58), (-16, 0.605)]), 0.0075, "body", lift=0.018, fine=0.03)
    b.add("bucklefire", cutout(skirt, Z([(0, 0.568), (6, 0.584), (7.5, 0.603), (3.5, 0.596), (0, 0.617), (-3.5, 0.596), (-7.5, 0.603), (-6, 0.584)]), 0.027, 0.006, 0.03), "#FFAE58", "body", fuse=False, glow=LIT)


# ==== the pauldrons ============================================================================================================
PC, PR = np.array([0.226, 0.004, 0.862]), np.array([0.104, 0.112, 0.1])


def add_pauldrons(b):
    def on(a, t, l):
        """Its shell: a degrees round from straight out (+: to the front), t degrees up."""
        a, t, l = np.radians(np.asarray(a, float) * 1000), np.radians(np.asarray(t, float) * 1000), np.asarray(l, float); d = np.stack([np.cos(t) * np.cos(a), -np.cos(t) * np.sin(a), np.sin(t)], -1); r = PR + l[..., None] + 0.012 * np.clip(-t, 0, 1)[..., None]; return PC + d * r
    q = lambda P: [(a / 1000, t / 1000) for a, t in P]; pair = lambda n, sh, tones, **kw: metal(b, n, sh, tones, "body", mirror=True, **kw)
    pair("pauldron", ell(PC, PR, sub=4), RED)
    # its golden hem, three waves with points between them
    A = np.arange(-150, 151, 5.0); f = np.abs(((A + 150) / 50 + 0.5) % 1 - 0.5) * 2
    pair("hem", hem(on, A / 1000, -0.026, (-7 + 22 * np.clip((0.45 - f) / 0.45, 0, 1) ** 1.6) / 1000, 0.0075, 0.016), GOLD); pair("lip", hem(on, np.arange(-152, 153, 8.0) / 1000, -0.031, -0.02, 0.0125, 0.02), GOLD)
    # two lames under it, on the arm
    for s, bone, e in ((1, "armR", ELR), (-1, "armL", ELL_ * (-1, 1, 1))):
        for i, (t, r) in enumerate(((0.36, 0.079), (0.56, 0.073))):
            p = SHO + (e - SHO) * t; d = unit(*(e - SHO)); shp = lathe(p, d, [(0, -0.026), (r * 0.94, -0.026), (r, 0.006), (r * 1.05, 0.007), (r * 1.06, 0.017), (r * 0.98, 0.0175), (0, 0.0175)], seg=26); V, F = shp; h = (V - p) @ d; C = sheen(V, F, RED); C[h > 0.0065] = sheen(V, F, GOLD)[h > 0.0065]
            b.add(f"lame{s}{i}", (V * (s, 1, 1), F if s > 0 else [f[::-1] for f in F]), None, bone, tint=C, fuse=False, surface="metal")
    # the golden arc that stands beside the neck, from the medallion over the shoulder and down behind
    t = np.linspace(-0.35, math.pi * 0.98, 26); R = np.array([[0.13 + 0.026 * math.sin(a), -0.002 - 0.12 * math.cos(a), 0.845 + 0.152 * math.sin(a)] for a in t]); n_ = np.stack([0 * t + 0.35, -np.cos(t), np.sin(t)], 1); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); w = 0.034 * np.interp(t, [-0.35, 0.3, 2.6, 3.1], [0.55, 1, 1, 0.5])
    V, F = [], []; T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, n_)
    for i in range(26):
        for u, h in ((-1, 0), (-0.8, 0.008), (0.8, 0.008), (1, 0), (0.7, -0.006), (-0.7, -0.006)):
            V.append(R[i] + S[i] * w[i] * u + n_[i] * h)
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(25) for j in range(6)] + [list(range(6))[::-1], [150 + j for j in range(6)]]; pair("arc", (np.array(V), F), GOLD)
    # the medallion that pins it, a flame in it
    c, d = np.array([0.118, -0.128, 0.806]), unit(0.22, -0.97, 0.12); V, F = lathe(c - d * 0.03, d, [(0, 0), (0.044, 0), (0.046, 0.028), (0.04, 0.036), (0.031, 0.036), (0.03, 0.031), (0, 0.031)], seg=30); r = np.linalg.norm((V - c) - np.outer((V - c) @ d, d), axis=1); C = sheen(V, F, GOLD); C[(r < 0.0305) & ((V - c) @ d > -0.01)] = srgb("#8E2C2A"); b.add("medal", (V, F), None, "body", tint=C, fuse=False, mirror=True, surface="metal")
    x, y = axes(d)[0], np.array([0, 0, 1.0]); fl = lambda u, v, l: c + x * np.asarray(u)[..., None] * -1 + y * np.asarray(v)[..., None] + d * (np.asarray(l) + 0.001)[..., None]
    b.add("medalfire", cutout(fl, [(0, -0.021), (0.014, -0.012), (0.016, 0.002), (0.009, 0.0), (0.004, 0.022), (-0.006, 0.006), (-0.016, 0.004), (-0.014, -0.012)], 0.006, 0.006, 0.03), "#FFA850", "body", fuse=False, mirror=True, glow=LIT)


# ==== the legs' plates =========================================================================================================
def add_greaves(b):
    pair = lambda n, sh, tones, **kw: metal(b, n, sh, tones, "leg{s}", mirror=True, **kw)
    K_ = LEG[1] + (0.006, -0.036, 0.006); pair("kneeback", ell(K_ + (0, 0.012, -0.002), (0.071, 0.05, 0.088), rot=(-6, 0, 6)), GOLD); V, F = ell(K_, (0.058, 0.0545, 0.074), rot=(-6, 0, 6)); pair("knee", (V, F), ("#7A5822", "#BA9440", "#E6C878"))
    for s in (1,):
        pair("kneebolt", lathe(K_ + (0.056, 0.018, -0.004), unit(1, -0.1, 0), [(0, 0), (0.02, 0), (0.02, 0.012), (0.014, 0.016), (0.012, 0.0135), (0, 0.0135)], seg=18), GOLD)
    def limb(a, z, l):
        """The shin's skin: a thousandths of a degree round its axis from the front, a height."""
        a, z, l = np.radians(np.asarray(a, float) * 1000), np.asarray(z, float), np.asarray(l, float); f = np.clip((0.365 - z) / 0.245, 0, 1)[..., None]; c = LEG[1] * (1 - f) + LEG[2] * f + np.array([0.001, 0.012, 0]) * np.sin(f * math.pi); r = np.interp(z, [0.1, 0.16, 0.285, 0.365], [0.05, 0.053, 0.0705, 0.063]) + l
        return np.stack([c[..., 0] + r * np.sin(a), c[..., 1] - r * np.cos(a), z], -1)
    q = lambda P: [(a / 1000, z) for a, z in P]
    pair("shinpoint", cutout(limb, q([(-52, 0.318), (52, 0.318), (40, 0.29), (22, 0.285), (30, 0.268), (15, 0.262), (0, 0.222), (-15, 0.262), (-30, 0.268), (-22, 0.285), (-40, 0.29)]), 0.0075, 0.014, 0.025), GOLD)
    for s in (1, -1):
        pair(f"shinline{s}", cutout(limb, brush(q([(s * 40, 0.284), (s * 75, 0.255), (s * 110, 0.29), (s * 160, 0.31)]), 0.0042, (1, 1, 1)), 0.0045, 0.008, 0.025), GOLD)
    A = np.concatenate([np.arange(-179, -40, 12.0), np.arange(-40, 41, 5.0), np.arange(47, 180, 12.0)]); pair("ankle", hem(limb, A / 1000, 0.1, np.interp(np.abs(A), [0, 14, 24, 45, 90, 180], [0.186, 0.158, 0.143, 0.137, 0.128, 0.13]), 0.009, 0.014), GOLD)
    V, F = lathe(LEG[2] + (0.002, -0.016, -0.03), unit(0.02, -0.5, 0.85), [(0, -0.013), (0.055, -0.013), (0.0595, 0), (0.055, 0.015), (0, 0.015)], seg=28); pair("instep", (V, F), GOLD)
    for i, (x, y, L, tw) in enumerate(((0.122, -0.092, 0.082, -0.2), (0.166, -0.104, 0.096, 0.03), (0.209, -0.09, 0.082, 0.28))):
        d = unit(tw, -1, 0); p = np.array([x, y, 0.036]); pair(f"toe{i}", ell(p + (0, 0.008, 0.0), (0.0245, 0.03, 0.0295), sub=3), RED); pair(f"claw{i}", claw([p + (0, 0, 0.002), p + d * L * 0.42 + (0, 0, 0.003), p + d * L * 0.78 + (0, 0, -0.012), p + d * L + (0, 0, -0.035)], 0.0215), GOLD)
    pair("heel", claw([(0.162, 0.036, 0.036), (0.165, 0.066, 0.036), (0.167, 0.09, 0.046), (0.168, 0.106, 0.062)], 0.014), GOLD)


# ==== the helm =================================================================================================================
HC, HR = np.array([0, -0.022, 1.004]), np.array([0.074, 0.086, 0.086])


def add_helm(b):
    def egg(V):
        V = V.copy(); lo = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.3 * lo ** 1.6; V[:, 1] *= 1 - 0.12 * lo ** 1.6; V[:, 1] -= 0.16 * lo ** 2; return V
    b.add("helm", ell(HC, HR, deform=egg), RED[1], "head")
    b.paint(lambda P: 0.6 * smoothstep(0.0, 0.06, P[:, 1]) * (P[:, 2] > 0.93), RED[0], on=["helm"]); b.paint(lambda P: 0.4 * inside(np.hypot((P[:, 0] - 0.028) / 0.03, (P[:, 2] - 1.062) / 0.02) - 1, 0.5) * (P[:, 1] < 0.02), RED[2], on=["helm"])


def add_face(b, tree):
    at = cast_on(tree, (0, -1, 0.0)); both = lambda O: [(-u, v) for u, v in O]
    G = lambda n, O, l=0.004, t=GOLD: metal(b, n, cutout(at, O, l, 0.008, 0.02), t, "head"); pair = lambda n, O, l=0.004, t=GOLD: (G(n + "r", O, l, t), G(n + "l", both(O), l, t))
    b.add("visor", cutout(at, [(-0.0125, 0.988), (-0.05, 1.0), (-0.066, 1.014), (-0.064, 0.992), (-0.05, 0.977), (-0.02, 0.968), (-0.0175, 0.93), (-0.012, 0.912), (0.012, 0.912), (0.0175, 0.93), (0.02, 0.968), (0.05, 0.977), (0.064, 0.992), (0.066, 1.014), (0.05, 1.0), (0.0125, 0.988)], 0.0022, 0.006, 0.02), DARK, "head", fuse=False, surface="metal")
    # the brow's winged band, the ridge over the crown, the edges of the cheeks
    G("brow", [(-0.0705, 1.034), (-0.05, 1.022), (-0.018, 1.012), (0, 1.03), (0.018, 1.012), (0.05, 1.022), (0.0705, 1.034), (0.07, 1.016), (0.05, 1.003), (0.02, 0.992), (0, 0.976), (-0.02, 0.992), (-0.05, 1.003), (-0.07, 1.016)], 0.0095)
    pair("cheek", [(0.0665, 0.99), (0.05, 0.976), (0.021, 0.966), (0.0185, 0.93), (0.0155, 0.908), (0.0235, 0.904), (0.0275, 0.93), (0.029, 0.9595), (0.05, 0.9675), (0.0655, 0.978)], 0.0068)
    pts = [HC + np.array([0, -math.cos(a), math.sin(a)]) * (HR + 0.0005) for a in np.linspace(0.3, 2.6, 15)]; V, F = [], []
    for i, p in enumerate(pts):
        a = np.linspace(0.3, 2.6, 15)[i]; n = np.array([0, -math.cos(a), math.sin(a)]); w = 0.0135 * np.interp(i, [0, 3, 14], [1.5, 1, 0.8])
        V += [p + (-w, 0, 0) - n * 0.006, p + (-w * 0.75, 0, 0) + n * 0.005, p + n * 0.0085, p + (w * 0.75, 0, 0) + n * 0.005, p + (w, 0, 0) - n * 0.006]
    F = [[i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j] for i in range(14) for j in range(5)] + [[4, 3, 2, 1, 0], [70 + j for j in range(5)]]; metal(b, "ridge", (np.array(V), F), GOLD, "head")
    p = at([0], [1.02], [0.008])[0]; V, F = hull([p + q for q in ((0, 0, 0.022), (0.0095, 0, 0), (0, 0, -0.02), (-0.0095, 0, 0), (0, -0.009, 0.001))]); b.add("jewel", (V, F), "#E070F0", "head", fuse=False, glow="#D060F0")
    sd = {s: cast_on(tree, unit(s, -0.12, 0.1)) for s in (1, -1)}                           # the scrolls over each temple and the ear's boss
    for s in (1, -1):
        metal(b, f"temple{s}", cutout(sd[s], brush([(s * u, v) for u, v in ((-0.062, 0.93), (-0.03, 0.945), (-0.012, 0.93), (0.012, 0.93), (0.035, 0.955))][::1], 0.0048, (0.6, 1, 1, 0.5), 13), 0.004, 0.008, 0.02), GOLD, "head")
        metal(b, f"ear{s}", ell(HC + (0.0665 * s, 0.022, -0.022), (0.014, 0.024, 0.024), sub=3), RED, "head")


def add_crest(b):
    """The golden antlers at the helm's brow, turned a little to the camera, and the flame that rises behind them."""
    o = np.array([0, -0.054, 1.066]); w = math.radians(16); ex, fw = np.array([math.cos(w), math.sin(w), 0]), np.array([math.sin(w), -math.cos(w), 0.06]); ez = np.array([0, 0.06, 1.0]); s_ = 0.000735
    half = [(0, 0), (17, 28), (46, 40), (78, 24), (112, 30), (150, 66), (118, 76), (122, 98), (158, 138), (104, 118), (80, 92), (56, 92), (76, 120), (68, 158), (30, 214), (20, 160), (34, 128), (20, 100), (0, 92)]
    O = half + [(-x, y) for x, y in half[1:-1][::-1]]; at = lambda u, v, l: o + ex * np.asarray(u)[..., None] + ez * np.asarray(v)[..., None] + fw * (np.asarray(l) - 1.4 * np.abs(np.asarray(u)) ** 1.6 * 0.35)[..., None]; sc = lambda P: [(x * s_, y * s_) for x, y in P]
    metal(b, "antler", cutout(at, sc(O), 0.008, 0.016, 0.03), GOLD, "head")
    In = [(16, 38), (46, 52), (80, 38), (108, 44), (122, 60), (100, 72), (106, 98), (78, 78), (50, 80), (30, 92), (14, 82)]
    for s in (1, -1):
        metal(b, f"antlerred{s}", cutout(at, sc([(s * x, y) for x, y in In]), 0.0102, 0.02, 0.03), RED, "head"); metal(b, f"antlertip{s}", cutout(at, sc([(s * x, y) for x, y in ((36, 134), (62, 128), (58, 156), (34, 196))]), 0.0102, 0.02, 0.03), RED, "head")
    b.add("crestheart", cutout(at, sc([(0, 22), (9, 48), (7, 78), (0, 92), (-7, 78), (-9, 48)]), 0.0105, 0.005, 0.03), "#FFD77C", "head", fuse=False, glow=LIT)
    lock = lambda i, P, w: fire(b, f"plume{i}", P, w, "flame", (0.35, -0.9, 0.1))
    for i, (P, w) in enumerate((([(0.0, -0.005, 1.075), (0.004, 0.012, 1.12), (0.022, 0.022, 1.16), (0.016, 0.03, 1.195), (0.034, 0.034, 1.226)], 0.04), ([(0.012, 0.0, 1.085), (0.05, 0.015, 1.115), (0.09, 0.026, 1.128), (0.118, 0.034, 1.158), (0.152, 0.04, 1.16)], 0.031), ([(0.008, 0.005, 1.08), (0.055, 0.02, 1.092), (0.1, 0.032, 1.086), (0.132, 0.04, 1.108)], 0.022),
                                ([(-0.01, 0.002, 1.08), (-0.032, 0.01, 1.115), (-0.045, 0.015, 1.142), (-0.034, 0.02, 1.172), (-0.046, 0.022, 1.192)], 0.028), ([(-0.012, 0.004, 1.078), (-0.05, 0.014, 1.092), (-0.075, 0.02, 1.112), (-0.074, 0.022, 1.138)], 0.02), ([(0.004, 0.0, 1.09), (0.03, 0.008, 1.13), (0.062, 0.014, 1.158), (0.07, 0.018, 1.196), (0.09, 0.022, 1.206)], 0.027),
                                ([(0.0, 0.03, 1.07), (0.008, 0.055, 1.11), (0.024, 0.066, 1.15), (0.02, 0.07, 1.18)], 0.032))):
        lock(i, P, w)


# ==== fire =====================================================================================================================
def fire(b, name, P, w, bone, face, stops=((0, FIRELT), (0.3, "#FFBE58"), (0.62, FIRE), (0.88, FIREDK), (1, FIRERED)), prof=(0.75, 1.0, 0.86, 0.5, 0.02), flat=0.34, n=18, tipcut=0.08, mirror=False, edge=0.85, edges=(FIRE, FIREDK, FIRERED), glow=LIT):
    """A broad lock of flame along P, its flat side looking along face, pale at its root and red at its point."""
    L = spline(P, n=n); h = w * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(prof)), prof); N = np.asarray(face, float); N = np.tile(unit(*N), (n, 1)) if N.ndim == 1 else N
    shp, C = swell(L, N, h, h * flat + 0.0008, list(stops), tipcut=tipcut, comb=0.0, m=7); u = np.abs(np.tile(np.concatenate([np.linspace(-1, 1, 7), np.linspace(-1, 1, 7)[1:-1][::-1]]), n)); t = np.repeat(np.linspace(0, 1, n), 12)
    C = C + (ramp(t, [(0, edges[0]), (0.6, edges[1]), (1, edges[2])]) - C) * (edge * smoothstep(0.35, 1.0, u) * smoothstep(0.0, 0.25, t))[:, None]      # its heart stays pale, its edges burn darker
    b.add(name, shp, None, bone, tint=C, fuse=False, glow=glow, mirror=mirror, surface="skin")


def cape(a, v, l=0.0):
    """The mantle's own mass: a degrees round from straight behind toward +X, v from its crown (0) to its hem (1)."""
    a, v, l = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(v, float), np.asarray(l, float)); t = [0, 0.04, 0.12, 0.3, 0.55, 0.8, 0.94, 1]; rx, ry = np.interp(v, t, [0.05, 0.15, 0.225, 0.272, 0.285, 0.225, 0.13, 0.05]), np.interp(v, t, [0.03, 0.08, 0.125, 0.155, 0.17, 0.15, 0.1, 0.04])
    fr = np.where(np.cos(a) < 0, 0.16, 1.0); return np.stack([(rx + l) * np.sin(a), 0.105 + 0.03 * np.sin(v * math.pi) + (ry * fr + l * np.sign(np.cos(a)) * np.where(np.cos(a) < 0, 0.2, 1)) * np.cos(a), 0.985 - 0.79 * v], -1)


def add_mantle(b):
    A, W = np.meshgrid(np.linspace(0, 360, 36, endpoint=False), np.linspace(0, 1, 18), indexing="ij"); P = cape(A, W, -0.012); n, m = 36, 18
    V = np.vstack([P.reshape(-1, 3), P[:, 0].mean(0)[None] + (0, 0, 0.012), P[:, -1].mean(0)[None]]); F = [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1] for i in range(n) for j in range(m - 1)] + [[n * m, ((i + 1) % n) * m, i * m] for i in range(n)] + [[n * m + 1, i * m + m - 1, ((i + 1) % n) * m + m - 1] for i in range(n)]
    b.add("mantlecore", outward((V, F)), None, "body", tint=ramp((0.985 - V[:, 2]) / 0.79, [(0, FIRE), (0.5, "#F58A34"), (1, "#EC6A24")]), fuse=False, glow=LIT, surface="skin")
    rs = np.random.RandomState(11); i = 0
    def lock(a, da, v0, v1, w, lift, flick, side=0.0, stops=None, sway=0.0):
        nonlocal i
        t = np.linspace(0, 1, 18); q = a + da * np.sin(t * math.pi * 0.5) + 11 * np.sin(t * 6.6 + a * 0.1) * np.sin(t * math.pi) ** 0.5 + sway * t ** 3; z = v0 + (v1 - v0) * t; L = cape(q, np.minimum(z, 1.0), lift + flick * t ** 3); L[:, 2] -= np.clip(z - 1, 0, 1) * 0.79; L[:, 0] += side * t ** 2.5
        N = cape(q, np.minimum(z, 0.97), 0.05) - cape(q, np.minimum(z, 0.97), 0.0); fire(b, f"mantle{i}", L, w, "body", N / np.linalg.norm(N, axis=1, keepdims=True), stops or ((0, "#FFD978"), (0.4, "#FFC05A"), (0.7, FIRE), (0.92, FIREDK), (1, FIRERED)), prof=(0.5, 0.92, 1.0, 0.66, 0.02), flat=0.36); i += 1
    for a, e in ((-70, 0.94), (-36, 1.12), (-4, 1.02), (30, 1.14), (66, 0.98)):       # the lowest, whose points are the hem
        lock(a, -a * 0.1, 0.36, e, 0.072, 0.0, 0.03, sway=rs.choice([-1, 1]) * 16)
    for a, e in ((-86, 0.72), (-52, 0.86), (-18, 0.74), (16, 0.9), (50, 0.78), (84, 0.8)):
        lock(a, rs.uniform(-6, 6), 0.16, e, 0.07, 0.01, 0.045, sway=rs.choice([-1, 1]) * 18)
    for a, e in ((-66, 0.5), (-32, 0.62), (0, 0.46), (33, 0.58), (68, 0.52)):
        lock(a, rs.uniform(-6, 6), 0.02, e, 0.068, 0.019, 0.05, sway=rs.choice([-1, 1]) * 18, stops=((0, "#FFDB80"), (0.5, "#FFC860"), (0.8, FIRE), (0.95, FIREDK), (1, FIRERED)))
    # the tongues that leave its outline: horns of flame over the shoulders, licks down either side
    for s in (1, -1):
        for j, (P, w) in enumerate((([(0.12, 0.1, 0.93), (0.215, 0.11, 0.985), (0.3, 0.12, 1.0), (0.335, 0.125, 1.05), (0.375, 0.13, 1.09)], 0.047), ([(0.08, 0.09, 0.95), (0.13, 0.1, 1.01), (0.195, 0.108, 1.035), (0.215, 0.112, 1.078), (0.255, 0.115, 1.1)], 0.037), ([(0.2, 0.12, 0.88), (0.29, 0.13, 0.915), (0.345, 0.135, 0.93), (0.36, 0.14, 0.975), (0.395, 0.142, 0.995)], 0.038),
                                    ([(0.22, 0.13, 0.72), (0.3, 0.14, 0.74), (0.345, 0.146, 0.79), (0.385, 0.15, 0.8)], 0.036), ([(0.22, 0.14, 0.6), (0.31, 0.15, 0.56), (0.365, 0.155, 0.6), (0.4, 0.16, 0.655)], 0.04), ([(0.2, 0.14, 0.48), (0.29, 0.155, 0.4), (0.35, 0.16, 0.425), (0.372, 0.165, 0.48)], 0.036), ([(0.15, 0.14, 0.36), (0.225, 0.155, 0.27), (0.275, 0.165, 0.255), (0.305, 0.17, 0.29)], 0.034),
                                    ([(0.03, 0.09, 0.95), (0.05, 0.1, 1.01), (0.085, 0.105, 1.04), (0.082, 0.108, 1.075)], 0.026))):
            far = 1 + (0.2 if s > 0 and j in (3, 4, 5, 6) else 0.0)          # on the shield's side they reach out from behind it
            fire(b, f"horn{s}{j}", [(s * (0.2 + (x - 0.2) * far + (0.03 if far > 1 and x > 0.24 else 0)), y, z) for x, y, z in P], w * (0.5 + far / 2), "body", (0.2, -0.95, 0.2))
        # and those that come over the shoulder to the medallion, between the arc and the pauldron, and by the neck
        for j, (P, w) in enumerate((([(0.17, 0.09, 0.95), (0.166, 0.02, 0.988), (0.158, -0.07, 0.945), (0.146, -0.118, 0.888), (0.133, -0.133, 0.845)], 0.034), ([(0.09, 0.085, 0.94), (0.097, 0.02, 0.965), (0.097, -0.05, 0.93), (0.09, -0.1, 0.885), (0.092, -0.122, 0.85)], 0.023))):
            fire(b, f"over{s}{j}", [(s * x, y, z) for x, y, z in P], w, "body", [unit(s * 0.35, y_, z_) for y_, z_ in np.stack([np.linspace(0.3, -1, 18), np.linspace(1, 0.45, 18)], 1)], ((0, "#FFCF70"), (0.5, "#FFBE58"), (0.85, FIRE), (1, FIREDK)))


# ==== the shield and the cannon ================================================================================================
def add_shield(b):
    c, n = np.array([0.366, -0.118, 0.575]), unit(0.70, -0.71, 0.07); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); k = 1.06
    at = lambda u, v, l: c + x * (np.asarray(u) * k)[..., None] + y * (np.asarray(v) * k)[..., None] + n * (np.asarray(l) + 0.045 - 0.34 * np.sqrt(np.asarray(u) ** 2 + 1e-4))[..., None]
    G = lambda nm, O, l, t=GOLD, sunk=0.01: metal(b, nm, cutout(at, O, l, sunk, 0.035), t, "armR"); both = lambda O: [(-u, v) for u, v in O]
    half = [(0, 0.262), (0.05, 0.232), (0.066, 0.208), (0.146, 0.2), (0.165, 0.03), (0.15, -0.05), (0.09, -0.185), (0, -0.272)]; O = half + both(half[1:-1])[::-1]
    G("shield", O, 0.0, GOLD, 0.022); G("field", shrink(O, 0.021), 0.0035, RED, 0.012)
    G("rimlit", [(0.162, 0.032), (0.146, 0.198), (0.137, 0.19), (0.153, 0.03)], 0.004, GOLD); G("rimlit2", both([(0.162, 0.032), (0.146, 0.198), (0.137, 0.19), (0.153, 0.03)]), 0.004, GOLD)
    # the spire down its middle and what branches off it
    sp = [(0, 0.243), (0.052, 0.205), (0.05, 0.12), (0.036, 0.075), (0.048, 0.055), (0.03, 0.018), (0.026, -0.045), (0, -0.118)]; G("spire", sp + both(sp[1:-1])[::-1], 0.012)
    G("spireline", [(0, 0.2), (0.007, 0.12), (0.004, -0.06), (0, -0.09), (-0.004, -0.06), (-0.007, 0.12)], 0.0165, ("#8A6426", "#D9BA66", "#F6E3A6"), 0.006)
    for s in (1, -1):
        m = lambda P: [(s * u, v) for u, v in P]; S = lambda nm, P, w, l=0.0085, pr=(0.35, 1, 0.8, 0.15), t=GOLD: G(f"{nm}{s}", brush(m(P), w, pr, 13), l, t)
        S("curl", [(0.026, 0.045), (0.034, 0.085), (0.02, 0.115), (0.03, 0.15), (0.04, 0.178), (0.026, 0.19), (0.017, 0.172)], 0.0042, 0.0165, (0.4, 1, 1, 0.5), ("#7A5822", "#8F6A2A", "#B08A44"))
        S("arm", [(0.05, 0.075), (0.078, 0.082), (0.096, 0.11), (0.1, 0.16)], 0.0085); S("hook", [(0.05, 0.075), (0.074, 0.062), (0.082, 0.04), (0.07, 0.03)], 0.007)
        S("wing", [(0.14, 0.14), (0.125, 0.07), (0.1, 0.035), (0.07, 0.01)], 0.011, 0.009, (0.9, 1, 0.7, 0.2)); S("sickle", [(0.142, 0.02), (0.12, -0.01), (0.105, -0.05), (0.112, -0.1)], 0.0095)
        S("lower", [(0.028, -0.055), (0.052, -0.09), (0.06, -0.13), (0.045, -0.18), (0.012, -0.215)], 0.0115, 0.009, (0.7, 1, 1, 0.7))
    G("toe", [(0, -0.155), (0.026, -0.2), (0, -0.256), (-0.026, -0.2)], 0.0125); G("toein", [(0, -0.175), (0.013, -0.2), (0, -0.234), (-0.013, -0.2)], 0.0165, ("#8A6426", "#D9BA66", "#F6E3A6"), 0.006)
    # the vambrace, the strap and the fist behind it
    d = unit(*(WRR - ELR)); L = np.linalg.norm(WRR - ELR)
    for i, (t, r) in enumerate(((0.12, 0.056), (0.78, 0.053))):
        metal(b, f"vambrace{i}", lathe(ELR + d * L * t, d, [(0, -0.012), (r, -0.012), (r * 1.06, 0), (r, 0.012), (0, 0.012)], seg=22), GOLD, "armR")
    h = WRR + d * 0.032; b.add("fist", ell(h, (0.045, 0.047, 0.042), deform=boxy(2.6), sub=3), RED[0], "armR", fuse=False, surface="metal")
    for i in range(4):
        q = h + unit(0.55, -0.55, 0) * 0.0 + np.array([-0.036 + 0.02 * i, -0.036 - 0.004 * (i in (1, 2)), -0.004]); metal(b, f"knuckle{i}", ell(q, (0.0125, 0.017, 0.021), sub=2), RED, "armR")


def add_cannon(b):
    d = unit(*(MUZ - ELL_)); L = np.linalg.norm(MUZ - ELL_); x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(x, d); o = ELL_ - d * 0.03; P = lambda a, u, v: o + d * a + x * u + y * v
    N_ = 8; ang = (np.arange(N_) + 0.5) * 2 * math.pi / N_
    def prism(a0, r0, a1, r1):
        return hull([P(a, r * math.cos(t), r * math.sin(t)) for a, r in ((a0, r0), (a1, r1)) for t in ang], merge=2)
    M = lambda n, sh, t, **kw: metal(b, n, sh, t, "armL", **kw)
    M("breech", prism(0.0, 0.07, 0.17, 0.092), RED); M("breechback", prism(-0.012, 0.062, 0.006, 0.08), GOLD); M("breechring", prism(0.166, 0.099, 0.186, 0.097), GOLD); M("barrel", prism(0.18, 0.074, L - 0.03, 0.076), RED); M("flare", prism(L - 0.07, 0.083, L + 0.012, 0.106), GOLD); M("lip", prism(L + 0.01, 0.106, L + 0.02, 0.098), GOLD)
    V, F = lathe(P(L + 0.0205, 0, 0), d, [(0, 0), (0.079, 0), (0.079, 0.0012), (0, 0.003)], seg=28); r = np.linalg.norm(V - P(L + 0.02, 0, 0), axis=1); b.add("mouth", (V, F), None, "armL", tint=ramp(r / 0.079, [(0, "#FFF0B8"), (0.45, "#FFD070"), (0.8, "#FA8A34"), (1, "#C84A1C")]), fuse=False, glow=LIT)
    # rails of gold and segmented ribs of red along it, slots of light between them on the sides that are seen
    def bar(n, a0, a1, t, r, w, h, tones, glow=None):
        t = math.radians(t); e, f = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); sh = hull([o + d * a + e * (r + q) + f * w * u for a, u, q in [(a, u, q) for a in (a0, a1) for u, q in ((-1, -0.02), (1, -0.02), (0.7, h), (-0.7, h))]], merge=1)
        if glow:
            b.add(n, sh, tones, "armL", fuse=False, glow=glow)
        else:
            M(n, sh, tones)
    for i, t in enumerate((90, 0, 180, 270)):
        for j in range(4):
            a0 = 0.19 + (L - 0.255) * j / 4; bar(f"rib{i}{j}", a0 + 0.002, a0 + (L - 0.255) / 4 - 0.004, t + 22, 0.068, 0.022, 0.022, RED)
        bar(f"rail{i}", 0.18, L - 0.05, t - 22, 0.07, 0.013, 0.017, GOLD); bar(f"slot{i}", 0.2, L - 0.085, t + 67 - 90, 0.072, 0.0065, 0.0195, "#FFB860", LIT)
    for i, t in enumerate((45, 135, 225, 315)):                                       # the breech's edges, its short slots
        bar(f"edge{i}", 0.0, 0.17, t, 0.078, 0.008, 0.012, GOLD)
    for i, (t, u) in enumerate(((0, -0.5), (0, 0.5), (180, -0.5), (180, 0.5), (90, 0))):
        bar(f"vent{i}", 0.06 + 0.02 * (u > 0), 0.12 + 0.02 * (u > 0), t + 26 * u, 0.074 + 0.004, 0.0062, 0.0125, "#FFC878", LIT)
    p = ELL_ + (-0.045, 0.012, 0.035); M("spur", claw([p, p + (-0.024, 0.006, 0.03), p + (-0.03, 0.01, 0.062), p + (-0.018, 0.01, 0.088)], 0.021), GOLD)


SLIT = [(-1.0, -0.55), (-0.45, 0.02), (0.3, 0.42), (1.0, 0.92), (0.98, 0.2), (0.55, -0.45), (0.0, -0.85), (-0.6, -0.95)]


def pyropaladin(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_body(b); torso = b.skin(0.01)                                    # the breast's gold is laid on the trunk before the helm is there
    add_breast(b, torso); add_helm(b); tree = b.skin(0.0075)
    add_face(b, tree); add_crest(b); add_skirt(b); add_pauldrons(b); add_greaves(b); add_mantle(b); add_shield(b); add_cannon(b)
    b.build(voxel=0.0104, smooth=4, band=0.008, wband=0.05)
    n = unit(0.42, -0.9, 0.0); p = np.array(cast_on(tree, n, o=(0.031, -0.09, 0.9905))([0.0], [0.0], [0.0])[0])
    look = lambda u, v: ramp(np.hypot(u * 0.8, v), [(0, "#FFE4FF"), (0.35, VIOLETLT), (0.8, VIOLET), (1, "#A020C8")])
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.0255, 0.0135), SLIT, look, "#2A1118", "#E070F0", rim=DARK, rimwide=1.3, glass=look, glow="#D060F0", cut=(0.1, 0.5), lw=0.17, shut=1.0)
    k.export(out)


if __name__ == "__main__":
    pyropaladin(*args())
