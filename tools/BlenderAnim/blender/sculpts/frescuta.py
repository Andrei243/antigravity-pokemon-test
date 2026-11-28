# Frescuta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frescuta.py -- <the export's Frescuta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10186-Frescuta.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "186. Frescuta: a fresco sprite"): a little figure stepped out of a painted monastery wall, flat as a
# panel. Its largest mass is the gold disc of a halo behind its head, wider than the body, a raised rim round it and a
# ring of red and dark gold petals painted inside. Its head is a blue hood with a pale oval face set in a gold rim, a
# gold star on the hood's brow; the face is painted as frescoes are: calm half-lidded eyes with grey irises under
# arched brows, a long straight nose, small red lips, ochre swirls on the cheeks and a red mark on the brow. Its robe
# is the monasteries' blue, a cape over the shoulders pointed at the chest, its border gold and red, a gold star on
# its point; a red sash edged in gold runs from the +X shoulder down across the robe; a gold and red border at the
# hem; short wide sleeves banded red and gold at the cuff, pale hands, two short pale legs under the hem.
# The picture's fine scrollwork and cracks are kept as its bands and one or two cracks; its arms, held out from the
# sides, are carried forward and down.
#
# Written to be grown from (frescanta.py imports it with sibling("frescuta")): the palette, the halo, the hood and
# face, the fresco eyes and the borders are the functions below; the calls that build Frescuta are under __main__.
#
# Skeleton: root, body (0, 0, 0.3), arm{L,R} (+-0.1, 0, 0.38), head (0, 0, 0.44), leg{L,R} (+-0.05, 0, 0.12).
# The halo, hood and face on head; the robe on body; the sleeves and hands on the arms; the legs on the legs.
# Export: 0.77 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, slab, srgb, inside, unit, polygon, eye_look, args, outward

# --- the line's palette -----------------------------------------------------------------------------------------------
BLUE, BLUE_DK = "#2E56A8", "#1C3670"
GOLD, GOLD_DK = "#DDB052", "#A8782E"
RED = "#C2502E"
SKIN = "#F0DCC0"
SWIRL = "#D68A5E"
BROW = "#8A5A3C"
LIPS = "#B4483A"
NOSE = "#D6B696"
SCLERA, IRIS, PUPIL, LID = srgb("#F2EADC"), srgb("#7A7466"), srgb("#2E2622"), srgb("#4A3428")
CRACK = "#1A2E5E"


def on_ell(c, r, d):
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def star(points=6, inner=0.42):
    pts = []
    for i in range(points * 2):
        a = math.pi / 2 + math.pi * i / points
        r = 1.0 if i % 2 == 0 else inner
        pts.append((r * math.cos(a), r * math.sin(a)))
    return polygon(pts)


