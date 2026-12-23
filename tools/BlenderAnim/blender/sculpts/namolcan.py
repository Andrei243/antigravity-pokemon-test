# Namolcan, the walking mud volcano (Carpathia No. 10146), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py). It is what namolel.py's blob grows into, in the same grey mud; its helpers for stone are sarel.py's:
#   blender --background --factory-startup --python sculpts/namolcan.py -- <the export's Namolcan.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10146-Namolcan.jpg) and its brief (CP-dex-3-river-and-caves.md, "146.
# Namolcan"): the mud volcano got up on four legs. A steep cone of dried clay split into slabs, salt gleaming pale yellow in a belt of
# its cracks, its foot under an older darker crust; a crater of wet mud that runs over the rim and hangs down its front, bubbles
# swelling out of it; low before it a great toad's face with two heavy bosses for brows, a scowl and mud at the lip.
#
# The slabs are cut on the cone unrolled (unroll): points scattered over it, a cell to each, the cells of one slab a hair apart and
# two slabs a finger (slabs). Every one is a plate of its own with thickness, so the cracks are real and the salt lies in them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, outward, eye_look, polygon, sibling, args

s_ = sibling("sarel")
m, mix, noise, relief = s_.m, s_.mix, s_.noise, sibling("stalaghet").w.relief

CLAY, CLAYLT, CLAYDK, OLD, OLDDK = "#8F8B7E", "#A19D90", "#736C63", "#625C50", "#4B463D"
FLOOR, SALT, SALTDK = "#352F2A", "#FBF0BC", "#C9BC86"
SKIN, SKINDK, SKINLT, LIP, HOLLOW = "#7E7A70", "#5B544D", "#98948A", "#726C5D", "#453D38"
MUD, MUDLT, MUDDK, INK, CLAW = "#7A7F74", "#A6ABA0", "#555A50", "#1E1917", "#4F483E"
CAM = math.radians(31)

# ==== the cone =======================================================================================================================
Z = np.array([0.075, 0.1, 0.15, 0.21, 0.3, 0.42, 0.56, 0.7, 0.8, 0.87])
R = np.array([0.14, 0.26, 0.35, 0.385, 0.38, 0.335, 0.278, 0.224, 0.192, 0.176])
S = np.r_[0, np.cumsum(np.hypot(np.diff(Z), np.diff(R)))]
FZ = np.linspace(Z[0], Z[-1], 400); FR = np.convolve(np.pad(np.interp(FZ, Z, R), 12, mode="edge"), np.ones(25) / 25, "valid"); FY = np.r_[0, np.cumsum(np.hypot(np.diff(FZ), np.diff(FR)) / ((FR[1:] + FR[:-1]) / 2))]


def cone(a, y, h=0.0):
    """A place on the cone: a round it from before it, y up it unrolled, h off it."""
    z, r = np.interp(y, FY, FZ), np.interp(y, FY, FR); e = 1e-3; dz, dr = np.interp(y + e, FY, FZ) - np.interp(y - e, FY, FZ), np.interp(y + e, FY, FR) - np.interp(y - e, FY, FR); L = np.hypot(dz, dr) + 1e-12; no, nz = dz / L, -dr / L
    q = r + no * h; return np.stack([np.sin(a) * q, -np.cos(a) * q * 0.86 + 0.015, z + nz * h], -1)


def rag(a, y):
    """The wander of every crack: the same for the two slabs that share it."""
    P = np.stack([np.sin(a), np.cos(a), y], -1); return noise(P, 1.9, 3.0) * 0.045 + noise(P, 5.0, 8.0) * 0.012, noise(P, 1.9, 17.0) * 0.045 + noise(P, 5.0, 23.0) * 0.012


def salted(a, y):
    """Where the salt lies: a ragged belt round its middle."""
    z = np.interp(y, FY, FZ); P = np.stack([np.sin(a), np.cos(a), y], -1); return smoothstep(0.17, 0.1, np.abs(z - 0.52 - 0.05 * np.sin(2 * a + 0.8))) * smoothstep(-0.25, 0.05, noise(P, 1.1, 5.0))


def clip(Q, n, d):
    """A polygon cut by the half plane q·n <= d."""
    out = []; s = Q @ n - d
    for i in range(len(Q)):
        j = (i + 1) % len(Q)
        if s[i] <= 0: out.append(Q[i])
        if s[i] * s[j] < 0: out.append(Q[i] + (Q[j] - Q[i]) * s[i] / (s[i] - s[j]))
    return np.array(out)


