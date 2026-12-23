# Tobosar (Carpathia No. 10223) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/tobosar.py -- <the export's Tobosar.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10223-Tobosar.jpg) and its brief (CP-dex-4b-towns-more.md, 223): the
# drummer as a wrestler of clay: shoulders that slope from the ears to two great caps of muscle, a deep breast in two
# plates, arms that swell and narrow to a rope cuff and end in fists like drumsticks' heads, each with the flat it strikes
# with; a small head sunk between them, all brow and jaw, two fangs up from the lower lip, horns of knotted rope; the big
# drum at its belly, pale skin in a studded hoop, held by two ropes over a blue sash with a red zigzag; under the sash a
# skirt of ribbons, and three long ones flying from each wrist; thick bent legs with rope at the ankles, broad bare feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, smoothstep, tri, unit, spline, outward, lathe, ribbon, torus, sibling, args

ct = sibling("cartitel")
nv, mi, ly, lu, ie, mu, Pic = ct.nv, ct.mi, ct.ly, ct.lu, ct.ie, ct.mu, ct.Pic
Fur, Frame, loft, mix, tint, build = nv.Fur, nv.Frame, nv.loft, nv.mix, nv.tint, nv.build

SKIN, SKIND, SKINL, LINE = "#CDAE86", "#A5826C", "#E2C9A2", "#5A3B31"
HEAD, HEADD, HEADL, HOOP, HOOPD, STUD = "#F2E7C6", "#D3BE96", "#FFFBEA", "#B08D70", "#6B4A3A", "#C9A98A"
BLUE, BLUED, RED, REDD, YELLOW, YELLOWD = "#4A7DBE", "#2F5688", "#C8413E", "#8E2B31", "#DDB03E", "#A67A26"
ROPE, ROPEL, ROPED, INK = "#AE8F70", "#CDB08E", "#6F523F", "#241713"

# Skeleton: body (0, 0, 0.62), arms (+-0.36, 0, 0.86), head (0, -0.08, 0.96), legs (+-0.17, 0, 0.42).
VOXEL, SMOOTH, ARM = 0.0109, 3, 0.5
PX = Pic(0.0015, 525, 930, yaw=0)
R_, FACE = np.array(Pic.R), -np.array(Pic.A)
CY = 0.02
WAIST = [(0.352, 0.15, 0.13), (0.385, 0.215, 0.178), (0.435, 0.25, 0.205), (0.555, 0.258, 0.21), (0.675, 0.266, 0.208), (0.78, 0.3, 0.212), (0.87, 0.322, 0.206), (0.945, 0.27, 0.172), (1.0, 0.17, 0.135)]
DRUM = np.array([0.016, -0.235, 0.57])


def share_of(side):
    return lambda V, side=side: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


LIMB = {"R": [(672, 305, 0.262), (734, 326, 0.394), (770, 384, 0.44), (808, 428, 0.468), (840, 470, 0.492), (856, 502, 0.503), (844, 534, 0.502), (824, 558, 0.492)], "L": [(382, 305, -0.262), (336, 332, -0.368), (316, 384, -0.39), (294, 422, -0.402), (266, 468, -0.418), (246, 502, -0.426), (226, 536, -0.432), (207, 562, -0.436)]}
GIRTH = {"R": [0.112, 0.131, 0.099, 0.108, 0.084, 0.095, 0.081, 0.06], "L": [0.112, 0.127, 0.094, 0.101, 0.078, 0.087, 0.073, 0.055]}
FLAT = {"R": unit(-0.42, -0.82, -0.36), "L": unit(-0.22, -0.84, -0.4)}
FIST = {"R": (PX.mid_(778, 634, 0.482), 0.126), "L": (PX.mid_(164, 610, -0.45), 0.118)}


