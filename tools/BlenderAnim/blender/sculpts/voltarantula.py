# Voltarantula (No. 2596 of our own, grown from Galvantula) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/voltarantula.py -- <the export's Voltarantula.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2596-Voltarantula.jpg): Galvantula grown into a storm spider: eight
# long furred legs banded navy and yellow that rise to a high knee and come down on hooked claws, two short feelers, a
# yellow head with eight lit eyes in two rows, two heavy blue jaws whose fangs glow, a great round abdomen carried high,
# blue under ragged yellow bars with a dark line down its middle and short horns all over; and between its legs the web,
# strung of sparks. The four leg bones carry two legs each; each spark thread takes the weights of the legs it ties.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, axes, outward, inside, smoothstep, tri, on_ell, spread, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes
rt = sibling("raitenko")
states, tinted, Skin = rt.states, rt.tinted, rt.Skin

YELLOW, YELLOWDK, YELLOWLT, BLUE, BLUEDK, NAVY, NAVYLT, CLAW = "#E2C23E", "#B08E2C", "#F3DE66", "#2F6496", "#264E7C", "#262C4E", "#38467A", "#171C38"
SPARK, INK = "#FFF07A", "#12182C"

AB, ABR = np.array([0.0, 0.126, 0.298]), np.array([0.138, 0.15, 0.127])
HC, HR = np.array([0.0, -0.097, 0.205]), np.array([0.09, 0.101, 0.073])



# ==== fur ========================================================================================================================
def fur(b, name, rows, bone, L, w, seed, lift=(0.42, 0.72)):
    """Short points of fur in one mesh: rows of (root, the way out of the skin, the way it
    lies, colour, size); lift: how far a point stands off the skin."""
    rs = np.random.RandomState(seed); V, F, C = [], [], []
    for p, n, d, c, z in rows:
        c = srgb(c) if isinstance(c, str) else c; n = unit(*n); d = np.array(d, float); d = unit(*(d - n * (d @ n))); s = np.cross(n, d) + rs.uniform(-0.3, 0.3) * d; l = L * z * rs.uniform(0.75, 1.2); r = w * z; t = unit(*(d + n * rs.uniform(*lift)))
        o = len(V); V += [p - n * r * 0.4 + s * r, p - n * r * 0.4 - s * r, p + n * r * 0.45 - d * r * 0.6, p + t * l]; F += [[o + i for i in f] for f in ([0, 2, 3], [2, 1, 3], [1, 0, 3], [0, 1, 2])]; C += [c * 0.92, c * 0.92, c, c * 1.06]
    V, F = np.array(V), F
    # each point wound outward by itself
    G = []
    for i in range(0, len(F), 4):
        q = F[i:i + 4]; m = V[q[3]].mean(0) * 0.5 + V[q[0][2]] * 0.5; G += [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (V[f].mean(0) - (V[q[3]].sum(0) + V[q[0][2]]) / 4) > 0 else f[::-1] for f in q]
    b.add(name, (V, G), None, bone, tint=np.clip(np.array(C), 0, 1), fuse=False, surface="fur")


# ==== the body ===================================================================================================================
def ab_angles(P):
    """Round the abdomen over its back: th from the front (0) over the top (90) to behind (180), and how far aside."""
    q = (P - AB) / ABR; return np.degrees(np.arctan2(q[:, 2], -q[:, 1])) % 360, q[:, 0]


