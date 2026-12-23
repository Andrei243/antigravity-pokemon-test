# Dotakuron (No. 2437 of our own, grown from Bronzong) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dotakuron.py -- <the export's Dotakuron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2437-Dotakuron.jpg) and its three views: Bronzong's plain bell grown
# into the great bell of a temple, green with age, girdled by three bronze friezes with rows of bosses between them; in the
# middle one, where Bronzong had two round eyes on a panel, a dark slit under heavy brows with two red lights in it. A
# ring of small bells hangs from its rim, a crown of three spires stands on its dome, and the flat bars that were
# Bronzong's arms are a giant's, plated and jointed, with a shield on each forearm and hands.
# It hovers: the lowest of its bells is the export's own height off the ground. Joints: body (0, 0, 0.554), arms (0.18, 0, 0.737).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, hull, lathe, loop, srgb, inside, unit, spline, axes, outward, sibling, args

Bird = sibling("glacirune").Bird
car = sibling("carillone")
Turned, stroke = car.Turned, car.stroke
dog = sibling("dogunarch")
relief, curl = dog.relief, dog.curl
cutout = sibling("totemsight").cutout
normals = sibling("atlascross").normals

GREEN, GREEN2, GREEN3 = "#56755B", "#6C8E70", "#40594A"
GOLD, GOLD2, GOLD3 = "#80683A", "#A3884B", "#544325"
FRIEZE, FRIEZE2, IRON, IRON2, SPIRE, SPIRE2 = "#453C2C", "#7F6A3C", "#5E605E", "#84867F", "#5B5447", "#7A715F"
BELL, BELL2, BELL3 = "#7C6334", "#9F8347", "#4E3C20"
HOLLOW, SLOT, RUST = "#1B221D", "#141A17", "#64553A"
RED, HOT, GLOW = "#E8323A", "#FF9A92", (0.62, 0.05, 0.05)

PROF = [(0.02, 0.9055), (0.09, 0.899), (0.145, 0.882), (0.178, 0.856), (0.189, 0.825), (0.196, 0.77), (0.203, 0.71), (0.212, 0.645), (0.226, 0.57), (0.244, 0.5), (0.268, 0.43), (0.297, 0.365), (0.317, 0.325), (0.322, 0.304)]
SR = 0.21                                                               # the radius at which u, metres round the bell, is true
SKIN_ = Turned((0, 0, 0), (0, 0, 1), PROF, SR)


def lit(V, F, C, k=1.0):
    """Metal under the sky: lighter where it looks up and forward, darker below."""
    n = normals(np.asarray(V), F) @ unit(0.3, -0.5, 0.8)
    return np.clip(C * (0.86 + 0.34 * k * np.clip(n, 0, 1) ** 2 - 0.24 * k * np.clip(-n, 0, 1))[:, None], 0, 1)


def thrown(b, name, c, d, rows, bone, seg=24, mirror=False, k=1.0):
    """A piece turned on a lathe: rows of (radius, place along d, colour) from its foot to its head, each ring its own colour."""
    P = [(0, rows[0][1])] + [(r, h) for r, h, _ in rows] + [(0, rows[-1][1])]
    V, F = lathe(c, d, P, seg=seg)
    C = np.vstack([srgb(rows[0][2])[None]] + [np.tile(srgb(q), (seg, 1)) for _, _, q in rows] + [srgb(rows[-1][2])[None]])
    b.add(name, (V, F), None, bone, tint=lit(V, F, C, k), fuse=False, mirror=mirror, surface="metal")


def metal(b, name, shape, colour, bone, mirror=False, k=1.0):
    V, F = outward(shape)
    b.add(name, (V, F), None, bone, tint=lit(V, F, np.tile(srgb(colour), (len(V), 1)), k), fuse=False, mirror=mirror, surface="metal")


def studs(b, name, places, r, colour, bone, mirror=False):
    """Round bosses at places [(point, outward)...], one piece."""
    V, F = [], []
    for p, n in places:
        v, f = lathe(p, n, [(0, -0.004), (r, -0.004), (r * 0.98, r * 0.25), (r * 0.7, r * 0.66), (0, r * 0.85)], seg=9)
        F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    metal(b, name, (np.array(V), F), colour, bone, mirror=mirror)


