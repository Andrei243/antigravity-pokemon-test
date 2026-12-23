# Mastiffang (No. 2210 of our own, grown from Granbull) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mastiffang.py -- <the export's Mastiffang.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2210-Mastiffang.jpg): Granbull grown into a mastiff that stands
# hunched like a wrestler: the coat gone a deep mauve, a barrel of a belly in pale rose with a cream blaze on the chest,
# arms as thick as its legs hanging to fists at the knees, short bent legs with buff claws. The head is carried low before
# the shoulders, all jowl and underjaw, two ivory tusks standing up beside the snout, small folded ears where Granbull's
# were wide. The bib has become a broad steel-blue collar with bright studs, and behind it a short cape of pink fur lies
# over the shoulders and runs to a point down the back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, sheet, lathe, srgb, inside, smoothstep, unit, polygon, spline, outward, on_ell, sibling, args

Bird = sibling("glacirune").Bird
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

COAT, DEEP, ROSE, CREAM = "#A3758F", "#83597C", "#D8A9B5", "#EED9CB"
EAR = "#7E5468"
FUR, FUR_LIGHT, FUR_DARK = "#E09CC6", "#E8AACE", "#CC8DBB"
COLLAR, COLLAR_DARK, STUD = "#54546E", "#3C3A52", "#C9C8D8"
IVORY, CLAW, NOSE, INK, MAW = "#F5E8D2", "#E2C9B4", "#4A3546", "#2C1E2C", "#3A2030"

H, HR = np.array([0, -0.115, 0.655]), np.array([0.1, 0.098, 0.082])         # the skull
CC, CU = np.array([0, -0.052, 0.572]), unit(0, -0.7, -0.72)                  # the collar's middle, and the way down it to the front
CN = np.array([0, CU[2], -CU[1]])                                            # its axis, up and forward
CRX, CRY = 0.134, 0.146





def add_body(b):
    b.add("belly", ell((0, -0.03, 0.315), (0.163, 0.158, 0.165)), COAT, "body")
    b.add("chest", ell((0, -0.015, 0.435), (0.178, 0.135, 0.105)), COAT, "body")
    b.add("pec", ell((0.07, -0.1, 0.425), (0.085, 0.058, 0.055), rot=(0, -10, 0)), COAT, "body", mirror=True)
    b.add("rump", ell((0, 0.05, 0.27), (0.15, 0.12, 0.125)), COAT, "body")
    b.add("hump", ell((0, 0.06, 0.48), (0.17, 0.125, 0.125)), COAT, "body")
    b.add("lat", ell((0.165, 0.015, 0.345), (0.05, 0.06, 0.075)), COAT, "body", mirror=True)

    # the legs: thick thighs level with the belly, short shins, broad clawed feet set wide
    b.add("thigh", ell((0.125, 0.0, 0.185), (0.082, 0.1, 0.098), rot=(0, 18, 0)), COAT, "leg{s}", mirror=True)
    b.add("shin", tube([(0.15, -0.012, 0.15), (0.158, 0.008, 0.085), (0.158, -0.004, 0.05)], [0.062, 0.05, 0.05]), COAT, "leg{s}", mirror=True)
    b.add("foot", ell((0.16, -0.035, 0.036), (0.06, 0.072, 0.036)), COAT, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.034, 0.0, 0.034)):
        y = -0.092 + 6 * dx * dx
        b.add(f"toe{i}", ell((0.163 + dx, y, 0.027), (0.0205, 0.028, 0.0265)), COAT, "leg{s}", mirror=True)
        b.add(f"claw{i}", lick([(0.163 + dx, y - 0.016, 0.03), (0.163 + dx * 1.05, y - 0.034, 0.025), (0.163 + dx * 1.1, y - 0.049, 0.006)], [0.0115, 0.0095, 0.0015], (1, 0, 0), 0.85), CLAW, "leg{s}",
              fuse=False, mirror=True, surface="shell")