def add_body(k):
    k.add("trunk", loft([((0, CY, z), a, b, b) for z, a, b in WAIST], (0, 1, 0), sq=2.15, seg=38), SKIN, "body")
    k.add("neck", tube([(0, 0.0, 0.93), (0.004, -0.045, 1.02)], [0.15, 0.115], seg=22), SKIN, "head")
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"slope{side}", tube([(0.06 * s, 0.03, 1.02), (0.15 * s, 0.03, 0.985), (0.26 * s, 0.025, 0.93)], [0.095, 0.1, 0.09], seg=22), SKIN, "body")
        Q = [PX.mid_(*p) for p in LIMB[side]]; k.add(f"limb{side}", tube(Q, GIRTH[side], seg=26, per=7), SKIN, f"arm{side}")
        c, r = FIST[side]; w = unit(*(c - Q[-1])); n = FLAT[side]                                                    # the fist: a ball with a flat to strike with
        def ball(V, n=n): h = V @ n; return V - np.outer(np.maximum(h - 0.74, 0) * 0.86, n)
        k.add(f"fist{side}", ell(c, (1, 1, 1), deform=lambda V, r=r, ball=ball: ball(V) * r, sub=4), SKIN, f"arm{side}"); k.add(f"wrist{side}", tube([Q[-1], c], [0.06, 0.07], seg=18), SKIN, f"arm{side}")
    k.add("pec", ell((0.142, -0.135, 0.79), (0.165, 0.085, 0.108), rot=(-10, 4, 16)), SKIN, "body", mirror=True)
    for s, side, T, heel, toe in ((1, "R", [(612, 655, 0.15), (668, 738, 0.236), (692, 800, 0.27), (706, 862, 0.282)], (0.286, 0.085), (0.312, -0.11)), (-1, "L", [(425, 665, -0.142), (380, 745, -0.2), (368, 800, -0.216), (372, 850, -0.22)], (-0.214, -0.08), (-0.252, -0.272))):
        Q = [PX.mid_(*p) for p in T]; k.add(f"leg{side}", loft([(Q[0], 0.14, 0.145, 0.145), (Q[1], 0.126, 0.13, 0.13), (Q[2], 0.1, 0.1, 0.102), (Q[3], 0.08, 0.082, 0.08)], (0, 1, 0), seg=28), SKIN, f"leg{side}")
        kn = Q[1] * 0.55 + Q[2] * 0.45; k.add(f"knee{side}", ell(kn + FACE * 0.05, (0.066, 0.062, 0.058)), SKIN, f"leg{side}"); foot(k, side, heel, toe)


def foot(k, side, heel, toe, w=0.19, h=0.095):
    """A broad bare foot flat on the ground, three round toes."""
    a, b = np.array([*heel, 0.0]), np.array([*toe, 0.0]); L = np.linalg.norm(b - a); f = (b - a) / L; s = np.array([-f[1], f[0], 0]); up = np.array([0, 0, 1.0]); at = lambda u, x, z: a + f * L * u + s * w * x + up * z * h
    k.add(f"instep{side}", loft([(at(0.0, 0, 0.5), w * 0.36, h * 0.48, h * 0.56), (at(0.34, 0, 0.5), w * 0.44, h * 0.49, h * 0.6), (at(0.7, 0, 0.42), w * 0.48, h * 0.41, h * 0.46)], (0, 0, 1), side=tuple(s)), SKIN, f"leg{side}")
    for i, x in enumerate((-0.33, 0.0, 0.33)): k.add(f"toe{side}{i}", ell(at(0.86 - 0.3 * x * x, x, 0.42), (w * 0.2, L * 0.25, h * 0.41), rot=(0, 0, math.degrees(math.atan2(f[0], -f[1])))), SKIN, f"leg{side}")
    for i, x in enumerate((-0.17, 0.17)): k.add(f"toeline{side}{i}", tube([at(u, x, z) for u, z in ((0.72, 0.9), (0.9, 0.76), (1.03, 0.5), (1.05, 0.2))], [0.0015, 0.0045, 0.0045, 0.002], seg=6, per=4), LINE, f"leg{side}", fuse=False)