def on(T, a, h, lift=0.0):
    """A place on a turned solid a radians round from its front, and the way out of it there."""
    p = T.at([a * T.R], [h], lift)[0]; q = T.at([a * T.R], [h], lift + 0.01)[0]
    return p, unit(*(q - p))


def hoop(b, name, T, z0, z1, lift, colour, bone="body", seg=64, sunk=0.012, mirror=False):
    """A band round a turned solid, from height z0 to z1, standing lift off it, its edges eased."""
    r = lambda z: float(np.interp(z, T.h, T.r)); e = min(0.0035, (z1 - z0) * 0.3)
    P = [(r(z0) - sunk, z0), (r(z0) + lift * 0.6, z0), (r(z0 + e) + lift, z0 + e)] + [(r(z) + lift, z) for z in np.linspace(z0 + e, z1 - e, 4)[1:-1]] + [(r(z1 - e) + lift, z1 - e), (r(z1) + lift * 0.6, z1), (r(z1) - sunk, z1)]
    a, s = axes(T.d); V = []
    for q, h in P:
        for t in np.linspace(0, 2 * math.pi, seg, endpoint=False):
            V.append(T.c + T.d * h + q * (math.cos(t) * a + math.sin(t) * s))
    m = len(P); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) % m * seg + (j + 1) % seg, (i + 1) % m * seg + j] for i in range(m) for j in range(seg)]
    metal(b, name, (np.array(V), F), colour, bone, mirror=mirror)


# ---- the bell -----------------------------------------------------------------------------------------------------------------------
BANDS = ((0.776, 0.852), (0.606, 0.686), (0.432, 0.542))               # the three friezes
BROW = 0.055


