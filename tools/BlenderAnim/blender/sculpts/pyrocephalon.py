# Pyrocephalon (No. 2806 of our own, grown from Blacephalon) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyrocephalon.py -- <the export's Pyrocephalon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2806-Pyrocephalon.jpg) and its three views: Blacephalon the morning
# after: the white ball it wore for a head has gone off, and where it sat a blast of fireworks stands on the neck, dark at
# its heart and ragged with embers; over it hang the three heads it juggles, magenta, orange and violet, each with a
# lantern's grin cut in it, fireworks bursting in its glass and a curl of smoke; under them a long thin harlequin in black
# and white, chequered, ringed and spiralled, in white gloves and curled shoes, with a wide cape striped like a tent.
# It has three arms in its drawing, two of them on one side (one offering, one hanging): so it has here, both on armR.
# The five states of the eyes are the three heads' own; they and the blast hang on the head's bone.
# For others: clad (a limb whose pattern is a function of the angle round it and the length along it) with chequer,
# rings, bars and whorl; Orb (a lit ball with places on it as seen from any side).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, spread, srgb, smoothstep, unit, spline, frames, axes, outward, sibling, args

fg = sibling("fangliscor"); Golem, ramp, painted, fang = fg.Golem, fg.ramp, fg.painted, fg.fang
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states
ease = sibling("aurelias").ease

BLACK, WHITE, SHADE, LILAC = "#29282D", "#D4D8E4", "#A3A0B4", "#8D86A2"
GLOVE, GLOVEDK, SHOE = "#D2D5E0", "#9E9AAF", ("#3A3743", "#26242D", "#131218")
CHAR, CHARLT = "#2A140E", "#5A2B1A"
EMBER = [(0, "#6E2A12"), (0.3, "#C2551C"), (0.7, "#F08A2A"), (1, "#FFC45A")]
CREAM = "#FFE88C"
LIT = (0.9, 0.55, 0.4)
CAM = unit(0.5, -0.85, 0.1)
ORBS = {                                                                              # each head: where, its glass from middle to rim, its marks, its smoke
    "magenta": ((-0.142, -0.045, 0.728), ("#8E1880", "#B4259A", "#EE4FBC"), "#FFE27A", "#F07AC8", ("#C08AB4", "#D9B8CE", "#E6D3DE")),
    "orange": ((0.012, 0.0, 0.862), ("#C8401E", "#E8641F", "#FBB23C"), "#FFF0A0", "#FFC860", ("#C99A80", "#DDBBA8", "#E8D6CC")),
    "violet": ((0.15, 0.062, 0.706), ("#5A4496", "#7C62C0", "#B294EE"), "#FFE3F2", "#C9AEFF", ("#9C8CC4", "#BBAEDA", "#D8D0EA"))}
ORB_R = 0.0765


# ==== patterns: 1 where it is white, from the degrees round (0 the front, 90 toward +X) and the metres along =================
def chequer(across, long, shift=0.0):
    return lambda a, s, r: (np.abs((a / 360 * across + shift) % 1.0 - 0.5) * 2 + np.abs((s / long) % 1.0 - 0.5) * 2 < 1.0) * 1.0


def rings(long, phase=0.0):
    return lambda a, s, r: (((s / long + phase) % 1.0) < 0.5) * 1.0


def bars(n, phase=0.0):
    return lambda a, s, r: (((a / 360 * n + phase) % 1.0) < 0.5) * 1.0


def whorl(a0, s0, pitch, R, rest):
    """A spiral wound about a place, and another pattern beyond it."""
    def f(a, s, r):
        d = (a - a0 + 180) % 360 - 180; x, y = np.radians(d) * r, s - s0; q = np.hypot(x, y); w = ((q / pitch - np.arctan2(y, x) / (2 * math.pi)) % 1.0 < 0.5) * 1.0
        return np.where(q < R, w, rest(a, s, r))
    return f


