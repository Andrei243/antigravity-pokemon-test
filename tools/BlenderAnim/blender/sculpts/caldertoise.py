# Caldertoise (No. 2776 of our own, grown from Turtonator) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/caldertoise.py -- <the export's Caldertoise.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2776-Caldertoise.jpg) and its three views: Turtonator come down onto
# all fours under a volcano: its spiked shell has grown into a cone of red and black stone with a crater of lava at its
# peak that runs down between the crags, a rim of dark slabs round its foot and long black splinters over it; a dark red
# hide, an orange belly and jaw, a head like a horned dragon's with a long horn on its nose, black claws, plates of
# stone on its shoulders and shins and a thick tail of spikes that curls up behind it.
# Joints: body (0, 0, 0.336), arm (0.134, -0.034, 0.426), leg (0.09, 0, 0.202), tail (0, 0.09, 0.202), head (0, -0.045,
# 0.493): an upright skeleton under a beast on four legs, so its forelegs follow arm and its head follows head in part.
# Importable: volcano (a cone with a jagged crater, its lava and the places on its flank), taking its own measures.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
seen = sibling("dryadeon").seen; lick = sibling("kirinine").lick; tk = sibling("terrakhan"); crag, boulder, stony = tk.crag, tk.boulder, tk.stony; normals = sibling("guillotyne").normals

HIDE, HIDEL, HIDED = "#692A27", "#7C3630", "#451B1B"
BELLY, BELLYL, BELLYD = "#A9562E", "#C06C3A", "#6E3420"
ROCK, STONE, CLAW = ("#43332F", "#665049", "#261C1C"), ("#4E3B38", "#725A52", "#2E2221"), ("#2E2526", "#544747", "#1A1415")
HORN = ("#8C4A2E", "#B5693F", "#55291E")
CONE, CONEL, PIT = "#682722", "#7E352E", "#291819"
LAVA, HOT, INK = "#FF7A16", "#FFC22C", "#1A1011"
VOXEL = 0.007
Q = 0.0013


def S(X, Y, x=0.0):
    """A place of the sheet's side view (its pixels) in the model."""
    return np.array([x, (X - 712) * Q, (553 - Y) * Q])


# ---- the volcano ----------------------------------------------------------------------------------------------------
def volcano(b, name, at, top, rt, rx, ry, foot, seed, notches, bone, lean=0.0, ribs=9, tones=(CONE, CONEL, PIT)):
    """
    A cone of buttressed stone about at (x, y): top the height of its rim and rt its radius, rx and ry its half sizes at
    the foot, foot(a) the foot's height at the angle a (from the front toward +X). notches: angles where the rim is
    broken down and lava comes over. Gives surf(a, v, off): places on its flank, v from the rim (0) to the foot (1).
    """
    rs = np.random.RandomState(seed); n, m = 108, 15; A = 2 * math.pi * (np.arange(ribs) + rs.uniform(-0.2, 0.2, ribs)) / ribs; H = rs.uniform(0.75, 1.15, ribs)
    wrap = lambda d: (d + math.pi) % (2 * math.pi) - math.pi
    def rib(a):
        return (H * np.exp(-np.abs(wrap(a[..., None] - A) / 0.24) ** 1.6)).max(-1)
    def rim(a):
        a = np.asarray(a, float); z = top + 0.012 * np.sin(5 * a + seed) + 0.009 * np.sin(11 * a + 2 * seed)
        for q, d in notches:
            z = z - d * np.exp(-(wrap(a - q) / 0.42) ** 2)
        return z
    def surf(a, v, off=0.0):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); g = rib(a + 0.1 * np.sin(5 * v + seed)); q = v ** 1.18
        w = 1 + (0.03 + 0.17 * v) * (g - 0.55) + 0.018 * np.sin(19 * a + 8 * v)
        X = at[0] + np.sin(a) * ((rt + (rx - rt) * q) * w + off); Y = at[1] + lean * v - np.cos(a) * ((rt + (ry - rt) * q) * w + off); z1 = rim(a)
        return np.stack([X, Y, z1 + (foot(a) - z1) * v], -1), g
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); V, C = [], []
    for v in np.linspace(0, 1, m):
        P, g = surf(a, np.full(n, v)); V.append(P); t = np.clip(0.2 + 0.85 * g + 0.15 * np.sin(23 * a + 9 * v), 0, 1); c = ramp(t, [(0, tones[2]), (0.45, tones[0]), (0.85, tones[0]), (1, tones[1])])
        e = np.exp(-(v / 0.12) ** 2) * 0.55; C.append(c * (1 - e) + srgb("#B8451F") * e)                       # the rock glows red at the rim
    inner = []
    for r, dz in ((0.86, 0.0), (0.76, -0.014), (0.72, -0.06)):
        inner.append(np.stack([at[0] + np.sin(a) * rt * r, at[1] - np.cos(a) * rt * r, rim(a) + dz], -1)); C.insert(0, np.tile(srgb("#C4501F" if dz else "#8E3520"), (n, 1)))
    V = np.concatenate(inner[::-1] + V + [[(at[0], at[1], top - 0.09)]]); k = m + 3
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)] + [[len(V) - 1, (j + 1) % n, j] for j in range(n)] + [[(k - 1) * n + j for j in range(n)]]
    b.add(name, outward((V, F)), None, bone, tint=np.concatenate(C + [[srgb(PIT)]]), fuse=False, surface="shell")
    return surf, rim