def add_arms(b):
    """The arms, a piece of their own so that no skin is drawn from them to the flanks as they swing: hung from the
    shoulders under the cape, bent, the fists before the knees."""
    b.add("shoulder", ell((0.19, -0.005, 0.43), (0.078, 0.082, 0.085)), COAT, "arm{s}", mirror=True)
    b.add("arm", tube([(0.198, -0.002, 0.42), (0.226, 0.008, 0.345), (0.232, -0.03, 0.275), (0.226, -0.082, 0.222)], [0.062, 0.062, 0.062, 0.054]), COAT, "arm{s}", mirror=True)
    F = np.array([0.224, -0.108, 0.196])
    b.add("fist", ell(F, (0.056, 0.052, 0.052)), COAT, "arm{s}", mirror=True)
    for i, dx in enumerate((-0.034, -0.0115, 0.0115, 0.034)):
        b.add(f"finger{i}", tube([F + (dx, -0.034, 0.018), F + (dx, -0.05, -0.012), F + (dx, -0.03, -0.042)], [0.0165, 0.0175, 0.015]), COAT, "arm{s}", mirror=True)
        b.add(f"nail{i}", ell(F + (dx, -0.0385, -0.052), (0.008, 0.01, 0.0095), sub=2), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    b.add("thumb", tube([F + (-0.045, 0.0, 0.012), F + (-0.054, -0.035, 0.0), F + (-0.036, -0.055, -0.006)], [0.018, 0.018, 0.014]), COAT, "arm{s}", mirror=True)


def add_head(b):
    b.add("neck", ell((0, -0.045, 0.575), (0.12, 0.115, 0.1)), COAT, "head")
    b.add("skull", ell(H, HR), COAT, "head")
    b.add("snout", ell((0, -0.2, 0.632), (0.062, 0.05, 0.036)), ROSE, "head")
    b.add("jowl", ell((0.09, -0.15, 0.556), (0.043, 0.064, 0.078), rot=(8, 6, 0)), ROSE, "head", mirror=True)
    b.add("flew", ell((0.052, -0.205, 0.612), (0.038, 0.04, 0.032)), ROSE, "head", mirror=True)
    b.add("jaw", ell((0, -0.186, 0.543), (0.078, 0.072, 0.05)), ROSE, "head")
    L = [(0.084, -0.196, 0.542), (0.068, -0.23, 0.565), (0.036, -0.254, 0.584), (0, -0.26, 0.588)]
    L += [(-x, y, z) for x, y, z in L[2::-1]]
    b.add("lip", tube(L, [0.013, 0.018, 0.019, 0.019, 0.019, 0.018, 0.013]), ROSE, "head")
    # the heavy brow: a roll over each eye, coming down to the nose, and a furrow's roll between
    b.add("brow", tube([(0.092, -0.15, 0.69), (0.068, -0.184, 0.706), (0.04, -0.205, 0.698), (0.022, -0.212, 0.676)], [0.014, 0.0185, 0.0185, 0.012]), COAT, "head", mirror=True)
    b.add("bridge", tube([(0, -0.17, 0.71), (0, -0.206, 0.68), (0, -0.23, 0.655)], [0.022, 0.018, 0.022]), COAT, "head")
    b.add("bag", tube([(0.08, -0.172, 0.65), (0.055, -0.196, 0.644), (0.034, -0.21, 0.652)], [0.01, 0.0125, 0.01]), COAT, "head", mirror=True)
    b.add("nose", ell((0, -0.249, 0.653), (0.027, 0.015, 0.0165), deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="shell")
    # the tusks, from the corners of the under lip up beside the snout, and two small teeth between
    b.add("tusk", lick([(0.062, -0.234, 0.57), (0.07, -0.256, 0.596), (0.076, -0.263, 0.624), (0.076, -0.256, 0.656)], [0.019, 0.0185, 0.0135, 0.0015], (0, 1, 0), 0.9), IVORY, "head", fuse=False, mirror=True, surface="shell")
    b.add("tooth", lick([(0.034, -0.246, 0.59), (0.036, -0.253, 0.606), (0.037, -0.252, 0.625)], [0.0105, 0.0085, 0.0012], (0, 1, 0), 0.9), IVORY, "head", fuse=False, mirror=True, surface="shell")
    # the ears: small flaps that rise at the skull's corners and fold down outward
    b.add("ear", outward(blade([(0.052, -0.078, 0.692), (0.086, -0.088, 0.706), (0.116, -0.102, 0.686), (0.136, -0.112, 0.644), (0.146, -0.118, 0.592)], [0.02, 0.029, 0.033, 0.024, 0.002], (0.3, -1, 0.1), 0.36)), EAR, "ear{s}", fuse=False, mirror=True)      # peaked low and hung to a point: a round ear on fur is a bear's


def add_collar(b):
    x = np.array([1.0, 0, 0])
    def at(u, v):
        th = -math.pi / 2 + 2 * math.pi * u                                        # the seam up behind
        s = (v - 0.5) * 0.052; r = 1 + 0.05 * (np.abs(2 * v - 1) < 0.9)
        return CC + x * (np.cos(th) * CRX * r)[..., None] + CU * (np.sin(th) * CRY * r)[..., None] + CN * s[..., None]
    b.add("collar", outward(sheet(at, 81, 9, 0.013)), COLLAR, "body", fuse=False, surface="metal")
    for v, nm in ((0.0, "a"), (1.0, "b")):
        P = np.array([at(np.array(q), np.array(v)) for q in np.linspace(0, 1, 40, endpoint=False)])
        from sculptkit import loop
        b.add("rim" + nm, loop(P, 0.0062, seg=8, per=2), COLLAR_DARK, "body", fuse=False, surface="metal")
    for i in range(13):
        th = -math.pi / 2 + 2 * math.pi * (i + 0.5) / 13
        p = CC + x * math.cos(th) * CRX * 1.05 + CU * math.sin(th) * CRY * 1.05
        n = unit(*(x * math.cos(th) / CRX + CU * math.sin(th) / CRY))
        b.add(f"stud{i}", lathe(p, n, [(0, 0), (0.0145, 0), (0.0145, 0.008), (0.007, 0.022), (0, 0.033)], seg=12), STUD, "body", fuse=False, surface="metal")


def add_cape(b):
    """The short cape: a mass over the shoulders and the hump, its fur laid on it in rows whose points break its edge."""
    b.add("cape", ell((0, 0.055, 0.508), (0.182, 0.138, 0.128)), FUR, "body")
    b.add("capeback", ell((0, 0.1, 0.4), (0.142, 0.092, 0.145)), FUR, "body")
    b.add("capeside", ell((0.185, 0.004, 0.462), (0.092, 0.096, 0.078), rot=(0, 22, 0)), FUR, "body", mirror=True)
    tree = b.skin(0.0075)
    rs = np.random.RandomState(2210); n = 0
    def lay(a, z, L, w, tone, out_=0.16):
        nonlocal n
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0]); o = np.array([0, 0.045, z]) + d * 0.5; out_ *= 1 + 1.2 * max(0, (0.44 - z) / 0.15)
        q = tree.ray_cast(Vector(o), Vector(-d))
        if q[0] is None:
            return
        p, m = np.array(q[0]), np.array(q[1]); m = unit(*(m + d * 0.2))
        g = np.array([rs.uniform(-0.25, 0.25), 0.15, -1.0]); g[0] += -0.35 * math.sin(math.radians(a)) * (z < 0.42)
        g = unit(*(g - m * (g @ m))); s = np.cross(m, g); bow = rs.uniform(-0.06, 0.06)
        P = [p - g * L * 0.2 - m * w * 0.35, p + g * L * 0.2 + m * w * 0.18, p + g * L * 0.55 + m * w * 0.12 + s * L * bow, p + g * L * 0.82 + m * L * out_ * 0.35, p + g * L + m * L * out_ - s * L * bow]
        if z < 0.43:                                                              # down the back they follow the rump's swell
            for i in range(1, 5):
                h = np.hypot(P[i][0], P[i][1] - 0.045); e = np.array([P[i][0], P[i][1] - 0.045, 0]) / h
                q = tree.ray_cast(Vector(np.array([0, 0.045, P[i][2]]) + e * 0.5), Vector(-e))
                if q[0] is not None:
                    P[i] = np.array(q[0]) + e * (w * 0.22 + (i == 4) * L * out_ * 0.8)
        b.add(f"fur{n}", lick(P, [w * 0.7, w, w * 0.92, w * 0.52, 0.0015], m, 0.5), tone, "body", fuse=False); n += 1
    ROWS = [(0.62, range(84, 277, 21), 0.095, 0.03), (0.575, range(66, 295, 17), 0.095, 0.03), (0.525, range(50, 311, 14), 0.09, 0.028), (0.482, range(42, 319, 12), 0.085, 0.026), (0.45, range(36, 325, 11), 0.08, 0.024),
            (0.412, range(130, 231, 11), 0.095, 0.028), (0.365, range(136, 225, 11), 0.095, 0.027), (0.325, range(144, 217, 10), 0.085, 0.026), (0.3, range(154, 207, 10), 0.07, 0.024)]
    for r, (z, A, L, w) in enumerate(ROWS):
        for i, a in enumerate(A):
            t = rs.rand()
            lay(a + rs.uniform(-3, 3) + 0.0, z + rs.uniform(-0.008, 0.008), L * rs.uniform(0.85, 1.15), w, FUR_LIGHT if t < 0.35 else FUR if t < 0.88 or r < 3 else FUR_DARK)


