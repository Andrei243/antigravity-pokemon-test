# Glimmane (No. 5078 of our own, grown from Rapidash-Galar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glimmane.py -- <the export's Glimmane.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5078-Glimmane.jpg) and the side view of its three-view sheet: the unicorn
# grown tall and fine, its mane a cloak of pastel light: on its right side a sweep that lies along the back, on its left a
# great fall from poll to hocks that runs on past the hind legs; a long horn of pearl wound with a faint rainbow, a
# second small mane at the tail's root, a bare stalk of a tail that ends in a curl of the same light, lilac hooves.
# Places are the side view's pixels (M), the head's a little larger than drawn (HS).
# To be shared: `hair` (a broad lock of light whose colours run side by side along it) and `unihorn` (a wound horn).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, frames, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
gl, Limb, ramp, Bird, cutout, so, ex, tone = ho.gl, ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone
Sheet = sibling("cobaltarch").Sheet
reweigh = sibling("nimbolga").reweigh

COAT, SHADE, BLUSH = "#C0C8DC", "#9799C2", "#D6B4D2"
PINK, ROSE, LILAC, VIOLET, AQUA, SKY = "#F2ACDA", "#F8CCE9", "#B79CE8", "#9A84D8", "#90DAF0", "#9ABCF2"
INK, HOOF = "#65509C", ("#A48CD2", "#C9B8EA", "#7460A8")
LIGHT = (0.5, 0.3, 0.5)
Q = 0.001956
M = Sheet(710, 692, Q, -1)
BIG = 1.15
HS = Sheet(575 + 135 / BIG, 215 + 477 / BIG, Q * BIG, -1)

# colours across a lock, from its upper or hinder edge to the other
WIDE = [(-1, PINK), (-0.72, ROSE), (-0.45, LILAC), (-0.12, AQUA), (0.12, "#B4ECF6"), (0.4, SKY), (0.68, LILAC), (1, PINK)]
ROSY = [(-1, PINK), (-0.35, ROSE), (0.15, "#D3A8E8"), (0.6, LILAC), (1, PINK)]
COOL = [(-1, LILAC), (-0.4, SKY), (0.05, AQUA), (0.45, "#A9A6EE"), (1, PINK)]
DEEP = [(-1, LILAC), (-0.5, VIOLET), (-0.1, SKY), (0.2, AQUA), (0.55, VIOLET), (0.85, LILAC), (1, PINK)]


def hair(b, name, pts, half, bone, bands, face, thick=0.24, n=34, m=22, strands=4, seed=0.0, end=PINK, deep=0.1, mirror=False):
    """
    A broad lock of light along a curve: half its half width at each point, its colours side by side along it (bands: across, from
    -1 to 1), a pale thread where strands part, its end running into one colour; face the way its broad side looks.
    """
    L = spline(pts, n=n); T, A, B = frames(L, face=face); t = np.linspace(0, 1, n); w = np.maximum(np.interp(t, np.linspace(0, 1, len(half)), half), 0.0012)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); u = np.cos(a)[None] + 0.0 * t[:, None]; v = np.sin(a)[None]
    p = strands * 1.6 * u + 1.1 * np.sin(4.2 * t[:, None] + seed) + seed; r = np.abs(np.cos(p)); h = w * thick * np.interp(t, [0, 0.12, 0.8, 1], [1.2, 1, 1, 1.3])
    V, F = ex.solid(L[:, None] + A[:, None] * (u * w[:, None])[..., None] + B[:, None] * (v * h[:, None] * (1 - 0.35 + 0.35 * r))[..., None])
    x = np.clip(u + 0.13 * np.sin(5 * t[:, None] + seed) * (1 - np.abs(u)), -1, 1); C = ramp(x.ravel(), bands)
    q = (smoothstep(0.72, 1.0, np.repeat(t, m)) * 0.9)[:, None]; C = C * (1 - q) + srgb(end) * q
    g = (r.ravel() < 0.24) * (np.abs(u.ravel()) < 0.9); C = C * np.where(g, 1 - deep * 2.1, 1.0)[:, None]
    s = (np.abs(p.ravel() % math.pi - 0.5) < 0.2) * (np.repeat(t, m) < 0.86); C = C + (1.0 - C) * (0.42 * s)[:, None]                                 # the pale threads
    C = C * (1 - 0.2 * (v < -0.15) - deep * (np.abs(u) > 0.93)).ravel()[:, None]
    C = np.vstack([C, C[:1], C[-1:]]); b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, glow=LIGHT, surface="hair", mirror=mirror)


