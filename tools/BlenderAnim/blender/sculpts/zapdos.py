# Zapdos sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zapdos.py -- <the export's Zapdos.glb> <out.glb>
# Traced from its two pictures: a lean yellow bird made of lightning. A head that is a burst of broad yellow points with two
# long ones standing up from the crown, a hard white eye in black cut down toward the beak, a long thin orange beak, a jagged
# breast, wings that are four great blades each with black ones between them, grey down on the thighs, big orange claws and a
# tail that is a fan of yellow points over black.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, on_ell, outward, sibling, args

pg = sibling("pidgey"); gr, Bird, ramp, plume, lock = pg.gr, pg.Bird, pg.ramp, pg.plume, pg.lock

YEL, YELDK, YELLT, YELHI = "#E4B42C", "#BC8A20", "#F0CB4C", "#F7DE7C"
BLACK, BLACKLT, ORANGE, ORANGEDK, ORANGELT = "#1D1E26", "#343743", "#D07F30", "#A85E22", "#E29A4A"
DOWN, DOWNDK, DOWNLT, CLAW, INK = "#7D746D", "#615A55", "#948B83", "#E6E4E0", "#16151A"
H, HR = np.array([0, -0.085, 0.655]), np.array([0.076, 0.082, 0.07])
DE = unit(0.62, -0.78, 0.04)
GOLDEN = [(0, YELDK), (0.25, YEL), (0.7, YELLT), (1, YELHI)]
NIGHT = [(0, BLACK), (0.7, BLACK), (1, BLACKLT)]


def spike(b, name, a, z, w, bone, face, stops=GOLDEN, thick=0.03, bend=(0, 0, 0), mirror=False, n=12, dark=0.17, wide=0.3, surface="fur"):
    """One blade from a to z: broad near its root, straight-edged to its point, a ridge down each face."""
    a, z = np.array(a, float), np.array(z, float); m = (a + z) / 2 + np.array(bend, float)
    t = np.linspace(0, 1, 9); W = w * np.interp(t, [0, wide, 1], [0.62, 1, 0.0]); W[-1] = 0.0006
    plume(b, name, [a, m, z], W, stops, bone, face, thick=thick, n=n, dark=dark, mirror=mirror, surface=surface, keel=0.03)


def add_body(b):
    b.add("breast", ell((0, -0.045, 0.5), (0.088, 0.085, 0.105), rot=(-12, 0, 0)), YEL, "body")
    b.add("trunk", ell((0, 0.01, 0.43), (0.075, 0.08, 0.1), rot=(-20, 0, 0)), YEL, "body")
    b.add("rump", ell((0, 0.065, 0.375), (0.055, 0.06, 0.05)), YEL, "body")
    b.add("neck", tube([(0, -0.045, 0.54), (0, -0.066, 0.6), H + (0, 0.01, -0.01)], [0.07, 0.064, 0.066]), YEL, "head")
    b.add("head", ell(H, HR), YEL, "head")
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.09, P[:, 1]), YELDK, on=["trunk", "rump", "breast"])
    for i, (x, z, L) in enumerate(((0.0, 0.47, 0.13), (0.045, 0.485, 0.12), (-0.045, 0.485, 0.12), (0.078, 0.515, 0.11), (-0.078, 0.515, 0.11), (0.024, 0.41, 0.12), (-0.026, 0.41, 0.12))):       # the breast's torn points
        y = -0.045 - 0.085 * math.sqrt(max(1 - (x / 0.092) ** 2, 0.05)) + (0.035 if i > 4 else 0.0)
        spike(b, f"bib{i}", (x * 0.8, y + 0.022, z + 0.035), (x * 1.25, y - 0.006, z - L * 0.7), 0.034, "body", (x * 9, -1, 0.1), thick=0.028, n=9, dark=0.12)


def add_head(b):
    c = H + (0, 0.02, 0.0); f = (0.35, -0.9, 0.2)
    #          root (x, y, z), tip, half width, the way its face looks; the pairs are mirrored
    for i, (a, z, w, fc) in enumerate((((0.026, -0.03, 0.04), (0.105, 0.045, 0.3), 0.036, (0.5, -0.8, 0.2)), ((0.05, 0.0, 0.028), (0.225, 0.075, 0.17), 0.04, (0.35, -0.8, 0.45)), ((0.05, 0.002, 0.0), (0.27, 0.07, 0.05), 0.044, (0.2, -0.75, 0.6)),
                                       ((0.045, 0.0, -0.03), (0.2, 0.05, -0.1), 0.042, (0.4, -0.85, 0.25)), ((0.028, -0.03, -0.046), (0.105, -0.035, -0.17), 0.034, (0.35, -0.9, 0.0)))):
        spike(b, f"burst{i}", c + a, c + z, w, "head", fc, mirror=True, thick=0.036, bend=(0.008, 0, 0.006))
    spike(b, "crown", c + (0, -0.01, 0.045), c + (0.02, 0.13, 0.21), 0.036, "head", (0.8, -0.5, 0.35), thick=0.036)
    for i, (x, y, z) in enumerate(((0.0, 0.19, 0.045), (0.12, 0.15, -0.045), (-0.1, 0.15, -0.05), (0.1, 0.15, 0.12), (-0.09, 0.14, 0.11))):       # the nape's, seen from behind
        spike(b, f"nape{i}", c + np.array([x, y - 0.1, z]) * (0.3, 0.6, 0.4), c + (x, y, z), 0.036, "head", (x * 4 + 0.35, 0.7, 0.6), thick=0.034)
    # a blade over each eye, from the beak's root outward: it makes the glare
    P = [H + np.array(p) for p in ((0.01, -0.09, 0.008), (0.045, -0.078, 0.038), (0.08, -0.045, 0.074), (0.125, 0.0, 0.115))]
    plume(b, "brow", P, [0.007, 0.017, 0.02, 0.0006], [(0, YELDK), (0.3, YEL), (1, YELLT)], "head", (0.6, -0.7, 0.45), thick=0.022, mirror=True, dark=0.12)
    # the beak: long, thin and straight, let down before the breast
    r = H + (0, -0.055, -0.006); L = np.array([0, -0.6, -0.8]); L = L / np.linalg.norm(L)
    V, F = tube([r, r + L * 0.05 + (0, -0.018, 0.012), r + L * 0.17 + (0, -0.022, 0.014), r + L * 0.28 + (0, -0.01, 0.008), r + L * 0.36], [0.03, 0.0285, 0.0185, 0.0105, 0.0015], seg=16, per=6)
    t = np.clip((V - r) @ L / 0.36, 0, 1); lower = (V - r - L * (t * 0.36)[:, None])[:, 1] > -0.006
    b.add("beak", outward((V, F)), None, "head", tint=ramp(t, [(0, ORANGEDK), (0.12, ORANGE), (0.6, ORANGELT), (1, "#C67A32")]) * (1 - 0.22 * lower)[:, None], fuse=False, surface="shell")


