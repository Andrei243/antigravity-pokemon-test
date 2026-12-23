# Martisoara, the March charm (Carpathia No. 10184), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/martisoara.py -- <the export's Martisoara.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10184-Martisoara.jpg) and its brief (CP-dex-4, "184. Martisoara: the
# March charm"): a bunch of snowdrops that has jumped up and dances. Many green stems bound at the waist with the martisor,
# the twisted red and white cord of the first of March; below the cord their cut ends spread like a skirt, above it leaves
# stand and fly to every side and five flowers hang from their bows, a laughing face in the largest. Two leafy stems are its
# arms, two its legs, mid leap. A four-leaved clover rimmed with gold hangs on its breast from the same cord, and the cord's
# two ends stream away with their tassels, one white, one red.
#
# The flowers and leaves are ghiocel.py's (Bell, bell, blade); the cord is strigoion.py's rope.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

g_ = sibling("ghiocel"); c_ = g_.c_; rope = sibling("strigoion").rope
v_, u_, m, mix, flat = g_.v_, g_.u_, g_.m, g_.mix, g_.flat
TOWARD, RIGHT, UP, Place = g_.TOWARD, g_.RIGHT, g_.UP, g_.Place
Bell, bell, blade = g_.Bell, g_.bell, g_.blade

STEM, STEMLT, STEMDK, STEMDP = "#5F8A40", "#82A95A", "#3E6630", "#2A4823"
RED, REDDK, WHITE, WHITEDK = "#D3352F", "#96201F", "#F4F3EE", "#B9C0C6"
GOLD, GOLDLT, CLOVER, CLOVERLT = "#D9A233", "#F6D372", "#3E9A3C", "#6FC45A"
CORD = dict(rope=RED, ropedk=WHITE)
AT = Place(495, 935, 0.00121, 0.012)
LEAFY = ((0, 0.25), (0.25, 0.8), (0.5, 1.0), (0.78, 0.7), (0.93, 0.32), (1, 0.05))


def crown(P):
    """What stands over the cord leans with the head the more the higher it is."""
    py = AT.back(P)[1]; h = 0.75 * smoothstep(500, 330, py); return {"head": h, "body": 1 - h}


def limb(b, x0, x1, most=0.9):
    return lambda P: (lambda q: {b: q, "body": 1 - q})(most * smoothstep(x0, x1, AT.back(P)[0]))


def green(V, seed=0.0, top=None):
    """A stem's colours: light on its left side as the picture has it, dark on the other."""
    N = np.asarray(V); s = N @ RIGHT; return mix(flat(STEM, len(V)), STEMLT, np.full(len(V), 0.5 + 0.5 * math.sin(seed * 2.3)) * 0.6)