def twine(k, name, P, r, bone, share=None, closed=False, pitch=3.4, seg=11, knob=False, colours=(ROPE, ROPEL, ROPED)):
    """A twisted rope: three strands that turn about the line, dark between them. r: one thickness or one at each point."""
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0), axis=1).sum(); g = float(np.mean(r)); n = max(int(L / (g * 0.8)), 8); Q = spline(P, closed=closed, per=24); q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]) if closed else Q, axis=0), axis=1))]); Q = np.vstack([Q, Q[:1]]) if closed else Q
    s = np.linspace(0, q[-1], n, endpoint=not closed); Q = np.stack([np.interp(s, q, Q[:, i]) for i in range(3)], 1); T = (np.roll(Q, -1, 0) - np.roll(Q, 1, 0)) if closed else np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(n, r)
    a = unit(*np.cross(T[0], (0.31, 0.2, 0.93))); A = np.zeros_like(Q)
    for i in range(n): a = unit(*(a - T[i] * (a @ T[i]))); A[i] = a
    B = np.cross(T, A); t = np.linspace(0, 2 * math.pi, seg, endpoint=False); turns = max(1, round(q[-1] / (g * pitch) / 3)) if closed else q[-1] / (g * pitch) / 3; ph = 3 * (t[None] - 2 * math.pi * turns * (s / q[-1])[:, None]); w = np.cos(ph); G = R[:, None] * (1 + 0.13 * w)
    V = (Q[:, None] + A[:, None] * (G * np.cos(t))[..., None] + B[:, None] * (G * np.sin(t))[..., None]).reshape(-1, 3); w = w.ravel(); C = mix(mix(np.tile(srgb(colours[0]), (len(V), 1)), colours[2], smoothstep(-0.45, -0.95, w)), colours[1], smoothstep(0.5, 1.0, w) * 0.7)
    F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j] for i in range(n if closed else n - 1) for j in range(seg)]
    if not closed: F += [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    tint(k, name, outward((V, F)), C, bone, share=share, surface="wood")
    if knob: k.add(name + "end", outward(ell(Q[-1], tuple([R[-1] * 1.12] * 3), sub=3)), colours[1], bone, fuse=False, surface="wood")


# ==== the head ===================================================================================================================
def head_frame(k):
    return Frame(k, (0.012, -0.085, 1.045), 0.142, yaw=9, pitch=0)


def add_head(k, F):
    F.add("skull", ell((0, 0.05, 0.12), (0.95, 0.92, 0.72)), SKIN); F.add("jaw", ell((0, -0.42, -0.42), (0.92, 0.72, 0.46)), SKIN); F.add("lip", ell((0, -0.82, -0.44), (0.7, 0.36, 0.23)), SKIN)
    F.add("muzzle", ell((0, -0.72, -0.05), (0.6, 0.36, 0.28)), SKIN); F.add("nose", ell((0, -1.0, 0.02), (0.27, 0.15, 0.13)), SKIN); F.add("bridge", tube([(0, -0.8, 0.34), (0, -0.96, 0.12)], [0.16, 0.15], seg=14), SKIN)
    for s in (1, -1):
        F.add(f"brow{s}", tube([(0.08 * s, -0.93, 0.27), (0.3 * s, -0.92, 0.38), (0.56 * s, -0.78, 0.53), (0.78 * s, -0.5, 0.56)], [0.1, 0.13, 0.13, 0.07], seg=14, per=5), SKIN)
        F.add(f"nostril{s}", outward(ell((0.11 * s, -1.125, 0.0), (0.045, 0.03, 0.028), rot=(0, 24 * s, 0), sub=2)), LINE, fuse=False)

        # horns of rope: one long one bent outward, one up, one low
        for i, (L, r) in enumerate((([(0.6, 0.1, 0.6), (0.76, 0.06, 0.92), (1.05, 0.0, 1.12), (1.42, -0.06, 1.12)], (0.15, 0.15, 0.142, 0.13)), ([(0.5, 0.0, 0.66), (0.47, -0.04, 1.0), (0.56, -0.08, 1.32)], (0.125, 0.12, 0.11)), ([(0.74, 0.12, 0.62), (1.06, 0.14, 0.66), (1.34, 0.12, 0.84)], (0.125, 0.12, 0.11)))):
            twine(k, f"horn{s}{i}", [F.at((x * s, y, z)) for x, y, z in L], [q * F.g * 1.12 for q in r], "head", knob=True, pitch=2.6)


# ==== the drum ======================================================================================================================
def add_drum(k):
    """The skin, a little domed and catching the light, in its hoop with the tacks round it; behind it the drum's blue shell."""
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]); a = math.radians(11); n = np.array([math.sin(a), -math.cos(a), 0]); X = np.array([math.cos(a), math.sin(a), 0]); put = lambda V: DRUM + V[:, :1] * X * 1.05 + V[:, 1:2] * Z * 1.05 + V[:, 2:] * n; N = 60; t = np.linspace(0, 2 * math.pi, N, endpoint=False)
    def turned(name, pro, colour):
        V = np.vstack([np.stack([np.cos(t) * r, np.sin(t) * r, np.full(N, h)], 1) for r, h in pro]); F = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(pro) - 1) for j in range(N)] + [list(range(N))[::-1], [(len(pro) - 1) * N + j for j in range(N)]]
        q = np.hypot(V[:, 0], V[:, 1]); tint(k, name, outward((put(V), F)), colour(V, q), "body", surface="shell")
    base = lambda c, V: np.tile(srgb(c), (len(V), 1))
    turned("shell", [(0.2, -0.13), (0.214, -0.06), (0.216, 0.0), (0.214, 0.02)], lambda V, q: mix(base(BLUE, V), RED, 0.0 * q))
    turned("hoop", [(0.205, -0.006), (0.226, -0.004), (0.23, 0.004), (0.23, 0.034), (0.225, 0.042), (0.207, 0.044), (0.202, 0.036)], lambda V, q: mix(base(HOOP, V), HOOPD, (V[:, 2] < 0.0) * 0.9 + (q < 0.206) * 0.7))
    def face(V, q):
        C = mix(base(HEAD, V), HEADD, smoothstep(0.17, 0.2, q) * 0.9); C = mix(C, HEADL, smoothstep(0.075, 0.0, np.abs(np.arctan2(V[:, 1], V[:, 0]) - 2.35) - 0.42) * smoothstep(0.012, 0.004, np.abs(q - 0.158)))
        C = mix(C, HEADL, smoothstep(0.06, 0.0, np.abs(np.arctan2(V[:, 1], V[:, 0]) + 0.72) - 0.3) * smoothstep(0.009, 0.003, np.abs(q - 0.162))); return mix(C, HEADD, 0.5 * smoothstep(-0.04, -0.2, V[:, 1] - 0.5 * V[:, 0]) * smoothstep(0.08, 0.16, q))
    turned("drumskin", [(0.204, 0.03), (0.2, 0.038), (0.192, 0.045)] + [(0.186 - i * 0.0085, 0.045 + 0.011 * math.sin(math.pi / 2 * (i + 1) / 21)) for i in range(0, 21, 2)], face)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16; p = put(np.array([[math.cos(a) * 0.23, math.sin(a) * 0.23, 0.02]]))[0]; d = X * math.cos(a) + Z * math.sin(a); k.add(f"tack{i}", outward(ell(p, (1, 1, 1), sub=2, deform=lambda V, d=d: V @ np.stack([np.cross(d, n) * 0.0165, n * 0.0145, d * 0.0125]))), STUD, "body", fuse=False, surface="metal")