def add_bell(b):
    b.add("bell", lathe((0, 0, 0), (0, 0, 1), [(0, 0.907)] + [(r, z) for r, z in spline([(r, z, 0) for r, z in PROF], per=4)[:, :2]] + [(0.31, 0.297), (0.297, 0.3), (0.285, 0.33), (0.24, 0.4), (0.15, 0.44), (0, 0.45)], seg=80), GREEN, "body")
    b.paint(lambda P: inside(np.hypot(P[:, 0], P[:, 1]) - np.interp(P[:, 2], [0.29, 0.33, 0.4, 0.45], [0.303, 0.297, 0.255, 0.16]), 0.004) * inside(P[:, 2] - 0.47, 0.01), HOLLOW)
    b.paint(lambda P: 0.6 * inside(P[:, 2] - 0.322, 0.006), GREEN3)
    b.paint(lambda P: 0.55 * np.exp(-((np.arctan2(P[:, 0], -P[:, 1]) - 0.95) / 0.16) ** 2), GREEN2)                                 # the light down one side
    T = SKIN_
    at2 = lambda u, z, l=0.0: (T.at(u, z, l), None)
    W = 2 * math.pi * SR
    for i, (z0, z1) in enumerate(BANDS):
        hoop(b, f"frieze{i}", T, z0, z1, 0.007, FRIEZE)
        hoop(b, f"rimlow{i}", T, z0 - 0.009, z0 + 0.009, 0.0165, GOLD)
        hoop(b, f"rimtop{i}", T, z1 - 0.009, z1 + 0.009, 0.0165, GOLD)
    st = dict(fuse=False, surface="metal")
    # the upper frieze: scrolls running into one another, a boss at every fourth part
    z0, z1 = BANDS[0]; zc, hh = (z0 + z1) / 2, (z1 - z0) / 2 - 0.011
    def running(n, tag, r, half, lift, off):
        """Scrolls in pairs, one rolled over at the top and one at the foot, a line running from each to the other."""
        for i in range(n):
            u = (i + off) / n * W - W / 2; e = W / n * 0.235
            L = curl((u - e, zc), r, 1.25, 90, hand=-1, n=18, r0=0.18) + curl((u + e, zc), r, 1.25, -90, hand=-1, n=18, r0=0.18)[::-1]
            b.add(f"{tag}{i}", relief(at2, L, [half * 0.7, half, half, half, half * 0.7], lift, sunk=0.004, per=1), FRIEZE2, "body", **st)
    running(8, "scroll", hh * 0.84, 0.0062, 0.0135, 0.5)
    studs(b, "bosses", [on(T, 2 * math.pi * i / 8, zc, 0.006) for i in range(8)], 0.0125, GOLD2, "body")
    # the middle one: a key pattern, but where the eyes look out
    z0, z1 = BANDS[1]; zc, hh = (z0 + z1) / 2, (z1 - z0) / 2 - 0.013
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16 - math.pi
        if abs(a) < 0.72:
            continue
        g = 1 if a > 0 else -1; w = W / 16 * 0.4
        K = [(-1, -1), (-1, 1), (0.85, 1), (0.85, -0.35), (-0.25, -0.35), (-0.25, 0.3)]
        b.add(f"key{i}", relief(at2, [(a * SR + g * x * w, zc + z * hh * 0.86) for x, z in K], 0.005, 0.0135, sunk=0.004, sharp=True, per=2), FRIEZE2, "body", **st)
    # the lower one, broad: a wave of greater scrolls with a lozenge in every other trough
    z0, z1 = BANDS[2]; zc, hh = (z0 + z1) / 2, (z1 - z0) / 2 - 0.013
    running(6, "wave", hh * 0.84, 0.0085, 0.0145, 0.5)
    studs(b, "lozenges", [on(T, 2 * math.pi * i / 6, zc + g, 0.006) for i in range(6) for g in (-0.02, 0.02)], 0.0135, GOLD2, "body")
    for i in range(6):
        for g in (1, -1):
            u = (i + 0.5) / 6 * W - W / 2 + g * W / 12 * 0.93
            b.add(f"bar{i}{g}", relief(at2, [(u - g * W / 12 * 0.14, zc - hh), (u - g * W / 12 * 0.14, zc + hh)], 0.0045, 0.0125, sunk=0.004, sharp=True, per=3), FRIEZE2, "body", **st)
    # bosses between them, and one row more under the dome
    studs(b, "row0", [on(T, 2 * math.pi * (i + 0.5) / 14, 0.735, 0.0) for i in range(14)], 0.0135, GOLD2, "body")
    studs(b, "row1", [on(T, 2 * math.pi * (i + 0.5) / 16, 0.577, 0.0) for i in range(16)], 0.0145, GOLD2, "body")
    # where the green has gone to rust: a few broad blots, on the dome, the shoulder and the skirt
    rs = np.random.RandomState(2437)
    for i, (a, z, w, h_) in enumerate(((0.75, 0.878, 0.055, 0.014), (1.0, 0.745, 0.038, 0.013), (0.55, 0.36, 0.075, 0.018), (-0.62, 0.372, 0.06, 0.016), (-0.15, 0.335, 0.05, 0.011), (2.7, 0.365, 0.07, 0.018), (-2.4, 0.745, 0.045, 0.014), (3.5, 0.36, 0.05, 0.014), (2.2, 0.875, 0.045, 0.012), (1.45, 0.352, 0.055, 0.015))):
        q = np.linspace(0, 2 * math.pi, 13, endpoint=False); r = 1 + rs.uniform(-0.38, 0.3, 13)
        b.add(f"rust{i}", cutout(T.at, [(a * SR + w * r_ * math.cos(t) * 0.7, z + h_ * r_ * math.sin(t)) for t, r_ in zip(q, r)], 0.0022, 0.007, 0.03), RUST, "body", **st)


