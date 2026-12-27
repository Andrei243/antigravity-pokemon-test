# Pinecitadel (No. 2205 of our own, grown from Forretress) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pinecitadel.py -- <the export's Pinecitadel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2205-Pinecitadel.jpg) and its three views: Forretress's shell built up
# into a fortress and got up on six legs: arches of steel and iron-brown plate rimmed in copper, one over another from the
# hood over its head to its rump, parted at the crown and along both flanks where the fire within shows; four towers and
# a wall with battlements on its back; steel spikes in copper sockets; legs in greaves, each with its own spikes; and at
# the front, right up under the hood, a dark head in a steel helm that comes down between two small red eyes, with a
# pair of pincers that close under its mouth.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, on_ell, spline, outward, args, sibling

lay_eyes = sibling("pincerex").lay_eyes
steady = sibling("tripluma").steady
g = sibling("glacirune")
pg = sibling("pugilord")

STEEL, STEEL2, STEEL3, BROWN, BROWN2 = "#59656C", "#7E8A91", "#47525A", "#594441", "#4B3936"
COPPER, DARK, HIDE, SPIKE, TOWER, TOWER2, SLIT = "#A05F3F", "#2E2624", "#5C4428", "#A2ABB4", "#6B5A52", "#5C4D47", "#1E1817"
FIRE, FIRE2, FIRE3, CLAW, INK = "#F98A26", "#FFBE4E", "#D55A14", "#7A6440", "#170E0B"

# ---- the shell's own surface: phi degrees round from its ridge toward +X, y along it ------------------------------------------
YS = [-0.33, -0.29, -0.235, -0.16, -0.06, 0.05, 0.16, 0.25, 0.31, 0.345, 0.365]
WX = [0.085, 0.142, 0.192, 0.232, 0.25, 0.252, 0.238, 0.2, 0.15, 0.092, 0.03]
WZ = [0.07, 0.126, 0.18, 0.228, 0.258, 0.262, 0.245, 0.196, 0.142, 0.088, 0.03]
Z0 = 0.335


def shell(phi, y):
    phi, y = np.broadcast_arrays(np.asarray(phi, float), np.asarray(y, float)); t = np.radians(phi)
    c = np.cos(t); a, b = np.interp(y, YS, WX), np.interp(y, YS, WZ)
    return np.stack([a * np.sin(t), y, Z0 + np.where(c > 0, b * c, 0.62 * b * c)], -1)


def cowl(phi, y):
    """The hood over the head: an arch that stands on its own feet, low and close over the helm in front and rising into the brown one behind."""
    phi, y = np.broadcast_arrays(np.asarray(phi, float), np.asarray(y, float)); t = np.radians(phi); q = np.clip((y + 0.345) / 0.105, 0, 1)
    a, b = 0.126 + 0.068 * q ** 0.8, 0.128 + 0.118 * q ** 0.85; c = np.cos(t)
    return np.stack([a * np.sin(t), y, 0.262 + b * np.sign(c) * np.abs(c) ** 0.8], -1)


def cowl_nor(phi, y):
    n = pg.outer(cowl, np.float64(phi), np.float64(y)); p = cowl(phi, y) - (0, y, 0.262)
    return n if n @ p > 0 else -n


def nor(phi, y):
    n = pg.outer(shell, np.float64(phi), np.float64(y)); p = shell(phi, y) - (0, y, Z0)
    return n if n @ p > 0 else -n


def bar(k, name, P, N, w, h, colour, bone, **kw):
    """A flat-faced bead along points P that stands h off a surface whose normals are N: one solid to a length."""
    P, N = np.array(P, float), np.array(N, float)
    for i in range(len(P) - 1):
        d = unit(*(P[i + 1] - P[i])); V = []
        for p, n, e in ((P[i], N[i], -1), (P[i + 1], N[i + 1], 1)):
            s = unit(*np.cross(d, n)); q = p + d * e * w * 0.3
            V += [q + s * w - n * h * 0.8, q - s * w - n * h * 0.8, q + s * w * 0.62 + n * h, q - s * w * 0.62 + n * h]
        k.add(f"{name}_{i}", hull(V, merge=2), colour, bone, fuse=False, surface="metal", **kw)


