# Oupictat sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oupictat.py -- <the export's Oupictat.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10185-Oupictat.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "185. Oupictat: a painted egg"): an egg of Bucovina painted deep red, banded round in black and gold:
# a girdle of zigzag at its foot, a red band with white ladders, a black band with a white wave and gold dots, a band
# under its cap; a black band edged in gold running over it from top to foot (on its +X front and down its -X back),
# red eight-pointed stars on it. On its front a cream panel, a triangle point down, framed in gold, with the face
# painted in it: dark glinting eyes, coral cheeks, a little open orange beak and a red star under it; black bands
# edged in gold run down from the panel's sides and cross below it. Its cap is red with gold and black stars, and a
# fine crack runs across its top, glowing with light from inside. Two tiny red feet banded in gold.
# The picture's pattern is far finer than the game draws: kept as its bands, its stars and the panel; the ladders are
# white ticks, the waves one line each. The back, unseen in the picture, carries the bands round and has a great gold
# star in a red ring where the front has its face.
#
# Skeleton: root, body (0, 0, 0.3), leg{L,R} (+-0.07, -0.02, 0.1). The egg, its crack and beak on body; the feet on
# the legs. Export: 0.63 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, tri, polygon, eye_look, args, outward

RED, RED_DK = "#9E1E26", "#7A1620"
BLACK = "#24161A"
GOLD = "#E0A23C"
CREAM = "#F4E8D2"
WHITE = "#F4EEE2"
STAR_RED = "#C8283A"
BEAK = "#E8823A"
CHEEK = "#E8806E"
LIGHT = "#FFD25A"
EYE_IRIS, EYE_PUPIL = srgb("#3A1E1A"), srgb("#140A0A")
GLINT = np.array([1.0, 1.0, 1.0])

C = np.array([0.0, 0.0, 0.345])         # the egg's middle
R = np.array([0.225, 0.2, 0.285])       # its radii
TAPER = 0.16                            # how much narrower its top is
BOT, TOP = C[2] - R[2], C[2] + R[2]
MERID = math.radians(55)                # where the band over the top crosses the front


def egg(V):
    V = V.copy()
    V[:, 0] *= 1 - TAPER * V[:, 2]
    V[:, 1] *= 1 - TAPER * V[:, 2]
    return V


def surf(az, z, out=0.0):
    """The egg's surface at an azimuth (0 the front, + toward +X) and height, pushed out by out."""
    zu = np.clip((z - C[2]) / R[2], -1, 1)
    s = math.sqrt(max(0.0, 1 - zu * zu)) * (1 - TAPER * zu)
    p = np.array([math.sin(az) * R[0] * s, -math.cos(az) * R[1] * s, z])
    n = np.array([p[0] / R[0] ** 2, p[1] / R[1] ** 2, (z - C[2]) / R[2] ** 2 * 0.8])
    n /= np.linalg.norm(n)
    return p + n * out, n


def frac(P):
    return (P[:, 2] - BOT) / (TOP - BOT)


def azim(P):
    return np.arctan2(P[:, 0], -P[:, 1])


def band(lo, hi, edge=0.003):
    return lambda P: inside(lo - frac(P), edge) * inside(frac(P) - hi, edge)


def star(points=8, inner=0.45):
    pts = []
    for i in range(points * 2):
        a = math.pi / 2 + math.pi * i / points
        r = 1.0 if i % 2 == 0 else inner
        pts.append((r * math.cos(a), r * math.sin(a)))
    return polygon(pts)


def egg_eye():
    def look(u, v):
        c = np.tile(EYE_IRIS, (len(u), 1))
        c[((u + 0.03) / 0.58) ** 2 + ((v + 0.06) / 0.62) ** 2 < 1] = EYE_PUPIL
        c[((u - 0.22) / 0.3) ** 2 + ((v - 0.32) / 0.28) ** 2 < 1] = GLINT
        return c
    return look


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    best = max(np.ptp(V[:, 0] * math.cos(math.radians(a)) + V[:, 1] * math.sin(math.radians(a)))
               for a in (31.5, -31.5, 148.5))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f: %.2f and %.2f of it"
          % (0.853 * w + 0.522 * l, best, sq, (0.853 * w + 0.522 * l) / sq, best / sq))