def clad(b, name, pts, radii, pattern, bone, seg=44, step=0.0045, flat=1.0, dark=BLACK, light=WHITE):
    """A limb in patterned cloth: a round body along pts, its two colours laid by pattern(angle, along, radius)."""
    L = spline(pts, per=16); long = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); n = int(long / step) + 1; P = spline(pts, n=n)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); T, A, B = frames(P, face=(0, -1.0, 0))
    A = A * np.where((A[:, 0] < 0)[:, None], -1, 1); q = np.radians(np.arange(seg) * 360.0 / seg)
    V = np.concatenate([P[:, None] + (B[:, None] * np.cos(q)[None, :, None] * flat + A[:, None] * np.sin(q)[None, :, None]) * R[:, None, None]]).reshape(-1, 3)
    s = np.repeat(np.linspace(0, long, n), seg); a = np.tile(np.degrees(q), n); a = np.where(a > 180, a - 360, a); r = np.repeat(R, seg); da, ds = 360.0 / seg / 3, long / n / 3
    w = sum(pattern((a + i * da + 180) % 360 - 180, np.clip(s + j * ds, 0, long), r) for i in (-1, 0, 1) for j in (-1, 0, 1))[:, None] / 9.0      # each point the mean of its cell
    C = srgb(dark) * (1 - w) + srgb(light) * w; m = len(V)
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) for j in range(seg)]
    V = np.vstack([V, P[:1] - T[:1] * R[0] * 0.5, P[-1:] + T[-1:] * R[-1] * 0.5]); C = np.vstack([C, srgb(dark)[None], srgb(dark)[None]])
    F += [[m, (j + 1) % seg, j] for j in range(seg)] + [[m + 1, m - seg + j, m - seg + (j + 1) % seg] for j in range(seg)]
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="cloth")


class Orb:
    """A ball with places on it by their direction: at(u, v, lift) for cutout, u to the right and v up of whoever looks along
    -n, both as lengths on its skin."""

    def __init__(self, c, r, n, up=(0, 0, 1.0)):
        self.c, self.r, self.n = np.array(c, float), r, unit(*n); self.x = unit(*np.cross(up, self.n)); self.y = np.cross(self.n, self.x)

    def at(self, u, v, lift):
        u, v = np.ravel(u) / self.r, np.ravel(v) / self.r; q = np.maximum(np.hypot(u, v), 1e-9); s = np.sin(q) / q
        return self.c + (self.n * np.cos(q)[:, None] + self.x * (u * s)[:, None] + self.y * (v * s)[:, None]) * (self.r + np.ravel(np.broadcast_to(lift, u.shape)))[:, None]


# ==== the three heads =========================================================================================================
def grin(w, h, teeth, sag, tilt=0.0, seed=0):
    """A lantern's jagged mouth: a sagging band whose two edges are cut into teeth, drawn to a point at each corner."""
    g = np.random.RandomState(seed); n = teeth * 2; x = np.linspace(-1, 1, n + 1); y = -sag * (1 - x * x) + tilt * x; e = np.clip(1 - np.abs(x) ** 3, 0, 1); k = g.uniform(0.8, 1.15, n + 1)
    top = y + h * e * np.where(np.arange(n + 1) % 2 == 0, 0.62, 0.12) * k; low = y - h * e * np.where(np.arange(n + 1) % 2 == 0, 0.35, 1.0) * k
    return [(a * w, q) for a, q in zip(x, top)] + [(a * w, q) for a, q in zip(x[1:-1][::-1], low[1:-1][::-1])]


