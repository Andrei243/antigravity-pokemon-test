# Snareflat (No. 5618 of our own, grown from Galarian Stunfisk) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/snareflat.py -- <the export's Snareflat.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5618-Snareflat.jpg) and its three views: Stunfisk's trap grown over a
# whole low body: a domed back of riveted plates, brown under moss green with bare steel at the jaw's hinges; along its
# front one great mouth from side to side between yellow lips, a row of steel teeth above and two below, the second
# standing behind the first on a gum of its own; two staring eyes in steel rings on the brow; a fringe of brown and green
# weed all round under the plates; four stumps with steel claws and a loose steel plate for a tail.
# It is written about a unit wide, and set at the model's size by glacirune.Bird: dome(x, y) is the back's surface, whose
# rim is drawn up in front to arch over the mouth.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, slab, torus, srgb, inside, smoothstep, unit, spline, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
cutout = sibling("totemsight").cutout
kelp = sibling("kelpdrake").kelp
states = sibling("raitenko").states
noise = sibling("verdigrand").noise
rounded = sibling("tuskendon").rounded

BROWN, BROWNLT, BROWNDK, GREEN, GREENLT, RUST = "#6A503C", "#83664E", "#3A2C22", "#5E5A38", "#77734A", "#7C3C20"
STEEL, STEELLT, STEELDK = "#76807F", "#AAB4B4", "#454D50"
LIP, LIPLT, LIPDK, GUM, MAW = "#C4A02A", "#D6B63C", "#8A6C1A", "#7C5E2A", "#1C1310"
WHITE, IRIS, INK = "#DDD9C2", "#7F8672", "#14120F"
WEED = (("#2A2816", "#514E28", "#7A7440"), ("#33241A", "#604528", "#8A683A"), ("#25281A", "#474C2A", "#6A7040"))

SIZE = 0.56
A_, B_, Y0, TOP = 0.415, 0.325, 0.0, 0.405                                    # the plan's half axes, its middle, its height
GAPE = 66.0                                                                    # how far round the mouth reaches, in degrees


def bearing(x, y):
    return np.degrees(np.arctan2(np.asarray(x, float) / A_, -(np.asarray(y, float) - Y0) / B_))


def arch(a):
    """1 at the middle of the mouth, nought at its corners and beyond."""
    return np.cos(np.clip(np.abs((np.asarray(a, float) + 180) % 360 - 180) / GAPE, 0, 1) * math.pi / 2) ** 1.15


rim = lambda a: 0.178 + 0.128 * arch(a)
chin = lambda a: 0.178 - 0.102 * arch(a)


def dome(x, y, l=0.0):
    x, y, l = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(l, float))
    def f(x, y):
        r = np.hypot(x / A_, (y - Y0) / B_); z0 = rim(bearing(x, y)); return z0 + (TOP - z0) * np.clip(1 - np.clip(r / 1.1, 0, 1) ** 2.3, 0, 1) ** 0.72
    h = 0.004; z = f(x, y); n = np.stack([-(f(x + h, y) - f(x - h, y)) / (2 * h), -(f(x, y + h) - f(x, y - h)) / (2 * h), np.ones_like(z)], -1); n[..., :2] = np.clip(n[..., :2], -2.2, 2.2); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.stack([x, y, z], -1) + n * l[..., None]


def plan(a, r=1.0):
    """A place in plan: a degrees round from the front toward +X, r of the way out."""
    t = np.radians(np.asarray(a, float)); return np.stack([A_ * r * np.sin(t), Y0 - B_ * r * np.cos(t)], -1)


def metal(b, name, shape, tones, bone="body", **kw):
    V, F = shape; C = np.zeros((len(V), 3)); W = np.zeros(len(V))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= np.linalg.norm(n) + 1e-12; c = ramp([np.clip(0.42 + 0.34 * n[2] - 0.3 * n[1] + 0.2 * n[0], 0, 1)], [(0, tones[0]), (0.5, tones[1]), (1, tones[2])])[0]; C[f] += c; W[f] += 1
    b.add(name, shape, None, bone, tint=C / np.maximum(W, 1)[:, None], fuse=False, surface="metal", **kw)


