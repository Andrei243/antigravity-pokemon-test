# Martisoara sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/martisoara.py -- <the export's Martisoara.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10184-Martisoara.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "184. Martisoara: the March charm"): Ghiocel grown into a little bouquet. Its head is a great snowdrop
# like Ghiocel's (the same petals, green marks, snow on the bulb, the same face with dark glinting eyes and pink
# cheeks, here laughing with an open mouth), three smaller snowdrops nod round it on their own stems, and long leaves
# spread from behind its shoulders. Its body is a bundle of green stems, striped light and dark, tied at the neck and
# round the waist with the martisor: a cord of red and white thread twisted together, whose ends hang down its +X side
# to a white tassel and a red one. A gold-rimmed four-leaf clover charm hangs at its chest. Its arms are sprigs of
# leaves; the bundle parts below into two legs that end in curled leaves.
# Drawn leaping with its arms flung wide: built standing, the sprigs forward and down.
#
# Grown from ghiocel.py through sibling("ghiocel"): the snowdrop, the petal, the palette, the eye and the face's marks.
#
# Skeleton: root, body (0, 0, 0.38), arm{L,R} (+-0.08, 0, 0.5), head (0, 0, 0.6), leg{L,R} (+-0.05, 0, 0.2).
# The flowers, their stems and the face on head; the bundle, the cord, the tassels, the charm and the back leaves on
# body; the sprigs on the arms; the legs' stems and leaves on the legs. Export: 1.03 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, args, outward, sibling

g = sibling("ghiocel")

RED, RED_DK, WHITE_CORD = "#D8302E", "#A82222", "#F6F4EE"
GOLD, GOLD_DK = "#D8AE48", "#A8802E"
CLOVER = "#4E9E3E"
MOUTH_IN, TONGUE = "#6A2420", "#E8707A"

FACE_C = np.array([0.0, -0.04, 0.7])
FACE_R = np.array([0.12, 0.104, 0.108])
CROWN = np.array([0.0, -0.01, 0.915])
EYE_HALF = (0.024, 0.029)
WAIST, NECK = 0.37, 0.6


def cord_ring(k, name, z, rx, ry, strand, turns, bone):
    """The martisor's cord round the bundle: a red strand and a white one twisted about a ring."""
    th = np.linspace(0, 2 * math.pi, 97)[:-1]
    th = np.concatenate([th, th[:3] + 2 * math.pi])         # a little past the start, under the knot
    for j, col in enumerate((RED, WHITE_CORD)):
        pts = []
        for t in th:
            c = np.array([rx * math.sin(t), -ry * math.cos(t), z])
            out = np.array([math.sin(t) * ry, -math.cos(t) * rx, 0]); out /= np.linalg.norm(out)
            ph = turns * t + j * math.pi
            pts.append(c + strand * 0.9 * (math.cos(ph) * out + math.sin(ph) * np.array([0, 0, 1.0])))
        k.add(f"{name}{j}", outward(tube(pts, [strand] * len(pts), seg=10, per=2)), col, bone, fuse=False,
              surface="cloth")


def cord_hang(k, name, pts, strand, turns, bone):
    """A hanging end of the cord: the two strands twisted about a curve."""
    pts = np.array(pts, float)
    S = []
    for i in range(len(pts) - 1):
        for t in np.linspace(0, 1, 12, endpoint=False):
            S.append(pts[i] + (pts[i + 1] - pts[i]) * t)
    S.append(pts[-1]); S = np.array(S)
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.cross(T, [0, 1.0, 0]); a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(T, a)
    s = np.linspace(0, 1, len(S))
    for j, col in enumerate((RED, WHITE_CORD)):
        ph = 2 * math.pi * turns * s + j * math.pi
        Q = S + strand * 0.9 * (np.cos(ph)[:, None] * a + np.sin(ph)[:, None] * b)
        k.add(f"{name}{j}", outward(tube(Q, [strand] * len(Q), seg=10, per=1)), col, bone, fuse=False,
              surface="cloth")


def tassel(k, name, top, colour, bone, length=0.1, r=0.036):
    """A tassel: a bead of the cord's red, a little cap and a skirt of thread flaring to a ragged foot."""
    top = np.array(top, float)
    k.add(name + "bead", outward(ell(top, (0.018, 0.018, 0.018), sub=3)), RED, bone, fuse=False, surface="cloth")
    k.add(name, lathe(top - (0, 0, 0.012), (0, 0, -1.0), [(0, 0), (0.016, 0.0), (0.02, 0.018), (r * 0.8, length * 0.6),
                                                        (r, length), (r * 0.55, length * 1.02), (0, length * 1.0)],
                      seg=24), colour, bone, fuse=False, surface="cloth")
    # A band of the cord's red round its neck, as the picture's tassels have
    k.add(name + "band", lathe(top - (0, 0, 0.026), (0, 0, -1.0), [(0, 0), (0.023, 0), (0.025, 0.006), (0.023, 0.012),
                                                                   (0, 0.012)], seg=24), RED_DK if colour == RED
          else RED, bone, fuse=False, surface="cloth")