def unihorn(b, name, root, tip, r, bone, turns=7.5, n=110, m=18, stops=None, groove="#8F7FC0"):
    """A long horn wound round with a groove, its colours running along it."""
    root, tip = np.array(root, float), np.array(tip, float); d = unit(*(tip - root)); x = unit(*np.cross(d, (1, 0, 0))); y = np.cross(d, x); t = np.linspace(0, 1, n); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    f = (turns * (t[:, None] ** 0.85) + a[None] / (2 * math.pi)) % 1.0; s = np.minimum(f, 1 - f) * 2; k = 1 - 0.24 * np.exp(-(s / 0.24) ** 2); R = r * (1 - t) ** 0.9 + 0.0015
    V, F = ex.solid(root + d * (np.linalg.norm(tip - root) * t)[:, None, None] + (np.cos(a)[None, :, None] * x + np.sin(a)[None, :, None] * y) * (R[:, None] * k)[..., None])
    C = ramp(np.repeat(t, m) + 0.05 * (f.ravel() - 0.5), stops); g = np.exp(-(s.ravel() / 0.27) ** 2)[:, None] * 0.75; C = C * (1 - g) + srgb(groove) * g
    b.add(name, (V, F), None, bone, tint=np.vstack([C, C[:1], C[-1:]]), fuse=False, surface="shell")


TRUNK = Limb(M, [(836, 400, 14, 0, 16), (826, 398, 38, 0, 34), (798, 396, 57, 0, 47), (750, 410, 69, 0, 50), (695, 432, 66, 0, 50), (645, 437, 69, 0, 50), (612, 424, 72, 0, 48), (594, 418, 52, 0, 38)], ref=(0, 0, 1))
NECK = Limb(M, [(618, 385, 58, 0, 42), (600, 335, 46, 0, 34), (583, 275, 35, 0, 27), (576, 218, 29, 0, 24)])
FORE = Limb(M, [(620, 415, 40, 30, 27), (621, 475, 30, 36, 25), (620, 522, 21.5, 38, 20), (618, 556, 22, 38.5, 21), (621, 600, 14.5, 39, 14.5), (624, 640, 17.5, 39, 17.5), (619, 664, 18, 39, 18)])
HIND = Limb(M, [(792, 405, 52, 28, 32), (794, 455, 42, 35, 29), (812, 500, 28, 38, 23), (842, 534, 22, 40, 18.5), (845, 582, 14.5, 40, 14.5), (840, 634, 17.5, 40, 17.5), (833, 660, 18.5, 40, 18)])
SKULL = Limb(HS, [(588, 208, 18, 0, 18), (568, 209, 32, 0, 26), (540, 219, 32, 0, 24), (516, 239, 21, 0, 17), (501, 254, 17.5, 0, 15), (492, 262, 11, 0, 11)], ref=(0, -0.6, 0.8))


