# The Gigantamax Alcremie sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/alcremiegmax.py -- <the export's Alcremie-Gmax.glb> <out.glb>
# Grown from alcremie.py (sibling): the little Alcremie standing on the cake's top is the base's own hair, puffs,
# strawberries, face and eyes, built by the base's functions and set on the cake at half its size.
#
# The design, from the two pictures: a great tiered cake with the little Alcremie on its top. Largest masses first,
# as shares of the height:
#   1. a puddle of cream spread over the ground in lobes (1.0 of the height across, 0.05 thick);
#   2. the bottom tier, yellow sponge (0.68 across, 0.33 tall), white cream over its top running down in waves and a
#      white wave round its foot, big yellow stars round its side with white pearls between, a ring of white
#      dollops of cream on its top edge;
#   3. the second tier, pink (0.47 across, 0.15 tall), a lilac ribbon round it tied in a bow at the front with a
#      green four-leaf clover on the knot, a ring of small cream dollops over it;
#   4. the third tier (0.31 across), cream with red-orange flowers round it and navy blueberries round its top;
#   5. the fourth tier, rose (0.21 across), pale hearts round it;
#   6. the little Alcremie on the top (0.2 tall), a navy bow under its face;
#   7. the kit's red clouds circling the fourth tier.
# The skeleton: root, body (0, 0, 0.3); everything is on the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, inside, smoothstep, unit, polygon, on_ell, outward, max_clouds, MAX_RED,
                       args, sibling)

al = sibling("alcremie_first")
mi = al.mi

CREAM, SHADE = "#FBF6E6", "#DCCFAE"
PUDDLE = "#F6EDC8"
SPONGE, STAR, STARRIM = "#F2DE96", "#F0C238", "#CF9420"
PINK, RIBBON, RIBBONDEEP, BOW = "#EEB0C6", "#B28CC6", "#8E66A8", "#C6A2DA"
CLOVER, CLOVERDEEP = "#62A64C", "#3E7A38"
IVORY, FLOWER, FLOWERHEART, BERRY = "#F6E8DA", "#E0603A", "#F2C04A", "#2A3A70"
ROSE, HEART = "#B8566E", "#EEA0B6"
NAVY = "#2D4B80"
WHITE = "#FFFFFF"

# the tiers: (bottom, top, radius at the bottom, radius at the top)
T1 = (0.05, 0.44, 0.33, 0.29)
T2 = (0.44, 0.6, 0.225, 0.215)
T3 = (0.61, 0.71, 0.152, 0.145)
T4 = (0.71, 0.82, 0.106, 0.1)
SC = 0.5                                   # the little Alcremie on top, at half the base's size
TOP = np.array([0.0, -0.012, 0.815 - 0.12 * SC])


def drum(z0, z1, r0, r1):
    """A tier: a cylinder with rounded edges from z0 to z1, its radius going from r0 to r1."""
    def f(V):
        V = V.copy()
        rho = np.hypot(V[:, 0], V[:, 1])
        n = (rho ** 7 + np.abs(V[:, 2]) ** 7) ** (1 / 7)
        V = V / n[:, None]
        t = (V[:, 2] + 1) / 2
        w = (r0 + (r1 - r0) * t) / max(r0, r1)
        V[:, 0] *= w; V[:, 1] *= w
        return V
    r = max(r0, r1)
    return ell((0, 0, (z0 + z1) / 2), (r, r, (z1 - z0) / 2), deform=f, sub=5)


def az(P):
    return np.arctan2(P[:, 0], -P[:, 1])          # 0 at the front, + toward +X


class Placed:
    """The base's functions laid at TOP, scaled by SC, on the body bone (the form's skeleton has no head)."""
    def __init__(self, k):
        self.k = k

    def add(self, name, shape, color, bone, **kw):
        V, F = shape
        self.k.add("top" + name, (V * SC + TOP, F), color, "body", **kw)

    def paint(self, mask, color, on=None):
        self.k.paint(lambda P, m=mask: m((P - TOP) / SC) * (P[:, 2] > T4[1] - 0.01), color,
                     on=["top" + o for o in on] if on else ["top"])

    def decal(self, center, normal, half, color, **kw):
        self.k.decal(np.array(center) * SC + TOP, normal, (half[0] * SC, half[1] * SC), color, **kw)


