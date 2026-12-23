# Corvicapo (No. 2430 of our own, grown from Honchkrow) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/corvicapo.py -- <the export's Corvicapo.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2430-Corvicapo.jpg): Honchkrow grown old and great: its crest a real
# hat now, black, broad in the brim, pinched in the crown, with a white band and feathers stuck in it; a heavy grey
# hooked beak, a narrow brown eye under a white brow; a white beard falling in locks from its cheeks down its breast to a
# point; a coat's stand-up collar and from it a cape of black feathers, row on row over the shoulders, going over into
# long folded wings that shine teal and plum; short grey legs on heavy taloned feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, unit, spline, outward, on_ell, sibling, args

gl = sibling("glacirune")
Bird, vane, cast, ramp = gl.Bird, gl.vane, gl.cast, gl.ramp
nt = sibling("noctaugur")                                 # a feather laid on a folded wing
lock = sibling("lancerow").lock
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
ease_wings = sibling("ocellwing").ease_wings

BODY, THIGH, NAVY, BLACK, TEAL, PLUM = "#242739", "#1D2033", "#1B2039", "#131727", "#1F3345", "#332A44"
HAT, HATDK, BAND, COLLAR, COLLARIN = "#2A2D3C", "#191B29", "#E9EDF2", "#181A2B", "#0F111D"
WHITE, WHITE2, WHITE3 = "#EEF1F6", "#D5D8E6", "#AFB0C6"
BEAK, BEAKDK, LEG, CLAW, INK, IRIS = "#6A6A72", "#45444F", "#54545C", "#2C2C38", "#0E0F1A", "#B98A7C"

H, HR = np.array([0, -0.092, 0.722]), np.array([0.108, 0.108, 0.092])


def add_body(b):
    b.add("belly", ell((0, 0.02, 0.36), (0.168, 0.165, 0.178), rot=(-14, 0, 0)), BODY, "body")
    b.add("breast", ell((0, -0.045, 0.485), (0.155, 0.145, 0.15)), BODY, "body")
    b.add("yoke", ell((0, 0.012, 0.585), (0.222, 0.162, 0.088), rot=(-10, 0, 0)), NAVY, "body")
    b.add("rump", ell((0, 0.14, 0.3), (0.105, 0.105, 0.1), rot=(-30, 0, 0)), BODY, "tail")
    b.add("neck", tube([(0, -0.03, 0.6), (0, -0.07, 0.68)], [0.105, 0.098]), NAVY, "head")
    b.add("head", ell(H, HR), HATDK, "head")
    b.add("thigh", ell((0.084, 0.0, 0.225), (0.074, 0.085, 0.092)), THIGH, "leg{s}", mirror=True)