def unroll(seed, rows):
    """The points scattered over the cone and which slab each belongs to. rows: (height, how many round, how many cells a slab)."""
    rs = np.random.RandomState(seed); X, K, g = [], [], 0
    for r, (z, n, c) in enumerate(rows):
        y = np.interp(z, FZ, FY)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + rs.uniform(-0.22, 0.22)) / n - math.pi; y0 = y + rs.uniform(-0.1, 0.1); w = 2 * math.pi / n
            for j in range(1 + (rs.rand() < c - 1)): X.append((a + rs.uniform(-0.3, 0.3) * w * (j > 0), y0 + rs.uniform(-0.32, 0.32) * w * (j > 0))); K.append(g)
            g += 1
    return np.array(X), np.array(K), rs


def slabs(k):
    X, K, rs = unroll(12, ((0.15, 9, 1.4), (0.3, 9, 1.8), (0.45, 9, 1.8), (0.61, 8, 1.8), (0.78, 8, 1.6)))
    T = np.vstack([X + (o, 0) for o in (0, 2 * math.pi, -2 * math.pi)]); KT = np.tile(K, 3); tilt = rs.normal(size=(K.max() + 1, 3)) * (0.05, 0.05, 0.007); tone = rs.uniform(-1, 1, (len(X), 2)); Y0, Y1 = FY[0] + 0.55, FY[-1]; Vs, Fs, Cs, at = [], [], [], 0
    for i, x in enumerate(X):
        Q = np.array([(x[0] - 1.2, Y0), (x[0] + 1.2, Y0), (x[0] + 1.2, Y1), (x[0] - 1.2, Y1)]); r = np.interp(x[1], FY, FR)
        for j, t in enumerate(T):
            d = t - x; L = np.linalg.norm(d)
            if L < 1e-9 or L > 2.4: continue
            Q = clip(Q, d / L, d @ (t + x) / 2 / L - (0.0022 if KT[j] == K[i] else 0.0105) / r)
            if len(Q) < 3: break
        if len(Q) < 3: continue
        O = []                                                                                       # its outline walked in short steps, then ragged
        for a, b in zip(Q, np.roll(Q, -1, 0)): n = max(1, int(np.linalg.norm(b - a) * r / 0.016)); O += [a + (b - a) * t for t in np.linspace(0, 1, n + 1)[:-1]]
        O = np.array(O); n = len(O); dx, dy = rag(O[:, 0], O[:, 1]); c = O.mean(0); face = (abs(math.atan2(math.sin(x[0]), math.cos(x[0]))) < 0.36) * (np.interp(x[1], FY, FZ) < 0.3)
        if face: continue                                                                            # the head stands there
        low = smoothstep(0.42, 0.3, np.interp(x[1], FY, FZ) + 0.05 * math.sin(3 * x[0] + 1)); t = tilt[K[i]]; h0 = 0.034 + t[2] + 0.012 * low
        for f, h in ((1.0, -0.012), (1.0, 0.62), (0.955, 0.9), (0.88, 1.0), (0.6, 1.03), (0.3, 1.05)):
            q = c + (np.column_stack([O[:, 0] + dx, O[:, 1] + dy]) - c) * f; q[:, 1] = np.minimum(q[:, 1], Y1 - 0.0 + 0.05 * np.sin(5 * q[:, 0]) * (O[:, 1] > Y1 - 0.02)); H = h * (h0 + (q[:, 0] - x[0]) * t[0] + (q[:, 1] - x[1]) * t[1]) if h > 0 else np.full(n, h); Vs.append(cone(q[:, 0], q[:, 1], H))
            C = np.tile(srgb(CLAY), (n, 1)); C = mix(C, CLAYLT, np.full(n, max(0, tone[i, 0]) * 0.8)); C = mix(C, CLAYDK, np.full(n, max(0, -tone[i, 0]) * 0.55)); C = mix(C, OLD if tone[i, 1] > -0.2 else OLDDK, np.full(n, low * 0.92))
            P = Vs[-1]; C = mix(C, CLAYLT, smoothstep(0.1, 0.6, noise(P * 7, 1.0, 4.0)) * 0.35 * (1 - low)); w = salted(q[:, 0], q[:, 1])
            if h < 0.7: C = mix(mix(C, FLOOR, np.full(n, 0.55)), SALT, w * 0.95)
            elif h < 0.95: C = mix(mix(C, CLAYLT, np.full(n, 0.55 * (1 - 0.5 * low))), SALT, w * 0.8)
            Cs.append(C)
        Fs += [[at + e * n + j, at + e * n + (j + 1) % n, at + (e + 1) * n + (j + 1) % n, at + (e + 1) * n + j] for e in range(5) for j in range(n)] + [[at + 5 * n + j for j in range(n)]]; at += 6 * n
    V = np.vstack(Vs); m.tint(k, "slabs", (V, Fs), np.vstack(Cs), "body", surface="shell")
    na, ny = 100, 42; a, y = np.meshgrid(np.linspace(-math.pi, math.pi, na, endpoint=False), np.linspace(FY[0], FY[-1] - 0.03, ny)); a, y = a.ravel(), y.ravel(); P = cone(a, y); G = [[r * na + j, r * na + (j + 1) % na, (r + 1) * na + (j + 1) % na, (r + 1) * na + j] for r in range(ny - 1) for j in range(na)] + [list(range(na))[::-1]]
    b = np.linspace(-math.pi, math.pi, na, endpoint=False); W = [P]; C = [mix(np.tile(srgb(FLOOR), (len(P), 1)), SALT, salted(a, y) * 0.95)]                          # the ground under them, and the crater's wall
    for i, (r, z, c) in enumerate(((0.184, 0.872, CLAYDK), (0.158, 0.876, CLAYDK), (0.151, 0.855, "#5A4F49"), (0.145, 0.79, "#4A403B"))):
        q = r + 0.008 * np.sin(5 * b + 1) + 0.005 * np.sin(11 * b); W.append(np.column_stack([np.sin(b) * q, -np.cos(b) * q * 0.86 + 0.015, np.full(na, z) + (0.012 * np.sin(4 * b + 0.5) + 0.007 * np.sin(9 * b)) * (i < 3)])); C.append(np.tile(srgb(c), (na, 1))); o = (ny - 1 + i) * na; G += [[o + j, o + (j + 1) % na, o + na + (j + 1) % na, o + na + j] for j in range(na)]
    G.append([(ny + 3) * na + j for j in range(na)]); m.tint(k, "core", outward((np.vstack(W), G)), np.vstack(C), "body", surface="shell")