def halo(k, c, r, depth, bone, petals=8, medallions=0, prefix="halo"):
    """
    A gold disc of light behind the head, facing the front: a raised rim, and painted round inside it a ring of red
    petals with dark gold ones between (loose plates, on both faces, since the back camera sees the back); medallions:
    a ring of dark gold discs inside the rim as well.
    """
    c = np.array(c, float)
    d = np.array([0, -1.0, 0])
    k.add(prefix, lathe(c, d, [(0, -depth / 2), (r * 0.97, -depth / 2), (r, -depth * 0.2), (r, depth * 0.5),
                               (r * 0.96, depth * 0.62), (r * 0.9, depth * 0.62), (r * 0.88, depth * 0.36),
                               (0, depth * 0.36)], seg=72), GOLD, bone, fuse=False, surface="metal")
    k.add(prefix + "ring", lathe(c, d, [(r * 0.6, depth * 0.3), (r * 0.64, depth * 0.3), (r * 0.64, depth * 0.48),
                                        (r * 0.6, depth * 0.48)], seg=72), GOLD_DK, bone, fuse=False, surface="metal")
    for face in (1, -1):
        y0 = c[1] - face * (depth * 0.36 if face > 0 else depth / 2)
        for i in range(petals):
            a = 2 * math.pi * (i + 0.5 * (face < 0)) / petals
            rad = np.array([math.sin(a), 0, math.cos(a)])
            tng = np.array([math.cos(a), 0, -math.sin(a)])
            for j, (col, at, L, W) in enumerate(((RED, 0.68, 0.28, 0.09), (GOLD_DK, 0.7, 0.2, 0.05))):
                aa = a + (math.pi / petals if j else 0)
                rad2 = np.array([math.sin(aa), 0, math.cos(aa)])
                tng2 = np.array([math.cos(aa), 0, -math.sin(aa)])
                out = []
                for t in np.linspace(0, 2 * math.pi, 24, endpoint=False):
                    # a petal pointing outward: round at its foot, pointed at its tip
                    x = 0.5 * L * r * (1 - math.cos(t))
                    w = W * r * math.sin(t) * (1 - 0.6 * (x / (L * r)) ** 1.5)
                    out.append((x, w))
                origin = c + rad2 * r * (at - L / 2) + np.array([0, -face * 0.0, 0])
                origin[1] = y0 - face * 0.004
                k.add(f"{prefix}{'f' if face > 0 else 'b'}{j}p{i}", slab(out, origin, rad2, tng2, 0.007), col, bone,
                      fuse=False, surface="metal")
        for i in range(medallions):
            a = 2 * math.pi * (i + 0.5) / medallions
            p = c + np.array([math.sin(a), 0, math.cos(a)]) * r * 0.78
            p[1] = y0 - face * 0.003
            k.add(f"{prefix}m{'f' if face > 0 else 'b'}{i}", lathe(p, (0, -face, 0), [(0, -0.003), (r * 0.075, -0.003),
                                                                                    (r * 0.075, 0.004), (0, 0.004)],
                                                                 seg=24), GOLD_DK, bone, fuse=False, surface="metal")


def hood_and_face(k, hc, hr, fc, fr, bone):
    """The blue hood (fused), the pale face pushed out past its front (fused), and a gold rim round the face (loose)."""
    k.add("hood", ell(hc, hr), BLUE, bone)
    k.add("face", ell(fc, fr), SKIN, bone, surface="skin")
    k.paint(lambda P: inside(np.linalg.norm((P - fc) / fr, axis=1) - 1.0, 0.003) * inside(P[:, 1] - (fc[1] + 0.2 * fr[1]), 0.003),
            SKIN, on=["face", "hood"])
    # The rim lies where the face's outline meets the hood
    pts = []
    for t in np.linspace(-0.5 * math.pi, 1.5 * math.pi + 0.25, 50):
        x, z = math.cos(t), math.sin(t)
        p = fc + np.array([x * fr[0] * 0.93, -0.45 * fr[1], z * fr[2] * 0.93])
        pts.append(p)
    k.add("facerim", outward(tube(pts, [fr[0] * 0.12] * len(pts), seg=10, per=2)), GOLD, bone, fuse=False,
          surface="metal")


def face_marks(k, fc, fr):
    """The fresco face's paint, in every eye state: brows, nose, lips, the ochre swirls and the brow's red mark."""
    s = fr[0] / 0.094
    for sx in (1, -1):
        p, n = on_ell(fc, fr, (sx * 0.46, -0.8, 0.44))
        k.decal(p, n, (0.025 * s, 0.0048 * s), BROW, up=(sx * 0.08, 0, 1), eps=0.0024, rings=6, segs=36)
        for j, (dz, tilt) in enumerate(((-0.2, 0.9),)):
            p, n = on_ell(fc, fr, (sx * 0.72, -0.62, dz))
            k.decal(p, n, (0.02 * s, 0.009 * s), SWIRL, up=(sx * tilt, 0, 1), eps=0.0024, rings=6, segs=36)
    p, n = on_ell(fc, fr, (0.0, -1, -0.1))
    k.decal(p, n, (0.0075 * s, 0.022 * s), NOSE, eps=0.0024, rings=6, segs=32)
    p, n = on_ell(fc, fr, (0.0, -1, -0.46))
    k.decal(p, n, (0.016 * s, 0.0072 * s), LIPS, eps=0.0024, rings=8, segs=40)
    p, n = on_ell(fc, fr, (0.0, -0.75, 0.68))
    k.decal(p, n, (0.007 * s, 0.015 * s), RED, eps=0.0024, outline=polygon([(0, 1), (0.8, -0.3), (0.5, -0.9),
                                                                             (-0.5, -0.9), (-0.8, -0.3)]),
            rings=8, segs=40)


