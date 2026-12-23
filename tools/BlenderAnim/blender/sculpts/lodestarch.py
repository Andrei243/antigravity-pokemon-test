# Lodestarch (No. 2476 of our own, grown from Probopass) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lodestarch.py -- <the export's Lodestarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2476-Lodestarch.jpg): Probopass risen off its base: a hunched
# hill of slate-blue stone on two stub legs, its red cap drawn out to one tall cut needle that leans off its brow, its nose
# a steel drum with a round stone set in it, its beard of filings a moustache as wide as it is tall; the Mini-Noses have
# become magnets, a star of five round the boulder on each shoulder and a third star on its back, red poles and blue; and
# it has arms, boulders banded in steel, that hang to its fists. Every stone is a loose hull of flat faces (regimonolith's);
# the eyes lie on two dark fused sockets under brows of stone. Its bones: body (0, 0, 0.312), arm{s} (+-0.216, -0.022, 0.333).
# What a later lot may take: rounds (a stone turned from rows of radii), magnet (a coned stone with a glossy pole) and
# tress (a thick waved lock whose strands are ridges of its own surface).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, frames, axes, srgb, smoothstep, unit, spline, outward, sibling, args

rg = sibling("regimonolith")
Golem, block, boulder, line_on, faced = rg.Golem, rg.block, rg.boulder, rg.line_on, rg.faced
ramp = sibling("glacirune").ramp
gu = sibling("guillotyne")
lick, lay_eyes, steady = gu.lick, gu.lay_eyes, gu.steady

STONE = ("#4C5C72", "#394759", "#242D3A")
STONE2 = ("#455468", "#334051", "#202833")
SLATE = ("#717B7C", "#565F61", "#383E41")
STEEL = ("#8E9A9C", "#5D676A", "#363C40")
RED = ("#DB5A68", "#AA3547", "#6A2032")
BLUE = ("#5F89C4", "#3A5C92", "#223C64")
NEEDLE = ("#B94354", "#9C3044", "#611B2D")
HAIR = ("#1F2328", "#343A41", "#59626B")
CORE, CRACK, SOCKET, INK = "#28313E", "#1F2833", "#23272B", "#15181C"


def rounds(rows, seed=0, n=13, jit=0.03, merge=11.0):
    """A stone turned from rows of (height, half width, front, back), each corner moved a little by chance: a hill, a
    boulder, a belt."""
    rs = np.random.RandomState(seed); P = []
    for j, (z, rx, yf, yb) in enumerate(rows):
        c, r = (yf + yb) / 2, (yb - yf) / 2
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2) * (j > 1)) / n; g = 1 + jit * rs.randn()
            P.append((rx * g * math.sin(a), c - r * g * math.cos(a), z + 0.25 * jit * rs.randn() * (0 < j < len(rows) - 1)))
    return hull(P, merge=merge)


def polished(V, F, metal, d, seed=0):
    """Tones for a smooth turned piece about the axis d: a bright stripe down its lit side, a dark one beneath."""
    x, y = axes(d); V = np.asarray(V); c = V.mean(0); q = V - c; r = np.stack([q @ x, q @ y], 1); r = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
    N = r[:, :1] * x + r[:, 1:] * y; l = N @ unit(0.35, -0.45, 0.8)
    C = ramp(0.5 - 0.5 * l, [(0, metal[0]), (0.28, metal[1]), (0.6, metal[1]), (1, metal[2])])
    g = np.exp(-((N @ unit(0.62, -0.7, 0.35) - 0.86) / 0.07) ** 2)[:, None] * 0.55
    return np.clip(C * (1 - g) + srgb(metal[0]) * 1.25 * g, 0, 1)


def turnedup(b, name, c, d, prof, metal, bone, seg=28):
    V, F = lathe(c, d, prof, seg=seg); b.add(name, (V, F), None, bone, tint=polished(V, F, metal, d), fuse=False, surface="metal")


