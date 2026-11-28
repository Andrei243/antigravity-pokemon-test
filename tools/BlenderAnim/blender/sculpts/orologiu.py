# Orologiu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orologiu.py -- <the export's Orologiu.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10214-Orologiu.jpg) and brief (CP-dex-4b-towns-more.md,
# "214. Orologiu: a clock tower"): Ceasulet grown into a clock tower of weathered stone and brass. A pointed roof of
# red-brown tiles in courses, a brass finial with the watch's own bow ring at its top. The clock block: a cream dial in
# a brass bezel set in a brass frame on its front, whose two hands are slanting brows over two dark almond eyes (a
# glower); brass panels with scrolls on its sides and a second, eyeless dial on its back. Under it an open arcade on
# four stone pillars, two bells and a pendulum hanging in it before a dark wall of gears, a third bell behind. A
# brass apron under the arcade, then two sturdy stone legs, each with a brass drum at the knee and a gear on its
# outer side, a brass band and a stone plinth for a foot. Brass arms of gears: the +X hand raised beside the dial,
# open, holding the moment still (the brief's pose, kept); the -X hand down and forward holding a spare clock hand.
# The chain the picture loops round the left leg is dropped (the brief does not name it; it widened the cell).
# Grown from Ceasulet through sibling("ceasulet"): its brass, its gears and rings, its dial's ticks, its board check.
#
# Skeleton: root, body (0, 0, 0.6), head (0, 0, 0.93), armL/armR (-+0.19, 0, 0.84), legL/legR (-+0.1, 0, 0.34).
# The roof and finial on head; the tower, the arcade and the apron on body; each leg on its leg, each arm on its arm.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, outward, srgb, inside, unit, boxy, eye_look, polygon, args, sibling

w = sibling("ceasulet")
BRASS, BRASS_DK, BRASS_LT, BRASS_DEEP, DIAL, INK = w.BRASS, w.BRASS_DK, w.BRASS_LT, w.BRASS_DEEP, w.DIAL, w.INK
STONE, STONE_DK, STONE_SH = "#ADA68F", "#8D8672", "#6B6555"
ROOF, ROOF_DK, ROOF_LT = "#7C4232", "#5A2E20", "#935140"
CORE, BELL, EYE = "#2C241E", "#B58A3A", "#1C140E"

# --- the frame ----------------------------------------------------------------------------------------------------------
BLOCK = ((0, 0, 0.752), (0.165, 0.15, 0.138))        # the clock block
FC = np.array([0.0, -0.14, 0.755])                     # the dial's centre (its lathe's base), facing -Y
FRONT_Y = -0.16                                        # the dial's front
EYE_X, EYE_Z, EYE_HALF = 0.052, -0.009, (0.037, 0.028)
LEGX = 0.122


def box(c, half, n=6.0):
    return ell(c, half, deform=boxy(n), sub=4)


def roof(k):
    """Five courses of tiles to a point, each course's foot standing out over the one below, in alternate shades."""
    z0, z1, w0, d0 = 0.888, 1.09, 0.202, 0.186
    n = 5
    for i in range(n):
        za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        ta, tb = 1 - (za - z0) / (z1 - z0), 1 - (zb - z0) / (z1 - z0)
        ov = 0.014
        pts = []
        for sx in (1, -1):
            for sy in (1, -1):
                pts.append((sx * (w0 * ta + ov), sy * (d0 * ta + ov), za - 0.006))
                pts.append((sx * max(w0 * tb, 0.012), sy * max(d0 * tb, 0.012), zb))
        k.add(f"roof{i}", hull(pts), [ROOF, ROOF_LT, ROOF, ROOF_LT, ROOF][i], "head", fuse=False, surface="shell")
    # the eave's dark lip under the first course
    k.add("eave", hull([(sx * 0.206, sy * 0.19, z) for sx in (1, -1) for sy in (1, -1) for z in (0.878, 0.886)]),
          ROOF_DK, "head", fuse=False, surface="shell")
    k.add("finial", lathe((0, 0, 1.075), (0, 0, 1), [(0, 0), (0.03, 0), (0.03, 0.012), (0.017, 0.02), (0.021, 0.04),
                                                     (0.029, 0.054), (0.02, 0.072), (0.011, 0.078), (0, 0.08)], seg=32),
          BRASS, "head", fuse=False, surface="metal")
    k.add("ring", w.torus((0, 0, 1.19), (0, -1, 0), 0.035, 0.0105), BRASS, "head", fuse=False, surface="metal")