def fresco_eye():
    """A calm half-lidded almond eye: a pale white, a large grey iris, a dark pupil, the dark upper lid across its top."""
    def look(u, v):
        c = np.tile(SCLERA, (len(u), 1))
        c[((u + 0.04) / 0.46) ** 2 + ((v + 0.12) / 0.86) ** 2 < 1] = IRIS
        c[((u + 0.04) / 0.2) ** 2 + ((v + 0.12) / 0.36) ** 2 < 1] = PUPIL
        c[v > 0.36 - 0.25 * u * u] = LID
        return c
    return look


ALMOND = polygon([(-1, 0), (-0.75, 0.55), (-0.35, 0.88), (0, 0.95), (0.4, 0.88), (0.8, 0.5), (1, 0.05),
                  (0.75, -0.45), (0.35, -0.72), (0, -0.76), (-0.4, -0.7), (-0.78, -0.4)])


def lay_eyes(k, fc, fr, half):
    look = fresco_eye()
    def eyes(state):
        for sx in (1, -1):
            p, n = on_ell(fc, fr, (sx * 0.42, -0.9, 0.14))
            f = eye_look(state, look, srgb(SKIN), LID, line=0.2)
            lk = f if sx > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(p, n, half, lk, eps=0.0034, outline=ALMOND, rings=20, segs=56)
    k.eye_states(eyes)


def border(k, fn, width, on, z_hi):
    """A border band: red with a gold line along each edge, along a signed distance fn(P) (nought on its middle)."""
    k.paint(lambda P: inside(np.abs(fn(P)) - width, 0.0025) * inside(P[:, 2] - z_hi, 0.003), GOLD, on=on)
    k.paint(lambda P: inside(np.abs(fn(P)) - width * 0.62, 0.0025) * inside(P[:, 2] - z_hi, 0.003), RED, on=on)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    best = max(np.ptp(V[:, 0] * math.cos(math.radians(a)) + V[:, 1] * math.sin(math.radians(a)))
               for a in (31.5, -31.5, 148.5))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f: %.2f and %.2f of it"
          % (0.853 * w + 0.522 * l, best, sq, (0.853 * w + 0.522 * l) / sq, best / sq))


HC, HR = np.array([0.0, 0.012, 0.52]), np.array([0.138, 0.108, 0.152])
FC, FR = np.array([0.0, -0.056, 0.51]), np.array([0.094, 0.062, 0.108])


def robe_shape(V):
    V = V.copy()
    V[:, 2] = np.maximum(V[:, 2], -0.82)
    w = 1 - 0.36 * V[:, 2]
    V[:, 0] *= w
    V[:, 1] *= 0.9 + 0.1 * w
    return V


