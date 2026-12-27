# Medusarch (No. 2073 of our own, grown from Tentacruel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/medusarch.py -- <the export's Medusarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2073-Medusarch.jpg): Tentacruel become a man-o'-war. Its bell has
# risen into a tall float, a horn of deep blue that pales to lilac, sweeping up before and down to a tail behind, with a
# ribbed sail spread in the hollow of the curve; the face is a crowned mask of steel violet round three red gems, the
# outer two of which are its eyes (they alone shut); dark mantles hang at its sides, and under them twice Tentacruel's
# tentacles and more, thin and long, navy, purple and bright violet, hang swaying in a mass that flares to both sides, their
# tips curled and the highest coiled right round.
# The float runs back and bends out to the right, so that the sail's face is seen from before and from behind.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, loop, inside, smoothstep, unit, spline, outward, args

BLUE, DEEP, TEAL, LILAC, PALE = "#4161AC", "#333C86", "#72B4DE", "#B4A2DF", "#DCD0F2"
SAIL, SAIL2, EDGE, VEIN = "#7296D0", "#93A0DA", "#B7A6E2", "#6C78C0"
MASK, RIDGE, RECESS, THORN = "#6480C2", "#8FA6DC", "#54458F", "#2E3560"
GEM, GEM_DEEP, SHINE = "#E01C44", "#A80E38", "#FFB9C6"
MANTLE, RIB, BODY, NET = "#4B2F78", "#8262B4", "#33265E", "#57557A"
NAVY, PURPLE, INDIGO, BRIGHT, SUCKER = "#1F2A5C", "#5E3C98", "#3C3478", "#A233CC", "#8A5CC0"

TURN, EASE = math.radians(36), 0.16                     # how far the float bends out to the right, and over what length
AX, MC, RM = np.array([0, 0.02, 0.0]), np.array([0, 0.0, 1.165]), 0.216     # the tentacles' axis; the mask's middle and how round it is

_s = np.linspace(-0.4, 0.8, 1201)
_h = TURN * smoothstep(0.0, EASE, _s)
_x = np.cumsum(np.sin(_h)) * 0.001; _y = np.cumsum(np.cos(_h)) * 0.001
_i0 = 400
_x, _y = _x - _x[_i0], _y - _y[_i0]


def bent(V):
    """From the float laid straight (w across, s back, z) to the model, where it bends out to the right."""
    V = np.asarray(V, float)
    w, s = V[..., 0], V[..., 1]
    h = np.interp(s, _s, _h)
    return np.stack([np.interp(s, _s, _x) + w * np.cos(h), np.interp(s, _s, _y) - w * np.sin(h), V[..., 2]], -1)


def straight(P):
    """And back: how far along the float and how far across it a place is."""
    L = np.stack([_x[::6], _y[::6]], 1)
    j = np.concatenate([((P[q:q + 4000, None, :2] - L[None]) ** 2).sum(2).argmin(1) for q in range(0, len(P), 4000)]) * 6
    d = P[:, :2] - np.stack([_x[j], _y[j]], 1)
    return d[:, 0] * np.cos(_h[j]) - d[:, 1] * np.sin(_h[j]), _s[j]


# the float's middle line (back, up) from its point to its tail, and half its height there
LINE = [(0.066, 1.7), (0.02, 1.625), (-0.035, 1.51), (-0.045, 1.38), (0.02, 1.265), (0.17, 1.205), (0.34, 1.165), (0.5, 1.1), (0.625, 0.995)]
FAT = [0.013, 0.048, 0.096, 0.138, 0.17, 0.132, 0.1, 0.064, 0.018]