def lava(b, name, surf, a0, v0, v1, w, bone, wander=0.12, seed=0, spill=None):
    """A run of lava down the flank: a bright tongue with a paler heart, thinning to a crack. spill: it starts inside the crater there."""
    t = np.linspace(0, 1, 11); way = a0 + wander * np.sin(5.2 * t + seed) * t ** 0.6; P, _ = surf(way, v0 + (v1 - v0) * t, 0.0018)
    R = w * np.interp(t, [0, 0.25, 0.7, 1], [1.0, 0.8, 0.45, 0.12])
    if spill is not None:
        P = np.concatenate([spill, P]); R = np.concatenate([[w * 1.35] * len(spill), R])
    V, F = tube(P, R, seg=8, per=3); b.add(name, outward((V, F)), None, bone, tint=ramp(np.clip((V[:, 2] - P[-1][2]) / max(P[0][2] - P[-1][2], 1e-6), 0, 1), [(0, "#E8470F"), (0.55, LAVA), (1, HOT)]), fuse=False, glow=LAVA)
    return way, P


def foot(a):
    c = np.cos(a); return 0.188 + 0.125 * np.clip(c, 0, 1) ** 1.7 + 0.018 * np.clip(-c, 0, 1)


CY, RX, RY = 0.026, 0.216, 0.2


