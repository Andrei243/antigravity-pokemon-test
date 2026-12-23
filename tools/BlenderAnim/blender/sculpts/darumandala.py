# Darumandala (No. 2555 of our own, grown from Darmanitan) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/darumandala.py -- <the export's Darumandala.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2555-Darumandala.jpg): a great crimson ape seated in meditation, the
# soles of its feet together before it, its heavy arms folded high on its chest, one hand laid over the other arm; under
# them a round belly painted like a daruma, white and gold, with a scowling face, a crest of three commas and golden
# drops; a broad tan face with eyes that are only light, two golden curls between them from which long brows of flame
# sweep out past its ears, a beard and a breast of flame; and behind its back a ring of fire.
# The legs of Darmanitan's skeleton are its arms here (leg{s}) and the hind legs its crossed legs (hind{s}); both follow
# their bones in part only, or the folded arms and the joined feet would part in the clips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
cutout = sibling("totemsight").cutout
lay_eyes = sibling("pincerex").lay_eyes
tress = sibling("omenblade").tress
rai = sibling("raitenko")
ease = sibling("aurelias").ease
dr = sibling("dryadeon")
seen, stroke = dr.seen, dr.stroke

RED, REDLT, REDDK = "#A62634", "#B8323E", "#7E1A2A"
SKIN, SKINDK, NAIL = "#E39A5F", "#B8683F", "#EBDDBE"
WHITE, GOLD, GOLDDK, INK, LIP = "#F4EEDF", "#CDA244", "#A67C2C", "#2B2019", "#C4642A"
YEL, AMBER, FIRE, EMBER = "#FFE070", "#FFAB34", "#F6701F", "#DE3A16"
EYE, LINE = "#FFF8D2", "#5A2A1C"
LIT = (0.9, 0.42, 0.1)
FRONT = unit(0.5, -0.86, 0.1)

HEAD, HR = np.array([0.0, -0.105, 0.572]), np.array([0.1, 0.095, 0.113])


