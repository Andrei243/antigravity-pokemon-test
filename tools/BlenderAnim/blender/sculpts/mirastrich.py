# Mirastrich (No. 2956 of our own, grown from Espathra) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mirastrich.py -- <the export's Mirastrich.glb> <out.glb>
#
# From its drawing: Espathra the ostrich grown into a fairy's: plum over the back, rose and cream on the long neck, folded wings whose
# feathers run from plum through rose and cream to lavender, a train of the same in four falls down to the ground with eyes along its
# hem, long scaled legs with a cuff at the knee; and behind the head the new feature, a full ring of eye feathers, each eye a lit
# target of rose, cream, sky and violet. The ring is set a little larger than drawn and turned some way to the front camera, its
# eyes fewer and larger, so that they are still eyes at the game's size; so is the head, small on its long neck.
# px gives a place from the side view's pixels.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, tri, unit, smoothstep, spline, outward, sibling, args
_gl = sibling("glacirune")
Bird, ramp, vane, cast = _gl.Bird, _gl.ramp, _gl.vane, _gl.cast
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
so = sibling("somnarna")
caster = sibling("cerberhound").caster
states = sibling("raitenko").states

PLUM, PLUMDK, PLUMLT, ROSE, ROSEDK, BLUSH = "#B25E9C", "#85416F", "#CC7DB6", "#E7A0B8", "#CF7F9F", "#EFB9C4"
CREAM, CREAMDK, LAV, LAVDK, LAVLT = "#EADDBA", "#D6C296", "#A698DC", "#7F70BC", "#C3B8EC"
PINK, SKY, VIOLET, BILL, BILLDK, CLAW, INK = "#EC78CE", "#5CCBF2", "#6458D2", "#D79AA4", "#A9707E", "#5B4A60", "#2A1B38"
K = 0.00196
VOXEL = 0.0112
GLOW = (0.8, 0.5, 0.9)


def px(X, Y, x=0.0):
    return np.array([x, (X - 705) * K, (727 - Y) * K])


# --- the body -----------------------------------------------------------------------------------------------------
def add_body(b):
    wide = lambda s, q: (s[0] * (q, 1, 1), s[1])
    b.add("trunk", wide(tube([px(638, 372), px(690, 390), px(742, 405), px(785, 420)], [0.125, 0.165, 0.158, 0.105], seg=30), 1.0), PLUM, "body"); b.add("back", ell(px(715, 365), (0.14, 0.2, 0.12), rot=(-22, 0, 0)), PLUM, "body"); b.add("breast", ell(px(636, 412), (0.122, 0.118, 0.126), rot=(24, 0, 0)), PLUM, "body")
    b.add("neck", tube([px(628, 380), px(592, 340), px(586, 290), px(603, 235), px(616, 190), px(614, 168)], [0.102, 0.08, 0.063, 0.05, 0.045, 0.045], seg=24), ROSE, "head")
    b.add("thigh", tube([px(704, 462, 0.07), px(706, 496, 0.075), px(713, 527, 0.076)], [0.082, 0.066, 0.047], seg=22), ROSE, "leg{s}", mirror=True)
    # the neck: rose, a long cream tongue down its front; it ends over the plum in a torn edge
    X = lambda P: P[:, 1] / K + 705; Y = lambda P: 727 - P[:, 2] / K; ang = lambda P: np.arctan2(P[:, 0], -(P[:, 1] + 0.1))
    line = lambda P: 392 + 0.36 * (585 - X(P)) * -1 - 26 * np.clip(np.abs(P[:, 0]) / 0.1, 0, 1.4) + 9 * tri(ang(P) * 2.2) + 4 * tri(ang(P) * 5.1); up = lambda P: inside(Y(P) - line(P), 3.5) * inside(X(P) - 640 + 0.25 * (Y(P) - 330), 6)
    b.paint(lambda P: up(P) * (Y(P) > 300), ROSE); b.paint(lambda P: (1 - up(P)) * (Y(P) > 318) * (Y(P) < 500) * (X(P) > 560), PLUM, on=["neck", "breast", "trunk"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(Y(P), [165, 220, 280, 340, 385], [0.034, 0.02, 0.032, 0.052, 0.012]) - 0.006 * np.sin(P[:, 2] * 95), 0.007) * inside(P[:, 1] - np.interp(P[:, 2], [0.62, 0.72, 0.85, 0.98, 1.1], [-0.2, -0.23, -0.235, -0.205, -0.17]), 0.012) * up(P), CREAM, on=["neck", "breast"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.05, P[:, 1] - np.interp(P[:, 2], [0.72, 0.85, 0.98, 1.1], [-0.2, -0.225, -0.19, -0.165])) * (P[:, 2] > 0.7), ROSEDK, on=["neck"])
    b.paint(lambda P: 0.6 * smoothstep(0.58, 0.48, P[:, 2]), PLUMDK, on=["trunk", "breast"]); b.paint(lambda P: smoothstep(0.445, 0.415, P[:, 2] + 0.008 * np.sin(np.arctan2(P[:, 1], np.abs(P[:, 0]) - 0.075) * 6)), CREAM, on=["thigh"])