def arch(k, name, phis, lo, hi, lift, thick, colour, rim=None, rims=("lo",), w=0.0105, ends=True, shell=shell, nor=nor):
    """A band of plate bent over the shell: a facet to a step of phis, between the lines lo(phi) and hi(phi)."""
    pt = lambda f, y, o: shell(f, y) + nor(f, y) * o
    for i, (a, b) in enumerate(zip(phis, phis[1:])):
        V = []
        for f in (a, b):
            m = (lo(f) + hi(f)) / 2
            for y in (lo(f), hi(f)):
                V += [pt(f, y, lift), pt(f, y, lift - thick)]
            V.append(pt(f, m, lift + 0.003))
        c = colour if isinstance(colour, str) else colour[i % len(colour)]
        k.add(f"{name}{i}", hull(V, merge=6), c, "body", fuse=False, surface="metal")
    if rim:
        for e, fn in (("lo", lo), ("hi", hi)):
            if e in rims:
                bar(k, f"{name}rim{e}", [pt(f, fn(f), lift) for f in phis], [nor(f, fn(f)) for f in phis], w, 0.0085, rim, "body")
        if ends:
            for j, f in enumerate((phis[0], phis[-1])):
                Y = np.linspace(lo(f), hi(f), 3)
                bar(k, f"{name}end{j}", [pt(f, y, lift) for y in Y], [nor(f, y) for y in Y], w, 0.0085, rim, "body")


def spike(k, name, p, d, L, r, bone, mirror=False, socket=True):
    p, d = np.array(p, float), unit(*d); a = np.cross(d, (0.31, 0.2, 1)); a /= np.linalg.norm(a); b = np.cross(d, a)
    ring = lambda o, w, n=6: [p + d * o + (a * math.cos(t) + b * math.sin(t)) * w for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    if socket:
        k.add(name + "socket", hull(ring(-0.012, r * 1.5) + ring(0.008, r * 1.42) + ring(0.015, r * 1.12), merge=2), COPPER, bone, fuse=False, mirror=mirror, surface="metal")
    k.add(name, hull(ring(-0.01, r) + ring(0.012, r) + [p + d * L], merge=1), SPIKE, bone, fuse=False, mirror=mirror, surface="metal")


# ---- the fortress ---------------------------------------------------------------------------------------------------------------
def add_core(k):
    """The fire within: a glowing mass under the plates, with hotter and duller tongues lying on it."""
    c, r = np.array([0, 0.035, 0.37]), np.array([0.249, 0.262, 0.205])
    k.add("core", outward(ell(c, r, sub=4)), FIRE, "body", fuse=False, glow=FIRE)
    def S(a, z):
        a, z = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(z, float)); q = np.sqrt(np.clip(1 - ((z - c[2]) / r[2]) ** 2, 0.02, 1))
        return np.stack([c[0] + r[0] * q * np.sin(a), c[1] - r[1] * q * np.cos(a), z], -1)
    rs = np.random.RandomState(2205)
    for i, (a, z, w, h, col) in enumerate(((68, 0.325, 15, 0.05, FIRE2), (112, 0.35, 11, 0.045, FIRE2), (90, 0.27, 12, 0.028, FIRE3), (52, 0.265, 9, 0.03, FIRE3), (132, 0.29, 8, 0.03, FIRE3), (88, 0.395, 9, 0.03, FIRE3))):
        for s in (1, -1):
            o = [(a * s + w * math.cos(t) * u, z + h * math.sin(t) * u) for t, u in zip(np.linspace(0, 2 * math.pi, 11)[:-1], rs.uniform(0.62, 1.12, 10))]
            k.add(f"tongue{i}{s}", pg.plate(S, o, 0.0055 if col == FIRE3 else 0.0075, bevel=0.9, per=2, smooth=True, sink=0.004), col, "body", fuse=False, glow=col)
    # and on the crown, in the gap behind the front arches
    for i, (x, y, w, l, col) in enumerate(((0.035, -0.045, 0.045, 0.02, FIRE2), (-0.05, -0.05, 0.04, 0.018, FIRE2), (0.0, -0.028, 0.03, 0.012, FIRE3))):
        z = Z0 + 0.246 * math.sqrt(1 - (x / 0.25) ** 2)
        k.add(f"crownfire{i}", outward(ell((x, y, z - 0.004), (w, l, 0.008), rot=(-8, math.degrees(x * 4), 20), sub=2)), col, "body", fuse=False, glow=col)
    k.add("coretop", outward(ell((0, -0.03, 0.42), (0.2, 0.07, 0.172), sub=3)), FIRE, "body", fuse=False, glow=FIRE)