def add_legs(b):
    for i in range(8):                                    # the thigh's ragged cuff
        q = 2 * math.pi * i / 8 + 0.2; o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.088, -0.002, 0.168]) + o * 0.042, (o[0] * 0.2, o[1] * 0.2, -1), 0.062, 0.05, 0.026, up=o, flick=0.05), (THIGH, BLACK)[i % 2], "leg{s}", fuse=False, mirror=True)
    A = np.array([0.096, 0.004, 0.05]); st = dict(fuse=False, mirror=True)
    b.add("shank", outward(tube([(0.088, 0.0, 0.175), (0.092, 0.01, 0.11), A, A - (0, 0.01, 0.012)], [0.028, 0.0255, 0.031, 0.03], seg=12)), LEG, "leg{s}", surface="scales", **st)
    for i, z in enumerate((0.085, 0.112, 0.136)):
        c = np.array([0.0915, 0.007, z]); b.add(f"scute{i}", outward(tube([c + (x, -0.0245 + 9 * x * x, 0) for x in (-0.02, 0, 0.02)], [0.0045, 0.0065, 0.0045], seg=6, per=3)), "#6B6B73", "leg{s}", surface="scales", **st)
    for i, (a, L) in enumerate(((-36, 0.092), (0, 0.108), (36, 0.092), (180, 0.058))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [A + d * 0.008 - (0, 0, 0.012), A + d * (0.01 + L * 0.5) + (0, 0, -0.012), A + d * (0.01 + L) - (0, 0, 0.0265)]
        b.add(f"toe{i}", outward(tube(P, [0.027, 0.0255, 0.0225], seg=12, per=4)), LEG, "leg{s}", surface="scales", **st)
        c = P[2] + d * 0.014 + (0, 0, 0.006)
        b.add(f"claw{i}", outward(tube([c, c + d * 0.03 + (0, 0, 0.004), c + d * 0.055 - (0, 0, 0.0275)], [0.0185, 0.0145, 0.002], seg=8, per=4)), CLAW, "leg{s}", surface="shell", **st)


# ---- the folded wings: a shield from the shoulder down and back, feathers laid on it ------------------------------------
AX, FORE = unit(0, 0.56, -0.83), unit(0, -0.83, -0.56)
SH, LONG = np.array([0, -0.03, 0.605]), 0.63


def shield(u, v, off=0.0):
    w = np.interp(u, [0, 0.08, 0.2, 0.36, 0.52, 0.7, 0.86, 0.95, 1.0], [0.07, 0.11, 0.148, 0.165, 0.158, 0.125, 0.08, 0.05, 0.025])
    mid = np.interp(u, [0, 0.2, 0.42, 0.7, 1.0], [0.0, 0.012, 0.012, -0.006, -0.03])
    x = np.interp(u, [0, 0.12, 0.3, 0.5, 0.75, 1.0], [0.172, 0.222, 0.256, 0.264, 0.25, 0.222])
    x = x - 0.075 * np.abs(v) ** 2.2 * np.interp(u, [0, 0.5, 1], [0.8, 1, 0.35]) + off
    return SH + AX * (u * LONG)[..., None] + FORE * (mid + v * w)[..., None] + np.array([1.0, 0, 0]) * x[..., None]
nt.shield = shield


def sheen(base):
    """A feather of one colour, its shaft a light line, one half darker, its root in shade."""
    def f(u, s):
        t = (u - u.min()) / max(float(np.ptp(u)), 1e-6)
        return np.tile(srgb(base), (len(u), 1)) * ((1.0 - 0.32 * (s > 0.2) + 0.3 * (np.abs(s) < 0.1)) * (0.72 + 0.4 * t))[:, None]
    f.bars = ()
    return f


def add_wings(b):
    b.add("wingcore", ell(SH + AX * 0.24 + np.array([0.176, 0, 0]), (0.056, 0.125, 0.185), rot=(34, 0, 0)), BLACK, "wing{s}", mirror=True)
    m = 8
    for i in range(m):                                    # the hand's long feathers, the hindmost longest
        v = -0.88 + 1.76 * i / (m - 1)
        nt.quill(b, v, 0.2, 0.36, 1.0 - 0.38 * ((v + 0.88) / 1.76) ** 1.3, 0.002 + 0.0022 * (i % 2), sheen((NAVY, BLACK, PLUM)[i % 3]), tip=0.24, nu=13, thick=0.011)
    m = 6
    for i in range(m):
        v = -0.84 + 1.68 * i / (m - 1)
        nt.quill(b, v, 0.27, 0.24, 0.66 - 0.05 * v, 0.0105 + 0.0024 * (i % 2), sheen((TEAL, PLUM)[i % 2]), tip=0.26, nu=12, thick=0.011)
    m = 5
    for i in range(m):
        v = -0.8 + 1.6 * i / (m - 1)
        nt.quill(b, v, 0.31, 0.1, 0.46 - 0.03 * v, 0.0195 + 0.0024 * (i % 2), sheen((TEAL, NAVY, PLUM)[i % 3]), tip=0.28, nu=11, thick=0.011)


def add_cape(b, tree):
    """The cape: rows of broad feathers from the collar over both shoulders and all across the back."""
    n = 0
    for r, (z, a0, count, L, w, tones) in enumerate(((0.545, 47, 15, 0.15, 0.098, (NAVY, PLUM, BLACK, TEAL)), (0.592, 45, 14, 0.135, 0.09, (BLACK, TEAL, NAVY, PLUM)), (0.632, 48, 12, 0.115, 0.078, (NAVY, BLACK)))):
        for i in range(count):
            a = a0 + (360 - 2 * a0) * i / (count - 1); wob = 0.008 * math.sin(i * 2.3 + r)
            p, nr = cast(tree, a, z + wob, 0.01)
            if p is None:
                continue
            o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); d = unit(*(o * 0.42 + (0, 0, -1.0)))
            d = unit(*(d - nr * min(nr @ d, 0) * 1.0)); up = unit(*(o + (0, 0, 0.35)))
            Q = [p - d * L * 0.3 + up * 0.002, p + d * L * 0.15 + up * (0.012 + 0.004 * (i % 2)), p + d * L * 0.6 + up * 0.012, p + d * L + up * 0.012]
            S = spline(Q, n=8); W = np.interp(np.linspace(0, 1, 8), [0, 0.3, 0.6, 0.85, 1], [0.6, 1, 0.95, 0.55, 0.05]) * w / 2
            shp, f, g, s = vane(S, W, W, up, 0.02)
            C = np.tile(srgb(tones[(i * 3 + r) % len(tones)]), (len(f), 1)) * ((1 - 0.3 * (g > 0.5) + 0.35 * (np.abs(g) < 0.1)) * (0.75 + 0.4 * f))[:, None]
            b.add(f"cape{n}", shp, None, "body", tint=C, fuse=False); n += 1


