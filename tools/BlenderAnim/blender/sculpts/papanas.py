# Papanas sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/papanas.py -- <the export's Papanas.glb> <out.glb>
#
# Carpathia's papanasi (No. 10212, Fairy), from its picture (docs/art/reference/gemini/carpathia/10212-Papanas.jpg)
# and its brief (CP-dex-4b-towns-more.md, "212. Papanas: a fried doughnut"): a fat golden fried ring doughnut standing
# on its edge, its hole through from front to back, a paler fried band round the middle of its rim; sour cream poured
# over its top and running down in thick drips (the longest down its -X side and the front left of the face); dark
# berry jam over the cream, most of it on the crown and down the -X side; the doughnut ball on top for a hat, cream on
# it and jam dripping over its front; a happy face on the ring's upper bow under the cream (dark eyes with large
# catch-lights, an open smile with a pink tongue, pink cheeks); two stubby arms with mitten hands, two little feet.
# The picture's arms are flung up in joy: here they rest forward and a little down (the cheer clip raises them).
#
# Skeleton: root, body (0, 0, 0.24), head (0, 0, 0.42) for the ball, armL/armR (-+0.19, 0, 0.3), legL/legR
# (-+0.06, 0, 0.06). The ring, cream and jam on body, the ball and what is on it on head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, eye_look, args

# The palette, sampled from the picture
DOUGH, DOUGH_DK, DOUGH_LT, FRIED = "#E09A4C", "#B9662D", "#ECAE5E", "#F2C47E"
CREAM, JAM, JAM_LT = "#F7EEE0", "#4A1428", "#7A2040"
INK, BLUSH, MOUTH, TONGUE = "#3A1408", "#F09494", "#7A2418", "#F08C8C"
WHITE = np.array([1.0, 1.0, 1.0])

C = np.array([0.0, 0.0, 0.222])           # the ring's middle; its hole runs along Y
R, A, B = 0.131, 0.073, 0.088             # the ring's radius, its tube's half thickness in the ring's plane and in depth
BALL_C, BALL_R = np.array([0.0, 0.01, 0.49]), 0.068


def torus(c, R, a, b, n=96, m=40):
    """A ring standing in the X-Z plane, its tube a radial a and a depth b."""
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ph = np.linspace(0, 2 * math.pi, m, endpoint=False)
    T, P = np.meshgrid(th, ph, indexing="ij")
    er = np.stack([np.cos(T), np.zeros_like(T), np.sin(T)], -1)
    V = c + er * (R + a * np.cos(P))[..., None] + np.array([0, 1.0, 0]) * (b * np.sin(P))[..., None]
    V = V.reshape(-1, 3)
    F = [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m]
         for i in range(n) for j in range(m)]
    return V, F


def on_ring(th, ph, out=0.0):
    """A point on the ring's surface at angle th round it (radians, 0 at +X, pi/2 at the top) and ph round its tube
    (0 outward, -pi/2 the front), out past the surface, with its normal."""
    er = np.array([math.cos(th), 0, math.sin(th)])
    ey = np.array([0, 1.0, 0])
    p = C + er * (R + (A + out) * math.cos(ph)) + ey * ((B + out) * math.sin(ph))
    n = er * (math.cos(ph) / A) + ey * (math.sin(ph) / B)
    return p, n / np.linalg.norm(n)


def front(x, z):
    """The point of the ring's front face at x, z, and its normal."""
    rho = math.hypot(x, z - C[2])
    th = math.atan2(z - C[2], x)
    cph = np.clip((rho - R) / A, -1, 1)
    return on_ring(th, -math.acos(cph))


def cream_front(th):
    """How far down the front the cream reaches at th round the ring (its tube angle), scalloped."""
    side = abs(math.cos(th))
    return math.radians(-52 - 12 * side + 6 * math.sin(th * 9))


def ring_sheet(d0, d1, front_fn, back_fn, out, thick, nu=48, nv=24):
    """A layer poured over the ring from d0 to d1 degrees round it, from front_fn(th) to back_fn(th) round its tube."""
    th0, th1 = math.radians(d0), math.radians(d1)
    def at(u, v):
        P = np.zeros(u.shape + (3,))
        for i in range(u.shape[0]):
            t = th0 + (th1 - th0) * u[i, 0]
            pf, pb = front_fn(t), back_fn(t)
            for j in range(u.shape[1]):
                P[i, j] = on_ring(t, pf + (pb - pf) * v[i, j], out)[0]
        return P
    return sheet(at, nu, nv, thick)


def eye_open():
    ink = srgb(INK)
    def look(u, v):
        c = np.tile(ink, (len(u), 1))
        c[(u - 0.3) ** 2 + (v - 0.3) ** 2 < 0.32 ** 2] = WHITE
        c[(u + 0.28) ** 2 + (v + 0.4) ** 2 < 0.15 ** 2] = WHITE * 0.92
        return c
    return look