def frescuta(src, dest):
    k = Kit(src, coat="cloth")

    # The robe: a flat bell, narrow at the shoulders
    k.add("robe", ell((0, 0.004, 0.23), (0.13, 0.08, 0.17), deform=robe_shape, sub=5), BLUE, "body")
    hood_and_face(k, HC, HR, FC, FR, "head")
    k.add("neck", tube([(0, 0.01, 0.36), (0, 0.012, 0.43)], [0.07, 0.075]), BLUE, "head")
    # Sleeves forward and down, pale hands
    for sx in (1, -1):
        b = f"arm{'R' if sx > 0 else 'L'}"
        k.add(f"sleeve{b}", tube([(sx * 0.085, 0.0, 0.37), (sx * 0.135, -0.03, 0.31), (sx * 0.162, -0.065, 0.245)],
                                 [0.045, 0.05, 0.058]), BLUE, b)
        k.add(f"hand{b}", ell((sx * 0.17, -0.078, 0.205), (0.025, 0.024, 0.033), rot=(20, sx * 15, 0)), SKIN, b,
              surface="skin")
    # Short pale legs under the hem
    for sx in (1, -1):
        b = f"leg{'R' if sx > 0 else 'L'}"
        k.add(f"shin{b}", tube([(sx * 0.05, 0.0, 0.11), (sx * 0.054, -0.004, 0.035)], [0.03, 0.028]), SKIN, b,
              surface="skin")
        k.add(f"foot{b}", ell((sx * 0.055, -0.012, 0.022), (0.03, 0.036, 0.022)), SKIN, b, surface="skin")
        k.paint(lambda P, sx=sx: inside(np.abs(P[:, 2] - 0.075) - 0.006, 0.002) * inside(0.03 - np.abs(P[:, 0] - sx * 0.052), 0.003),
                RED, on=[f"shin{b}"])

    # The cape's border: a V pointed at the chest, the same behind; the star on its point
    def cape(P):
        return P[:, 2] - (0.305 + 0.38 * np.abs(P[:, 0])) + 0.012
    border(k, cape, 0.014, ["robe", "neck"], 0.40)
    p, n = np.array([0.0, -0.08, 0.29]), unit(0, -1, 0.1)
    k.decal(p, n, (0.026, 0.026), GOLD, eps=0.0024, outline=star(6, 0.45), rings=8, segs=72)
    # The sash: from the +X shoulder down across the front to the -X hem
    a, bb = np.array([0.1, 0.33]), np.array([-0.12, 0.11])
    def sash(P):
        e = (bb - a) / np.linalg.norm(bb - a)
        q = np.stack([P[:, 0], P[:, 2]], 1) - a
        return (q[:, 0] * e[1] - q[:, 1] * e[0]) + (P[:, 1] > 0.01) * 9.0      # the front alone
    k.paint(lambda P: inside(np.abs(sash(P)) - 0.017, 0.0025) * inside(P[:, 2] - (0.305 + 0.38 * np.abs(P[:, 0]) - 0.03), 0.003),
            GOLD, on=["robe"])
    k.paint(lambda P: inside(np.abs(sash(P)) - 0.011, 0.0025) * inside(P[:, 2] - (0.305 + 0.38 * np.abs(P[:, 0]) - 0.03), 0.003),
            RED, on=["robe"])
    # The hem's border, the sleeves' cuffs
    border(k, lambda P: P[:, 2] - 0.088, 0.02, ["robe"], 0.2)
    for sx in (1, -1):
        b = f"arm{'R' if sx > 0 else 'L'}"
        cuff = np.array([sx * 0.162, -0.065, 0.245]); ax = unit(sx * 0.027, -0.035, -0.065)
        border(k, lambda P, cuff=cuff, ax=ax: (P - cuff) @ ax + 0.02, 0.014, [f"sleeve{b}"], 0.4)
    # A crack or two in the paint
    for (p0, p1) in (((0.07, -0.08, 0.2), (0.03, -0.085, 0.12)), ((-0.05, 0.085, 0.3), (-0.09, 0.08, 0.2))):
        p0, p1 = np.array(p0), np.array(p1)
        def crack(P, p0=p0, p1=p1):
            t = np.clip(((P - p0) @ (p1 - p0)) / ((p1 - p0) @ (p1 - p0)), 0, 1)
            return inside(np.linalg.norm(P - (p0 + t[:, None] * (p1 - p0)), axis=1) - 0.0028, 0.0015)
        k.paint(crack, CRACK, on=["robe"])
    # The hood's gold star on its brow
    p, n = on_ell(HC, HR, (0, -0.55, 0.84))
    k.decal(p, n, (0.02, 0.02), GOLD, eps=0.0024, outline=star(6, 0.45), rings=8, segs=72)

    halo(k, (0.0, 0.138, 0.565), 0.205, 0.03, "head")
    face_marks(k, FC, FR)
    k.build(voxel=0.0048, smooth=3, band=0.004, wband=0.04)
    board(k.ob)
    lay_eyes(k, FC, FR, (0.027, 0.016))
    k.export(dest)


if __name__ == "__main__":
    frescuta(*args())