# ==== mud ============================================================================================================================
def wet(V, F, dark=0.0):
    N = relief(V, F)[1]; C = mix(np.tile(srgb(MUD), (len(V), 1)), MUDDK, smoothstep(0.0, -0.6, N[:, 2]) * 0.8); C = mix(C, MUDLT, smoothstep(0.9, 0.95, N @ unit(0.1, -0.75, 0.6)) * 0.9); C = mix(C, MUDDK, smoothstep(0.35, 0.05, N @ unit(0.5, -0.85, 0.1)) * (N[:, 2] < 0.6) * 0.7); return C


def add_mud(k):
    pool = [ell((0, 0.015, 0.836), (0.153, 0.132, 0.016), sub=4)] + [ell((x, y + 0.015, 0.848), (r, r, r * 0.7), sub=3) for x, y, r in ((0.06, 0.03, 0.034), (-0.02, 0.07, 0.022), (0.085, -0.045, 0.02))]
    a0 = 0.14; d = lambda a, r, z: np.array((math.sin(a) * r, -math.cos(a) * r * 0.86 + 0.015, z))
    run = [tube([d(a0 + o, 0.11, 0.838), d(a0 + o, 0.16, 0.876), d(a0 + o * 1.1, 0.212, 0.872), d(a0 + o * 1.15, 0.241, 0.815), d(a0 + o * 1.1, 0.254, 0.765)], [0.03, 0.032, 0.031, 0.03, 0.024], seg=12, per=5) for o in (-0.18, -0.06, 0.07)] + [tube([d(a0 + 0.2, 0.11, 0.838), d(a0 + 0.21, 0.16, 0.872), d(a0 + 0.23, 0.212, 0.868), d(a0 + 0.25, 0.236, 0.83)], [0.026, 0.028, 0.026, 0.024], seg=12, per=5)]
    for o, z1, r in ((-0.17, 0.6, 0.027), (0.05, 0.7, 0.022)):               # what hangs from it: thin, then a drop
        f = lambda z: 0.254 + (0.765 - z) * 0.4; run.append(tube([d(a0 + o, f(0.785), 0.785), d(a0 + o, f((0.785 + z1) / 2), (0.785 + z1) / 2), d(a0 + o, f(z1) - 0.002, z1)], [r * 1.25, r * 0.85, r * 0.9], seg=12, per=5)); run.append(ell(d(a0 + o, f(z1), z1), (r * 1.15, r * 1.1, r * 1.5), sub=3))
    V, F = m.melt(k, pool + run, 0.0085, 2); m.tint(k, "mud", (V, F), wet(V, F), "body", surface="metal")


