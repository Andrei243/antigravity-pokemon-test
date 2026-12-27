# Simitorrent (No. 2516 of our own, grown from Simipour) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/simitorrent.py -- <the export's Simitorrent.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2516-Simitorrent.jpg) and its three views, on the apes' frame
# (simisylvan.py) drawn long and slim: Simipour's locks gone up into a crown of three jets out of a ring of water, a teal
# face, breast and belly in deep blue fur with teal currents over its arms, sides and thighs, a cuff of foam at each
# wrist, long teal hands and feet; the tail a waterfall, which leaps from the back on its +X side, curls over in one
# crest behind the shoulder and pours in a broad fall to the ground.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, tri, spline, frames, outward, sibling, args

a_ = sibling("simisylvan")
Bird, ramp, cutout, caster, tress, line, lay_eyes, CAM = a_.Bird, a_.ramp, a_.cutout, a_.caster, a_.tress, a_.line, a_.lay_eyes, a_.CAM

BLUE, BLUE2, BLUE3, TEAL, TEAL2, TEALDK = "#157AA9", "#105F86", "#2491C0", "#54CDB8", "#6EDCCB", "#2FA39A"
WHITE, FOAM, FOAM2 = "#E4F8FB", "#ABDCEA", "#B4D3DE"
HAND = "#44B7A8"                                                               # hands and feet: not the breast's teal (they part in the shiny)
INK = "#0E2A3C"
SCALE = 0.72
eased = sibling("mephitarch").eased
ACROSS = unit(0.853, 0.522, 0)
TORRENT = dict(
    hips=((0, 0.03, 0.418), (0.072, 0.061, 0.066)), waist=[(0, 0.028, 0.43), (0, 0.016, 0.505), (0, 0.004, 0.585)], waist_r=[0.062, 0.053, 0.066],
    chest=((0, -0.002, 0.618), (0.093, 0.067, 0.078)), neck=[(0, 0.0, 0.655), (0, -0.018, 0.695), (0, -0.026, 0.735)], neck_r=[0.05, 0.042, 0.042],
    S=(0.106, 0.002, 0.642), E=(0.17, 0.028, 0.474), W=(0.196, -0.036, 0.275), arm_r=[0.04, 0.034, 0.032, 0.031, 0.025],
    hand=(0.05, -0.14, -1), hand_size=0.046,
    hip=(0.054, 0.018, 0.405), knee=(0.1, -0.055, 0.25), ankle=(0.112, 0.028, 0.062), leg_r=[0.06, 0.046, 0.036, 0.027], foot=0.044, yaw=22,
)
H, HR = np.array([0, -0.05, 0.778]), np.array([0.092, 0.09, 0.09])
BIG = 0.88                                                                     # a small head on a long body, as it is drawn


def up(z):
    """A height on the trunk as it was first drawn, brought to its place on this longer one."""
    return np.interp(z, [0.0, 0.3, 0.368, 0.45, 0.56, 0.625, 0.66], [0.0, 0.345, 0.418, 0.505, 0.618, 0.682, 0.717])


def add_head(b):
    b.add("head", ell(H, HR), BLUE, "head")
    b.add("crown", tube([H + (0, 0.01, 0.02), H + (0, 0.016, 0.046)], [0.079, 0.074], seg=24), BLUE, "head")
    b.add("jowl", ell(H + (0, -0.024, -0.04), (0.08, 0.07, 0.056)), BLUE, "head")
    b.add("brow", ell(H + (0, -0.056, 0.05), (0.062, 0.033, 0.018)), BLUE, "head")
    b.add("muzzle", ell(H + (0, -0.084, -0.044), (0.048, 0.043, 0.038)), TEAL2, "head")
    b.add("nose", tube([H + (0, -0.086, 0.01), H + (0, -0.108, -0.014), H + (0, -0.115, -0.024)], [0.011, 0.0135, 0.0165], seg=12), TEAL2, "head")
    b.add("ear", ell((0.113, -0.014, H[2] + 0.008), (0.0155, 0.043, 0.052), rot=(0, 10, -42)), BLUE, "ear{s}", mirror=True)