# ---- the back --------------------------------------------------------------------------------------------------------------------
def coat(V, bare=None, seed=0.0):
    """Brown iron, moss green in patches, rust where it bled; bare: how far each point is worn to the steel."""
    m = noise(V, 0.55, 2.0 + seed); f = noise(V, 1.5, 5.0); C = ramp(np.clip(0.3 + 0.7 * f, 0, 1), [(0, "#5A4332"), (0.5, BROWN), (1, BROWNLT)])
    G = ramp(np.clip(f, 0, 1), [(0, GREEN), (1, GREENLT)]); w = smoothstep(0.585, 0.615, m + 0.1 * smoothstep(0.26, 0.4, V[:, 2]))[:, None]; C = C + (G - C) * w
    r = smoothstep(0.76, 0.8, noise(V, 1.1, 9.0))[:, None]; C = C + (srgb(RUST) - C) * r * 0.8
    if bare is not None:
        S = ramp(np.clip(0.2 + f * 0.8, 0, 1), [(0, "#626C6C"), (1, "#8C9696")]); C = C + (S - C) * bare[:, None]
    return C


def plate(b, name, O, lift, rivets=(), bare=None, seed=0.0, thick=0.03):
    """A plate let down on the back: a dark edge, its face a step above it, and rivets at its corners."""
    O = [np.array(p) for p in rounded(O, 0.14)]; c = np.mean(O, 0)
    V, F = cutout(dome, O, lift, thick, 0.055); b.add(name + "edge", (V, F), BROWNDK, "body", fuse=False, surface="metal")
    I = []
    for p in O:
        d = c - p; I.append(p + d / np.linalg.norm(d) * 0.0085)
    V, F = cutout(dome, I, lift + 0.0085, 0.012, 0.042); b.add(name, (V, F), None, "body", tint=coat(V, None if bare is None else bare(V), seed), fuse=False, surface="metal")
    for i, (x, y) in enumerate(rivets):
        p = dome(x, y, lift + 0.0085); b.add(f"{name}rivet{i}", ell(p, (0.0115, 0.0115, 0.0095), sub=2), "#5E3A28", "body", fuse=False, surface="metal")


def add_back(b):
    # what shows in the seams
    na, nr = 72, 12; a, r = np.meshgrid(np.linspace(0, 360, na), np.linspace(0.02, 1.0, nr), indexing="ij"); P = plan(a, r); G = dome(P[..., 0], P[..., 1], -0.004)
    b.add("underback", outward(sheet(lambda *_: G, na, nr, 0.02)), "#241B15", "body", fuse=False, surface="metal")
    R1 = 0.70; arc = lambda a0, a1, r, s, n=7: [plan(q, r) * (s, 1) for q in np.linspace(a0, a1, n)]
    for s, t in ((1, "R"), (-1, "L")):
        e = 0.006
        # by the brow, over the middle and behind: three plates either side of a seam
        front = [(e * s, -0.105)] + [(e * s, Y0 - B_ * 0.995)] + arc(10, 54, 0.995, s, 6) + arc(61, 67, 0.84, s, 2) + [plan(72, R1) * (s, 1)]
        plate(b, "front" + t, front, 0.02, [(0.29 * s, -0.115), (0.06 * s, -0.135)], seed=0.0 if s > 0 else 1.3)
        plate(b, "mid" + t, [(e * s, -0.092)] + arc(75, 112, R1, s, 5) + [(e * s, 0.082)], 0.013, [(0.255 * s, -0.055), (0.24 * s, 0.045)], seed=0.6 if s > 0 else 2.1)
        plate(b, "rear" + t, [(e * s, 0.096)] + arc(116, 178, R1 * 1.02, s, 7), 0.007, [(0.2 * s, 0.12), (0.075 * s, 0.195)], seed=1.7 if s > 0 else 0.4)
        # and the skirt of three outside them, the first worn to the steel where the jaw hinges
        worn = lambda V, s=s: smoothstep(0.02, 0.05, (np.hypot(V[:, 0] / A_, V[:, 1] / B_) - 0.88 + 0.25 * (noise(V, 1.2, 3.0) - 0.5)) * 1.0 - 0.18 * np.clip(V[:, 1] + 0.03, 0, 1))
        for i, (a0, a1, l) in enumerate(((56, 92, 0.026), (91, 132, 0.018), (131, 178.5, 0.011))):
            o1 = 1.07 if i else 1.1
            plate(b, f"skirt{i}{t}", arc(a0, a1, 0.735 if i else 0.76, s, 6) + arc(a1 - 1, a0 + 1, o1, s, 7), l, [plan(q, 0.99) * (s, 1) for q in np.linspace(a0 + 8, a1 - 8, 2)], bare=worn if i == 0 else None, seed=i * 0.9 + (0.5 if s < 0 else 0))
    # cracks in the brow
    for i, L in enumerate(([(0.205, -0.262), (0.222, -0.225), (0.213, -0.19), (0.238, -0.155)], [(-0.23, -0.24), (-0.222, -0.2), (-0.245, -0.17)])):
        P = spline([(*p, 0) for p in L], n=9)[:, :2]; b.add(f"crack{i}", outward(tube(dome(P[:, 0], P[:, 1], 0.0285), [0.0045] * 8 + [0.001], seg=5, per=1)), "#2A1E16", "body", fuse=False, surface="metal")