def add_bubbles(k):
    """Bubbles of thick mud: a clear middle, a dark skin where one looks along it, the light on its shoulder."""
    for i, (x, y, z, r) in enumerate(((0.015, 0.03, 0.898, 0.066), (0.13, 0.05, 1.022, 0.067))):
        V, F = ell((x, y, z), (r, r, r * 0.98), sub=4 if i < 2 else 3); N = (V - (x, y, z)) / r; c = np.abs(N[:, 0] * math.sin(CAM) - N[:, 1] * math.cos(CAM)); C = mix(np.tile(srgb("#B9BDB0"), (len(V), 1)), "#D9DCB4", smoothstep(0.88, 0.97, c)); C = mix(C, "#8D8892", smoothstep(0.62, 0.3, c) * 0.9)
        f = np.sign(N[:, 0] * math.sin(CAM) - N[:, 1] * math.cos(CAM)); q = np.column_stack([N[:, 0] * math.cos(CAM) + N[:, 1] * math.sin(CAM), N[:, 2]]) * np.column_stack([f, np.ones(len(V))]); C = mix(C, "#FBFCF4", smoothstep(1.1, 0.9, np.hypot((q[:, 0] + 0.42) / 0.2, (q[:, 1] - 0.5) / 0.15))); C = mix(C, "#F3F4EA", smoothstep(1.1, 0.8, np.hypot((q[:, 0] - 0.45) / 0.09, (q[:, 1] + 0.5) / 0.07)) * 0.8)
        m.tint(k, f"bubble{i}", (V, F), C, "crater", surface="metal")


# ==== the toad =======================================================================================================================

def add_head(k):
    H = lambda n, c, r, **kw: k.add(n, ell(c, r, sub=4, **kw), SKIN, "head", surface="shell")
    H("skull", (0, -0.215, 0.29), (0.215, 0.165, 0.165)); H("cheeks", (0, -0.23, 0.205), (0.235, 0.16, 0.115)); H("throat", (0, -0.2, 0.15), (0.205, 0.15, 0.085)); H("crown", (0, -0.2, 0.41), (0.18, 0.13, 0.1))
    H("snout", (0, -0.345, 0.296), (0.075, 0.055, 0.04)); H("upper", (0, -0.355, 0.262), (0.12, 0.04, 0.03))
    for s in (1, -1): H(f"boss{s}", (0.1 * s, -0.325, 0.37), (0.09, 0.055, 0.04), rot=(10, -16 * s, 14 * s)); H(f"seat{s}", (0.108 * s, -0.312, 0.296), (0.064, 0.062, 0.05))
    k.add("lip", tube([(-0.17, -0.31, 0.178), (-0.115, -0.374, 0.208), (0.0, -0.403, 0.222), (0.115, -0.374, 0.208), (0.17, -0.31, 0.178)], [0.02, 0.029, 0.031, 0.029, 0.02], seg=14, per=6), LIP, "head", surface="shell")


def mouth_z(x): return 0.253 - 0.052 * smoothstep(0.045, 0.165, np.abs(x)) + 0.005 * np.cos(x * 60) * (np.abs(x) < 0.06)


