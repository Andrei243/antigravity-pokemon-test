# Drifloon-Carpathia (plan 46's Carpathian Drifloon, "the midsummer lantern"), on the skeleton and clips of the game's
# own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/driflooncarpathia.py -- <Drifloon-Carpathia.glb> <out.glb>
#
# Copied from drifloon.py (which builds as it is read and takes no colours, so neither sibling nor a wrap of
# Kit.build can recolour it): the same balloon, cloud, curl, knot, plus, eyes, strings and hearts, at the same places
# to the digit, so the face is Drifloon's. What the form changes, from its picture and its brief:
# - the balloon is waxed paper in warm yellow, its panels parted by darker ribs (the seams of Drifblim's script);
# - a small flame inside shows low on the +X front as a glowing tongue, the paper round it lit amber;
# - one painted orange flower high on the +X side (the picture's), a smaller one behind for the back camera;
# - the plus is pale cream with a dark ochre rim, so it reads on the yellow;
# - the knot's paper frill is a tuft of dry grass; the strings are braided grass; the hearts are woven grass.
# The rest of the line (drifblimcarpathia.py) takes its braid, tuft, flower and flame from here (sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, srgb, inside, smoothstep, unit, eye_look, polygon, args

PAPER, RIB, GLOWPAPER = "#F0CB58", "#C99A32", "#F49A3C"
CLOUD, SHADE = "#F7F8FB", "#CDD6E6"
PLUS, PLUSRIM, INK = "#F8E890", "#93681E", "#18141E"
GRASS = ("#6E7B3A", "#93984E", "#556128")
STRAW = ("#5B4127", "#7A5C34", "#6B6A35")
HEARTGRASS, TIE = "#72803C", "#4A5526"
PETAL, PETALDARK, HEARTC, LEAFG = "#F59A22", "#E06A1A", "#E2541A", "#6E8A34"
FLAME, FLAMECORE = "#FF7A1A", "#FFD23A"

C = np.array([0.0, 0.0, 0.72])
R = np.array([0.152, 0.148, 0.152])