# ---- the mouth ----------------------------------------------------------------------------------------------------------------------
def lipline(a, up, r=1.0, dz=0.0):
    p = plan(a, r); return np.stack([p[..., 0], p[..., 1], (rim(a) if up else chin(a)) + dz], -1)


def tooth(b, name, p, d, L, w, tones, out_):
    """A steel tooth: broad at its root, three-sided before, a blunt point."""
    d = unit(*d); o = np.array(out_, float); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
    ring = lambda f, k: [p + d * L * f + x * w * k, p + d * L * f + (x * 0.42 + o * 0.62) * w * k, p + d * L * f + (-x * 0.42 + o * 0.62) * w * k, p + d * L * f - x * w * k, p + d * L * f - o * w * k * 0.7]
    metal(b, name, hull(ring(-0.1, 0.9) + ring(0.12, 1.0) + ring(0.55, 0.66) + ring(0.97, 0.1), merge=2.0), tones)


def add_mouth(b):
    b.add("maw", ell((0, 0.02, 0.18), (0.37, 0.235, 0.135), sub=4), MAW, "body", fuse=False, surface="skin")
    b.add("throat", ell((0, -0.03, 0.1), (0.35, 0.265, 0.04), sub=3), MAW, "body", fuse=False, surface="skin")       # no daylight between the gum and the dark
    # the lower jaw: a bowl under its lip, brown without
    na, nv = 45, 9; a, v = np.meshgrid(np.linspace(-GAPE - 6, GAPE + 6, na), np.linspace(0, 1, nv), indexing="ij"); p = plan(a, 0.985 - 0.4 * v ** 1.7); z = chin(a) + (0.05 - chin(a)) * np.sin(v * math.pi / 2)
    G = np.stack([p[..., 0], p[..., 1], z], -1); V, F = outward(sheet(lambda *_: G, na, nv, 0.03)); b.add("jaw", (V, F), None, "body", tint=coat(V, seed=3.1) * 0.85, fuse=False, surface="metal")
    a, v = np.meshgrid(np.linspace(-GAPE, GAPE, 41), np.linspace(0, 1, 6), indexing="ij"); p = plan(a, 0.97 - 0.36 * v); G = np.stack([p[..., 0], p[..., 1], chin(a) + 0.004 + 0.012 * np.sin(v * math.pi) - 0.02 * v], -1)
    b.add("gum", outward(sheet(lambda *_: G, 41, 6, 0.02)), "#4A3420", "body", fuse=False, surface="skin")
    L = np.linspace(-GAPE * 0.9, GAPE * 0.9, 31); b.add("gum2", outward(tube(lipline(L, False, 0.8, 0.012 + 0.012 * arch(L)), [0.008] + [0.0165] * 29 + [0.008], seg=8, per=1)), GUM, "body", fuse=False, surface="skin")
    # the lips
    for up, n in ((True, "U"), (False, "D")):
        L = np.linspace(-GAPE - 2, GAPE + 2, 49); P = lipline(L, up, 1.02 if up else 1.005, 0.006 if up else -0.004); R = np.interp(np.abs(L), [0, 48, GAPE + 2], [0.0205, 0.0185, 0.013]); V, F = outward(tube(P, R, seg=12, per=1))
        j = ((V[:, None] - P[None]) ** 2).sum(2).argmin(1); h = (V - P[j])[:, 2] / R[j]; b.add("lip" + n, (V, F), None, "body", tint=ramp(np.clip(0.5 + 0.5 * h, 0, 1), [(0, LIPDK), (0.4, LIP), (1, LIPLT)]), fuse=False, surface="skin")
    # the teeth: one row above, and below it two, the second standing behind and between the first
    T1, T2 = (STEELDK, "#8C9696", "#CDD5D5"), ("#23292B", "#495254", "#6C7678")
    A1 = np.array([-55, -44.5, -33.5, -22, -9.5, 3.5, 16.5, 28.5, 39, 48.5, 57]); S1 = np.array([0.4, 0.58, 0.76, 0.92, 1.0, 1.0, 1.0, 0.9, 0.74, 0.56, 0.4])
    for i, (q, m) in enumerate(zip(A1, S1)):
        o = plan(q, 1.0); d = np.array([-o[0] * 0.12, 0.05, -1.0]); tooth(b, f"tooth{i}", lipline(q, True, 0.955, -0.01), d, 0.104 * m, 0.031 * (0.35 + 0.65 * m), T1, (o[0], o[1], 0))
    A2 = np.array([-50, -39.5, -28.5, -16.5, -3.5, 9.5, 22, 33.5, 44, 53]); S2 = np.array([0.42, 0.62, 0.8, 0.95, 1.0, 1.0, 0.93, 0.78, 0.6, 0.42])
    for i, (q, m) in enumerate(zip(A2, S2)):
        o = plan(q, 1.0); tooth(b, f"lower{i}", lipline(q, False, 0.955, 0.006), (-o[0] * 0.1, 0.04, 1.0), 0.082 * m, 0.0285 * (0.35 + 0.65 * m), T1, (o[0], o[1], 0))
    for i, q in enumerate(np.array([-45, -34, -22.5, -10, 3, 16, 28, 39, 48.5])):
        m = 0.45 + 0.6 * float(arch(q)); o = plan(q, 1.0); tooth(b, f"second{i}", lipline(q, False, 0.8, 0.024), (-o[0] * 0.05, 0.02, 1.0), 0.118 * m, 0.0255 * (0.4 + 0.6 * m), T2, (o[0], o[1], 0))