def add_plates(k):
    P = lambda a, n: list(np.linspace(-a, a, n))
    peak = lambda f, h, w: h * max(0.0, 1 - abs(f) / w)
    # before: the hood over the head, the brown arch in its copper, the steel one behind it
    arch(k, "hood", P(92, 9), lambda f: -0.336 - peak(f, 0.018, 46), lambda f: -0.235, 0.012, 0.02, (STEEL, STEEL3), STEEL2, w=0.0125, shell=cowl, nor=cowl_nor)
    arch(k, "arch", P(112, 11), lambda f: -0.252 - peak(f, 0.026, 30), lambda f: -0.148, 0.036, 0.024, (BROWN, BROWN2), COPPER, rims=("lo",), w=0.0125)
    arch(k, "collar", P(98, 9), lambda f: -0.166, lambda f: -0.098 + 0.02 * math.sin(math.radians(min(abs(f) * 2, 180))), 0.026, 0.024, (STEEL, STEEL3), STEEL2, rims=("hi",))
    # behind: two brown arches in steel
    arch(k, "rear", P(108, 11), lambda f: 0.146 + 0.034 * min(max(abs(f) - 52, 0) / 20, 1), lambda f: 0.252, 0.026, 0.024, (BROWN2, BROWN), STEEL2, rims=("lo", "hi"), w=0.0115, ends=False)
    arch(k, "rump", P(112, 9), lambda f: 0.236, lambda f: 0.342, 0.012, 0.022, (BROWN, BROWN2))
    k.add("rumpcap", hull([shell(f, y) * (1, 1, 1) + nor(f, y) * 0.003 for f in np.linspace(0, 330, 12) for y in (0.318, 0.343, 0.362)], merge=8), BROWN2, "body", fuse=False, surface="metal")
    # the last plate hangs down over the rump like an apron: a steel edge that drops from its peak to both flanks, another round its foot
    for nm, F, Y, o in (("apron", P(98, 13), lambda f: 0.334 - 0.092 * (abs(f) / 98) ** 1.4 - peak(f, 0.036, 34), 0.014), ("apronfoot", [98, 116, 138, 162, 198, 222, 244, 262], lambda f: float(np.interp(abs(f - 180), [18, 42, 64, 82], [0.343, 0.327, 0.292, 0.242])), 0.01)):
        bar(k, nm, [shell(f, Y(f)) + nor(f, Y(f)) * o for f in F], [nor(f, Y(f)) for f in F], 0.0125, 0.009, STEEL2, "body")
    # the saddle: a steel plate hung over each flank, its lower edge broken, and an iron one over it between the towers
    for s in (1, -1):
        f = [18, 36, 54, 68] if s > 0 else [-68, -54, -36, -18]
        cut = {18: 0.0, 36: 0.0, 54: 0.0, 68: 0.028}
        arch(k, f"saddle{s}", f, lambda q: -0.034 + cut[abs(int(q))], lambda q: 0.158 - 1.2 * cut[abs(int(q))], 0.024, 0.02, (STEEL, STEEL3, STEEL), STEEL2, rims=("lo", "hi"))
        # a torn plate still hanging at the back of the breach, and two ribs across the fire
        f = [66, 80, 93] if s > 0 else [-93, -80, -66]
        arch(k, f"tasset{s}", f, lambda q: 0.128 + 0.001 * (abs(q) - 66), lambda q: 0.18, 0.02, 0.018, STEEL, STEEL2, rims=("lo",), ends=False)
        for i, (y, l) in enumerate(((0.004, 0.012), (0.078, -0.01))):
            Q = [shell(q * s, y + l * (q - 66) / 40) + nor(q * s, y) * 0.004 for q in (64, 78, 92, 106)]
            bar(k, f"rib{i}{s}", Q, [nor(q * s, y) for q in (64, 78, 92, 106)], 0.0085, 0.01, BROWN2, "body")
        # the flank's broken teeth, standing up out of the belly before the fire
        for i, (y, w, h, t) in enumerate(((-0.062, 0.036, 0.05, 0.3), (0.012, 0.042, 0.066, -0.25), (0.078, 0.036, 0.05, 0.2), (0.132, 0.03, 0.062, -0.1))):
            q = np.array([(0.243 if abs(y - 0.03) < 0.1 else 0.236) * s, y, 0.205]); o = np.array([0.014 * s, 0, 0])
            O = [(-w, -0.03), (w, -0.03), (w * 0.95, h * 0.55), (w * (0.3 + t), h), (-w * 0.45, h * 0.72), (-w, h * 0.35)]
            k.add(f"tooth{i}{s}", hull([q + (0, a, b) + o * e - (0.03 * s * max(b, 0) * 2, 0, 0) for a, b in O for e in (0.4, -1.0)], merge=2), (BROWN, STEEL3, BROWN2, BROWN)[i], "body", fuse=False, surface="metal")
    # rivets
    for i, (f, y) in enumerate(((26, 0.142), (46, 0.142), (26, -0.016), (48, -0.016), (58, 0.2), (30, 0.2), (0, 0.2))):
        for s in ((1, -1) if f else (1,)):
            p = shell(f * s, y) + nor(f * s, y) * 0.028
            k.add(f"rivet{i}{s}", outward(ell(p, (0.0085,) * 3, sub=1)), STEEL2, "body", fuse=False, surface="metal")
    # the spikes at the plates' corners
    for i, (f, y, o, L, r, up) in enumerate(((0, -0.205, 0.036, 0.125, 0.029, 0.5), (50, -0.2, 0.036, 0.095, 0.025, 0.1), (84, -0.2, 0.036, 0.095, 0.025, 0.0), (80, 0.288, 0.008, 0.085, 0.023, 0.05), (62, 0.2, 0.028, 0.08, 0.023, 0.1))):
        for s in ((1, -1) if f else (1,)):
            n = nor(f * s, y); d = unit(*(n + np.array([0, -0.45 if y < 0 else 0.35, up])))
            spike(k, f"thorn{i}{s}", shell(f * s, y) + n * (o - 0.002), d, L, r, "body")