def skin(P, C):
    n = len(P); C = np.tile(srgb(SKIN), (n, 1)); x, y, z = P.T; C = mix(C, SKINLT, smoothstep(0.1, 0.6, noise(P * 6, 1.0, 2.0)) * 0.35); C = mix(C, SKINDK, smoothstep(0.17, 0.08, z) * 0.75); C = mix(C, CLAY, smoothstep(0.38, 0.45, z) * 0.7)
    for s in (1, -1):
        q = np.hypot((x - 0.1 * s) / 0.072, (z - 0.392) / 0.03); C = mix(C, SKINLT, smoothstep(1.2, 0.5, q) * (y < -0.25)); C = mix(C, HOLLOW, smoothstep(1.25, 0.85, np.hypot((x - 0.108 * s) / 0.066, (z - 0.304) / 0.038)) * (y < -0.22) * 0.9)
        C = mix(C, HOLLOW, smoothstep(0.0085, 0.004, np.abs(np.hypot((x - 0.105 * s) / 0.088, (z - 0.385) / 0.062) - 1.0) * 0.07) * (z > 0.36) * (np.abs(x) < 0.12) * 0.55)
        C = mix(C, INK, smoothstep(0.012, 0.007, np.hypot((x - 0.023 * s) * 0.9, z - 0.312)) * (y < -0.3))
    C = mix(C, SKINDK, smoothstep(0.007, 0.003, np.abs(np.abs(x) - 0.012 - 0.15 * (z - 0.34))) * (np.abs(z - 0.365) < 0.03) * (y < -0.25) * 0.8)                                       # the frown between the bosses
    l = np.abs(z - (mouth_z(x) - 0.042)); C = mix(C, LIP, smoothstep(0.036, 0.024, l) * (np.abs(x) < 0.17) * (y < -0.25))
    for p, w, L, sd in (((0.05, -0.37, 0.135), (0.75, 0, 0.66), 0.075, 0.1), ((-0.09, -0.34, 0.13), (-0.5, 0, 0.86), 0.07, 0.4), ((0.19, -0.25, 0.23), (0.3, 0.2, 0.9), 0.06, 0.7), ((-0.19, -0.25, 0.25), (0.3, 0.2, 0.9), 0.05, 0.7)): C = s_.crack(P, C, HOLLOW, p, w, L, width=0.0055, zig=0.02, wave=8, seed=sd, k=0.9)
    return C


def add_mouth(k, T):
    on = lambda x, z, up=0.0: (lambda h: np.array(h[0]) + np.array(h[1]) * up)(T.ray_cast(Vector((x, -0.8, z)), Vector((0, 1, 0))))
    X = np.linspace(-0.168, 0.168, 31); r = np.interp(np.abs(X), [0, 0.13, 0.168], [0.0125, 0.0105, 0.003]); V, F = tube([on(x, mouth_z(x) - 0.012, -0.001) for x in X], r, seg=8, per=2); m.tint(k, "maw", (V, F), np.tile(srgb(INK), (len(V), 1)), "head", surface="shell")
    for i, (x, L, w) in enumerate(((-0.128, 0.045, 0.0125), (0.112, 0.06, 0.0145), (-0.025, 0.018, 0.011))):   # mud at the lip
        z0 = mouth_z(x) - 0.026; p = [on(x, z0 - L * t, 0.001) for t in (0, 0.5, 1)]; V, F = m.melt(k, [tube(p, [w * 1.3, w * 0.8, w * 0.9], seg=10, per=4), ell(p[-1], (w * 1.2, w, w * 1.5), sub=2), tube([on(x - w * 2.2, z0 + 0.004, 0.0), p[0], on(x + w * 2.2, z0 + 0.004, 0.0)], [w * 0.5, w, w * 0.5], seg=8, per=3)], 0.005, 1); m.tint(k, f"drool{i}", (V, F), wet(V, F), "head", surface="metal")


def add_legs(k):
    for s, S in ((1, "R"), (-1, "L")):
        for b, x, y, r in ((f"leg{S}", 0.318 * s, -0.225, 1.04), (f"hind{S}", 0.32 * s, 0.225, 1.0)):
            f = -1 if y < 0 else 0.4; top = np.array((x - 0.035 * s, y * 0.86, 0.23)); foot = np.array((x + 0.012 * s, y - 0.015, 0.05)); parts = [ell(top, (0.1 * r, 0.1 * r, 0.085), sub=3), tube([top, (top + foot) / 2 + (0.02 * s, -0.012, 0.005), foot], [0.092 * r, 0.089 * r, 0.084 * r], seg=18, per=5), ell(foot + (0, -0.012, -0.012), (0.096 * r, 0.1 * r, 0.05), sub=3)]
            V, F = m.melt(k, parts, 0.0095, 2); V[:, 2] = np.maximum(V[:, 2], 0.0); N = relief(V, F)[1]; C = mix(np.tile(srgb("#6F6959"), (len(V), 1)), "#878172", smoothstep(0.1, 0.8, N[:, 2]) * 0.8); C = mix(C, "#4A443A", smoothstep(-0.1, -0.7, N[:, 2]) * 0.8)
            W = V + 0.011 * np.column_stack([noise(V * 5, 1.0, 3.0), noise(V * 5, 1.0, 9.0), noise(V * 5, 1.0, 14.0)]); rs = np.random.RandomState(40 + s + int(y > 0)); q = np.linspace(0, 6.283, 6, endpoint=False); Q = np.vstack([np.column_stack([x + np.sin(q + j) * 0.1, y + np.cos(q + j) * 0.1, np.full(6, z)]) + rs.normal(size=(6, 3)) * 0.018 for j, z in enumerate((0.06, 0.135, 0.21, 0.28))])
            D = np.linalg.norm(W[:, None] - Q[None], axis=2); o = np.sort(D, 1); i = D.argmin(1); C = mix(C, "#7D7767", (i % 3 == 0) * 0.5); C = mix(C, "#39322A", smoothstep(0.0125, 0.005, o[:, 1] - o[:, 0]) * 0.9); m.tint(k, f"limb{b}", (V, F), C, b, surface="shell")
            for i, t in enumerate((-34, 0, 34)):                                                     # three blunt claws
                a = math.radians(t + 10 * s); u = np.array((math.sin(a), -math.cos(a), 0)); V, F = ell((0, 0, 0), (0.033 * r, 0.043 * r, 0.036 * r), sub=3); V = V @ np.stack([np.array((-u[1], u[0], 0)), u, (0, 0, 1.0)]) + foot + (0, -0.012, 0) + u * 0.088 * r; V[:, 2] = np.maximum(V[:, 2] - 0.02, 0.0); C = mix(np.tile(srgb(CLAW), (len(V), 1)), "#8C8472", smoothstep(0.045, 0.06, V[:, 2] + 0.12 * (V - foot) @ u) * 0.8); m.tint(k, f"claw{b}{i}", outward((V, F)), C, b, surface="shell")