def band(b, name, c, d, r, h, bone, thick=0.014, metal=STEEL, seg=30):
    """A steel band about the axis d through c, r inside and h high: bevelled edges."""
    p = [(r, -h / 2), (r + thick * 0.55, -h / 2), (r + thick, -h * 0.3), (r + thick, h * 0.3), (r + thick * 0.55, h / 2), (r, h / 2), (r, -h / 2)]
    turnedup(b, name, c, d, p, metal, bone, seg)


def magnet(b, name, p, d, L, r, pole, bone, seed, sunk=0.2):
    """A Mini-Nose turned magnet: a cone of rough stone from p along d, its blunt end a glossy pole."""
    p, d = np.array(p, float), unit(*d); x, y = axes(d); rs = np.random.RandomState(seed); P = []
    for t, g in ((-sunk, 0.94), (0.18, 1.06), (0.62, 0.74)):
        for i in range(9):
            a = 2 * math.pi * (i + 0.5 * (t > 0.1) * (t < 0.5)) / 9; j = 1 + 0.05 * rs.randn(); P.append(p + d * L * (t + 0.02 * rs.randn()) + (x * math.cos(a) + y * math.sin(a)) * r * g * j)
    b.stone(name, hull(P, merge=9), STONE, bone, seed)
    e = r * 0.74
    turnedup(b, name + "pole", p + d * L * 0.6, d, [(0, 0), (e * 0.96, 0), (e * 1.03, L * 0.03), (e * 0.74, L * 0.34), (e * 0.62, L * 0.385), (0, L * 0.4)], RED if pole else BLUE, bone, seg=20)