def tongue(b, name, pts, radii, stops, bone, f=0.6, face=FRONT, n=22, seg=9, glow=LIT, mirror=False):
    """A tongue of flame: a waved tapering strand flattened across face, its colour running along it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); V, F = tube(L, np.interp(t, np.linspace(0, 1, len(radii)), radii), seg=seg, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*face)
    V = V - np.outer(((V - L[j]) @ c) * (1 - f), c)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t[j], stops), fuse=False, glow=glow, mirror=mirror, surface="skin")


# ==== the body ===============================================================================================================
def add_trunk(b):
    b.add("seat", ell((0, 0.035, 0.145), (0.2, 0.165, 0.15)), RED, "body")
    b.add("belly", ell((0, -0.028, 0.212), (0.176, 0.162, 0.158)), RED, "body")
    b.add("chest", ell((0, 0.02, 0.385), (0.168, 0.135, 0.13)), RED, "body")
    b.add("hump", ell((0, 0.05, 0.45), (0.15, 0.105, 0.09)), RED, "body")
    b.add("tail", tube([(0, 0.17, 0.07), (0, 0.215, 0.075), (0, 0.24, 0.105)], [0.04, 0.032, 0.016]), RED, "body")


def add_head(b):
    b.add("skull", ell(HEAD, HR), RED, "head")
    b.add("jowl", ell((0, -0.1, 0.515), (0.105, 0.085, 0.075)), RED, "head")
    b.add("neck", tube([(0, 0.02, 0.44), (0, -0.05, 0.52)], [0.1, 0.095]), RED, "head")
    b.add("faceplate", ell((0, -0.142, 0.585), (0.08, 0.057, 0.05)), SKIN, "head", surface="skin")
    b.add("muzzle", ell((0, -0.163, 0.523), (0.071, 0.06, 0.046)), SKIN, "head", surface="skin")
    b.add("nose", ell((0, -0.212, 0.565), (0.031, 0.02, 0.017)), SKIN, "head", surface="skin")
    b.add("bridge", ell((0, -0.194, 0.59), (0.016, 0.014, 0.028)), SKIN, "head", surface="skin")


def add_limbs(b):
    # the arms: folded, the -X one on top with its hand over the other
    for s, nm in ((1, "R"), (-1, "L")):
        top = s < 0; lift = 0.026 if top else 0.0; out = 0.024 if top else 0.0
        S = np.array([s * 0.168, 0.012, 0.432]); E = np.array([s * 0.222, -0.105, 0.325 + 0.3 * lift])
        W = np.array([-s * 0.05, -0.2 - 1.5 * out, 0.345 + 1.1 * lift])
        b.add(f"shoulder{nm}", ell(S, (0.086, 0.092, 0.088)), RED, f"leg{nm}")
        b.add(f"upper{nm}", tube([S, (S + E) / 2 + (s * 0.024, 0, 0.004), E], [0.079, 0.074, 0.066]), RED, f"leg{nm}")
        b.add(f"fore{nm}", tube([E, (E + W) / 2 + (s * 0.03, -0.036, -0.002), W], [0.066, 0.063, 0.051]), RED, f"leg{nm}")
    # the legs crossed, soles together
    b.add("thigh", tube([(0.105, 0.035, 0.115), (0.185, -0.03, 0.105), (0.222, -0.09, 0.09)], [0.108, 0.1, 0.086]), RED, "hind{s}", mirror=True)
    b.add("shin", tube([(0.22, -0.095, 0.087), (0.155, -0.175, 0.07), (0.085, -0.222, 0.06)], [0.083, 0.068, 0.054]), RED, "hind{s}", mirror=True)


def hand(b, name, c, d, up, bone, r=0.047, thumb=1):
    """A broad hand laid flat: d the way its fingers run, up the way its back looks."""
    c, d, up = np.array(c, float), unit(*d), np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up)
    V, F = ell((0, 0, 0), (r, r * 0.95, r * 0.6), sub=3)
    b.add(name + "palm", outward((c + V[:, :1] * d + V[:, 1:2] * x + V[:, 2:] * up, F)), SKIN, bone, fuse=False, surface="skin")
    for i, u in enumerate((-0.72, -0.24, 0.24, 0.72)):
        p = c + d * r * (0.62 - 0.12 * abs(u)) + x * r * u * 1.12 + up * r * 0.12
        q = p + d * r * 0.62 + up * r * 0.1; e = q + d * r * 0.42 - up * r * 0.42
        b.add(f"{name}f{i}", outward(tube([p, q, e], [r * 0.29, r * 0.3, r * 0.25], seg=12, per=4)), SKIN, bone, fuse=False, surface="skin")
        n = unit(*(d * 0.75 + up * 0.55)); V, F = ell((0, 0, 0), (r * 0.17, r * 0.2, r * 0.09), sub=2); g = unit(*np.cross(x, n))
        b.add(f"{name}n{i}", outward((e + n * r * 0.2 + V[:, :1] * x + V[:, 1:2] * g + V[:, 2:] * n, F)), NAIL, bone, fuse=False, surface="shell")
    p = c - d * r * 0.1 + x * r * 0.75 * thumb
    b.add(name + "t", outward(tube([p, p + d * r * 0.5 + x * r * 0.42 * thumb, p + d * r * 0.98 + x * r * 0.4 * thumb - up * r * 0.12], [r * 0.32, r * 0.3, r * 0.23], seg=12, per=4)), SKIN, bone, fuse=False, surface="skin")


def add_extremities(b):
    hand(b, "handL", (0.104, -0.252, 0.372), (0.92, 0.18, -0.16), (0.2, -0.86, 0.42), "legL", thumb=1)
    hand(b, "handR", (-0.086, -0.222, 0.322), (-0.94, 0.12, -0.12), (-0.12, -0.92, -0.2), "legR", r=0.034, thumb=-1)
    # the feet, soles together, their toes up
    for s, nm in ((1, "R"), (-1, "L")):
        c = np.array([s * 0.037, -0.248, 0.062])
        V, F = ell((0, 0, 0), (0.036, 0.047, 0.05), sub=3); b.add(f"foot{nm}", (V + c, F), SKIN, f"hind{nm}", fuse=False, surface="skin")
        for i in range(4):
            q = c + (s * (0.003 + 0.004 * i), -0.041 + 0.004 * i, 0.038 - 0.0235 * i)
            b.add(f"toe{nm}{i}", ell(q, (0.026 - 0.001 * i, 0.021, 0.0135), sub=3), SKIN, f"hind{nm}", fuse=False, surface="skin")
            b.add(f"toenail{nm}{i}", ell(q + (s * 0.002, -0.0165, 0.002), (0.0125, 0.0065, 0.008), sub=2), NAIL, f"hind{nm}", fuse=False, surface="shell")


# ==== the fur's edges ========================================================================================================
def lay(b, name, p, d, up, L, w, bone, tones=(RED, RED, REDLT), flick=0.05):
    """A thin lock lying on the coat, its root sunk, only its point clear."""
    p, d = np.array(p, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d)))
    tress(b, name, p - up * w * 0.16, d, L, w, up, bone, tones=tones, flick=flick, thick=0.42, bend=0.5)


def cuff(b, name, c, d, r, bone, n=15, L=0.05, w=0.027, seed=0):
    """A ragged edge of fur round a wrist or an ankle, its points toward the hand."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(d, (0.1, 0.2, 1))); y = np.cross(d, x); rs = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * math.pi * i / n; o = x * math.cos(a) + y * math.sin(a); g = rs.uniform(0.8, 1.2)
        lay(b, f"{name}{i}", c + o * r * 0.93 - d * L * 0.4, d + o * 0.1, o, L * g, w, bone, flick=0.02)