def box(c, ax, ay, w0, d0, w1, d1, h):
    """A block on its base's middle c, w wide along ax and d deep along ay, below and above."""
    c = np.array(c, float); z = np.array([0, 0, 1.0])
    return [c + ax * w0 * a + ay * d0 * b for a in (-1, 1) for b in (-1, 1)] + [c + z * h + ax * w1 * a + ay * d1 * b for a in (-1, 1) for b in (-1, 1)]


def tower(k, name, x, y, foot, top, w, turn, stone):
    q = math.radians(turn); ax, ay = np.array([math.cos(q), math.sin(q), 0]), np.array([-math.sin(q), math.cos(q), 0]); z = np.array([0, 0, 1.0])
    h = top - foot; c = np.array([x, y, foot]); crown = 0.052
    put = lambda n, V, col: k.add(name + n, hull(V, merge=2), col, "body", fuse=False, surface="metal")
    put("shaft", box(c, ax, ay, w * 1.02, w * 1.02, w * 0.72, w * 0.72, h - crown), stone)
    put("corbel", box(c + z * (h - crown - 0.018), ax, ay, w * 0.72, w * 0.72, w * 1.0, w * 1.0, 0.02), TOWER2 if stone == TOWER else TOWER)
    b = c + z * (h - crown)
    put("crown", box(b, ax, ay, w * 1.0, w * 1.0, w * 1.03, w * 1.03, 0.026), stone)
    m = 0.29 * w
    for i, (a, e) in enumerate(((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))):
        put(f"merlon{i}", box(b + z * 0.024 + ax * a * (w * 1.03 - m) + ay * e * (w * 1.03 - m), ax, ay, m * (1 if a else 0.92), m * (1 if e else 0.92), m * (1 if a else 0.92), m * (1 if e else 0.92), 0.028), stone)
    put("well", box(b + z * 0.02, ax, ay, w * 0.6, w * 0.6, w * 0.6, w * 0.6, 0.008), SLIT)
    for i, (n, s) in enumerate(((ay, ax), (-ay, ax), (ax, ay), (-ax, ay))):
        o = c + z * (h - crown) * 0.72 + n * w * 0.8
        put(f"slit{i}", [o + s * u * 0.0085 + z * v + n * e for u, v in ((-1, -0.02), (1, -0.02), (1, 0.008), (0, 0.02), (-1, 0.008)) for e in (-0.012, 0.0035)], SLIT)
        o = c + n * w * 0.9
        put(f"buttress{i}", [o + s * u * w * 0.5 + z * v + n * e for u, v, e in ((-1, -0.02, 0.012), (1, -0.02, 0.012), (0, (h - crown) * 0.5, -w * 0.02), (-1, -0.02, -0.02), (1, -0.02, -0.02), (0.45, (h - crown) * 0.2, 0.012), (-0.45, (h - crown) * 0.2, 0.012))], COPPER if i % 2 else BROWN)


