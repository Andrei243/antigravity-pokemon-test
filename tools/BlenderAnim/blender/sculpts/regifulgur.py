# Regifulgur (No. 2894 of our own, grown from Regieleki) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regifulgur.py -- <the export's Regifulgur.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2894-Regifulgur.jpg) and its three views: Regieleki's core of current
# walled in black armour and stood on two legs: a glowing yellow heart seen through the windows of a black hull, a dome of
# a head with a dark face in it on which its dots have become a cross of lights, shoulders like boulders, forearms each
# bound by two thick grey bands, fingers with lit tips; and what a player must see first, the ring of current doubled
# into two, crossed round the whole body like an orrery's, a line of light running in each.
# The lit dots are its eyes (regimonolith.py's lamps). For others: plate (armour with a bevelled light edge toned by the
# way it looks), orbit (a great ring of metal with light in its grooves).
# Joints: body (0, 0, 0.45), head (0, -0.02, 0.59), arm (0.17, 0, 0.53), leg (0.09, 0, 0.26).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, lathe, loop, hull, srgb, unit, axes, spline, outward, boxy, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
mo = sibling("regimonolith"); lamps, block = mo.lamps, mo.block
loft = sibling("gulpereel").loft
cutout = sibling("totemsight").cutout
lit = sibling("excavabbit").lit

BLACK = ("#0D0D0E", "#1B1B1D", "#38383C")
COAL = ("#131314", "#262628", "#47474C")
GREY = ("#2A2A2E", "#47474D", "#6C6C74")
RING = ("#33312C", "#565349", "#827E70")
FRAME = "#141416"
YELLOW, ORANGE, PALE, GLOW = "#FFD83C", "#F0A821", "#FFF4B0", "#FFD040"
DOT, HEART, DIM, HOT = "#FFD640", "#FFFBE0", "#5A4A18", "#FFA81E"


def plate(b, name, shape, bone, tones=BLACK, mirror=False, way=(0.3, -0.45, 0.84), surface="metal"):
    V, F = shape; b.add(name, (V, F), None, bone, tint=lit(V, F, tones, way), fuse=False, mirror=mirror, surface=surface)


def light(b, name, shape, bone, colour=YELLOW, mirror=False):
    b.add(name, shape, colour, bone, fuse=False, glow=GLOW, mirror=mirror, surface="metal")


def seam(b, name, pts, r, bone, mirror=False, closed=False, colour=YELLOW):
    """A line of light in a groove."""
    light(b, name, loop(pts, r, seg=6, per=2) if closed else outward(tube(pts, [r] * len(pts), seg=6, per=3)), bone, colour, mirror)


def band(b, name, c, d, rows, bone, tones=GREY, seg=28, mirror=False):
    """A solid of turning with hard edges, each corner twice, so that its bevels stay crisp: rows (radius, along d)."""
    V, F = lathe(c, d, rows, seg=seg); V = np.asarray(V); P, G, C = [], [], []; col = [srgb(t) for t in tones]; w = unit(0.3, -0.45, 0.84); a = unit(*d)
    for f in F:                                                       # flat along the axis, round about it: a tone by each corner's own way
        n = sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)); n = n / max(np.linalg.norm(n), 1e-12); k = n @ a; i0 = len(P); G.append(list(range(i0, i0 + len(f))))
        for j in f:
            r = V[j] - np.array(c); r = r - a * (r @ a); m = np.linalg.norm(r); q = n if m < 1e-6 or abs(k) > 0.97 else unit(*(r / m * math.sqrt(max(1 - k * k, 0)) + a * k)); t = q @ w
            P.append(V[j]); C.append(col[1] + (col[2] - col[1]) * np.clip((t - 0.2) / 0.6, 0, 1) if t > 0 else col[1] + (col[0] - col[1]) * np.clip(-t / 0.7, 0, 1))
    b.add(name, (np.array(P), G), None, bone, tint=np.array(C), fuse=False, mirror=mirror, surface="metal")


# ==== the heart and the hull ======================================================================================================
C, R = np.array([0.0, -0.002, 0.425]), np.array([0.166, 0.152, 0.166])
px = lambda X, Y: ((X - 277) * 0.0015, (525 - Y) * 0.0015)                 # the sheet's front view (a corner at 15, 130)


