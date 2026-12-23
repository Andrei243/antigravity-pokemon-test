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
WATER, WATER2, WATER3, PALE, WHITE, FOAM, FOAM2 = "#5EB9D6", "#80D3E6", "#4297B9", "#9ADDEC", "#E4F8FB", "#ABDCEA", "#B4D3DE"
INK = "#0E2A3C"
SCALE = 0.72
eased = sibling("mephitarch").eased
ACROSS = unit(0.853, 0.522, 0)
TORRENT = dict(
    hips=((0, 0.03, 0.368), (0.076, 0.064, 0.066)), waist=[(0, 0.028, 0.38), (0, 0.016, 0.45), (0, 0.004, 0.53)], waist_r=[0.066, 0.056, 0.07],
    chest=((0, -0.002, 0.56), (0.098, 0.07, 0.076)), neck=[(0, 0.0, 0.6), (0, -0.018, 0.645), (0, -0.026, 0.69)], neck_r=[0.052, 0.044, 0.046],
    S=(0.114, 0.002, 0.578), E=(0.176, 0.024, 0.425), W=(0.196, -0.03, 0.272), arm_r=[0.043, 0.036, 0.034, 0.033, 0.026],
    hand=(0.06, -0.12, -1), hand_size=0.038,
    hip=(0.056, 0.018, 0.355), knee=(0.1, -0.05, 0.225), ankle=(0.11, 0.026, 0.062), leg_r=[0.062, 0.048, 0.039, 0.029], foot=0.043, yaw=22,
)
H, HR = np.array([0, -0.05, 0.745]), np.array([0.092, 0.09, 0.09])


def add_head(b):
    b.add("head", ell(H, HR), BLUE, "head")
    b.add("crown", tube([H + (0, 0.01, 0.02), H + (0, 0.016, 0.046)], [0.079, 0.074], seg=24), BLUE, "head")
    b.add("jowl", ell(H + (0, -0.024, -0.04), (0.08, 0.07, 0.056)), BLUE, "head")
    b.add("brow", ell(H + (0, -0.056, 0.05), (0.062, 0.033, 0.018)), BLUE, "head")
    b.add("muzzle", ell(H + (0, -0.084, -0.044), (0.048, 0.043, 0.038)), TEAL, "head")
    b.add("nose", tube([H + (0, -0.086, 0.01), H + (0, -0.108, -0.014), H + (0, -0.115, -0.024)], [0.011, 0.0135, 0.0165], seg=12), TEAL, "head")
    b.add("ear", ell((0.113, -0.014, H[2] + 0.008), (0.0155, 0.043, 0.052), rot=(0, 10, -42)), BLUE, "ear{s}", mirror=True)


