# Rampardos (No. 409) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rampardos.py -- <the export's Rampardos.glb> <out.glb>
# From its two pictures: a ram. The head is four tenths of its height and goes first, bowed and turned: an egg of blue bone
# set in a black hood, two long pale horns out of its sides and a ring of short spikes round its rim, red eyes in the
# hood's edge over a small grey beak. Behind it a round grey hump of a body, a blue stripe down its spine and a blue collar
# that runs down over the shoulders, a great spike on each; small arms; bent legs with a blue band and a spike at the knee;
# a thick tail that lifts to a point. The pictures have it on one leg in mid charge: here both feet are down.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, claw, share, over, Place, follow, eyes5 = G.g, G.ramp, G.claw, G.share, G.over, G.Place, G.follow, G.eyes5
strokes = sibling("buizel").strokes

GREY, GREYLT, GREYDK = "#73808D", "#8A98A5", "#4F5A65"
BLUE, BLUELT, BLUEDK, BLACK = "#1C95DF", "#45B8F6", "#0D6DB0", "#23272C"
BONE = [(0, "#B9BBB8"), (0.25, "#DCDDD8"), (1, "#EFEFEA")]
RED, INK = "#E5173A", "#15171B"

HC, YAW, PITCH, BIG = np.array([0.0, -0.222, 0.556]), -27, -24, 1.03
TAIL = [(0.0, 0.13, 0.33), (0.05, 0.255, 0.29), (0.125, 0.365, 0.315), (0.19, 0.44, 0.405), (0.225, 0.475, 0.52)]
#            hip, knee, ankle, the foot's place and turn
LEGS = {1: [(0.12, 0.06, 0.29), (0.188, -0.055, 0.225), (0.178, 0.045, 0.105), (0.188, 0.02, 14)], -1: [(-0.12, 0.05, 0.29), (-0.19, -0.1, 0.22), (-0.186, 0.0, 0.105), (-0.198, -0.03, -14)]}
ARMS = {1: [(0.142, -0.1, 0.43), (0.21, -0.14, 0.35), (0.19, -0.235, 0.297), (0.177, -0.268, 0.281)], -1: [(-0.142, -0.1, 0.43), (-0.216, -0.16, 0.355), (-0.202, -0.258, 0.31), (-0.19, -0.293, 0.297)]}


def add_body(b):
    A = lambda n, s, c=GREY, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("belly", ell((0, 0.02, 0.365), (0.186, 0.194, 0.182), rot=(14, 0, 0)))
    A("rump", ell((0, 0.1, 0.335), (0.166, 0.15, 0.15)))
    A("hump", ell((0, 0.035, 0.495), (0.172, 0.18, 0.15), rot=(12, 0, 0)))
    A("shoulder", ell((0.12, -0.065, 0.455), (0.074, 0.084, 0.095)), mirror=True)
    A("neck", tube([(0, -0.03, 0.48), (0, -0.12, 0.505), (0, -0.18, 0.525)], [0.142, 0.125, 0.112], seg=26), bone="head")
    A("tail", tube(TAIL, [0.128, 0.102, 0.073, 0.043, 0.004], seg=24), bone="tail")
    for s, (H, K, N, (x, y, w)) in LEGS.items():
        t = "R" if s > 0 else "L"; H, K, N = np.array(H), np.array(K), np.array(N); q = math.radians(w); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([x, y, 0])
        A("thigh" + t, tube([H, (H + K) / 2 + (0.014 * s, 0.004, 0.006), K], [0.108, 0.111, 0.078], seg=24), bone="leg" + t)
        A("shin" + t, tube([K, K * 0.45 + N * 0.55 + (0, 0.008, 0), N, o + (0, 0, 0.062)], [0.075, 0.064, 0.056, 0.057], seg=20), bone="leg" + t)
        V, F = ell((0, 0, 0), (0.071, 0.093, 0.044)); V[:, 2] = np.maximum(V[:, 2], -0.036); m = np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]])
        A("foot" + t, (V @ m + o + d * 0.045 + (0, 0, 0.038), F), bone="leg" + t)