def front(x, z, l):
    """The heart's face, by x and height, lifted along its own normal."""
    x, z, l = (np.asarray(q, float) for q in (x, z, l)); u, w = x / R[0], (z - C[2]) / R[2]; g = np.sqrt(np.clip(1 - u * u - w * w, 0.02, 1)); P = np.stack([x, C[1] - R[1] * g, z], -1); n = np.stack([u / R[0], -g / R[1], w / R[2]], -1)
    return P + n / np.linalg.norm(n, axis=-1, keepdims=True) * l[..., None]


def shell(az0, az1, el0, el1, lift, thick=0.02, nu=25, nv=13, c=C, r=R):
    """Armour over the heart between two bearings from straight ahead (toward +X) and two heights in degrees (functions of the bearing's share)."""
    f = lambda q, u: q(u) if callable(q) else np.full_like(u, float(q))
    def at(u, v):
        a = np.radians(az0 + (az1 - az0) * u); e0, e1 = f(el0, u), f(el1, u); e = np.radians(e0 + (e1 - e0) * v); d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1); n = d / r; n = n / np.linalg.norm(n, axis=-1, keepdims=True); return c + d * r + n * lift
    return outward(sheet(at, nu, nv, thick))


def add_core(b):
    b.add("pelvis", ell((0, 0.0, 0.285), (0.105, 0.09, 0.06), deform=boxy(2.6)), FRAME, "body"); b.add("spine", ell((0, 0.03, 0.44), (0.12, 0.09, 0.14)), FRAME, "body"); b.add("neck", ell((0, -0.01, 0.57), (0.1, 0.09, 0.05)), FRAME, "body")
    b.add("face", ell(FC, FR), "#0F0F11", "head")
    V, F = ell(C, R, sub=4); q = (V - C) / R; C_ = ramp(np.hypot(q[:, 0] * 0.9, (q[:, 2] + 0.15) * 1.05), [(0.0, "#FFF08A"), (0.35, "#FFE255"), (0.75, YELLOW), (1.0, ORANGE)])
    b.add("heart", outward((V, F)), None, "body", tint=C_, fuse=False, glow=GLOW, surface="metal")
    # the current that crawls over it
    for i, P in enumerate(([(195, 200), (203, 215), (199, 228), (210, 240)], [(330, 180), (324, 196), (336, 206), (330, 222)], [(225, 282), (236, 290), (232, 304), (244, 316)], [(300, 292), (312, 300), (308, 312), (322, 318)], [(262, 268), (272, 276), (268, 288)], [(340, 205), (352, 212), (356, 224)])):
        L = [front(*[np.array(v) for v in px(*p)], np.array(0.001)) for p in P]; light(b, f"arc{i}", outward(tube(L, [0.0022] * len(L), seg=5, per=1)), "body", PALE)


def add_hull(b):
    # the back and the flanks, one great shell a side and a round lid behind
    for s in (1, -1):
        plate(b, f"flank{s}", shell(58 * s, 182 * s, lambda u: -46 + 31 * u ** 1.4, lambda u: 48 + 14 * u, 0.016, 0.026, nu=29), "body", COAL)
        seam(b, f"flankline{s}", [np.array(shell_at(58 * s, e, 0.02)) for e in np.linspace(-44, 46, 7)], 0.0042, "body")
        plate(b, f"rib{s}", cutout(front, [px(*(p if s > 0 else (554 - p[0], p[1]))) for p in ((348, 172), (356, 172), (372, 215), (371, 262), (356, 312), (347, 312), (361, 262), (362, 215))], 0.007, 0.012, 0.03), "body")
    band(b, "lid", (0, 0.143, 0.466), (0, 1, 0.05), [(0, 0.0), (0.098, 0.0), (0.104, 0.012), (0.095, 0.024), (0.084, 0.024), (0.08, 0.017), (0, 0.03)], "body", COAL)
    light(b, "backlight", shell(116, 244, -36, -19, 0.019, 0.012, nu=31, nv=5), "body", ORANGE)                # and the light that shows under them
    # before: the tab under the collar and the two slanting plates that cross the windows
    tab = [(224, 160), (312, 160), (322, 178), (304, 188), (294, 206), (244, 206), (234, 188), (214, 178)]; plate(b, "tab", cutout(front, [px(*p) for p in tab], 0.026, 0.03, 0.035), "body", COAL)
    plate(b, "strapR", cutout(front, [px(*p) for p in ((290, 232), (309, 210), (340, 232), (380, 240), (402, 238), (402, 276), (372, 280), (338, 268))], 0.021, 0.026, 0.035), "body", COAL)
    plate(b, "strapL", cutout(front, [px(*p) for p in ((160, 252), (210, 228), (228, 244), (236, 262), (200, 284), (180, 300), (160, 292))], 0.017, 0.024, 0.035), "body", COAL)
    band(b, "waist", (0, 0.0, 0.312), (0, 0, 1), [(0, -0.03), (0.118, -0.03), (0.143, -0.012), (0.15, 0.0), (0.15, 0.016), (0.142, 0.024), (0, 0.026)], "body", COAL, seg=36)
    plate(b, "fork", hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.07, -0.108, 0.292), (0.045, -0.1, 0.205), (0.075, -0.06, 0.3), (0.05, 0.02, 0.2), (0.08, 0.06, 0.29), (0.03, -0.112, 0.225))]), "body", COAL)
    for s in (1, -1):
        seam(b, f"hipline{s}", [(0.112 * s, -0.088, 0.29), (0.092 * s, -0.106, 0.25), (0.066 * s, -0.104, 0.212)], 0.0052, "body")