def ab_tone(P):
    """Which of the abdomen's colours lies at each place: 0 blue, 1 yellow, 2 the dark line."""
    th, x = ab_angles(P); a = np.abs(x); z = 7.0 * tri(x * 5.2) + 3.0 * tri(x * 11.3 + 0.3); y = np.zeros(len(P))
    for lo, hi, x0, x1 in ((-20, 38, 0.17, 0.78), (60, 98, 0.24, 0.9), (122, 160, 0.22, 0.88), (184, 216, 0.2, 0.7)):
        for g in (0, 360):
            c = th - g; y = np.maximum(y, inside(lo + 14 * a + z * 0.5 - c, 1.5) * inside(c - hi - 22 * a - z, 1.5) * inside(x0 + 0.05 * tri(th / 17) - a, 0.02) * inside(a - x1, 0.03))
    line = inside(a - 0.13 - 0.05 * tri(th / 13), 0.02) * np.maximum(inside(28 - th, 2.0) * inside(th - 236, 2.0), 0)
    return y, line


def bolts(P):
    """Blue lightning down each side of the head, and its blue nape."""
    q = P - HC; a = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2])); y = q[:, 1]; z = 0.011 * tri(a / 26); m = 0
    for y0, a0, a1, w in ((-0.052, 40, 116, 0.012), (-0.008, 22, 112, 0.0145), (0.04, 6, 110, 0.0155), (0.088, -9, 110, 0.0165)):
        m = np.maximum(m, inside(np.abs(y - y0 - z - 0.0002 * a) - w * np.clip((a1 - a) / 40, 0.1, 1), 0.0022) * inside(a0 - a, 2) * inside(a - a1, 2))
    return m


def add_body(b):
    b.add("abdomen", ell(AB, ABR, sub=5), BLUE, "body")
    b.add("waist", tube([(0, -0.04, 0.2), (0, 0.02, 0.21), (0, 0.06, 0.24)], [0.05, 0.036, 0.055]), NAVY, "body")
    b.add("chest", ell((0, -0.055, 0.172), (0.072, 0.098, 0.042)), NAVY, "body")
    b.add("skull", ell(HC, HR, sub=5), YELLOW, "head")
    b.add("brow", ell(HC + (0, -0.05, 0.004), (0.079, 0.054, 0.064)), YELLOW, "head")
    b.paint(lambda P: ab_tone(P)[0], YELLOW, on=["abdomen"]); b.paint(lambda P: ab_tone(P)[1], NAVY, on=["abdomen"])
    b.paint(lambda P: smoothstep(0.215, 0.17, P[:, 2]) * (P[:, 1] > 0.0) * 0.55, NAVY, on=["abdomen"])
    b.paint(bolts, BLUE, on=["skull", "brow"])
    b.paint(lambda P: inside(P[:, 2] - (HC[2] - 0.036 + 0.005 * tri(P[:, 0] * 45)), 0.0022) * (P[:, 1] < 0.02), BLUEDK, on=["skull", "brow"])


def add_horns(b):
    """The short horns all over its back, each of the colour it grows from."""
    n = 0
    for th, X in ((30, (-0.5, 0.5)), (57, (-0.3, 0.3, -0.8, 0.8)), (84, (-0.52, 0.0, 0.52)), (110, (-0.27, 0.27, -0.82, 0.82)), (134, (-0.56, 0.0, 0.56)), (158, (-0.3, 0.3, -0.84, 0.84)), (184, (-0.56, 0.0, 0.56)), (210, (-0.32, 0.32))):
        for x in X:
            q = math.radians(th); r = math.sqrt(1 - x * x); d = np.array([x, -math.cos(q) * r, math.sin(q) * r]); p, m = on_ell(AB, ABR, d * ABR); w = unit(*(m + np.array([0, 0.28, 0.18])))
            y, l = ab_tone(p[None]); c = NAVY if l[0] > 0.5 else YELLOW if y[0] > 0.5 or n % 3 == 0 else BLUEDK; L = 0.038 if abs(x) < 0.7 else 0.031
            tinted(b, f"horn{n}", [p - m * 0.006, p + m * L * 0.45, p + m * L * 0.6 + w * L * 0.5], [0.0175, 0.0098, 0.0008], lambda t, a, c=c: srgb(c)[None] * (0.8 + 0.35 * t)[:, None], "body", seg=8, n=6, surface="shell"); n += 1