def tower(k):
    """The clock block, the arcade's pillars and beam, the stone slab, all fused stone; the dials as solids of turning."""
    c, h = BLOCK
    k.add("block", box(c, h), STONE, "body")
    k.add("dial", lathe(FC, (0, -1, 0), [(0, 0), (0.128, 0), (0.13, 0.012), (0.126, 0.02), (0.12, 0.022),
                                         (0.114, 0.018), (0.06, 0.02), (0, 0.021)], seg=80), BRASS, "body")
    k.add("backdial", lathe((0, 0.14, 0.755), (0, 1, 0), [(0, 0), (0.118, 0), (0.12, 0.012), (0.116, 0.019),
                                                          (0.104, 0.016), (0, 0.019)], seg=72), BRASS, "body")
    k.add("beam", box((0, 0, 0.58), (0.165, 0.15, 0.024)), STONE, "body")
    for sx in (1, -1):
        for sy in (1, -1):
            k.add("pillar", box((sx * 0.13, sy * 0.115, 0.49), (0.036, 0.036, 0.1)), STONE, "body")
            # the arches' shoulders, front-back and sideways
            k.add("arch", ell((sx * 0.094, sy * 0.115, 0.555), (0.03, 0.03, 0.04)), STONE, "body")
            k.add("arch", ell((sx * 0.13, sy * 0.079, 0.555), (0.03, 0.03, 0.04)), STONE, "body")
    k.add("slab", box((0, -0.005, 0.385), (0.185, 0.165, 0.018)), STONE_DK, "body")
    k.add("core", box((0, 0.025, 0.485), (0.11, 0.022, 0.085)), CORE, "body")


def tower_paint(k):
    def rr(P, cy=None):
        return np.hypot(P[:, 0], P[:, 2] - FC[2])
    front = lambda P: inside(P[:, 1] + 0.152, 0.003)
    back = lambda P: inside(0.152 - P[:, 1], 0.003)
    inblock = lambda P: inside(np.abs(P[:, 2] - 0.752) - 0.128, 0.003)
    # the brass frame round the dial on the front, with dark corners of scroll
    k.paint(lambda P: front(P) * inblock(P) * inside(np.abs(P[:, 0]) - 0.148, 0.002), BRASS)
    k.paint(lambda P: front(P) * inblock(P) * inside(np.abs(np.abs(P[:, 0]) - 0.142) - 0.004, 0.0015)
            * inside(np.abs(P[:, 2] - 0.752) - 0.122, 0.002), BRASS_DK)
    for sx in (1, -1):
        for sz in (1, -1):
            cc = np.array([sx * 0.122, 0, 0.752 + sz * 0.104])
            k.paint(lambda P, cc=cc: front(P) * inside(np.hypot(P[:, 0] - cc[0], P[:, 2] - cc[2]) - 0.017, 0.002)
                    * inside(np.abs(np.hypot(P[:, 0] - cc[0], P[:, 2] - cc[2]) - 0.009) - 0.003, 0.0015), BRASS_DK)
    # the dial itself and its dark line, front and back
    k.paint(lambda P: inside(rr(P) - 0.113, 0.0018) * inside(P[:, 1] + 0.155, 0.002), DIAL)
    k.paint(lambda P: inside(np.abs(rr(P) - 0.116) - 0.003, 0.0012) * inside(P[:, 1] + 0.155, 0.002), BRASS_DEEP)
    k.paint(lambda P: inside(rr(P) - 0.102, 0.0018) * inside(0.15 - P[:, 1], 0.002), DIAL)
    k.paint(lambda P: inside(np.abs(rr(P) - 0.105) - 0.0028, 0.0012) * inside(0.15 - P[:, 1], 0.002), BRASS_DEEP)
    # brass panels on the sides with a scroll in each; a dark band round the block's foot and top
    side = lambda P: inside(0.158 - np.abs(P[:, 0]), 0.003)
    panel = lambda P: side(P) * inside(np.abs(P[:, 1]) - 0.118, 0.002) * inside(np.abs(P[:, 2] - 0.752) - 0.112, 0.002)
    k.paint(panel, BRASS)
    k.paint(lambda P: panel(P) * inside(np.abs(np.hypot(P[:, 1], P[:, 2] - 0.752) - 0.06) - 0.006, 0.0015), BRASS_DK)
    k.paint(lambda P: panel(P) * inside(np.hypot(P[:, 1], P[:, 2] - 0.752) - 0.018, 0.0015), BRASS_DK)
    k.paint(lambda P: panel(P) * inside(np.abs(np.abs(P[:, 1]) - 0.11) - 0.004, 0.0015), BRASS_DK)
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.622) - 0.01, 0.002), BRASS_DK, on=["block"])
    # weathering: cracks and darker blots on the stone
    rs = np.random.RandomState(214)
    for i in range(9):
        a = np.array([rs.uniform(-0.17, 0.17), rs.choice([-1, 1]) * 0.16, rs.uniform(0.4, 0.88)])
        if abs(a[0]) < 0.14 and a[2] > 0.6:
            a[0] = np.sign(a[0] + 1e-6) * 0.155
        b = a + np.array([rs.uniform(-0.02, 0.02), 0, -rs.uniform(0.03, 0.05)])
        def crack(P, a=a, b=b):
            t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            return inside(np.linalg.norm(P - (a + t[:, None] * (b - a)), axis=1) - 0.0028, 0.0015)
        k.paint(crack, STONE_SH, on=["block", "pillar", "beam"])
    for i in range(14):
        cc = np.array([rs.uniform(-0.17, 0.17), rs.uniform(-0.16, 0.16), rs.uniform(0.38, 0.88)])
        k.paint(lambda P, cc=cc: inside(np.linalg.norm(P - cc, axis=1) - 0.03, 0.012) * 0.45, STONE_DK,
                on=["block", "pillar", "beam"])


