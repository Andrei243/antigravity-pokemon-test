# Krakannon (No. 2224 of our own, grown from Octillery) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/krakannon.py -- <the export's Krakannon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2224-Krakannon.jpg) and its three views: Octillery grown dark and
# heavy, its tube of a mouth now a ship's gun: a long red barrel in three iron bands, alight in its bore, a wisp of smoke
# at its rim. The head runs long to the back, crusted maroon over a red face, with a pink frill standing round it behind;
# narrow glowing eyes under a lumpy brow; eight thick arms with plates of cooled crust on them, whose undersides glow
# orange with two rows of suckers where the arms rear up.
# The skeleton: body (0, 0, 0.374); tentacle0..7 in a ring of 0.09 at z 0.22 (0 front right, going round by the right).
# krakannon(src, out, frill=1.0): the frill's size, for the female, whose fringe is shorter.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, sheet, srgb, inside, smoothstep, unit, spline, frames, on_ell, outward, sibling, args

Bird = sibling("glacirune").Bird                            # a kit whose loose pieces may carry a colour a point
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

RED, FACE, MAROON, DARK, ARM = "#AE3A30", "#C44C35", "#8E2A33", "#67191F", "#8A2830"
FRILL, FRILL2, BARREL, IRON, IRON2, COPPER = "#D4675A", "#B84E44", "#9E3037", "#5A5B60", "#44454A", "#A85C40"
GLOW, SUCKER, HOT = "#F27430", "#FFB066", "#FFB040"
INK, IRIS, PALE, SMOKE = "#2A0A0C", "#FFD836", "#FFF6A8", "#B5A5A2"

H, HR = np.array([0, 0.115, 0.645]), np.array([0.168, 0.235, 0.165])         # the long head
AIM = unit(0, -0.97, 0.22)
M0 = np.array([0, -0.165, 0.552])                                             # where the barrel leaves the face


def cap_line(P):
    """How far a point of the head stands over the ragged edge of its crust."""
    y = P[:, 1]
    return P[:, 2] - (0.632 + 0.1 * smoothstep(0.0, -0.12, y) - 0.24 * smoothstep(0.17, 0.27, y) + 0.016 * np.sin(38 * y + 2) + 0.01 * np.sin(83 * y + 7 * np.sign(P[:, 0])))


def add_head(k):
    k.add("skirt", ell((0, 0.01, 0.25), (0.165, 0.165, 0.115)), RED, "body")
    k.add("neck", tube([(0, 0.02, 0.27), (0, 0.0, 0.42), (0, -0.045, 0.55)], [0.155, 0.128, 0.122], seg=22), RED, "body")
    k.add("head", ell(H, HR), RED, "body")
    k.add("brain", ell(H + (0, -0.08, 0.035), (0.15, 0.17, 0.135)), RED, "body")
    k.add("facefront", ell((0, -0.085, 0.565), (0.115, 0.085, 0.09)), RED, "body")
    k.add("muzzle", tube([(0, -0.07, 0.542), M0 - AIM * 0.03, M0 + AIM * 0.012], [0.108, 0.086, 0.078], seg=20), RED, "body")
    rs = np.random.RandomState(4)
    # the crust's lumps, and its brow: a heavy fold low at the nose
    for i, (a, e, r) in enumerate(((20, 62, 0.055), (-35, 55, 0.05), (75, 42, 0.05), (-80, 45, 0.052), (120, 55, 0.05), (-125, 50, 0.05), (165, 35, 0.055), (-160, 60, 0.05), (45, 30, 0.042), (-50, 28, 0.04), (100, 18, 0.045), (-105, 18, 0.045), (10, 88, 0.05), (158, -12, 0.045), (-172, 12, 0.038), (-150, -28, 0.036))):
        a, e = math.radians(a), math.radians(e)
        p, n = on_ell(H, HR, (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        k.add(f"lump{i}", ell(p - n * r * 0.55, (r, r * 1.2, r), rot=(0, 0, 40 * rs.rand()), sub=3), MAROON, "body")
    k.add("brow", tube([(0.018, -0.158, 0.622), (0.052, -0.156, 0.652), (0.1, -0.118, 0.684), (0.142, -0.055, 0.69)], [0.02, 0.028, 0.031, 0.022]), MAROON, "body", mirror=True)
    k.add("under", tube([(0.045, -0.152, 0.568), (0.09, -0.13, 0.556), (0.125, -0.085, 0.578)], [0.012, 0.017, 0.012]), RED, "body", mirror=True)
    # the fold of the gill at the side of the head
    k.add("gill", tube([(0.145, 0.03, 0.6), (0.158, 0.075, 0.585), (0.15, 0.09, 0.535), (0.13, 0.055, 0.49)], [0.016, 0.024, 0.024, 0.012]), RED, "body", mirror=True)
    k.paint(lambda P: 0.85 * inside(np.hypot(P[:, 0] / 0.13, (P[:, 2] - 0.5) / 0.15) - 1, 0.35) * inside(P[:, 1] + 0.02, 0.03), FACE, on=["neck", "facefront", "muzzle", "under"])
    k.paint(lambda P: 0.7 * inside(np.hypot((P[:, 1] - 0.062) / 0.03, (P[:, 2] - 0.552) / 0.036) - 1, 0.25) * (np.abs(P[:, 0]) > 0.1), DARK, on=["gill", "neck", "head"])
    k.paint(lambda P: inside(-cap_line(P), 0.006) * inside(P[:, 1] * -1 - 0.075, 0.01), MAROON, on=["head", "brain", "lump", "brow", "facefront"])
    k.paint(lambda P: 0.75 * inside(0.45 - np.sin(33 * P[:, 0] + 2) * np.sin(29 * P[:, 1] + 1) - 0.5 * np.sin(41 * P[:, 2]), 0.12) * inside(-cap_line(P) + 0.02, 0.01) * inside(P[:, 1] - 0.24, 0.02), DARK, on=["head", "brain", "lump"])
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 0]) - 0.07 - 0.02 * np.sin(40 * P[:, 1]), 0.05) * inside(P[:, 1] + 0.055, 0.045) * inside(0.63 - P[:, 2], 0.02), "#BE4836", on=["brain", "facefront", "lump"])
    # brown shade under the ball of the head, behind the neck
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.53, 0.03) * inside(0.09 - P[:, 1], 0.03), "#8A3426", on=["head"])