def feather(b, name, L, w, face, stops, bone, thick=0.018, tilt=0.0, round_=True, rim=0.7, mirror=False, n=18, streak=None):
    """A long feather along L: its colours run down it, its edges and its shaft drawn darker; streak: (colour, how many) lines of light in it."""
    P = spline(L, n=n); t = np.linspace(0, 1, n); g = np.interp(t, [0, 0.14, 0.45, 0.74, 0.88, 0.96, 1], [0.42, 0.72, 1.0, 1.0, 0.76, 0.44, 0.06] if round_ else [0.4, 0.8, 1.0, 0.72, 0.42, 0.18, 0.02]) * w / 2
    A = [vane(P, g, g, face, thick, tilt)]; (V, F), a, u, k = A[0]; C = ramp(a + 0.05 * np.abs(u), stops) * np.where(np.abs(u) > 0.5, rim, 1.0)[:, None] * np.where(k < 0, 0.86, 1.0)[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="fur"); return P


def eyespot(b, name, at, a, c, bone, mirror=False, glow=GLOW, deep=0.0, small=False):
    """A lit target on any surface: rose, cream, rose, sky and a violet heart; a its half width, c its half height."""
    for i, (q, col, dy) in enumerate(((1.0, PINK, 0.0), (0.8, "#F6E9C0", -0.03), (0.6, "#E568C6", -0.06), (0.46, SKY, -0.1), (0.26, VIOLET, -0.06))):
        if small and i in (2,):
            continue
        O = [(a * q * math.cos(t) * (1 - 0.18 * math.sin(t) * (i == 0)), c * q * math.sin(t) + c * dy) for t in np.linspace(0, 2 * math.pi, 16 if i < 3 else 12, endpoint=False)]
        V, F = cutout(at, O, 0.0035 + 0.0028 * i + deep, 0.005, 1.0); b.add(f"{name}{i}", (V, F), col, bone, fuse=False, mirror=mirror, glow=glow, surface="fur")


# --- the ring of eye feathers ------------------------------------------------------------------------------------------
RC, RN = px(655, 152), unit(0.24, -0.96, 0.05)                                       # its middle; the way it looks
RX = unit(*np.cross((0, 0, 1.0), RN)); RX = RX if RX[0] > 0 else -RX
RY = np.cross(RN, RX) if np.cross(RN, RX)[2] > 0 else -np.cross(RN, RX)
R0, R1, COUNT = 0.05, 0.272, 15


def disc(a, r, l=0.0):
    """The ring's face, a degrees round from its top, r out: a shallow dish."""
    a, r, l = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(r, float), np.asarray(l, float)); d = np.sin(a)[..., None] * RX + np.cos(a)[..., None] * RY
    return RC + d * r[..., None] + RN * (0.045 * (r / R1) ** 2 + l)[..., None]