def shell_at(az, el, lift, c=C, r=R):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); n = d / r; return c + d * r + n / np.linalg.norm(n) * lift


# ==== the head: a dome with a dark face in its opening, light behind it =================================================================
HC, HR = np.array([0.0, -0.03, 0.605]), np.array([0.136, 0.136, 0.118])
FC, FR = np.array([0.006, -0.08, 0.597]), np.array([0.104, 0.096, 0.103])


def add_head(b):
    b.add("glowball", outward(ell(HC + (0.02, -0.028, 0.012), (0.099, 0.099, 0.099))), YELLOW, "head", fuse=False, glow=GLOW, surface="metal")
    ax = unit(0.05, -0.9, 0.36); e1 = unit(*np.cross((0, 0, 1.0), ax)); e2 = np.cross(ax, e1)
    def dome(u, v):
        a = 2 * math.pi * u + math.pi / 2; k = np.radians(50 + 118 * v); d = ax * np.cos(k)[..., None] + (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * np.sin(k)[..., None]; return HC + d * HR
    plate(b, "dome", outward(sheet(dome, 49, 12, 0.016)), "head", COAL)
    a = np.linspace(0, 2 * math.pi, 36, endpoint=False); k = math.radians(50); ring = [HC + (ax * math.cos(k) + (e1 * math.cos(q) + e2 * math.sin(q)) * math.sin(k)) * HR * 1.0 for q in a]
    plate(b, "brow", loop(ring, 0.0125, seg=8, per=1), "head", GREY)
    # the cheeks: two plates before the dome's lower edge, a pointed window of light in each
    F_ = lambda x, z, l: on_face(x, z, np.asarray(l) + 0.016)
    for s in (1, -1):
        X = 0.006; O = [(X + 0.05 * s, 0.592), (X + 0.036 * s, 0.538), (X + 0.052 * s, 0.522), (X + 0.082 * s, 0.548), (X + 0.088 * s, 0.592), (X + 0.066 * s, 0.606)]
        plate(b, f"cheek{s}", cutout(F_, O, 0.0, 0.03, 0.03), "head", COAL)
        W = [(X + 0.057 * s, 0.548), (X + 0.056 * s, 0.578), (X + 0.066 * s, 0.587), (X + 0.077 * s, 0.576), (X + 0.072 * s, 0.553)]; seam(b, f"cheekline{s}", [F_(np.array(x), np.array(z), 0.001) for x, z in W], 0.0036, "head", closed=False)
    # the collar the head sits in, tipped forward, a line of light round its inner edge
    c, d = np.array([0, -0.026, 0.548]), unit(0, -0.3, 0.95)
    band(b, "collar", c, d, [(0.1, -0.03), (0.156, -0.03), (0.172, -0.012), (0.174, 0.006), (0.162, 0.024), (0.146, 0.028), (0.13, 0.022), (0.1, 0.02), (0.1, -0.03)], "body", COAL, seg=40)
    p, q = axes(d); seam(b, "collarline", [c + d * 0.0285 + (p * math.cos(t) + q * math.sin(t)) * 0.136 for t in a], 0.0055, "body", closed=True)


def on_face(x, z, l):
    x, z, l = (np.asarray(q, float) for q in (x, z, l)); u, w = (x - FC[0]) / FR[0], (z - FC[2]) / FR[2]; g = np.sqrt(np.clip(1 - u * u - w * w, 0.04, 1)); P = np.stack(np.broadcast_arrays(x, FC[1] - FR[1] * g, z), -1); n = np.stack([u / FR[0], -g / FR[1], w / FR[2]], -1)
    return P + n / np.linalg.norm(n, axis=-1, keepdims=True) * l[..., None]


# ==== the limbs =======================================================================================================================
SH, EL, WR = np.array((0.24, 0.002, 0.56)), np.array((0.296, 0.0, 0.43)), np.array((0.334, -0.048, 0.235))


def add_arms(b):
    A = "arm{s}"; D = unit(*(WR - EL)); m = dict(mirror=True)
    b.add("upper", tube([SH, SH * 0.5 + EL * 0.5 + (0.008, 0, 0), EL], [0.066, 0.06, 0.058], seg=18), FRAME, A, mirror=True); b.add("fore", tube([EL, WR], [0.056, 0.052], seg=18), FRAME, A, mirror=True)
    # the shoulder: a boulder of a plate over a plate, and a lit collar where it meets the hull
    U = unit(0.62, -0.05, 0.62); band(b, "pauldron", SH + U * -0.02, U, [(0, -0.02), (0.104, -0.02), (0.112, -0.006), (0.108, 0.014), (0.092, 0.05), (0.064, 0.076), (0.03, 0.089), (0, 0.092)], A, COAL, seg=30, **m)
    band(b, "pauldronrim", SH + U * -0.034, U, [(0.07, -0.014), (0.112, -0.014), (0.121, -0.004), (0.121, 0.01), (0.112, 0.018), (0.07, 0.018), (0.07, -0.014)], A, GREY, seg=30, **m)
    V = unit(-0.8, 0.0, 0.42); band(b, "gorget", SH + np.array((-0.052, 0.0, 0.032)), V, [(0.05, -0.016), (0.09, -0.016), (0.1, 0.0), (0.09, 0.016), (0.05, 0.016), (0.05, -0.016)], A, COAL, seg=28, **m)
    # the upper arm's sleeves with light between them
    T = unit(*(EL - SH))
    for i, (t, r) in enumerate(((0.42, 0.071), (0.72, 0.068))):
        p = SH + (EL - SH) * t; band(b, f"sleeve{i}", p, T, [(0, -0.017), (r - 0.006, -0.017), (r, -0.011), (r, 0.011), (r - 0.006, 0.017), (0, 0.017)], A, BLACK, seg=24, **m)
        light(b, f"sleevelit{i}", lathe(p + T * 0.0215, T, [(0, -0.006), (r - 0.005, -0.006), (r - 0.005, 0.006), (0, 0.006)], seg=22), A, mirror=True)
    # the elbow's guard, a horn of armour that rises outside the arm
    o = unit(0.9, 0.1, 0.25); g = EL + (0.012, 0.0, -0.022); P = []
    for h, w, y in ((-0.05, 0.05, 0.056), (0.012, 0.056, 0.05), (0.06, 0.05, 0.03), (0.088, 0.046, 0.013)):
        for sy in (1, -1):
            P += [g - D * h + o * w + np.array([0, sy * y * 0.7, 0]), g - D * h + o * (w - 0.026) + np.array([0, sy * y, 0])]
    plate(b, "guard", hull(P, 8.0), A, COAL, mirror=True)
    # the forearm: a drum with two thick bands of grey round it
    L = np.linalg.norm(WR - EL); band(b, "drum", EL, D, [(0, 0.012), (0.066, 0.012), (0.072, 0.02), (0.07, L - 0.02), (0.06, L), (0, L)], A, BLACK, seg=26, **m)
    for i, t in enumerate((0.36, 0.78)):
        band(b, f"band{i}", EL + D * L * t, D, [(0.06, -0.021), (0.088, -0.021), (0.095, -0.013), (0.095, 0.013), (0.088, 0.021), (0.06, 0.021), (0.06, -0.021)], A, GREY, seg=30, **m)
    # the hand: a block of a palm, a thumb and four fingers let down, their tips alight
    f = unit(0.02, -0.12, -1); w = unit(0.25, -1, 0.1); w = unit(*(w - f * (w @ f))); n = np.cross(f, w); n = n * (-1 if n[0] > 0 else 1); H = WR + f * 0.03                     # n toward the body
    plate(b, "palm", block(H, (0.034, 0.044, 0.036), rot=(0, 0, 0), seed=4, jit=0.0, cham=0.3), A, COAL, mirror=True)
    for i, a in enumerate((0.034, 0.012, -0.011, -0.033)):
        p = H + w * a + f * 0.026 - n * 0.012; q1, q2, q3 = p + f * 0.024 - n * 0.004, p + f * 0.05 + n * 0.004, p + f * 0.066 + n * 0.018
        plate(b, f"finger{i}a", outward(tube([p, q1], [0.0125, 0.013], seg=10, per=2)), A, COAL, mirror=True); plate(b, f"finger{i}b", outward(tube([q1 + f * 0.008, q2], [0.0122, 0.0115], seg=10, per=2)), A, BLACK, mirror=True)
        light(b, f"knuckle{i}", outward(ell(q1 + f * 0.004, (0.0118, 0.0118, 0.0118), sub=2)), A, mirror=True); light(b, f"tip{i}", outward(ell(q3 - n * 0.004, (0.0125, 0.0125, 0.014), sub=2)), A, "#FFE468", mirror=True)
    p = H + w * 0.036 + n * 0.022 - f * 0.012; q = p + w * 0.012 + n * 0.012 + f * 0.03; plate(b, "thumb", outward(tube([p, q], [0.0145, 0.0125], seg=10, per=2)), A, COAL, mirror=True); light(b, "thumblit", outward(ell(q + f * 0.008, (0.0115, 0.0115, 0.0115), sub=2)), A, mirror=True); plate(b, "thumbtip", outward(tube([q + f * 0.014, q + f * 0.028], [0.012, 0.0105], seg=10, per=2)), A, BLACK, mirror=True)


def add_legs(b):
    G = "leg{s}"; box = lambda rows, n=3.4: loft([((x, y, z), (1, 0, 0), (0, 1, 0), w, h) for x, y, z, w, h in rows], seg=24, per=3, n=n)
    b.add("legcore", tube([(0.088, 0, 0.27), (0.118, -0.004, 0.16), (0.13, 0.004, 0.07)], [0.056, 0.052, 0.048], seg=16), FRAME, G, mirror=True)
    plate(b, "thigh", box([(0.112, 0.0, 0.16, 0.054, 0.06), (0.106, 0.0, 0.2, 0.07, 0.076), (0.096, 0.0, 0.245, 0.068, 0.074), (0.09, 0.0, 0.272, 0.05, 0.056)]), G, BLACK, mirror=True)
    plate(b, "shin", box([(0.132, 0.002, 0.06, 0.056, 0.06), (0.13, 0.0, 0.09, 0.066, 0.072), (0.126, -0.002, 0.13, 0.069, 0.074), (0.124, -0.002, 0.152, 0.06, 0.064)]), G, COAL, mirror=True)
    plate(b, "knee", hull([(0.12 + x, y, z) for x, y, z in ((-0.032, -0.074, 0.196), (0.032, -0.074, 0.196), (-0.04, -0.082, 0.168), (0.04, -0.082, 0.168), (-0.024, -0.084, 0.136), (0.024, -0.084, 0.136), (-0.022, -0.094, 0.186), (0.022, -0.094, 0.186), (-0.028, -0.1, 0.166), (0.028, -0.1, 0.166), (-0.016, -0.098, 0.146), (0.016, -0.098, 0.146), (0, -0.05, 0.17))], 6.0), G, GREY, mirror=True)
    plate(b, "greave", hull([(0.129 + x, y, z) for x, y, z in ((-0.046, -0.068, 0.126), (0.046, -0.068, 0.126), (-0.05, -0.07, 0.07), (0.05, -0.07, 0.07), (-0.022, -0.086, 0.112), (0.022, -0.086, 0.112), (-0.026, -0.09, 0.066), (0.026, -0.09, 0.066), (0, -0.04, 0.09))], 6.0), G, BLACK, mirror=True)
    band(b, "cuffleg", (0.133, 0.002, 0.056), (0, 0, 1), [(0, -0.012), (0.069, -0.012), (0.075, -0.005), (0.075, 0.007), (0.068, 0.013), (0, 0.013)], G, COAL, seg=24, mirror=True)
    # the boot: a heel, an instep and a toe cap
    plate(b, "heel", hull([(0.136 + x, y, z) for x in (-0.05, 0.05) for y, z in ((0.07, 0.0), (0.07, 0.034), (0.056, 0.05), (-0.02, 0.0), (-0.02, 0.052))], 6.0), G, BLACK, mirror=True)
    plate(b, "instep", hull([(0.139 + x * k, y, z) for x in (-0.058, 0.058) for y, z, k in ((0.03, 0.0, 1), (0.03, 0.05, 0.8), (-0.035, 0.068, 0.72), (-0.085, 0.0, 1.0), (-0.085, 0.045, 0.8), (-0.03, 0.036, 1.02))], 6.0), G, COAL, mirror=True)
    plate(b, "toecap", hull([(0.141 + x * k, y, z) for x in (-0.058, 0.058) for y, z, k in ((-0.07, 0.0, 1.03), (-0.07, 0.03, 1.03), (-0.07, 0.052, 0.72), (-0.118, 0.0, 0.92), (-0.118, 0.022, 0.9), (-0.108, 0.036, 0.66), (-0.132, 0.0, 0.55), (-0.13, 0.018, 0.5))], 6.0), G, BLACK, mirror=True)


# ==== the rings =======================================================================================================================
def orbit(b, name, c, along, across, a, d, w=0.0115, h=0.0135, n=84):
    """A great ring round c: half as long as a along one way and d along the other, its metal square, a line of light
    down each of its faces."""
    c, along, across = np.array(c, float), unit(*along), unit(*across); ax = np.cross(along, across); t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    P = c + along * (a * np.cos(t))[:, None] + across * (d * np.sin(t))[:, None]; T = -along * (a * np.sin(t))[:, None] + across * (d * np.cos(t))[:, None]; T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.cross(T, ax)
    def sweep(sec):
        m = len(sec); V = np.concatenate([[p + o * u + ax * v for u, v in sec] for p, o in zip(P, O)]); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]; return outward((V, F))
    k = 0.3; plate(b, name, sweep([(w, h * (1 - k)), (w * (1 - k), h), (-w * (1 - k), h), (-w, h * (1 - k)), (-w, -h * (1 - k)), (-w * (1 - k), -h), (w * (1 - k), -h), (w, -h * (1 - k))]), "body", RING)
    g = 0.0034; light(b, name + "lita", sweep([(w + 0.0012, g), (-w - 0.0012, g), (-w - 0.0012, -g), (w + 0.0012, -g)]), "body"); light(b, name + "litb", sweep([(g, h + 0.0012), (-g, h + 0.0012), (-g, -h - 0.0012), (g, -h - 0.0012)]), "body")