def add_orbs(b):
    for i, (nm, (c, glass, mark, spark, mist)) in enumerate(ORBS.items()):
        c = np.array(c); V, F = ell(c, (ORB_R,) * 3, sub=4); n = (V - c) / ORB_R; q = 1 - np.clip(n @ CAM, 0, 1); back = np.clip(-(n @ CAM), 0, 1)
        C = ramp(np.clip(q * 1.05 - 0.15 * back, 0, 1), [(0, glass[0]), (0.45, glass[1]), (1, glass[2])])
        b.add("orb" + nm, (V, F), None, "head", tint=C, fuse=False, glow=LIT)
        f = Orb(c, ORB_R, FACE[nm]); w, h, teeth, sag, tilt, drop = {"magenta": (0.062, 0.021, 4, 0.021, 0.012, -0.020), "orange": (0.060, 0.0175, 5, 0.017, -0.004, -0.0235), "violet": (0.058, 0.0185, 5, 0.017, 0.008, -0.0225)}[nm]
        b.add("grin" + nm, cutout(f.at, [(u, v + drop) for u, v in grin(w, h, teeth, sag, tilt, i + 2)], 0.0032, 0.006, 0.012), mark, "head", fuse=False, glow=LIT)
        g = np.random.RandomState(20 + i); k = 0                                             # fireworks caught in its glass, all round but on the face
        for z in (0.78, 0.25, -0.35, -0.8):
            m = {0.78: 3, 0.25: 5, -0.35: 5, -0.8: 2}[z]
            for j in range(m):
                a = 2 * math.pi * (j + 0.35 * (z < 0.5)) / m + 0.6; d = unit(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)
                if d @ f.n > 0.62:
                    continue
                s = Orb(c, ORB_R, d); r = g.uniform(0.019, 0.029); pts = 9; O = []
                for t in range(pts * 2):
                    q_ = math.pi * t / pts + a; ro = r * (g.uniform(0.75, 1.1) if t % 2 == 0 else 0.17); O.append((ro * math.cos(q_), ro * math.sin(q_)))
                b.add(f"spark{nm}{k}", cutout(s.at, O, 0.0028, 0.005, 0.016), spark if k % 3 else mark, "head", fuse=False, glow=LIT); k += 1
        # its smoke: one flat ragged flame of it, licking up from behind its outer side, broad to both of the game's cameras
        sd = {"magenta": -1, "orange": -1, "violet": 1}[nm]; X = np.array([0.853, 0.522, 0]) * sd; up = np.array([0, 0, 1.0]); bk = np.array([-0.2, 0.34, 0])
        tall = 0.72 if nm == "orange" else 1.0
        for lay, (O, off, tones) in enumerate(((SMOKE, 0.0, mist), (SMOKE2, 0.0, (mist[1], mist[2], "#EFE6EE")))):
            O = spline([(x, 0, y) for x, y in O], closed=True, per=5)[:, [0, 2]]; O = np.stack([O[:, 0], np.where(O[:, 1] > 0.6, 0.6 + (O[:, 1] - 0.6) * tall, O[:, 1])], 1) * ORB_R
            V, F = slab([tuple(p) for p in O], c + bk * ORB_R * 0.25, X, up, 0.017 + 0.010 * lay)
            t = np.clip((np.linalg.norm(V - c, axis=1) / ORB_R - 0.9) / 0.8, 0, 1); b.add(f"smoke{lay}{nm}", (V, F), None, "head", tint=ramp(t, [(0, tones[0]), (0.45, tones[1]), (1, tones[2])]), fuse=False, surface="skin")


# the smoke's outline in the ball's own radii, outward and up, and the paler tongue that runs within it
SMOKE = [(0.45, -0.75), (0.98, -0.62), (1.16, -0.32), (1.5, -0.28), (1.27, 0.0), (1.24, 0.28), (1.62, 0.5), (1.3, 0.62), (1.14, 0.8), (1.2, 1.08), (1.02, 1.28), (0.72, 1.42), (0.62, 1.66), (0.82, 1.98), (0.4, 1.8), (0.3, 1.5), (0.44, 1.24), (0.55, 1.05), (0.34, 0.92), (-0.12, 1.2), (0.06, 0.86), (0.2, 0.5)]
SMOKE2 = [(0.7, -0.4), (1.04, -0.18), (1.1, 0.2), (1.24, 0.42), (1.02, 0.6), (0.98, 0.95), (0.8, 1.18), (0.52, 1.38), (0.46, 1.6), (0.42, 1.34), (0.66, 1.08), (0.72, 0.8), (0.5, 0.3)]
FACE = {"magenta": (0.56, -0.83, 0.03), "orange": (0.5, -0.86, -0.02), "violet": (0.42, -0.9, 0.0)}
LENS = [(-1.0, -0.55), (-0.45, 0.1), (0.2, 0.62), (1.0, 1.0), (0.85, 0.2), (0.4, -0.55), (-0.25, -0.85)]


def add_eyes(b, state):
    for nm, (c, glass, mark, spark, mist) in ORBS.items():
        f = Orb(c, ORB_R, FACE[nm]); a, h = 0.0185, 0.0165
        for s in (1, -1):
            at = lambda u, v, l, s=s: f.at(s * (0.0265 + np.ravel(u)), 0.0165 + np.ravel(v), l)
            if state in ("Open", "Fierce"):
                O = so.star(0.0205, 0.42) if nm == "magenta" else [(u * a, v * h) for u, v in LENS]
                if state == "Fierce":
                    O = so.clip(O, 0.0025, 0.6)
                L = [O]
            else:
                L = {"Shut": [[(-1, 0.15), (0, -0.45), (1, 0.15)]], "Smile": [[(-1, -0.35), (0, 0.45), (1, -0.35)]], "Squeeze": [[(0.95, 0.7), (0, 0.34), (-0.85, 0.0)], [(0.95, -0.7), (0, -0.34), (-0.85, 0.0)]]}[state]
                L = [so.stroke([(u * a, v * h) for u, v in l], 0.0085) for l in L]
            for i, O in enumerate(L):
                b.add(f"eye{nm}{s}{i}", cutout(at, O, 0.0034 + 0.0006 * i, 0.006, 0.009), mark, "head", fuse=False, glow=LIT)