SASH = (0.43, 0.645)
def round_waist(t, z, o=0.0):
    a, b = [np.interp(z, [q[0] for q in WAIST], [q[i] for q in WAIST]) for i in (1, 2)]; n = 2.0 / 2.15; c, s = np.cos(t), np.sin(t)
    return np.stack([(a + o) * np.sign(s) * np.abs(s) ** n, CY - (b + o) * np.sign(c) * np.abs(c) ** n, np.asarray(z) + 0 * t], -1)


def add_sash(k):
    lo, hi = SASH; at = lambda u, v: round_waist(v * 2 * math.pi, lo + (hi - lo) * u, 0.013); V, F = sheet(at, 6, 72, 0.014); tint(k, "sash", outward((V, F)), mix(np.tile(srgb(BLUE), (len(V), 1)), BLUED, smoothstep(lo + 0.05, lo, V[:, 2]) * 0.7), "body", surface="cloth")
    n = 13; m = n * 8 + 1; k.add("zigzag", outward(sheet(lambda u, v: round_waist(v * 2 * math.pi, 0.5 * (lo + hi) + 0.058 * tri(v * n) + 0.062 * (u - 0.5), 0.022), 3, m, 0.008)), RED, "body", fuse=False, surface="cloth")
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False); twine(k, "strap0", round_waist(t, hi, 0.018), 0.0135, "body", closed=True); twine(k, "strap1", round_waist(t, lo, 0.02), 0.0145, "body", closed=True)