def add_face(b, tree):
    at = a_.front_of(tree, H[1] + 0.01, 0.094); z = H[2]; st = dict(fuse=False)
    half = [(0.0, 0.024), (0.016, 0.04), (0.044, 0.048), (0.07, 0.036), (0.08, 0.008), (0.07, -0.02), (0.056, -0.034), (0.053, -0.058), (0.042, -0.078), (0.022, -0.088), (0.0, -0.09)]
    O = spline([(x, z + v, 0) for x, v in half], per=4)[:, :2].tolist()
    b.add("skin", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0028, 0.011, 0.016), TEAL2, "head", **st)
    line(b, at, "mouth", [(-0.045, z - 0.042), (-0.027, z - 0.057), (0.0, z - 0.061), (0.027, z - 0.057), (0.047, z - 0.04)], 0.0036, INK, "head", 0.006)
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * u, z + v) for u, v in ((0.003, -0.034), (0.009, -0.029), (0.015, -0.0325), (0.009, -0.037))], 0.0065, 0.01, 0.01), INK, "head", **st)
        line(b, at, f"lidline{s}", [(s * 0.014, z + 0.028), (s * 0.034, z + 0.0405), (s * 0.058, z + 0.037), (s * 0.072, z + 0.02)], 0.003, TEALDK, "head", 0.0055)
        n = np.array([s * 0.74, -0.67, 0.0]); side = np.array([0.67 * s, 0.74, 0]); c = np.array([s * 0.115, -0.014, z + 0.008])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.07, -n)); bone = "ear" + ("R" if s > 0 else "L")
        b.add(f"earin{s}", cutout(ear, [(0.027 * math.cos(t) + 0.004, 0.0355 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.003, 0.008, 0.014), TEAL2, bone, **st)
        b.add(f"earpit{s}", cutout(ear, [(0.013 * math.cos(t) - 0.002, 0.019 * math.sin(t) - 0.002) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.005, 0.008, 0.014), TEALDK, bone, **st)


def add_marks(b, tree):
    """The teal of the breast and belly, its edge a run of currents, and the scrolls on sides, back and thighs."""
    at = a_.front_of(tree, 0.004, 0.07, 0.12); st = dict(fuse=False)
    half = [(0.0, 0.575), (0.012, 0.592), (0.024, 0.585), (0.045, 0.608), (0.075, 0.622), (0.07, 0.6), (0.062, 0.588), (0.078, 0.575), (0.088, 0.555), (0.078, 0.532), (0.06, 0.51), (0.052, 0.48), (0.05, 0.45), (0.056, 0.42), (0.064, 0.395), (0.052, 0.36), (0.034, 0.325), (0.012, 0.31), (0.0, 0.308)]
    O = spline([(x, v, 0) for x, v in half], per=3)[:, :2].tolist()
    b.add("breast", cutout(at, O + [(-x, v) for x, v in O[-2:0:-1]], 0.0035, 0.012, 0.018), TEAL, "body", **st)
    back = caster(tree, lambda u, v: (np.array([u, 0.5, v]), np.array([0, -1.0, 0])))
    for s in (1, -1):
        for i, (P, w) in enumerate((([(0.074, 0.53), (0.09, 0.5), (0.074, 0.465), (0.082, 0.43)], 0.0085), ([(0.076, 0.385), (0.096, 0.4), (0.108, 0.425)], 0.0075))):
            line(b, at, f"side{i}{s}", [(s * x, v) for x, v in P], w, TEAL, "body", 0.004, 0.014)
        q = lambda c, r0, r1, a0, a1, m=9: [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for r, a in zip(np.linspace(r0, r1, m), np.linspace(a0, a1, m))]
        for i, (P, w) in enumerate(((q((0.036, 0.575), 0.012, 0.03, 200, -110), 0.0085), ([(0.05, 0.53), (0.026, 0.5), (0.04, 0.47), (0.022, 0.44)], 0.0085), (q((0.034, 0.4), 0.01, 0.026, 20, 300), 0.0075))):
            line(b, back, f"back{i}{s}", [(s * x, v) for x, v in P], w, TEAL, "body", 0.004, 0.014, n=22)
        n, h = np.array(PTS["knee"]) * (s, 1, 1), np.array(PTS["hip"]) * (s, 1, 1)
        leg = a_.round_limb(tree, h, n, (s * 0.8, -0.6, 0), 0.1)
        for i, (P, w) in enumerate((([(24, 0.2), (4, 0.42), (22, 0.66), (6, 0.95)], 0.0085), ([(-22, 0.3), (-36, 0.55), (-20, 0.8)], 0.007))):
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
        tress(b, f"throat{i}", (x, -0.052 + abs(x) * 0.4, 0.622), (x * -2, -0.12, -1), L, 0.045, (x * 6, -1, 0.1), "body", tones=(BLUE, BLUE, BLUE), flick=0.0, bend=0.4)


# ==== water that keeps its shape ===================================================================================================
def pour(b, name, pts, width, deep, bone, face=CAM, n=60, seg=28, ribs=9, seed=0, hollow=0.0, end=0.0, tones=(WATER3, WATER, WATER2, PALE), light=(0, 0, 1.0), foot=None, mirror=False):
    """A body of falling water: a broad flattened strand along a line, running in ribs that wander, each with its deep and its
    light, streaked with white. deep: its thickness as a share of its width at each point; hollow: how far its inner side is
    drawn in; end: how torn its last edge is."""
    rs = np.random.RandomState(seed); L = spline(pts, n=n); t = np.linspace(0, 1, n); W = np.interp(t, np.linspace(0, 1, len(width)), width); D = np.interp(t, np.linspace(0, 1, len(deep)), deep) * W
    T, A, B = frames(L, face=face); an = np.arange(seg) * 2 * math.pi / seg; ph = rs.uniform(0, 6.28, 3); V, K = [], []
    lap = np.array([1.0 + 0.0 * a for a in an])
    for i in range(n):
        w = 0.6 * np.sin(ribs * an + 1.3 * math.sin(5 * t[i] + ph[0]) + ph[1]) + 0.4 * np.sin((ribs * 2 - 3) * an - 2.2 * t[i] + ph[2])
        r = 1 + 0.045 * w * (0.4 + 0.6 * t[i]); x, y = np.cos(an) * W[i] * r, np.sin(an) * D[i] * r
        if hollow:
            y = np.where(np.sin(an) < 0, y * (1 - 2 * hollow * np.exp(-(np.cos(an) / 0.55) ** 2)), y)
        slip = end * W[i] * np.clip((t[i] - 0.72) / 0.28, 0, 1) ** 1.5 * (np.sin(3 * an + ph[0]) * 0.6 + np.sin(7 * an + ph[1]) * 0.5)
        V.append(L[i] + np.outer(x, A[i]) + np.outer(y, B[i]) + np.outer(slip, T[i])); K.append(w)
    V = np.vstack(V + [L[:1] - T[:1] * D[0] * 0.4, L[-1:] + T[-1:] * D[-1] * 0.4]); K = np.concatenate(K + [[0, 0.0]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    N = (np.outer(np.repeat(1, 1), [0, 0, 1]),)
    nrm = np.vstack([np.outer(np.cos(an), A[i]) + np.outer(np.sin(an), B[i]) for i in range(n)] + [-T[:1], T[-1:]]); up = nrm @ unit(*light)
    tt = np.concatenate([np.repeat(t, seg), [0, 1]]); C = ramp(K * 0.42 + up * 0.5, [(-0.6, tones[0]), (-0.15, tones[1]), (0.25, tones[1]), (0.55, tones[2]), (0.85, tones[3])])
    V, F = outward((V, F)); b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="skin")
    return L, W, D, A, B, T


def streaks(b, name, body, bone, rows, colour=WHITE, lift=0.004, sg=1):
    """White runs lying on a pour: (from, to along it, angle round it from its face in degrees, half width in degrees)."""
    L, W, D, A, B, T = body; n = len(L)
    for i, (t0, t1, a, w) in enumerate(rows):
        m = max(int((t1 - t0) * 26), 6); G = np.zeros((m, 3, 3)); s = np.linspace(0, 1, m); K = t0 + (t1 - t0) * s
        for q in range(m):
            f = K[q] * (n - 1); j = min(int(f), n - 2); u = f - j; at = lambda X: X[j] * (1 - u) + X[j + 1] * u
            h = w * max(math.sin(math.pi * min(s[q] * 0.93 + 0.05, 1)) ** 0.7, 0.05)
            for e, o in enumerate((-1, 0, 1)):
                an = math.radians(90 + a + o * h + 7 * math.sin(4 * K[q] + i))
                G[q, e] = at(L) + at(A) * math.cos(an) * (at(W) * 1.03 + lift) + at(B) * math.sin(an) * (at(D) * 1.03 + lift)
        from sculptkit import sheet
        b.add(f"{name}{i}", outward(sheet(lambda u_, v_, G=G: G, m, 3, 0.008)), colour, bone, fuse=False, surface="skin")


def foam(b, name, places, bone, tint=(FOAM2, FOAM), sub=3, mirror=False):
    """Heads of foam: balls overlapped, pale above and blue beneath."""
    for i, (c, r) in enumerate(places):
        V, F = ell(c, (r, r, r * 0.9), sub=sub); h = (V[:, 2] - c[2]) / r
        b.add(f"{name}{i}", (V, F), None, bone, tint=ramp(h, [(-0.7, tint[0]), (0.05, tint[1])]), fuse=False, mirror=mirror, surface="skin")


def drip(b, name, p, d, L, w, bone):
    """A torn end of water: a drop drawn out from where it leaves the stream, round and white at its foot."""
    p, d = np.array(p, float), unit(*d); P = [p, p + d * L * 0.35, p + d * L * 0.7, p + d * L * 0.88]
    V, F = tube(P, np.array([0.5, 0.62, 0.52, 0.3]) * w, seg=10, per=4); t = ((V - p) @ d) / L
    b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(-0.1, WATER2), (0.3, PALE), (0.75, WHITE)]), fuse=False, surface="skin")


def add_jets(b):
    """The crown: a ring of water with torn points round the skull, and three jets out of it that arch over and break."""
    z = H[2]; c = np.array([0, -0.034, z + 0.082]); zz = np.array([0, 0, 1.0]); m = 64
    an = np.arange(m) * 2 * math.pi / m; peak = np.array([0.034 * abs(math.sin(4.5 * a + 0.6 * math.sin(2 * a))) ** 1.7 + 0.009 * math.sin(2 * a + 1) for a in an]); hang = np.array([0.026 * (0.5 + 0.5 * math.sin(7 * a + 1)) ** 1.6 + 0.01 * math.sin(3 * a) for a in an]); V = []
    for r, h, k_ in ((0.072, -0.006, -1), (0.081, -0.002, -1), (0.083, 0.006, 0), (0.0905, 0.012, 1), (0.08, 0.01, 1), (0.06, -0.004, 0)):
        for a, p, d in zip(an, peak, hang):
            V.append(c + np.array([math.cos(a) * r, math.sin(a) * r * 0.98, h + (p if k_ > 0 else -d if k_ < 0 else 0)]))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) % 6 * m + (j + 1) % m, (i + 1) % 6 * m + j] for i in range(6) for j in range(m)]
    C = np.vstack([np.tile(srgb(q), (m, 1)) for q in (WATER2, WATER2, WATER, PALE, WATER2, WATER)])
    b.add("ring", outward((np.array(V), F)), None, "head", tint=C, fuse=False, surface="skin")
    b.add("basin", ell(c + (0, 0, 0.002), (0.074, 0.073, 0.026), sub=3), WATER2, "head", fuse=False, surface="skin")
    at = lambda s, h, o=0.0: c + ACROSS * s + zz * h + CAM * o
    for i, (P, W, seed, rows) in enumerate((([(0.0, 0.0), (-0.008, 0.075), (0.012, 0.128), (0.06, 0.152), (0.108, 0.13)], [0.03, 0.03, 0.036, 0.042, 0.03], 1, ((0.05, 0.6, 30, 13), (0.3, 0.86, -25, 15), (0.5, 0.95, 50, 12))),
                                     ([(0.03, -0.004), (0.045, 0.05), (0.085, 0.092), (0.135, 0.088), (0.165, 0.045)], [0.024, 0.025, 0.03, 0.036, 0.024], 2, ((0.1, 0.65, 25, 14), (0.4, 0.9, -28, 15))),
                                     ([(-0.03, -0.004), (-0.044, 0.05), (-0.078, 0.092), (-0.124, 0.09), (-0.154, 0.048)], [0.024, 0.025, 0.03, 0.036, 0.024], 3, ((0.1, 0.65, 25, 14), (0.4, 0.9, -28, 15))))):
        Q = [at(s, h, 0.012 * (i == 0)) for s, h in P]
        body = pour(b, f"jet{i}", Q, W, [0.85, 0.75, 0.62, 0.55, 0.5], "head", n=30, seg=18, ribs=5, seed=seed)
        streaks(b, f"jetlight{i}", body, "head", rows); streaks(b, f"jetback{i}", body, "head", [(t0, t1, 180 - a, w) for t0, t1, a, w in rows])
        e = Q[-1]; g = 1 if i != 2 else -1                                       # where it breaks: heavy drops, close together
        for q, (s, h, o, L_, w) in enumerate(((0.016, 0.022, 0.0, 0.075, 0.034), (-0.004, 0.016, 0.014, 0.088, 0.03), (-0.004, 0.018, -0.014, 0.08, 0.03), (-0.024, 0.016, 0.004, 0.058, 0.028), (0.026, 0.01, 0.006, 0.046, 0.022))):
            drip(b, f"spray{i}{q}", e + ACROSS * s * g + zz * h + CAM * o, unit(*(ACROSS * g * 0.35 - zz)), L_, w, "head")