# ==== the blast on its neck ===================================================================================================
BC, BN = np.array([0.0, -0.002, 0.574]), unit(0.30, -0.50, 0.81)


def add_blast(b):
    X, Y = axes(BN); g = np.random.RandomState(6)
    M = np.stack([X, Y, BN], 1); V, F = ell((0, 0, 0), (0.083, 0.083, 0.044), sub=4); th = np.arctan2(V[:, 1], V[:, 0]); V = V * (1 + 0.07 * np.sin(9 * th) + 0.05 * np.sin(14 * th + 40 * V[:, 2]))[:, None]
    b.add("blast", (V @ M.T + BC, F), CHAR, "head")
    b.paint(lambda P: 0.8 * smoothstep(0.2, 0.75, np.sin(70 * P[:, 0] + 3) * np.sin(80 * P[:, 1]) * np.sin(75 * P[:, 2] + 1)), CHARLT, on=["blast"])
    n = 0
    def ember(p, d, L, r, stops=EMBER, bend=0.0, glow=LIT):
        nonlocal n
        d = unit(*d); s = unit(*np.cross(d, BN + (0.01, 0, 0))); P = [p + d * L * t + s * L * bend * t * t + (0, 0, -0.10 * L * t * t) for t in (0, 0.3, 0.65, 1.0)]
        V, F = tube(P, [r * 0.8, r, r * 0.75, r * 0.12], seg=6, per=2); t = np.clip(((V - p) @ d) / L, 0, 1)
        b.add(f"ember{n}", outward((V, F)), None, "head", tint=ramp(t, stops), fuse=False, glow=glow); n += 1
    # its ragged rim, three rounds of embers, and the rays of the shell going off in the middle
    rust, gold = [(0, "#2C120A"), (0.5, "#6A2A10"), (1, "#B2561A")], [(0, "#7A3012"), (0.45, "#E8802A"), (1, "#FFE08A")]
    mid = [(0, "#3E190C"), (0.4, "#A8481A"), (0.8, "#EE8A2A"), (1, "#FFC45A")]
    for j, w in enumerate(spread(150, 0.7)):
        w = w + g.normal(size=3) * 0.12; w /= np.linalg.norm(w)
        if w[2] > 0.72 or w[2] < -0.75:
            continue
        o = M @ (w * (0.083, 0.083, 0.044)); d = M @ unit(w[0], w[1], w[2] * 0.75 + 0.08); flat = 1 - abs(w[2]); st = ((mid, gold, mid, rust, gold, mid) if flat > 0.72 else (rust, mid, rust, rust, mid, rust))[g.randint(6)]
        ember(BC + o * 0.88, d, (0.022 + 0.034 * flat) * g.uniform(0.5, 1.7), g.uniform(0.0062, 0.0112), st, g.uniform(-0.5, 0.5))
    for j, w in enumerate(spread(64, 1.9)):                                                  # clinker thrown up between them
        if w[2] > 0.8:
            continue
        o = M @ (w * (0.085, 0.085, 0.046)); r = g.uniform(0.008, 0.0155); V, F = fg.rg.boulder(BC + o, (r, r * 0.9, r * 0.8), rot=g.uniform(0, 180, 3), seed=j, n=12)
        b.stone(f"clinker{j}", (V, F), (("#F09A35", "#C9591E", "#6E2A12"), ("#8A3A18", "#5C2412", "#2E120A"), ("#D8701F", "#9A3F16", "#4A1C0E"))[j % 3], "head", j)
    pal = ("#FFD65A", "#F58A2A", "#52C6D8", "#FFE9A0", "#EE5FA8", "#F58A2A", "#FFD65A", "#8BD45A", "#F2702A")
    for j in range(24):
        q = 2 * math.pi * j / 24 + g.uniform(-0.1, 0.1); o = X * math.cos(q) + Y * math.sin(q); s = np.cross(BN, o); L = 0.088 * g.uniform(0.62, 1.2); w = pal[g.randint(9)]
        P = [BC + o * L * t + s * 0.012 * t * t + BN * (0.0445 * math.sqrt(max(1 - (L * t / 0.105) ** 2, 0.03)) + 0.006 + 0.012 * math.sin(math.pi * min(t, 1))) for t in (0.17, 0.45, 0.75, 1.05)]
        b.add(f"ray{j}", outward(tube(P, [0.0014, 0.0026, 0.0038, 0.0012], seg=6, per=3)), w, "head", fuse=False, glow=LIT)
    for j in range(13):                                                                    # a few sparks of colour thrown out of it, each still on its thread
        q = 2 * math.pi * (j + 0.3) / 13; o = X * math.cos(q) + Y * math.sin(q); ember(BC + o * 0.088, o + BN * g.uniform(-0.1, 0.5), 0.062 * g.uniform(0.8, 1.2), 0.0062, [(0, "#C2551C"), (0.5, "#F2902E"), (1, pal[(j * 2) % 9])], g.uniform(-0.3, 0.3))


