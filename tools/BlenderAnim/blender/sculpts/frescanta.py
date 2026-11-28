# Frescanta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frescanta.py -- <the export's Frescanta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10187-Frescanta.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "187. Frescanta: the painted wall's spirit"): Frescuta grown into a tall floating panel of painted
# wall. The same palette, hood, face and halo: an elongated head in the blue hood, the pale fresco face in its gold
# rim, the gold disc behind it, larger now and worked with a ring of medallions and petals. Its body is a tall flat
# robe of deep blue painted over with little haloed figures, white clouds and gold stars, a cape pointed at the chest
# with its gold and red border and gold star; long bell sleeves hang from its shoulders in front of it, open at their
# ends (dark inside), banded red and gold at the cuff. Its +X edge is broken plaster, and its foot is broken off in a
# ragged edge of plaster and cloud.
# The picture's falling plaster chips are a drawn effect and are left out; the painted scenes are three figures, three
# clouds and the stars in front, two figures and clouds behind.
#
# Grown from frescuta.py through sibling("frescuta"): the palette, the halo, the hood and face, the face's marks, the
# fresco eyes and the borders.
#
# Skeleton: root, body (0, 0, 0.568), arm{L,R} (+-0.15, 0, 0.908), head (0, 0, 0.988). The robe and its paint on body;
# the sleeves on the arms; the hood, face and halo on head. It floats: lowest about 0.15. Export: 1.37 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, tri, boxy, polygon, args, outward, sibling

fr = sibling("frescuta")

PLASTER, PLASTER_DK = "#D8C49C", "#B09C78"
CLOUD = "#EEE6D2"
INNER = "#14224A"

HC, HR = np.array([0.0, 0.004, 1.115]), np.array([0.106, 0.086, 0.152])
FC, FR = np.array([0.0, -0.046, 1.108]), np.array([0.071, 0.05, 0.106])
ROBE_C, ROBE_R = np.array([0.0, 0.0, 0.57]), np.array([0.15, 0.074, 0.46])
BOTTOM = ROBE_C[2] - ROBE_R[2] * 0.86


def robe_shape(V):
    """A tall flat panel, a little wider at its foot, its foot broken off in a ragged edge."""
    V = boxy(3.2)(V)                 # flat sides, as a panel of wall has
    jag = -0.86 + 0.07 * tri(V[:, 0] * 2.6 + 0.2) + 0.04 * tri(V[:, 0] * 5.3)
    V[:, 2] = np.maximum(V[:, 2], jag)
    w = 1 - 0.12 * V[:, 2]
    V[:, 0] *= w
    return V


def robe_front(z, x=0.0):
    """The point on the robe's front at a height (and across), with its normal."""
    zu = (z - ROBE_C[2]) / ROBE_R[2]
    s = math.sqrt(max(0.0, 1 - zu * zu - (x / (ROBE_R[0] * (1 - 0.12 * zu))) ** 2))
    return np.array([x, -ROBE_R[1] * s, z]), unit(0, -1, 0)


def figure(k, x, z, back=False, scale=1.0):
    """A little haloed figure painted on the wall: a gold disc, a pale face, a red robe."""
    s = scale
    if back:
        p = np.array([x, 0.2, z]); n = np.array([0, 1.0, 0])
    else:
        p, n = robe_front(z, x)
    k.decal(p + (0, 0, 0.022 * s), n, (0.026 * s, 0.026 * s), fr.GOLD, eps=0.0024, rings=8, segs=36)
    k.decal(p + (0, 0, 0.022 * s), n, (0.012 * s, 0.014 * s), fr.SKIN, eps=0.0036, rings=6, segs=28)
    k.decal(p - (0, 0, 0.03 * s), n, (0.024 * s, 0.042 * s), fr.RED, eps=0.0024,
            outline=polygon([(0, 1), (0.7, 0.4), (1, -0.8), (0.4, -1), (-0.4, -1), (-1, -0.8), (-0.7, 0.4)]),
            rings=8, segs=40)


def cloud(k, x, z, w, h, back=False):
    """A painted cloud: a pale patch with a round-lobed top."""
    if back:
        p = np.array([x, 0.2, z]); n = np.array([0, 1.0, 0])
    else:
        p, n = robe_front(z, x)
    def outline(th):
        if math.sin(th) <= 0:
            return 1.0
        return 1.0 + 0.32 * abs(math.sin(3.5 * th))
    k.decal(p, n, (w, h), CLOUD, eps=0.0024, outline=outline, rings=8, segs=64)


def sleeve(k, sx):
    """A long bell sleeve from the shoulder, hanging forward and down, open at its end, banded at the cuff."""
    b = f"arm{'R' if sx > 0 else 'L'}"
    sh = np.array([sx * 0.13, 0.0, 0.93])
    el = np.array([sx * 0.2, -0.04, 0.82])
    k.add(f"upper{b}", tube([sh, el], [0.058, 0.066]), fr.BLUE, b)
    d = unit(sx * 0.1, -0.28, -1)
    L = 0.43
    k.add(f"bell{b}", lathe(el, d, [(0, 0.0), (0.064, 0.0), (0.072, L * 0.4), (0.098, L * 0.92), (0.104, L),
                                    (0.084, L), (0.08, L * 0.86), (0, L * 0.86)], seg=48), fr.BLUE, b, fuse=False,
          surface="cloth")
    k.add(f"inner{b}", lathe(el + d * L * 0.87, d, [(0, 0), (0.083, 0), (0.083, 0.004), (0, 0.004)], seg=48), INNER,
          b, fuse=False, surface="cloth")
    for j, (s0, s1, col, rr) in enumerate(((0.7, 0.84, fr.RED, 0.0035), (0.84, 0.995, fr.GOLD, 0.005),
                                           (0.66, 0.7, fr.GOLD, 0.0045))):
        def rad(s):
            t = s / L
            return 0.072 + (0.098 - 0.072) * (t - 0.4) / 0.52 if t > 0.4 else 0.064 + 0.008 * t / 0.4
        a0, a1 = s0 * L, s1 * L
        k.add(f"cuff{b}{j}", lathe(el, d, [(0, a0), (rad(a0) + rr, a0), (rad(a1) + rr, a1), (0, a1)], seg=48), col, b,
              fuse=False, surface="cloth")