def add_fur(b):
    cuff(b, "cuffL", (0.046, -0.24, 0.374), (0.96, -0.05, 0.02), 0.051, "legL", seed=1)
    cuff(b, "cuffR", (-0.044, -0.203, 0.344), (-0.96, -0.02, 0.02), 0.049, "legR", seed=2)
    for s, nm in ((1, "R"), (-1, "L")):
        cuff(b, "ankle" + nm, (s * 0.094, -0.219, 0.061), (-s * 0.86, -0.42, 0), 0.054, f"hind{nm}", n=10, L=0.045, seed=3)
    # the crown swept up to a point, a little to +X
    b.add("crest", tube([(0, -0.14, 0.652), (0.004, -0.1, 0.67), (0.012, -0.055, 0.686), (0.02, -0.012, 0.712)], [0.05, 0.052, 0.034, 0.006]), RED, "head")
    for i, (x, y, z, d) in enumerate(((0.05, -0.085, 0.668, (0.45, 0.9, 0.35)), (-0.05, -0.085, 0.668, (-0.45, 0.9, 0.35)), (0.02, -0.035, 0.668, (0.2, 1, 0.1)), (-0.025, -0.035, 0.665, (-0.2, 1, 0.1)))):
        lay(b, f"crown{i}", (x, y, z), d, (x * 6, 0.1, 1), 0.06, 0.034, "head")
    rs = np.random.RandomState(4)
    # the shoulders' and the back's coat, lying down and back
    for r, (z, y0, m, wide) in enumerate(((0.52, 0.085, 5, 0.1), (0.475, 0.135, 6, 0.13), (0.42, 0.152, 6, 0.135))):
        for i in range(m):
            x = wide * (2 * i / (m - 1) - 1) + rs.uniform(-0.008, 0.008); y = y0 - 1.9 * x * x
            lay(b, f"back{r}{i}", (x, y, z), (x * 2.2, 0.35 - 0.12 * r, -1), (x * 3, 1, 0.45), 0.055, 0.03, "body", flick=0.04)
    for s, nm in ((1, "R"), (-1, "L")):
        # the elbows' fringe, the shoulders', the knees'
        for i, (x, y, z, d, up) in enumerate(((0.268, -0.12, 0.3, (0.1, 0.1, -1), (1, -0.2, 0.1)), (0.25, -0.15, 0.29, (0.05, -0.05, -1), (0.7, -0.8, 0)), (0.22, -0.165, 0.288, (-0.1, 0, -1), (0.2, -1, 0)),
                                              (0.262, -0.09, 0.305, (0.1, 0.25, -1), (1, 0.3, 0)), (0.235, 0.05, 0.47, (0.45, 0.4, -0.8), (1, 0.3, 0.5)), (0.25, 0.01, 0.455, (0.45, 0.1, -0.9), (1, 0, 0.4)),
                                              (0.295, -0.05, 0.13, (0.55, 0.45, -0.7), (1, 0.1, 0.5)), (0.302, -0.085, 0.115, (0.5, 0.25, -0.85), (1, -0.1, 0.4)))):
            lay(b, f"fur{nm}{i}", (s * x, y, z), (s * d[0], d[1], d[2]), (s * up[0], up[1], up[2]), 0.036, 0.034, "hind" + nm if i > 5 else "leg" + nm)