def add_face(b):
    """The slit the eyes look out of, and the brows over it."""
    T = SKIN_; at2 = lambda u, z, l=0.0: (T.at(u, z, l), None)
    O = [(-0.142, 0.668), (-0.125, 0.677), (0.125, 0.677), (0.142, 0.668), (0.138, 0.64), (0.112, 0.617), (0.05, 0.614), (0, 0.62), (-0.05, 0.614), (-0.112, 0.617), (-0.138, 0.64)]
    b.add("slit", cutout(T.at, O, 0.0095, 0.01, 0.025), SLOT, "body", fuse=False, surface="metal")
    for s in (1, -1):
        L = [(s * 0.164, 0.66), (s * 0.142, 0.698), (s * 0.08, 0.706), (s * 0.002, 0.663)]
        b.add(f"brow{s}", relief(at2, L, [0.009, 0.0135, 0.0155, 0.0125], 0.032, sunk=0.004, per=7, sharp=True), GOLD, "body", fuse=False, surface="metal")
        b.add(f"browlight{s}", relief(at2, [(u, z + 0.004) for u, z in L], [0.002, 0.0055, 0.0065, 0.002], 0.036, sunk=-0.028, per=7, sharp=True), GOLD2, "body", fuse=False, surface="metal")


# ---- the spires and the ring of bells --------------------------------------------------------------------------------------------------
def spire(b, name, c, d, s, flare=1.0):
    R = [(0.056, -0.02, SPIRE), (0.056, 0.012, SPIRE), (0.049, 0.018, GOLD3), (0.045, 0.022, SPIRE), (0.045, 0.05, SPIRE), (0.058 * flare, 0.058, GOLD), (0.06 * flare, 0.068, GOLD), (0.057 * flare, 0.078, GOLD), (0.046, 0.083, SPIRE2), (0.037, 0.115, SPIRE2),
         (0.0275, 0.165, SPIRE), (0.0245, 0.187, SPIRE), (0.0305, 0.191, GOLD), (0.0305, 0.203, GOLD), (0.022, 0.207, SPIRE), (0.0265, 0.214, SPIRE2), (0.0265, 0.226, SPIRE2), (0.0165, 0.232, SPIRE), (0.0145, 0.25, SPIRE), (0.0205, 0.262, GOLD), (0.0185, 0.274, SPIRE2), (0.011, 0.3, SPIRE2), (0.003, 0.33, SPIRE2)]
    thrown(b, name, c, d, [(r * s, h * s, q) for r, h, q in R], "body", seg=18)
    c, d = np.array(c, float), unit(*d); a, q = axes(d)
    studs(b, name + "studs", [(c + d * 0.068 * s + (math.cos(t) * a + math.sin(t) * q) * 0.058 * s * flare, math.cos(t) * a + math.sin(t) * q) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.0085 * s, GOLD2, "body")


def add_crown(b):
    spire(b, "spire", (0, 0, 0.897), (0, 0, 1), 1.0)
    for s in (1, -1):
        spire(b, f"sidespire{s}", (0.112 * s, 0.0, 0.882), (0.4 * s, 0, 1), 0.8, flare=1.16)


def add_bells(b):
    n = 14
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; o = np.array([math.sin(a), -math.cos(a), 0]); low = i % 2
        p = o * (0.3 if not low else 0.29) + np.array([0, 0, 0.297]); z = np.array([0, 0, 1.0]); t = np.cross(z, o)
        drop = 0.034 if not low else 0.066
        # its link through the rim, and the crown it hangs by
        m = p - z * drop / 2 + z * 0.006; hz = drop / 2 + 0.01
        b.add(f"link{i}", loop([m + o * 0.011 * math.cos(q) + z * hz * math.sin(q) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)], 0.0046, seg=6, per=2), GOLD3, "body", fuse=False, surface="metal")
        tilt = unit(*(z + o * (-0.1) + t * 0.12 * math.sin(2.3 * i)))
        c = p - z * drop
        rows = [(0.0405, -0.079, BELL3), (0.0455, -0.081, BELL2), (0.047, -0.075, BELL2), (0.039, -0.064, BELL), (0.0335, -0.05, BELL), (0.034, -0.046, BELL2), (0.034, -0.042, BELL2), (0.031, -0.038, BELL), (0.029, -0.02, BELL), (0.023, -0.009, BELL2), (0.011, -0.003, BELL2), (0.009, 0.006, BELL)]
        thrown(b, f"chime{i}", c, tilt, rows, "body", seg=16)
        b.add(f"clapper{i}", outward(lathe(c - tilt * 0.084, tilt, [(0, -0.01), (0.009, -0.007), (0.012, 0.0), (0.008, 0.008), (0, 0.01)], seg=8)), BELL3, "body", fuse=False, surface="metal")