def body_fur(b, tree):
    rows = []; rs = np.random.RandomState(9)
    for d in spread(260):
        p, m = on_ell(AB, ABR, d * ABR)
        if p[1] < 0.02 and p[2] < 0.26:
            continue
        y, l = ab_tone(p[None]); c = NAVY if l[0] > 0.5 else (YELLOW, YELLOWDK, YELLOWLT)[rs.randint(3)] if y[0] > 0.5 else (BLUE, BLUEDK)[rs.randint(2)]
        if p[2] > 0.19:
            rows.append((p, m, (0, 0.8, -0.35 + 1.1 * max(0.0, 0.11 - p[1]) / 0.13), c, 1.0))
    fur(b, "abfur", rows, "body", 0.027, 0.0066, 1, (0.16, 0.34)); rows = []
    for d in spread(170):
        p, m = on_ell(HC, HR, d * HR); a = math.degrees(math.atan2(abs(p[0]), p[2] - HC[2]))
        if p[1] < -0.12 or a > 118:
            continue
        rows.append((p, m, (0.15 * np.sign(p[0]), 0.9, 0.0), BLUE if bolts(p[None])[0] > 0.5 else YELLOWDK if rs.rand() < 0.3 else YELLOW, 0.85))
    fur(b, "headfur", rows, "head", 0.02, 0.0056, 2, (0.2, 0.42))


def add_jaws(b):
    for s, t in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); c = np.array([0.031, -0.178, 0.158])
        V, F = ell(c, (0.0285, 0.03, 0.043), rot=(-16, 0, 0), sub=3); q = (V[:, 2] - c[2]) / 0.043; g = np.clip((V - c) @ unit(-0.3, -0.6, 0.75) / 0.034, -1, 1)
        C = ramp(q, [(-1, "#24507E"), (0.2, BLUE), (1, "#3F7FB4")]) * (0.88 + 0.26 * np.clip(g, -0.4, 1))[:, None]; b.add("jaw" + t, outward((V * m, F)), None, "head", tint=np.clip(C, 0, 1), fuse=False, surface="shell")
        P = [np.array(p) * m for p in ((0.034, -0.19, 0.134), (0.036, -0.2, 0.112), (0.028, -0.201, 0.09), (0.013, -0.192, 0.07))]
        L = spline(P, n=12); V, F = tube(L, np.interp(np.linspace(0, 1, 12), [0, 0.35, 0.75, 1], [0.0195, 0.0165, 0.0095, 0.0012]), seg=10, per=1); k = np.concatenate([np.repeat(np.concatenate([[0, 0], np.linspace(0, 1, 12), [1, 1]]), 10), [0, 1]])
        b.add("fang" + t, outward((V, F)), None, "head", tint=ramp(k, [(0, "#F0A628"), (0.35, "#FFC93A"), (0.7, "#FFE878"), (1, "#FFF6C0")]), fuse=False, glow=(0.9, 0.6, 0.15), surface="shell")
        for i in range(3):
            o = c * m + np.array([(-0.012 + 0.012 * i) * s, -0.021 + 0.002 * abs(i - 1), -0.026]); b.add(f"lick{i}{t}", outward(tube([o + (0, 0.002, -0.012), o + (0, -0.0055, 0.006), o + (0, -0.006, 0.02 + 0.006 * (i == 1))], [0.0062, 0.0042, 0.0006], seg=6, per=2)), "#FFCB40", "head", fuse=False, glow=(0.9, 0.6, 0.15), surface="shell")