def add_fall(b):
    """The tail: a stem from the back that parts in two, a crest that rears and curls over, and the fall."""
    zz = np.array([0, 0, 1.0]); o = np.array([0.0, 0.08, 0.385]); u = unit(0.52, 0.85, 0)                         # it runs back and out to +X
    at = lambda s, h, q=0.0: o + u * s + zz * h + ACROSS * q
    b.add("stump", tube([(0, 0.05, 0.385), at(0.03, -0.006)], [0.036, 0.03], seg=16), BLUE, "body")
    b.add("root", tube([at(0.02, -0.004), at(0.05, -0.012), at(0.1, -0.008)], [0.03, 0.033, 0.036], seg=16), BLUE, "tail", fuse=False)
    stem = pour(b, "stem", [at(0.05, -0.012), at(0.11, -0.006), at(0.17, 0.03), at(0.215, 0.075)], [0.034, 0.044, 0.06, 0.06], [0.95, 0.85, 0.7, 0.6], "tail", n=24, seg=24, ribs=6, seed=5)
    crest = pour(b, "crest", [at(0.15, 0.02), at(0.19, 0.1), at(0.195, 0.2, 0.0), at(0.215, 0.285, 0.02), at(0.255, 0.33, 0.075), at(0.285, 0.31, 0.135), at(0.295, 0.25, 0.17)], [0.045, 0.062, 0.072, 0.082, 0.088, 0.08, 0.06], [0.7, 0.55, 0.45, 0.42, 0.42, 0.4, 0.34], "tail", n=56, seg=30, ribs=8, seed=6, end=0.35)
    fall = pour(b, "fall", [at(0.13, 0.0), at(0.21, 0.075, 0.02), at(0.28, 0.085, 0.045), at(0.325, 0.02, 0.06), at(0.342, -0.1, 0.066), at(0.348, -0.23, 0.068), at(0.35, -0.352, 0.068)], [0.045, 0.072, 0.092, 0.1, 0.102, 0.108, 0.118], [0.7, 0.55, 0.55, 0.6, 0.62, 0.64, 0.66], "tail", n=64, seg=36, ribs=10, seed=7)
    for g in (0, 180):
        k_ = 1 if g == 0 else -1
        streaks(b, f"crestlight{g}", crest, "tail", [(t0, t1, g + k_ * a, w) for t0, t1, a, w in ((0.08, 0.5, 44, 4.5), (0.55, 0.95, 40, 5.5), (0.5, 0.93, -34, 5), (0.62, 0.97, 2, 6), (0.05, 0.35, -28, 4))])
        streaks(b, f"crestpale{g}", crest, "tail", [(t0, t1, g + k_ * a, w) for t0, t1, a, w in ((0.16, 0.72, 14, 7), (0.3, 0.88, -56, 8), (0.25, 0.8, 62, 6))], colour=PALE, lift=0.0025)
        streaks(b, f"falllight{g}", fall, "tail", [(t0, t1, g + k_ * a, w) for t0, t1, a, w in ((0.14, 0.44, 34, 4.5), (0.36, 0.78, 55, 3.6), (0.62, 0.97, 24, 3.6), (0.5, 0.86, -44, 4.5), (0.74, 0.98, -14, 3.4))])
        streaks(b, f"fallpale{g}", fall, "tail", [(t0, t1, g + k_ * a, w) for t0, t1, a, w in ((0.16, 0.66, 0, 7), (0.3, 0.95, -62, 7), (0.4, 0.9, 70, 5))], colour=PALE, lift=0.0025)
        streaks(b, f"falldark{g}", fall, "tail", [(t0, t1, g + k_ * a, w) for t0, t1, a, w in ((0.36, 0.97, 8, 5), (0.42, 0.95, 38, 4.5), (0.4, 0.97, -28, 5))], colour=WATER3, lift=0.003)
    e = at(0.295, 0.25, 0.17); rs = np.random.RandomState(9)
    for i, (s, h, q, L_, w) in enumerate(((0.0, 0.03, 0.0, 0.1, 0.05), (0.012, 0.04, 0.03, 0.085, 0.045), (0.012, 0.04, -0.03, 0.115, 0.046), (0.0, 0.03, 0.055, 0.07, 0.036), (0.0, 0.03, -0.055, 0.075, 0.036), (-0.02, 0.02, 0.016, 0.06, 0.036), (-0.02, 0.02, -0.02, 0.075, 0.036), (0.024, 0.05, 0.002, 0.075, 0.04))):
        drip(b, f"lip{i}", e + ACROSS * s + zz * h + CAM * q, (0.1, 0.0, -1), L_, w, "tail")


