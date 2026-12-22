# Monferno sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/monferno.py -- <the export's Monferno.glb> <out.glb>
#
# From the 3D picture: a monkey about to spring, low on bent legs with its hands open. A round orange head as wide as its
# hips; a blue mask of two lobes with a wedge of red under it; tall white eyes that an orange lid cuts on a slope; a broad
# tan muzzle split by a grin; tall ears; a lick of hair swept back; a jagged white collar; arms as thick as its legs,
# each with a golden ring, ending in long tan fingers; a tail like a cord that comes round to one side and burns at its
# end, a blob of yellow that runs up through orange into a long red tongue.
#
# The hand, the feet's toes and the fire are the line's: infernape.py takes them from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, polygon, srgb, inside, smoothstep, unit, tri, eye_look, on_ell, spline, outward, sibling, args

r = sibling("riolu")
put, ball, on_round, face_patch = r.put, r.ball, r.on_round, r.face_patch
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady

ORANGE, TAN, TAN2, WHITE = "#F7930C", "#E2C3AE", "#C9A48D", "#EFEDE8"
BLUE, RED, GOLD, INK = "#0F8EDB", "#E2262C", "#F7D322", "#2A1A14"
YELLOW, FLAME, SCARLET = "#FFD21A", "#FF8A12", "#FB3318"