def legs(k):
    """Sturdy stone legs: thigh, a brass drum at the knee with a gear outside, shin, a brass band, a plinth."""
    for s, side in ((1, "R"), (-1, "L")):
        x = s * LEGX
        bone = f"leg{side}"
        k.add("thigh", box((x, 0, 0.285), (0.064, 0.072, 0.05)), STONE, bone)
        k.add("shin", box((x, -0.005, 0.142), (0.064, 0.072, 0.07)), STONE, bone)
        k.add("plinth", box((x, -0.02, 0.033), (0.085, 0.098, 0.033)), STONE_DK, bone)
        k.add("drum", lathe((x - 0.07, -0.006, 0.215), (1, 0, 0), [(0, 0), (0.043, 0), (0.046, 0.01), (0.046, 0.13),
                                                                   (0.043, 0.14), (0, 0.14)], seg=36),
              BRASS, bone, fuse=False, surface="metal")
        k.add("kneegear", w.gear((x + s * 0.075, -0.006, 0.215), (s, 0, 0), 0.042, 0.012, teeth=9), BRASS_LT, bone,
              fuse=False, surface="metal")
        k.add("band", hull([(x + a, -0.017 + b, z) for a in (-0.074, 0.074) for b in (-0.087, 0.087)
                            for z in (0.062, 0.08)]), BRASS_DK, bone, fuse=False, surface="metal")
        # a brass plate down the shin's front
        k.add("shinplate", hull([(x + a, -0.08, z) for a in (-0.032, 0.032) for z in (0.09, 0.19)]
                                + [(x + a, -0.068, z) for a in (-0.04, 0.04) for z in (0.085, 0.195)]),
              BRASS, bone, fuse=False, surface="metal")


def apron(k):
    """The brass apron under the arcade, its front with two scroll panels, and the brass ledge under the clock."""
    k.add("apron", hull([(sx * a, sy * b, z) for sx in (1, -1) for sy in (1, -1)
                         for a, b, z in ((0.17, 0.15, 0.368), (0.15, 0.135, 0.318))]), BRASS, "body", fuse=False,
          surface="metal")
    for sx in (1, -1):
        k.add("apronpanel", hull([(sx * a, y, z) for a in (0.02, 0.13) for y in (-0.143, -0.155)
                                  for z in (0.326, 0.36)]), BRASS_DK, "body", fuse=False, surface="metal")
    k.add("ledge", hull([(sx * a, sy * b, z) for sx in (1, -1) for sy in (1, -1)
                         for a, b, z in ((0.176, 0.162, 0.6), (0.176, 0.162, 0.616))]), BRASS_DK, "body", fuse=False,
          surface="metal")


def bell(c, scale=1.0):
    """A bell hanging from c: a lathe with a shoulder and a flared lip, closed underneath."""
    s = scale
    return lathe(c, (0, 0, -1), [(0, 0), (0.011 * s, 0), (0.017 * s, 0.006 * s), (0.021 * s, 0.022 * s),
                                 (0.025 * s, 0.04 * s), (0.034 * s, 0.054 * s), (0.034 * s, 0.059 * s),
                                 (0.022 * s, 0.056 * s), (0, 0.052 * s)], seg=28)