def mastiffang(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    add_head(b)
    add_collar(b)
    # the rose of the belly and the chest, before the cape goes on
    front = lambda P: (P[:, 1] < -0.02)
    k.paint(lambda P: inside(((P[:, 0] / 0.142) ** 2 + ((P[:, 2] - 0.335) / 0.172) ** 2) - 1, 0.09) * front(P), ROSE, on=["belly", "chest", "pec"])
    k.paint(lambda P: 0.55 * smoothstep(0.02, 0.09, P[:, 1]) + 0.5 * (1 - smoothstep(0.02, 0.16, P[:, 2])) * (P[:, 1] > -0.05), DEEP, on=["rump", "thigh", "shin", "foot"])
    k.paint(lambda P: smoothstep(-0.155, -0.18, P[:, 1]) * inside(P[:, 2] - 0.645 + 0.3 * np.clip(np.abs(P[:, 0]) - 0.05, 0, 1), 0.006), ROSE, on=["skull", "bridge", "jowl", "bag"])
    add_cape(b)
    b.add("tail", tube([(0, 0.12, 0.212), (0.012, 0.2, 0.2), (0.036, 0.25, 0.228), (0.05, 0.262, 0.288)], [0.036, 0.027, 0.021, 0.009]), COAT, "body")

    # the cream blaze: two arms from the collar meeting in a point down the belly, and a tongue of it on each flank
    k.decal((0, -0.2, 0.395), (0, -1, 0.12), (0.086, 0.12), CREAM, eps=0.0045, rings=26, segs=120,
            outline=polygon([(-0.86, 0.74), (-0.42, 0.5), (0.0, 0.34), (0.42, 0.5), (0.86, 0.74), (0.62, 0.3), (0.3, 0.06), (0.5, -0.18), (0.2, -0.36), (0.0, -1.0), (-0.2, -0.36), (-0.5, -0.18), (-0.3, 0.06), (-0.62, 0.3)]))
    for s in (1, -1):
        k.decal((0.097 * s, -0.16, 0.315), unit(0.55 * s, -1, 0), (0.026, 0.04), CREAM, up=(0.45 * s, 0, 1), eps=0.003, rings=10, segs=60,
                outline=polygon([(-0.5 * s, 0.95), (0.35 * s, 0.35), (0.6 * s, -0.35), (0.3 * s, -1.0), (-0.45 * s, -0.4), (-0.75 * s, 0.25)][::s]))
        for x, z in ((0.036, 0.625), (0.05, 0.613), (0.052, 0.632)):
            k.decal((x * s, -0.24, z), unit(0.5 * s, -1, 0), (0.0042, 0.0042), DEEP, eps=0.003, rings=3, segs=16)
    # the mouth: the dark between the snout and the under lip
    k.decal((0, -0.25, 0.612), (0, -1, 0.1), (0.05, 0.015), MAW, eps=0.0025, rings=8, segs=64, outline=polygon([(-1, -0.7), (-0.5, 0.35), (0, 0.8), (0.5, 0.35), (1, -0.7), (0, -0.55)]))
    b.build(voxel=0.0082, smooth=4, band=0.006, wband=0.035)
    add_arms(b)
    b.build(voxel=0.0077, smooth=4, band=0.006, name="arms")

    CW, CI, CK = srgb("#F4EEF2"), srgb("#6E5470"), srgb(INK)
    EYE = [(-1.0, -0.5), (-0.4, -0.02), (0.3, 0.42), (0.85, 0.7), (1.0, 0.25), (0.75, -0.5), (0.15, -0.88), (-0.5, -0.85)]
    def look(u, v):
        c = np.tile(CW, (len(u), 1)); q = np.hypot(u + 0.12, (v + 0.12) * 0.8)
        c[q < 0.52] = CI
        c[q < 0.34] = CK
        c[np.hypot(u + 0.26, v + 0.0) < 0.13] = (1, 1, 1)
        return c
    n0 = unit(0.42, -1, 0.0); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, np.array([0.057 * s, -0.19, 0.67]), n, reach=0.0022), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.028, 0.025), EYE, look, "#9A6C87", INK, rimwide=1.2, shut=1.0, line=0.17, rings=20, segs=72, lift=-0.0018))
    k.export(out)


if __name__ == "__main__":
    mastiffang(*args())