def add_foot(b):
    """The foam where the fall lands, one low mass of unlike puffs."""
    c = np.array([0.0, 0.08, 0.0]) + unit(0.52, 0.85, 0) * 0.35 + ACROSS * 0.068; f = unit(0.52, -0.85, 0)
    for i in range(13):
        a = 2 * math.pi * i / 13; r = 0.034 + 0.01 * math.sin(i * 2.3 + 0.5); b.add(f"foam{i}", ell(c + ACROSS * math.cos(a) * (0.112 + 0.01 * math.sin(3 * a)) + f * math.sin(a) * 0.08 + (0, 0, r * 0.72), (r * 1.1, r * 1.1, r * 0.78), sub=3), FOAM, "tail")
    b.add("foamcore", ell(c + (0, 0, 0.02), (0.1, 0.08, 0.022)), FOAM, "tail")
    b.paint(lit_foam([(c + ACROSS * math.cos(a) * (0.112 + 0.01 * math.sin(3 * a)) + f * math.sin(a) * 0.08, 0.034 + 0.01 * math.sin(i * 2.3 + 0.5)) for i, a in enumerate(2 * math.pi * np.arange(13) / 13)], 0.72, 0.62), WHITE)


def lit_foam(places, up, frm):
    """The white on foam: only the top of each puff, its colour below being the water's own (white in shade is rose in the game)."""
    C = np.array([p + np.array([0, 0, r * up]) for p, r in places]); R = np.array([r for _, r in places])
    def mask(Q):
        Q = Q.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = np.linalg.norm(Q[:, None] - C[None], axis=2) / R; j = d.argmin(1)
        return inside(frm - (Q[:, 2] - C[j, 2]) / R[j], 0.16)
    return mask