# ==== the harlequin ===========================================================================================================
def add_body(b):
    P = [(0, 0.0, 0.318), (0, 0.0, 0.345), (0, 0.002, 0.395), (0, 0.0, 0.445), (0, 0.004, 0.485), (0, 0.002, 0.53)]; R = [0.030, 0.0455, 0.0345, 0.0475, 0.0455, 0.026]
    b.add("trunk", tube(P, np.array(R) - 0.004, seg=14), BLACK, "body")
    wh = whorl(48, 0.078, 0.0172, 0.066, rings(0.03))
    clad(b, "suit", P, R, lambda a, s, r: np.where((a > 4) & (a < 176) & (s < 0.128 - 0.03 * np.clip((60 - a) / 60, 0, 1)), wh(a, s, r), 0.0), "body", seg=56, step=0.0042, flat=0.86)
    for i, (x, z, r) in enumerate(((0.010, 0.468, 0.0135), (0.012, 0.437, 0.0128), (0.012, 0.408, 0.012))):
        y = -0.86 * np.interp(z, [q[2] for q in P], R); b.add(f"button{i}", outward(ell((x, y - 0.006, z), (r,) * 3, sub=2)), WHITE, "body", fuse=False, surface="fur")
    # the collar's points, black and white by turns, a bell on each
    for i in range(9):
        a = math.radians(40 * i + 12); o = np.array([math.sin(a), -math.cos(a), 0]); t = np.array([math.cos(a), math.sin(a), 0]); c = np.array([0, 0.002, 0.0]); L = 0.074 if i % 2 else 0.064
        top = c + o * 0.027 + (0, 0, 0.527); mid = c + o * (0.056) + (0, 0, 0.508); tip = c + o * (0.056 + L * 0.62) + (0, 0, 0.508 - L * 0.78)
        Q = [top + t * w for w in (-0.013, 0.013)] + [mid + t * w for w in (-0.0225, 0.0225)] + [mid + (0, 0, 0.006), tip]; Q += [q - o * 0.008 - (0, 0, 0.006) for q in Q[:4]]
        b.stone(f"collar{i}", hull(Q, merge=5), ("#D8DBE6", "#C4C6D6", "#8F8BA2") if i % 2 == 0 else SHOE, "body", i, surface="cloth", wild=0.02)
        b.add(f"bell{i}", outward(ell(tip + (0, 0, -0.005), (0.0098,) * 3, sub=2)), "#B9B7C6", "body", fuse=False, surface="metal")