def add_bunch(k, at):
    """The stems bound together: a ring of them round a dark heart, close at the waist, spreading below it to their cut ends."""
    U = at.U; V, F = m.loft([(at(492, y, 0), w * U, w * 0.9 * U, w * 0.9 * U) for y, w in ((392, 34), (440, 46), (520, 44), (578, 40), (640, 48), (690, 40))], TOWARD, side=RIGHT, seg=20); m.tint(k, "core", (V, F), flat(STEMDP, len(V)), "body", surface="leaf")
    rs = np.random.RandomState(7); n = 15; R = c_.around([(395, 33), (440, 47), (520, 48), (578, 44), (640, 60), (700, 82), (770, 104)])
    for ring, (n, y1, r, g0) in enumerate(((15, 735, 12.5, 1.0), (10, 700, 12, 0.72))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n + rs.uniform(-0.08, 0.08); low = y1 + rs.uniform(-34, 26); Y = np.array([400, 460, 520, 578, 625, (625 + low) / 2, low]); q = R(Y) * g0; q[-3:] *= rs.uniform(0.9, 1.12); da = np.array([0, 0, 0, 0, 0.02, 0.05, 0.1]) * rs.choice([-1, 1])
            P = [at(492 + w * math.sin(a + e), y, w * 0.92 * math.cos(a + e)) for y, w, e in zip(Y, q, da)]
            V, s, b = m.tress(P, np.array([8, r, r, r * 0.92, r, r * 1.06, r * 1.1]) * U, None, 1.0, seg=8, per=3); C = mix(green(V[0], i * 1.7 + ring), STEMDK, smoothstep(0.4, -0.7, b) * 0.5); C = mix(C, "#A9C57E", (s > 0.985) * 0.9); m.tint(k, f"stem{ring}_{i}", V, C, "body", surface="leaf")


def add_leaves(k, at):
    """The long leaves: those that stand among the flowers, and those that fly out at its sides."""
    L = [("up0", [(540, 400, -20), (572, 290, -34), (578, 190, -40), (560, 120, -36), (543, 88, -30)], 21, 0), ("up1", [(500, 330, -30), (492, 230, -36), (456, 146, -30), (408, 112, -22), (356, 122, -14)], 17, 1), ("up2", [(556, 400, -26), (584, 290, -40), (624, 206, -44), (672, 162, -40), (718, 156, -34)], 20, 1),
         ("up3", [(470, 330, -40), (452, 262, -50), (440, 188, -50)], 15, 0), ("up4", [(566, 400, -34), (610, 310, -48), (654, 214, -48)], 21, 0), ("up5", [(500, 400, -46), (500, 280, -74), (520, 190, -92), (560, 140, -108)], 20, 0)]
    for n, P, w, fl in L:
        blade(k, at, n, P, w, "head", crown, face=TOWARD + UP * 0.25 * fl, prof=((0, 0.5), (0.35, 0.9), (0.6, 1.0), (0.84, 0.7), (0.95, 0.34), (1, 0.05)), tones=(STEM, STEMLT, STEMDK), pale="#A9C57E" if fl else None, na=20)
    S = [("fly0", [(540, 526, -10), (630, 480, -26), (740, 424, -36), (822, 356, -40), (872, 296, -40)], 21, "armR", 560, 800), ("fly1", [(540, 540, 0), (640, 508, -10), (760, 482, -18), (846, 436, -22), (900, 374, -22)], 21, "armR", 560, 800), ("fly2", [(540, 550, 10), (620, 546, 20), (700, 572, 26), (764, 614, 28), (822, 630, 28)], 20, "armR", 560, 800),
         ("fly3", [(446, 500, -14), (396, 474, -26), (336, 414, -34), (294, 348, -36)], 20, "armL", 430, 280), ("fly4", [(446, 552, 10), (384, 568, 24), (322, 626, 32), (268, 684, 34)], 20, "armL", 430, 280), ("fly5", [(480, 520, -40), (420, 520, -90), (350, 560, -120), (300, 620, -130)], 20, "body", 0, 1), ("fly6", [(520, 520, -40), (580, 500, -96), (650, 510, -124), (720, 560, -134)], 20, "body", 0, 1)]
    for n, P, w, b, x0, x1 in S:
        blade(k, at, n, P, w, b, limb(b, x0, x1, 0.45) if b != "body" else None, face=TOWARD + UP * 0.35, tones=(STEM, STEMLT, STEMDK), prof=((0, 0.5), (0.3, 0.85), (0.6, 1.0), (0.84, 0.72), (0.95, 0.34), (1, 0.05)), na=20)


def sprig(k, at, name, line, r, leaves, bone, share):
    """A leafy stem: an arm or a leg."""
    U = at.U; V, s, b = m.tress(at.line(line), np.array(r) * U, None, 1.0, seg=10, per=5); m.tint(k, name, V, mix(mix(flat(STEM, len(b)), STEMLT, smoothstep(0.1, 0.8, b) * 0.7), STEMDK, smoothstep(-0.2, -0.9, b) * 0.7), bone, share=share, surface="leaf")
    for i, (P, w) in enumerate(leaves):
        blade(k, at, f"{name}leaf{i}", P, w, bone, share, prof=LEAFY, tones=(STEM, STEMLT, STEMDK), na=14, thick=6)


def add_limbs(k, at):
    sprig(k, at, "armstemL", [(446, 484, 20), (400, 506, 36), (346, 518, 46), (278, 494, 54), (236, 470, 56)], (15, 15, 13, 11, 8), (([(252, 480, 56), (222, 462, 60), (188, 456, 62)], 12), ([(262, 484, 56), (232, 432, 58), (216, 364, 58)], 19), ([(294, 500, 52), (284, 446, 56), (272, 392, 56)], 16), ([(366, 516, 44), (336, 548, 52), (296, 564, 56)], 17), ([(396, 504, 38), (358, 488, 48), (312, 460, 52)], 16)), "armL", limb("armL", 440, 330))
    sprig(k, at, "armstemR", [(540, 484, 26), (582, 512, 44), (640, 532, 56), (700, 520, 64), (740, 496, 66)], (15, 15, 13, 11, 8), (([(620, 528, 54), (642, 562, 60), (668, 590, 62)], 18), ([(690, 522, 62), (712, 486, 66), (746, 454, 66)], 18), ([(716, 514, 64), (752, 494, 68), (782, 456, 68)], 17)), "armR", limb("armR", 545, 640))
    leg = lambda b: (lambda P: (lambda q: {b: q, "body": 1 - q})(0.85 * smoothstep(690, 770, at.back(P)[1])))
    sprig(k, at, "legstemL", [(474, 650, 6), (478, 740, 20), (504, 812, 34), (520, 872, 36), (512, 912, 40), (498, 936, 46)], (18, 21, 18, 17, 15, 7), (([(508, 826, 36), (470, 806, 46), (436, 760, 48)], 18), ([(518, 880, 38), (536, 850, 42), (540, 806, 40)], 14)), "legL", leg("legL"))
    sprig(k, at, "legstemR", [(520, 650, -4), (548, 720, -8), (594, 778, -6), (642, 820, 0), (668, 862, 4), (676, 902, 8)], (18, 21, 18, 17, 16, 7), (([(606, 790, -4), (572, 796, 10), (528, 778, 14)], 15), ([(642, 822, 0), (636, 770, -6), (614, 714, -8)], 18)), "legR", leg("legR"))


def tassel(k, name, p, d, L, r, colour, shade, bone, band, share=None):
    """A tassel: a bound knob, and threads that open to an uneven hem."""
    d = unit(*d); X = unit(*np.cross(d, TOWARD)); Y = np.cross(d, X); V, F = ell((0, 0, 0), (r * 0.52,) * 3, sub=3); m.tint(k, name + "knob", (V + p, F), mix(flat(colour, len(V)), shade, smoothstep(0.1, -0.9, V @ UP / (r * 0.5)) * 0.8), bone, share=share, surface="cloth")
    q, n = 40, 11; t = np.linspace(0, 1, n); a = np.linspace(0, 2 * math.pi, q, endpoint=False); T, A_ = np.meshgrid(t, a, indexing="ij"); w = np.abs(np.sin(A_ * 5)); R = r * np.interp(T, [0, 0.12, 0.35, 0.7, 1], [0.3, 0.52, 0.8, 0.98, 1.12]) * (0.86 + 0.16 * w); H = r * 0.36 + (L - r * 0.36) * T * (1 - 0.16 * (1 - w) * T - 0.06 * np.sin(A_ * 2 + 1) * T)
    P = p + X * (np.cos(A_) * R)[..., None] + Y * (np.sin(A_) * R)[..., None] + d * H[..., None]; V = np.vstack([P.reshape(-1, 3), p + d * r * 0.3, p + d * L * 0.72]); e = n * q; F = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)] + [[e, (j + 1) % q, j] for j in range(q)] + [[e + 1, (n - 1) * q + j, (n - 1) * q + (j + 1) % q] for j in range(q)]
    C = np.vstack([mix(flat(colour, e), shade, (smoothstep(0.55, 0.1, w) * smoothstep(0.1, 0.35, T)).ravel() * 0.85), srgb(colour)[None], srgb(shade)[None] * 0.6]); m.tint(k, name, outward((V, F)), C, bone, share=share, surface="cloth")
    P = [p + d * r * 0.44 + (X * math.cos(t) + Y * math.sin(t)) * r * 0.46 for t in np.linspace(0, 2 * math.pi, 19)]; u_.cord_of(k, name + "band", np.array(P), r * 0.13, band, bone, share=share, surface="cloth", ends=1)