def papanas(src, dest):
    k = Kit(src, coat="shell")
    k.add("ring", torus(C, R, A, B), DOUGH, "body")
    k.add("foot", ell((0.064, -0.012, 0.034), (0.04, 0.048, 0.032)), DOUGH_DK, "leg{s}", mirror=True)

    # the arms: short and stubby, forward and a little down, mitten hands with a thumb up
    arm = [(0.16, -0.01, 0.308), (0.19, -0.04, 0.294), (0.2, -0.068, 0.28)]
    k.add("arm", tube(arm, [0.031, 0.028, 0.026]), DOUGH, "arm{s}", mirror=True)
    k.add("hand", ell((0.203, -0.086, 0.274), (0.03, 0.03, 0.034)), DOUGH, "arm{s}", mirror=True)
    k.add("thumb", ell((0.19, -0.094, 0.302), (0.012, 0.012, 0.017), rot=(0, 20, 0)), DOUGH, "arm{s}", mirror=True)

    # the ball on top, on the head bone
    k.add("bun", ell(BALL_C, (BALL_R, BALL_R * 0.96, BALL_R * 0.98)), DOUGH, "head")

    # the sour cream over the ring's top, thick, its front edge scalloped and reaching a little further down the sides
    k.add("cream", ring_sheet(30, 150, cream_front, lambda t: math.radians(72 - 18 * abs(math.cos(t))), 0.004, 0.016),
          CREAM, "body")
    # its drips, short round lobes running down the surface
    for i, (deg, ph_end, ln, w) in enumerate([(146, -95, 0.5, 0.024), (124, -92, 0.28, 0.022), (40, -95, 0.22, 0.02),
                                              (32, 10, 0.3, 0.022), (148, 40, 0.4, 0.023), (62, 62, 0.22, 0.02),
                                              (112, 66, 0.3, 0.022)]):
        t0 = math.radians(deg)
        ph0 = cream_front(t0) if ph_end < 0 else math.radians(ph_end)
        sgn = 1 if deg > 90 else -1
        pts = []
        for q in np.linspace(0, 1, 6):
            t = t0 + sgn * ln * q
            ph = ph0 + (math.radians(ph_end) - ph0) * min(1, q * 2.5) if ph_end < 0 else ph0
            pts.append(on_ring(t, ph, 0.006)[0])
        k.add(f"drip{i}", tube(pts, [w * 0.85, w * 0.8, w * 0.75, w * 0.75, w * 0.8, w * 0.95]), CREAM, "body")

    # the jam over the cream, one layer: thick on the crown behind the ball and down the -X side, a lip on +X
    jam_front = lambda t: math.radians(-6 - 34 * smoothstep(1.9, 2.6, t) + 8 * math.sin(t * 11))
    jam_back = lambda t: math.radians(40 + 8 * math.sin(t * 7))
    k.add("jam", ring_sheet(58, 152, jam_front, jam_back, 0.019, 0.013), JAM, "body")
    jam_drip = [on_ring(math.radians(150) + 0.32 * q, math.radians(-30 - 55 * q), 0.02)[0] for q in np.linspace(0, 1, 5)]
    k.add("jamdrip", tube(jam_drip, [0.02, 0.018, 0.016, 0.016, 0.019]), JAM, "body")

    # on the ball: a cap of cream, jam on it dripping over its front
    k.add("ballcream", ell(BALL_C + np.array([-0.012, 0, 0.04]), (0.058, 0.055, 0.03)), CREAM, "head")
    k.add("balljam", ell(BALL_C + np.array([0.006, 0.0, 0.066]), (0.05, 0.048, 0.018)), JAM, "head")
    bd = [BALL_C + BALL_R * unit(0.25, -0.35, 0.9), BALL_C + BALL_R * 1.02 * unit(0.28, -0.75, 0.55),
          BALL_C + BALL_R * 1.02 * unit(0.3, -0.95, 0.15)]
    k.add("balldrip", tube(bd, [0.016, 0.014, 0.016]), JAM, "head")

    # colour: the fried band round the rim, the dough deeper low down, a glint of jam
    def rim(P):
        rho = np.hypot(P[:, 0] - C[0], P[:, 2] - C[2])
        return inside(np.abs(P[:, 1]) - 0.016, 0.004) * inside(R + 0.035 - rho, 0.006)
    k.paint(lambda P: smoothstep(0.2, 0.04, P[:, 2]) * 0.6, DOUGH_DK, on=["ring", "foot"])
    k.paint(lambda P: smoothstep(0.28, 0.4, P[:, 2]) * 0.5, DOUGH_LT, on=["ring", "bun"])
    k.paint(rim, FRIED, on=["ring"])
    k.paint(lambda P: inside(np.linalg.norm(P - np.array([-0.025, -0.02, 0.442]), axis=1) - 0.02, 0.004), JAM_LT,
            on=["jam"])

    # the face: an open smile with a tongue and pink cheeks (in every eye state)
    p, n = front(0.0, 0.332)
    mi, mt, dg = srgb(MOUTH), srgb(TONGUE), srgb(DOUGH)
    def mouth(u, v):
        c = np.tile(dg, (len(u), 1))
        m = (v < 0.5) & ((u ** 2) + ((v - 0.5) / 1.4) ** 2 < 1)
        c[m] = mi
        c[m & ((u / 0.62) ** 2 + ((v + 0.6) / 0.48) ** 2 < 1)] = mt
        return c
    k.decal(p, n, (0.021, 0.018), mouth, eps=0.0025, rings=16, segs=56)
    for s in (1, -1):
        p, n = front(s * 0.082, 0.345)
        k.decal(p, n, (0.022, 0.014), BLUSH, eps=0.0024, rings=8, segs=40)

    k.build(voxel=0.0048, smooth=4, band=0.005, wband=0.05)
    board(k)

    look = eye_open()
    lid = srgb(DOUGH)
    def lay(state):
        for s in (1, -1):
            p, n = front(s * 0.044, 0.364)
            f = eye_look(state, look, lid, srgb(INK), line=0.18)
            if s < 0:
                f = (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(p, n, (0.02, 0.024), f, eps=0.0025, rings=20, segs=56)
    k.eye_states(lay)
    k.export(dest)


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: shows %.3f in a square of %.3f (%.2f); four corners %.3f (%.2f)"
          % (np.ptp(proj), sq, np.ptp(proj) / sq, 0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq))


if __name__ == "__main__":
    papanas(*args())