# ==== legs =======================================================================================================================
# the way each goes (degrees from straight ahead), its hip, how far out its knee, its ankle and its foot stand, the knee's height
LEGS = [("leg", 50, (0.056, -0.088, 0.182), 0.106, 0.146, 0.165, 0.268, 0.142), ("leg", 99, (0.066, -0.055, 0.186), 0.145, 0.208, 0.227, 0.286, 0.15), ("hind", 125, (0.066, -0.018, 0.188), 0.145, 0.214, 0.24, 0.306, 0.16), ("hind", 148, (0.05, 0.012, 0.19), 0.185, 0.255, 0.273, 0.308, 0.165)]
BANDS = [(0.0, NAVY), (0.2, NAVY), (0.29, YELLOW), (0.43, NAVY), (0.585, YELLOW), (0.67, NAVY), (0.8, YELLOW), (0.865, NAVY)]


def leg_line(i, s):
    bone, az, hip, r1, r2, r3, z1, z2 = LEGS[i]; q = math.radians(az); d = np.array([math.sin(q) * s, -math.cos(q), 0]); o = np.array(hip) * (s, 1, 1)
    P = [o, o + d * r1 * 0.45 + (0, 0, (z1 - hip[2]) * 0.62), o + d * r1 * 0.9 + (0, 0, z1 - hip[2]), o + d * (r1 + 0.03) + (0, 0, z1 - hip[2] - 0.022), o + d * r2 + (0, 0, z2 - hip[2]), o + d * (r3 - 0.004) + (0, 0, 0.075 - hip[2]), o + d * r3 + (0, 0, 0.033 - hip[2])]
    return spline(P, n=64), d


def band_of(t, a=0.0):
    """The colour of a leg at a share of its length; the bands' edges are ragged as fur is."""
    e = t + 0.011 * tri(a * 5 + 0.2) + 0.006 * tri(a * 11); C = np.tile(srgb(NAVY), (len(e), 1))
    for (lo, c), hi in zip(BANDS, [x[0] for x in BANDS[1:]] + [9]):
        C[(e >= lo) & (e < hi)] = srgb(c)
    bolt = np.abs(e - 0.115 - 0.028 * tri(a * 3)) < 0.0135; C[bolt] = srgb(YELLOW); return C


def limb(b, name, L, R, bone, tone, seed, n_fur, L_fur=0.021):
    n = len(L); seg = 26
    V, F = tube(L, R, seg=seg, per=1); rows = (len(V) - 2) // seg; t = np.concatenate([np.repeat(np.clip((np.arange(rows) - 2) / (n - 1), 0, 1), seg), [0, 1]]); a = np.concatenate([np.tile(np.arange(seg) / seg, rows), [0, 0]])
    up = np.zeros(len(V)); q = np.repeat(np.clip(np.arange(rows) - 2, 0, n - 1), seg); up[:-2] = ((V[:-2] - L[q]) / R[q][:, None]) @ unit(0.15, -0.35, 0.92)
    b.add(name, outward((V, F)), None, bone, tint=np.clip(tone(t, a) * (0.95 + 0.15 * up)[:, None], 0, 1), fuse=False, surface="fur")
    T, A, B = frames(L); rs = np.random.RandomState(seed); rows = []
    for i in range(n_fur):
        t = rs.uniform(0.04, 0.95); w = 2 * math.pi * ((i * 0.381966) % 1); j = int(t * (n - 1)); m = A[j] * math.cos(w) + B[j] * math.sin(w); c = tone(np.array([t]), np.array([(w / (2 * math.pi)) % 1]))[0]
        rows.append((L[j] + m * R[j] * 0.96, m, T[j], c, 1.0))
    fur(b, name + "fur", rows, bone, L_fur, 0.0072, seed)