def add_ribbons(k, tree):
    c = ((BLUE, BLUED), (RED, REDD), (YELLOW, YELLOWD)); rs = np.random.RandomState(5); n = 25                       # the skirt
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n; z = SASH[0] - 0.004 - 0.07 * math.exp(-((min(t, 2 * math.pi - t)) / 0.62) ** 2); l = rs.uniform(0.125, 0.155); out = unit(math.sin(t), -math.cos(t), 0); e = np.array([-out[1], out[0], 0]); p = round_waist(np.array(t), max(z, 0.41), 0.016); p[2] = z; sw = rs.uniform(-0.008, 0.008)
        L = [p, p + out * 0.026 + e * sw * 0.4 - (0, 0, l * 0.36), p + out * 0.042 - e * sw * 0.5 - (0, 0, l * 0.7), p + out * 0.048 + e * sw - (0, 0, l)]; g = 0.0
        for j in range(4):                                                                   # over the thighs, not into them
            h = tree.ray_cast(Vector(L[j] + out * 0.4), Vector(-out), 0.4)
            if h[0] is not None: g = max(g, float((np.array(h[0]) - L[j]) @ out) + 0.012)
            L[j] = L[j] + out * g
        k.add(f"skirt{i}", outward(ribbon(L, [0.045, 0.045, 0.045, 0.045], thick=0.0095, face=out, per=3)), c[i % 3][0], "body", fuse=False, surface="cloth")
    fly = {"R": [([(862, 590), (858, 650), (836, 720), (828, 780), (838, 822)], 0, 0.036), ([(868, 588), (884, 650), (872, 730), (866, 790), (884, 850)], 1, 0.038), ([(874, 584), (900, 640), (912, 700), (926, 752), (960, 790)], 2, 0.034)],
           "L": [([(246, 600), (236, 660), (204, 712), (186, 762), (192, 818)], 1, 0.036), ([(252, 598), (252, 660), (240, 720), (248, 770), (272, 800)], 2, 0.034), ([(258, 594), (278, 650), (274, 704), (262, 754), (286, 806)], 0, 0.034)]}
    for side, L in fly.items():
        x0 = 0.5 if side == "R" else -0.4
        for i, (P, j, w) in enumerate(L):
            k.add(f"fly{side}{i}", outward(ribbon([PX.mid_(x, y, x0) + Pic.A * (0.02 * i + 0.012 * q) for q, (x, y) in enumerate(P)], [w * 0.8, w, w, w, w * 0.96], thick=0.01, twist=[0, 24, -26, 22, -14], per=6)), c[j][0], f"arm{side}", fuse=False, surface="cloth"); k.parts[-1]["share"] = share_of(side)