def tress(b, name, pts, wide, bone, face, f=0.62, strands=9, twist=1.2, n=46, na=54, tones=HAIR, seed=0.0, mirror=False):
    """A thick waved lock: a flattened rope whose surface is ridged in strands that wind slowly round it, dark in the
    furrows and light on the ridges."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.001)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    ph = strands * a[None] + twist * 2 * math.pi * t[:, None] + 0.9 * np.sin(3 * a[None] + 5 * t[:, None] + seed); ridge = 0.5 + 0.5 * np.cos(ph)
    g = (w[:, None] * (0.93 + 0.1 * ridge))[..., None]
    V = (L[:, None] + A[:, None] * np.cos(a)[None, :, None] * g + B[:, None] * np.sin(a)[None, :, None] * g * f).reshape(-1, 3)
    F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(n - 1) for j in range(na)] + [list(range(na))[::-1], [(n - 1) * na + j for j in range(na)]]
    b.add(name, outward((V, F)), None, bone, tint=ramp(ridge.ravel() * 0.85 + 0.12 * np.sin(np.repeat(t, na) * 9), [(0, tones[0]), (0.55, tones[1]), (1, tones[2])]), fuse=False, mirror=mirror, surface="hair")


# ---- the hill it is ----------------------------------------------------------------------------------------------------------
HILL = [(0.085, 0.115, -0.09, 0.12), (0.13, 0.178, -0.15, 0.185), (0.22, 0.212, -0.188, 0.222), (0.34, 0.218, -0.196, 0.225), (0.46, 0.205, -0.186, 0.212), (0.56, 0.184, -0.17, 0.192), (0.65, 0.146, -0.138, 0.16), (0.72, 0.098, -0.086, 0.118), (0.765, 0.045, -0.03, 0.068)]
EYE, NOSE = (0.088, 0.548), (0.452,)


def add_hill(b):
    b.add("core", ell((0, 0.012, 0.38), (0.16, 0.15, 0.25)), CORE, "body")
    tree = b.stone("hill", rounds(HILL, seed=4, n=14, jit=0.028, merge=12), STONE, "body", 4, wild=0.035)
    # the belt of paler stone it sits in, deeper behind than before
    rows = [(0.08, 0.108, -0.085, 0.115), (0.125, 0.184, -0.158, 0.192), (0.21, 0.222, -0.198, 0.234)]
    P = []
    rs = np.random.RandomState(11)
    for j, (z, rx, yf, yb) in enumerate(rows):
        for i in range(15):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / 15; g = 1 + 0.018 * rs.randn(); y = (yf + yb) / 2 - (yb - yf) / 2 * math.cos(a) * g
            P.append((rx * g * math.sin(a), y, z))
            if j == 2:
                P.append((rx * 1.018 * g * math.sin(a), y * 1.012, 0.278 + 0.16 * (y + 0.0)))
    b.stone("belt", hull(P, merge=9), SLATE, "body", 11, wild=0.03)
    f = (0, 1, 0); k = b.k
    for i, P in enumerate(([(-0.1, 0.6), (-0.085, 0.63), (-0.096, 0.655), (-0.07, 0.685)], [(0.135, 0.47), (0.15, 0.44), (0.142, 0.41)], [(0.06, 0.7), (0.085, 0.675), (0.08, 0.645)], [(-0.165, 0.47), (-0.15, 0.435), (-0.16, 0.405)], [(0.112, 0.64), (0.135, 0.62), (0.15, 0.585)])):
        line_on(k, tree, f"crackf{i}", [(x, -0.4, z) for x, z in P], f, 0.0036, CRACK, "body")
    for i, P in enumerate(([(-0.03, 0.72), (0.0, 0.69), (-0.012, 0.655), (0.02, 0.63)], [(0.1, 0.4), (0.075, 0.375), (0.09, 0.345)], [(-0.12, 0.41), (-0.1, 0.38), (-0.115, 0.35)])):
        line_on(k, tree, f"crackb{i}", [(x, 0.5, z) for x, z in P], (0, -1, 0), 0.0036, CRACK, "body")
    return tree


def add_legs(b):
    for s, q in ((1, "R"), (-1, "L")):
        o = 0 if s > 0 else 40
        b.add(f"legcore{q}", tube([(0.105 * s, 0.01, 0.15), (0.118 * s, 0.005, 0.07)], [0.06, 0.055]), CORE, "root")
        b.stone(f"leg{q}", rounds([(0.0, 0.074, -0.082, 0.078), (0.03, 0.079, -0.087, 0.083), (0.13, 0.082, -0.078, 0.09), (0.16, 0.07, -0.06, 0.075)], seed=21 + o, n=11, jit=0.02), STONE2, "root", 21 + o)
        k = b.k
        for p in k.parts[-1:]:
            p["V"] = np.asarray(p["V"]) + np.array([0.122 * s, 0.0, 0.0])
        band(b, f"anklet{q}", (0.122 * s, 0.002, 0.082), (0, 0, 1), 0.077, 0.024, "root")
        b.stone(f"toe{q}", hull([np.array([0.124 * s, 0, 0]) + p for p in np.array([(-0.066, -0.05, 0), (0.066, -0.05, 0), (-0.058, -0.112, 0), (0.05, -0.116, 0), (-0.056, -0.055, 0.05), (0.052, -0.055, 0.052), (-0.044, -0.098, 0.036), (0.04, -0.1, 0.038), (0, -0.124, 0.0), (0, -0.108, 0.034)])], merge=4), SLATE, "root", 25 + o)


STAR = [(0, 1), (72, 1), (144, 0), (216, 0), (288, 0)]          # degrees from straight up toward the front, and red or blue


def add_stars(b, tree):
    """The magnets: a star of five round each shoulder's boulder, and one on the back."""
    for s, q in ((1, "R"), (-1, "L")):
        o = 0 if s > 0 else 40; c = np.array([0.218 * s, 0.012, 0.532])
        b.stone(f"shoulder{q}", boulder(c, (0.082, 0.096, 0.092), seed=31 + o, n=30, square=2.3, jit=0.05), STONE2, "body", 31 + o)
        n = unit(0.86 * s, -0.28, 0.1); up = unit(*(np.array([0, 0, 1.0]) - n * n[2])); fr = np.cross(up, n) * (1 if s > 0 else -1)
        fr = fr if fr[1] < 0 else -fr
        for i, (a, red) in enumerate(STAR):
            t = math.radians(a + 4); w = up * math.cos(t) + fr * math.sin(t); d = unit(*(w + n * (0.5 if a else 0.22)))
            magnet(b, f"mag{q}{i}", c + d * 0.07, d, 0.128, 0.046, red, "body", 33 + i + o)
    c = np.array([0, 0.19, 0.5]); n = unit(0, 1, 0.12); up = unit(0, -0.12, 1); x = np.array([1.0, 0, 0])
    for i, (a, red) in enumerate(((0, 1), (72, 0), (144, 1), (216, 1), (288, 0))):
        t = math.radians(a); w = up * math.cos(t) + x * math.sin(t); d = unit(*(w * 0.7 + n * 0.9))
        p = np.array(tree.ray_cast(Vector(c + w * 0.092 + np.array([0, 0.4, 0])), Vector((0, -1, 0)))[0])
        magnet(b, f"magB{i}", p - d * 0.012, d, 0.116, 0.046, red, "body", 90 + i, sunk=0.35)


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        arm = f"arm{q}"; o = 0 if s > 0 else 40; m = np.array([s, 1, 1.0])
        SH, EL, WR = np.array([0.232, -0.012, 0.42]) * m, np.array([0.302, -0.03, 0.3]) * m, np.array([0.322, -0.062, 0.14]) * m
        b.add(f"armcore{q}", tube([SH, EL, WR], [0.052, 0.052, 0.05]), CORE, arm)
        d = unit(*(EL - SH))
        turnedup(b, f"collar{q}", SH - d * 0.022, d, [(0.045, 0), (0.07, 0.0), (0.08, 0.014), (0.08, 0.05), (0.07, 0.062), (0.045, 0.062), (0.045, 0)], STEEL, arm)
        # the forearm: one great boulder, broad at the elbow, with a steel band below its middle
        e = unit(*(WR - EL)); x, y = axes(e); rs = np.random.RandomState(51 + o); P = []
        for t, r in ((-0.44, 0.048), (-0.3, 0.076), (0.0, 0.094), (0.45, 0.098), (0.85, 0.089), (1.08, 0.066)):
            for i in range(11):
                a = 2 * math.pi * (i + 0.5 * (rs.rand() > 0.5)) / 11; g = r * (1 + 0.035 * rs.randn()); P.append(EL + (WR - EL) * t + (x * math.cos(a) + y * math.sin(a)) * g)
        tree = b.stone(f"forearm{q}", hull(P, merge=11), STONE, arm, 51 + o, wild=0.035)
        band(b, f"armband{q}", EL + (WR - EL) * 0.55, e, 0.094, 0.034, arm)
        line_on(b.k, tree, f"crackarm{q}", [(0.33 * s, -0.4, 0.36), (0.318 * s, -0.4, 0.33), (0.335 * s, -0.4, 0.3), (0.322 * s, -0.4, 0.275)], (0, 1, 0), 0.0036, CRACK, arm)
        # the fist: a slab of a palm, four knuckles forward and a thumb inside
        F0 = WR + e * 0.052
        b.stone(f"palm{q}", block(F0, (0.066, 0.06, 0.04), rot=(-8, 0, 0), seed=61 + o, cham=0.36), STONE2, arm, 61 + o)
        for i in range(4):
            c = F0 + np.array([(0.05 - 0.033 * i) * s, -0.052 - 0.007 * math.sin(i * 1.4 + 0.3), -0.012])
            b.stone(f"knuckle{q}{i}", block(c, (0.0185, 0.025, 0.03), rot=(14, 0, 0), seed=64 + i + o, cham=0.38, jit=0.04), SLATE, arm, 64 + i + o)
        b.stone(f"thumb{q}", block(F0 + np.array([-0.064 * s, -0.036, 0.026]), (0.02, 0.026, 0.034), rot=(10, 16 * s, 0), seed=70 + o, cham=0.38), SLATE, arm, 70 + o)