def add_frill(b, size=1.0):
    """The frill that stands round the back of the head, in waves."""
    c, ax = H + (0, 0.125, 0.0), unit(0, 1, 0.06)
    e1, e2 = np.array([1.0, 0, 0]), np.cross(ax, (1.0, 0, 0)); e2 = e2 * np.sign(e2[2])
    nu, nv = 97, 6
    def at(u, v):
        a = 2 * math.pi * u; w = np.sin(15 * a) * v ** 1.2
        r = 0.13 + (0.098 * size) * v + 0.009 * w * size
        off = 0.021 * np.cos(15 * a) * v + 0.02 * v ** 2
        return c + (np.cos(a) * r)[..., None] * e1 + (np.sin(a) * r)[..., None] * e2 + off[..., None] * ax
    V, F = outward(sheet(at, nu, nv, 0.015))
    v = np.tile(np.tile(np.linspace(0, 1, nv), nu), 2); u = np.tile(np.repeat(np.linspace(0, 1, nu), nv), 2)
    t = np.clip(0.25 + 0.75 * v - 0.4 * (np.cos(30 * math.pi * u) < -0.3) * (v > 0.1) * (v < 0.95), 0, 1)[:, None]
    b.add("frill", (V, F), None, "body", tint=srgb(FRILL2) * (1 - t) + srgb(FRILL) * t, fuse=False, surface="skin")