def add_collar(b):
    """The coat's collar, open in front, standing behind the head and folding out at its corners."""
    nu, nv = 41, 7
    def at(u, v, off=0.0):
        a = np.radians(44 + 272 * u); e = np.abs(2 * u - 1) ** 6                     # 1 at the two front corners
        r = 0.122 + (0.058 + 0.028 * e) * v ** 1.2 + off
        z = 0.632 + (0.118 + 0.012 * e) * v + 0.02 * np.cos(a) * (1 - v)
        return np.stack([1.06 * r * np.sin(a), -0.052 - r * np.cos(a) * 0.98 + 0.01 * v, z], -1)
    V, F = sheet(at, nu, nv, 0.014); P = np.array(V); half = len(P) // 2
    c = np.array([0, -0.052]); r0 = np.linalg.norm(P[:half, :2] - c, axis=1).mean(); r1 = np.linalg.norm(P[half:, :2] - c, axis=1).mean()
    v = np.tile(np.linspace(0, 1, nv), nu); edge = np.tile(srgb("#2B2F49"), (nu * nv, 1)); A = np.where((v > 0.9)[:, None], edge, srgb(COLLAR)); B = np.tile(srgb(COLLARIN), (nu * nv, 1))
    b.add("collar", outward((V, F)), None, "body", tint=np.vstack([A, B] if r0 > r1 else [B, A]), fuse=False, surface="cloth")