# --- shapes the line shares -------------------------------------------------------------------------------------------
def catmull(pts, n):
    """A smooth centre line through pts, n points."""
    pts = np.array(pts, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    k = len(pts) - 1
    out = []
    for t in np.linspace(0, k, n):
        i = min(int(t), k - 1); f = t - i
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    return np.array(out)


def frames(P):
    """A frame along a centre line carried from point to point without twisting (tangent, a, b)."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(T[0], ref); a /= np.linalg.norm(a)
    A, Bs = [], []
    for t in T:
        a = a - t * np.dot(a, t); a /= np.linalg.norm(a)
        A.append(a.copy()); Bs.append(np.cross(t, a))
    return T, np.array(A), np.array(Bs)


def braid(P, strand, off, turns_per, colours):
    """A rope of len(colours) strands twisted round the centre line P: (shape, colour) for each strand. strand is a
    radius, or one radius a strand (a thin thread among thick ones)."""
    T, A, Bs = frames(P)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    radii = strand if isinstance(strand, (list, tuple)) else [strand] * len(colours)
    out = []
    for j, col in enumerate(colours):
        ph = 2 * math.pi * (s / turns_per) + 2 * math.pi * j / len(colours)
        Q = P + off * (np.cos(ph)[:, None] * A + np.sin(ph)[:, None] * Bs)
        out.append((tube(Q, [radii[j]] * len(Q), seg=8, per=1), col))
    return out


def tuft(knot, n, length, root, colours, droop, spread=1.0, start=0.0):
    """A tuft of dry grass blades hanging from a knot: (shape, colour) for each, jittered from a fixed seed."""
    rs = np.random.RandomState(11)
    out = []
    for i in range(n):
        a = math.radians(start + 360.0 * i / n + rs.uniform(-8, 8))
        d = np.array([math.sin(a), -math.cos(a), 0])
        L = length * rs.uniform(0.85, 1.15)
        p0 = knot + d * 0.4 * root + (0, 0, -0.004)
        p2 = knot + d * (0.45 * L * spread + root) + (0, 0, -L * droop)
        p1 = (p0 + p2) / 2 + d * 0.15 * L * spread
        out.append((blade([p0, p1, p2], [root, root * 0.65, 0.002], d, 0.4), colours[i % len(colours)]))
    return out


def on_surface(C, R, d):
    """The point of the balloon's ellipsoid along d from its middle, and its normal there."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    q = d / R; t = 1 / np.linalg.norm(q)
    p = C + d * t
    n = (p - C) / (R * R); n /= np.linalg.norm(n)
    return p, n


def flower(k, C, R, d, size, petal, centre, leaf, eps=0.004, petals=5, twist=0.0):
    """A painted folk flower on the balloon: separate petal patches round a centre patch, two leaves below."""
    p, n = on_surface(C, R, d)
    up = np.array([0, 0, 1.0]) - n * n[2]; up /= np.linalg.norm(up)
    side = np.cross(up, n)
    for i in range(2):                                         # two leaves under the flower, out to each side
        a = math.radians(-125 + 70 * i)
        w = math.cos(a) * side + math.sin(a) * up
        q, m = on_surface(C, R, (p + w * size * 1.05) - C)
        k.decal(q, m, (size * 0.2, size * 0.42), leaf, up=w, eps=eps)
    for i in range(petals):
        a = math.radians(90 + twist + 360.0 * i / petals)
        w = math.cos(a) * side + math.sin(a) * up
        q, m = on_surface(C, R, (p + w * size * 0.48) - C)
        k.decal(q, m, (size * 0.27, size * 0.46), petal, up=w, eps=eps + 0.0004 * (i + 1), rings=12, segs=40)
    k.decal(p, n, (size * 0.24, size * 0.24), centre, up=up, eps=eps + 0.003, rings=10, segs=36)


def flame(k, C, R, d, half, outer, core, bone="body", name="flame"):
    """The fire inside seen through the paper: a glowing tongue lying a hair off the balloon, its heart a second one."""
    p, n = on_surface(C, R, d)
    ex = np.cross((0, 0, 1.0), n); ex /= np.linalg.norm(ex)
    ez = np.cross(n, ex)
    def outline(w, h):
        """A teardrop: its point up and leaning a little, its bottom round."""
        pts = []
        for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            y = math.cos(t)
            x = math.sin(t) * math.sin(t / 2) ** 1.4 * 1.25
            pts.append((w * x + w * 0.25 * max(y, 0) ** 2, h * y))
        return pts
    k.add(name, slab(outline(half[0], half[1]), p + n * 0.003, ex, ez, 0.003), outer, bone, fuse=False, glow=outer)
    k.add(name + "core", slab(outline(half[0] * 0.5, half[1] * 0.55), p + n * 0.0055 - ez * half[1] * 0.2, ex, ez,
                              0.003), core, bone, fuse=False, glow=core)


def heart(tip, tilt, size, thick=0.013):
    """A flat, puffy heart hung upside down by its point at tip, its face to the front, turned by tilt degrees
    (drifloon.py's)."""
    t = np.linspace(0, 2 * np.pi, 721)
    hx = 16 * np.sin(t) ** 3
    hz = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    hz -= 1.5
    pa = np.arctan2(hz, hx); pr = np.hypot(hx, hz) / 17.0
    o = np.argsort(pa); pa, pr = pa[o], pr[o]
    def f(V):
        V = V.copy()
        a = np.arctan2(V[:, 2], V[:, 0])
        r = np.interp(a, pa, pr, period=2 * np.pi)
        V[:, 0] *= r; V[:, 2] *= r
        V[:, 1] *= np.sqrt(np.clip(1 - 0.6 * (V[:, 0] ** 2 + V[:, 2] ** 2), 0.05, 1))
        return V
    V, F = ell((0, 0, 0), (size, thick, size), deform=f)
    V[:, 2] -= size * 15.5 / 17
    a = math.radians(tilt)
    m = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return V @ m.T + np.array(tip) + (0, -0.002, 0.004), F


def plus_outline(w=0.42, n=6):
    """drifloon.py's plus: four arms rounded at their ends, tilted 20 degrees clockwise."""
    pts = []
    for q in range(4):
        a = q * math.pi / 2
        d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]])
        pts.append(d * w - s * w)
        e = d * (1 - w)
        for j in range(n + 1):
            t = -math.pi / 2 + math.pi * j / n
            pts.append(e + w * (math.cos(t) * d + math.sin(t) * s))
    tilt = math.radians(-20)
    m = np.array([[math.cos(tilt), -math.sin(tilt)], [math.sin(tilt), math.cos(tilt)]])
    return polygon(np.array(pts) @ m.T)


def seams(C, R, n, width, offset_deg=22.5):
    """The paper's ribs: the distance of a point from the nearest of n meridians, round the upright axis."""
    step = 2 * math.pi / n
    def dist(P):
        a = np.arctan2(P[:, 0] - C[0], -(P[:, 1] - C[1])) - math.radians(offset_deg)
        a = (a + step / 2) % step - step / 2
        return np.abs(a) * np.sqrt((P[:, 0] - C[0]) ** 2 + (P[:, 1] - C[1]) ** 2) - width
    return dist