def add_barrel(b):
    k = b.k; at = lambda s: M0 + AIM * s
    k.add("barrel", lathe(M0, AIM, [(0, -0.05), (0.062, -0.05), (0.0615, 0.1), (0.066, 0.31), (0.052, 0.313), (0.05, 0.26), (0, 0.255)], seg=32), BARREL, "body", fuse=False, surface="metal")
    # three bands of iron: at the face, half way, and the great one at the mouth with its copper lip
    for i, (s, L, r, c) in enumerate(((0.012, 0.05, 0.088, IRON), (0.135, 0.04, 0.081, IRON2), (0.268, 0.062, 0.087, IRON))):
        e = 0.008
        k.add(f"band{i}", lathe(at(s), AIM, [(0.056, 0), (r - e, 0), (r, e), (r, L - e), (r - e, L), (0.056, L), (0.056, 0)], seg=32), c, "body", fuse=False, surface="metal")
    k.add("lip", lathe(at(0.322), AIM, [(0.05, 0), (0.076, 0), (0.077, 0.012), (0.066, 0.02), (0.052, 0.012), (0.05, 0)], seg=32), COPPER, "body", fuse=False, surface="metal")
    # the fire in the bore: a hollow bowl, its heart the palest
    V, F = lathe(at(0.27), AIM, [(0, -0.03), (0.053, -0.03), (0.053, 0.066), (0.05, 0.064), (0.046, 0.03), (0.03, 0.016), (0, 0.012)], seg=32)
    r = np.linalg.norm(np.cross(V - at(0.27), AIM), axis=1); t = np.clip((0.05 - r) / 0.04, 0, 1)[:, None]
    b.add("bore", outward((V, F)), None, "body", tint=srgb("#E2551F") * (1 - t) + srgb(HOT) * t, fuse=False, glow="#FF7A28")
    # a streak of light along the barrel's top, between the bands
    for i, (s0, s1) in enumerate(((0.07, 0.125), (0.185, 0.258))):
        for j, a in enumerate((0.75, 1.15)):
            o = np.array([math.sin(a) * 0.9, 0.0, math.cos(a)]); o = unit(*(o - AIM * (o @ AIM)))
            k.add(f"shine{i}{j}", tube([at(s0) + o * 0.0615, at((s0 + s1) / 2) + o * 0.0628, at(s1 - 0.012 * j) + o * 0.0635], [0.003, 0.0052 - 0.0015 * j, 0.002], seg=6, per=3), "#C8504E", "body", fuse=False)


REAR = [(0.045, 0.285, 0.085), (0.125, 0.2, 0.078), (0.2, 0.085, 0.068), (0.282, 0.055, 0.058), (0.348, 0.115, 0.049), (0.352, 0.215, 0.042), (0.352, 0.305, 0.036), (0.395, 0.35, 0.028), (0.436, 0.315, 0.018), (0.445, 0.268, 0.004)]
LOW = [(0.045, 0.285, 0.085), (0.13, 0.19, 0.078), (0.21, 0.08, 0.066), (0.29, 0.05, 0.053), (0.35, 0.044, 0.04), (0.4, 0.034, 0.027), (0.44, 0.02, 0.006)]
# the arms: which way they lie (degrees round from the front toward +X), their line, how much of it, how far it bends aside
ARMS = [(18, LOW, 0.94, -0.17), (62, REAR, 1.0, 0.02), (108, LOW, 0.98, 0.05), (150, REAR, 0.86, -0.02), (-158, LOW, 0.96, 0.06), (-112, REAR, 0.92, 0.0), (-66, LOW, 0.98, -0.05), (-30, REAR, 0.96, 0.03)]