def oupictat(src, dest):
    k = Kit(src, coat="shell")

    k.add("egg", ell(C, R, deform=egg, sub=5), RED, "body")
    for sx in (1, -1):
        b = f"leg{'R' if sx > 0 else 'L'}"
        k.add(f"foot{b}", ell((sx * 0.078, -0.035, 0.045), (0.048, 0.058, 0.045)), RED, b)

    # The bands round it, from the foot up
    k.paint(band(0.09, 0.17), BLACK, on=["egg"])
    k.paint(lambda P: inside(np.abs(frac(P) - (0.13 + 0.022 * tri(azim(P) * 14 / (2 * math.pi)))) - 0.009, 0.003),
            GOLD, on=["egg"])
    k.paint(band(0.17, 0.182), GOLD, on=["egg"])
    # the red band's white ladders: two rails and their rungs
    k.paint(lambda P: inside(np.abs(np.abs(frac(P) - 0.235) - 0.026) - 0.005, 0.002), WHITE, on=["egg"])
    k.paint(lambda P: inside(np.abs(frac(P) - 0.235) - 0.026, 0.002)
            * inside(np.abs(np.mod(azim(P) * 36 / (2 * math.pi), 1) - 0.5) - 0.11, 0.02), WHITE, on=["egg"])
    k.paint(band(0.288, 0.3), GOLD, on=["egg"])
    k.paint(band(0.3, 0.36), BLACK, on=["egg"])
    k.paint(lambda P: inside(np.abs(frac(P) - (0.33 + 0.012 * np.sin(azim(P) * 16))) - 0.006, 0.002), WHITE,
            on=["egg"])
    k.paint(band(0.36, 0.372), GOLD, on=["egg"])
    # the band under the cap
    k.paint(band(0.69, 0.702), GOLD, on=["egg"])
    k.paint(band(0.702, 0.77), BLACK, on=["egg"])
    k.paint(lambda P: inside(np.abs(frac(P) - (0.736 + 0.013 * np.sin(azim(P) * 18))) - 0.0065, 0.002), GOLD,
            on=["egg"])
    k.paint(band(0.77, 0.782), GOLD, on=["egg"])

    # The band over the top, black edged in gold: on the +X front, down the -X back
    nrm = np.array([math.cos(MERID), math.sin(MERID), 0.0])
    def merid(width):
        return lambda P: inside(np.abs(P @ nrm) - width, 0.003) * inside(0.09 - frac(P), 0.003)
    k.paint(merid(0.046), GOLD, on=["egg"])
    k.paint(merid(0.036), BLACK, on=["egg"])

    # Black bands down from the panel's sides, crossing below it
    def diag(width):
        def m(P):
            s = azim(P) * 0.22
            z = P[:, 2]
            d = np.minimum(np.abs(np.abs(s) - 0.86 * (z - 0.29) - 0.04), 9)
            return inside(d - width, 0.003) * inside(np.abs(azim(P)) - 1.1, 0.02) * inside(0.372 - frac(P), 0.003) \
                * inside(frac(P) - 0.69, 0.003)
        return m
    k.paint(diag(0.024), GOLD, on=["egg"])
    k.paint(diag(0.015), BLACK, on=["egg"])

    # The feet: red, a gold band round each
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.05) - 0.008, 0.003), GOLD, on=["foot"])

    # The cream panel, a triangle point down, framed in gold, with the face's marks
    tri_out = polygon([(-1.0, 0.72), (-0.86, 0.92), (0.86, 0.92), (1.0, 0.72), (0.14, -0.96), (-0.14, -0.96)])
    pc, pn = surf(0.0, 0.4)
    k.decal(pc, pn, (0.182, 0.138), GOLD, eps=0.0022, outline=tri_out, rings=18, segs=96)
    k.decal(pc, pn, (0.162, 0.122), CREAM, eps=0.0036, outline=tri_out, rings=18, segs=96)
    # a red sawtooth along its top edge
    for i in range(5):
        x = -0.08 + 0.04 * i
        p, n = surf(x / 0.2, 0.49)
        k.decal(p, n, (0.012, 0.012), STAR_RED, eps=0.0046, outline=polygon([(-1, 1), (1, 1), (0, -1)]), rings=6,
                segs=24)
    for sx in (1, -1):
        p, n = surf(sx * 0.42, 0.392)
        k.decal(p, n, (0.022, 0.014), CHEEK, eps=0.0046, rings=8, segs=36)
    p, n = surf(0.0, 0.335)
    k.decal(p, n, (0.026, 0.026), STAR_RED, eps=0.0046, outline=star(8, 0.42), rings=6, segs=64)

    # Stars on the band over the top (red), and on the cap and the red ground (gold and black)
    for f in (0.24, 0.43, 0.55, 0.63, 0.84):
        for az in (MERID, MERID + math.pi):
            z = BOT + f * (TOP - BOT)
            if f < 0.3 and az > math.pi:
                continue
            p, n = surf(az, z)
            k.decal(p, n, (0.024, 0.024), STAR_RED, eps=0.0036, outline=star(8, 0.42), rings=6, segs=64)
    for az, f, sz in ((-0.9, 0.86, 0.03), (0.0, 0.88, 0.028), (2.2, 0.86, 0.03), (-2.4, 0.87, 0.03),
                      (-1.15, 0.55, 0.026), (-1.45, 0.44, 0.024), (1.7, 0.5, 0.026), (2.6, 0.62, 0.024),
                      (-2.2, 0.44, 0.024), (1.35, 0.63, 0.022)):
        p, n = surf(az, BOT + f * (TOP - BOT))
        k.decal(p, n, (sz, sz), BLACK, eps=0.0026, outline=star(8, 0.42), rings=6, segs=64)
        k.decal(p, n, (sz * 0.62, sz * 0.62), GOLD, eps=0.0038, outline=star(8, 0.42), rings=6, segs=64)
    p, n = (np.array([0, 0.0, TOP]), np.array([0, 0, 1.0]))
    k.decal(p - (0, 0, 0.002), n, (0.04, 0.04), BLACK, up=(0, 1, 0), eps=0.0026, outline=star(8, 0.42), rings=10,
            segs=96)
    k.decal(p - (0, 0, 0.002), n, (0.026, 0.026), GOLD, up=(0, 1, 0), eps=0.0038, outline=star(8, 0.42), rings=10,
            segs=96)
    # The back's great star in a red ring where the front has its face
    p, n = surf(math.pi, 0.39)
    k.decal(p, n, (0.1, 0.1), GOLD, eps=0.0022, rings=16, segs=64)
    k.decal(p, n, (0.088, 0.088), STAR_RED, eps=0.003, rings=16, segs=64)
    k.decal(p, n, (0.08, 0.08), GOLD, eps=0.0038, outline=star(8, 0.45), rings=14, segs=128)
    k.decal(p, n, (0.03, 0.03), BLACK, eps=0.0046, outline=star(8, 0.45), rings=10, segs=96)

    # The crack across its top, glowing from inside: a zigzag from the -X side over the front to the +X side
    pts = []
    for i, az in enumerate(np.linspace(-1.7, 1.7, 21)):
        f = 0.85 + (0.026 if i % 2 else -0.014) + 0.03 * math.cos(az)
        pts.append(surf(az, BOT + f * (TOP - BOT), out=-0.002)[0])
    k.add("crack", outward(tube(pts, [0.0078] * len(pts), seg=10, per=3)), LIGHT, "body", fuse=False, glow=LIGHT,
          surface="shell")

    # The little open beak: an upper and a lower point
    bc, bn = surf(0.0, 0.384)
    up, side = np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
    k.add("beak", hull([bc - side * 0.028 + up * 0.015 - bn * 0.01, bc + side * 0.028 + up * 0.015 - bn * 0.01,
                        bc + up * 0.026 - bn * 0.01, bc - up * 0.002 - bn * 0.01, bc + bn * 0.042 - up * 0.004]),
          BEAK, "body", fuse=False, surface="shell")
    k.add("beaklow", hull([bc - side * 0.016 - up * 0.006 - bn * 0.01, bc + side * 0.016 - up * 0.006 - bn * 0.01,
                           bc - up * 0.02 - bn * 0.01, bc + bn * 0.022 - up * 0.016]), "#C8602A", "body", fuse=False,
          surface="shell")

    k.build(voxel=0.0055, smooth=3, band=0.004, wband=0.05)
    board(k.ob)

    look = egg_eye()
    def eyes(state):
        for sx in (1, -1):
            p, n = surf(sx * 0.27, 0.418)
            f = eye_look(state, look, srgb(CREAM), EYE_PUPIL, line=0.17)
            lk = f if sx > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(p, n, (0.022, 0.026), lk, eps=0.0052, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    oupictat(*args())