def add_cuffs(b, P):
    E, W = np.array(P["E"], float), np.array(P["W"], float); d = unit(*(W - E)); e = unit(*np.cross(d, (0, 1.0, 0.1))); g = np.cross(d, e); c = E * 0.08 + W * 0.92; Q = []
    for i in range(9):
        a = 2 * math.pi * i / 9; r = 0.031 + 0.008 * math.sin(i * 1.9 + 1); Q.append((c + (e * math.cos(a) + g * math.sin(a)) * (0.043 + 0.004 * math.sin(i * 3)) + d * 0.011 * math.sin(i * 2.4), r)); b.add(f"cuff{i}", ell(c + (e * math.cos(a) + g * math.sin(a)) * (0.043 + 0.004 * math.sin(i * 3)) + d * 0.011 * math.sin(i * 2.4), (r, r, r * 0.94), sub=3), FOAM, "arm{s}", mirror=True)
    b.paint(lit_foam(Q, 0.0, 0.3), WHITE, on=["cuff"])


def add_currents(b, P):
    tree = b.skin(0.0078); S, E, W = (np.array(P[q], float) for q in "SEW")
    for tag, A, B, out_, rows in (("up", S, E, (0.8, -0.6, 0.1), (([(-40, 0.12), (5, 0.14), (42, 0.28), (30, 0.46)], 0.0095), ([(-48, 0.34), (-5, 0.42), (26, 0.64)], 0.009), ([(-52, 0.6), (-14, 0.68), (14, 0.88)], 0.008))),
                                  ("fore", E, W, (0.8, -0.6, 0), (([(26, 0.1), (-6, 0.3), (18, 0.5), (0, 0.76)], 0.009), ([(-40, 0.16), (-60, 0.4), (-36, 0.64)], 0.0075)))):
        at = a_.round_limb(tree, A, B, out_, 0.1)
        for i, (Q, w) in enumerate(rows):
            b.add(f"{tag}{i}", cutout(at, current(Q, w, 0.038, np.linalg.norm(B - A)), 0.0036, 0.01, 9.0), TEAL, "arm{s}", fuse=False, mirror=True)
    for i, (t, d_) in enumerate(((0.9, (0.45, 0.6, -0.5)), (1.0, (0.4, 0.7, 0.45)))):
        tress(b, f"armfur{i}", E + (0.012, 0.014, 0.016 - 0.02 * i), d_, 0.055, 0.036, (0.5, 0.8, 0.1), "arm{s}", tones=(BLUE, BLUE, BLUE3), mirror=True, thick=0.5)
    for i, (dx, dy, dz) in enumerate(((0.016, 0.0, 0.038), (0.026, 0.02, 0.028), (0.01, 0.03, 0.034), (0.03, -0.014, 0.024))):
        tress(b, f"epaulet{i}", S + (dx, dy, dz), (0.7, dy * 6, -0.7), 0.05, 0.036, (dx, dy, 0.03), "arm{s}", tones=(BLUE, BLUE, BLUE3), mirror=True, thick=0.4, flick=0.05, bend=0.5)