def add_beard(b):
    """Locks from the cheeks down the breast, each row over the next, over a white mass; it ends in one long point."""
    b.add("beardcore", ell((0, -0.15, 0.565), (0.1, 0.058, 0.1), rot=(-8, 0, 0)), WHITE3, "head")
    b.add("beardlow", ell((0, -0.172, 0.462), (0.062, 0.03, 0.08), rot=(4, 0, 0)), WHITE3, "body")
    C = np.array([0, -0.02, 0]); n = 0
    def fall(a, z, L, w, tone, lift, bone, sway=0.0, r=(0.152, 0.17)):
        nonlocal n
        q = math.radians(a); o = np.array([math.sin(q) * 0.86, -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0])
        R = r[0] + lift; g = -a / 90 * 0.3
        P = [C + o * (R - 0.014) + (0, 0, z + 0.02), C + o * (R + 0.012) + s * L * (0.1 * g + sway * 0.7) + (0, 0, z - L * 0.24), C + o * (R + 0.013) + s * L * (0.35 * g - sway * 0.6) + (0, 0, z - L * 0.52), C + o * (R + 0.012) + s * L * (0.7 * g - sway * 0.2) + (0, 0, z - L * 0.78), C + o * (R + 0.02) + s * L * (1.0 * g + sway) + (0, 0, z - L)]
        b.add(f"beard{n}", lick(P, [w * 0.7, w, w * 0.78, w * 0.4, 0.0015], o, 0.6), tone, bone, fuse=False); n += 1
    for i, (a, L) in enumerate(((-36, 0.16), (36, 0.17), (-24, 0.2), (23, 0.19), (-11, 0.225), (12, 0.235), (1, 0.27))):
        fall(a, 0.53, L, 0.029, (WHITE2, WHITE, WHITE3)[i % 3] if i < 6 else WHITE, 0.012 + 0.003 * i, "body", 0.08 * (-1) ** i)
    for i, a in enumerate((-54, -42, -29, -17, -5, 8, 19, 31, 43, 55)):
        fall(a, 0.592, 0.2 - 0.0007 * abs(a) + 0.02 * (i % 2), 0.0285, (WHITE, WHITE3, WHITE2, WHITE)[i % 4], 0.026 + 0.005 * (i % 2), "body", 0.1 * (-1) ** i)
    for i, a in enumerate((-66, -53, -40, -28, -15, -3, 10, 23, 36, 48, 62)):
        fall(a, 0.648, 0.175 + 0.022 * (i % 2), 0.0275, (WHITE2, WHITE, WHITE)[i % 3], 0.026 + 0.006 * (i % 2), "head", -0.11 * (-1) ** i, r=(0.156, 0))
    # the cheeks: tufts that sweep back from the eye
    for i, (y, z, d, L, w, t) in enumerate((((-0.135), 0.7, (0.75, 0.35, -0.5), 0.12, 0.026, WHITE), (-0.115, 0.722, (0.6, 0.75, -0.05), 0.11, 0.021, WHITE2), (-0.108, 0.738, (0.45, 0.85, 0.3), 0.085, 0.015, WHITE), (-0.15, 0.672, (0.7, 0.05, -0.8), 0.11, 0.028, WHITE2))):
        p = np.array([0.083, y, z]); d = unit(*d); o = unit(0.9, -0.3, 0.1)
        b.add(f"cheek{i}", lick([p - d * 0.02, p + d * L * 0.3 + o * 0.008, p + d * L * 0.7 + o * 0.006, p + d * L + o * 0.014], [w * 0.7, w, w * 0.66, 0.002], o, 0.5), t, "head", fuse=False, mirror=True)


def add_beak(b):
    P = [H + p for p in ((0, -0.066, 0.0), (0, -0.115, 0.012), (0, -0.165, -0.002), (0, -0.196, -0.036), (0, -0.196, -0.078))]
    V, F = tube(P, [0.048, 0.044, 0.034, 0.018, 0.003], seg=16, per=5); V = V * (0.84, 1, 1)
    L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); under = (V[:, 2] - L[j][:, 2]) < -0.016
    C = ramp(j / (len(L) - 1), [(0, BEAKDK), (0.25, BEAK), (0.7, BEAK), (1, BEAKDK)]); C[under & (j < 24)] = srgb(BEAKDK)
    b.add("beak", outward((V, F)), None, "head", tint=C, fuse=False, surface="shell")
    V, F = tube([H + p for p in ((0, -0.055, -0.036), (0, -0.108, -0.037), (0, -0.152, -0.05))], [0.034, 0.026, 0.008], seg=12, per=4)
    b.add("lowbeak", outward((V, F)), BEAKDK, "head", fuse=False, surface="shell")
    b.add("mouthline", outward(tube([H + p for p in ((0.043, -0.062, -0.028), (0.036, -0.105, -0.0245), (0.024, -0.145, -0.032))], [0.004, 0.0045, 0.003], seg=6, per=3)), INK, "head", fuse=False, mirror=True)
    b.add("nostril", outward(ell(H + (0.0335, -0.108, 0.025), (0.004, 0.011, 0.005), rot=(-8, 0, 14), sub=2)), INK, "head", fuse=False, mirror=True)
    # the white brow, low over the eye down to the beak
    B = [H + p for p in ((0.026, -0.1, 0.014), (0.056, -0.096, 0.036), (0.088, -0.068, 0.052), (0.116, -0.025, 0.056))]
    b.add("brow", lick(B, [0.01, 0.0145, 0.0125, 0.002], (0.3, -0.2, 1), 0.7), "#C9CBDA", "head", fuse=False, mirror=True)