SCOWL = [(-1.0, -0.42), (-0.7, -0.78), (-0.2, -0.98), (0.35, -0.95), (0.8, -0.62), (1.0, -0.1), (0.98, 0.42), (0.75, 0.72), (0.2, 0.5), (-0.4, 0.18), (-0.85, -0.05)]


def bead(u, v):
    r = np.hypot(u, v); C = np.tile(srgb("#1B1512"), (len(u), 1)); C = mix(C, "#57504A", smoothstep(-0.3, -0.7, v) * smoothstep(0.95, 0.8, r)); C = mix(C, "#FFFFFF", smoothstep(0.27, 0.2, np.hypot(u - 0.2, v - 0.02))); return C


def calm(k, much=0.4):
    """The head's share of its bone cut down, the rest given to the trunk: a head sunk in a cone nods a little, or the slabs come
    through its brow."""
    P, F, W = k.surfaces[k.name]; h, b = k.bones.index("head"), k.bones.index("body"); W = np.array(W, float); W[:, b] += W[:, h] * (1 - much); W[:, h] *= much; k.surfaces[k.name] = (P, F, W); G = {g.name: g for g in k.ob.vertex_groups}
    if "body" not in G: G["body"] = k.ob.vertex_groups.new(name="body")
    hi, bi = G["head"].index, G["body"].index
    for v in k.ob.data.vertices:
        w = {g.group: g.weight for g in v.groups}
        if w.get(hi, 0) > 0: G["body"].add([v.index], w.get(bi, 0) + w[hi] * (1 - much), "REPLACE"); G["head"].add([v.index], w[hi] * much, "REPLACE")


def namolcan(src, out):
    k = Kit(src, coat="shell"); slabs(k); add_mud(k); add_bubbles(k); add_legs(k); add_head(k); T = m.tree_of(k._fuse(0.0092, 2)); add_mouth(k, T); m.build(k, skin, voxel=0.0092, smooth=2, band=0.008, wband=0.03); calm(k)
    way = lambda s: unit(0.3 * s, -1, 0.02); E = [(s, m.steady(k, (0.106 * s, -0.4, 0.302), way(s), reach=0.004), way(s)) for s in (1, -1)]; half = (0.043, 0.032)
    def lay(state):
        f = eye_look(state, bead, srgb("#6A6359"), srgb(INK), line=0.2)
        for s, p, n in E:
            o = polygon([(u * s, v) for u, v in (SCOWL if s > 0 else SCOWL[::-1])]); k.decal(p, n, (half[0] * 1.28, half[1] * 1.34), lambda u, v: np.tile(srgb("#2E2723"), (len(u), 1)), eps=0.003, rings=10, segs=48, outline=o)
            k.decal(p, n, half, lambda u, v, s=s: (bead if state in ("Open", "Fierce") else f)(u * s, v), eps=0.005, rings=16, segs=48, outline=o)
    k.eye_states(lay); k.export(out)


if __name__ == "__main__":
    namolcan(*args())