# ---- the line's helpers -----------------------------------------------------------------------------------------------
def hand(k, s, name, c, d, back, size, colour, bone, spread=0.34, curl=0.35, long=1.5, thick=0.34, thumb=-1, fuse=True):
    """An open hand at c that points along d, its back toward back: a flat palm, four fingers fanned and curled a little
    toward the palm, and a thumb on one side (thumb: which way across)."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(d, back)); z = np.cross(x, d)
    put(k, s, name, ball(c, (size * 0.92, size, size * 0.6), x, z), colour, bone)
    st = dict(fuse=fuse)
    for i, t in enumerate((-1.0, -0.36, 0.3, 0.95)):
        L = size * long * (1.0 - 0.14 * abs(t))
        b = c + x * t * size * 0.66 + d * size * 0.55
        e = unit(*(d + x * t * spread))
        P = [b, b + e * L * 0.42 - z * L * curl * 0.1, b + e * L * 0.76 - z * L * curl * 0.42, b + e * L * (1.0 - 0.2 * curl) - z * L * curl * 0.85]
        put(k, s, f"{name}finger{i}", outward(tube(P, [size * thick, size * thick * 0.96, size * thick * 0.92, size * thick * 0.84], seg=10, per=4)), colour, bone, **st)
    b = c + x * thumb * size * 0.62 - d * size * 0.1
    e = unit(*(d * 0.75 + x * thumb * 0.8 - z * 0.25)); L = size * long * 0.86
    put(k, s, f"{name}thumb", outward(tube([b, b + e * L * 0.5, b + unit(*(e + d * 0.4 - z * curl * 0.6)) * L], [size * thick * 1.06, size * thick, size * thick * 0.86], seg=10, per=4)), colour, bone, **st)


def toed(k, s, name, x, y, yaw, size, colour, bone, long=1.0):
    """A monkey's foot flat on the ground, its heel under (x, y): a long sole, three thick toes and a great toe that
    stands off on the inner side."""
    q = math.radians(yaw); d = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([x, y, 0.0])
    put(k, s, name, ball(c + d * size * 0.62 * long + (0, 0, size * 0.5), (size * 0.7, size * 1.25 * long, size * 0.52), e, (0, 0, 1)), colour, bone)
    for i, (t, f, w) in enumerate(((-0.12, 1.9, 0.34), (0.32, 1.82, 0.32), (0.72, 1.6, 0.3))):
        put(k, s, f"{name}toe{i}", ball(c + e * t * size + d * size * f * long + (0, 0, size * 0.36), (size * w, size * 0.58, size * 0.36), unit(*(e - d * t * 0.25)), (0, 0, 1), sub=3), colour, bone)
    put(k, s, f"{name}great", ball(c - e * size * 0.72 + d * size * 1.12 * long + (0, 0, size * 0.36), (size * 0.3, size * 0.56, size * 0.35), unit(*(e + d * 0.55)), (0, 0, 1), sub=3), colour, bone)


def ring(s, a, b, t0, t1, reach):
    """A mask: the stretch t0..t1 of the way from a to b, a band round a limb written on +X."""
    a, b = np.array(a, float) * (s, 1, 1), np.array(b, float) * (s, 1, 1); L = np.linalg.norm(b - a); d = (b - a) / L
    def f(P):
        q = P - a; t = q @ d
        return inside(t0 * L - t, 0.003) * inside(t - t1 * L, 0.003) * (np.linalg.norm(q - np.outer(t, d), axis=1) < reach)
    return f


def burn(k, along, stops):
    """Paints a flame from its heart to its tip: along(P) gives 0..1, stops the colours at their places."""
    for (t0, _), (t1, c) in zip(stops, stops[1:]):
        if t1 > t0:
            k.paint(lambda P, t0=t0, t1=t1: smoothstep(t0, t1, along(P)), c)


# ---- Monferno ----------------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.012, 0.848]), np.array([0.208, 0.192, 0.198])
JOINTS = {1: dict(S=(0.115, 0.004, 0.592), E=(0.226, 0.05, 0.512), W=(0.292, -0.04, 0.432), C=(0.318, -0.088, 0.402), hip=(0.08, 0.012, 0.35), knee=(0.206, -0.07, 0.243), ankle=(0.208, 0.03, 0.086), yaw=32),
          -1: dict(S=(0.115, 0.0, 0.592), E=(0.23, 0.028, 0.516), W=(0.292, -0.07, 0.452), C=(0.314, -0.124, 0.434), hip=(0.08, 0.0, 0.35), knee=(0.2, -0.108, 0.25), ankle=(0.2, -0.026, 0.086), yaw=22)}


def add_body(k):
    k.add("chest", ell((0, 0.002, 0.575), (0.098, 0.082, 0.085)), ORANGE, "body")
    k.add("belly", ell((0, -0.01, 0.44), (0.124, 0.114, 0.115)), ORANGE, "body")
    k.add("rump", ell((0, 0.02, 0.352), (0.112, 0.1, 0.07)), ORANGE, "body")
    k.add("neck", tube([(0, 0, 0.6), (0, -0.004, 0.72)], [0.076, 0.082]), ORANGE, "body")
    # the pale belly, a drop: narrow at the collar, full below
    half = lambda z: np.interp(z, [0.285, 0.32, 0.38, 0.44, 0.52, 0.6, 0.68], [0.0, 0.05, 0.085, 0.089, 0.07, 0.05, 0.04])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - half(P[:, 2]), 0.0035) * (P[:, 1] < -0.02) * (P[:, 2] < 0.66), TAN, on=["chest", "belly", "rump", "neck"])
    # the collar: a sheet of white fur cut into long points, longest before
    def fur(u, v):
        a = 2 * math.pi * u + math.pi
        c = np.cos(a - 0.0)
        front = 0.5 + 0.5 * c
        n = 11
        t = 0.5 + 0.5 * tri(a * n / (2 * math.pi))
        L = (0.052 + 0.03 * front) * (0.42 + 0.95 * t)
        R = 0.078 + 0.05 * np.sin(v * 1.35) + 0.012 * t * v
        return np.stack([R * np.sin(a), -0.006 - R * 0.94 * c, 0.688 - 0.012 * front - L * v ** 1.25 + 0.012 * (1 - v)], -1)
    k.add("collar", outward(sheet(fur, 133, 9, 0.02)), WHITE, "body", fuse=False)
    k.add("collarroll", ell((0, -0.004, 0.692), (0.104, 0.098, 0.03)), WHITE, "body")


TAIL = [(0.0, 0.07, 0.37), (0.02, 0.17, 0.305), (0.075, 0.29, 0.29), (0.128, 0.375, 0.365), (0.138, 0.415, 0.49), (0.112, 0.42, 0.615)]


def add_tail(k):
    k.add("tail", tube(TAIL, [0.034, 0.028, 0.0245, 0.0235, 0.023, 0.022], seg=14), ORANGE, "tail")


def add_fire(k):
    """The tail's flame, a mesh of its own: a tongue that wavers up, thrown to one side in points. The clips swell and
    shrink the flame's bone about its joint (0, 0.42, 0.7), so the tail ends near there and the blob is the tail's."""
    F = np.array(TAIL[-1]); x, z = unit(0.85, 0.52, 0), np.array([0, 0, 1.0]); face = (0.52, -0.85, 0.17)
    at = lambda a, b, c=0.0: F + x * a + z * b + unit(*face) * c
    def tongue(name, L, R, f=0.6, bone="flame"):
        k.add(name, blade([at(*p) for p in L], R, face, f), YELLOW, bone, surface="glow")
    tongue("blob", [(0.0, -0.07), (0.006, -0.02), (0.004, 0.04), (-0.006, 0.11)], [0.04, 0.058, 0.057, 0.043], 0.72, "tail")
    tongue("main", [(0.0, 0.06), (0.004, 0.15), (0.044, 0.24), (0.044, 0.32), (0.08, 0.395), (0.1, 0.455)], [0.05, 0.047, 0.04, 0.032, 0.021, 0.009])
    tongue("left", [(0.0, 0.08), (-0.034, 0.14), (-0.03, 0.2), (-0.036, 0.25)], [0.036, 0.032, 0.02, 0.007])
    tongue("right", [(0.02, 0.13), (0.07, 0.185), (0.088, 0.235), (0.124, 0.275)], [0.034, 0.029, 0.018, 0.007])
    z0 = F[2]
    burn(k, lambda P: P[:, 2] - z0, [(0, YELLOW), (0.12, FLAME), (0.25, SCARLET)])
    k.paint(lambda P: 1 - smoothstep(0.0, 0.07, P[:, 2] - z0), YELLOW)
    k.build(voxel=0.0068, smooth=3, band=0.01, wband=0.06, name="Fire")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", tube([hip, (hip + kn) / 2 + (0.004, 0.004, 0.006), kn], [0.073, 0.068, 0.058]), ORANGE, "leg{s}")
        put(k, s, "shin", tube([kn, (kn + an) / 2 + (0.004, 0.006, 0), an, an - (0, 0.004, 0.028)], [0.054, 0.048, 0.043, 0.041]), ORANGE, "leg{s}")
        toed(k, s, "foot", an[0], an[1] + 0.018, J["yaw"], 0.073, TAN, "leg{s}", long=1.08)
        # the fur of the shin ends in a point behind the heel
        m = np.array([s, 1, 1.0]); y = an + (0, 0.03, -0.004)
        put(k, s, "spur", outward(lick([y + (0, -0.02, 0.012), y + (0.004, 0.022, 0.0), y + (0.008, 0.05, -0.022)], [0.026, 0.018, 0.002], (0, 0, 1), 0.7)), ORANGE, "leg{s}", fuse=False)
        k.paint(lambda P, a=an * m, s=s: inside(P[:, 2] - 0.066 - 0.16 * np.clip(P[:, 1] - a[1], -0.1, 0.1), 0.0035) * (P[:, 0] * s > 0.06), TAN, on=["shin"])


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "arm", tube([S, (S + E) / 2 + (0.002, 0, 0.008), E, (E + W) / 2 + (0.006, 0.004, -0.002), W], [0.05, 0.051, 0.055, 0.062, 0.062]), ORANGE, "arm{s}")
        k.paint(ring(s, S, E, 0.44, 0.76, 0.085), GOLD, on=["arm"])
        d = unit(*(C - W))
        hand(k, s, "hand", C + d * 0.012, d, (0.55, -0.25, 0.8), 0.059, TAN, "arm{s}", spread=0.55, curl=0.4, long=1.85, thick=0.32, thumb=-1)


def add_head(k):
    k.add("head", ell(H, HR), ORANGE, "head")
    k.add("lick", tube([(0, -0.02, 0.99), (0.004, 0.022, 1.046), (0.014, 0.075, 1.082), (0.032, 0.135, 1.112)], [0.07, 0.052, 0.028, 0.005]), ORANGE, "head")
    k.add("muzzle", ell((0, -0.142, 0.735), (0.132, 0.096, 0.066)), TAN, "head")
    k.add("jaw", ell((0, -0.128, 0.695), (0.108, 0.086, 0.05)), TAN, "head")
    a = lambda P: r.round_axis(P, H)
    # the muzzle's tan climbs between the eyes and under them; the cheeks are orange
    k.paint(lambda P: inside(P[:, 2] - np.interp(a(P), [0, 0.35, 0.62, 0.8], [0.81, 0.8, 0.782, 0.7]), 0.0035) * inside(a(P) - 0.78, 0.02) * (P[:, 1] < -0.05), TAN, on=["head", "muzzle", "jaw"])
    # the red wedge, then the two blue lobes over it, meeting before the brow
    L = [(0.0, 0.758), (0.13, 0.766), (0.26, 0.793), (0.36, 0.835), (0.2, 0.86)]
    face_patch(k, H, HR, (0.0, 0.82), L + [(-q, z) for q, z in L[::-1]], RED, 0.0035, n=(0, -1, 0))
    top = spline([(-0.03, 0.868, 0), (0.12, 0.897, 0), (0.28, 0.933, 0), (0.46, 0.953, 0), (0.66, 0.95, 0), (0.86, 0.925, 0), (1.0, 0.885, 0), (1.04, 0.84, 0), (0.99, 0.797, 0)], per=4)
    low = spline([(0.99, 0.797, 0), (0.85, 0.783, 0), (0.6, 0.785, 0), (0.4, 0.798, 0), (0.24, 0.815, 0), (0.1, 0.802, 0), (-0.03, 0.795, 0)], per=4)
    edge = [(q[0], q[1]) for q in np.vstack([top, low[1:]])]
    for s in (1, -1):
        face_patch(k, H, HR, (0.47, 0.868), edge, BLUE, 0.005, side=s)
    # the ears: tall ovals turned a little forward, a ring drawn in each
    for s in (1, -1):
        n = unit(0.42, -0.9, 0.0); x = unit(0.9, 0.42, 0)
        c = np.array([0.243, 0.006, 0.862])
        put(k, s, "ear", ball(c, (0.08, 0.034, 0.118), x, (0.1, 0, 1)), TAN, "ear{s}")
        def whorl(u, v):
            q = np.hypot(u, v); col = np.tile(srgb(TAN2), (len(u), 1)); m = inside(0.8 - q, 0.06)[:, None]
            return col * (1 - m) + srgb("#7D6450") * m
        k.decal((c + x * 0.014 + n * 0.034) * (s, 1, 1), n * (s, 1, 1), (0.037, 0.07), whorl, eps=0.004, rings=14, segs=56)
        k.decal((0.021 * s, -0.24, 0.748), unit(0.2 * s, -1, 0.25), (0.0065, 0.009), "#6B4636", eps=0.004, rings=5, segs=24)
    # the grin: from cheek to cheek, a tooth at one corner, the tongue below
    grin = [(-1.0, 0.95), (-0.72, 0.5), (-0.36, 0.28), (0.0, 0.2), (0.36, 0.28), (0.72, 0.5), (1.0, 0.95), (0.9, 0.2), (0.62, -0.42), (0.3, -0.76), (0.0, -0.88), (-0.3, -0.76), (-0.62, -0.42), (-0.9, 0.2)]
    c, n, half = (0, -0.225, 0.708), unit(0, -1, -0.16), (0.088, 0.036)
    k.decal(c, n, (half[0] * 1.08, half[1] * 1.22), "#6E1F20", eps=0.0035, rings=16, segs=120, outline=polygon(grin))
    k.decal((0, -0.225, 0.7025), n, (half[0] * 0.78, half[1] * 0.62), "#F2837C", eps=0.0055, rings=14, segs=100, outline=polygon([(-1, 0.75), (-0.5, 0.35), (0, 0.25), (0.5, 0.35), (1, 0.75), (0.7, -0.35), (0.3, -0.85), (0, -0.95), (-0.3, -0.85), (-0.7, -0.35)]))
    for s in (1,):
        k.decal((0.055 * s, -0.215, 0.722), unit(0.3 * s, -1, -0.1), (0.0135, 0.015), "#FBF9F4", eps=0.0075, rings=6, segs=40, outline=polygon([(-0.9, 0.7), (0.9, 0.95), (0.15, -1.0)]))


def eye(u, v):
    c = np.tile(np.array([1.0, 1.0, 1.0]), (len(u), 1))
    for d, col, e in ((np.hypot((u + 0.14) / 0.43, (v + 0.12) / 0.6) - 1, INK, 0.07), (np.hypot((u + 0.2) / 0.15, (v - 0.06) / 0.17) - 1, "#FFFFFF", 0.12), (0.36 + 0.95 * u - v + 0.14, INK, 0.04), (0.36 + 0.95 * u - v, ORANGE, 0.04)):
        m = inside(d, e)[:, None]
        c = c * (1 - m) + srgb(col) * m
    return c


def monferno(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_tail(k)
    add_legs(k)
    add_arms(k)
    add_head(k)
    k.build(voxel=0.0079, smooth=4, band=0.006, wband=0.025)
    add_fire(k)
    E = []
    for s in (1, -1):
        p, n = on_ell(H, HR, (0.45 * s, -0.88, -0.09)); n = unit(0.46 * s, -0.89, 0.02)
        E.append((steady(k, p, n, reach=0.0026), n))
    ov = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    def lay(state):
        shown = state in ("Open", "Fierce")
        f = eye_look(state, eye, srgb(ORANGE), srgb(INK), line=0.13)
        for s, (p, n) in zip((1, -1), E):
            k.decal(p, n, (0.0485, 0.0575), INK, eps=0.0035, rings=8, segs=72)
            k.decal(p, n, (0.0425, 0.0515), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.006, rings=26, segs=72)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    monferno(*args())