def add_legs(b):
    for s, t in ((1, "R"), (-1, "L")):
        for i, l in enumerate(LEGS):
            L, d = leg_line(i, s); q = np.linspace(0, 1, 64); R = np.interp(q, [0, 0.12, 0.3, 0.42, 0.6, 0.72, 0.9, 1], [0.0245, 0.0265, 0.0255, 0.0215, 0.0205, 0.0175, 0.0165, 0.0175]) * (1.06 if l[0] == "hind" else 1.0)
            limb(b, f"leg{i}{t}", L, R, l[0] + t, band_of, 20 + i + 7 * (s > 0), 120)
            e = np.cross(d, (0, 0, 1.0))
            for j, g in enumerate((-1, 1)):
                o = L[-1] + e * g * 0.0085 + (0, 0, -0.002); tinted(b, f"claw{i}{j}{t}", [o, o + d * 0.014 + e * g * 0.005 + (0, 0, -0.005), o + d * 0.026 + e * g * 0.007 + (0, 0, -0.018), o + d * 0.027 + e * g * 0.006 + (0, 0, -0.031)], [0.0105, 0.0092, 0.0056, 0.0008], lambda t_, a: ramp(t_, [(0, CLAW), (1, "#2C3866")]), l[0] + t, seg=8, n=9, surface="shell")
        m = np.array([s, 1, 1.0]); P = [np.array(p) * m for p in ((0.05, -0.142, 0.17), (0.082, -0.172, 0.17), (0.106, -0.192, 0.142), (0.11, -0.2, 0.1), (0.104, -0.202, 0.066))]
        tone = lambda t_, a: np.where(((np.abs(t_ + 0.02 * tri(a * 5) - 0.34) < 0.1) | (np.abs(t_ + 0.02 * tri(a * 5) - 0.68) < 0.075))[:, None], srgb(YELLOW), srgb(NAVY))
        limb(b, "feeler" + t, spline(P, n=40), np.interp(np.linspace(0, 1, 40), [0, 0.3, 0.6, 1], [0.0155, 0.0185, 0.0165, 0.0145]), "head", tone, 50 + s, 60, 0.018)
        tinted(b, "feelclaw" + t, [np.array(p) * m for p in ((0.104, -0.202, 0.066), (0.102, -0.21, 0.046), (0.092, -0.217, 0.022))], [0.0125, 0.0095, 0.0008], lambda t_, a: ramp(t_, [(0, CLAW), (1, "#2C3866")]), "head", seg=8, n=8, surface="shell")


# ==== the web ====================================================================================================================
def thread(b, name, P, r, seed, wild=0.011):
    """A thread of lightning through P: straight runs between sharp corners, a pale heart in a yellow sheath."""
    rs = np.random.RandomState(seed); Q = [np.array(P[0], float)]
    for a, c in zip(P, P[1:]):
        a, c = np.array(a, float), np.array(c, float); m = max(2, int(round(np.linalg.norm(c - a) / 0.03)))
        for i in range(1, m + 1):
            Q.append(a + (c - a) * i / m + (rs.uniform(-1, 1, 3) * wild if i < m else 0))
    Q = np.array(Q); D = []
    for a, c in zip(Q, Q[1:]):
        D += [a, a + (c - a) * 0.5]
    D.append(Q[-1]); D = np.array(D)
    b.add(name, outward(tube(D, np.full(len(D), r), seg=6, per=1)), SPARK, "root", fuse=False, glow=(0.95, 0.75, 0.2), surface="skin")
    return Q