def add_legs(b):
    for q, H_, K, A, rad, pat in (("L", (-0.0235, 0.0, 0.335), (-0.045, -0.026, 0.195), (-0.066, 0.004, 0.05), (0.0315, 0.026, 0.0205, 0.0175), chequer(5, 0.052)),
                                  ("R", (0.0255, 0.0, 0.335), (0.08, -0.046, 0.2), (0.071, 0.014, 0.052), (0.033, 0.0285, 0.0215, 0.0165), None)):
        H_, K, A = (np.array(p) for p in (H_, K, A)); long = np.linalg.norm(K - H_)
        if pat is None:
            w = whorl(20, long * 0.6, 0.0172, 0.040, rings(0.0235)); pat = lambda a, s, r: np.where(s < long * 1.04, w(a, s, r), bars(7)(a, s, r))
        clad(b, "leg" + q, [H_, H_ * 0.45 + K * 0.55 + (0, -0.008, 0.0), K, K * 0.5 + A * 0.5 + (0, 0.004, 0), A], [rad[0], rad[1] * 1.06, rad[2], rad[2] * 0.98, rad[3]], pat, "leg" + q)
        d = unit(-0.35, -0.94, 0) if q == "L" else unit(0.62, -0.78, 0); up = np.array([0, 0, 1.0]); s = np.cross(d, up); f = A * (1, 1, 0) + d * 0.004    # the shoe: a cuff, a sole and a toe rolled up over itself
        curl = [f - d * 0.024 + up * 0.0235, f + d * 0.018 + up * 0.026, f + d * 0.056 + up * 0.0175, f + d * 0.092 + up * 0.0165, f + d * 0.118 + up * 0.033, f + d * 0.115 + up * 0.056, f + d * 0.097 + up * 0.0585, f + d * 0.0935 + up * 0.0455]
        V, F = tube(curl, [0.0225, 0.0245, 0.0175, 0.0135, 0.0115, 0.0098, 0.0078, 0.0055], seg=12, per=4); n = V[:, 2]
        b.add("shoe" + q, outward((V, F)), None, "leg" + q, tint=ramp(n / 0.06, [(0, SHOE[2]), (0.4, SHOE[1]), (1, "#4A4653")]), fuse=False, surface="leather")
        for i in range(7):
            a = 2 * math.pi * i / 7; o = d * math.cos(a) + s * math.sin(a); p = A + (0, 0, 0.004)
            b.stone(f"shoecuff{q}{i}", hull([p + o * 0.012 - up * 0.022, p + o * 0.024 - up * 0.014 + np.cross(up, o) * 0.013, p + o * 0.024 - up * 0.014 - np.cross(up, o) * 0.013, p + o * 0.031 + up * 0.019, p + o * 0.013 + up * 0.006], merge=4), SHOE, "leg" + q, i, surface="leather", wild=0.02)


def add_hand(b, tag, W, d, palm, bone, spread_, curl, size=1.0):
    """A long white glove from the wrist W along d, its palm looking palm: a pointed cuff, four fingers and a thumb."""
    d = unit(*d); n = np.array(palm, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n); S = size; tint = lambda V, F: None
    for i in range(6):
        a = 2 * math.pi * i / 6; o = n * math.cos(a) + s * math.sin(a); t = np.cross(d, o)
        b.stone(f"cuff{tag}{i}", hull([W + d * 0.010 * S + o * 0.014 * S, W + o * 0.0235 * S + t * 0.0125 * S + d * 0.004, W + o * 0.0235 * S - t * 0.0125 * S + d * 0.004, W - d * 0.027 * S + o * 0.036 * S, W + o * 0.012 * S - d * 0.004], merge=4), ("#D8DBE6", "#C0C2D2", "#8F8BA2"), bone, i, surface="cloth", wild=0.02)
    def part(nm, P, R, seg=9):
        V, F = tube(P, np.array(R) * S, seg=seg, per=4); t = np.clip((V - W) @ d / (0.115 * S), 0, 1)
        b.add(nm + tag, outward((V, F)), None, bone, tint=ramp(t, [(0, "#C2C4D2"), (0.35, GLOVE), (1, "#DCDFE8")]), fuse=False, surface="cloth")
    V, F = tube([W, W + d * 0.022 * S, W + d * 0.043 * S], np.array([0.0145, 0.0205, 0.0185]) * S, seg=12, per=4); k = W + d * 0.02 * S; V = V - np.outer((V - k) @ n * 0.38, n)
    b.add("palm" + tag, outward((V, F)), None, bone, tint=ramp(np.clip((V - W) @ d / (0.06 * S), 0, 1), [(0, "#B4B4C6"), (1, GLOVE)]), fuse=False, surface="cloth")
    for i, (x, L) in enumerate(((-1.0, 0.9), (-0.34, 1.08), (0.34, 1.05), (1.0, 0.86))):
        e = unit(*(d + s * x * spread_)); p = W + (d * 0.040 + s * 0.0138 * x) * S; c = curl[i % len(curl)]; m = p + (e * 0.030 * L) * S; q = m + unit(*(e + n * c)) * 0.026 * L * S; z = q + unit(*(e + n * c * 2.1)) * 0.020 * L * S
        part(f"finger{i}", [p, m, q, z], [0.0082, 0.0076, 0.0066, 0.0032])
    e = unit(*(d * 0.55 + s * -0.95 + n * 0.25)); p = W + (d * 0.014 - s * 0.012) * S; part("thumb", [p, p + e * 0.024 * S, p + e * 0.036 * S + d * 0.016 * S], [0.0092, 0.0082, 0.0036])