def add_body(b):
    for n, L, bone, seg in (("trunk", TRUNK, "body", 28), ("neck", NECK, "head", 24), ("skull", SKULL, "head", 24)):
        b.add(n, L.shape(seg), COAT, bone)
    b.add("fore", FORE.shape(20), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(20), COAT, "hind{s}", mirror=True)
    b.add("breast", ell(M(596, 418, 17), (0.058, 0.074, 0.112), rot=(-8, 0, 0)), COAT, "body", mirror=True); b.add("breastm", ell(M(598, 405), (0.062, 0.088, 0.135), rot=(-8, 0, 0)), COAT, "body")
    b.add("jaw", ell(HS(559, 234, 11), (0.027, 0.046, 0.04)), COAT, "head", mirror=True)
    b.add("lip", ell(HS(504, 268), (0.023, 0.026, 0.0145), rot=(24, 0, 0)), COAT, "head")
    b.paint(lambda P: 0.8 * smoothstep(0.5, 0.4, P[:, 2]) * (P[:, 2] > 0.32), SHADE, on=["trunk"])
    b.paint(lambda P: 0.75 * smoothstep(0.05, 0.02, np.abs(P[:, 0])) * (P[:, 2] < 0.45), SHADE, on=["fore", "hind"])
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.1, P[:, 2]), "#B3A9D6", on=["fore", "hind"])
    b.paint(lambda P: 0.6 * np.exp(-((P[:, 1] - 0.2) / 0.05) ** 2 - ((P[:, 2] - 0.55) / 0.08) ** 2), BLUSH, on=["trunk", "hind"])
    b.paint(lambda P: 0.6 * np.exp(-((P[:, 1] + 0.2) / 0.05) ** 2 - ((P[:, 2] - 0.5) / 0.08) ** 2), BLUSH, on=["trunk", "fore", "breast"])
    b.paint(lambda P: 0.65 * smoothstep(-0.435, -0.5, P[:, 1]) * (P[:, 2] > 0.7), "#C7B2DC", on=["skull", "lip"])
    c = HS(546, 229); b.paint(lambda P: 0.7 * np.exp(-((P[:, 1] - c[1]) / 0.024) ** 2 - ((P[:, 2] - c[2]) / 0.018) ** 2) * (np.abs(P[:, 0]) > 0.03), "#E3A9CF", on=["skull", "jaw"])


def add_head(b, tree):
    unihorn(b, "horn", HS(541, 197), HS(421, 70), 0.0265, "head", stops=[(0, "#CDBBE8"), (0.14, "#E9D3EC"), (0.28, "#BFE6F0"), (0.42, "#D8F0C9"), (0.54, "#F6EBB4"), (0.66, "#F5CADB"), (0.8, "#D9CBF2"), (1, "#EFEAF8")])
    for s in (1, -1):                                                         # ears: leaves turned a little out, lilac within
        p, q = HS(560, 186, 14 * s), HS(551, 141, 24 * s); d = q - p; ln = np.linalg.norm(d); f = unit(0.42 * s, -0.9, 0.05); L = [p - d * 0.15, p + d * 0.3, p + d * 0.68, q]
        (V, F), t, u, k = gl.vane(spline(L, n=12), 0.0235 * np.interp(np.linspace(0, 1, 12), [0, 0.35, 0.7, 1], [0.7, 1, 0.72, 0.03]), 0.0235 * np.interp(np.linspace(0, 1, 12), [0, 0.35, 0.7, 1], [0.7, 1, 0.72, 0.03]), f, 0.021)
        b.add(f"ear{s}", (V, F), None, "head", tint=np.where((k > 0)[:, None] & (np.abs(u) < 0.5)[:, None], srgb("#9079BE"), srgb(COAT)), fuse=False)
        g = so.Face(tree, HS(500, 253, 13), (0.72, -0.68, 0.12), s); b.add(f"nostril{s}", cutout(g.at, [(x * 0.0085, y * 0.0085) for x, y in ((-0.7, -1.1), (-0.8, 0.2), (0.0, 1.35), (0.8, 0.9), (0.5, 0.1), (0.1, -0.9))], 0.0016, 0.006, 0.01), "#7F69AE", "head", fuse=False, surface="skin")
        L = [np.array(tree.find_nearest(Vector(HS(X, Y, x * s)))[0]) for X, Y, x in ((489, 268, 2), (497, 269, 10), (510, 263, 14), (521, 256, 16))]
        b.add(f"mouth{s}", outward(tube(spline(L, n=12), np.interp(np.linspace(0, 1, 12), [0, 0.6, 1], [0.0034, 0.0034, 0.0014]), seg=6, per=1)), "#8772B4", "head", fuse=False)