def add_cord(k, at):
    U = at.U; D = v_.Drape(at, [(420, 438, 550, 0, 58, 54), (520, 432, 556, 0, 60, 56), (578, 434, 552, 0, 58, 54), (640, 420, 566, 0, 70, 64)]); w = np.linspace(0, 360, 61)
    for i, (y, tilt) in enumerate(((558, 5), (580, -4), (600, 3))):
        rope(k, f"belt{i}", D.put(w, y + tilt * np.sin(np.radians(w - 40)), 1), 12.5 * U, CORD, pitch=4.4)
    N = v_.Drape(at, [(400, 456, 536, 0, 46, 44), (440, 440, 548, 0, 58, 54), (500, 434, 554, 0, 60, 56)]); rope(k, "necklace", N.put(w, 470 - 34 * (1 - np.cos(np.radians(w + 16))) / 2 - 0 * w, 3), 10 * U, CORD, pitch=4.4)
    knot = (534, 580, 62)
    for i in range(3):
        c = at(knot[0] + (i - 1) * 7, knot[1] + (i % 2) * 5, knot[2] + 4 * i); a = np.linspace(0, 2 * math.pi, 15); t = 0.6 * (i - 1); rope(k, f"knot{i}", np.array([c + (RIGHT * math.cos(q) * 13 + (UP * math.cos(t) + TOWARD * math.sin(t)) * math.sin(q) * 21) * U for q in a]), 9.5 * U, CORD, pitch=4.4)
    for n, L, col, sh, bd, ln in (("white", [knot, (566, 616, 74), (620, 634, 82), (684, 634, 88), (724, 652, 92), (746, 680, 94)], WHITE, WHITEDK, RED, 96), ("red", [knot, (556, 630, 76), (600, 668, 88), (652, 684, 98), (688, 704, 104), (704, 734, 106)], RED, REDDK, WHITE, 104)):
        P = spline(at.line(L), n=40); rope(k, f"tail{n}", P, 9.5 * U, CORD, pitch=4.4); d = unit(*(P[-1] - P[-4])) * 0.6 + (RIGHT * 0.62 - UP * 0.5 if n == "white" else RIGHT * 0.22 - UP * 0.75); tassel(k, n, P[-1] + unit(*d) * 14 * U, d, ln * U, 38 * U, col, sh, "body", bd)