# ---- the arms --------------------------------------------------------------------------------------------------------------------------
def slabbox(c, X, Y, Z, hx, hy, hz, ch=0.28):
    """A plate with its corners cut: half sizes along three directions."""
    e = min(hx, hy, hz) * ch; P = []
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                for a, q, r in ((e, 0, 0), (0, e, 0), (0, 0, e)):
                    P.append(c + X * sx * (hx - a) + Y * sy * (hy - q) + Z * sz * (hz - r))
    return hull(P, merge=2)


def add_arms(b):
    kw = dict(mirror=True)
    A = "arm{s}"
    # the shoulder: an axle out of the bell and a dished plate
    thrown(b, "axle", (0.17, 0, 0.742), (1, 0, 0.02), [(0.052, 0.0, IRON), (0.052, 0.045, IRON), (0.064, 0.047, GOLD), (0.066, 0.056, GOLD2), (0.06, 0.063, GOLD), (0.046, 0.065, IRON), (0.046, 0.08, IRON)], A, seg=26, **kw)
    thrown(b, "pauldron", (0.236, 0, 0.744), (1, 0, 0.12), [(0.07, 0.0, GOLD3), (0.081, 0.002, GOLD), (0.083, 0.01, GOLD2), (0.078, 0.017, GOLD), (0.071, 0.019, FRIEZE), (0.066, 0.034, FRIEZE), (0.066, 0.036, GOLD), (0.063, 0.043, GOLD2), (0.056, 0.047, GREEN), (0.05, 0.05, GREEN)], A, seg=26, **kw)
    # the upper arm: a bent pipe of green bronze, ringed twice
    L = spline([(0.255, 0.0, 0.748), (0.315, -0.004, 0.742), (0.352, -0.012, 0.7), (0.368, -0.024, 0.645), (0.376, -0.03, 0.615)], n=25)
    V, F = tube(L, np.interp(np.linspace(0, 1, 25), [0, 0.35, 0.8, 1], [0.058, 0.06, 0.052, 0.05]), seg=20, per=1)
    metal(b, "upper", (V, F), GREEN, A, **kw)
    for i, (t, r, w) in enumerate(((0.52, 0.0635, 0.013), (0.68, 0.06, 0.013))):
        j = int(t * 24); d = unit(*(L[j + 1] - L[j - 1]))
        thrown(b, f"cuffring{i}", L[j], d, [(r * 0.8, -w, GOLD3), (r * 0.98, -w, GOLD), (r * 1.03, -w * 0.4, GOLD2), (r * 1.03, w * 0.4, GOLD2), (r * 0.98, w, GOLD), (r * 0.8, w, GOLD3)], A, seg=22, **kw)
    # the elbow: a barrel of iron between two bosses
    E, W = np.array([0.379, -0.034, 0.6]), np.array([0.414, -0.098, 0.4]); d = unit(*(W - E))
    metal(b, "elbow", tube([E + (-0.004, 0.004, 0.03), E, E + d * 0.05], [0.042, 0.044, 0.043], seg=18, per=2), IRON, A, **kw)
    hinge = unit(0.35, -1, 0.0)
    thrown(b, "hinge", E + d * 0.012 - hinge * 0.056, hinge, [(0.03, 0.0, GOLD), (0.033, 0.004, GOLD2), (0.024, 0.01, IRON), (0.024, 0.102, IRON), (0.033, 0.106, GOLD), (0.034, 0.112, GOLD2), (0.022, 0.117, GOLD), (0.012, 0.118, GOLD3), (0.01, 0.124, GOLD2)], A, seg=20, **kw)
    # the forearm: a drum of green, an iron band riveted round each end
    G = E + d * 0.05; H_ = float(np.linalg.norm(W - G))
    R = lambda f: 0.064 + 0.012 * f
    thrown(b, "forearm", G, d, [(0.05, 0.0, IRON), (R(0), 0.0, IRON), (R(0), H_, GREEN3), (0.05, H_, GREEN3)], A, seg=28, **kw)
    drum = Turned(W, -d, [(R(1), 0.0), (R(0.66), H_ * 0.33), (R(0.33), H_ * 0.67), (R(0), H_)], 0.07)
    hoop(b, "drumskin", drum, 0.012, H_ - 0.004, 0.002, GREEN, A, seg=28, **kw)
    for i, (z0, z1) in enumerate(((-0.006, 0.026), (H_ - 0.026, H_ + 0.004))):
        hoop(b, f"bandiron{i}", drum, z0, z1, 0.0085, IRON2 if i else IRON, A, seg=28, **kw)
        studs(b, f"bandstuds{i}", [on(drum, 2 * math.pi * j / 9 + 0.2, (z0 + z1) / 2, 0.0085) for j in range(9)], 0.0075, GOLD2, A, **kw)
    # its shield, on the outer side, a point standing up past the elbow
    a0 = 0.07 * 1.25
    O = [(0.0, H_ + 0.085), (0.026, H_ + 0.045), (0.055, H_ + 0.012), (0.062, H_ * 0.62), (0.052, H_ * 0.34), (0.026, H_ * 0.2), (0.0, H_ * 0.13)]; O = O + [(-u, z) for u, z in O[-2:0:-1]]
    c = np.array([0, H_ * 0.62])
    def plate(u, v, l):
        return drum.at(np.asarray(u) + a0, np.minimum(v, H_ * 0.99), l) - np.asarray(d)[None] * np.maximum(np.asarray(v) - H_ * 0.99, 0)[:, None]
    b.add("shieldrim", cutout(plate, O, 0.0215, 0.02, 0.03), GOLD, A, fuse=False, surface="metal", **kw)
    b.add("shield", cutout(plate, [tuple(c + (np.array(p) - c) * 0.8) for p in O], 0.0255, 0.02, 0.03), FRIEZE, A, fuse=False, surface="metal", **kw)
    b.add("shieldbar", cutout(plate, [(-0.05, H_ * 0.62), (0.05, H_ * 0.62), (0.05, H_ * 0.52), (-0.05, H_ * 0.52)], 0.0285, 0.02, 0.03), GOLD, A, fuse=False, surface="metal", **kw)
    P = plate(np.array([0.0, 0.0]), np.array([H_ * 0.9, H_ * 0.36]), np.array([0.024, 0.024])); Q = plate(np.array([0.0, 0.0]), np.array([H_ * 0.9, H_ * 0.36]), np.array([0.034, 0.034]))
    studs(b, "shieldboss", [(p, unit(*(q - p))) for p, q in zip(P, Q)], 0.0145, GOLD2, A, **kw)
    # the hand: a plated back, four fingers of three plates half closed, a thumb toward the body
    Z = unit(*(d + np.array([0.02, -0.06, -0.35]))); X = unit(*(np.array([0.72, 0.5, 0]) - Z * (np.array([0.72, 0.5, 0]) @ Z))); Y = np.cross(Z, X)          # X out of the back of the hand
    if Y[1] > 0:
        Y = -Y                                                             # Y toward the forefinger
    o = W + Z * 0.012
    def grown(name, shape, colour):                                        # a hand a quarter larger, from the wrist out: beside the drum it was lost
        V, F = shape
        metal(b, name, (W + (np.asarray(V) - W) * 1.25, F), colour, A, **kw)
    metal(b, "wrist", tube([W - Z * 0.02, W + Z * 0.02], [0.046, 0.044], seg=16, per=1), IRON, A, **kw)
    grown("palm", slabbox(o + Z * 0.046, X, Y, Z, 0.027, 0.052, 0.042), GREEN3)
    grown("back", slabbox(o + Z * 0.044 + X * 0.02, X, Y, Z, 0.017, 0.055, 0.044), GREEN)
    grown("backplate", slabbox(o + Z * 0.036 + X * 0.034, X, Y, Z, 0.009, 0.034, 0.03), IRON2)
    for i, y in enumerate((0.042, 0.014, -0.014, -0.042)):
        q, L0, p = 0.12, (0.94, 1.05, 1.0, 0.86)[i], o + Z * 0.092 + X * 0.012 + Y * y
        for j, (ln, w) in enumerate(((0.044, 0.0145), (0.036, 0.0138), (0.03, 0.0125))):
            z = unit(*(Z * math.cos(q) - X * math.sin(q))); x = unit(*(X * math.cos(q) + Z * math.sin(q))); ln *= L0
            grown(f"finger{i}{j}", slabbox(p + z * ln / 2, x, Y, z, w * 1.08, w, ln / 2 + 0.0015), (GREEN, GREEN2, GREEN)[j])
            p = p + z * ln; q += (0.42, 0.55, 0)[j]
    t0 = o + Z * 0.02 + Y * 0.05 - X * 0.012
    grown("thumbroot", tube([t0 - Y * 0.012, t0 + Y * 0.012], [0.02, 0.02], seg=12, per=1), GOLD)
    for j, (z, ln, w) in enumerate(((unit(*(Z * 0.75 + Y * 0.5 - X * 0.35)), 0.046, 0.0175), (unit(*(Z * 1.0 + Y * 0.05 - X * 0.4)), 0.042, 0.0162))):
        y = unit(*np.cross(z, X)); x = np.cross(y, z)
        grown(f"thumb{j}", slabbox(t0 + Y * 0.012 + z * ln / 2, x, y, z, w, w, ln / 2 + 0.002), (GREEN, GREEN2)[j]); t0 = t0 + z * ln