EYE = [(-1.0, -0.2), (-0.72, 0.42), (-0.1, 0.72), (0.5, 0.66), (0.92, 0.3), (1.0, -0.14), (0.62, -0.7), (0.0, -0.9), (-0.62, -0.72)]
EYE = [tuple(q) for q in spline([(u, v, 0) for u, v in EYE], per=5, closed=True)[:, :2]]


def look(u, v):
    q = np.hypot((u + 0.06) / 0.62, (v + 0.02) / 0.74); c = np.tile(srgb("#F8FEFE"), (len(u), 1)); c[q < 1] = srgb("#2C86A4"); c[q < 0.62] = srgb("#0C2434")
    c[np.hypot((u + 0.26) / 0.2, (v - 0.26) / 0.22) < 1] = 1
    return c


def simitorrent(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE); P = TORRENT
    a_.add_trunk(b, P, BLUE); a_.add_legs(b, P, BLUE, TEAL); add_head(b)
    n, a = np.array(P["knee"]), np.array(P["ankle"])
    b.paint(lambda Q: inside(-a_.ragged(Q, n, a, 0.95, 7, 0.012), 0.004) * (Q[:, 2] < 0.1), TEAL, on=["shin", "heel", "sole"])
    tree = b.skin(0.0085)
    add_face(b, tree); add_marks(b, tree); add_hair(b); add_jets(b); add_fall(b)
    for i, (p, d) in enumerate(((n + (0.01, 0.02, 0.01), (0.25, 0.45, -0.9)), (n + (0.018, 0.006, 0.0), (0.35, 0.1, -0.9)))):
        tress(b, f"legfur{i}", p, d, 0.05, 0.04, (0.7, 0.6, 0.2), "leg{s}", tones=(BLUE, BLUE, BLUE), mirror=True, thick=0.5)
    big = a_.enlarge(b, (0, -0.02, 0.66), 1.1)
    eased(b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.022), "tail", "body", 0.55)            # the fall is long: it follows the tail's bone by half
    E = a_.eyes_at(b, 0.0485, big((0, 0, H[2] + 0.006))[2], 21)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0335 * SCALE, 0.0295 * SCALE), EYE, look, TEAL2, INK, rimwide=1.22, line=0.24, lift=0.0032, rings=26, segs=80))
    a_.add_arms(b, P, BLUE, TEAL, curl=0.3)
    S, E_, W = (np.array(P[q], float) for q in "SEW")
    b.paint(lambda Q: inside(-a_.ragged(Q, E_, W, 1.2, 6, 0.014), 0.004), TEAL, on=["arm", "palm"])
    b.paint(lambda Q: inside(a_.ragged(Q, E_, W, 1.2, 6, 0.014), 0.004), BLUE, on=["palm"])
    add_currents(b, P); add_cuffs(b, P)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.022, name="arms")
    add_foot(b); eased(b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.022, name="foam"), "tail", "body", 0.55)
    k.export(out)


if __name__ == "__main__":
    simitorrent(*args())