def add_castle(k):
    tower(k, "towerA", 0.128, -0.004, 0.52, 0.742, 0.05, 0, TOWER)
    tower(k, "towerB", -0.128, -0.012, 0.52, 0.752, 0.05, 0, TOWER2)
    tower(k, "towerC", 0.118, 0.186, 0.485, 0.69, 0.045, 0, TOWER2)
    tower(k, "towerD", -0.112, 0.182, 0.49, 0.682, 0.045, 0, TOWER)
    X, Y = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    for n, x, y0, y1 in (("wallR", 0.118, 0.04, 0.15), ("wallL", -0.116, 0.03, 0.146)):
        k.add(n, hull(box((x, (y0 + y1) / 2, 0.53), X, Y, 0.021, (y1 - y0) / 2, 0.019, (y1 - y0) / 2, 0.088), merge=2), BROWN, "body", fuse=False, surface="metal")
        for i, y in enumerate((y0 + 0.02, (y0 + y1) / 2, y1 - 0.02)):
            k.add(f"{n}merlon{i}", hull(box((x, y, 0.612), X, Y, 0.02, 0.0125, 0.02, 0.0125, 0.026), merge=2), BROWN, "body", fuse=False, surface="metal")
    k.add("keep", hull(box((0, 0.186, 0.56), X, Y, 0.072, 0.021, 0.07, 0.019, 0.068), merge=2), BROWN, "body", fuse=False, surface="metal")
    for i in range(4):
        k.add(f"keepmerlon{i}", hull(box((-0.057 + 0.038 * i, 0.186, 0.624), X, Y, 0.0125, 0.02, 0.0125, 0.02, 0.026), merge=2), BROWN, "body", fuse=False, surface="metal")


# ---- the legs -----------------------------------------------------------------------------------------------------------------
LEGS = (("leg{s}", (0.18, -0.16, 0.24), unit(0.45, -0.89, 0), 0.084), ("mid{s}", (0.18, 0.01, 0.24), unit(1, 0.02, 0), 0.128), ("hind{s}", (0.18, 0.18, 0.24), unit(0.98, 0.2, 0), 0.074))


