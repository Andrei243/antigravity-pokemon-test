# Riolu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/riolu.py -- <the export's Riolu.glb> <out.glb>
#
# From the 3D picture: a pup that is a third head. The forehead dips in a point into a slate mask that holds two great
# orange eyes under a straight frown, runs down the short muzzle to the nose and out to the root of a long sensor each
# side, a drop that hangs from nothing to a broad end; two short thick ears; arms that widen from a thin shoulder to a
# heavy paw, a white oval on each forearm; a small slate chest torn along its lower edge over two round blue haunches;
# thin slate legs on big three-toed feet; a tail that flares like a flag. It stands ready to spring: knees bent, one
# foot before the other, both paws up before its hips.
#
# The frame, the paws, the sensors and the way the eyes are laid are the line's: lucario.py takes them from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, polygon, srgb, inside, unit, tri, eye_look, on_ell, spline, frames, loop, outward, sibling, args

BLUE, SLATE, WHITE, YELLOW = "#55B9EE", "#55626E", "#F1F3F5", "#EBDD8A"
IRIS, IRISDK, INK, LINE = "#F0500F", "#A82F08", "#1B2026", "#B4C2CC"


# ---- the line's helpers: every limb is written on +X and turned over for the left, so the two sides may differ --------
def put(k, s, name, shape, colour, bone, **kw):
    """A part written on +X, laid on the side s (1: +X, the right; -1: the left)."""
    V, F = shape
    if s < 0:
        V, F = np.asarray(V, float) * (-1, 1, 1), [list(f)[::-1] for f in F]
    k.add(name + ("R" if s > 0 else "L"), (V, F), colour, bone.format(s="R" if s > 0 else "L"), **kw)


def ball(c, r, ex, ez, sub=4, deform=None):
    """An ellipsoid with its own axes: ex across it, ez up it as nearly as may be, the third between them."""
    ex = unit(*ex); ez = np.array(ez, float); ez = unit(*(ez - ex * (ez @ ex))); ey = np.cross(ez, ex)
    V, F = ell((0, 0, 0), r, deform=deform, sub=sub)
    return V @ np.stack([ex, ey, ez]) + np.array(c, float), F