def add_volcano(b):
    n1, n2 = 0.62, -2.62
    surf, rim = volcano(b, "cone", (0, 0.004), 0.476, 0.094, RX * 0.98, RY * 0.97, foot, 5, ((n1, 0.05), (n2, 0.05), (-0.75, 0.03), (2.2, 0.01)), "body", lean=CY - 0.004)
    # the lake in it, domed, bright at its heart
    V, F = outward(ell((0, 0.004, 0.437), (0.082, 0.082, 0.03), sub=3)); r = np.hypot(V[:, 0], V[:, 1] - 0.004) / 0.08
    b.add("lake", (V, F), None, "body", tint=ramp(r + 0.12 * np.sin(60 * V[:, 0]) * np.cos(50 * V[:, 1]), [(0, "#FFD94A"), (0.5, HOT), (0.95, LAVA)]), fuse=False, glow=HOT)
    for i, (a, v1, w) in enumerate(((n1, 0.62, 0.0125), (n2, 0.66, 0.0125), (-0.75, 0.55, 0.0105), (2.2, 0.5, 0.0095), (1.38, 0.5, 0.0075), (-1.85, 0.5, 0.0075), (-0.05, 0.42, 0.007))):
        z = float(rim(a)); o = np.array([math.sin(a), -math.cos(a), 0]); c = np.array([0, 0.004, 0])
        way, P = lava(b, f"run{i}", surf, a, 0.01, v1, w, "body", seed=i, spill=[c + o * 0.068 + (0, 0, z - 0.012), c + o * 0.082 + (0, 0, z - 0.005)] if w > 0.01 else None)
        if w > 0.009:
            t = np.linspace(0, 1, 7); s = 1 if i % 2 else -1; Pf, _ = surf(way[4] + 0.3 * s * t, 0.36 * v1 + 0.55 * v1 * t, 0.0015); b.add(f"fork{i}", outward(tube(Pf, np.linspace(w * 0.55, 0.0016, 7), seg=8, per=2)), "#F9621A", "body", fuse=False, glow=LAVA)
    # black teeth round the crater, laid on the ribs and standing over the rim, open where the lava comes over
    for i, a in enumerate((0.12, 1.12, 1.75, 2.65, 3.2, 4.2, 4.75, 5.15, 5.95)):
        P, _ = surf(np.array([a, a + 0.03, a]), np.array([0.62, 0.3, 0.02]), np.array([0.0, 0.0, -0.001])); o = np.array([math.sin(a), -math.cos(a), 0]); tip = P[2] + (0, 0, 0.026 + 0.012 * math.sin(4 * i) - 0.012 * (i < 2)) - o * 0.004
        crag(b, f"tooth{i}", [P[0] - o * 0.004, P[1], P[2], tip], [0.013, 0.03, 0.021, 0.002], ROCK, "body", seg=5, seed=i + 2, flat=0.8, rough=0.12)
    # the slabs of the rim
    m = 15
    for i in range(m):
        a = 2 * math.pi * (i + 0.5) / m; o = np.array([math.sin(a) * RX * 1.03, CY - math.cos(a) * RY * 1.03, float(foot(np.array(a))) - 0.006]); d = np.array([math.sin(a), -math.cos(a), 0.18])
        T = np.array([math.cos(a) * RX, math.sin(a) * RY, (float(foot(np.array(a + 0.1))) - float(foot(np.array(a - 0.1)))) / 0.2]); boulder(b, f"slab{i}", o, d, np.cross(unit(*d), unit(*T)) * -1 if np.cross(unit(*d), unit(*T))[2] < 0 else np.cross(unit(*d), unit(*T)), 0.056, 0.032 + 0.004 * math.sin(3 * i), 0.024, ROCK, "body", seed=i + 31, k=6)
    # and the splinters over it: two great ones to the sides, lesser ones between
    for i, (a, v, L, r, lean) in enumerate(((1.62, 0.7, 0.165, 0.031, 0.5), (-1.62, 0.7, 0.16, 0.031, 0.5), (2.3, 0.78, 0.115, 0.026, 0.55), (-2.35, 0.76, 0.12, 0.026, 0.55), (1.12, 0.8, 0.085, 0.024, 0.4), (-1.08, 0.8, 0.085, 0.024, 0.4), (0.62, 0.84, 0.062, 0.02, 0.3), (-0.55, 0.84, 0.06, 0.02, 0.3), (2.95, 0.74, 0.1, 0.026, 0.5), (1.95, 0.9, 0.075, 0.022, 0.7), (-1.98, 0.9, 0.075, 0.022, 0.7), (-2.9, 0.86, 0.075, 0.022, 0.6), (0.08, 0.86, 0.05, 0.018, 0.3))):
        p, _ = surf(np.array([a]), np.array([v])); p = p[0]; o = np.array([math.sin(a), -math.cos(a), 0]); d = unit(*(o * lean + (0, 0, 1)))
        crag(b, f"splinter{i}", [p - d * 0.03 - o * 0.012, p + d * L * 0.22, p + d * L * 0.62 + (0, 0, 0.003), p + d * L + o * L * 0.05], [r, r * 1.02, r * 0.55, 0.0018], ROCK, "body", seg=5, seed=i + 60, flat=0.75, rough=0.12)
    # cracks of fire between them
    for i, (a, v0, v1, w, s) in enumerate(((1.36, 0.55, 0.93, 0.0062, 1), (0.86, 0.66, 0.93, 0.0056, 2), (1.85, 0.6, 0.94, 0.0056, 3), (-1.36, 0.58, 0.93, 0.006, 4), (-0.8, 0.66, 0.92, 0.0052, 5), (2.62, 0.55, 0.93, 0.0062, 6), (-2.62, 0.7, 0.94, 0.006, 7), (-2.1, 0.58, 0.93, 0.0056, 8))):
        t = np.linspace(0, 1, 8); P, _ = surf(a + 0.09 * np.sign(np.sin(9 * t + s)) * (0.4 + 0.6 * t), v0 + (v1 - v0) * t, 0.0025); b.add(f"crack{i}", outward(tube(P, w * np.interp(t, [0, 0.4, 1], [0.35, 1, 0.5]), seg=6, per=1)), "#FF6A14", "body", fuse=False, glow=LAVA)