def add_arm(b, i):
    k = b.k; a, line, size, aside = ARMS[i]; bone = f"tentacle{i}"; a = math.radians(a)
    o, s = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0])
    n = len(line); L, R = [], []
    for j, (r, z, w) in enumerate(line):
        t = j / (n - 1); g = 1 if j < 3 else size
        L.append(o * r * g + s * aside * max(t - 0.35, 0) ** 1.6 * 2.0 + np.array([0, 0.01, z * (g if z > 0.06 else 1)])); R.append(w * (0.94 if j else 1))
    k.add(f"arm{i}", tube(L, R, seg=16, per=6), ARM, bone)
    # the glowing underside, from where the arm meets the ground to its curl, and two rows of suckers on it
    P = spline(L, n=80); Rr = np.interp(np.linspace(0, 1, 80), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(L), axis=0), axis=1))]) / np.linalg.norm(np.diff(np.array(L), axis=0), axis=1).sum(), R)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = np.tile(s, (80, 1)); S -= T * (S * T).sum(1, keepdims=True); S /= np.linalg.norm(S, axis=1, keepdims=True)
    N = np.cross(S, T); N *= np.sign((N[30] @ np.array([0, 0, -1.0])))          # out of the underside
    lo, hi = 22, 74 if line is REAR else 66
    idx = np.arange(lo, hi)
    def at(u, v):
        j = np.clip((lo + u * (hi - lo - 1)).round().astype(int), lo, hi - 1); w = np.sin(np.pi * np.clip(u * 0.9 + 0.08, 0, 1)) ** 0.35
        q = (v - 0.5) * 2.0 * 1.02 * w
        return P[j] + (np.cos(q) * (Rr[j] + 0.0015))[..., None] * N[j] + (np.sin(q) * (Rr[j] + 0.0015))[..., None] * S[j]
    V, F = outward(sheet(at, hi - lo, 7, 0.006))
    v = np.abs(np.tile(np.tile(np.linspace(-1, 1, 7), hi - lo), 2))[:, None]
    b.add(f"under{i}", (V, F), None, bone, tint=srgb("#FF8E44") * (1 - v ** 2) + srgb("#DE5522") * v ** 2, fuse=False, glow=GLOW)
    d, last = 0.0, P[lo + 2]
    for j in range(lo + 3, hi - 3):
        d += np.linalg.norm(P[j] - last); last = P[j]; r = max(Rr[j] * 0.4, 0.0085)
        if d < r * 2.35:
            continue
        d = 0.0
        for g in (1, -1):
            q = 0.47 * g; e = N[j] * math.cos(q) + S[j] * math.sin(q)
            k.add(f"suck{i}", lathe(P[j] + e * (Rr[j] + 0.001), e, [(0, 0), (r, 0), (r * 0.92, r * 0.45), (r * 0.62, r * 0.5), (r * 0.45, r * 0.22), (0, r * 0.2)], seg=9), SUCKER, bone, fuse=False, glow=SUCKER)
    # plates of cooled crust on the arm's upper side, and a cap of it where it curls
    rs = np.random.RandomState(20 + i)
    for m, j in enumerate((9, 16, 23) if line is LOW else (9, 16, 23, 64)):
        w = Rr[j]; u = -N[j]; f = T[j]; g = S[j]; h = w * (1.0 + 0.25 * rs.rand())
        pts = [P[j] + f * h * x + (u * math.cos(y) + g * math.sin(y)) * w * z for x, y, z in ((-0.95, -0.35, 1.02), (-0.8, 0.5, 1.02), (0.0, -0.85, 1.04), (0.1, 0.9, 1.04), (0.85, -0.55, 1.02), (0.95, 0.3, 1.02), (-0.5, 0.0, 1.17), (0.45, 0.1, 1.17), (0.0, -0.45, 1.16), (0.0, 0.45, 1.15), (0, 0, 0.6))]
        k.add(f"crust{i}{m}", hull(np.array(pts), merge=8), (DARK, "#74202A")[m % 2], bone, fuse=False, surface="shell")


def add_smoke(k):
    """A wisp from the rim of the barrel, puffs on alternate sides fused into it."""
    o = M0 + AIM * 0.325 + (0, 0, 0.075)
    P = spline([o + p for p in ((0, 0, -0.01), (0.022, 0.01, 0.04), (-0.018, 0.02, 0.09), (0.014, 0.035, 0.135), (-0.006, 0.055, 0.175))], n=9)
    k.add("smoke", tube(P, np.linspace(0.021, 0.008, 9), seg=12), SMOKE, "body")
    for i, (j, dx, r) in enumerate(((1, 0.016, 0.024), (3, -0.015, 0.023), (5, 0.012, 0.019), (7, -0.008, 0.014))):
        k.add(f"puff{i}", ell(P[j] + (dx, 0, 0), (r, r, r * 0.95), sub=3), (SMOKE, "#C6B9B6")[i % 2], "body")
    k.build(voxel=0.0065, smooth=3, name="smoke")


EYE = [(-1.0, -0.62), (-0.55, 0.0), (0.0, 0.5), (0.55, 0.88), (1.0, 0.9), (1.0, 0.1), (0.62, -0.62), (0.05, -0.95), (-0.6, -0.95)]


def eye(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[(u / 0.55) ** 2 + ((v + 0.02) / 0.6) ** 2 < 1] = srgb(PALE)
    return c


def add_eyes(k):
    n = unit(0.56, -0.82, 0.08); p = np.array([0.087, -0.142, 0.612])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0028), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.042, 0.031), EYE, eye, RED, INK, rimwide=1.3, rings=24, segs=72))


def krakannon(src, out, frill=1.0):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_head(k)
    add_frill(b, frill)
    add_barrel(b)
    for i in range(8):
        add_arm(b, i)
    k.paint(lambda P: 0.85 * inside(P[:, 2] - 0.15 - 0.02 * np.sin(20 * P[:, 0]), 0.05), ARM, on=["skirt"])
    b.build(voxel=0.0092, smooth=4, wband=0.05)
    add_eyes(k)
    add_smoke(k)
    k.export(out)


if __name__ == "__main__":
    krakannon(*args())