# ---- the legs, the weed, the tail ---------------------------------------------------------------------------------------------------------
LEGS = (("fore", 0.225, -0.165, 0.22), ("hind", 0.235, 0.15, 0.5))


def add_legs(b):
    b.add("under", ell((0, 0.04, 0.125), (0.33, 0.24, 0.075)), "#4C3A2C", "body")
    for n, x, y, turn in LEGS:
        d = unit(turn, -1, 0); b.add(n, tube([(x * 0.9, y + 0.01, 0.13), (x, y, 0.08), np.array([x, y, 0.05]) + d * 0.008], [0.076, 0.07, 0.066]), "#5C523A", "body", mirror=True)
        c = np.array([x, y, 0.036]) + d * 0.026; b.add(n + "foot", ell(c, (0.07, 0.074, 0.036)), "#5C4634", "body", mirror=True)
    b.paint(lambda P: smoothstep(0.55, 0.62, noise(P, 0.8, 4.0)), "#53482C", on=["fore", "hind"])


def add_claws(b):
    for n, x, y, turn in LEGS:
        d = unit(turn, -1, 0); w = np.array([-d[1], d[0], 0])
        for i, u in enumerate((-0.042, 0.0, 0.042)):
            e = unit(*(d + w * u * 9)); p = np.array([x, y, 0.036]) + d * (0.082 - 7 * u * u) + w * u; q = [p - e * 0.016 + np.array([math.cos(t) * w[0] * 0.021, math.cos(t) * w[1] * 0.021, math.sin(t) * 0.022]) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
            m = [p + e * 0.02 + np.array([math.cos(t) * w[0] * 0.017, math.cos(t) * w[1] * 0.017, math.sin(t) * 0.018 - 0.002]) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
            metal(b, f"{n}claw{i}", hull(q + m + [p + e * 0.052 - (0, 0, 0.026)], merge=2.0), (STEELDK, "#8C9696", "#C6CECE"), mirror=True)


def add_weed(b):
    """A fringe of weed all round but the mouth: two rows of torn streamers, brown and green, blown outward."""
    rs = np.random.RandomState(5618); n = 0
    for row, (m, r0, z0, L0) in enumerate(((58, 0.93, 0.185, 0.165), (52, 1.0, 0.2, 0.15))):
        for i in range(m):
            a = 66 + (294 - 66) * (i + 0.5 * row + rs.uniform(-0.3, 0.3)) / m; p = plan(a, r0); o = unit(p[0], p[1] * 1.15, 0); s = np.array([-o[1], o[0], 0]); L = L0 * rs.uniform(0.75, 1.15); out_ = rs.uniform(0.2, 0.62) * (1.0 if row else 0.75); w = rs.uniform(-0.35, 0.35)
            q = np.array([p[0], p[1], z0]); P = [q, q + o * L * 0.35 * out_ + s * L * 0.1 * w - (0, 0, L * 0.3), q + o * L * 0.62 * out_ + s * L * 0.4 * w - (0, 0, L * 0.68), q + o * L * 0.95 * out_ + s * L * 0.8 * w - (0, 0, L * (0.98 if row == 0 else 0.86))]
            P = [np.maximum(t, (-9, -9, 0.016)) for t in P]
            kelp(b, f"weed{n}", P, rs.uniform(0.0105, 0.0148), WEED[rs.choice(3, p=[0.45, 0.35, 0.2])], "body", n, face=o * 0.9 + np.array([0, 0, 0.3]), wave=0.008, turns=1.6); n += 1


def add_tail(b):
    X = unit(0.45, 0.89, -0.12); Y = unit(-0.8, 0.42, 0.42); o = np.array([0.085, 0.235, 0.19])
    O = [(0, -0.05), (0.14, -0.068), (0.225, 0.0), (0.14, 0.068), (0, 0.05)]
    metal(b, "tailplate", slab(O, o, X, Y, 0.024), (STEELDK, STEEL, STEELLT), bone="tail"); b.add("tailedge", slab([(u * 1.03 + 0.0, v * 1.12) for u, v in O], o, X, Y, 0.014), "#3A4042", "tail", fuse=False, surface="metal")
    N = unit(*np.cross(X, Y)); N = N * np.sign(N[2]); b.add("tailrivet", ell(o + X * 0.135 + N * 0.012, (0.0125,) * 3, sub=2), RUST, "tail", fuse=False, surface="metal")


# ---- the eyes -----------------------------------------------------------------------------------------------------------------------------
EX, EY, ER = 0.142, -0.225, 0.047


def frame(s):
    n = unit(0.3 * s, -0.88, 0.42); x = unit(*np.cross((0, 0, 1.0), n)); return dome(EX * s, EY, 0.017), n, x, np.cross(n, x)


def round_(c, axes_, r, sub=3):
    V, F = ell((0, 0, 0), r, sub=sub); return outward((c + V[:, :1] * axes_[0] + V[:, 1:2] * axes_[1] + V[:, 2:] * axes_[2], F))


def add_rings(b):
    for s, t in ((1, "R"), (-1, "L")):
        c, n, x, y = frame(s); b.add("socket" + t, round_(c - n * 0.012, (x, y, n), (ER * 1.3, ER * 1.3, ER * 0.42)), "#59554A", "body", fuse=False, surface="metal")
        metal(b, "ring" + t, torus(c + n * 0.008, n, ER * 1.14, ER * 0.25, seg=26, rseg=8), (STEELDK, STEEL, STEELLT))


def lay_eyes(b, state):
    """Staring eyes: a pale ball, its iris and pupil small in the middle of it, and a steel lid that comes down over it."""
    for s, t in ((1, "R"), (-1, "L")):
        c, n, x, y = frame(s); on = lambda u, v, k=1.0: c + (x * u + y * v + n * math.sqrt(max(1 - u * u - v * v, 0.0)) * 0.82) * ER * k
        shown = state in ("Open", "Fierce")
        metal(b, "eyeball" + t, round_(c, (x, y, n), (ER * 1.0, ER * 1.0, ER * 0.82)), (STEELDK, STEEL, STEELLT)) if not shown else b.add("eyeball" + t, round_(c, (x, y, n), (ER, ER, ER * 0.82)), WHITE, "body", fuse=False, surface="skin")
        if shown:
            m = unit(*(n + y * 0.02 - x * 0.06 * s)); u = unit(*np.cross((0, 0, 1.0), m)); v = np.cross(m, u); p = c + n * 0.0
            for nm, r, h, col in (("irisrim", 0.64, 0.79, "#33372F"), ("iris", 0.53, 0.87, IRIS), ("pupil", 0.3, 0.97, INK)):
                b.add(nm + t, round_(p + m * ER * h * 0.82, (u, v, m), (ER * r, ER * r, ER * 0.16)), col, "body", fuse=False, surface="skin")
            b.add("glint" + t, round_(p + m * ER * 0.93 + (v * 0.2 - x * 0.14) * ER, (u, v, m), (ER * 0.1, ER * 0.1, ER * 0.06), sub=2), "#FFFFFF", "body", fuse=False)
            # the lid: a hood of steel over the outer corner; low and slanting inward when it is fierce
            tilt = math.radians((-32 if state == "Open" else 24) * s); drop = 0.42 if state == "Open" else 0.2; e = x * math.cos(tilt) + y * math.sin(tilt); w = np.cross(n, e)
            V, F = ell((0, 0, 0), (1.09, 1.09, 0.95), sub=3); V = V.copy(); V[:, 1] = np.maximum(V[:, 1], drop); metal(b, "lid" + t, outward((c + (V[:, :1] * e + V[:, 1:2] * w + V[:, 2:] * n) * ER, F)), (STEELDK, STEEL, STEELLT))
        else:
            U = np.linspace(-0.8, 0.8, 11); L = {"Shut": [-0.05 - 0.28 * (1 - (U / 0.8) ** 2)], "Smile": [-0.22 + 0.42 * (1 - (U / 0.8) ** 2)], "Squeeze": [0.36 * (U * s + 0.8) / 1.6, -0.36 * (U * s + 0.8) / 1.6]}[state]
            for i, W in enumerate(L):
                b.add(f"line{t}{i}", outward(tube([on(q, h, 1.03) for q, h in zip(U, W)], ER * 0.11, seg=7, per=1) if False else tube([on(q, h, 1.03) for q, h in zip(U, W)], [ER * 0.04] + [ER * 0.1] * 9 + [ER * 0.04], seg=7, per=1)), INK, "body", fuse=False)


def snareflat(src, out):
    k = Kit(src, coat="metal"); b = g.Bird(k, SIZE)
    add_legs(b); add_claws(b); add_back(b); add_mouth(b); add_weed(b); add_tail(b); add_rings(b)
    b.build(voxel=0.0125, smooth=3, band=0.004, wband=0.03)
    states(b, lambda state: lay_eyes(b, state))
    k.export(out)


if __name__ == "__main__":
    snareflat(*args())