# ---- the beast ------------------------------------------------------------------------------------------------------
FORE = [S(652, 395, 0.114), S(640, 420, 0.136), S(628, 468, 0.142), S(612, 512, 0.142)]
HIND = [S(790, 425, 0.112), S(795, 455, 0.128), S(806, 492, 0.13), S(800, 520, 0.13)]
TAIL = [S(812, 425, 0.0), S(850, 452, 0.03), S(884, 464, 0.08), S(904, 442, 0.136), S(910, 392, 0.174), S(902, 338, 0.187), S(904, 300, 0.196), S(912, 264, 0.212)]
HC, BIG = np.array([0, -0.243, 0.262]), 1.2


def h(u, f, v):
    """A place on the head: u toward +X, f forward, v up, in the drawing's size."""
    return HC + np.array([u, -f, v]) * BIG


def he(c, r, rot=(0, 0, 0), **kw):
    return ell(h(*c), np.array(r) * BIG, rot=rot, **kw)


def add_body(k):
    k.add("trunk", tube([S(622, 398), S(680, 410), S(750, 410), S(806, 402)], [0.098, 0.12, 0.124, 0.1], seg=28), HIDE, "body")
    k.add("dome", ell((0, CY, 0.23), (0.16, 0.155, 0.075)), HIDE, "body")
    k.add("breast", ell(S(630, 408), (0.118, 0.082, 0.088)), HIDE, "body")
    k.add("neck", tube([S(645, 372), S(605, 366), S(572, 356)], [0.084, 0.075, 0.067], seg=22), HIDE, "head")
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add("shoulder" + side, ell(S(648, 408, 0.12) * m, (0.06, 0.07, 0.068)), HIDE, "arm" + side)
        k.add("fore" + side, tube([p * m for p in FORE], [0.062, 0.058, 0.052, 0.054], seg=20), HIDE, "arm" + side)
        k.add("paw" + side, ell(S(604, 531, 0.146) * m, (0.058, 0.063, 0.031)), HIDE, "arm" + side)
        k.add("thigh" + side, ell(S(790, 436, 0.112) * m, (0.062, 0.08, 0.076)), HIDE, "leg" + side)
        k.add("hind" + side, tube([p * m for p in HIND], [0.062, 0.057, 0.048, 0.05], seg=20), HIDE, "leg" + side)
        k.add("hpaw" + side, ell(S(792, 532, 0.134) * m, (0.053, 0.06, 0.029)), HIDE, "leg" + side)
        for j, dx in enumerate((-0.033, 0.0, 0.033)):
            k.add(f"toe{side}{j}", ell(S(566 + 2.2 * abs(dx) * 1000 * 0.12, 533, 0.146 + dx) * m, (0.0205, 0.03, 0.025), sub=3), HIDE, "arm" + side)
            k.add(f"htoe{side}{j}", ell(S(756 + 2.2 * abs(dx) * 1000 * 0.12, 534, 0.134 + dx * 0.92) * m, (0.019, 0.028, 0.0235), sub=3), HIDE, "leg" + side)
    k.add("tail", tube(TAIL, [0.082, 0.066, 0.052, 0.044, 0.036, 0.029, 0.02, 0.006], seg=20), HIDE, "tail")
    # an orange belly in broad plates, darker in the clefts between
    def belly(P):
        return inside(P[:, 2] - 0.158 - 0.045 * np.clip((-0.11 - P[:, 1]) / 0.06, 0, 1.4) + 0.35 * np.clip(np.abs(P[:, 0]) - 0.1, 0, 1), 0.006)
    on = ["trunk", "breast"]
    k.paint(belly, BELLY, on=on)
    k.paint(lambda P: 0.6 * belly(P) * inside(P[:, 2] - 0.118, 0.02), BELLYL, on=on)
    k.paint(lambda P: 0.85 * belly(P) * np.maximum(inside(np.abs((P[:, 1] / 0.062 + 0.25 * np.sin(18 * P[:, 0])) % 1 - 0.5) - 0.035, 0.05), inside(np.abs(np.abs(P[:, 0]) - 0.034) - 0.0016, 0.004)), BELLYD, on=on)
    # the underside of the neck and of the tail
    k.paint(lambda P: inside(P[:, 2] - 0.222 - 0.12 * (P[:, 1] + 0.18) - 0.006 * np.sin(P[:, 1] * 190), 0.005) * (P[:, 1] < -0.08), BELLY, on=["neck"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.23, 0.02) * inside(np.abs((P[:, 1] / 0.026) % 1 - 0.5) - 0.08, 0.08) * (P[:, 1] < -0.1), BELLYD, on=["neck"])
    L = spline(TAIL, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def under(P):
        i = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), axis=1); q = P - L[i]; mid = np.array([0.09, 0.13, 0.36]); w = L[i] - mid; w = w - T[i] * (w * T[i]).sum(1, keepdims=True); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
        q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); return (q * w).sum(1), i / 79
    k.paint(lambda P: smoothstep(0.55, 0.68, under(P)[0]) * smoothstep(0.02, 0.12, under(P)[1]), BELLY, on=["tail"])
    k.paint(lambda P: 0.8 * smoothstep(0.55, 0.68, under(P)[0]) * inside(np.abs((under(P)[1] * 13) % 1 - 0.5) - 0.06, 0.07), BELLYD, on=["tail"])
    k.paint(lambda P: 0.45 * inside(0.2 - P[:, 2], 0.05), HIDEL, on=["shoulder", "thigh"])
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.045, 0.03), HIDED, on=["fore", "hind", "paw", "hpaw", "toe", "htoe"])