# the wing's blades, from the shoulder in the picture's front view (out, up), turned up into a V
UP, S = math.radians(31), 0.00212
def turn(x, y):
    a, z = x * S, y * S; return a * math.cos(UP) - z * math.sin(UP), a * math.sin(UP) + z * math.cos(UP)
GOLD = [((18, 14), (128, 186), 34, 0.004), ((8, 2), (292, 142), 56, 0.0), ((0, -20), (256, -32), 50, 0.007), ((-5, -45), (176, -148), 42, 0.012)]
DARK = [((40, 40), (192, 168), 18, -0.014), ((60, 30), (286, 58), 24, -0.014), ((60, -40), (222, -92), 21, -0.012)]


def add_wings(b):
    SH, EX, UPW = np.array([0.055, 0.03, 0.525]), unit(0.975, 0.22, 0), np.array([0, 0, 1.0]); n = np.cross(EX, UPW)
    at = lambda p, o: SH + EX * turn(*p)[0] + UPW * turn(*p)[1] + n * o
    b.add("arm", tube([at((-20, -10), 0), at((40, 15), 0), at((95, 35), 0)], [0.055, 0.045, 0.02]), YEL, "wing{s}", mirror=True)
    for i, (r, t, w, o) in enumerate(GOLD):
        spike(b, f"blade{i}", at(r, o), at(t, o - 0.02), w * S, "wing{s}", n, thick=0.034 + 0.004 * (i == 1), mirror=True, n=18, wide=0.26, dark=0.15)
    for i, (r, t, w, o) in enumerate(DARK):
        spike(b, f"dark{i}", at(r, o + 0.014), at(t, o + 0.004), w * S, "wing{s}", n, stops=NIGHT, thick=0.022, mirror=True, n=14, wide=0.55, dark=0.0)
    for sg in (1, -1):                                              # short points over the shoulder, before and behind
        for i, (r, t) in enumerate((((0, 30), (70, 78)), ((0, 5), (112, 34)), ((-5, -25), (92, -44)))):
            spike(b, f"short{i}{sg}", at(r, 0.018 * sg), at(t, 0.026 * sg), 26 * S, "wing{s}", n * sg, thick=0.026, mirror=True, stops=[(0, YEL), (0.6, YELLT), (1, YEL)], dark=0.14)


def add_tail(b):
    d, side = unit(0.42, 0.52, -0.72), np.array([0.8, -0.1, 0.6]); side = unit(*(side - d * (side @ d))); face = np.cross(d, side); o = np.array([0, 0.055, 0.395])
    for i, (a, L) in enumerate(((-0.95, 0.25), (-0.42, 0.315), (0.05, 0.35), (0.55, 0.325), (1.15, 0.255))):
        spike(b, f"tail{i}", o + side * a * 0.03 + face * 0.003 * (i % 2), o + unit(*(d + side * a)) * L, 0.05, "tail", tuple(face), thick=0.026, n=12, wide=0.42)
    for i, a in enumerate((-0.67, -0.18, 0.29, 0.83)):
        for sg in (1, -1):
            spike(b, f"night{i}{sg}", o + side * a * 0.04 + face * 0.004 * sg, o + unit(*(d + side * a)) * (0.31 - 0.05 * abs(a)) + face * 0.004 * sg, 0.031, "tail", tuple(face), stops=NIGHT, thick=0.014, n=10, wide=0.7, dark=0.0)


EYE = [(-1.0, -0.62), (-0.4, -0.02), (0.3, 0.6), (0.92, 1.05), (1.0, 0.5), (0.72, -0.3), (0.2, -0.78), (-0.5, -0.92)]


def zapdos(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    gr.legs(b, (DOWN, DOWNLT, DOWNDK), ORANGE, CLAW, hip=(0.066, -0.01, 0.375), knee=(0.076, 0.0, 0.295), foot=(0.09, -0.045, 0.205), r=0.0195, toes=0.115, thigh=0.05, cuff=7)
    add_head(b); add_wings(b); add_tail(b)
    b.build(voxel=0.0078, smooth=4, band=0.004, wband=0.03)
    pg.ease_wings(k, 0.45)
    pg.lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.0345, 0.0255), outline=EYE, pupil=(0.24, 0.42, (0.02, -0.22)), ink=INK, rim=1.42, brow=(-0.1, 0.65))
    k.export(out)


if __name__ == "__main__":
    zapdos(*args())