def paint_body(b):
    trunk = ["belly", "rump", "hump", "shoulder", "neck"]
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.27, 0.09), GREYDK, on=["belly", "rump", "tail"]); b.paint(lambda P: 0.5 * smoothstep(0.52, 0.6, P[:, 2]), GREYLT, on=["hump"])
    b.paint(lambda P: 0.6 * inside(P[:, 2] - 0.05, 0.03), GREYDK, on=["foot", "shin"])
    # the stripe down the spine, broad on the hump and drawn out toward the tail
    blue = lambda P: 1 - 0.0 * P[:, 0]
    half = lambda y: np.interp(y, [-0.1, 0.0, 0.08, 0.16, 0.24, 0.27], [0.062, 0.078, 0.08, 0.062, 0.02, 0.0])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - half(P[:, 1]), 0.005) * (P[:, 2] > 0.38) * (P[:, 1] > -0.1), BLUE, on=trunk + ["tail"])
    # the collar, from the nape down over each shoulder to the breast
    a = unit(0, -0.93, 0.36); c = np.array([0, -0.085, 0.47])
    b.paint(lambda P: inside(np.abs((P - c) @ a - 0.05 * np.clip((0.5 - P[:, 2]) / 0.12, -0.4, 1.0)) - 0.036, 0.005) * inside(0.392 - P[:, 2] + 2.2 * np.clip(0.105 - np.abs(P[:, 0]), 0, 1), 0.006), BLUE, on=trunk)
    for s, (H, K, N, f) in LEGS.items():                      # the band above each knee
        H, K = np.array(H), np.array(K); L = np.linalg.norm(K - H); d = (K - H) / L
        b.paint(lambda P, H=H, d=d, s=s: inside(np.abs((P - H) @ d - 0.108) - 0.032, 0.005) * inside(0.132 - P[:, 0] * s, 0.006), BLUE, on=["thigh" + ("R" if s > 0 else "L")])
    L = spline(TAIL, n=121)
    def along(P):
        return np.argmin(((P[:, None] - L[None]) ** 2).sum(2), 1) / 120
    b.paint(lambda P: inside(np.abs(along(P) - 0.56) - 0.095, 0.012) * (P[:, 1] > 0.2), BLUE, on=["tail"])


# ---- the head in its own measures: y back, z up along the dome's axis ------------------------------------------------------------
DOME = (np.array([0, -0.022, 0.052]), np.array([0.112, 0.134, 0.122]))
def add_head(b):
    h = Place(b, HC, g=BIG, yaw=YAW, pitch=PITCH); loc = lambda P: (P - h.c) @ h.M / h.g
    h.add("hood", ell((0, 0.0, 0.03), (0.142, 0.158, 0.105)), GREY)
    h.add("skull", ell((0, -0.02, -0.035), (0.118, 0.135, 0.075)), GREY)
    h.add("cheek", ell((0.07, -0.075, -0.045), (0.052, 0.07, 0.052)), GREY, both=True)
    h.add("beak", tube([(0, -0.09, -0.045), (0, -0.155, -0.058), (0, -0.195, -0.08)], [0.066, 0.048, 0.02], seg=20), GREY)
    h.add("chin", ell((0, -0.115, -0.09), (0.052, 0.06, 0.026), rot=(8, 0, 0)), GREY)
    # the black: all the hood down to a line that dips between the eyes and rises behind them
    edge = lambda q: np.interp(q[:, 1], [-0.2, -0.13, -0.09, -0.03, 0.05, 0.16], [-0.012, -0.018, -0.02, -0.018, -0.02, -0.03]) - 0.012 * np.exp(-(q[:, 0] / 0.045) ** 2) * (q[:, 1] < -0.1)
    b.paint(lambda P: inside(edge(loc(P)) - loc(P)[:, 2], 0.0045) * (np.linalg.norm(loc(P) / (0.155, 0.175, 0.15), axis=1) < 1.15), BLACK, on=["hood", "skull", "cheek", "beak", "neck"])
    b.paint(lambda P: 0.5 * inside(loc(P)[:, 2] + 0.085, 0.03), GREYDK, on=["beak", "chin", "skull"])
    c, r = DOME; V, F = ell(c, r, sub=5); n = unit(-0.1, -0.35, 0.93); q = (V - c) / r
    h.add("dome", (V, F), BLUE, fuse=False, surface="shell", tint=ramp(q @ n, [(-0.3, BLUEDK), (0.25, BLUE), (0.8, BLUELT), (1, "#6CCBFA")]))
    # the horns, and the short spikes round the rim
    def spike(name, p, d, L, w, s, bend=(0, 0, 0)):
        p, d = np.array(p, float), unit(*d); m = np.array(bend, float); sh, t = claw([p - d * 0.03, p + d * L * 0.08, p + d * L * 0.52 + m * 0.5, p + d * L + m], w, BONE, seg=16)
        V, F = sh; h.add(name, (V, F) if s > 0 else (V * (-1, 1, 1), [f[::-1] for f in F]), None, tint=t, fuse=False, surface="shell")
    for s in (1, -1):
        spike(f"horn{s}", (0.106, 0.052, 0.04), (0.74, 0.42, 0.62), 0.225, 0.05, s, bend=(0.0, -0.012, 0.022))
        for i, (az, z, L, w) in enumerate(((17, 0.022, 0.05, 0.0225), (128, 0.05, 0.062, 0.0245), (163, 0.06, 0.062, 0.0245))):
            a = math.radians(az); o = np.array([0.137 * math.sin(a), -0.153 * math.cos(a), z]); spike(f"stud{i}{s}", o, (math.sin(a) * 1.0, -math.cos(a), 0.28 if i else 0.08), L, w, s)
        spike(f"stud3{s}", (0.138, -0.03, -0.004), (0.98, -0.12, -0.12), 0.052, 0.0235, s)
    return h, loc