def clover(k, c, bone):
    """The charm: a gold disc with a raised rim, a four-leaf clover on its face, a little loop at its top."""
    c = np.array(c, float)
    n = unit(0.18, -1, 0.05)
    k.add("charm", lathe(c, n, [(0, -0.008), (0.042, -0.008), (0.046, 0.0), (0.042, 0.007), (0.034, 0.008),
                                (0, 0.007)], seg=40), GOLD, bone, fuse=False, surface="metal")
    a, b = np.cross(n, (0, 0, 1.0)), None
    a /= np.linalg.norm(a); b = np.cross(a, n)
    for i in range(4):
        ang = math.radians(45 + 90 * i)
        d = math.cos(ang) * a + math.sin(ang) * b
        p = c + n * 0.009 + d * 0.016
        M = np.stack([d, np.cross(n, d), n], axis=1)
        V, F = ell((0, 0, 0), (0.016, 0.014, 0.006), sub=3)
        k.add(f"clover{i}", outward((V @ M.T + p, F)), CLOVER, bone, fuse=False, surface="leaf")
    k.add("clovstem", outward(tube([c + n * 0.009, c + n * 0.012 - b * 0.028 + a * 0.008],
                                   [0.005, 0.0045])), CLOVER, bone, fuse=False, surface="leaf")
    k.add("charmloop", outward(tube([c + b * 0.04 + a * 0.012, c + b * 0.058, c + b * 0.04 - a * 0.012],
                                    [0.006] * 3)), GOLD, bone, fuse=False, surface="metal")


def open_mouth():
    """A laughing mouth: dark, its top edge a gentle line, its round foot pink with the tongue."""
    ink, tg = srgb(MOUTH_IN), srgb(TONGUE)
    def look(u, v):
        c = np.tile(ink, (len(u), 1))
        c[(v < -0.25) & (u * u + (v + 0.75) ** 2 < 0.42)] = tg
        return c
    return look