def add_arms(b):
    ch, wl = chequer(4, 0.044), lambda long: whorl(-10, long * 0.5, 0.0158, 0.036, rings(0.024))
    for tag, bone, S, E, W in (("L", "armL", (-0.048, 0.0, 0.484), (-0.098, -0.012, 0.392), (-0.110, -0.075, 0.292)),
                               ("R", "armR", (0.048, -0.004, 0.484), (0.112, -0.036, 0.398), (0.196, -0.092, 0.438)),
                               ("X", "armR", (0.046, 0.012, 0.478), (0.112, 0.012, 0.378), (0.168, -0.024, 0.28))):
        S, E, W = np.array(S), np.array(E), np.array(W); long = np.linalg.norm(E - S); w = wl(long); half = bars(2, 0.25)
        up = (lambda a, s, r, w=w: w(a, s, r)) if tag == "L" else half if tag == "R" else rings(0.024)
        fore = bars(6) if tag == "R" else ch
        pat = lambda a, s, r, up=up, fore=fore, long=long: np.where(s < long, up(a, s, r), fore(a, s, r))
        clad(b, "arm" + tag, [S, (S + E) / 2 + (0, 0, 0.003), E, (E + W) / 2, W], [0.0225, 0.0215, 0.0185, 0.0175, 0.0155], pat, bone, seg=38, step=0.0047)
        if tag == "R":
            add_hand(b, tag, W, (0.80, -0.12, 0.55), (-0.35, -0.6, 0.7), bone, 0.6, (0.12, 0.05, 0.1, 0.2), 1.15)
        elif tag == "L":
            add_hand(b, tag, W, (-0.02, -0.28, -1), (0.35, -0.9, 0.0), bone, 0.30, (0.3, 0.2, 0.25, 0.4), 1.15)
        else:
            add_hand(b, tag, W, (0.12, -0.2, -1), (-0.2, -0.95, 0.1), bone, 0.32, (0.35, 0.22, 0.3, 0.45), 1.12)


def add_cape(b):
    """The cape: hung from the shoulders, belling out behind it, striped on both its faces, its two front corners long."""
    N = 17; dark, white, lil, blk = (srgb(c) for c in (BLACK, WHITE, LILAC, "#211F27"))
    def at(u, v):
        x = 2 * u - 1; w = v ** 0.92; ph = np.radians(np.where(x < 0, x * (128 - 22 * w), x * (104 - 12 * w))); R = 0.050 + 0.232 * w ** 1.15 + 0.03 * w * np.abs(x) ** 3 + 0.0075 * w * np.cos(x * 9 * math.pi)
        drop = 0.268 + 0.118 * np.abs(x) ** 2.6 + 0.018 * np.where(x < 0, 1, 0) * np.abs(x) ** 2
        return np.stack([np.sin(ph) * R * 1.03, 0.004 + np.cos(ph) * R * 0.92, 0.522 - 0.012 * np.abs(x) - drop * w], -1)
    stripe = lambda u: (((u * N) % 1.0) < 0.5)[:, None]
    out = lambda u, v: np.where(stripe(u), white, dark) * (0.94 + 0.08 * np.cos((2 * u - 1) * 9 * math.pi) * v)[:, None]
    inn = lambda u, v: np.where(stripe(u), lil * 0.92, blk) * (0.66 + 0.4 * v)[:, None]
    painted(b, "cape", at, N * 10 + 1, 24, 0.0085, out, inn, "body", surface="cloth")


def pyrocephalon(src, out):
    k = Kit(src, coat="cloth"); b = Golem(k)
    add_body(b); add_blast(b); add_orbs(b); add_legs(b); add_arms(b); add_cape(b)
    ob = b.build(voxel=0.0075, smooth=2, band=0.004, wband=0.02)
    ease(ob, {"arm": 0.8})
    states(b, lambda state: add_eyes(b, state))
    k.export(out)


if __name__ == "__main__":
    pyrocephalon(*args())