# ---- the hat ---------------------------------------------------------------------------------------------------------------
HAT0 = np.array([0, -0.072, 0.79])


def worn(V):
    """The hat's own places (its brim level about nought) set on the head: up on +X, its front lifted a little."""
    a, c = math.radians(-7.5), math.radians(-3.5)
    V = np.asarray(V, float); x, y, z = V[..., 0], V[..., 1], V[..., 2]
    y, z = y * math.cos(c) - z * math.sin(c), y * math.sin(c) + z * math.cos(c)
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    return np.stack([x, y, z], -1) + HAT0


def add_hat(b):
    def brim(u, v):
        t = 2 * np.pi * u + np.pi / 2; r = 0.085 + 0.175 * v
        x, y = 0.98 * r * np.cos(t), 1.0 * r * np.sin(t)
        z = 0.03 * (np.abs(x) / 0.255) ** 2.2 - 0.018 * np.clip(-y / 0.255, 0, 1) ** 2 * v + 0.004 * np.sin(3 * t + 0.5) * v
        return np.stack([x, y, z], -1)
    V, F = sheet(brim, 65, 9, 0.02); top = V[:len(V) // 2]; low = V[len(V) // 2:]
    a, c = (srgb(HAT), srgb(HATDK)) if top[:, 2].mean() > low[:, 2].mean() else (srgb(HATDK), srgb(HAT))
    b.add("brim", outward((worn(V), F)), None, "head", tint=np.vstack([np.tile(a, (len(top), 1)), np.tile(c, (len(low), 1))]), fuse=False, surface="cloth")
    b.add("brimedge", outward((lambda q: (worn(q[0]), q[1]))(tube([brim(np.array(u), np.array(1.0)) for u in np.linspace(0, 1, 49)], [0.0125] * 49, seg=8, per=1))), "#343849", "head", fuse=False, surface="cloth")
    # the crown: narrowing upward, pinched down its middle and at its front
    nu, prof = 48, [(0.112, -0.012), (0.111, 0.03), (0.106, 0.07), (0.099, 0.108), (0.091, 0.132), (0.074, 0.147), (0.045, 0.15), (0.0, 0.149)]
    R = spline([(r, h, 0) for r, h in prof], n=26)[:, :2]; V = []
    for r, h in R:
        for t in np.linspace(0, 2 * math.pi, nu, endpoint=False):
            x, y = r * math.cos(t) * 0.94, r * math.sin(t) * 1.08; k = np.clip(h / 0.15, 0, 1) ** 3
            V.append((x * (1 - 0.16 * k * max(-math.sin(t), 0)), y, h - k * (0.034 * math.exp(-(x / 0.026) ** 2) + 0.01 * (y / 0.1)) + 0.0))
    V = worn(np.array(V)); m = len(R); F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(m - 1) for j in range(nu)] + [list(range(nu))[::-1]] + [[(m - 1) * nu + j for j in range(nu)]]
    b.add("crown", outward((V, F)), HAT, "head", fuse=False, surface="cloth")
    def ring(u, v):
        t = 2 * np.pi * u + np.pi / 2; h = 0.012 + 0.042 * v; r = np.interp(h, [-0.012, 0.03, 0.07], [0.112, 0.111, 0.106]) + 0.005
        return worn(np.stack([r * np.cos(t) * 0.94, r * np.sin(t) * 1.08, h], -1))
    b.add("band", outward(sheet(ring, 49, 3, 0.009)), BAND, "head", fuse=False, surface="cloth")
    # feathers stuck in the band on its +X side: dark ones standing, white ones under them
    for i, (p, d, L, w, c) in enumerate((((0.1, 0.0, 0.03), (0.42, 0.42, 0.9), 0.175, 0.05, NAVY), ((0.103, -0.022, 0.03), (0.2, 0.16, 1.0), 0.13, 0.046, "#262B45"), ((0.1, 0.02, 0.026), (0.62, 0.72, 0.62), 0.155, 0.044, BLACK),
                                         ((0.108, -0.04, 0.02), (0.42, 0.28, 0.72), 0.1, 0.036, WHITE), ((0.11, -0.022, 0.014), (0.6, 0.55, 0.42), 0.1, 0.034, WHITE2))):
        p, d = np.array(p), unit(*d); n = unit(0.75, -0.62, 0.05); s = unit(*np.cross(n, d))
        L0 = spline([p, p + d * L * 0.35 + n * 0.01, p + d * L * 0.7 + n * 0.012 + s * 0.004, p + d * L], n=9)
        W = np.interp(np.linspace(0, 1, 9), [0, 0.3, 0.65, 0.88, 1], [0.35, 0.9, 1, 0.55, 0.05]) * w / 2
        shp, f, g, sd = vane(worn(L0 + n * 0.004 * i), W, W, n, 0.015)
        b.add(f"plume{i}", shp, None, "head", tint=np.tile(srgb(c), (len(f), 1)) * (1 - 0.18 * (g > 0.5) + 0.25 * (np.abs(g) < 0.1) * (i < 3))[:, None], fuse=False)