def add_clover(k, at):
    """The charm: four hearts of green in a rim of gold, on its ring."""
    U = at.U; o = at(470, 520, 78); f = unit(*(TOWARD - RIGHT * 0.12 + UP * 0.1)); s = unit(*np.cross(UP, f)); u = np.cross(f, s); S, C = [], []
    def disc(x, y, r, t, z, col, lit=None):
        V, F = ell((0, 0, 0), (r, r, t), sub=3); W = o + (s * x + u * y) * U + V[:, :1] * U * s + V[:, 1:2] * U * u + (V[:, 2:] + z) * U * f; S.append(outward((W, F))); C.append(mix(flat(col, len(V)), lit or col, smoothstep(0.1, 0.9, (V[:, 1] - V[:, 0]) / r)))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        for g in (0.24, -0.24):
            disc(23 * math.cos(a + g), 23 * math.sin(a + g), 17, 5, 0, GOLD, GOLDLT); disc(23 * math.cos(a + g), 23 * math.sin(a + g), 11.5, 5, 5, CLOVER, CLOVERLT)
    disc(0, 0, 12, 5, 4, CLOVER, CLOVER); disc(0, 0, 5, 5, 7, GOLD, GOLDLT); m.tint(k, "clover", m.join(S), np.vstack(C), "body", surface="metal")
    u_.cord_of(k, "cloverstem", np.array([o + (s * x + u * y + f * 3) * U for x, y in ((0, -8), (4, -28), (12, -46))]), 4.5 * U, GOLD, "body"); u_.cord_of(k, "cloverring", np.array([o + (s * math.cos(t) * 8 + u * (40 + math.sin(t) * 10)) * U for t in np.linspace(0, 2 * math.pi, 15)]), 3.8 * U, GOLD, "body", ends=1)