def add_web(b):
    """Between each leg and the next on its side a net of three threads, tied across; between the feelers and the front legs two."""
    W = {}; n = 0
    def tie(P, Q, ends, r=0.0042, wild=0.011):
        nonlocal n
        g = thread(b, f"web{n}_", [P, Q], r, 100 + n, wild); W[f"web{n}_"] = (np.array(P, float), np.array(Q, float), ends); n += 1; return g
    for s, t in ((1, "R"), (-1, "L")):
        G = [leg_line(i, s)[0] for i in range(4)]; at = lambda i, f: G[i][int(f * 63)]
        for i, j in ((0, 1), (1, 2), (2, 3)):
            ends = (LEGS[i][0] + t, LEGS[j][0] + t); inn = np.array([-0.014 * s, 0, 0]); H = [tie(at(i, f) + inn, at(j, g) + inn, ends, r) for f, g, r in ((0.5, 0.56, 0.0045), (0.68, 0.63, 0.0042), (0.76, 0.83, 0.0045))]
            for x, y, u, v in ((0, 1, 0.35, 0.3), (1, 2, 0.55, 0.62), (0, 1, 0.72, 0.8), (1, 2, 0.25, 0.3)):
                A, B = H[x][int(u * (len(H[x]) - 1))], H[y][int(v * (len(H[y]) - 1))]; tie(A, B, ends, 0.0036, 0.006); W[f"web{n - 1}_"] = (at(i, 0.65), at(j, 0.7), ends)
        fe = [np.array(p) * (s, 1, 1) for p in ((0.112, -0.198, 0.118), (0.106, -0.2, 0.082))]
        H = [tie(p, at(0, f), ("head", "leg" + t), 0.0042, 0.008) for p, f in zip(fe, (0.52, 0.72))]; tie(H[0][len(H[0]) // 2], H[1][len(H[1]) // 2], ("head", "leg" + t), 0.0034, 0.004); W[f"web{n - 1}_"] = (fe[0], at(0, 0.6), ("head", "leg" + t))
    return W


def hang(b, ob, parts, W):
    """Each thread given to the two bones it ties, by how far along it each place is."""
    at = len(b.k.surfaces[b.k.name][0])
    for p in parts:
        n = len(p["V"])
        if p["name"] in W:
            P, Q, (x, y) = W[p["name"]]; d = Q - P; f = np.clip((p["V"] - P) @ d / (d @ d), 0, 1)
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            for i in range(n):
                if x == y:
                    ob.vertex_groups[x].add([at + i], 1.0, "REPLACE")
                else:
                    ob.vertex_groups[x].add([at + i], float(1 - f[i]), "REPLACE"); ob.vertex_groups[y].add([at + i], float(f[i]), "REPLACE")
        at += n


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
EYES = [(0.23, 0.56, 0.0118), (0.24, 0.05, 0.0112), (0.68, 0.52, 0.0106), (0.66, 0.05, 0.0096)]      # aside, up (of a front of 1), half size


def look(u, v):
    C = ramp(v, [(-1, "#8FB09A"), (0.2, "#4E6E74"), (1, "#2C4450")]); C[(u + 0.06) ** 2 + (v - 0.1) ** 2 < 0.4 ** 2] = srgb("#FFFCD0"); return C


def voltarantula(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); VOX = 0.0048
    add_body(b); tree = b.skin(VOX, 3)
    add_horns(b); body_fur(b, tree); add_jaws(b); add_legs(b); W = add_web(b)
    parts = [dict(name=p["name"], V=p["V"]) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=VOX, smooth=3, band=0.004, wband=0.03); hang(b, ob, parts, W)
    E = []
    for x, z, r in EYES:
        q = []
        for s in (1, -1):
            p, n = on_ell(HC + (0, -0.05, 0.004), (0.079, 0.054, 0.064), (x * s, -0.78, z)); n = unit(0.55 * x * s, -1, 0.3 * z); q.append((steady(k, p, n, reach=0.0018), n))
        E.append((q, r))
    def lay(state):
        for q, r in E:
            lay_eyes(k, state, q, (r, r), ROUND, look, YELLOW, INK, rimwide=1.26, shut=1.1, line=0.24, rings=12, segs=40)
            if state == "Open" or state == "Fierce":
                for s, (p, n) in zip((1, -1), q):
                    h = tree.ray_cast(Vector(p + n * 0.1), Vector(-n)); c = (np.array(h[0]) if h[0] is not None else p) + n * 0.0058; x, y = axes(n); V, F = ell((0, 0, 0), (r * 0.36, r * 0.36, 0.0024), sub=2)
                    b.add(f"spark{r}{s}", outward((V @ np.stack([x, y, n]) + c, F)), "#FFFBD0", "head", fuse=False, glow=(0.9, 0.85, 0.5))
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    voltarantula(*args())