def add_tail(b):
    d0, e = unit(0.12, 0.55, -0.82), unit(1, -0.1, 0.1)
    for i in (0, 6, 1, 5, 2, 4, 3):
        q = math.radians(-36 + 12 * i); d = unit(*(d0 * math.cos(q) + e * math.sin(q)))
        o = np.array([0.004, 0.172, 0.31]); L = 0.315 - 0.012 * abs(i - 3)
        t = np.array([0, 0.2, 0.45, 0.7, 0.85, 0.93, 0.98, 1.0]); w = 0.04 * np.array([0.55, 0.75, 0.95, 1, 0.9, 0.66, 0.36, 0.08])
        shp, f, g, s = vane([o + d * L * x + np.array([0, 0.03, 0.0]) * x * x + np.array([0, 0.007, 0.004]) * (3 - abs(i - 3)) for x in t], w, w, (0.05, 0.84, 0.54), 0.018)
        b.add(f"tail{i}", shp, None, "tail", tint=np.tile(srgb((NAVY, TEAL, BLACK, PLUM)[i % 4]), (len(f), 1)) * ((1 - 0.3 * (g > 0.5) + 0.35 * (np.abs(g) < 0.1)) * (0.7 + 0.45 * f))[:, None], fuse=False)


EYE = [(-1.0, -0.62), (-0.6, -0.12), (-0.05, 0.24), (0.5, 0.5), (1.0, 0.62), (0.95, 0.05), (0.55, -0.55), (0.0, -0.86), (-0.55, -0.9)]


def look(u, v):
    q = np.hypot((u + 0.06) / 0.72, (v + 0.14) / 0.72)
    c = np.tile(srgb("#E6D3C8"), (len(u), 1)); c[q < 1] = srgb(IRIS); c[q < 0.42] = srgb(INK)
    c[np.hypot((u + 0.26) / 0.15, (v - 0.02) / 0.17) < 1] = 1
    return c


def corvicapo(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0078)
    add_legs(b); add_wings(b); add_cape(b, tree); add_collar(b); add_beard(b); add_beak(b); add_hat(b); add_tail(b)
    b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.04)
    ease_wings(k, 0.6)
    E = []
    for s in (1, -1):
        n = unit(0.68 * s, -0.73, 0.02); p = on_ell(H, HR, unit(0.66 * s, -0.72, 0.13))[0]
        E.append((steady(k, p, n, reach=0.0025), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.037, 0.031), EYE, look, HATDK, INK if st in ("Open", "Fierce") else "#C9CBDA", rimwide=1.22, line=0.24))
    k.export(out)


if __name__ == "__main__":
    corvicapo(*args())