def frescanta(src, dest):
    k = Kit(src, coat="cloth")

    k.add("robe", ell(ROBE_C, ROBE_R, deform=robe_shape, sub=5), fr.BLUE, "body")
    fr.hood_and_face(k, HC, HR, FC, FR, "head")
    k.add("neck", tube([(0, 0.004, 0.97), (0, 0.004, 1.02)], [0.075, 0.075]), fr.BLUE, "head")
    for sx in (1, -1):
        sleeve(k, sx)

    # The cape's border and its star
    fr.border(k, lambda P: P[:, 2] - (0.9 + 0.34 * np.abs(P[:, 0])) + 0.014, 0.017, ["robe", "neck"], 1.0)
    p, n = robe_front(0.885)
    k.decal(p, n, (0.032, 0.032), fr.GOLD, eps=0.0024, outline=fr.star(6, 0.45), rings=8, segs=72)
    # The upper sleeves' bands down their fronts
    for sx in (1, -1):
        b = f"arm{'R' if sx > 0 else 'L'}"
        fr.border(k, lambda P, sx=sx: (P[:, 0] - sx * 0.17) + 9 * (P[:, 1] > -0.02), 0.022, [f"upper{b}"], 0.95)

    # The +X edge broken plaster, and the ragged foot
    k.paint(lambda P: inside((0.128 + 0.012 * tri(P[:, 2] * 9) + 0.006 * tri(P[:, 2] * 23)) - P[:, 0], 0.003)
            * inside(P[:, 2] - 0.95, 0.01), PLASTER, on=["robe"])
    k.paint(lambda P: inside(P[:, 2] - (BOTTOM + 0.07 + 0.025 * tri(P[:, 0] * 7 + 0.3) + 0.012 * tri(P[:, 0] * 19)),
                             0.003), PLASTER, on=["robe"])
    rs = np.random.RandomState(187)
    for i in range(14):
        c = np.array([rs.uniform(-0.15, 0.15), rs.uniform(-0.08, 0.08), BOTTOM + rs.uniform(0.0, 0.07)])
        r = rs.uniform(0.008, 0.016)
        k.paint(lambda P, c=c, r=r: inside(np.linalg.norm(P - c, axis=1) - r, 0.003), fr.BLUE_DK if i % 2 else PLASTER_DK,
                on=["robe"])
    for (p0, p1) in (((0.04, -0.08, 0.72), (-0.02, -0.08, 0.58)), ((-0.08, -0.07, 0.42), (-0.03, -0.08, 0.3)),
                     ((0.08, 0.075, 0.8), (0.02, 0.078, 0.62)), ((0.1, -0.06, 0.5), (0.13, -0.05, 0.4))):
        p0, p1 = np.array(p0), np.array(p1)
        def crack(P, p0=p0, p1=p1):
            t = np.clip(((P - p0) @ (p1 - p0)) / ((p1 - p0) @ (p1 - p0)), 0, 1)
            return inside(np.linalg.norm(P - (p0 + t[:, None] * (p1 - p0)), axis=1) - 0.003, 0.0015)
        k.paint(crack, fr.CRACK, on=["robe"])

    # The painted wall: figures, clouds and stars in front, figures and clouds behind
    for x, z, s in ((0.03, 0.74, 1.1), (-0.06, 0.5, 1.0), (0.055, 0.34, 1.1)):
        figure(k, x, z, scale=s)
    for x, z, w, h in ((-0.03, 0.635, 0.065, 0.024), (0.0, 0.42, 0.06, 0.022), (-0.04, 0.27, 0.075, 0.028)):
        cloud(k, x, z, w, h)
    for x, z in ((-0.08, 0.8), (0.08, 0.6), (-0.09, 0.66), (0.09, 0.44), (-0.02, 0.32), (0.06, 0.82)):
        p, n = robe_front(z, x)
        k.decal(p, n, (0.016, 0.016), fr.GOLD, eps=0.0024, outline=fr.star(6, 0.42), rings=6, segs=60)
    for x, z in ((-0.04, 0.72), (0.05, 0.45)):
        figure(k, x, z, back=True, scale=1.1)
    for x, z, w, h in ((0.03, 0.6, 0.07, 0.026), (-0.03, 0.32, 0.075, 0.028)):
        cloud(k, x, z, w, h, back=True)
    for x, z in ((0.08, 0.82), (-0.08, 0.55), (0.07, 0.36)):
        k.decal((x, 0.2, z), (0, 1, 0), (0.016, 0.016), fr.GOLD, eps=0.0024, outline=fr.star(6, 0.42), rings=6,
                segs=60)
    p, n = fr.on_ell(HC, HR, (0, -0.55, 0.84))
    k.decal(p, n, (0.02, 0.02), fr.GOLD, eps=0.0024, outline=fr.star(6, 0.45), rings=8, segs=72)

    fr.halo(k, (0.0, 0.108, 1.16), 0.235, 0.034, "head", petals=12, medallions=12)
    fr.face_marks(k, FC, FR)
    k.build(voxel=0.0075, smooth=3, band=0.005, wband=0.06)
    fr.board(k.ob)
    fr.lay_eyes(k, FC, FR, (0.022, 0.0135))
    k.export(dest)


if __name__ == "__main__":
    frescanta(*args())