def add_ropes(k):
    for side in "RL":
        c, r = FIST[side]; Q = [PX.mid_(*p) for p in LIMB[side]]; w = unit(*(c - Q[-1])); u = unit(*np.cross(w, (0.2, 0.1, 1))); v = np.cross(w, u); ring = lambda p, g: [p + (u * math.cos(a) + v * math.sin(a)) * g for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; o = Q[-1]
        for i, (h, g) in enumerate(((-0.014, 0.077), (0.016, 0.08))): twine(k, f"cuff{side}{i}", ring(o + w * h, g), 0.0175, f"arm{side}", share=share_of(side), closed=True)
        V, F = tube([o + w * 0.022, o + w * 0.034, o + w * 0.056, o + w * 0.062], [0.07, 0.088, 0.09, 0.078], seg=32, per=2); k.add(f"band{side}", outward((V, F)), RED if side == "R" else BLUE, f"arm{side}", fuse=False, surface="cloth"); k.parts[-1]["share"] = share_of(side)
        q = PX.mid_(*((706, 862, 0.282) if side == "R" else (372, 850, -0.22))); t = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        for i, (h, g) in enumerate(((0.012, 0.088), (0.044, 0.09))): twine(k, f"anklet{side}{i}", [q + (math.cos(a) * g, math.sin(a) * g, h + 0.006 * math.sin(a + i)) for a in t], 0.0165, f"leg{side}", closed=True)


# ==== colour ========================================================================================================================
def skin(F):
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); hd = np.linalg.norm(q, axis=1) < 1.6
        C = mix(C, SKIND, 0.6 * smoothstep(0.42, 0.3, z) * smoothstep(0.3, 0.2, np.abs(x)) * smoothstep(0.1, 0.2, z)); C = mix(C, SKIND, 0.45 * smoothstep(0.07, 0.2, y)); C = mix(C, SKIND, (np.linalg.norm(q, axis=1) < 1.12) * smoothstep(-0.62, -0.86, q[:, 2]) * 0.8)
        C = mix(C, SKIND, hd * smoothstep(0.1, 0.0, np.abs(q[:, 2] - 0.3 - 0.33 * (np.abs(q[:, 0]) - 0.3))) * (np.abs(q[:, 0]) < 0.75) * (q[:, 1] < -0.5) * 0.4)
        for side, s in (("R", 1), ("L", -1)):                                                 # the flat of the fist
            c, r = FIST[side]; n = FLAT[side]; v = (P - c) / r; h = v @ n; g = np.linalg.norm(v - np.outer(h, n), axis=1); on = (np.linalg.norm(v, axis=1) < 1.2) & (h > 0.5); C = mix(C, SKIND, on * smoothstep(0.67, 0.64, g))
            C = mix(C, SKINL, (np.linalg.norm(v, axis=1) < 1.2) * smoothstep(0.26, 0.14, np.linalg.norm((v - unit(-0.1, -0.55, 0.85)) * (0.8, 0.8, 1.2), axis=1)) * 0.8)
        return C
    return colour


def flats(k):
    """The line round the flat of each fist."""
    for side in "RL":
        c, r = FIST[side]; k.add(f"flat{side}", outward(torus(c + FLAT[side] * r * 0.762, FLAT[side], r * 0.655, r * 0.034, seg=44, rseg=6)), LINE, f"arm{side}", fuse=False); k.parts[-1]["share"] = share_of(side)