def regifulgur(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_core(b); add_hull(b); add_head(b); add_arms(b); add_legs(b)
    for s in (1, -1):
        orbit(b, f"orbit{s}", (0.004 * s, -0.004, 0.49), (0.775 * s, 0, 0.63), (0, 1, 0), 0.342 - 0.006 * (s > 0), 0.214 + 0.014 * (s > 0))
    b.build(voxel=0.0085, smooth=3, band=0.004, wband=0.03)
    q = 0.0255; X, Z = FC[0] + 0.002, FC[2] + 0.015
    D = [(0, 0, 1.3)] + [(x * q, 0, 1.0 if abs(x) == 1 else 0.9) for x in (-2, -1, 1, 2)] + [(0, z * q, 1.0 if abs(z) == 1 else 0.9) for z in (-2, -1, 1, 2)] + [(1.32 * q, 1.12 * q, 0.85), (1.2 * q, -1.05 * q, 0.85)]
    spots = []
    for x, z, g in D:
        p = on_face(np.array(X + x), np.array(Z + z), np.array(0.0)); spots.append((p, unit(*(on_face(np.array(X + x), np.array(Z + z), np.array(1.0)) - p)), g))
    k.eye_states(lambda state: lamps(k, state, spots, 0.0098, DOT, HEART, DIM, HOT, "head", Z + 0.001))
    k.export(out)


if __name__ == "__main__":
    regifulgur(*args())