def star_outline(n=5, inner=0.45):
    return polygon([(math.cos(a) * (1.0 if j % 2 == 0 else inner), math.sin(a) * (1.0 if j % 2 == 0 else inner))
                    for j, a in enumerate(np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi, 2 * n, endpoint=False))])


def cake(k):
    # --- 1. the puddle, its lobes turned so a hollow lies on the board's diagonal
    def lobes(V):
        V = V.copy()
        th = np.arctan2(V[:, 1], V[:, 0])
        w = 1 + 0.15 * np.cos(7 * (th - math.radians(5.8)))
        V[:, 0] *= w; V[:, 1] *= w
        return V
    k.add("puddle", ell((0, 0, 0.022), (0.5, 0.5, 0.03), deform=lobes, sub=5), PUDDLE, "body")
    k.paint(lambda P: smoothstep(0.33, 0.5, np.hypot(P[:, 0], P[:, 1])) * 0.7, SHADE, on=["puddle"])

    # --- 2. the bottom tier
    k.add("tier1", drum(*T1), SPONGE, "body")
    def frosting(P):
        a, z = az(P), P[:, 2]
        top = inside(T1[1] - 0.075 - 0.025 * np.cos(7 * a) - z, 0.004)
        foot = inside(z - (T1[0] + 0.05 + 0.015 * np.cos(9 * a + 1)), 0.004)
        return np.maximum(top, foot)
    k.paint(frosting, CREAM, on=["tier1"])
    for i in range(18):
        a = 2 * math.pi * i / 18
        c = np.array([math.sin(a) * 0.255, -math.cos(a) * 0.255, T1[1] + 0.01])
        k.add(f"dollop{i}", ell(c, (0.045, 0.045, 0.05), deform=al.teardrop), CREAM, "body")
    # big stars round the side, white pearls between
    for i in range(6):
        a = 2 * math.pi * i / 6
        p, n = on_ell((0, 0, 0.24), (0.312, 0.312, 1.0), (math.sin(a), -math.cos(a), 0))
        k.decal(p, n, (0.072, 0.072), STARRIM, outline=star_outline(), eps=0.003, rings=10, segs=100)
        k.decal(p, n, (0.056, 0.056), STAR, outline=star_outline(), eps=0.0045, rings=10, segs=100)
        b = a + math.pi / 6
        k.add(f"pearl{i}", ell((math.sin(b) * 0.315, -math.cos(b) * 0.315, 0.31), (0.022, 0.022, 0.022), sub=3),
              WHITE, "body", fuse=False, surface="skin")

    # --- 3. the second tier: pink, a lilac ribbon, a bow with a clover at the front; small dollops over it
    k.add("tier2", drum(*T2), PINK, "body")
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.52) - 0.032, 0.003), RIBBON, on=["tier2"])
    k.paint(lambda P: inside(np.abs(np.abs(P[:, 2] - 0.52) - 0.035) - 0.005, 0.002), RIBBONDEEP, on=["tier2"])
    for s in (1, -1):
        k.add(f"bow{'R' if s > 0 else 'L'}", ell((0.06 * s, -0.22, 0.525), (0.06, 0.03, 0.045), rot=(0, 18 * s, 0)),
              BOW, "body")
    k.add("knot", ell((0.0, -0.235, 0.522), (0.04, 0.03, 0.04)), BOW, "body")
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        c = np.array([math.sin(a) * 0.19, -math.cos(a) * 0.19, T2[1] + 0.008])
        k.add(f"cream{i}", ell(c, (0.034, 0.034, 0.036), deform=al.teardrop), CREAM, "body")

    # --- 4. the third tier: cream with red-orange flowers; blueberries round its top
    k.add("tier3", drum(*T3), IVORY, "body")
    for i in range(14):
        a = 2 * math.pi * i / 14
        k.add(f"berry{i}", ell((math.sin(a) * 0.118, -math.cos(a) * 0.118, T3[1] + 0.012), (0.027, 0.027, 0.025),
                               sub=3), BERRY, "body", fuse=False, surface="skin")

    # --- 5. the fourth tier: rose, pale hearts
    k.add("tier4", drum(*T4), ROSE, "body")