def add_lines(k, F, tree):
    def ink(n, pts, bone, r=0.0055, share=None):
        m = len(pts); nv.drawn(k, tree, PX, n, pts, [r * 0.3] + [r] * (m - 2) + [r * 0.3], LINE, bone, share=share)
    ink("breast", [(470, 346), (464, 372), (466, 398)], "body"); ink("pecR", [(520, 404), (580, 412), (636, 400), (668, 378)], "body"); ink("pecL", [(360, 392), (352, 420), (372, 434)], "body"); ink("collar", [(388, 306), (430, 320), (476, 330)], "body", 0.0045); ink("collar2", [(512, 326), (570, 306), (628, 300)], "body", 0.0045)
    flats(k)
    for n, pts in (("deltoidR", [(646, 336), (668, 366), (712, 378), (760, 372), (792, 346)]), ("deltoidR2", [(648, 292), (668, 274), (690, 266)]), ("bicepsR", [(764, 446), (782, 456), (800, 452)]), ("foreR", [(806, 470), (830, 462), (850, 474)])): ink(n, pts, "armR", share=share_of("R"))
    for n, pts in (("deltoidL", [(290, 372), (320, 378), (344, 360), (362, 330)]), ("foreL", [(262, 452), (286, 470), (312, 466)])): ink(n, pts, "armL", share=share_of("L"))
    ink("kneeR", [(640, 760), (656, 800), (692, 808), (718, 786)], "legR", 0.005); ink("kneeL", [(300, 768), (312, 790), (342, 796)], "legL", 0.005)
    for s in (1, -1):                                                                        # the fangs, up out of the lip near its corners
        b = ie.cast(tree, F, 0.5 * s, -0.27, d=(0.25 * s, -1, 0)); d = F.way((0.1 * s, -0.1, 1)); k.add(f"fang{s}", outward(tube([b - d * 0.012, b + d * 0.002, b + d * 0.018, b + d * 0.036], [0.013, 0.0135, 0.0095, 0.0015], seg=12)), "#FBF7EA", "head", fuse=False, surface="shell")
    # mouth: the lip shut over it, turned down at its ends
    P = [ie.cast(tree, F, x, z, d=(0.5 * x, -1, 0)) for x, _, z in spline([(x, 0, z) for x, z in ((-0.78, -0.3), (-0.55, -0.24), (-0.25, -0.2), (0, -0.19), (0.25, -0.2), (0.55, -0.24), (0.78, -0.3))], per=4)]; n = len(P)
    k.add("mouth", tube(P, [0.0052 * min(1, 0.4 + 0.3 * min(i, n - 1 - i)) for i in range(n)], seg=6, per=1), LINE, "head", fuse=False); k.add("liplow", tube([ie.cast(tree, F, x, z) for x, z in ((-0.14, -0.44), (0, -0.46), (0.14, -0.44))], [0.0015, 0.004, 0.0015], seg=6), LINE, "head", fuse=False)


EYE = [(-1.0, -0.42), (-0.5, 0.0), (0.1, 0.4), (0.68, 0.72), (1.0, 0.62), (1.02, -0.05), (0.76, -0.66), (0.12, -0.92), (-0.58, -0.84)]


def scowl(u, v):
    c = np.tile(srgb("#FBF8F2"), (len(u), 1)); c[np.hypot((u + 0.04) / 0.5, (v + 0.12) / 0.66) < 1] = srgb("#3A221C"); c[np.hypot((u + 0.04) / 0.3, (v + 0.1) / 0.42) < 1] = srgb("#120908"); c[np.hypot((u + 0.2) / 0.17, (v - 0.1) / 0.2) < 1] = (1, 1, 1); return c


def tobosar(src, out):
    k = Kit(src, coat="skin")
    add_body(k); F = head_frame(k); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    every, k.parts = k.parts, [p for p in k.parts if p["bone"] in ("body", "legR", "legL")]; hips = Fur(k, VOXEL, SMOOTH, 1).tree; k.parts = every
    add_lines(k, F, tree); add_drum(k); add_sash(k); add_ropes(k); add_ribbons(k, hips)
    k.weigh = ct.hold
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.034)
    lu.eyes(k, F, (0.39, -0.94, 0.19), (0.4, -0.92, 0.04), (0.265, 0.25), EYE, scowl, SKIN, INK, rim=INK, rimwide=1.18, line=0.2, lift=0.005)
    k.export(out)


if __name__ == "__main__":
    tobosar(*args())