def add_face(b, tree):
    k = b.k; z = NOSE[0]
    for s, q in ((1, "R"), (-1, "L")):
        n = unit(0.36 * s, -1, 0.1); p = np.array(tree.ray_cast(Vector((EYE[0] * s, -0.5, EYE[1])), Vector((0, 1, 0)))[0])
        k.add(f"socket{q}", ell(p + np.array([0, 0.0145, 0.0]), (0.056, 0.026, 0.047), rot=(-6, 0, 18 * s)), SOCKET, "body")
        m = np.array([s, 1, 1.0])
        # the brow: a slab of stone that comes down over the eye toward the nose
        O = [(0.024, -0.222, 0.545), (0.024, -0.2, 0.584), (0.034, -0.15, 0.592), (0.062, -0.234, 0.556), (0.07, -0.218, 0.606), (0.08, -0.15, 0.622), (0.116, -0.222, 0.574), (0.128, -0.196, 0.628), (0.125, -0.13, 0.634), (0.158, -0.178, 0.584), (0.163, -0.152, 0.616), (0.155, -0.11, 0.6), (0.09, -0.16, 0.566), (0.04, -0.16, 0.555)]
        b.stone(f"brow{q}", hull([np.array(v) * m for v in O], merge=5), STONE, "body", 81 + (s < 0) * 40, wild=0.03)
    # the nose: a steel drum with a round stone in its end
    d = unit(0, -1, -0.02); c = np.array([0, -0.15, z])
    turnedup(b, "drum", c, d, [(0, 0), (0.077, 0), (0.075, 0.115), (0.0, 0.115)], ("#79848A", "#4D565B", "#2E3438"), "body", seg=34)
    turnedup(b, "drumrim", c + d * 0.1, d, [(0, 0), (0.081, 0.0), (0.086, 0.008), (0.086, 0.036), (0.08, 0.045), (0, 0.045)], STEEL, "body", seg=34)
    V, F = ell(c + d * 0.158, (0.078, 0.066, 0.078), sub=4); l = unit(*(np.array([0.3, -0.5, 0.75]))); u = (V - V.mean(0)) / 0.078
    C = ramp(0.5 - 0.5 * (u @ l), [(0, "#64799A"), (0.35, "#4A5E79"), (0.7, "#37475E"), (1, "#26313F")]); g = smoothstep(0.32, 0.2, np.linalg.norm(u - unit(0.12, -0.8, 0.52), axis=1))[:, None]; C = C * (1 - g) + srgb("#8DA3BE") * g
    b.add("noseball", (V, F), None, "body", tint=C, fuse=False, surface="metal")
    for s in (1, -1):
        b.stone(f"lug{s}", block((0.078 * s, -0.205, z - 0.012), (0.018, 0.032, 0.03), seed=88 + s, cham=0.3, jit=0.03), SLATE, "body", 88 + s)
    # the needle: the red cap drawn out, cut like a gem, leaning back and to its right
    P = [(-0.012, -0.196, 0.592), (0.012, -0.196, 0.592), (-0.07, -0.098, 0.768), (0.088, -0.092, 0.784), (0.004, -0.168, 0.752), (0.022, -0.118, 0.815), (0.02, 0.02, 0.76), (0.0, -0.05, 0.68), (0.07, 0.055, 0.902)]
    V, F = hull(P, merge=0.5); C = faced(V, F, NEEDLE, 5, wild=0.03, at=(0.52, 0.12))
    b.add("needle", (V, F), None, "body", tint=C, fuse=False, surface="metal")