def add_head(k):
    k.add("skull", he((0, 0.0, 0.012), (0.056, 0.062, 0.046)), HIDE, "head")
    k.add("brows", he((0, 0.02, 0.026), (0.05, 0.05, 0.028), rot=(-14, 0, 0)), HIDE, "head")
    k.add("snout", tube([h(0, 0.02, 0.006), h(0, 0.062, -0.002), h(0, 0.094, -0.016)], np.array([0.046, 0.0385, 0.03]) * BIG, seg=20), HIDE, "head")
    k.add("beak", ell(h(0, 0.112, -0.036), np.array((0.017, 0.016, 0.03)) * BIG, rot=(22, 0, 0)), HIDE, "head")
    k.add("jaw", tube([h(0, -0.01, -0.034), h(0, 0.045, -0.044), h(0, 0.09, -0.05)], np.array([0.043, 0.032, 0.021]) * BIG, seg=18), BELLY, "head")
    k.add("cheek", he((0.041, 0.0, -0.018), (0.022, 0.034, 0.03)), HIDE, "head", mirror=True)
    # the orange of the jaw climbs in a jagged edge along the lip
    def lip(P):
        f = -(P[:, 1] - HC[1]) / BIG; v = (P[:, 2] - HC[2]) / BIG; edge = np.interp(f, [-0.04, 0.0, 0.03, 0.06, 0.09, 0.12], [-0.03, -0.018, -0.02, -0.016, -0.026, -0.036]) + 0.004 * np.sin(f * 230); return inside(v - edge, 0.0035)
    k.paint(lip, BELLY, on=["snout", "cheek", "skull", "beak", "jaw"])
    k.paint(lambda P: 0.5 * lip(P) * inside(P[:, 2] - HC[2] + 0.052 * BIG, 0.012), BELLYD, on=["jaw", "snout"])