def martisoara(src, dest):
    k = Kit(src, coat="leaf")

    # The bundle: stems side by side, light and dark, over a core
    k.add("core", ell((0, 0, 0.44), (0.07, 0.058, 0.2)), g.STEM, "body")
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        foot = np.array([math.sin(a) * 0.084, -math.cos(a) * 0.068, 0.25])
        mid = np.array([math.sin(a) * 0.066, -math.cos(a) * 0.055, 0.45])
        top = np.array([math.sin(a) * 0.056, -math.cos(a) * 0.047, 0.62])
        k.add(f"bundle{i}", tube([foot, mid, top], [0.022, 0.023, 0.021]), g.STEM if i % 2 else g.STEM_DK, "body")
    # The face, fused, in the great flower; its neck runs into the bundle
    k.add("face", ell(FACE_C, FACE_R), g.FACE, "head", surface="skin")
    k.add("neck", tube([(0, 0.0, 0.6), (0, -0.01, 0.66)], [0.05, 0.045]), g.STEM, "head")
    # Legs: two stems each, parting below the bundle, curled leaves at the foot
    for sx in (1, -1):
        b = f"leg{'R' if sx > 0 else 'L'}"
        for j, (dx, dy) in enumerate(((0.012, -0.012), (-0.012, 0.014))):
            k.add(f"shin{b}{j}", tube([(sx * (0.045 + dx), dy, 0.28), (sx * (0.05 + dx), dy, 0.14),
                                       (sx * (0.056 + dx), dy, 0.035)], [0.024, 0.023, 0.024]),
                  g.STEM if j else g.STEM_DK, b)
        base = np.array([sx * 0.058, -0.004, 0.02])
        for j, (ang, ln) in enumerate(((sx * 10, 0.11), (sx * 70, 0.08), (sx * 150, 0.07))):
            d = np.array([math.sin(math.radians(ang)), -math.cos(math.radians(ang)), 0])
            pts = [base, base + d * ln * 0.55 + (0, 0, 0.003), base + d * ln + (0, 0, 0.03)]
            k.add(f"foot{b}{j}", g.leaf_blade(pts, [0.024, 0.026, 0.008], (0, 0, 1), f=0.42), g.STEM_DK, b,
                  fuse=False)
    k.paint(lambda P: inside(np.linalg.norm((P - FACE_C) / FACE_R, axis=1) - 1.02, 0.004), g.FACE, on=["face"])

    # The great flower and three small ones nodding round it on their own stems
    g.snowdrop(k, "", CROWN, g.AXIS, 1.55, "head", face=True)
    small = (((-0.27, 0.04, 0.84), unit(-0.35, -0.15, -1)), ((0.28, 0.04, 0.82), unit(0.35, -0.15, -1)),
             ((0.12, 0.12, 0.94), unit(0.15, 0.2, -1)))
    for i, (c, ax) in enumerate(small):
        c = np.array(c)
        g.snowdrop(k, f"s{i}", c, ax, 0.62, "head", face=False)
        k.add(f"s{i}core", outward(ell(c + ax * 0.06, (0.03, 0.03, 0.04), sub=3)), g.PETAL, "head", fuse=False,
              surface="leaf")
        top = c - ax * 0.05 + np.array([0, 0, 0.03])
        k.add(f"s{i}stem", outward(tube([(c[0] * 0.25, 0.03, 0.66), (c[0] * 0.75, c[1] + 0.02, c[2] + 0.02),
                                         top, c - ax * 0.03], [0.015, 0.015, 0.014, 0.013])), g.STEM, "head",
              fuse=False)

    # Long leaves spread from behind the shoulders and hips: the bouquet's outline
    for i, (pts, w) in enumerate((
            ([(0.05, 0.05, 0.6), (0.17, 0.08, 0.72), (0.28, 0.08, 0.8)], 0.032),
            ([(-0.05, 0.05, 0.6), (-0.17, 0.08, 0.7), (-0.29, 0.08, 0.76)], 0.032),
            ([(0.06, 0.05, 0.4), (0.17, 0.06, 0.3), (0.25, 0.05, 0.2)], 0.03),
            ([(-0.06, 0.05, 0.4), (-0.17, 0.06, 0.3), (-0.24, 0.05, 0.19)], 0.03),
            ([(0.0, 0.07, 0.62), (0.03, 0.12, 0.8), (0.05, 0.13, 0.95)], 0.03))):
        r = [w * 0.6, w, w * 0.2]
        k.add(f"backleaf{i}", g.leaf_blade(pts, r, (0, 1, 0.2), f=0.36), g.LEAF if i % 2 else g.STEM_DK, "body",
              fuse=False)

    # The arms: sprigs of leaves, forward and down
    for sx in (1, -1):
        b = f"arm{'R' if sx > 0 else 'L'}"
        sh = np.array([sx * 0.075, -0.01, 0.52])
        el = np.array([sx * 0.16, -0.06, 0.47])
        tip = np.array([sx * 0.25, -0.1, 0.38])
        k.add(f"sprig{b}", outward(tube([sh, el, tip], [0.022, 0.02, 0.016])), g.STEM, b, fuse=False)
        k.add(f"hand{b}", g.leaf_blade([tip - (sx * 0.01, 0, -0.005), tip + (sx * 0.05, -0.03, -0.04),
                                        tip + (sx * 0.08, -0.04, -0.1)], [0.022, 0.03, 0.006], (0, 1, 0.3)),
              g.LEAF, b, fuse=False)
        for j, (t, up) in enumerate(((0.35, 1), (0.7, -1))):
            p = sh + (tip - sh) * t
            d = np.array([sx * 0.75, -0.45, 0.35 * up])
            k.add(f"leaflet{b}{j}", g.leaf_blade([p, p + d * 0.05, p + d * 0.1 + (sx * 0.02, 0, 0)],
                                                 [0.018, 0.026, 0.006], (0, 1, 0.3)), g.LEAF, b, fuse=False)

    # The martisor: tied at the neck and round the waist, its ends hanging down the +X side to the two tassels
    cord_ring(k, "neckcord", NECK, 0.074, 0.064, 0.012, 9, "body")
    cord_ring(k, "waistcord", WAIST, 0.1, 0.084, 0.013, 10, "body")
    k.add("knot", outward(ell((0.075, -0.075, WAIST - 0.005), (0.028, 0.022, 0.026), sub=3)), RED, "body",
          fuse=False, surface="cloth")
    cord_hang(k, "hangw", [(0.08, -0.08, WAIST - 0.01), (0.16, -0.09, 0.3), (0.24, -0.07, 0.23)], 0.011, 5, "body")
    cord_hang(k, "hangr", [(0.075, -0.085, WAIST - 0.02), (0.12, -0.1, 0.26), (0.165, -0.09, 0.16)], 0.011, 5,
              "body")
    tassel(k, "tasselw", (0.245, -0.07, 0.225), g.PETAL, "body")
    tassel(k, "tasselr", (0.168, -0.09, 0.155), RED, "body")

    # The clover charm at the chest, a little to +X
    clover(k, (0.03, -0.098, 0.5), "body")

    g.face_marks(k, FACE_C, FACE_R, smile=(0.024, 0.018), open_mouth=open_mouth())
    k.build(voxel=0.0055, smooth=3, band=0.005, wband=0.04)
    g.board(k.ob)
    g.lay_eyes(k, FACE_C, FACE_R, EYE_HALF, spread=0.42, lift=0.08)
    k.export(dest)


if __name__ == "__main__":
    martisoara(*args())