# ==== the face ===============================================================================================================
def add_face(b, tree):
    at = seen(tree, (0, -0.2, 0.55), (0, -1, 0.0))
    put = lambda n, o, c, l=0.003, fine=0.012: b.add(n, cutout(lambda u, v, h: at(u, v - 0.0, h), o, l, sunk=0.007, fine=fine), c, "head", fuse=False, surface="skin")
    put("mouth", stroke([(-0.058, -0.022), (-0.04, -0.03), (0, -0.026), (0.04, -0.031), (0.06, -0.018)], 0.0062), LINE)
    put("lowlip", stroke([(-0.022, -0.048), (0, -0.052), (0.022, -0.048)], 0.004), SKINDK)
    for s in (1, -1):
        put(f"nostril{s}", [(s * 0.008, 0.008), (s * 0.02, 0.013), (s * 0.026, 0.008), (s * 0.02, 0.003)][::s], LINE, 0.0035)
        side = seen(tree, (s * 0.1, -0.13, 0.52), (s * 0.85, -0.5, 0.0))
        for i, (u, v, L) in enumerate(((0.0, 0.012, 0.04), (0.022, 0.0, 0.034))):
            b.add(f"streak{s}{i}", cutout(side, stroke([(s * u, v + L / 2), (s * (u + 0.005), v), (s * (u - 0.004), v - L / 2)], 0.0068), 0.0045, sunk=0.01, fine=0.012), AMBER, "head", fuse=False, surface="skin")
    # the ears: large, a dark bowl, a golden curl in the lobe
    for s, nm in ((1, "R"), (-1, "L")):
        n = unit(s * 0.62, -0.78, 0.05); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = np.array([s * 0.118, -0.078, 0.566])
        def disc(q, r, k=1.0):
            V, F = ell((0, 0, 0), r, sub=3); V = V.copy(); V[:, 0] *= 1 + 0.22 * V[:, 1] / r[1]
            return outward((c + q[0] * x * s + q[1] * y + q[2] * n + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * n, F))
        b.add(f"ear{nm}", disc((0, 0, 0), (0.036, 0.05, 0.016)), SKIN, "head", fuse=False, surface="skin")
        b.add(f"bowl{nm}", disc((-0.003, 0.007, 0.0085), (0.021, 0.03, 0.0105)), SKINDK, "head", fuse=False, surface="skin")
        b.add(f"lobe{nm}", disc((0.0, -0.036, 0.013), (0.0125, 0.0125, 0.009)), GOLD, "head", fuse=False, surface="metal")


def add_brows(b):
    """A golden curl over the inner end of each eye, and from it a long flame out past the ear, its tip turned up."""
    for s, nm in ((1, "R"), (-1, "L")):
        c = np.array([s * 0.024, -0.228, 0.627]); a = np.linspace(-0.3, 1.2, 26) * 2 * math.pi; r = 0.0035 + 0.0185 * (a - a[0]) / (a[-1] - a[0])
        P = np.stack([c[0] - s * r * np.cos(a + 1.9), c[1] + 0.1 * np.abs(r * np.cos(a)), c[2] + r * np.sin(a + 1.9)], 1)
        b.add(f"curl{nm}", outward(tube(P, np.linspace(0.0045, 0.0066, 26), seg=8, per=1)), YEL, "head", fuse=False, glow=LIT, surface="skin")
        b.add(f"curlback{nm}", outward(ell(c + (0, 0.006, 0), (0.0225, 0.006, 0.0225), sub=3)), "#D9661E", "head", fuse=False, glow=LIT, surface="skin")
        w = lambda *q: [(s * x, y, z) for x, y, z in q]
        S = [(0, YEL), (0.22, AMBER), (0.6, FIRE), (1, EMBER)]
        M = [(0.032, -0.208, 0.618), (0.062, -0.194, 0.621), (0.105, -0.158, 0.644), (0.15, -0.125, 0.652), (0.195, -0.1, 0.63), (0.235, -0.08, 0.64), (0.262, -0.065, 0.685)]
        tongue(b, f"brow{nm}", w(*M), [0.012, 0.0215, 0.027, 0.03, 0.024, 0.014, 0.001], S, "head", f=0.62, n=34, seg=10)
        tongue(b, f"heart{nm}", [np.array(p) + FRONT * (s * 1, 1, 1) * 0.0125 for p in w(*M[:5])], [0.001, 0.009, 0.0115, 0.009, 0.001], [(0, YEL), (0.6, YEL), (1, AMBER)], "head", f=0.6, n=20)
        for i, Q in enumerate((((0.09, -0.165, 0.65), (0.118, -0.145, 0.683), (0.15, -0.128, 0.7)), ((0.14, -0.13, 0.66), (0.168, -0.112, 0.692), (0.205, -0.095, 0.702)),
                               ((0.15, -0.125, 0.64), (0.178, -0.112, 0.612), (0.21, -0.1, 0.595)), ((0.19, -0.1, 0.632), (0.222, -0.085, 0.612), (0.255, -0.07, 0.61)))):
            tongue(b, f"flick{nm}{i}", w(*Q), [0.017, 0.013, 0.001], [(0, FIRE), (1, EMBER)], "head", n=9, seg=8)
        # the forehead's small flames
        for i, (x, z, L) in enumerate(((0.012, 0.642, 0.034), (0.038, 0.64, 0.042), (0.062, 0.64, 0.034))):
            y = -0.19 + 0.35 * x
            tongue(b, f"fore{nm}{i}", w((x, y, z), (x + 0.004, y + 0.004, z + L * 0.5), (x + 0.002, y + 0.014, z + L)), [0.011, 0.0085, 0.001], [(0, AMBER), (1, FIRE)], "head", n=8, seg=8)