# --- the build ----------------------------------------------------------------------------------------------------------
def build(src, out):
    k = Kit(src, coat="cloth")

    # the balloon, waxed paper
    k.add("balloon", ell(C, R), PAPER, "body")
    E = 0.003
    rib = seams(C, R, 8, 0.0032)
    k.paint(lambda P: inside(rib(P), E) * (P[:, 2] < 0.85) * (P[:, 2] > 0.6), RIB, on=["balloon"])
    # the paper lit amber round the flame, low on the +X front
    FD = unit(0.48, -0.85, -0.85)
    FP, _ = on_surface(C, R, FD)
    k.paint(lambda P: (1 - smoothstep(0.025, 0.075, np.linalg.norm(P - FP, axis=1))) * 0.85, GLOWPAPER, on=["balloon"])

    # the cloud, as drifloon.py's
    CC = np.array([-0.055, 0.02, 0.87])
    PUFFS = [(-0.07, 0.0, -0.005, 0.042), (-0.035, -0.01, 0.03, 0.046), (0.01, -0.005, 0.042, 0.048),
             (0.055, 0.0, 0.02, 0.042), (0.075, 0.005, -0.02, 0.034), (0.03, -0.02, -0.03, 0.04),
             (-0.02, -0.025, -0.03, 0.042), (-0.075, 0.01, -0.04, 0.032), (0.0, 0.035, 0.005, 0.05),
             (-0.045, 0.03, 0.0, 0.042), (0.045, 0.03, -0.01, 0.04), (0.0, 0.0, 0.0, 0.055)]
    for i, (dx, dy, dz, r) in enumerate(PUFFS):
        k.add(f"cloud{i}_", ell(CC + np.array([dx, dy, dz]), (r, r * 0.9, r * 0.85)), CLOUD, "body", surface="fur")
    k.paint(lambda P: smoothstep(CC[2] - 0.0, CC[2] - 0.045, P[:, 2]) * 0.8, SHADE, on=["cloud"])
    k.add("curl", blade([(0.015, 0.03, 0.9), (0.045, 0.03, 0.935), (0.062, 0.025, 0.968), (0.068, 0.02, 0.99)],
                        [0.016, 0.012, 0.007, 0.002], (0, 1, 0), 0.45), CLOUD, "body", fuse=False, surface="fur")

    # the knot: a little neck of straw and a tuft of dry grass hanging under the balloon
    KB = np.array([0.0, -0.01, 0.585])
    k.add("knot", ell(KB, (0.04, 0.036, 0.03)), STRAW[1], "body", surface="leaf")
    for i, (shape, col) in enumerate(tuft(KB, 11, 0.06, 0.014, STRAW, 0.75)):
        k.add(f"tuft{i}", shape, col, "body", fuse=False, surface="leaf")

    # the flame inside
    flame(k, C, R, FD, (0.021, 0.03), FLAME, FLAMECORE)

    # the strings: braided grass from the knot, bowing out and down, each ending in a woven heart
    for s, sd in ((1, "R"), (-1, "L")):
        pts = np.array([(0.04, -0.018, 0.58), (0.125, -0.03, 0.55), (0.178, -0.04, 0.46), (0.182, -0.045, 0.35),
                        (0.162, -0.05, 0.255), (0.128, -0.055, 0.195)]) * np.array([s, 1, 1])
        P = catmull(pts, 150)
        for j, (shape, col) in enumerate(braid(P, 0.0068, 0.0062, 0.05, GRASS)):
            k.add(f"string{sd}{j}", shape, col, f"arm{sd}", fuse=False, surface="leaf")
        tip = pts[-1]
        k.add(f"heart{sd}", heart(tip, -22 * s, 0.04, 0.015), HEARTGRASS, f"arm{sd}", fuse=False, surface="leaf")
        k.add(f"tie{sd}", ell(tip + (0, -0.002, 0.004), (0.011, 0.011, 0.009)), TIE, f"arm{sd}", fuse=False,
              surface="leaf")

    # the plus: pale cream in a dark ochre rim, where drifloon.py lays its plus
    dc = unit(0.02, -1, -0.16)
    k.decal(C + dc * R, dc, (0.079, 0.079), PLUSRIM, eps=0.0035, outline=plus_outline(0.4), rings=16, segs=120)
    k.decal(C + dc * R, dc, (0.07, 0.07), PLUS, eps=0.005, outline=plus_outline(0.36), rings=16, segs=120)

    # the painted flowers: one high on the +X side, as the picture has it; a smaller one behind for the back camera
    flower(k, C, R, unit(0.78, -0.42, 0.42), 0.042, PETAL, HEARTC, LEAFG)
    flower(k, C, R, unit(-0.45, 0.8, 0.15), 0.034, PETAL, HEARTC, LEAFG, twist=15)

    k.build(voxel=0.0045, smooth=3)

    # the eyes: drifloon.py's small black upright ovals, set wide, the lid the paper's yellow
    CI, CL = srgb(INK), srgb(PAPER)
    def eye(u, v):
        return np.tile(CI, (len(u), 1))
    def eyes(state):
        for s in (1, -1):
            dn = unit(s * 0.56, -0.8, 0.05)
            look = eye_look(state, eye, CL, CI, line=0.2)
            lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
            k.decal(C + dn * R, dn, (0.016, 0.024), lk, eps=0.004, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    build(*args())