def add_moustache(b):
    """Two great locks from under the nose, down past the belt and out, their ends turned up; and the points that part
    from them."""
    for s, q in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); face = np.array([0.35 * s, -1, 0.15])
        P = [np.array(p) * m for p in ((0.006, -0.236, 0.392), (0.075, -0.252, 0.372), (0.142, -0.26, 0.292), (0.185, -0.262, 0.19), (0.252, -0.262, 0.118), (0.342, -0.258, 0.083), (0.42, -0.25, 0.1), (0.47, -0.24, 0.162))]
        W = [0.03, 0.064, 0.077, 0.079, 0.066, 0.046, 0.026, 0.0012]
        tress(b, f"tache{q}", P, W, "body", face, f=0.6, seed=0.7 * (s > 0), strands=10)
        L = spline(P, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); w = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 8), W)
        for i, (j, side, ln, r, out_) in enumerate(((8, 1, 0.075, 0.02, 0.55), (17, 1, 0.08, 0.021, 0.5), (26, 1, 0.08, 0.021, 0.5), (35, 1, 0.075, 0.02, 0.5), (44, 1, 0.065, 0.017, 0.5), (12, -1, 0.07, 0.019, 0.45), (22, -1, 0.085, 0.022, 0.42), (31, -1, 0.09, 0.023, 0.4), (39, -1, 0.085, 0.021, 0.36), (47, -1, 0.075, 0.018, 0.34), (28, 0, 0.09, 0.02, 0.0), (15, 0, 0.09, 0.02, 0.0))):
            t = T[j]; o = np.cross(t, unit(*face)); o = o * np.sign(o[2] + 1e-9) * (side if side else 1)
            root = L[j] + o * w[j] * 0.62 * abs(side) + (unit(*face) * w[j] * 0.5 if side == 0 else 0)
            d = unit(*(t + o * out_ * abs(side) + (unit(*face) * 0.12 if side == 0 else 0)))
            curl = np.array([0, 0, 0.16]) * ln * (1 if side >= 0 else 0.1)
            b.add(f"wisp{q}{i}", lick([root - d * ln * 0.25, root + d * ln * 0.25, root + d * ln * 0.7, root + d * ln * 1.15 + curl], [r * 0.7, r, r * 0.7, 0.0015], face, 0.7), HAIR[1 if i % 3 else 2], "body", fuse=False, surface="hair")