def arcade(k):
    """Two bells and the pendulum before the wall of gears, a third bell behind it."""
    for x, y in ((0.066, -0.062), (-0.066, -0.062), (0.0, 0.078)):
        top = np.array([x, y, 0.558])
        k.add("hanger", tube([top + (0, 0, 0.004), top - (0, 0, 0.012)], [0.006, 0.006]), BRASS_DK, "body",
              fuse=False, surface="metal")
        k.add("bell", bell(top - (0, 0, 0.01), 1.05), BELL, "body", fuse=False, surface="metal")
        k.add("clapper", ell(top - (0, 0, 0.07), (0.011, 0.011, 0.011), sub=2), BRASS_DEEP, "body", fuse=False,
              surface="metal")
    k.add("rod", tube([(0, -0.07, 0.556), (0, -0.07, 0.45)], [0.006, 0.006]), BRASS_DK, "body", fuse=False,
          surface="metal")
    k.add("bob", lathe((0, -0.066, 0.43), (0, -1, 0), [(0, -0.006), (0.032, -0.006), (0.035, 0.0), (0.032, 0.007),
                                                       (0, 0.009)], seg=32), BRASS_LT, "body", fuse=False,
          surface="metal")
    k.add("wallgear", w.gear((0.045, -0.0, 0.47), (0, -1, 0), 0.05, 0.01, teeth=10), BRASS_DK, "body", fuse=False,
          surface="metal")
    k.add("wallgear", w.gear((-0.055, -0.0, 0.5), (0, -1, 0), 0.036, 0.01, teeth=8), BRASS, "body", fuse=False,
          surface="metal")
    k.add("wallgear", w.gear((0.0, 0.05, 0.47), (0, 1, 0), 0.045, 0.01, teeth=9), BRASS_DK, "body", fuse=False,
          surface="metal")


def hands(k):
    """The clock's two hands, brows slanting down to the middle over the eyes; a pin; the back dial's hands."""
    for s in (1, -1):
        d = unit(s * 1.0, 0, 0.42)
        ez = np.cross((0, -1.0, 0), d) * s
        L = 0.104
        out = [(-0.012, -0.007), (L * 0.66, -0.0085), (L * 0.68, -0.017), (L, 0.0), (L * 0.68, 0.017),
               (L * 0.66, 0.0085), (-0.012, 0.007)]
        k.add("hand", slab(out, (0, FRONT_Y - 0.006, FC[2]), d, ez, 0.006), CORE, "body", fuse=False,
              surface="metal")
    k.add("pin", lathe((0, FRONT_Y - 0.002, FC[2]), (0, -1, 0), [(0, 0), (0.012, 0), (0.012, 0.009), (0, 0.011)],
                       seg=24), BRASS, "body", fuse=False, surface="metal")
    for ang, L in ((110, 0.085), (-25, 0.06)):
        a = math.radians(ang)
        d = np.array([math.sin(a), 0, math.cos(a)])
        ez = np.cross((0, 1.0, 0), d)
        k.add("backhand", slab([(-0.01, -0.006), (L * 0.75, -0.007), (L, 0.0), (L * 0.75, 0.007), (-0.01, 0.006)],
                               (0, 0.161 + 0.004, FC[2]), d, ez, 0.006), CORE, "body", fuse=False, surface="metal")
    k.add("backpin", lathe((0, 0.163, FC[2]), (0, 1, 0), [(0, 0), (0.01, 0), (0.01, 0.008), (0, 0.01)], seg=20),
          BRASS, "body", fuse=False, surface="metal")