def add_face(b, tree):
    k = b.k; rs = np.random.RandomState(3)
    # the great horn on its nose, bent up and forward, ridged at its root
    crag(b, "horn", [h(0, 0.048, 0.012), h(0, 0.082, 0.032), h(0, 0.115, 0.054), h(0, 0.141, 0.084), h(0, 0.156, 0.118)], np.array([0.03, 0.0245, 0.0175, 0.01, 0.0012]) * BIG, HORN, "head", seg=8, seed=1, flat=1.0, rough=0.05, n=9)
    for s in (1, -1):
        m = lambda u, f, v: h(u * s, f, v)
        # the brow: a ledge of plates over the eye that runs out into a horn swept back
        crag(b, f"browhorn{s}", [m(0.03, 0.044, 0.03), m(0.045, 0.012, 0.045), m(0.063, -0.03, 0.058), m(0.082, -0.075, 0.086), m(0.092, -0.105, 0.112)], np.array([0.0105, 0.0185, 0.0195, 0.0125, 0.0012]) * BIG, HORN, "head", seg=7, seed=4 + s, flat=0.75, rough=0.08)
        crag(b, f"crest{s}", [m(0.024, -0.02, 0.045), m(0.036, -0.055, 0.066), m(0.04, -0.092, 0.092)], np.array([0.017, 0.0135, 0.0012]) * BIG, HORN, "head", seg=6, seed=9 + s, flat=0.75, rough=0.08)
        crag(b, f"cheekhorn{s}", [m(0.05, -0.012, -0.012), m(0.07, -0.045, -0.016), m(0.08, -0.08, -0.004)], np.array([0.0165, 0.012, 0.0012]) * BIG, STONE, "head", seg=6, seed=14 + s, flat=0.7, rough=0.08)
        for i, (u, f, v, r) in enumerate(((0.052, -0.012, -0.034, 0.012), (0.043, 0.012, -0.045, 0.0095), (0.05, -0.034, -0.044, 0.0105))):
            crag(b, f"jowl{s}{i}", [m(u, f, v), m(u + 0.012, f - 0.018, v - 0.004), m(u + 0.018, f - 0.034, v + 0.004)], np.array([r, r * 0.75, 0.001]) * BIG, STONE, "head", seg=5, seed=20 + i, flat=0.8)
        for i, (f, v, w) in enumerate(((0.03, 0.052, 0.0125), (0.008, 0.06, 0.014), (-0.018, 0.063, 0.015), (0.052, 0.04, 0.0105))):           # scales on its crown
            q = tree.ray_cast(Vector(m(0.013, f, 0.3)), Vector((0, 0, -1))); boulder(b, f"scale{s}{i}", np.array(q[0]), np.array(q[1]) + (0, 0.25, 0), (0, -1, 0.3), w * BIG * 0.95, w * BIG * 0.9, 0.006 * BIG, ("#6E2C28", "#96483B", "#431B1B"), "head", seed=40 + i, k=6)
        # nostril and the line of its mouth
        at = seen(tree, m(0.03, 0.09, -0.004), (0.8 * s, -0.6, 0.15)); b.add(f"nostril{s}", cutout(at, [(0.0085 * math.cos(t) * BIG, 0.0055 * math.sin(t) * BIG + 0.003 * math.cos(t) * s) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0022, 0.006, 0.006), INK, "head", fuse=False)
        at = seen(tree, m(0.04, 0.05, -0.03), (1.0 * s, -0.35, 0.0)); O = [(-0.054, 0.0105), (-0.036, -0.001), (-0.02, 0.0065), (-0.002, 0.0005), (0.014, 0.006), (0.034, -0.006), (0.047, -0.003)]
        b.add(f"mouth{s}", cutout(at, so.stroke([(u * BIG * s, v * BIG) for u, v in O], 0.0036), 0.002, 0.006, 0.012), INK, "head", fuse=False)
        b.add(f"fang{s}", outward(lick([m(0.0265, 0.072, -0.024), m(0.028, 0.0735, -0.032), m(0.028, 0.074, -0.041)], [0.0062, 0.0055, 0.0008], (1, 0, 0), 0.8)), "#D9C6A6", "head", fuse=False, surface="shell")
    # rows of small stone scales along the neck
    n = 0
    for s in (1, -1):
        for i, (Y, Z, w) in enumerate(((-0.178, 0.312, 0.014), (-0.15, 0.318, 0.015), (-0.2, 0.296, 0.012), (-0.17, 0.284, 0.014), (-0.142, 0.288, 0.015), (-0.195, 0.268, 0.011), (-0.165, 0.256, 0.0125))):
            q = tree.ray_cast(Vector((0.4 * s, Y, Z + 0.1)), Vector(unit(-s, 0, -0.28)))
            if q[0] is not None:
                p, nr = np.array(q[0]), np.array(q[1]); crag(b, f"neck{n}", [p - nr * 0.004 + (0, -w * 0.6, 0), p + nr * 0.006 + (0, w * 0.4, 0), p + nr * 0.012 + (0, w * 1.9, 0.004)], [w * 0.62, w * 0.6, 0.001], ("#5E2A28", "#84443A", "#3A1819"), "head" if Y < -0.16 else "body", seg=5, seed=n, flat=0.8); n += 1


def add_stones(b, tree):
    for s, side in ((1, "R"), (-1, "L")):
        # on the shoulder, six plates like cobbles
        for i, (X, Y, w, hh) in enumerate(((640, 382, 0.0215, 0.025), (616, 398, 0.018, 0.022), (662, 402, 0.018, 0.021), (636, 414, 0.0155, 0.018), (616, 424, 0.011, 0.012), (656, 428, 0.0115, 0.0125))):
            o = S(X, Y); q = tree.ray_cast(Vector((0.4 * s, o[1] - 0.06, o[2])), Vector(unit(-s, 0.2, 0))); p, nr = np.array(q[0]), np.array(q[1]); boulder(b, f"cobble{side}{i}", p, nr, (0, 0, 1), w, hh, 0.011, STONE, "arm" + side, seed=i + 5, k=6)
        # down the shin, splinters that stand up and out
        for i, (deg, z, L, r) in enumerate(((22, 0.115, 0.086, 0.023), (62, 0.108, 0.072, 0.021), (-16, 0.105, 0.058, 0.018), (42, 0.07, 0.044, 0.0165), (88, 0.075, 0.042, 0.015), (4, 0.066, 0.036, 0.013))):
            a = math.radians(deg); d = np.array([math.sin(a) * s, -math.cos(a), 0]); c = np.array([0.142 * s, np.interp(z, [0.05, 0.11, 0.18], [-0.13, -0.11, -0.094]), z]); q = tree.ray_cast(Vector(c + d * 0.2), Vector(-d)); p = np.array(q[0])
            crag(b, f"shin{side}{i}", [p - d * 0.012 - (0, 0, 0.012), p + d * 0.003 + (0, 0, L * 0.2), p + d * 0.0085 + (0, 0, L * 0.6), p + d * 0.013 + (0, 0, L)], [r * 0.7, r, r * 0.62, 0.0012], STONE, "arm" + side, seg=5, seed=i + 11, flat=0.7)
        # claws, three to a foot
        for nm, bone, X, x0, g, k_ in (("claw", "arm", 548, 0.146, 1.0, 1.0), ("hclaw", "leg", 740, 0.134, 0.85, 0.92)):
            for j, dx in enumerate((-0.033, 0.0, 0.033)):
                p = np.array([(x0 + dx * k_) * s, (X + 0.264 * abs(dx) * 1000 - 712) * Q, 0.0285]); w = unit(dx * 5 * s, -1, 0)
                crag(b, f"{nm}{side}{j}", [p - w * 0.016 + (0, 0, 0.002), p + w * 0.012 * g + (0, 0, 0.004), p + w * 0.034 * g - (0, 0, 0.008), p + w * 0.05 * g - (0, 0, 0.0255)], np.array([0.0145, 0.0165, 0.0115, 0.0012]) * g, CLAW, bone + side, seg=6, seed=j, flat=0.9, rough=0.04)
    # the tail's spikes, standing along its back and flanks
    L = spline(TAIL, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); mid = np.array([0.09, 0.13, 0.36]); n = 0
    for t, g in ((0.1, 0.9), (0.2, 1.0), (0.3, 1.0), (0.4, 1.0), (0.5, 0.95), (0.6, 0.9), (0.7, 0.82), (0.79, 0.7), (0.87, 0.55)):
        i = int(t * 79); w = mid - L[i]; w = unit(*(w - T[i] * (w @ T[i]))); x = np.cross(T[i], w)
        for a in ((-68, 0, 68) if n % 2 == 0 else (-105, -34, 34, 105)):
            q = math.radians(a); d = w * math.cos(q) + x * math.sin(q); h_ = tree.ray_cast(Vector(L[i] + d * 0.12), Vector(-d)); p = np.array(h_[0]) if h_[0] is not None else L[i]; l = (0.05 if abs(a) < 40 else 0.036) * g
            crag(b, f"spike{n}{a}", [p - d * 0.01, p + d * l * 0.4 + T[i] * l * 0.12, p + d * l + T[i] * l * 0.55], [0.0165 * g, 0.0125 * g, 0.001], ROCK, "tail", seg=5, seed=n + 7, flat=0.8, rough=0.1)
        n += 1


EYE = [(-1.1, -0.6), (-0.5, -0.12), (0.15, 0.3), (0.8, 0.68), (1.1, 0.55), (0.85, -0.3), (0.3, -0.8), (-0.45, -0.95)]


def caldertoise(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); add_head(k)
    tree = b.skin(VOXEL, 4)
    add_volcano(b); add_face(b, tree); add_stones(b, tree)
    ob = b.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.045)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0185, 0.0125)
    O = [(u * half[0], v * half[1]) for u, v in spline([(*q, 0) for q in EYE], per=4, closed=True)[:, :2]]; big = lambda g: [(u * g, v * g) for u, v in O]
    slit = [(0.15 * half[0] * math.cos(t) - 0.001, 0.62 * half[1] * math.sin(t) - 0.001) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    def iris(u, v):
        return ramp(np.hypot(u / half[0], v / half[1]), [(0, "#FFE37A"), (0.45, "#FFC02E"), (1, "#F2700F")])
    import bpy
    was = {o.name for o in bpy.data.objects}
    def lay(state):
        for s in (1, -1):
            f = so.Face(tree, h(0.0405, 0.046, 0.0145), unit(0.72, -0.66, 0.1), s)
            so.eye(b, f, f"eye{s}", state, [(big(1.32), INK, None, 0.0025), (big(1.0), iris, "#FFB020", 0.0045), (slit, "#5A1608", None, 0.006)], half, "#F0A050" if state in ("Shut", "Squeeze", "Smile") else INK, brow=(0.3, 0.55), line=0.42, fine=0.009)
    states(b, lay)
    for o in [ob] + [o for o in bpy.data.objects if o.name not in was and o.type == "MESH"]:
        for bone, share in (("armR", 0.3), ("armL", 0.3), ("head", 0.5), ("tail", 0.7)):
            eased(o, bone, "body", share)
    k.export(out)


if __name__ == "__main__":
    caldertoise(*args())