def add_face(b, tree):
    at = a_.front_of(tree, H[1] + 0.01, 0.094); z = H[2]; st = dict(fuse=False)
    half = [(0.0, 0.024), (0.016, 0.04), (0.044, 0.048), (0.07, 0.036), (0.08, 0.008), (0.07, -0.02), (0.056, -0.034), (0.053, -0.058), (0.042, -0.078), (0.022, -0.088), (0.0, -0.09)]
    O = spline([(x, z + v, 0) for x, v in half], per=4)[:, :2].tolist()
    b.add("skin", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0028, 0.011, 0.016), TEAL2, "head", **st)
    line(b, at, "mouth", [(-0.045, z - 0.042), (-0.027, z - 0.057), (0.0, z - 0.061), (0.027, z - 0.057), (0.047, z - 0.04)], 0.0036, INK, "head", 0.006)
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * u, z + v) for u, v in ((0.003, -0.034), (0.009, -0.029), (0.015, -0.0325), (0.009, -0.037))], 0.0065, 0.01, 0.01), INK, "head", **st)
        line(b, at, f"lidline{s}", [(s * 0.013, z + 0.034), (s * 0.034, z + 0.0465), (s * 0.058, z + 0.042), (s * 0.074, z + 0.025)], 0.003, TEALDK, "head", 0.0055)
        n = np.array([s * 0.74, -0.67, 0.0]); side = np.array([0.67 * s, 0.74, 0]); c = np.array([s * 0.115, -0.014, z + 0.008])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.07, -n)); bone = "ear" + ("R" if s > 0 else "L")
        b.add(f"earin{s}", cutout(ear, [(0.027 * math.cos(t) + 0.004, 0.0355 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.003, 0.008, 0.014), TEAL2, bone, **st)
        b.add(f"earpit{s}", cutout(ear, [(0.013 * math.cos(t) - 0.002, 0.019 * math.sin(t) - 0.002) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.005, 0.008, 0.014), TEALDK, bone, **st)


def add_marks(b, tree):
    """The green of the breast and belly, its edge a run of currents, and a few bold scrolls on sides, back and thighs."""
    at = a_.front_of(tree, 0.004, 0.07, 0.12); st = dict(fuse=False)
    half = [(0.0, 0.575), (0.012, 0.592), (0.024, 0.585), (0.045, 0.608), (0.075, 0.622), (0.07, 0.6), (0.062, 0.588), (0.078, 0.575), (0.086, 0.555), (0.078, 0.532), (0.06, 0.51), (0.052, 0.48), (0.05, 0.45), (0.054, 0.42), (0.06, 0.395), (0.05, 0.36), (0.034, 0.325), (0.012, 0.31), (0.0, 0.308)]
    O = spline([(x, up(v), 0) for x, v in half], per=3)[:, :2].tolist()
    b.add("breast", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0035, 0.012, 0.018), TEAL, "body", **st)
    back = caster(tree, lambda u, v: (np.array([u + 1.3e-4, 0.35, v + 1.7e-4]), unit(1e-4, -1.0, 2e-4)))
    for s in (1, -1):
        line(b, at, f"side{s}", [(s * x, v) for x, v in [(0.074, 0.592), (0.09, 0.56), (0.074, 0.52), (0.084, 0.475)]], 0.011, TEAL, "body", 0.004, 0.014)
        q = lambda c, r0, r1, a0, a1, m=9: [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for r, a in zip(np.linspace(r0, r1, m), np.linspace(a0, a1, m))]
        for i, (P, w) in enumerate(((q((0.038, 0.632), 0.011, 0.034, 215, -100, 12), 0.0115), ([(0.046, 0.572), (0.024, 0.548), (0.038, 0.515), (0.016, 0.482)], 0.0115))):
            line(b, back, f"back{i}{s}", [(s * x, v) for x, v in P], w, TEAL, "body", 0.004, 0.014, n=22)
        n, h = np.array(PTS["knee"]) * (s, 1, 1), np.array(PTS["hip"]) * (s, 1, 1)
        leg = a_.round_limb(tree, h, n, (s * 0.8, -0.6, 0), 0.1)
        for i, (P, w) in enumerate((([(30, 0.12), (0, 0.36), (26, 0.62), (2, 0.92)], 0.012), ([(-34, 0.3), (-56, 0.55), (-30, 0.84)], 0.0095))):
            b.add(f"leg{i}{s}", cutout(leg, current(P, w, 0.055, np.linalg.norm(n - h)), 0.004, 0.011, 9.0), TEAL, "leg" + ("R" if s > 0 else "L"), **st)


PTS = TORRENT


def current(P, w, r, long):
    """The outline of a line drawn round a limb (degrees, share of its length), w wide on a limb r thick and long."""
    k_ = np.array([math.radians(1) * r, long]); L = spline([(u * k_[0], v * k_[1], 0) for u, v in P], n=18)[:, :2]
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); g = (w * (0.2 + 0.8 * np.sin(np.linspace(0, math.pi, 18)) ** 0.6))[:, None]
    return [tuple(q / k_) for q in list(L + N * g) + list((L - N * g)[::-1])]


def add_hair(b):
    n = 0
    for s in (1, -1):
        for a, z, L, d in ((66, -0.006, 0.055, (0.75, 0.3, -0.5)), (62, -0.03, 0.066, (0.8, 0.1, -0.65)), (55, -0.052, 0.068, (0.6, 0.0, -0.85)), (44, -0.07, 0.056, (0.35, -0.02, -1)), (92, -0.045, 0.066, (0.4, 0.5, -0.85)), (115, -0.05, 0.066, (0.3, 0.6, -0.85))):
            q = math.radians(a); p = H + np.array([s * 0.079 * math.sin(q), 0.008 - 0.083 * math.cos(q), z]); up = np.array([s * math.sin(q), -math.cos(q), 0.1])
            tress(b, f"cheek{n}", p - up * 0.016, np.array(d) * (s, 1, 1) + up * 0.12, L + 0.012, 0.038, up, "head", tones=(BLUE, BLUE, BLUE3), bend=0.4, flick=0.03, thick=0.62); n += 1
    for i, (x, L) in enumerate(((0.0, 0.075), (0.028, 0.06), (-0.028, 0.06))):                          # the point of blue at the throat
        tress(b, f"throat{i}", (x, -0.05 + abs(x) * 0.4, 0.682), (x * -2, -0.12, -1), L, 0.045, (x * 6, -1, 0.1), "body", tones=(BLUE, BLUE, BLUE), flick=0.0, bend=0.4)


# ==== water that keeps its shape ===================================================================================================
DEEP, SEA, MID, LIGHT = "#3F9AC0", "#62BEDA", "#92DAEA", "#CFF1F8"


def lobes(x, L, deep=0.3):
    """A torn hem: how far down each place across it (-1 to 1) the water hangs, a round lobe to each of L (its long, its share)."""
    L = np.array(L, float); E = np.concatenate([[0], np.cumsum(L[:, 1])]) / L[:, 1].sum() * 2 - 1; i = np.clip(np.searchsorted(E, x, side="right") - 1, 0, len(L) - 1)
    q = (x - E[i]) / (E[i + 1] - E[i]) * 2 - 1
    return L[i, 0] - deep * (1 - np.sqrt(np.clip(1 - np.abs(q) ** 2.6, 0, 1)))


def surge(b, name, pts, half, deep, bone, hem=None, tear=0.3, face=CAM, n=44, seg=48, waves=3, seed=0, cup=0.0, start=0.0, swell=0.0, rim=0.03, tones=(DEEP, SEA, MID, LIGHT), light=(0.25, -0.2, 1.0), crest=1.0):
    """A body of running water along a line: broad and flattened (half its half width at each point, deep its thickness as a
    share of that), swelling in a few long waves, dark in their troughs. hem: the lobes it is torn into at its end, which thins
    away to nothing there and is white; without one it ends whole. cup: how far its sides are bent back; start: where along
    the line it begins; swell: how much thicker it is than told (a sheet that runs over another)."""
    rs = np.random.RandomState(seed); m = 200; L = spline(pts, n=m); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); long = c[-1]; g = np.linspace(0, long, m)
    L = np.stack([np.interp(g, c, L[:, i]) for i in range(3)], -1); t = np.linspace(0, 1, m); soft = lambda Q: np.convolve(np.pad(np.interp(t, np.linspace(0, 1, len(Q)), Q), 12, mode="edge"), np.ones(25) / 25, "valid")
    W = soft(half); D = soft(deep) * W; T, A, B = frames(L, face=face); ph = rs.uniform(0, 6.28, 4)
    an = (np.arange(seg) + 0.5) * 2 * math.pi / seg; x = np.cos(an); y = np.sin(an); E = np.full(seg, 1.0) if hem is None else lobes(x, hem, tear)
    v = np.linspace(0, 1, n); V, C, K = [], [], []
    at = lambda Q, f: Q[np.clip(f.astype(int), 0, m - 2)] * (1 - (f - np.clip(f.astype(int), 0, m - 2)))[:, None] + Q[np.clip(f.astype(int), 0, m - 2) + 1] * (f - np.clip(f.astype(int), 0, m - 2))[:, None]
    for s in v:
        q = start + (E - start) * s; f = np.clip(q, 0, 1) * (m - 1); w = np.interp(f, np.arange(m), W); d = np.interp(f, np.arange(m), D)
        wave = np.sin(waves * math.pi * x + 1.1 * np.sin(5.0 * q + ph[0]) + ph[1] + (y < 0) * 1.7)
        thin = 1.0 if hem is None else np.sqrt(np.clip(1 - np.clip((s - 0.72) / 0.28, 0, 1) ** 2, 0.004, 1)); thin = thin * (math.sqrt(min(s / 0.06, 1)) if start > 0 else 1)
        r = 1 + 0.06 * wave * min(1, s * 4); h = np.sign(y) * (np.abs(y) ** 0.85 * d * r * (1 if start > 0 else thin) + swell * np.maximum(thin, 0.35)) - cup * w * x * x * np.interp(q, [0.2, 0.6], [0, 1]); o = x * (w + swell)
        P = at(L, f) + at(A, f) * o[:, None] + at(B, f) * h[:, None] + at(T, f) * (np.maximum(q - 1, 0) * long)[:, None]
        V.append(P); nrm = at(A, f) * x[:, None] + at(B, f) * y[:, None]; K.append((wave * 0.36 + (nrm @ unit(*light)) * 0.55 * crest)); C.append((E - q) * long)
    V, K, C = np.vstack(V), np.concatenate(K), np.concatenate(C); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    if start > 0:                                                           # a sheet laid over another closes on it
        for i in (0, n - 1):
            F += [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg - 1 - (j + 1) % seg, i * seg + seg - 1 - j][:: 1 if i else -1] for j in range(seg // 2 - 1)]
    else:
        V = np.vstack([V, L[:1] - T[:1] * D[0] * 0.5]); K, C = np.append(K, 0), np.append(C, 1.0); F += [[n * seg, (j + 1) % seg, j] for j in range(seg)]
        F += [[(n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg, (n - 1) * seg + seg - 1 - (j + 1) % seg, (n - 1) * seg + seg - 1 - j] for j in range(seg // 2 - 1)]
    tint = ramp(K, [(-0.62, tones[0]), (-0.2, tones[1]), (0.3, tones[1]), (0.62, tones[2])])
    if hem is not None:
        k_ = np.clip((rim - C) / (rim * 0.35), 0, 1)[:, None]; tint = tint * (1 - k_) + ramp(K, [(-0.5, tones[2]), (0.1, tones[3]), (0.5, WHITE)]) * k_
    b.add(name, outward((V, F)), None, bone, tint=tint, fuse=False, surface="skin")
    return dict(L=L, W=W + swell, D=D + swell, A=A, B=B, T=T)


def gleam(b, name, body, bone, rows, colour=LIGHT, lift=0.004):
    """Bold runs of light lying on a body of water: (from, to along it, angle round it from its face, half width in degrees)."""
    m0 = len(body["L"]); L, W, D, A, B = (body[q] for q in ("L", "W", "D", "A", "B"))
    for i, (t0, t1, a, w) in enumerate(rows):
        m = 22; s = np.linspace(0, 1, m); K = t0 + (t1 - t0) * s; h = w * np.maximum(np.sin(math.pi * s ** 0.8) ** 0.75, 0.04); V = []
        for q in range(m):
            f = K[q] * (m0 - 1); j = min(int(f), m0 - 2); u = f - j; at = lambda X: X[j] * (1 - u) + X[j + 1] * u
            for o, k_ in ((-1, 0), (-0.45, 1), (0.45, 1), (1, 0), (0, -1.6)):
                an = math.radians(90 + a + o * h[q] + 6 * math.sin(4 * K[q] + i)); c, sn = math.cos(an), math.sin(an)
                V.append(at(L) + at(A) * c * (at(W) * 1.04 + lift * k_) + at(B) * np.sign(sn) * abs(sn) ** 0.85 * (at(D) * 1.06 + lift * k_))
        F = [[r * 5 + j, r * 5 + (j + 1) % 5, r * 5 + 5 + (j + 1) % 5, r * 5 + 5 + j] for r in range(m - 1) for j in range(5)] + [[4, 3, 2, 1, 0], [m * 5 - 5 + j for j in range(5)]]
        b.add(f"{name}{i}", outward((np.array(V), F)), colour, bone, fuse=False, surface="skin")


def add_jets(b):
    """The crown: a ring of water with torn points round the skull, and three jets out of it that arch over and break."""
    z = H[2]; c = np.array([0, -0.034, z + 0.082]); zz = np.array([0, 0, 1.0]); m = 64
    an = np.arange(m) * 2 * math.pi / m; peak = np.array([0.034 * abs(math.sin(4.5 * a + 0.6 * math.sin(2 * a))) ** 1.7 + 0.009 * math.sin(2 * a + 1) for a in an]); hang = np.array([0.026 * (0.5 + 0.5 * math.sin(7 * a + 1)) ** 1.6 + 0.01 * math.sin(3 * a) for a in an]); V = []
    for r, h, k_ in ((0.072, -0.006, -1), (0.081, -0.002, -1), (0.083, 0.006, 0), (0.0905, 0.012, 1), (0.08, 0.01, 1), (0.06, -0.004, 0)):
        for a, p, d in zip(an, peak, hang):
            V.append(c + np.array([math.cos(a) * r, math.sin(a) * r * 0.98, h + (p if k_ > 0 else -d if k_ < 0 else 0)]))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) % 6 * m + (j + 1) % m, (i + 1) % 6 * m + j] for i in range(6) for j in range(m)]
    C = np.vstack([np.tile(srgb(q), (m, 1)) for q in (MID, MID, SEA, LIGHT, MID, SEA)])
    b.add("ring", outward((np.array(V), F)), None, "head", tint=C, fuse=False, surface="skin")
    b.add("basin", ell(c + (0, 0, 0.002), (0.074, 0.073, 0.026), sub=3), SEA, "head", fuse=False, surface="skin")
    at = lambda s, h, o=0.0: c + ACROSS * s + zz * h + CAM * o
    for i, (P, W, hem, rows) in enumerate((([(0.002, -0.01), (-0.004, 0.09), (0.014, 0.165), (0.06, 0.212), (0.112, 0.21), (0.142, 0.17)], [0.024, 0.025, 0.031, 0.043, 0.05, 0.046], [(0.98, 1.0), (1.06, 1.2), (0.97, 1.0), (1.02, 0.9)], ((0.12, 0.72, 38, 15), (0.4, 0.86, -30, 12))),
                                           ([(0.03, -0.012), (0.042, 0.06), (0.074, 0.112), (0.122, 0.122), (0.162, 0.09), (0.176, 0.05)], [0.018, 0.02, 0.026, 0.035, 0.038, 0.034], [(1.03, 1.0), (0.96, 1.0), (1.05, 1.1)], ((0.2, 0.78, 30, 16),)),
                                           ([(-0.03, -0.012), (-0.046, 0.066), (-0.076, 0.124), (-0.118, 0.13), (-0.15, 0.098), (-0.16, 0.062)], [0.018, 0.02, 0.026, 0.034, 0.036, 0.032], [(1.05, 1.1), (0.96, 1.0), (1.03, 1.0)], ((0.2, 0.78, 30, 16),)))):
        body = surge(b, f"jet{i}", [at(s, h, 0.012 * (i == 0)) for s, h in P], W, [0.85, 0.75, 0.62, 0.55, 0.5, 0.42], "head", hem=hem, tear=0.09, n=24, seg=30, waves=2, seed=i + 1, rim=0.034)
        gleam(b, f"jetlight{i}", body, "head", rows); gleam(b, f"jetback{i}", body, "head", [(t0, t1, 180 - a, w) for t0, t1, a, w in rows])


def add_fall(b):
    """The tail: a stem from the back that parts in two, a wave that rears and curls over to a torn lip, and the fall: a
    curtain that widens to the ground, two sheets of it torn off short over the first."""
    zz = np.array([0, 0, 1.0]); o = np.array([0.0, 0.08, 0.448]); u = unit(0.52, 0.85, 0)                         # it runs back and out to +X
    at = lambda s, h, q=0.0: o + u * s + zz * h + ACROSS * q
    b.add("stump", tube([(0, 0.045, 0.448), at(0.03, -0.012)], [0.034, 0.026], seg=16), BLUE, "body")
    b.add("root", tube([at(0.02, -0.01), at(0.05, -0.024), at(0.09, -0.028)], [0.027, 0.027, 0.029], seg=16), BLUE, "tail", fuse=False)
    crest = surge(b, "crest", [at(0.06, -0.026), at(0.12, -0.02), at(0.162, 0.03), at(0.176, 0.13), at(0.186, 0.24), at(0.222, 0.335), at(0.285, 0.362, 0.02), at(0.335, 0.32, 0.045), at(0.35, 0.262, 0.06)],
                  [0.026, 0.034, 0.05, 0.062, 0.072, 0.084, 0.092, 0.088, 0.082], [0.95, 0.85, 0.75, 0.66, 0.6, 0.55, 0.52, 0.5, 0.45], "tail", hem=[(1.06, 0.8), (0.97, 0.9), (1.05, 1.1), (0.95, 1.0), (1.01, 0.8)], tear=0.055, n=54, seed=6, cup=0.18, rim=0.034)
    line_ = [at(0.06, -0.026), at(0.13, -0.022), at(0.2, 0.028), at(0.268, 0.062, 0.01), at(0.325, 0.036, 0.03), at(0.352, -0.05, 0.046), at(0.362, -0.18, 0.052), at(0.366, -0.32, 0.054), at(0.366, -0.43, 0.054)]
    W, D = [0.026, 0.038, 0.056, 0.068, 0.078, 0.09, 0.095, 0.102, 0.116], [0.95, 0.85, 0.7, 0.66, 0.66, 0.66, 0.66, 0.68, 0.7]
    fall = surge(b, "fall", line_, W, D, "tail", n=48, seg=52, waves=4, seed=7)
    over = surge(b, "sheet", line_, W, D, "tail", hem=[(0.6, 0.9), (0.86, 1.0), (0.72, 1.1), (0.56, 1.0)], tear=0.12, start=0.16, swell=0.013, rim=0.036, n=40, seg=56, waves=3, seed=8)
    top = surge(b, "lap", line_, W, D, "tail", hem=[(0.5, 1.0), (0.42, 0.8), (0.5, 0.9), (0.38, 1.0)], tear=0.07, start=0.1, swell=0.024, rim=0.03, n=26, seg=48, waves=2, seed=9)
    for g in (0, 180):
        k_ = 1 if g == 0 else -1; turn = lambda rows: [(t0, t1, g + k_ * a, w) for t0, t1, a, w in rows]
        gleam(b, f"crestlight{g}", crest, "tail", turn(((0.24, 0.66, 44, 8), (0.52, 0.9, -4, 10))))
        gleam(b, f"overlight{g}", over, "tail", turn(((0.42, 0.62, 30, 6),)))


def add_foot(b):
    """The foam where the fall lands: one low mass of unlike puffs, thrown up higher at its two ends."""
    c = np.array([0.0, 0.08, 0.0]) + unit(0.52, 0.85, 0) * 0.366 + ACROSS * 0.054; f = unit(0.52, -0.85, 0); Q = []
    for i, (a, r, h) in enumerate(((0, 0.04, 0.05), (24, 0.034, 0.018), (52, 0.044, 0.024), (84, 0.032, 0.016), (110, 0.046, 0.026), (142, 0.034, 0.018), (168, 0.036, 0.022), (188, 0.032, 0.062), (206, 0.04, 0.022), (238, 0.034, 0.02), (268, 0.045, 0.026), (300, 0.033, 0.018), (330, 0.042, 0.026), (352, 0.026, 0.092))):
        q = math.radians(a); p = c + ACROSS * math.cos(q) * 0.13 + f * math.sin(q) * 0.1 + (0, 0, max(h, r * 0.88)); Q.append((p, r)); b.add(f"foam{i}", ell(p, (r * 1.12, r * 1.12, r * 0.86), sub=3), FOAM, "tail")
    b.add("foamcore", ell(c + (0, 0, 0.02), (0.12, 0.1, 0.022)), FOAM, "tail")
    b.paint(lit_foam(Q, 0.1, 0.22), WHITE, on=["foam"])


def lit_foam(places, up, frm):
    """The white on foam: only the top of each puff, its colour below being the water's own (white in shade is rose in the game)."""
    C = np.array([p + np.array([0, 0, r * up]) for p, r in places]); R = np.array([r for _, r in places])
    def mask(Q):
        Q = Q.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = np.linalg.norm(Q[:, None] - C[None], axis=2) / R; j = d.argmin(1)
        return inside(frm - (Q[:, 2] - C[j, 2]) / R[j], 0.16)
    return mask


def add_cuffs(b, P):
    E, W = np.array(P["E"], float), np.array(P["W"], float); d = unit(*(W - E)); e = unit(*np.cross(d, (0, 1.0, 0.1))); g = np.cross(d, e); c = E * 0.27 + W * 0.73; Q = []
    for i in range(9):
        a = 2 * math.pi * i / 9; r = 0.031 + 0.008 * math.sin(i * 1.9 + 1); Q.append((c + (e * math.cos(a) + g * math.sin(a)) * (0.043 + 0.004 * math.sin(i * 3)) + d * 0.011 * math.sin(i * 2.4), r)); b.add(f"cuff{i}", ell(c + (e * math.cos(a) + g * math.sin(a)) * (0.043 + 0.004 * math.sin(i * 3)) + d * 0.011 * math.sin(i * 2.4), (r, r, r * 0.94), sub=3), FOAM, "arm{s}", mirror=True)
    b.paint(lit_foam(Q, 0.0, 0.3), WHITE, on=["cuff"])


def add_currents(b, P):
    tree = b.skin(0.0078); S, E, W = (np.array(P[q], float) for q in "SEW")
    for tag, A, B, out_, rows in (("up", S, E, (0.8, -0.6, 0.1), (([(-46, 0.1), (4, 0.14), (44, 0.3), (24, 0.52)], 0.013), ([(-54, 0.46), (-8, 0.54), (22, 0.82)], 0.012))),
                                  ("fore", E, W, (0.8, -0.6, 0), (([(30, 0.04), (-8, 0.2), (18, 0.38), (0, 0.58)], 0.0125),))):
        at = a_.round_limb(tree, A, B, out_, 0.1)
        for i, (Q, w) in enumerate(rows):
            b.add(f"{tag}{i}", cutout(at, current(Q, w, 0.038, np.linalg.norm(B - A)), 0.0036, 0.01, 9.0), TEAL, "arm{s}", fuse=False, mirror=True)
    for i, (t, d_) in enumerate(((0.9, (0.45, 0.6, -0.5)), (1.0, (0.4, 0.7, 0.45)))):
        tress(b, f"armfur{i}", E + (0.012, 0.014, 0.016 - 0.02 * i), d_, 0.055, 0.036, (0.5, 0.8, 0.1), "arm{s}", tones=(BLUE, BLUE, BLUE3), mirror=True, thick=0.5)
    for i, (dx, dy, dz) in enumerate(((0.016, 0.0, 0.038), (0.026, 0.02, 0.028), (0.01, 0.03, 0.034), (0.03, -0.014, 0.024))):
        tress(b, f"epaulet{i}", S + (dx, dy, dz), (0.7, dy * 6, -0.7), 0.05, 0.036, (dx, dy, 0.03), "arm{s}", tones=(BLUE, BLUE, BLUE3), mirror=True, thick=0.4, flick=0.05, bend=0.5)


EYE = [(-1.0, -0.24), (-0.76, 0.3), (-0.16, 0.56), (0.48, 0.52), (0.93, 0.22), (1.0, -0.14), (0.62, -0.68), (0.0, -0.86), (-0.62, -0.7)]
EYE = [tuple(q) for q in spline([(u, v, 0) for u, v in EYE], per=5, closed=True)[:, :2]]


def look(u, v):
    q = np.hypot((u + 0.08) / 0.7, (v + 0.02) / 0.9); c = np.tile(srgb("#EAF6F6"), (len(u), 1)); c[q < 1] = srgb("#2C86A4"); c[q < 0.66] = srgb("#0C2434")
    c[np.hypot((u + 0.3) / 0.19, (v - 0.22) / 0.2) < 1] = 1
    return c


def simitorrent(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE); P = TORRENT
    a_.add_trunk(b, P, BLUE); a_.add_legs(b, P, BLUE, HAND); add_head(b)
    n, a = np.array(P["knee"]), np.array(P["ankle"])
    b.paint(lambda Q: inside(-a_.ragged(Q, n, a, 0.95, 7, 0.012), 0.004) * (Q[:, 2] < 0.1), HAND, on=["shin", "heel", "sole"])
    tree = b.skin(0.0085)
    add_face(b, tree); add_marks(b, tree); add_hair(b); add_jets(b); add_fall(b)
    for i, (p, d) in enumerate(((n + (0.01, 0.02, 0.01), (0.25, 0.45, -0.9)), (n + (0.018, 0.006, 0.0), (0.35, 0.1, -0.9)))):
        tress(b, f"legfur{i}", p, d, 0.05, 0.04, (0.7, 0.6, 0.2), "leg{s}", tones=(BLUE, BLUE, BLUE), mirror=True, thick=0.5)
    big = a_.enlarge(b, H, BIG)
    eased(b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.022), "tail", "body", 0.55)            # the fall is long: it follows the tail's bone by half
    E = a_.eyes_at(b, 0.043 * BIG, big((0, 0, H[2] + 0.006))[2], 21)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0285 * SCALE, 0.0265 * SCALE), EYE, look, TEAL2, INK, rimwide=1.22, line=0.24, lift=0.0032, rings=26, segs=80))
    a_.add_arms(b, P, BLUE, HAND, curl=0.3)
    S, E_, W = (np.array(P[q], float) for q in "SEW")
    b.paint(lambda Q: inside(-a_.ragged(Q, E_, W, 1.2, 6, 0.014), 0.004), HAND, on=["arm", "palm"])
    b.paint(lambda Q: inside(a_.ragged(Q, E_, W, 1.2, 6, 0.014), 0.004), BLUE, on=["palm"])
    add_currents(b, P); add_cuffs(b, P)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.022, name="arms")
    add_foot(b); eased(b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.022, name="foam"), "tail", "body", 0.55)
    k.export(out)


if __name__ == "__main__":
    simitorrent(*args())