def add_ring(b):
    w = 180.0 / COUNT; T = np.array([0.0, 0.35, 0.62, 0.76, 0.88, 0.95, 0.985, 1.0]); H = np.array([0.93, 0.93, 0.95, 0.98, 0.8, 0.5, 0.24, 0.02]); m = len(T)
    for i in range(COUNT):
        a0 = i * 2 * w; J = np.linspace(-1, 1, 9); up, lo, C, D = [], [], [], []
        for t, h in zip(T, H):
            r = R0 + (R1 - R0) * t; off = 0.0035 * (i % 2); half = w * h; up.append(disc(a0 + J * half, r, off + 0.007 - 0.006 * np.abs(J) ** 3)); lo.append(disc(a0 + J * half, r, off - 0.0075))
            c = ramp(np.full(9, t), [(0, "#F4E9B8"), (0.34, "#F2DDB4"), (0.52, "#EDBCC0"), (0.66, "#DDA6D2"), (0.76, LAV), (1, LAV)]); streak = 1 - 0.13 * (np.abs(J) > 0.8) - 0.0 * J; C.append(c * streak[:, None] * np.where(np.abs(J) > 0.95, 0.72, 1.0)[:, None]); D.append(ramp(np.full(9, t), [(0, ROSE), (0.6, ROSE), (0.8, "#C78FC8"), (1, LAV)]) * np.where(np.abs(J) > 0.8, 0.78, 1.0)[:, None])
        R = np.concatenate([np.array(up), np.array(lo)[:, ::-1]], 1); n = R.shape[1]; V = R.reshape(-1, 3); F = [[p * n + q, p * n + (q + 1) % n, p * n + n + (q + 1) % n, p * n + n + q] for p in range(m - 1) for q in range(n)] + [list(range(n))[::-1], [(m - 1) * n + q for q in range(n)]]
        b.add(f"ringfeather{i}", outward((V, F)), None, "head", tint=np.concatenate([np.array(C), np.array(D)[:, ::-1]], 1).reshape(-1, 3), fuse=False, surface="fur")
        re = R0 + (R1 - R0) * 0.755; at = lambda u, v, l, a0=a0, i=i: disc(a0 + np.degrees(np.asarray(u) / re), re + np.asarray(v), np.asarray(l) + 0.0065 + 0.0035 * (i % 2))
        eyespot(b, f"ringeye{i}", at, 0.0375, 0.046, "head")
    flat = lambda r, d, th: [RC - RN * d + (RX * math.cos(q) + RY * math.sin(q)) * r * (1 - 0.06 * e) - RN * th * e for e in (0, 1) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    for i, (r, d, c) in enumerate(((0.176, -0.002, BLUSH), (0.12, 0.009, LAV), (0.066, 0.019, ROSE))):                       # and its back: three plates, one on another
        V = np.array(flat(r, d - 0.006, 0.017)); F = [[j, (j + 1) % 40, 40 + (j + 1) % 40, 40 + j] for j in range(40)] + [list(range(40))[::-1], list(range(40, 80))]; b.add(f"hub{i}", outward((V, F)), c, "head", fuse=False, surface="fur")


# --- the wing and the train ----------------------------------------------------------------------------------------------
WC, WR, WT = px(668, 372, 0.108), np.array([0.075, 0.148, 0.098]), math.radians(-24)


def flank(X, Y, l=0.0):
    """The folded wing's face over the side view: a long egg on the flank, running on level past its edge."""
    y, z = (X - 705) * K, (727 - Y) * K; a, c = y - WC[1], z - WC[2]; q = ((a * math.cos(WT) + c * math.sin(WT)) / WR[1]) ** 2 + ((-a * math.sin(WT) + c * math.cos(WT)) / WR[2]) ** 2
    return np.array([WC[0] + WR[0] * math.sqrt(max(1 - q, 0.12)) - 0.01 * max(q - 0.9, 0) + l, y, z])


def add_wings(b):
    kw = dict(bone="body", mirror=True); face = (1, 0, 0.15); f = lambda P, l0, l1: [flank(X, Y, l0 + (l1 - l0) * i / (len(P) - 1)) for i, (X, Y) in enumerate(P)]
    for i, P in enumerate(([(622, 392), (628, 430), (650, 478)], [(645, 405), (662, 450), (704, 494)], [(672, 415), (698, 458), (738, 492)], [(700, 418), (728, 452), (762, 470)])):          # hung lowest: cream into lavender
        feather(b, f"under{i}", f(P, -0.022, -0.004 + 0.004 * i), 0.082, face, [(0, CREAM), (0.55, CREAM), (0.72, "#D3C6D0"), (0.86, LAVLT), (1, LAV)], **kw)
    for i, P in enumerate(([(668, 415), (725, 440), (762, 434), (806, 408)], [(675, 400), (735, 420), (785, 408), (834, 374)], [(680, 384), (738, 402), (790, 385), (840, 346)])):                    # the long ones that sweep up behind, an eye on each
        L = feather(b, f"sweep{i}", f(P, 0.0, 0.062 + 0.014 * i), 0.078, face, [(0, CREAM), (0.5, CREAM), (0.66, "#CDBFE0"), (0.8, LAV), (1, LAVDK)], thick=0.017, **kw)
        c = L[14]; d = unit(*(L[15] - L[13])); s = unit(*np.cross((1, 0, 0.15), d)); at = lambda u, v, l, c=c, d=d, s=s: c + np.asarray(u)[:, None] * s + np.asarray(v)[:, None] * d + np.asarray(l)[:, None] * unit(1, 0, 0.15); eyespot(b, f"sweepeye{i}", at, 0.0185, 0.031, "body", mirror=True, deep=0.007, small=True)
    for i, P in enumerate(([(640, 412), (672, 432), (712, 434)], [(655, 402), (698, 420), (744, 420)], [(662, 388), (712, 402), (766, 402)], [(665, 372), (715, 382), (770, 386)])):              # rose
        feather(b, f"rose{i}", f(P, 0.004, 0.02), 0.078, face, [(0, ROSEDK), (0.4, ROSE), (1, "#EDB4C2")], thick=0.017, **kw)
    for i, P in enumerate(([(604, 366), (620, 402), (652, 430)], [(608, 350), (632, 380), (664, 402)], [(618, 372), (645, 412), (690, 438)], [(622, 360), (650, 395), (678, 415)], [(640, 352), (672, 385), (708, 400)], [(655, 345), (694, 370), (736, 388)])):              # plum, their ends a crescent of rose in lavender
        feather(b, f"plume{i}", f(P, 0.012, 0.03), 0.088, face, [(0, PLUM), (0.6, PLUM), (0.66, "#F0BACB"), (0.76, "#EFB4C8"), (0.8, LAV), (1, LAVDK)], thick=0.018, **kw)
    V, F = ell(flank(652, 358, -0.056), (0.05, 0.118, 0.084), rot=(-28, 0, 0), sub=4); b.add("shoulder", (V, F), None, "body", tint=ramp((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), [(0, PLUM), (0.6, PLUM), (1, PLUMLT)]), fuse=False, mirror=True, surface="fur")
    for i, (X, Y) in enumerate(((622, 360), (640, 376), (646, 350), (668, 362), (694, 366))):                                                                                # small crescents over its top
        p = flank(X, Y, 0.02 if i else 0.012); h = [(math.cos(q) * 0.021, math.sin(q) * 0.0135) for q in np.linspace(-0.1, -math.pi + 0.1, 9)] + [(math.cos(q) * 0.021, math.sin(q) * 0.0135 + 0.0085) for q in np.linspace(-math.pi + 0.4, -0.4, 7)]
        at = lambda u, v, l, p=p: np.stack([p[0] + np.asarray(l) - 2.0 * np.asarray(u) ** 2, p[1] + np.asarray(u) + 0.35 * np.asarray(v), p[2] + np.asarray(v) - 0.3 * np.asarray(u)], -1); b.add(f"crescent{i}", cutout(at, h, 0.012, 0.012, 1.0), "#EFB9CC" if i % 2 else LAVLT, "body", fuse=False, mirror=True, surface="fur")
    for i, (P, q) in enumerate((([(612, 352), (636, 332), (656, 300)], 0.085), ([(616, 356), (640, 342), (662, 316)], 0.095), ([(608, 348), (626, 326), (640, 304)], 0.074))):              # the small upright fan at the neck's foot
        feather(b, f"nape{i}", [px(X, Y, q + 0.008 * j) for j, (X, Y) in enumerate(P)], 0.05, (0.85, -0.45, 0.2), [(0, LAVLT), (0.5, LAVLT), (1, LAV)], "body", thick=0.015, mirror=True, n=12)


def add_train(b):
    """Four falls of feathers from the rump to the ground, drawn round from flank to flank: lavender with an eye at each hem, cream, rose, plum."""
    def fall(tag, n, spread_, r0, z0, r1, z1, w, stops, lift, bow=0.05, eyes=False, half=0.0):
        for i in range(n):
            u = -1 + 2 * (i + half) / (n - 1 + 2 * half); a = math.radians(spread_ * u); s, c = math.sin(a), math.cos(a); e = 0.03 * (i % 2)
            p = np.array([(0.125 + lift) * s, 0.02 + (r0 + lift) * c, z0]); q = np.array([(0.205 + lift) * s, 0.015 + (r1 - e) * c + 0.05 * (1 - c), z1 + 0.05 * abs(u) ** 1.5 + e]); d = q - p; o = unit(s, c, 0.75)
            L = [p, p + d * 0.33 + o * bow, p + d * 0.68 + o * bow * 0.9, q]; f = unit(s * 1.1, c, 0.62); P = feather(b, f"{tag}{i}", L, w, f, stops, "body", thick=0.018, tilt=5 * (1 if i % 2 else -1), n=20)
            if eyes:
                m = P[16]; t = unit(*(P[17] - P[15])); g = unit(*(f - t * (f @ t))); x = np.cross(t, g); at = lambda uu, v, l, m=m, t=t, g=g, x=x: m + np.asarray(uu)[:, None] * x - np.asarray(v)[:, None] * t * -1 + np.asarray(l)[:, None] * g; eyespot(b, f"{tag}eye{i}", at, 0.033, 0.045, "body", deep=0.0065)
    fall("lavender", 7, 78, 0.115, 0.575, 0.44, 0.085, 0.142, [(0, LAVDK), (0.35, LAV), (0.7, "#B49CDC"), (1, "#D48FCE")], 0.0, eyes=True)
    fall("cream", 6, 74, 0.13, 0.6, 0.385, 0.215, 0.115, [(0, CREAMDK), (0.5, "#E6C9B0"), (0.75, CREAM), (1, CREAM)], 0.012); fall("rosefall", 7, 76, 0.14, 0.625, 0.365, 0.3, 0.12, [(0, PLUM), (0.4, PLUM), (0.62, "#D183AC"), (0.85, "#EBA6B8"), (1, "#F0B8C2")], 0.026)
    fall("plumfall", 6, 62, 0.13, 0.67, 0.29, 0.47, 0.12, [(0, PLUM), (0.75, PLUM), (1, PLUMLT)], 0.036, bow=0.035); fall("saddle", 5, 50, 0.08, 0.745, 0.2, 0.6, 0.115, [(0, PLUM), (0.7, PLUM), (0.9, PLUMLT), (1, PLUMLT)], 0.035, bow=0.04)


def add_legs(b):
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); p = px(715, 528, 0.076) + o * 0.036; b.add(f"cuff{i}", lick([p + (0, 0, 0.026), p + o * 0.012 - (0, 0, 0.004), p + o * 0.013 - (0, 0, 0.062 + 0.012 * (i % 2))], [0.021, 0.0235, 0.0012], o, 0.5), LAVLT if i % 2 else "#D69AD0", "leg{s}", fuse=False, mirror=True, surface="fur")
    L = [px(716, 530, 0.076), px(716, 590, 0.077), px(708, 655, 0.079), px(704, 697, 0.08)]; V, F = tube(L, [0.036, 0.0305, 0.0265, 0.03], seg=20, per=9); c = np.stack([np.interp(V[:, 2], [q[2] for q in L[::-1]], [q[i] for q in L[::-1]]) for i in (0, 1)], 1); f = -(V[:, 1] - c[:, 1]) / 0.028
    k = smoothstep(0.72, 0.84, f + 0.12 * np.abs(np.sin(V[:, 2] * 95)))[:, None]; C = srgb(CREAM) * (1 - k) + srgb("#E9A6B4") * np.where((V[:, 2] * 30) % 1.0 < 0.22, 0.8, 1.0)[:, None] * k; b.add("shank", outward((V, F)), None, "leg{s}", tint=C, fuse=False, mirror=True, surface="scales")
    an = px(704, 700, 0.08); b.add("ankle", outward(ell(an - (0, 0, 0.006), (0.035, 0.04, 0.033), sub=3)), CREAM, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, Lg) in enumerate(((-26, 0.125), (6, 0.15), (40, 0.12))):
        w = math.radians(a + 6); d = np.array([math.sin(w), -math.cos(w), 0]); g = an * (1, 1, 0); P = [an - (0, 0, 0.008), g + d * Lg * 0.45 + (0, 0, 0.043), g + d * Lg * 0.8 + (0, 0, 0.034), g + d * Lg + (0, 0, 0.0325)]; V, F = tube(P, [0.029, 0.0255, 0.0215, 0.0195], seg=14, per=5); q = (V - g) @ d
        b.add(f"toe{i}", outward((V, F)), None, "leg{s}", tint=np.where(((q * 34) % 1.0 < 0.5)[:, None] & (V[:, 2:3] > 0.045), srgb("#E9A6B4"), srgb(CREAM)), fuse=False, mirror=True, surface="scales"); b.add(f"claw{i}", lick([P[3] + (0, 0, 0.002), P[3] + d * 0.032 + (0, 0, 0.007), P[3] + d * 0.06 - (0, 0, 0.015)], [0.0185, 0.0165, 0.0015], np.cross(d, (0, 0, 1.0)), 0.8), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


# --- the head ----------------------------------------------------------------------------------------------------------------
G, HN = 1.5, px(616, 185)
hx = lambda X, Y, x=0.0: HN + (px(X, Y, x) - HN) * G


def add_head(b):
    g = np.array([1, 1, 1.0]) * G; b.add("skull", ell(hx(606, 160), np.array([0.056, 0.064, 0.047]) * g, rot=(8, 0, 0)), CREAM, "head"); b.add("face", ell(hx(588, 169), np.array([0.044, 0.05, 0.034]) * g, rot=(14, 0, 0)), CREAM, "head")
    b.paint(lambda P: inside(hx(0, 151)[2] + 0.012 * np.sin(P[:, 1] * 60) + 0.3 * (P[:, 1] - hx(600, 0)[1]) - P[:, 2], 0.007) * (P[:, 2] > 1.05), BLUSH, on=["skull", "face"]); b.paint(lambda P: 0.8 * inside(hx(628, 0)[1] - P[:, 1], 0.01) * (P[:, 2] > 1.06), ROSE, on=["skull", "neck"]); b.paint(lambda P: 0.65 * smoothstep(1.085, 1.055, P[:, 2]) * (P[:, 2] > 0.98), ROSEDK, on=["neck"])
    kw = dict(fuse=False, surface="shell"); P = [hx(580, 165), hx(562, 172), hx(548, 181), hx(538, 194)]; V, F = tube(P, np.array([0.031, 0.0235, 0.0145, 0.0015]) * G, seg=20, per=7); t = np.clip((P[0][1] - V[:, 1]) / (P[0][1] - P[-1][1]), 0, 1); b.add("bill", outward((V * (0.84, 1, 1), F)), None, "head", tint=ramp(t, [(0, "#E3AAB2"), (0.6, BILL), (1, BILLDK)]), **kw)
    b.add("lowbill", outward(tube([hx(586, 183), hx(566, 187), hx(549, 191)], np.array([0.0185, 0.0135, 0.004]) * G, seg=14, per=5)), BILLDK, "head", **kw)
    for s in (1, -1):
        b.add(f"gape{s}", outward(tube([hx(590, 180, 0.034 * s), hx(575, 181.5, 0.0195 * s), hx(558, 186, 0.012 * s)], np.array([0.0018, 0.0028, 0.0018]) * G, seg=7, per=5)), "#7C4858", "head", fuse=False); b.add(f"nostril{s}", ell(hx(563, 169, 0.0145 * s), np.array([0.003, 0.0075, 0.0026]) * G, rot=(-25, 0, 0), sub=2), "#7C4858", "head", fuse=False)
    for i, (dz, dy, L) in enumerate(((0.9, 1.0, 0.105), (0.45, 1.0, 0.1), (0.05, 1.0, 0.09), (-0.4, 0.95, 0.082), (-0.9, 0.8, 0.07))):                                   # the plum feathers over each cheek
        p = hx(615, 150 + i * 8, 0.047 - 0.004 * abs(i - 2)); d = unit(0.92, dy * 0.42, dz * 0.9); b.add(f"cheek{i}", lick([p - d * 0.022, p + d * L * 0.4, p + d * L * 0.75, p + d * L], np.array([0.0135, 0.0185, 0.0135, 0.001]) * 1.15, unit(0.8, -0.6, 0), 0.5), (PLUM, PLUMLT, "#D48AC0")[i % 3], "head", fuse=False, mirror=True, surface="fur")
    for i, (a, L) in enumerate(((-40, 0.085), (-20, 0.105), (0, 0.125), (20, 0.105), (40, 0.085))):                                                                                # the little crown of eyes
        w = math.radians(a); p = hx(600, 139.5, 0.0) + np.array([math.sin(w) * 0.045, 0.004, -0.014 * abs(a) / 40]); d = unit(math.sin(w) * 1.1, -0.06, math.cos(w)); n = unit(0.2, -1, 0.1); (V, F), t, u, k = vane([p - d * 0.012, p + d * L * 0.3, p + d * L * 0.62, p + d * L * 0.86, p + d * L], np.array([0.006, 0.0125, 0.021, 0.0135, 0.0008]), np.array([0.006, 0.0125, 0.021, 0.0135, 0.0008]), n, 0.013)
        b.add(f"crown{i}", (V, F), None, "head", tint=ramp(t, [(0, ROSE), (0.4, LAV), (1, LAV)]) * np.where(np.abs(u) > 0.5, 0.75, 1.0)[:, None], fuse=False, surface="fur"); x = np.cross(d, n); c = p + d * L * 0.62; n2 = np.cross(x, d); n2 = n2 if n2 @ n > 0 else -n2; at = lambda uu, v, l, c=c, x=x, d=d, n2=n2: c + np.asarray(uu)[:, None] * x + np.asarray(v)[:, None] * d + np.asarray(l)[:, None] * n2; eyespot(b, f"crowneye{i}", at, 0.0125, 0.0195, "head", deep=0.004, small=True)


def add_marks(b, tree):
    """The breast's pale flecks, the torn rose edge over it, the mark between the eyes."""
    for i, (a, z) in enumerate(((-34, 0.565), (-14, 0.575), (6, 0.545), (26, 0.575), (44, 0.55), (-24, 0.52), (-2, 0.5), (20, 0.515), (36, 0.5))):
        p, n = cast(tree, a, z, -0.06)
        if p is not None:
            d = np.array([0, 0, -1.0]) - n * -n[2]; d = unit(*d); b.add(f"fleck{i}", lick([p - d * 0.016 + n * 0.002, p + n * 0.0035, p + d * 0.018 + n * 0.002], [0.002, 0.0085, 0.001], n, 0.4), "#EDB2CC", "body", fuse=False, surface="fur")
    for i, (a, z) in enumerate([(-84 + 14 * j, 0.622 + 0.1 * (abs(-84 + 14 * j) / 84) ** 1.4 + (0.022 if j % 2 else 0.0)) for j in range(13)]):
        p, n = cast(tree, a, z, -0.08); d = np.array([0, 0, -1.0]) - n * -n[2]; d = unit(*d); b.add(f"bib{i}", lick([p - d * 0.04 - n * 0.02, p + d * 0.004 + n * 0.002, p + d * 0.04 + n * 0.006, p + d * 0.07 + n * 0.008], [0.028, 0.034, 0.023, 0.001], n, 0.28), ROSE if i % 2 else "#EAA8BB", "body", fuse=False, surface="fur")
    q = hx(592, 146); at = caster(tree, lambda u, v: (np.array([u, q[1] - 0.2, q[2] + v]), np.array([0, 1.0, 0]))); O = [(0, 0.028), (0.011, 0.008), (0.0125, -0.006), (0, -0.026), (-0.0125, -0.006), (-0.011, 0.008)]
    for i, (g, c) in enumerate(((1.0, SKY), (0.68, "#F0A6DC"), (0.36, VIOLET))):
        b.add(f"third{i}", cutout(at, [(u * g, v * g) for u, v in O], 0.0035 + 0.0025 * i, 0.006, 0.02), c, "head", fuse=False, surface="skin")


def mirastrich(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); add_body(b); add_head(b); add_marks(b, b.skin(VOXEL, 5)); add_ring(b); add_wings(b); n = len(k.parts); add_train(b)
    for p in k.parts[n:]:                                                           # the train swings to the side the front camera sees
        p["V"][:, 0] += 0.5 * np.maximum(p["V"][:, 1] - 0.05, 0)
    add_legs(b); b.build(voxel=VOXEL, smooth=5, band=0.012, wband=0.14)
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); E = []
    for s in (1, -1):
        d = unit(0.84 * s, -0.53, 0.1); q = hx(590.5, 163, 0.0); h = T.ray_cast(Vector(q + d * 0.2), Vector(-d)); f = so.Face(T, np.array(h[0]), d, 1); f.x = unit(*(np.array([0, 1.0, 0]) - d * d[1])); f.y = np.cross(f.n, f.x); f.y = f.y if f.y[2] > 0 else -f.y; f.at = caster(T, lambda u, v, f=f: (f.p + f.x * u + f.y * v + f.n * 0.06, -f.n)); E.append(f)
    g = 0.00182; A = [(u * g, v * g) for u, v in ((-23, 0.5), (-18, 10), (-9, 17), (2, 18.5), (13, 14.5), (26, 7.5), (19, -3), (11, -10), (-2, -14), (-14, -10))]; big = lambda O, m, dv=0.0: [(u * m, v * m + dv * g) for u, v in O]
    iris = lambda u, v: ramp(0.5 + v / (30 * g) + 0.2 * np.sin(u / g * 0.25), [(0, "#7BE0F2"), (0.3, "#9E8CF0"), (0.6, "#D884EE"), (0.85, "#8F5BD8"), (1, "#6A45B8")])
    halo = so.oval(31 * g, 20 * g, (1 * g, 2 * g), n=26, p=1.8)
    def lay(state):
        for i, f in enumerate(E):
            if state in ("Open", "Fierce"):
                L = [(halo, "#9FB4F0", None, 0.0028), (big(A, 1.15, 0.6), INK, None, 0.0046), (A, "#F6F2FA", None, 0.0062), (so.clip(so.oval(13.6 * g, 14 * g, (-1.5 * g, 1.2 * g), n=22), 15 * g, 0.0), iris, None, 0.0078), (so.oval(4.4 * g, 6 * g, (-1.5 * g, 0), n=14), "#3E2880", None, 0.0094), (so.oval(3.4 * g, 3.8 * g, (-5.5 * g, 6 * g), n=12), "#FFFFFF", None, 0.011), (so.oval(1.9 * g, 2.1 * g, (3.5 * g, -5.5 * g), n=10), "#FFFFFF", None, 0.011)]
                so.eye(b, f, f"eye{i}", state, L, (20 * g, 15 * g), INK, brow=(0.12, 0.42), line=0.28, fine=0.02)
            else:
                so.eye(b, f, f"halo{i}", "Open", [(halo, "#9FB4F0", None, 0.0028)], (20 * g, 15 * g), INK, fine=0.02); n0 = len(k.parts); so.eye(b, f, f"eye{i}", state, [], (24 * g, 16 * g), INK, line=0.36, fine=0.02, width=1.0)
                for p in k.parts[n0:]:
                    p["V"] = p["V"] + f.n * 0.003
    states(b, lay); k.export(out)


if __name__ == "__main__":
    mirastrich(*args())