def arm(k, s, side, elbow, hand, raised):
    """A brass arm of gears: a drum and gear at the shoulder, two rods and an elbow gear, a hand of three fingers."""
    bone = f"arm{side}"
    sh = np.array([s * 0.19, 0.0, 0.84])
    k.add("shoulder", lathe(sh + (s * -0.02, 0, 0), (s, 0, 0), [(0, 0), (0.05, 0), (0.054, 0.008), (0.054, 0.03),
                                                              (0.05, 0.038), (0, 0.038)], seg=36),
          BRASS, bone, fuse=False, surface="metal")
    k.add("shouldergear", w.gear(sh + (s * 0.022, 0, 0), (s, 0, 0), 0.064, 0.012, teeth=10), BRASS_LT, bone,
          fuse=False, surface="metal")
    elbow, hand = np.array(elbow, float), np.array(hand, float)
    k.add("upper", tube([sh + (s * 0.03, 0, 0), elbow], [0.031, 0.028]), BRASS, bone, fuse=False, surface="metal")
    k.add("elbow", ell(elbow, (0.036, 0.036, 0.036), sub=3), BRASS_DK, bone, fuse=False, surface="metal")
    k.add("elbowgear", w.gear(elbow + (s * 0.022, 0, 0), (s, 0, 0), 0.04, 0.01, teeth=8), BRASS_LT, bone, fuse=False,
          surface="metal")
    k.add("fore", tube([elbow, hand], [0.028, 0.025]), BRASS, bone, fuse=False, surface="metal")
    k.add("cuff", w.torus(hand + (hand - elbow) * -0.12, hand - elbow, 0.027, 0.008), BRASS_DK, bone, fuse=False,
          surface="metal")
    d = unit(*(hand - elbow))
    k.add("palm", ell(hand + d * 0.02, (0.036, 0.034, 0.034), deform=boxy(3), sub=3), BRASS, bone, fuse=False,
          surface="metal")
    if raised:
        # an open hand, its palm to the front, fingers up and spread
        base = hand + d * 0.035
        for i, ang in enumerate((-28, -8, 12)):
            a = math.radians(ang)
            fd = unit(s * math.sin(a), -0.15, math.cos(a))
            k.add("finger", tube([base + (s * (i - 1) * 0.016, 0, 0), base + (s * (i - 1) * 0.016, 0, 0) + fd * 0.03,
                                  base + (s * (i - 1) * 0.016, 0, 0) + fd * 0.055 + (0, -0.01, 0)],
                                 [0.0125, 0.012, 0.011]), BRASS, bone, fuse=False, surface="metal")
        k.add("thumb", tube([hand + (-s * 0.02, -0.005, 0.0), hand + (-s * 0.045, -0.02, 0.02)], [0.012, 0.011]),
              BRASS, bone, fuse=False, surface="metal")
    else:
        # a closed hand gripping a spare clock hand that points up and out
        for i in range(3):
            k.add("finger", tube([hand + d * 0.03 + (0, -0.02, 0.012 * (i - 1)),
                                  hand + d * 0.045 + (0, -0.035, 0.012 * (i - 1))], [0.012, 0.011]), BRASS, bone,
                  fuse=False, surface="metal")
        g = hand + d * 0.03 + (0, -0.03, 0)
        sd = unit(s * 0.35, -0.25, 1.0)
        ez = np.cross(sd, unit(0.3 * s, -1, 0))
        L = 0.24
        k.add("spear", slab([(-0.05, -0.009), (L * 0.76, -0.01), (L * 0.78, -0.024), (L, 0.0), (L * 0.78, 0.024),
                             (L * 0.76, 0.01), (-0.05, 0.009), (-0.06, 0.0)], g, sd, ez, 0.01), BRASS_DK, bone,
              fuse=False, surface="metal")


def eyes(k):
    """Two dark almond eyes under the hands, their top edge sloping down to the middle with the hands."""
    LID, ink = srgb(DIAL), srgb(INK)
    ce, cw = srgb(EYE), np.array([1.0, 1.0, 1.0])
    out = [(-1.0, -0.05), (-0.5, 0.2), (0.15, 0.55), (0.7, 0.72), (1.0, 0.35), (0.85, -0.45), (0.3, -0.85),
           (-0.3, -0.8), (-0.8, -0.45)]
    def look(u, v):
        c = np.tile(ce, (len(u), 1))
        c[((u - 0.12) / 0.17) ** 2 + ((v - 0.15) / 0.2) ** 2 < 1] = cw
        return c
    def lay(state):
        f = eye_look(state, look, LID, ink, line=0.18)
        for s in (1, -1):
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            o = out if s > 0 else [(-a, b) for a, b in out]
            k.decal((s * EYE_X + 0.001 * s, FRONT_Y, FC[2] + EYE_Z), (s * 0.05, -1, 0.0), EYE_HALF, lk,
                    outline=polygon(o), eps=0.003, rings=20, segs=56)
    return lay


def orologiu(src, dest):
    k = Kit(src, coat="shell")
    tower(k)
    legs(k)
    tower_paint(k)
    w.dial_ticks(k, FC.copy(), 0.098, lambda r: FRONT_Y, big=(0.0065, 0.014), small=(0.005, 0.01), skip=(2, 3, 9, 10))
    w.dial_ticks(k, np.array([0, 0, FC[2]]), 0.088, lambda r: 0.159, big=(0.006, 0.012), small=(0.0045, 0.009),
                 normal=(0, 1, 0))
    roof(k)
    apron(k)
    arcade(k)
    hands(k)
    arm(k, 1, "R", (0.3, -0.05, 0.72), (0.3, -0.1, 0.9), True)
    arm(k, -1, "L", (-0.29, -0.03, 0.69), (-0.25, -0.11, 0.55), False)
    k.build(voxel=0.006, smooth=3, band=0.005)
    w.board(k.ob)
    k.eye_states(eyes(k))
    k.export(dest)


if __name__ == "__main__":
    orologiu(*args())