def add_beard(b):
    S = [(0, AMBER), (0.45, FIRE), (1, FIRE)]
    for i, (x, z, dx, L, r) in enumerate(((0.0, 0.49, 0.0, 0.108, 0.034), (0.03, 0.494, -0.012, 0.066, 0.019), (-0.03, 0.494, 0.012, 0.066, 0.019), (0.05, 0.5, -0.004, 0.036, 0.014), (-0.05, 0.5, 0.004, 0.036, 0.014))):
        y = -0.197 + 0.5 * abs(x)
        tongue(b, f"beard{i}", [(x, y, z), (x + dx * 0.5, y - 0.008, z - L * 0.45), (x + dx, y + 0.012, z - L)], [r, r * 0.82, r * 0.42, 0.001], S, "head", f=0.8, face=(0, -1, 0), n=10)
    tongue(b, "beardheart", [(0, -0.219, 0.484), (0, -0.224, 0.455), (0, -0.207, 0.412)], [0.008, 0.0125, 0.001], [(0, YEL), (1, YEL)], "head", face=(0, -1, 0), n=9)
    # the breast: a wing of flame each side above the folded arms
    for s, nm in ((1, "R"), (-1, "L")):
        for i, (p, q, e, r) in enumerate((((0.03, -0.128, 0.41), (0.085, -0.118, 0.44), (0.15, -0.088, 0.5), 0.032), ((0.03, -0.13, 0.4), (0.095, -0.122, 0.418), (0.165, -0.085, 0.462), 0.028),
                                          ((0.02, -0.128, 0.418), (0.06, -0.122, 0.452), (0.105, -0.1, 0.502), 0.025), ((0.012, -0.13, 0.42), (0.03, -0.126, 0.448), (0.055, -0.115, 0.478), 0.02))):
            tongue(b, f"breast{nm}{i}", [(s * p[0], p[1] - 0.004 * i, p[2]), (s * q[0], q[1] - 0.004 * i, q[2]), (s * e[0], e[1], e[2])], [r, r, 0.001], [(0, YEL), (0.45, AMBER), (1, FIRE)], "body", f=0.42, face=(s * 0.35, -1, 0.3), n=10)


# ==== the daruma on its belly ================================================================================================
def ring(c, r, n=30, a0=0.0, a1=360.0, sq=1.0):
    return [(c[0] + r * math.cos(t), c[1] + r * sq * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))]


def arc(c, r, w, a0, a1, n=12, sq=1.0):
    return ring(c, r + w / 2, n, a0, a1, sq) + ring(c, r - w / 2, n, a0, a1, sq)[::-1]