def cake_marks(k):
    """The patches on the cake: the clover, the flowers, the hearts."""
    G, D, Bw = srgb(CLOVER), srgb(CLOVERDEEP), srgb(BOW)
    def clover(u, v):
        c = np.tile(Bw, (len(u), 1))
        m = np.zeros(len(u), bool)
        for a in (0.25, 0.75, 1.25, 1.75):
            m |= np.hypot(u - 0.42 * math.cos(a * math.pi), v - 0.42 * math.sin(a * math.pi)) < 0.4
        c[m] = G
        c[m & (np.abs(u) < 0.06) | m & (np.abs(v) < 0.06)] = D
        return c
    kp, kn = on_ell((0.0, -0.235, 0.522), (0.04, 0.03, 0.04), (0, -1, 0))
    k.decal(kp, kn, (0.05, 0.05), clover, eps=0.003, rings=14, segs=64)
    Fw, Fh, Iv = srgb(FLOWER), srgb(FLOWERHEART), srgb(IVORY)
    def flower(u, v):
        c = np.tile(Iv, (len(u), 1))
        r, th = np.hypot(u, v), np.arctan2(v, u)
        c[r < 0.72 + 0.22 * np.abs(np.cos(2.5 * th))] = Fw
        c[r < 0.32] = Fh
        return c
    for i in range(8):
        a = 2 * math.pi * i / 8
        p, n = on_ell((0, 0, 0.66), (0.15, 0.15, 1.0), (math.sin(a), -math.cos(a), 0))
        k.decal(p, n, (0.033, 0.033), flower, eps=0.003, rings=10, segs=64)
    R_, H_ = srgb(ROSE), srgb(HEART)
    def heart(u, v):
        c = np.tile(R_, (len(u), 1))
        x, y = u * 1.25, v * 1.25 + 0.2
        c[(x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0] = H_
        return c
    for i in range(6):
        a = 2 * math.pi * i / 6 + math.pi / 6
        p, n = on_ell((0, 0, 0.765), (0.104, 0.104, 1.0), (math.sin(a), -math.cos(a), 0))
        k.decal(p, n, (0.032, 0.032), heart, eps=0.003, rings=10, segs=56)


def alcremie_gmax(src, dst):
    k = Kit(src, coat="fur")
    cake(k)
    cake_marks(k)
    # --- 7. the red clouds circling the fourth tier, the face (at 270) left clear
    for i, cl in enumerate(max_clouds((0, 0.0, 0.775), 0.2, 0.042, n=3, arc=270, turn=35, sweep=55, rise=0.25)):
        k.add(f"cloud{i}", cl, MAX_RED, "body", fuse=False, glow=MAX_RED)
    k.build(voxel=0.011, smooth=4, band=0.006, wband=0.06)

    # --- 6. the little Alcremie on the top: the base's own, a navy bow under its face, at a voxel of its own
    t = Placed(k)
    al.hair(t)
    al.face(t)
    t.add("torso", ell((0.0, -0.004, 0.17), (0.07, 0.065, 0.06)), al.CREAM, "body")
    for s in (1, -1):
        t.add(f"bow{'R' if s > 0 else 'L'}", ell((0.026 * s, -0.082, 0.205), (0.026, 0.014, 0.018),
                                                  rot=(0, 15 * s, 0)), NAVY, "body", surface="cloth")
    t.add("bowknot", ell((0.0, -0.088, 0.205), (0.012, 0.012, 0.013)), NAVY, "body", surface="cloth")
    k.build(voxel=al.VOXEL * SC * 1.35, smooth=4, band=0.004, wband=0.04, name="topper")
    k.eye_states(lambda st: mi.lay_eyes(t, st, al.HEAD_C, al.HEAD_R, al.EYE_X, al.EYE_Z, al.EYE_HALF, lid=al.CREAM,
                                         ink=al.EYE_RIM, look=al.red_eye), surface="topper")
    k.export(dst)


if __name__ == "__main__":
    alcremie_gmax(*args())