def add_legs(k):
    z = np.array([0, 0, 1.0])
    for i, (bone, hip, e, reach) in enumerate(LEGS):
        hip = np.array(hip); s = np.cross(z, e)
        knee, ankle = hip + e * reach * 0.62 + z * 0.018, hip + e * reach + z * (0.062 - hip[2])
        k.add(f"hip{i}", tube([hip - e * 0.05, hip + e * reach * 0.3 + z * 0.012, knee], [0.062, 0.056, 0.05]), HIDE, bone, mirror=True)
        k.add(f"shin{i}", tube([knee, (knee + ankle) / 2, ankle], [0.046, 0.04, 0.037]), HIDE, bone, mirror=True)
        d = unit(*(ankle - knee)); n = unit(*(e - d * (e @ d))); L = np.linalg.norm(ankle - knee)
        at = lambda t, o, w: knee + d * L * t + n * o + s * w
        def plate(name, rows, colour):
            k.add(f"{name}{i}", hull([at(t, o, w * g) for t, o, w in rows for g in (1, -1)], merge=4), colour, bone, fuse=False, mirror=True, surface="metal")
        # two plates to a leg, the knee's drawn up to a point; copper along the foot of each
        plate("greaveA", ((-0.3, 0.036, 0.004), (-0.02, 0.06, 0.03), (-0.04, 0.03, 0.056), (0.0, -0.03, 0.056), (0.44, 0.058, 0.03), (0.4, 0.03, 0.06), (0.38, -0.034, 0.058)), BROWN)
        plate("greaveB", ((0.42, 0.05, 0.026), (0.42, 0.026, 0.052), (0.42, -0.03, 0.05), (0.93, 0.058, 0.03), (0.9, 0.03, 0.06), (0.88, -0.034, 0.056)), BROWN2)
        for m, t0, a in (("A", 0.42, 1.0), ("B", 0.91, 1.0)):
            Q = [at(t0 - 0.03, -0.034, 0.06), at(t0 - 0.01, 0.032, 0.062), at(t0 + 0.05, 0.061, 0.0), at(t0 - 0.01, 0.032, -0.062), at(t0 - 0.03, -0.034, -0.06)]
            N = [s, unit(*(s + n)), n, unit(*(n - s)), -s]
            P, W = np.array(Q), np.array(N)
            for j in range(4):
                dd = unit(*(P[j + 1] - P[j])); V = []
                for p, w, g in ((P[j], W[j], -1), (P[j + 1], W[j + 1], 1)):
                    q = p + dd * g * 0.002; V += [q - d * 0.01 + w * 0.006, q + d * 0.01 + w * 0.006, q - d * 0.012 - w * 0.012, q + d * 0.012 - w * 0.012]
                k.add(f"hem{m}{i}{j}", hull(V, merge=1), COPPER, bone, fuse=False, mirror=True, surface="metal")
        spike(k, f"legspikeA{i}", at(0.16, 0.058, 0.0), unit(*(n + z * 0.85)), 0.064, 0.0205, bone, mirror=True, socket=False)
        spike(k, f"legspikeB{i}", at(0.66, 0.056, 0.0), unit(*(n + z * 0.3)), 0.048, 0.0155, bone, mirror=True, socket=False)
        # the foot: a knuckle and three hooked claws
        k.add(f"foot{i}", ell(ankle + e * 0.012 - z * 0.022, (0.044, 0.044, 0.034)), HIDE, bone, mirror=True)
        for j, a in enumerate((-46, 0, 46)):
            q = math.radians(a); f = e * math.cos(q) + s * math.sin(q); b = ankle * (1, 1, 0) + e * 0.008
            k.add(f"claw{i}{j}", outward(tube([b + f * 0.024 + z * 0.044, b + f * 0.054 + z * 0.044, b + f * 0.078 + z * 0.022, b + f * 0.087 + z * 0.002], [0.0215, 0.0195, 0.0125, 0.0015], seg=8, per=3)), CLAW, bone, fuse=False, mirror=True, surface="shell")


# ---- the head -----------------------------------------------------------------------------------------------------------------
HC, HR = np.array([0, -0.33, 0.27]), np.array([0.099, 0.088, 0.096])