def look(u, v):
    """A yellow lamp of an eye, white-hot at its heart."""
    C = np.tile(srgb("#FFD23A"), (len(u), 1))
    C[np.hypot(u, v) > 0.8] = srgb("#E0A018")
    C[np.hypot((u + 0.05) / 0.34, (v + 0.12) / 0.42) < 1] = srgb("#FFF3A8")
    return C


# the open eye: round below, its top cut along the brow, down toward the nose
CUT = [(-0.95, -0.12), (-0.5, 0.1), (0.0, 0.32), (0.5, 0.54), (0.9, 0.7), (1.0, 0.2), (0.86, -0.38), (0.5, -0.82), (0.0, -0.98), (-0.5, -0.84), (-0.84, -0.5)]


def lodestarch(src, out):
    k = Kit(src, coat="shell"); b = Golem(k)
    tree = add_hill(b)
    add_legs(b)
    add_stars(b, tree)
    add_arms(b)
    add_face(b, tree)
    add_moustache(b)
    b.build(voxel=0.0085, smooth=3, band=0.004, wband=0.03)
    P = k.surfaces[k.name][0]; E = []
    for s in (1, -1):
        n = unit(0.3 * s, -1, 0.08); near = P[np.hypot(P[:, 0] - EYE[0] * s, P[:, 2] - EYE[1] + 0.006) < 0.012]; y = near[:, 1].min()
        E.append((steady(k, (EYE[0] * s, y, EYE[1] - 0.006), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0365, 0.0345), CUT, look, SOCKET, INK if state == "Fierce" else "#E8B428", rimwide=1.0, shut=0.98, line=0.2, rings=30, segs=96))
    k.export(out)


if __name__ == "__main__":
    lodestarch(*args())