def drape(tree, rows, s, off=0.012, low=0.03):
    """The side view's places (X, Y, how far out at least) let down on the side s of the body."""
    P = []
    for X, Y, x in rows:
        p = M(X, Y); h = tree.ray_cast(Vector((0.5 * s, p[1], p[2])), Vector((-s, 0, 0)), 0.5); x = x * Q
        P.append((s * max(x, abs(h[0][0]) + off if h[0] is not None else low), p[1], p[2]))
    return P


def add_mane(b, tree):
    px = lambda *w: [x * Q for x in w]; n = [0]
    def lay(tag, rows, half, bands, s=1, **kw):
        kw.setdefault("face", (0.93 * s, -0.2, 0.3)); hair(b, f"{tag}{n[0]}", drape(tree, rows, s, kw.pop("off", 0.012)), px(*half), "head", bands, seed=n[0] * 1.7, **kw); n[0] += 1
    # the root of it all, over the poll and down the nape
    b.add("nape", outward(tube([M(556, 163), M(585, 166), M(612, 200), M(622, 250), M(636, 305), M(655, 345)], px(12, 22, 26, 25, 22, 10), seg=14, per=4)), "#A98FDC", "head", fuse=False, glow=LIGHT, surface="hair")
    # over the crown, two flicks and the long roll that breaks behind
    lay("crest", [(556, 182, 4), (572, 144, 9), (612, 137, 10), (648, 160, 10), (676, 168, 10), (689, 146, 11)], (3, 16, 19, 15, 9, 0.6), ROSY, thick=0.7)
    lay("crest", [(562, 180, -4), (558, 146, -4), (574, 134, -4), (582, 108, -4)], (3, 12, 8, 0.6), ROSY, thick=0.7, n=20)
    lay("crest", [(566, 172, -6), (610, 158, -10), (655, 178, -12), (690, 205, -14), (712, 200, -16), (722, 182, -16)], (12, 20, 22, 15, 8, 0.6), COOL, s=-1, thick=0.6)
    for s in (1, -1):
        lay("fall", [(572, 176, 12), (628, 183, 20), (672, 205, 20), (700, 240, 18), (699, 272, 18)], (12, 23, 25, 16, 0.6), WIDE, s=s, thick=0.45, off=0.01)
        lay("fall", [(585, 186, 14), (640, 222, 24), (664, 266, 26), (680, 300, 24), (712, 300, 22), (722, 284, 22)], (14, 30, 28, 16, 8, 0.6), ROSY, s=s, thick=0.36, off=0.014)
    # down the middle of the nape, seen from behind
    for i, (R, h, c) in enumerate((([(560, 158), (600, 172), (636, 215), (646, 265), (660, 300)], (14, 26, 28, 18, 0.6), COOL), ([(590, 190), (632, 235), (648, 290), (662, 335), (690, 352)], (18, 28, 27, 17, 0.6), ROSY))):
        hair(b, f"nape{i}", [M(X, Y, 3 - 6 * i) for X, Y in R], px(*h), "head", c, (-0.15 + 0.2 * i, 0.9, 0.4), thick=0.5, seed=i * 2.0)
    # the side the drawing shows: down the neck, over the withers and back along the spine
    lay("sweep", [(566, 174, 12), (580, 184, 20), (612, 236, 30), (630, 290, 36), (650, 332, 40), (696, 346, 38), (744, 327, 30), (792, 333, 24), (815, 341, 20)], (8, 18, 31, 38, 42, 33, 20, 9, 0.6), WIDE, thick=0.24, n=48, m=28, strands=5, off=0.018)
    lay("sweep", [(570, 178, 14), (590, 206, 24), (600, 252, 30), (612, 315, 38), (648, 368, 46), (690, 376, 46), (728, 350, 40), (762, 338, 34)], (6, 11, 14, 15, 15, 12, 8, 0.6), ROSY, thick=0.4, n=36, off=0.03, end=ROSE)
    lay("sweep", [(564, 178, 14), (580, 208, 25), (590, 250, 30), (584, 296, 32), (588, 334, 36), (606, 356, 38), (626, 350, 40)], (6, 11, 15, 14, 12, 8, 0.6), COOL, thick=0.42, off=0.022)
    # the cloak: broad falls from the neck down the other side, past belly and hocks, trailing behind
    C = (-0.94, -0.25, 0.2)
    lay("cloak", [(572, 172, 10), (596, 208, 26), (652, 285, 46), (715, 350, 62), (782, 415, 72), (828, 480, 76), (872, 500, 76)], (8, 26, 46, 52, 42, 20, 0.6), ROSY, s=-1, face=C, thick=0.16, off=0.02, n=40)
    lay("cloak", [(570, 174, 12), (590, 218, 30), (636, 315, 54), (694, 412, 74), (756, 495, 80), (820, 552, 82), (880, 572, 82), (918, 552, 80)], (9, 26, 50, 62, 56, 34, 13, 0.6), WIDE, s=-1, face=C, thick=0.15, off=0.028, n=44, m=28, strands=5)
    lay("cloak", [(568, 176, 13), (584, 226, 32), (610, 335, 56), (652, 440, 78), (704, 525, 82), (772, 582, 80), (848, 610, 76), (912, 616, 70), (950, 645, 66), (984, 622, 62)], (9, 25, 50, 62, 60, 44, 27, 14, 8, 0.6), DEEP, s=-1, face=C, thick=0.15, off=0.02, n=52, m=28, strands=5)
    lay("cloak", [(565, 178, 13), (577, 236, 32), (580, 345, 58), (594, 445, 78), (634, 525, 80), (690, 580, 76), (742, 618, 72), (782, 616, 70)], (9, 24, 46, 55, 48, 29, 12, 0.6), WIDE, s=-1, face=C, thick=0.16, off=0.03, n=44, m=26, strands=5)
    lay("cloak", [(562, 182, 14), (572, 248, 30), (550, 340, 58), (541, 430, 78), (550, 505, 76), (578, 548, 70), (614, 548, 66)], (8, 21, 38, 42, 31, 15, 0.6), COOL, s=-1, face=C, thick=0.2, off=0.02, n=38)
    lay("cloak", [(566, 262, 24), (524, 325, 52), (504, 390, 66), (514, 445, 66), (502, 474, 62), (484, 452, 60)], (12, 22, 25, 18, 9, 0.6), ROSY, s=-1, face=C, thick=0.24, off=0.02, n=34)
    lay("cloak", [(562, 270, 22), (528, 300, 40), (502, 325, 48), (494, 352, 50)], (9, 12, 9, 0.6), ROSY, s=-1, face=C, thick=0.36, n=20)
    # small stars in it, on the face each camera sees
    rs = np.random.RandomState(5078); H = [p for p in b.k.parts if p["name"].startswith(("cloak", "sweep"))]
    for i in range(30):
        p = H[rs.randint(len(H))]; V = p["V"]; s = -1 if p["name"].startswith("cloak") else 1; j = rs.randint(len(V) // 6, len(V) * 3 // 4); c = V[j]
        r = rs.choice([0.0065, 0.0095]); b.add(f"star{i}", hull([c + np.array(q) * r for q in ((0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4), (0.9, 0, 0), (-0.9, 0, 0))], merge=0), "#FFF6FF", "head", fuse=False, glow="#FFF6FF")


def add_tail(b):
    e = unit(0.5, 0.866, 0); o = M(818, 350)
    T = lambda X, Y, x=0.0: np.array([o[0], o[1], M(X, Y)[2]]) + e * ((X - 818) * Q * 0.84) + np.array([0.866, -0.5, 0]) * x * Q; f = (0.75, -0.6, 0.25); px = lambda *w: [x * Q for x in w]
    b.add("stalk", outward(tube([T(806, 356), T(838, 360), (T(860, 396)), T(868, 440), T(864, 490), T(872, 530)], px(13, 10.5, 9, 8.5, 9.5, 12), seg=12, per=5)), COAT, "tail", fuse=False)
    for i, (P, h, c) in enumerate(((((808, 352, 2), (822, 318, 3), (838, 300, 3), (836, 272, 3)), (11, 14, 9, 0.6), ROSY), (((808, 356, -6), (848, 324, -8), (880, 316, -9), (900, 288, -9)), (12, 18, 11, 0.6), COOL), (((810, 356, 7), (856, 338, 11), (892, 352, 12), (916, 334, 12)), (12, 17, 10, 0.6), WIDE),
                                   (((812, 358, 12), (850, 358, 16), (880, 380, 17), (904, 374, 17)), (10, 13, 8, 0.6), ROSY), (((806, 350, -10), (802, 322, -13), (808, 296, -14)), (10, 10, 0.6), COOL), (((812, 358, -12), (850, 350, -17), (886, 372, -19), (902, 360, -19)), (10, 13, 8, 0.6), ROSY))):
        hair(b, f"tuft{i}", [T(*p) for p in P], px(*h), "tail", c, f, thick=0.6, n=20, m=18, seed=i * 1.3)
    hair(b, "tassel0", [T(867, 505), T(878, 540), T(915, 556), T(960, 536), T(1003, 536), T(1022, 566), T(1003, 596), T(978, 588)], px(10, 20, 29, 27, 24, 16, 8, 0.6), "tail", WIDE, f, thick=0.5, n=44, m=26, strands=4, seed=2.0)
    for i, (P, h, c) in enumerate(((((872, 525, 5), (912, 536, 8), (948, 506, 8), (978, 482, 8), (1002, 488, 8)), (10, 15, 13, 7, 0.6), ROSY), (((880, 545, -6), (925, 566, -8), (962, 556, -8), (990, 570, -8), (988, 596, -8)), (10, 15, 13, 7, 0.6), DEEP), (((945, 525, 6), (988, 502, 8), (1024, 512, 8), (1038, 540, 8)), (9, 13, 9, 0.6), ROSY))):
        hair(b, f"tassel{i + 1}", [T(*p) for p in P], px(*h), "tail", c, f, thick=0.5, n=24, m=18, seed=i * 2.3 + 1)


def neck_share(P):
    """How far a place follows the head: not at the withers, wholly at the poll."""
    a, c = np.array([0, -0.18, 0.62]), np.array([0, -0.262, 0.93]); return smoothstep(0.15, 0.85, (P - a) @ (c - a) / ((c - a) @ (c - a)))


def glimmane(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0078)
    add_head(b, tree); add_mane(b, tree); add_tail(b)
    for y, bone, t in ((M(617, 0)[1], "leg{s}", "fore"), (M(834, 0)[1], "hind{s}", "hind")):
        ho.hoof(b, t + "hoof", (0.0765, y), 0.0385, 0.062, HOOF, bone, ahead=0.4)
    def weigh(P, W, bi):
        h = W[:, bi["head"]] * (1 - neck_share(P)); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh; parts = list(k.parts)
    ob = b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.045)
    def falls(P):
        h = neck_share(P); return {"head": h, "body": 1 - h}
    reweigh(b, ob, parts, ("fall", "sweep", "cloak", "nape", "star"), falls)
    almond = [(-1.0, -0.42), (-0.5, 0.3), (0.05, 0.68), (0.55, 0.66), (1.12, 0.62), (0.75, -0.15), (0.2, -0.7), (-0.45, -0.75)]
    iris = lambda u, v: ramp(np.hypot((u - 0.02) / 0.55, (v + 0.02) / 0.75), [(0, "#FBF6FF"), (0.45, "#CDB8F6"), (0.85, "#9A7BE0"), (1, "#7E5FCB")])
    ex.eyes_of(b, tree, HS(541, 211, 22), (0.86, -0.5, 0.1), (0.0455, 0.036), almond, [(None, "#EFEAFB", None), (so.oval(0.5, 0.66, (0.02, -0.02), n=18), iris, None), (so.oval(0.15, 0.2, (0.16, 0.24), n=12), "#FFFFFF", None)],
               INK, brow=(0.12, 0.42), line=0.3, rim=1.22, lashes=([(-1.0, -0.3), (-0.5, 0.42), (0.05, 0.84), (0.6, 0.84), (1.35, 0.95)], 0.0115))
    k.export(out)


if __name__ == "__main__":
    glimmane(*args())