def add_head(k):
    k.add("neck", tube([(0, -0.22, 0.29), (0, -0.3, 0.275)], [0.11, 0.1]), DARK, "head")
    k.add("skull", ell(HC, HR), HIDE, "head")
    k.add("snout", ell(HC + (0, -0.066, -0.048), (0.052, 0.036, 0.036)), HIDE, "head")
    # the helm: a steel crest down the middle whose brim falls to a point between the eyes, brown plates over the temples
    at = lambda a, e, o: on_ell(HC, HR, (math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))))[0] * 1.0 + unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.7) * o
    rim = {-92: 0, -62: 1, -33: 15, 0: -9, 33: 15, 62: 1, 92: 0}
    A = sorted(rim)
    for i, (a, b) in enumerate(zip(A, A[1:])):
        k.add(f"visor{i}", hull([at(q, e, o) for q in (a, b) for e in (rim[q], 52, 78) for o in (0.0135, -0.006)] + [at((a + b) / 2, 46, 0.016)], merge=5), (STEEL3, BROWN, STEEL, STEEL, BROWN, STEEL3)[i], "head", fuse=False, surface="metal")
        P = [at(q, rim[q], 0.012) for q in (a, b)]
        N = [unit(math.sin(math.radians(q)), -math.cos(math.radians(q)), 0.4) for q in (a, b)]
        bar(k, f"brim{i}", P, N, 0.0095, 0.008, STEEL2, "head")
    # antennae: jointed, bent at the elbow
    for i, P in enumerate((tuple(tuple(q) for q in (at(38, 34, 0.006), at(38, 34, 0.01) + (0.022, -0.036, 0.05), at(38, 34, 0.01) + (0.066, -0.082, 0.03))),)):
        P = [np.array(p) for p in P]
        k.add(f"feeler{i}", outward(tube([P[0], P[1]], [0.0105, 0.0095], seg=8, per=2)), DARK, "head", fuse=False, mirror=True, surface="shell")
        for j in range(3):
            a, b = P[1] + (P[2] - P[1]) * j / 3, P[1] + (P[2] - P[1]) * (j + 0.8) / 3
            k.add(f"feeler{i}{j}", outward(tube([a, (a + b) / 2, b], [0.0115, 0.0135, 0.0115], seg=8, per=1)), HIDE, "head", fuse=False, mirror=True, surface="shell")
    # the pincers: heavy jointed arms from the cheeks, each ending in a hook turned in under the mouth
    J = [(0.078, -0.362, 0.232), (0.098, -0.39, 0.202), (0.098, -0.41, 0.172)]
    for j, (p, r) in enumerate(zip(J, (0.032, 0.0315, 0.029))):
        k.add(f"joint{j}", outward(ell(p, (r, r, r * 0.86), rot=(20, 25, 0), sub=3)), (HIDE, "#6A4F2E", HIDE)[j], "head", fuse=False, mirror=True, surface="shell")
    k.add("hook", outward(tube([(0.1, -0.412, 0.172), (0.094, -0.43, 0.142), (0.06, -0.442, 0.122), (0.018, -0.446, 0.132)], [0.0265, 0.0235, 0.016, 0.0015], seg=10, per=4)), CLAW, "head", fuse=False, mirror=True, surface="shell")
    k.add("jaw", outward(tube([(0.022, -0.424, 0.214), (0.032, -0.438, 0.192), (0.014, -0.446, 0.168)], [0.0155, 0.0125, 0.0015], seg=8, per=3)), CLAW, "head", fuse=False, mirror=True, surface="shell")


def look(u, v):
    c = g.ramp(np.clip((v + 0.8) / 1.6, 0, 1), [(0, "#FFA13C"), (0.45, "#FA5A20"), (1, "#D9281A")])
    c[np.hypot((u + 0.12) / 0.24, (v + 0.05) / 0.36) < 1] = srgb("#FFE9A8")
    return c


def pinecitadel(src, out):
    k = Kit(src, coat="shell")
    k.add("belly", ell((0, 0.03, 0.262), (0.222, 0.29, 0.128)), DARK, "body")
    k.add("chest", ell((0, -0.205, 0.318), (0.172, 0.095, 0.135)), DARK, "body")
    k.paint(lambda P: (P[:, 2] < 0.225) * 1.0 * (np.abs(((P[:, 1] + 0.02) / 0.075) % 1 - 0.5) > 0.12), "#43342D", on=["belly"])
    add_core(k); add_plates(k); add_castle(k); add_legs(k); add_head(k)
    k.build(voxel=0.0076, smooth=3, band=0.006, wband=0.03)
    a = math.radians(37); d = unit(math.sin(a), -math.cos(a), 0.0); p, _ = on_ell(HC, HR, d)
    E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.002), d * (s, 1, 1)) for s in (1, -1)]
    O = [(-1.05, -0.62), (-0.5, 0.12), (0.1, 0.62), (0.75, 1.0), (1.08, 0.72), (0.85, -0.1), (0.35, -0.72), (-0.35, -0.95)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0265, 0.0165), O, look, HIDE, INK, rimwide=1.3, shut=1.1, line=0.26, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    pinecitadel(*args())