def sweep(pts, wide, deep, face, seg=20, per=8, slant=0.0):
    """A solid drawn along a curve with an oval section, wide across it and deep toward face, cut off square at its end:
    a tail that flares, a tongue of fur. slant pushes one corner of the end on and draws the other back."""
    P = spline(pts, per=per); m = len(P); t = np.linspace(0, 1, m)
    W, D = (np.interp(t, np.linspace(0, 1, len(q)), q) for q in (wide, deep))
    T, A, B = frames(P, face=face)
    q = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = [P[i] + A[i] * math.cos(a) * W[i] + B[i] * math.sin(a) * D[i] + T[i] * math.cos(a) * W[i] * slant * t[i] ** 3 for i in range(m) for a in q]
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    V += [P[0], P[-1] + T[-1] * W[-1] * 0.12]
    F += [[len(V) - 2, (j + 1) % seg, j] for j in range(seg)] + [[len(V) - 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((np.array(V), F))


def paw(k, s, name, c, d, up, size, colour, bone, toes=(-0.62, 0.0, 0.62), reach=0.72, thumb=None):
    """A paw at c that points along d, its back toward up: a round pad and three blunt toes side by side; thumb: which
    way across it a thumb lies."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(d, up)); z = np.cross(x, d)
    put(k, s, name, ball(c, (size * 0.92, size, size * 0.74), x, z), colour, bone)
    for i, t in enumerate(toes):
        put(k, s, f"{name}toe{i}", ball(c + x * t * size + d * size * (reach - 0.2 * abs(t)) - z * size * 0.12, (size * 0.36, size * 0.5, size * 0.44), x, z, sub=3), colour, bone)
    if thumb:
        put(k, s, f"{name}thumb", ball(c + x * thumb * size * 0.86 + d * size * 0.12 - z * size * 0.3, (size * 0.3, size * 0.44, size * 0.34), unit(*(x - d * 0.4 * thumb)), z, sub=3), colour, bone)


def foot(k, s, name, x, y, yaw, size, colour, bone, toes=(-0.6, 0.0, 0.6), high=0.6):
    """A foot flat on the ground: its heel under (x, y), turned out by yaw."""
    q = math.radians(yaw); d = np.array([math.sin(q), -math.cos(q), 0]); r = np.array([math.cos(q), math.sin(q), 0]); c = np.array([x, y, 0.0])
    put(k, s, name, ball(c + d * size * 0.5 + (0, 0, size * high * 0.92), (size * 0.74, size * 1.12, size * high), r, (0, 0, 1)), colour, bone)
    for i, t in enumerate(toes):
        put(k, s, f"{name}toe{i}", ball(c + r * t * size + d * size * (1.5 - 0.22 * abs(t)) + (0, 0, size * 0.42), (size * 0.36, size * 0.5, size * 0.42), r, (0, 0, 1), sub=3), colour, bone)


def on_round(H, HR, a, z, side=1):
    """The point of a head (centre H, radii HR) a radians round from straight ahead, at a height."""
    w = math.sqrt(max(1 - ((z - H[2]) / HR[2]) ** 2, 0.0))
    return np.array([H[0] + side * HR[0] * w * math.sin(a), H[1] - HR[1] * w * math.cos(a), z])


def face_patch(k, H, HR, mid, edge, colour, eps, side=1, n=None, segs=160, rings=20, **kw):
    """A crisp mark on a head: its border given as places (radians round from the front, height), laid as one patch about
    mid, which must see the whole of its border. An edge of paint between two strong colours blurs to a third."""
    c = on_round(H, HR, *mid)
    n = unit(*((c - H) / np.array(HR) ** 2)) if n is None else unit(*n)
    x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
    L = [on_round(H, HR, a, z) - c for a, z in edge]
    h = max(max(abs(q @ x), abs(q @ y)) for q in L)
    o = polygon([((q @ x) / h, (q @ y) / h) for q in L]); seen = {}
    def outline(t):
        t = round(t, 9)
        if t not in seen:
            seen[t] = min(o(t), 1.5)
        return seen[t]
    m = (side, 1, 1)
    k.decal(c * m, n * m, (h, h), colour, eps=eps, rings=rings, segs=segs, outline=outline if side > 0 else (lambda t: outline(math.pi - t)), **kw)


def round_axis(P, at):
    """Each point's angle from straight ahead about an upright axis (0 before it, pi behind)."""
    return np.abs(np.arctan2(P[:, 0] - at[0], -(P[:, 1] - at[1])))


def lay_pair(k, state, places, half, outline, look, lid, rimwide=1.13, line=0.17, up=(0, 0, 1.0)):
    """The two eyes on the slate mask: a dark rim under the open ones, a pale line for the shut."""
    shown = state in ("Open", "Fierce")
    f = eye_look(state, look, srgb(lid), srgb(INK if shown else LINE), line=line)
    for s, (p, n) in zip((1, -1), places):
        o = polygon([(s * u, v) for u, v in outline][::s])
        if shown:
            k.decal(p, n, (half[0] * rimwide, half[1] * rimwide), INK, up=up, eps=0.0035, rings=8, segs=96, outline=o)
        k.decal(p, n, half, f if s > 0 else (lambda u, v: f(-u, v)), up=up, eps=0.0055, rings=30, segs=96, outline=o)


# the frown: a straight lid from the point at the nose up to the outer corner, round below
FROWN = [(-1.0, -0.1), (-0.45, 0.28), (0.12, 0.64), (0.62, 0.94)] + [tuple(p[:2]) for p in spline([(0.62, 0.94, 0), (0.87, 0.6, 0), (0.98, 0.1, 0), (0.88, -0.42, 0), (0.6, -0.8, 0), (0.15, -0.97, 0), (-0.32, -0.88, 0), (-0.74, -0.52, 0), (-1.0, -0.1, 0)], per=4)[1:-1]]


def orange_eye(u, v, at=(0.06, -0.02), r=(0.47, 0.8), pupil=(0.18, 0.46)):
    c = np.tile(np.array([1.0, 1.0, 1.0]), (len(u), 1))
    q = np.hypot((u - at[0]) / r[0], (v - at[1]) / r[1])
    for d, col, e in ((q - 1, IRISDK, 0.05), (q - 0.84, IRIS, 0.05), (np.hypot((u - at[0]) / pupil[0], (v - at[1]) / pupil[1]) - 1, INK, 0.13)):
        m = inside(d, e)[:, None]                                                       # eased, or the rings show as steps
        c = c * (1 - m) + srgb(col) * m
    return c


# ---- Riolu ------------------------------------------------------------------------------------------------------------
H, HR = np.array([0.0, -0.008, 0.65]), np.array([0.178, 0.163, 0.155])
# each side's joints, written on +X: the left foot stands before the right
JOINTS = {1: dict(S=(0.088, 0.004, 0.445), E=(0.178, 0.03, 0.378), W=(0.216, -0.055, 0.326), P=(0.222, -0.098, 0.312), hip=(0.072, 0.012, 0.262), knee=(0.108, -0.028, 0.17), ankle=(0.13, 0.03, 0.075), yaw=26),
          -1: dict(S=(0.088, 0.0, 0.445), E=(0.18, 0.014, 0.376), W=(0.214, -0.075, 0.334), P=(0.216, -0.12, 0.326), hip=(0.072, 0.0, 0.262), knee=(0.106, -0.055, 0.172), ankle=(0.126, -0.012, 0.075), yaw=20)}


def add_body(k):
    k.add("chest", ell((0, 0.0, 0.43), (0.09, 0.076, 0.075)), SLATE, "body")
    k.add("middle", ell((0, 0.004, 0.35), (0.082, 0.074, 0.075)), SLATE, "body")
    k.add("hips", ell((0, 0.012, 0.285), (0.105, 0.09, 0.07)), BLUE, "body")
    k.add("neck", tube([(0, 0.0, 0.46), (0, -0.002, 0.55)], [0.07, 0.074]), SLATE, "body")
    # the chest's torn edge: the blue of the belly climbs into it in tall points
    def belly(P):
        a = np.arctan2(P[:, 0], -P[:, 1])
        return inside(P[:, 2] - 0.352 - 0.034 * tri(a * 5 / (2 * math.pi) + 0.5), 0.0035)
    k.paint(belly, BLUE, on=["chest", "middle", "hips"])
    k.add("collar", loop([(0.079 * math.sin(a), -0.002 - 0.077 * math.cos(a), 0.488 - 0.014 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.0125, seg=12, per=5), YELLOW, "body", fuse=False, surface="cloth")
    # the tail: out behind and up, a flag whose far edge is drawn to a corner
    k.add("tail", sweep([(0.0, 0.06, 0.27), (0.035, 0.13, 0.272), (0.085, 0.195, 0.315), (0.15, 0.245, 0.385)], [0.03, 0.045, 0.066, 0.082], [0.03, 0.036, 0.036, 0.022], (0.5, -0.85, 0.3), slant=0.42), BLUE, "tail")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", ball((hip + kn) / 2 + (0.004, 0.012, 0.022), (0.07, 0.078, 0.076), (1, 0, 0), hip - kn), BLUE, "leg{s}")
        put(k, s, "shin", tube([kn + (0, 0.012, 0.03), kn, (kn + an) / 2 + (0, 0.004, 0), an, an - (0, 0.004, 0.03)], [0.04, 0.04, 0.034, 0.033, 0.035]), SLATE, "leg{s}")
        foot(k, s, "foot", an[0], an[1], J["yaw"], 0.058, SLATE, "leg{s}")
        # the haunch ends on a clean line round the knee
        d = unit(*(kn - hip)); m = np.array([s, 1, 1.0])
        side = lambda P, s=s: (P[:, 0] * s > 0)
        k.paint(lambda P, c=(kn + d * -0.012) * m, d=d * m, side=side: inside((P - c) @ d, 0.0035) * side(P) * (P[:, 2] < 0.3), BLUE, on=["shin", "thigh"])


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWP")
        put(k, s, "arm", tube([S, (S + E) / 2 + (0.004, 0, 0.004), E, (E + W) / 2 + (0.004, 0.002, -0.003), W], [0.036, 0.034, 0.037, 0.045, 0.046]), BLUE, "arm{s}")
        d = unit(*(C - W)); up = unit(0.62, -0.1, 0.78)
        paw(k, s, "paw", C, unit(*(d + (0, 0, -0.1))), up, 0.056, BLUE, "arm{s}", thumb=-1 if s > 0 else -1)
        f = unit(*(W - E)); o = unit(*(up - f * (up @ f)))
        put(k, s, "oval", outward(ball((E * 0.35 + W * 0.65) + o * 0.036, (0.03, 0.054, 0.018), np.cross(f, o), o, sub=3)), WHITE, "arm{s}", fuse=False)


def add_head(k):
    k.add("head", ell(H, HR), BLUE, "head")
    k.add("cheeks", ell((0, -0.03, 0.594), (0.154, 0.132, 0.094)), BLUE, "head")
    k.add("muzzle", ell((0, -0.147, 0.583), (0.064, 0.074, 0.048), rot=(8, 0, 0)), BLUE, "head")
    k.add("bridge", tube([(0, -0.152, 0.628), (0, -0.184, 0.611), (0, -0.214, 0.59)], [0.032, 0.028, 0.0245]), SLATE, "head")
    # the ears: short, thick, standing off the corners of the crown
    k.add("ear", blade([(0.1, 0.004, 0.742), (0.119, 0.01, 0.8), (0.133, 0.016, 0.846), (0.139, 0.02, 0.873)], [0.07, 0.053, 0.029, 0.005], (0, 1, 0), 0.62), BLUE, "ear{s}", mirror=True)
    # the mask
    def mask(P):
        a = round_axis(P, H)
        top = np.interp(a, [0, 0.12, 0.45, 0.8, 1.1, 1.3, 1.5], [0.624, 0.632, 0.672, 0.709, 0.737, 0.741, 0.7])
        low = np.interp(a, [0, 0.13, 0.19, 0.3, 0.5, 0.78, 1.0, 1.2, 1.5], [0.563, 0.563, 0.581, 0.569, 0.548, 0.553, 0.583, 0.64, 0.7])
        return inside(P[:, 2] - top, 0.0035) * inside(low - P[:, 2], 0.0035) * (P[:, 2] > 0.52) * (P[:, 1] < 0.03)
    k.paint(mask, SLATE, on=["head", "cheeks", "muzzle", "bridge", "ear"])
    # its border again as a patch a side, crisp where paint is ragged
    top = [(-0.02, 0.622), (0.12, 0.632), (0.45, 0.673), (0.8, 0.711), (1.1, 0.74), (1.27, 0.744)]
    low = [(1.27, 0.7), (1.2, 0.655), (1.05, 0.598), (0.9, 0.568), (0.72, 0.55), (0.5, 0.546), (0.34, 0.556), (0.22, 0.578), (0.1, 0.59), (-0.02, 0.59)]
    for s in (1, -1):
        face_patch(k, H, HR, (0.62, 0.645), [(a, z + 0.006) for a, z in top] + [(a, z - 0.006) for a, z in low], SLATE, 0.003, side=s, segs=200, rings=12)
    k.paint(lambda P: inside(np.hypot(P[:, 0] / 0.026, (P[:, 2] - 0.583) / 0.023) - 1, 0.12) * (P[:, 1] < -0.208), INK, on=["bridge", "muzzle"])
    # the sensors: from a stalk at the mask's corner to a broad end, hanging out and down
    for s in (1, -1):
        L = spline([(0.15, -0.012, 0.712), (0.184, -0.002, 0.692), (0.214, 0.01, 0.654), (0.238, 0.021, 0.608), (0.252, 0.03, 0.563), (0.257, 0.034, 0.536)], n=16)
        q = np.linspace(0, 1, 16)
        put(k, s, "sensor", outward(blade(L, 0.017 + 0.052 * np.sin(np.minimum(q / 0.85, 1) * math.pi / 2) ** 1.2, unit(0.25, -1, 0.1), 0.62)), SLATE, "head", fuse=False)
        put(k, s, "stalk", tube([(0.13, -0.03, 0.708), (0.166, -0.007, 0.704)], [0.024, 0.021]), SLATE, "head")
    # its lower lip, dropped open a little
    k.decal((0, -0.187, 0.546), unit(0, -1, -0.8), (0.022, 0.011), "#8E3B40", eps=0.004, rings=8, segs=40, outline=polygon([(-1, 0.6), (0, 0.85), (1, 0.6), (0.7, -0.35), (0, -1), (-0.7, -0.35)]))


def riolu(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_legs(k)
    add_arms(k)
    add_head(k)
    k.build(voxel=0.0056, smooth=4, band=0.006, wband=0.022)
    steady = sibling("tripluma").steady
    E = []
    for s in (1, -1):
        p, n = on_ell(H, HR, (0.5 * s, -0.84, -0.14)); n = unit(0.44 * s, -0.9, 0.04)
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda state: lay_pair(k, state, E, (0.051, 0.054), FROWN, orange_eye, SLATE))
    k.export(out)


if __name__ == "__main__":
    riolu(*args())