def add_float(k):
    V, F = tube([(0, s, z) for s, z in LINE], FAT, seg=28, per=8)
    V[:, 0] *= np.interp(V[:, 2], [1.0, 1.2, 1.3, 1.5, 1.7], [1.0, 1.12, 1.12, 1.08, 1.0])
    k.add("float", (bent(V), F), BLUE, "body", surface="shell")
    k.add("dome", ell((0, -0.005, 1.205), (0.194, 0.192, 0.108)), BLUE, "body", surface="shell")
    mid = spline([(0, s, z) for s, z in LINE], n=80)[:, 1:]
    fat = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 9), FAT)
    def where(P):
        w, s = straight(P)
        j = np.concatenate([((np.stack([s, P[:, 2]], 1)[q:q + 4000, None] - mid[None]) ** 2).sum(2).argmin(1) for q in range(0, len(P), 4000)])
        T = np.gradient(mid, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.stack([T[:, 1], -T[:, 0]], 1)                       # toward the hollow of the curve
        N = -N if N[40] @ np.array([0.3, 1.0]) < 0 else N
        up = ((np.stack([s, P[:, 2]], 1) - mid[j]) * N[j]).sum(1) / fat[j]
        return w, s, j / 79.0, up
    memo = {}
    def at(P):
        if "v" not in memo or memo["n"] != len(P):
            memo["v"], memo["n"] = where(P), len(P)
        return memo["v"]
    on = ["float", "dome"]
    k.paint(lambda P: (1 - smoothstep(1.24, 1.47, P[:, 2])) * (1 - smoothstep(0.1, 0.3, at(P)[1])), DEEP, on=on)
    k.paint(lambda P: 0.85 * inside(np.abs(at(P)[2] - 0.27 - 0.05 * np.sin(at(P)[0] * 14)) - 0.055, 0.05) * smoothstep(-0.9, 0.2, at(P)[3] + 6 * np.clip(at(P)[0], -0.2, 0.08)), TEAL, on=on)
    k.paint(lambda P: 0.75 * smoothstep(0.5, 0.62, at(P)[2]) * smoothstep(-0.2, 0.25, at(P)[3]), TEAL, on=on)
    k.paint(lambda P: 1 - smoothstep(0.1, 0.17, at(P)[2]), LILAC, on=on)
    k.paint(lambda P: smoothstep(0.42, 0.62, at(P)[3] + 0.08 * np.sin(at(P)[2] * 40)) * smoothstep(0.08, 0.2, at(P)[2]), LILAC, on=on)
    k.paint(lambda P: smoothstep(0.86, 0.95, at(P)[2]) * 0.9, LILAC, on=on)
    # a streak of light down each cheek of the horn and along the back
    for i, L in enumerate((((-0.05, 1.575, 0.052), (-0.112, 1.49, 0.07), (-0.142, 1.4, 0.088)), ((0.16, 1.25, 0.126), (0.26, 1.225, 0.11), (0.36, 1.195, 0.088)))):
        P = [bent((w * 1.02, s, z)) for s, z, w in L]
        k.add(f"light{i}", tube(P, [0.004, 0.017, 0.004], seg=8, per=5), PALE, "body", fuse=False, surface="shell")


# the sail: from the hollow of the float's curve out to a scalloped rim
IN = [(0.04, 1.64), (0.01, 1.5), (0.035, 1.36), (0.13, 1.27), (0.27, 1.23), (0.42, 1.175), (0.54, 1.1), (0.62, 1.01)]
RIM = [(0.066, 1.63), (0.14, 1.635), (0.25, 1.62), (0.38, 1.56), (0.5, 1.455), (0.59, 1.325), (0.642, 1.18), (0.648, 1.04)]


def add_sail(k):
    n, folds = 121, 8
    a, b = (spline([(0, s, z) for s, z in L], n=n) for L in (IN, RIM))
    q = np.linspace(0, 1, n)
    lobe = np.abs(np.sin(math.pi * folds * q))
    out_ = b - a
    b = a + out_ * (1.0 + 0.1 * (lobe ** 0.6 - 0.5))[:, None]
    wave = np.cos(2 * math.pi * folds * q)
    def at(v):
        P = a[:, None, :] * (1 - v[None, :, None]) + b[:, None, :] * v[None, :, None]
        P[:, :, 0] = 0.0115 * wave[:, None] * v[None, :] ** 1.2
        return bent(P)
    for i, (v0, v1, c) in enumerate(((0.0, 0.42, SAIL), (0.42, 0.76, SAIL2), (0.76, 1.0, EDGE))):
        G = at(np.linspace(v0, v1, 5))
        k.add(f"sail{i}", outward(sheet(lambda u, v: G, n, 5, 0.017)), c, "body", fuse=False, surface="skin")
    for i in range(1, folds):
        j = int(round(i * (n - 1) / folds))
        P = at(np.array([0.02, 0.35, 0.7, 0.985]))[j]
        k.add(f"vein{i}", tube(P, [0.015, 0.0135, 0.012, 0.007], seg=8, per=3), VEIN, "body", fuse=False, surface="skin")


def on_mask(a, z, lift=0.0):
    """A place on the mask: a along its curve from the middle (out to +X), z up from its middle gem."""
    t = np.asarray(a, float) / 0.192
    return np.stack([(RM + lift) * np.sin(t), MC[1] - (RM + lift) * np.cos(t), MC[2] + np.asarray(z, float) * np.ones_like(t)], -1)


def bar(k, name, pts, r, colour, lift=0.0, f=0.55, mirror=True):
    """A bar of the mask: a tapered blade that lies along its curve."""
    P = [on_mask(a, z, lift) for a, z in pts]
    m = np.mean(P, axis=0) - MC
    k.add(name, outward(blade(P, r, (m[0], m[1], 0), f)), colour, "body", fuse=False, mirror=mirror, surface="shell")


def lens(c, n, w, h, deep, sub=3):
    """A cut-and-polished stone: a flattened ball set square to n."""
    n = unit(*n); side = unit(*np.cross((0, 0, 1.0), n)); up = np.cross(n, side)
    V, F = ell((0, 0, 0), (w, h, deep), sub=sub)
    return outward((V @ np.stack([side, up, n]) + c, F))


EYES = (0.112, -0.035)                                      # where the two gems that are eyes sit on the mask


def add_mask(k):
    k.add("face", ell(MC + (0, 0.02, -0.045), (0.198, 0.214, 0.15)), RECESS, "body", surface="shell")
    # the spire over the middle gem, with a ridge up it
    bar(k, "spire", [(0, 0.04), (0, 0.1), (0, 0.15), (0, 0.225)], [0.052, 0.046, 0.06, 0.003], MASK, 0.012, 0.6, mirror=False)
    bar(k, "spireridge", [(0, 0.09), (0, 0.15), (0, 0.205)], [0.012, 0.02, 0.003], RIDGE, 0.044, 0.5, mirror=False)
    # the brow, from beside the middle gem out and up into the great horn, and the lesser one beyond it
    bar(k, "brow", [(0.045, -0.035), (0.068, 0.028), (0.112, 0.052), (0.15, 0.09), (0.162, 0.135), (0.152, 0.185)], [0.026, 0.034, 0.036, 0.034, 0.023, 0.003], MASK, 0.01)
    bar(k, "horn", [(0.165, 0.0), (0.205, 0.0), (0.245, 0.03), (0.262, 0.07), (0.256, 0.118)], [0.034, 0.036, 0.032, 0.021, 0.003], MASK, 0.01)
    # the cheeks, under the eyes and down to two points before the chin
    bar(k, "cheek", [(0.195, 0.0), (0.176, -0.075), (0.115, -0.108), (0.055, -0.125), (0.026, -0.2)], [0.034, 0.038, 0.04, 0.036, 0.004], MASK, 0.008)
    bar(k, "nose", [(0.026, -0.05), (0.036, -0.1), (0.022, -0.165)], [0.02, 0.026, 0.004], RIDGE, 0.022)
    bar(k, "browridge", [(0.076, 0.05), (0.118, 0.077), (0.148, 0.115), (0.155, 0.15)], [0.006, 0.0125, 0.0125, 0.003], RIDGE, 0.026)
    # the middle gem in its setting
    c, n = on_mask(0.0, 0.0, 0.022), unit(0, -1, 0.04)
    ring = [c + np.array([0.058 * math.cos(t), 0.004, 0.067 * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    k.add("setting", loop(ring, 0.0125, seg=8, per=2), RECESS, "body", fuse=False, surface="shell")
    k.add("gem", lens(c, n, 0.056, 0.065, 0.032), GEM, "body", fuse=False, surface="shell")
    k.add("gemdeep", lens(c + n * 0.0135 + (0.006, 0, -0.006), n, 0.034, 0.041, 0.0205), GEM_DEEP, "body", fuse=False, surface="shell")
    k.add("gemshine", lens(c + n * 0.027 + (-0.017, 0, 0.023), n, 0.0135, 0.0155, 0.006, sub=2), SHINE, "body", fuse=False, surface="shell")
    # the thorns that run on from the mask along the float's lower edge
    for s in (1, -1):
        for i, t in enumerate(np.linspace(0, 1, 7)):
            a = s * (1.35 + 1.25 * t)
            p = np.array([0.202 * math.sin(a), 0.005 - 0.206 * math.cos(a), 1.145 - 0.012 * t])
            o = unit(math.sin(a), -math.cos(a), 0)
            back = np.array([math.cos(a) * s, math.sin(a) * s, 0])
            k.add(f"rim{s}{i}", tube([p - back * 0.03, p + back * 0.03], [0.024, 0.024], seg=8, per=2), THORN, "body", fuse=False, surface="shell")
            k.add(f"thorn{s}{i}", outward(tube([p + (0, 0, 0.008), p + o * 0.012 + back * 0.022 + (0, 0, 0.04), p + o * 0.018 + back * 0.028 + (0, 0, 0.078 - 0.02 * t)], [0.021, 0.014, 0.002], seg=8, per=3)), THORN, "body",
                  fuse=False, surface="shell")


def add_mantle(k):
    k.add("trunk", ell((0, 0.03, 1.02), (0.15, 0.165, 0.15)), BODY, "body")
    k.add("chin", outward(blade([(0, -0.16, 1.06), (0, -0.175, 0.99), (0, -0.155, 0.9)], [0.06, 0.05, 0.004], (0, 1, 0), 0.6)), MANTLE, "body", fuse=False)
    k.add("net", outward(blade([(0.125, -0.155, 1.045), (0.085, -0.18, 0.985), (0.05, -0.18, 0.9)], [0.022, 0.024, 0.004], (0.5, -1, 0), 0.6)), NET, "body", fuse=False, mirror=True)
    # a wing of dark skin at each side, ribbed, flaring out and back
    def at(u, v):
        a = math.radians(48) + u * math.radians(108)
        r = 0.17 + (0.12 + 0.045 * u) * v ** 0.9 * np.sin(np.pi * np.clip(0.2 + 0.8 * u, 0, 1)) ** 0.5
        z = 1.115 - v ** 1.4 * (0.085 + 0.05 * u + 0.075 * np.exp(-((u - 0.8) / 0.22) ** 2))
        return np.stack([r * np.sin(a), 0.01 - r * np.cos(a), z], -1)
    k.add("mantle", outward(sheet(lambda u, v: at(0.01 + 0.97 * u, v), 21, 8, 0.02)), MANTLE, "body", fuse=False, mirror=True)
    for i, u in enumerate((0.05, 0.36, 0.66, 0.94)):
        P = [at(np.array(u), np.array(v)) + (0.004, 0, 0.008) for v in (0.05, 0.35, 0.7, 1.0)]
        k.add(f"rib{i}", tube(P, [0.013, 0.0145, 0.0145, 0.009], seg=8, per=3), RIB, "body", fuse=False, mirror=True)
    P = [at(np.array(u), np.array(1.0)) for u in np.linspace(0.03, 0.97, 8)]
    k.add("hem", tube(P, [0.012] + [0.0145] * 6 + [0.006], seg=8, per=3), RIB, "body", fuse=False, mirror=True)


SEE, ASIDE = np.array([0.5227, -0.8525, 0]), np.array([0.8525, 0.5227, 0])   # toward the front camera, and across the picture


def add_tentacles(k):
    """
    Some seventy of them, thin and long: a mass that hangs and sways, a skirt that flares out of it, and a few arms that
    leave it high at each side; their tips curl, the outer ones right round. They spread and curl across the picture,
    where both cameras see it.
    """
    rs = np.random.RandomState(2073)
    joints = {b.name: np.array(b.head_local) for b in k.arm.data.bones if b.name.startswith("tentacle")}

    def curl(P, turns, size, hand):
        """The path run on into a coil: it turns by even steps, each shorter than the last, across the picture."""
        P = list(P); t = P[-1] - P[-2]; g = math.atan2(t[2], t @ ASIDE); deep = (t @ SEE) / np.linalg.norm(t)
        n = max(int(round(turns * 9)), 2); step = size * 2 * math.pi / 9
        for j in range(n):
            g += hand * 2 * math.pi / 9 * min(1.0, 0.5 + j * 0.25)
            e = step * (1 - 0.72 * j / 13)
            P.append(P[-1] + (ASIDE * math.cos(g) + np.array([0, 0, math.sin(g)])) * e + SEE * (0.35 * deep * e * (1 - j / n) + 0.004))
        return P

    def strand(name, q0, reach, top, low, sway, waves, phase, thick, colour, turns=0.0, size=0.05, hand=0, bow=1.5, tip=0.4):
        """One: from q0 (across, toward us) under the mantle to `reach` further out, down to low, swaying as it goes."""
        P = []
        for q in np.linspace(0, 1, 10):
            out_ = q ** bow
            w = sway * math.sin(phase + waves * 2 * math.pi * q) * min(1.0, 1.7 * q)
            x, d = q0[0] + reach[0] * out_ + w, q0[1] + reach[1] * out_ + 0.6 * sway * math.cos(phase * 1.7 + waves * 2 * math.pi * q) * min(1.0, 1.7 * q)
            P.append(AX + ASIDE * x + SEE * d + np.array([0, 0, top + (low - top) * q]))
        if turns: P = curl(P, turns, size, hand or (1 if reach[0] > 0 else -1))
        m = len(P)
        root = P[1]
        bone = min(joints, key=lambda b: ((joints[b] - root)[:2] ** 2).sum())
        r = thick * np.interp(np.linspace(0, 1, m), [0, 0.35, 0.75, 1], [0.95, 1.0, 0.72, tip])
        k.add(name, tube(P, r, seg=7, per=2), colour, bone, fuse=False, surface="skin")

    # the mass: three rounds of them that hang and sway, drawn off to the right as they trail, their ends at every height
    ink = [NAVY, PURPLE, INDIGO, NAVY, BRIGHT, PURPLE, NAVY, INDIGO, PURPLE]
    n = 0
    for count, r0, out_, low in ((8, 0.035, 0.08, 0.02), (13, 0.075, 0.14, 0.09), (15, 0.105, 0.2, 0.2)):
        for i in range(count):
            a = 2 * math.pi * (i + 0.37 * (n % 3) + rs.uniform(-0.2, 0.2)) / count
            c, d = math.cos(a), math.sin(a)
            fall = (0.0, 0.2, 0.08, 0.3, 0.13)[n % 5]
            strand(f"hang{n}", (r0 * c, r0 * d), (out_ * c + 0.17 - 0.3 * fall, out_ * d * 0.62), 1.0, low + fall + rs.uniform(-0.02, 0.04), rs.uniform(0.04, 0.058), rs.uniform(1.0, 1.45), rs.uniform(0, 2 * math.pi),
                   0.0245 if n % 7 == 3 else 0.0175, ink[n % 9], turns=(0.0, 0.0, 0.3, 0.0, 0.4)[n % 5], size=0.05, hand=1 if n % 2 else -1, bow=1.6, tip=0.36)
            n += 1
    # the skirt: they hang with the mass, then sweep out of it to both sides, further on the right; some wind up
    ink = [PURPLE, NAVY, INDIGO, PURPLE, BRIGHT, NAVY]
    for s, wide in ((1, 0.46), (-1, 0.36)):
        for i in range(9):
            t = i / 8.0
            d = (0.1, -0.09, 0.05, -0.05, 0.0)[i % 5]
            strand(f"flare{s}{i}", (s * (0.075 + 0.03 * (i % 2)), d), (s * (0.14 + (wide - 0.14) * (i * 5 % 9) / 8.0), d * 1.6), 1.0, 0.2 + 0.42 * (i * 5 % 9) / 8.0 + rs.uniform(-0.05, 0.05), 0.044, 1.15 + 0.1 * (i % 3),
                   2.1 * i + (0 if s > 0 else 1.0), 0.0185 if i % 4 else 0.025, ink[(i + (0 if s > 0 else 2)) % 6], turns=(0.25, 1.15, 0.0, 0.35, 0.0, 0.9)[i % 6], size=(0.055, 0.042, 0.05)[i % 3],
                   hand=s * (1 if i % 3 else -1), bow=1.9, tip=0.36)
    # the arms: out from under the mantle, high, to a coil or a loose loop
    for i, (s, x, d, low, turns, size, col, hand) in enumerate(((1, 0.46, 0.05, 0.66, 0.35, 0.06, PURPLE, 1), (1, 0.52, -0.07, 0.5, 0.0, 0.05, INDIGO, 1), (1, 0.3, 0.1, 0.8, 1.2, 0.038, INDIGO, 1), (-1, 0.36, 0.06, 0.76, 1.1, 0.07, NAVY, 1),
                                                                  (-1, 0.33, -0.06, 0.55, 1.4, 0.045, PURPLE, -1))):
        strand(f"arm{i}", (s * 0.1, d), (s * x, d * 0.8), 0.99, low, 0.042, 1.0, 0.6 + 1.9 * i, 0.0215, col, turns=turns, size=size, hand=s * hand, bow=0.95, tip=0.38)
    # short ones that curl under the mantle
    for i, (x, d, z, size, turns, col) in enumerate(((0.2, 0.05, 0.9, 0.036, 1.3, PURPLE), (0.15, 0.13, 0.86, 0.03, 1.2, INDIGO), (0.24, -0.07, 0.94, 0.032, 1.1, INDIGO))):
        for s in (1, -1):
            strand(f"curl{i}{s}", (s * 0.09, d), (s * (x - 0.09), 0.0), 1.02, z, 0.0, 0.0, 0.0, 0.02, col, turns=turns, size=size, hand=s, bow=0.8, tip=0.42)


def medusarch(src, out):
    k = Kit(src, coat="scales")
    add_float(k)
    add_sail(k)
    add_mask(k)
    add_mantle(k)
    add_tentacles(k)
    k.build(voxel=0.0125, smooth=4, band=0.008, wband=0.08)

    # --- the eyes: the mask's two outer gems, which go dark and show a pale line when they shut ----------------------------------------
    def eyes(state):
        for s in (1, -1):
            m = np.array([s, 1, 1.0])
            c = on_mask(*EYES, 0.012)
            n = unit(c[0], c[1] - MC[1], 0.0)
            side, up = unit(*np.cross((0, 0, 1.0), n)), np.array([0, 0, 1.0])            # outward along the mask, and up
            def add(name, shape, colour):
                V, F = shape
                k.add(name, outward((V * m, F)), colour, "body", fuse=False, surface="shell")
            put = lambda u, v, d: c + side * u * 0.054 + up * v * 0.046 + n * d
            rim = [c + side * 0.056 * math.cos(t) + up * 0.047 * math.sin(t) + n * 0.002 for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
            add("socket", loop(rim, 0.0115, seg=8, per=2), RECESS)
            if state in ("Open", "Fierce"):
                add("eye", lens(c, n, 0.054, 0.046, 0.026), GEM)
                add("deep", lens(c + n * 0.0115 - side * 0.006 - up * 0.006, n, 0.028, 0.028, 0.0165), GEM_DEEP)
                add("shine", lens(put(-0.36 * s, 0.38, 0.0225), n, 0.0125, 0.0125, 0.0055, sub=2), SHINE)
            else:
                add("lid", lens(c, n, 0.054, 0.046, 0.026), GEM_DEEP)
                arc = {"Shut": [[(-0.8, 0.05), (-0.4, -0.22), (0, -0.32), (0.4, -0.22), (0.8, 0.05)]], "Smile": [[(-0.8, -0.2), (-0.4, 0.12), (0, 0.25), (0.4, 0.12), (0.8, -0.2)]],
                       "Squeeze": [[(-0.65, 0.0), (0.0, 0.26), (0.65, 0.5)], [(-0.65, 0.0), (0.0, -0.26), (0.65, -0.5)]]}[state]
                for j, L in enumerate(arc):
                    add(f"line{j}", tube([put(u, v, 0.026 * math.sqrt(max(1 - u * u - v * v, 0.05)) + 0.001) for u, v in L], [0.0078] * len(L), seg=8, per=4), SHINE)
            if state == "Fierce":                                   # the brow let down over it on a slope to the nose
                add("scowl", blade([put(-1.0, 0.1, 0.02), put(-0.1, 0.42, 0.031), put(1.0, 0.95, 0.012)], [0.017, 0.022, 0.014], n, 0.7), MASK)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    medusarch(*args())