# ---- the eyes: two lights in the slit ------------------------------------------------------------------------------------------------------
EU, EZ, EW, EH = 0.066, 0.6465, 0.0365, 0.0265


def light(b, name, outline, lift, two=None):
    V, F = cutout(SKIN_.at, outline, lift, 0.006, 0.012)
    C = np.tile(srgb(RED), (len(V), 1))
    if two is not None:
        u = np.arctan2(V[:, 0], -V[:, 1]) * SR; r = np.hypot((u - two[0]) / (EW * 0.62), (V[:, 2] - two[1]) / (EH * 0.62))
        h = np.clip(1.25 - r, 0, 1)[:, None]; C = C * (1 - h) + srgb(HOT) * h
    b.add(name, (V, F), None, "body", tint=C, fuse=False, glow=GLOW, surface="metal")


def eyes(b, state):
    for s in (1, -1):
        O = np.array([(-1.0, -0.2), (-0.75, 0.1), (-0.3, 0.42), (0.2, 0.68), (0.7, 0.86), (1.0, 0.5), (1.0, -0.1), (0.75, -0.65), (0.3, -0.95), (-0.25, -0.95), (-0.72, -0.72)])
        if state == "Fierce":
            O[:, 1] = np.minimum(O[:, 1], -0.12 + 0.42 * O[:, 0])
        at = lambda pts: [(s * (EU + u * EW), EZ + v * EH) for u, v in pts]
        if state in ("Open", "Fierce"):
            light(b, f"eye{s}", at(O), 0.0155, two=(s * EU, EZ - 0.1 * EH - (0.3 * EH if state == "Fierce" else 0)))
        elif state == "Squeeze":
            for j in (1, -1):
                light(b, f"eye{s}{j}", stroke(at([(-0.9, 0.0), (0.0, 0.38 * j), (0.9, 0.78 * j)]), [0.005, 0.0125, 0.008], n=9), 0.0155 + 0.0006 * j)
        else:
            f = (lambda u: 0.1 - 0.62 * (1 - u * u)) if state == "Shut" else (lambda u: -0.45 + 0.85 * (1 - u * u))
            light(b, f"eye{s}", stroke(at([(u, f(u)) for u in np.linspace(-0.95, 0.95, 7)]), [0.005, 0.0135, 0.015, 0.0135, 0.005], n=15), 0.0155)


def dotakuron(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_bell(b); add_face(b); add_crown(b); add_bells(b); add_arms(b)
    b.build(voxel=0.0115, smooth=2, band=0.006, wband=0.03)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(lambda st: eyes(b, st)); k.build = plain
    k.export(out)


if __name__ == "__main__":
    dotakuron(*args())