def add_belly(b, tree):
    """Everything is drawn in u, v: metres round the belly from the front toward +X, and height."""
    def at(u, v, lift):
        P = []
        for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(lift)):
            q = a / 0.172; d = np.array([math.sin(q), -math.cos(q), 0.0]); o = np.array([0, -0.02, z]) + d * 0.5
            t = tree.ray_cast(Vector(o), Vector(-d)); P.append((np.array(t[0]) if t[0] is not None else o - d * 0.35) + d * h)
        return np.array(P)
    def put(n, o, c, l, fine=0.02):
        b.add("mark" + n, cutout(at, o, l, sunk=0.008, fine=fine), c, "body", fuse=False, surface="shell")
    field = lambda g: [(u * g, 0.212 + (v - 0.212) * g) for u, v in ((-0.24, 0.32), (-0.245, 0.24), (-0.225, 0.165), (-0.17, 0.105), (-0.09, 0.07), (0, 0.06), (0.09, 0.07), (0.17, 0.105), (0.225, 0.165), (0.245, 0.24), (0.24, 0.32), (0.12, 0.335), (0, 0.34), (-0.12, 0.335))]
    put("rim", field(1.0), GOLD, 0.0030, 0.03); put("field", field(0.94), WHITE, 0.0044, 0.03)
    # the face's frame: one golden line that dips at each cheek
    F = spline([(-0.158, 0.31, 0), (-0.16, 0.262, 0), (-0.14, 0.224, 0), (-0.098, 0.203, 0), (-0.045, 0.2, 0), (0, 0.206, 0), (0.045, 0.2, 0), (0.098, 0.203, 0), (0.14, 0.224, 0), (0.16, 0.262, 0), (0.158, 0.31, 0)], per=3)[:, :2]
    T = np.gradient(F, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
    put("frame", np.vstack([F + N * 0.0062, (F - N * 0.0062)[::-1]]), GOLD, 0.0060)
    for s in (1, -1):
        t = f"{s}"; m = lambda P: [(s * x, y) for x, y in P]
        # an eye: a black comma round a golden iris
        c = (0.097, 0.262)
        put("eye" + t, m([(c[0] - 0.052, c[1] - 0.004), (c[0] - 0.024, c[1] + 0.008)] + ring(c, 0.034, 16, 150, -150) + [(c[0] - 0.03, c[1] - 0.018)]), INK, 0.0060, 0.014)
        put("iris" + t, m(ring(c, 0.021, 18)), "#E2B94E", 0.0078, 0.014); put("pupil" + t, m(ring((c[0] - 0.004, c[1]), 0.0092, 12)), INK, 0.0094, 0.02)
        put("nose" + t, m(arc((0.026, 0.262), 0.0125, 0.0052, 0, 180, 9)), LIP, 0.0060, 0.012)
        put("cheek" + t, m(arc((0.055, 0.318), 0.03, 0.0095, 190, 350, 12)), GOLD, 0.0058, 0.014)
        # three golden drops
        for i, (x, z, L, w) in enumerate(((0.066, 0.17, 0.066, 0.0125), (0.102, 0.172, 0.064, 0.0118), (0.136, 0.182, 0.056, 0.0105))):
            put(f"drop{t}{i}", m([(x + w * math.cos(q), z + w * math.sin(q)) for q in np.radians(np.linspace(0, 180, 9))] + [(x - w * 0.86, z - L * 0.4), (x + 0.004, z - L), (x + w * 0.9, z - L * 0.4)]), GOLD, 0.0060, 0.014)
        # waves at the flank
        for i, (x, z) in enumerate(((0.186, 0.185), (0.196, 0.228), (0.19, 0.271))):
            for j, r in enumerate((0.026, 0.0135)):
                put(f"wave{t}{i}{j}", m(arc((x, z), r, 0.0062, 10, 170, 10)), GOLD, 0.0056 + 0.0004 * (i % 2), 0.014)
    put("lip", stroke([(-0.05, 0.226), (-0.025, 0.238), (0, 0.24), (0.025, 0.238), (0.05, 0.226)], 0.0072), LIP, 0.0062)
    # the crest of three commas
    c = (0.0, 0.142)
    put("crestrim", ring(c, 0.05, 36), GOLD, 0.0062); put("crest", ring(c, 0.0405, 30), INK, 0.0078)
    for i in range(3):
        a = math.radians(90 + 120 * i); o = (c[0] + 0.0185 * math.cos(a), c[1] + 0.0185 * math.sin(a)); T = []
        T = ring(o, 0.0125, 13, math.degrees(a) - 100, math.degrees(a) + 130)
        tail = [(c[0] + q * math.cos(a + g), c[1] + q * math.sin(a + g)) for q, g in ((0.034, 0.95), (0.0365, 1.45), (0.0315, 0.9))]
        put(f"comma{i}", T + tail[1:2] + [(c[0] + 0.0365 * math.cos(a + 0.55), c[1] + 0.0365 * math.sin(a + 0.55))], "#E2B94E", 0.0092, 0.014)


# ==== the ring of fire =======================================================================================================
def add_ring(b):
    C, R, Y = np.array([0.0, 0.212, 0.548]), 0.202, np.array([0, 1.0, 0])
    m, prof = 72, [(-0.017, 0.0), (-0.011, 0.012), (0.006, 0.015), (0.02, 0.009), (0.024, 0.0), (0.02, -0.009), (0.006, -0.015), (-0.011, -0.012)]
    V, T = [], []
    for i in range(m):
        a = 2 * math.pi * i / m; o = np.array([math.cos(a), 0, math.sin(a)]); w = 0.5 + 0.5 * math.sin(9 * a + 0.8 * math.sin(4 * a))
        for r, y in prof:
            V.append(C + o * (R + r) + Y * y); T.append(np.clip(0.18 + (r + 0.017) / 0.041 * 0.62 + 0.35 * (w - 0.5), 0, 1))
    p = len(prof); F = [[i * p + j, i * p + (j + 1) % p, ((i + 1) % m) * p + (j + 1) % p, ((i + 1) % m) * p + j] for i in range(m) for j in range(p)]
    b.add("ring", outward((np.array(V), F)), None, "body", tint=ramp(T, [(0, YEL), (0.35, "#FFCB4C"), (0.62, AMBER), (1, FIRE)]), fuse=False, glow=LIT, surface="skin")
    n = 20; rs = np.random.RandomState(5)
    for i in range(n):
        a = 2 * math.pi * (i + 0.3 * rs.uniform(-1, 1)) / n; big = (1.0, 0.62, 0.85, 0.55)[i % 4] * (1.0 + 0.12 * math.sin(a))
        P = [C + (R + r * (big if k > 1 else 1)) * np.array([math.cos(a + g), 0, math.sin(a + g)]) for k, (r, g) in enumerate(((0.006, -0.12), (0.016, 0.0), (0.046, 0.1), (0.066, 0.13), (0.094, 0.24)))]
        tongue(b, f"flame{i}", P, [0.013, 0.023, 0.0165, 0.0095, 0.0008], [(0, AMBER), (0.3, FIRE), (1, EMBER)], "body", f=0.62, face=(0, 1, 0), n=15, seg=8)
        if i % 2 == 0:
            for g in (1, -1):
                Q = [p + (0, g * 0.0085, 0) - (p - C) / np.linalg.norm(p - C) * 0.006 for p in P[:4]]
                tongue(b, f"flamelit{i}{g}", Q, [0.006, 0.0125, 0.0085, 0.0008], [(0, YEL), (1, YEL)], "body", f=0.6, face=(0, 1, 0), n=9, seg=7)


ALMOND = [(-1.0, -0.42), (-0.55, 0.12), (0.0, 0.5), (0.55, 0.78), (1.0, 0.62), (0.88, 0.0), (0.45, -0.55), (-0.1, -0.78), (-0.65, -0.72)]


def darumandala(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b)
    trunk = b.skin(0.0085, 4)
    add_belly(b, trunk)
    add_head(b)
    at = k.parts[:]; k.parts = [p for p in at if p["bone"] == "head"]; face = b.skin(0.0075, 4); k.parts = at
    add_face(b, face); add_limbs(b); add_extremities(b); add_fur(b); add_brows(b); add_beard(b); add_ring(b)
    grown = b.grow((0, -0.06, 0.48), 1.1)
    # the tan of the face: round the eyes and down the muzzle, ragged where it meets the red
    k.paint(lambda P: inside(P[:, 1] + 0.12) * inside(np.hypot(P[:, 0] / 0.09, (P[:, 2] - 0.602) / 0.052) - 1, 0.05) * (P[:, 2] > 0.5), SKIN, on=["skull", "jowl", "faceplate"])
    b.build(voxel=0.0094, smooth=4, band=0.006, wband=0.045)
    ease(k.ob, {"leg": 0.2, "hind": 0.2})
    n = unit(0.36, -0.93, 0.0); p = grown([0.043, -0.195, 0.597])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    look = lambda u, v: np.tile(srgb(EYE), (len(u), 1))
    def lay(state):
        lay_eyes(k, state, E, (0.0305, 0.0185), ALMOND, look, SKIN, LINE, rimwide=1.24, shut=1.0, line=0.26, rings=15, segs=64)
        rai.glass(b, state, E, (0.0305, 0.0185), ALMOND, look, scale=0.9, lift=0.0075)
    rai.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    darumandala(*args())