def add_flowers(k, at):
    """Five flowers on their bows; the largest has the face. Returns that face."""
    U = at.U; bow = lambda n, L, r=9: m.tint(k, n, *(lambda V: (V, green(V[0], 1.0)))(outward(tube(at.line(L), np.array([r * 1.2] * 2 + [r] * (len(L) - 2)) * U, seg=9, per=5))), "head", share=crown, surface="leaf")
    bow("bow0", [(548, 400, -44), (566, 290, -40), (566, 200, -24), (540, 160, -6), (514, 172, 10), (504, 204, 20)], 10); B = Bell(at(501, 212, 30), -UP * 1.0 - RIGHT * 0.06 + TOWARD * 0.05, TOWARD - RIGHT * 0.2, 268 * U); face = bell(k, "bell", B, "head", crown, petals=((0, 1), (84, 0), (146, 0), (214, 0), (292, 0)), face=True, wreath=False)
    for i, (L, apex, d, f, ln) in enumerate((([(500, 330, -36), (486, 220, -34), (462, 166, -26), (426, 156, -16), (398, 176, -8)], (392, 196, -6), -UP - RIGHT * 0.42, TOWARD - RIGHT * 0.3, 158), ([(560, 380, -30), (594, 270, -34), (636, 206, -30), (672, 198, -22), (690, 212, -16)], (694, 230, -12), -UP + RIGHT * 0.52, TOWARD + RIGHT * 0.3, 158),
                                                ([(560, 400, 0), (574, 310, 16), (600, 266, 22), (626, 270, 28)], (632, 296, 30), -UP + RIGHT * 0.24, TOWARD + RIGHT * 0.2, 176), ([(500, 380, -50), (500, 270, -80), (490, 200, -110), (478, 190, -128)], (470, 214, -138), -UP * 1.0 - TOWARD * 0.35 - RIGHT * 0.1, -TOWARD, 190))):
        bow(f"bow{i + 1}", L); bell(k, f"bell{i + 1}", Bell(at(*apex), d, f, ln * U), "head", crown, petals=((0, 0), (72, 0), (144, 0), (216, 0), (288, 0)), detail=0.62, wreath=False)
    return face, B


def martisoara(src, out):
    k = Kit(src, coat="leaf"); at = AT
    add_bunch(k, at); add_leaves(k, at); add_limbs(k, at); add_cord(k, at); add_clover(k, at); S, B = add_flowers(k, at)
    c = at.back(B.at(np.zeros(1), np.array([0.34]), np.array([0.71]))); cx, cy = float(c[0][0]), float(c[1][0]); print("DBG face", cx, cy); tree = g_.visage(k, S, at, ((cx - 50, cy + 25), (cx + 50, cy + 26)), (18, 12), "head", crown)
    mouth = lambda Q: np.where((Q[:, 1] > cy + 33)[:, None], srgb("#E8737A"), srgb("#5A1C22")); c_.stamp(k, tree, at, "mouth", [(cx - 17, cy + 20), (cx - 6, cy + 23), (cx + 6, cy + 23), (cx + 17, cy + 20), (cx + 13, cy + 34), (cx, cy + 41), (cx - 13, cy + 34)], mouth, "head", centre=(cx, cy + 30), rings=6, smooth=True, share=crown)
    u_.build(k, None); c_.round_eyes(k, tree, at, ((cx - 33, cy), (cx + 33, cy)), (20, 25), g_.dewy, "#F0EAD8", g_.INK, "head", line=0.17, share=crown)
    k.export(out)


if __name__ == "__main__":
    martisoara(*args())