def add_bone(b, tree):
    for s, (H, K, N, (x, y, w)) in LEGS.items():
        t = "R" if s > 0 else "L"; q0 = math.radians(w); o = np.array([x, y, 0]) + np.array([math.sin(q0), -math.cos(q0), 0]) * 0.045
        for i, a in enumerate((-31, 0, 31)):
            q = math.radians(w + a); d = np.array([math.sin(q), -math.cos(q), 0]); p = o + d * (0.076 if a else 0.088)
            sh, c = claw([p + (0, 0, 0.036) - d * 0.02, p + d * 0.018 + (0, 0, 0.038), p + d * 0.046 + (0, 0, 0.026), p + d * 0.072 + (0, 0, 0.009)], 0.0235, BONE); b.add(f"toe{t}{i}", sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
        K = np.array(K); d = unit(0.62 * s, -0.6, 0.55); r = tree.ray_cast(Vector(K), Vector(d), 0.3); p = np.array(r[0]); sh, c = claw([p - d * 0.025, p + d * 0.008, p + d * 0.045 + (0, 0, 0.004), p + d * 0.088 + (0, 0, 0.018)], 0.041, BONE, seg=16); b.add("knee" + t, sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
        c0 = np.array([0.1 * s, -0.045, 0.46]); d = unit(0.86 * s, 0.05, 0.42); r = tree.ray_cast(Vector(c0), Vector(d), 0.3); p = np.array(r[0]); sh, c = claw([p - d * 0.025, p + d * 0.008, p + d * 0.055 + (0, 0, 0.004), p + d * 0.105 + (0, 0, 0.018)], 0.041, BONE, seg=16); b.add("spine" + t, sh, None, "body", tint=c, fuse=False, surface="shell")


def add_arms(b):
    for s, P in ARMS.items():
        t = "R" if s > 0 else "L"; S, E, W, H = [np.array(p) for p in P]; A = "arm" + t; f = unit(*(H - W))
        b.add("arm" + t, tube([S * (0.75, 1, 1), S, (S + E) / 2 + (0.006 * s, 0, 0), E], [0.052, 0.054, 0.047, 0.041], seg=18), GREY, A)
        b.add("fore" + t, tube([E, (E + W) / 2, W, H], [0.041, 0.04, 0.034, 0.032], seg=18), GREY, A)
        d = unit(*(W - E)); L = np.linalg.norm(W - E); b.paint(lambda P, E=E, d=d, L=L: inside(np.abs((P - E) @ d - L * 0.66) - 0.0165, 0.004), BLUE, on=["fore" + t])
        x = unit(*np.cross(f, (0, 0, 1.0))); z = np.cross(x, f)
        for i, (q, o) in enumerate(((-0.018, 0.0), (0.0, 0.004), (0.018, 0.0))):
            p = H + x * q + f * (0.01 + o); b.add(f"finger{t}{i}", outward(tube([p, p + f * 0.026 + z * 0.002, p + f * 0.04 - z * 0.018, p + f * 0.03 - z * 0.034], [0.0155, 0.015, 0.0125, 0.007], seg=10, per=4)), GREYDK if i == 1 else "#65717D", A, fuse=False, surface="scales")
        p = H - z * 0.006 - x * 0.03 * s; b.add("thumb" + t, outward(tube([p, p - x * 0.012 * s + f * 0.016, p + f * 0.034 - z * 0.012], [0.0145, 0.0135, 0.008], seg=10, per=4)), "#65717D", A, fuse=False, surface="scales")


EYE = [(-1.0, -0.35), (-0.55, 0.15), (0.0, 0.5), (0.5, 0.82), (0.9, 0.95), (1.0, 0.3), (0.85, -0.35), (0.35, -0.85), (-0.3, -0.95), (-0.75, -0.75)]
EYE = [tuple(p) for p in spline([(*p, 0) for p in EYE], per=4, closed=True)[:, :2]]


def look(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb(RED), (len(u), 1)), np.hypot((u + 0.02) / 0.3, (v + 0.08) / 0.46), "#1A0A0E", 0.1)
    return mix(c, np.hypot((u + 0.12) / 0.13, (v - 0.12) / 0.17), "#FFFFFF", 0.2)


def rampardos(src, out):
    k = Kit(src, coat="scales"); b = g.Bird(k)
    add_body(b); paint_body(b); h, loc = add_head(b); tree = b.skin(0.0078, 4); add_bone(b, tree)
    for s in (1, -1):
        strokes(b, h, tree, f"lip{s}", [(0, -0.092), (22 * s, -0.082), (45 * s, -0.078), (66 * s, -0.083), (76 * s, -0.092)], 0.0038, colour="#2B3138", y0=-0.06)
    ob = follow(k, lambda: b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.03), ("knee", "spine"))
    P = [h.at((0.098 * s, -0.115, -0.018)) for s in (1, -1)]; N = [h.way((0.78 * s, -0.66, 0.0)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.037, 0.031), EYE, look, GREY, INK, rim=INK, rimwide=1.2, cut=(0.12, 0.55), shut=0.9, lw=0.2)
    add_arms(b); ob = b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.03, name="arms"); share(ob, "armR", "body", 0.7); share(ob, "armL", "body", 0.7)
    k.export(out)


if __name__ == "__main__":
    rampardos(*args())
