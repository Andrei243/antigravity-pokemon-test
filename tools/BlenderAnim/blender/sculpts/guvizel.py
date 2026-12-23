# Guvizel (Carpathia No. 10162, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/guvizel.py -- <the export's Guvizel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10162-Guvizel.jpg) and its brief (CP-dex-3b, "162"): a goby of the
# shore that is nearly all head: two great eyes that stand out of its brow under heavy lids, cheeks blown up like balls, a
# thick pair of lips pushed out; behind them the body falls away in one slope to a narrow root and a fan of a tail; a spined
# sail on its back and a second, softer fin behind it, round clear side fins, the small foot of its pelvic fins under it;
# sand above and stone grey below, with dark brown, sea-green and pale spots of every size.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it). somnel.py takes ball and knob.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta")
Swim, soft, disc, UPZ = s.Swim, s.soft, s.disc, s.UPZ
ramp, mix, tint, tress, build, surface_of, lay_eyes = s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

C = dict(sand="#C3A673", brow="#AE8E58", back="#8C704A", grey="#B4AE96", low="#8D8474", lip="#C79F62", liplow="#B58A50", lid="#A98A58", brown="#4A3E30", brown2="#7E694B", teal="#4F8580", pale="#D8D2BC", ink="#1C1A17", crease="#6A5638")
FIN = ("#6F674F", "#A79E80", "#C6BFA4", "#4E4636")
CLEAR = ("#A08C64", "#BDB69C", "#D3CDB6", "#6B6350")
W = Swim(470, 480, 1600, -23, off=(0.0, 0.0, 0.2))
H = W.turned(400, 480, 0.03, -8)                                                             # the head looks round toward whoever meets it


def ball(k, W, name, f, side, up, r, colour, bone, turn=(0, 0, 0), both=False, **kw):
    """A round part in the body's own measure (side, along, up from W.o), and its twin on the other side."""
    for sd in (1, -1) if both else (1,):
        V, F = ell((0, 0, 0), r, turn); V = V * (sd, 1, 1) + np.array((side * sd, f, up)); k.add(f"{name}{sd}" if both else name, outward((W.put(V), F)), colour, bone, **kw)


def spots(W, k, tree, name, rows, colour, share, lift=0.0024, sides=(1, -1), seed=3, wob=0.16):
    """Spots of the picture (x, y, half as wide, half as high, turned by degrees), each a little out of round."""
    rs = np.random.RandomState(seed)
    for i, (x, y, a, b, t) in enumerate(rows):
        th = np.linspace(0, 2 * math.pi, 7, endpoint=False) + rs.uniform(0, 1); r = 1 + rs.uniform(-wob, wob, 7); c, z = math.cos(math.radians(t)), math.sin(math.radians(t))
        W.patch(k, tree, f"{name}{i}", [(x + a * p * math.cos(q) * c - b * p * math.sin(q) * z, y + a * p * math.cos(q) * z + b * p * math.sin(q) * c) for p, q in zip(r, th)], colour, "body", share=share, rings=2, n=18, lift=lift, sides=sides, sink=0.002)


def wide(u, v):
    """A great pale eye: a grey-green iris turned forward, its pupil, one large glint."""
    c = np.tile(srgb("#DDE8D8"), (len(u), 1)); q = np.hypot((u + 0.06) / 0.62, (v + 0.02) / 0.64); c[(v > 0.62)] = srgb("#AFBDAC"); c[q < 1] = srgb("#3A443C"); c[q < 0.86] = srgb("#7F8C78"); c[(q < 0.86) & (v < -0.16)] = srgb("#A8B098")
    c[np.hypot((u + 0.06) / 0.34, (v - 0.02) / 0.37) < 1] = srgb("#10201F"); c[np.hypot((u + 0.36) / 0.24, (v - 0.36) / 0.25) < 1] = srgb("#FFFFFF")
    return c


def goby(src, out):
    c = C; k = Kit(src, coat="scales"); hold = W.hold([(300, "head"), (440, "body"), (660, "body"), (840, "tail")])
    def fan(P): q = hold(P); g = 0.45 * smoothstep(-0.27, -0.33, W.back(P)[:, 1]); return {"tailFin": g, "tail": q["tail"] * (0.72 - g), "body": 1 - g - q["tail"] * (0.72 - g)}      # its tail swings with a smaller sweep than the bones', which would take it out of the cell
    # ---- the body: a deep slope from the brow to the root of its tail
    k.add("trunk", W.form([(330, 300, 330, 664, 150), (400, 268, 400, 716, 188), (470, 272, 470, 742, 190), (540, 306, 530, 744, 168), (610, 362, 600, 734, 134), (680, 432, 670, 712, 98), (742, 500, 734, 686, 66), (790, 536, 790, 664, 42), (822, 540, 822, 656, 26)], sq=2.05), c["sand"], "body")
    B = lambda *a, **q: ball(k, H, *a, **q)
    B("skull", 0.045, 0.0, 0.012, (0.128, 0.115, 0.118), c["sand"], "head"); B("jaw", 0.051, 0.0, -0.042, (0.112, 0.102, 0.078), c["sand"], "head")
    B("muzzle", 0.113, 0.0, -0.008, (0.07, 0.05, 0.056), c["sand"], "head")
    B("cheek", 0.065, 0.093, -0.026, (0.07, 0.074, 0.069), c["sand"], "head", both=True)
    B("orb", 0.073, 0.081, 0.079, (0.044, 0.045, 0.046), c["sand"], "head", both=True)
    # ---- its colours: stone grey below, and the shade under it
    hi = lambda P: W.back(P)[:, 2]
    def low(P, z, a=0.012):
        q = W.back(P); return smoothstep(a, -a, q[:, 2] - z - 0.012 * np.sin(q[:, 1] * 55 + 1) - 0.007 * np.sin(q[:, 1] * 120 + np.abs(q[:, 0]) * 60))
    line = lambda P: np.interp(W.back(P)[:, 1], [-0.24, -0.1, 0.0, 0.1, 0.2], [-0.04, -0.058, -0.058, -0.018, -0.03])
    k.paint(lambda P: low(P, line(P), 0.005), c["grey"]); k.paint(lambda P: 0.8 * smoothstep(0.012, -0.012, hi(P) - np.interp(W.back(P)[:, 1], [-0.24, 0, 0.12, 0.2], [-0.085, -0.115, -0.108, -0.095])), c["low"])
    k.paint(lambda P: 0.6 * smoothstep(0.08, 0.125, hi(P)) * smoothstep(0.08, 0.0, W.back(P)[:, 1]), c["brow"]); saddle = W.region([(330, 210), (470, 240), (620, 340), (760, 470), (830, 550), (800, 584), (740, 556), (640, 500), (540, 420), (450, 350), (350, 316), (270, 300)], 26); k.paint(lambda P: 0.85 * saddle(P), c["back"])
    tree = surface_of(k, 0.0048, 4)
    # ---- the lips: two cushions, the upper with its bow
    L = lambda P: H.put(np.array(P) - (0, 0.067, 0))
    up = [(0.071, 0.186, -0.012), (0.05, 0.212, 0.004), (0.024, 0.232, 0.017), (0.0, 0.237, 0.013), (-0.024, 0.232, 0.017), (-0.05, 0.212, 0.004), (-0.071, 0.186, -0.012)]
    lo = [(0.066, 0.188, -0.02), (0.046, 0.213, -0.033), (0.022, 0.23, -0.04), (0.0, 0.234, -0.042), (-0.022, 0.23, -0.04), (-0.046, 0.213, -0.033), (-0.066, 0.188, -0.02)]
    for nm, q, r, a, b in (("lipup", up, [0.004, 0.017, 0.0215, 0.02, 0.0215, 0.017, 0.004], c["lip"], c["liplow"]), ("liplow", lo, [0.004, 0.017, 0.0225, 0.0235, 0.0225, 0.017, 0.004], c["lip"], c["liplow"])):
        V, F = tube(L(q), r, seg=16, per=6); z = H.back(V)[:, 2] - np.interp(H.back(V)[:, 0], [p[0] for p in q[::-1]], [p[2] for p in q[::-1]])
        tint(k, nm, outward((V, F)), mix(np.tile(srgb(a), (len(V), 1)), b, smoothstep(0.004, -0.014, z)), "head", surface="skin")
    V, F = tube(L([(0.075, 0.18, -0.016), (0.05, 0.216, -0.013), (0.025, 0.236, -0.0105), (0.0, 0.243, -0.016), (-0.025, 0.236, -0.0105), (-0.05, 0.216, -0.013), (-0.075, 0.18, -0.016)]), [0.002, 0.0058, 0.0062, 0.0066, 0.0062, 0.0058, 0.002], seg=8, per=6); k.add("lipline", outward((V, F)), "#4A3420", "head", fuse=False, surface="skin")
    # ---- creases, nostrils, spots
    W.line(k, tree, "gill", [(520, 392), (549, 436), (556, 492), (544, 552), (514, 596)], [0.6, 5.5, 6.5, 6, 0.6], c["crease"], "head", share=hold)
    W.line(k, tree, "cheekline", [(330, 560), (372, 598), (424, 612), (470, 600), (502, 566)], [0.6, 5, 6, 5, 0.6], c["crease"], "head")
    for i, (x, y) in enumerate(((274, 386), (224, 380))): W.line(k, tree, f"nostril{i}", [(x - 8, y + 6), (x - 2, y - 2), (x + 8, y - 4)], [2, 5, 2], c["ink"], "head", sides=(1,))
    dark = [(603, 462, 31, 44, -20), (572, 346, 40, 21, 32), (516, 366, 22, 17, 20), (640, 402, 15, 26, -28), (692, 482, 34, 22, 42), (430, 444, 26, 18, 8), (735, 576, 19, 16, 0), (668, 618, 17, 12, -20), (700, 566, 14, 17, 0), (775, 598, 14, 19, 10), (812, 588, 9, 15, 0), (482, 452, 14, 17, -20), (740, 636, 13, 10, 0), (533, 422, 12, 10, 0), (590, 520, 13, 16, 20)]
    spots(W, k, tree, "brown", dark, c["brown"], hold); spots(W, k, tree, "tan", [(430, 494, 21, 12, 0), (448, 540, 14, 12, 0), (380, 450, 18, 11, -20), (704, 640, 13, 10, 0), (640, 700, 16, 8, -10)], c["brown2"], hold, seed=8)
    spots(W, k, tree, "sea", [(515, 430, 17, 13, 10), (546, 396, 17, 12, 25), (612, 404, 12, 15, -20), (652, 440, 12, 14, 0), (486, 500, 9, 12, 0), (720, 540, 14, 9, 20), (540, 470, 12, 14, -10), (482, 660, 12, 8, 0), (654, 684, 11, 8, 0), (376, 532, 7, 9, 0), (760, 540, 10, 8, 0), (590, 610, 10, 8, 0)], c["teal"], hold, seed=5)
    spots(W, k, tree, "pale", [(300, 346, 15, 9, -20), (450, 424, 12, 9, 0), (560, 420, 9, 12, 0), (690, 654, 12, 8, 0), (400, 476, 8, 7, 0), (716, 520, 9, 7, 0)], c["pale"], hold, seed=6)
    spots(W, k, tree, "brow", [(258, 340, 15, 12, -30), (300, 330, 14, 11, -20), (312, 382, 15, 12, 0)], c["brown"], hold, seed=9, sides=(1,))
    spots(W, k, tree, "nape", [(440, 340, 28, 20, 15), (404, 306, 17, 11, 0), (366, 372, 22, 17, -20)], c["brown"], hold, seed=12, sides=(-1,)); spots(W, k, tree, "napesea", [(478, 392, 14, 11, 0), (412, 372, 12, 9, 0)], c["teal"], hold, seed=13, sides=(-1,))
    W.patch(k, tree, "farspot", [(136, 432), (152, 424), (160, 440), (146, 458), (134, 450)], c["brown"], "head", rings=2, n=18, lift=0.0024, sides=(1,), sink=0.002)
    for i, (x, y, q) in enumerate(((158, 482, "teal"), (150, 524, "brown2"), (178, 560, "teal"))): W.patch(k, tree, f"farsp{i}", [(x + 10 * math.cos(t), y + 9 * math.sin(t)) for t in range(6)], c[q], "head", rings=2, n=18, lift=0.0024, sides=(1,), sink=0.002)
    # ---- fins
    fin = lambda *a, **q: W.fin(k, *a, **{**dict(valley=None, thick=0.014, nq=9), **q})
    r = lambda x0, y0, x1, y1, b=0.0: [(x0, y0, 0), ((x0 + x1) / 2 + b, (y0 + y1) / 2 - abs(b), 0), (x1, y1, 0)]
    fin("sail", [r(470, 300, 524, 196, -8), r(506, 306, 602, 184, -10), r(546, 330, 668, 226, -10), r(584, 362, 706, 284, -10), r(622, 402, 722, 342, -8), r(654, 440, 712, 396, -5), r(672, 458, 694, 430, -2)], FIN, "dorsal", cut=(0.16, 0.13, 0.13, 0.14, 0.16, 0.12))
    fin("second", [r(664, 452, 710, 406, -4), r(690, 482, 756, 432, -6), r(716, 506, 776, 480, -4), r(744, 526, 768, 520, 0)], FIN, "tail", cut=0.06)
    fin("tailfan", [r(800, 556, 890, 484, -4), r(806, 572, 918, 512, -4), r(808, 588, 930, 566, 0), r(808, 604, 924, 632, 0), r(806, 620, 890, 692, 4), r(800, 638, 846, 676, 3)], FIN, "tailFin", cut=0.04, thick=0.016, share=fan)
    fin("side", [[(552, 540, 0.105), (560, 520, 0.13), (578, 509, 0.145)], [(556, 552, 0.105), (610, 510, 0.145), (656, 502, 0.168)], [(558, 566, 0.105), (626, 548, 0.152), (688, 554, 0.18)], [(556, 580, 0.105), (616, 604, 0.152), (672, 638, 0.18)], [(550, 594, 0.105), (588, 644, 0.145), (614, 694, 0.17)], [(542, 606, 0.103), (546, 648, 0.135), (560, 684, 0.152)], [(534, 612, 0.1), (526, 628, 0.12), (520, 634, 0.13)]], CLEAR, "finR", pair="finL", cut=0.03, thick=0.015)
    fin("foot", [[(470, 722, 0.03), (470, 758, 0.045), (456, 788, 0.06)], [(486, 726, 0.032), (502, 768, 0.055), (500, 806, 0.075)], [(500, 726, 0.032), (532, 764, 0.055), (548, 800, 0.075)], [(512, 722, 0.03), (546, 750, 0.05), (576, 780, 0.066)]], FIN, "body", pair="body", cut=0.03, thick=0.02)
    fin("under", [r(618, 712, 604, 734), r(640, 708, 650, 752), r(670, 698, 714, 748, 0), r(700, 688, 754, 714, 0), r(722, 680, 748, 686, 0)], FIN, "tail", cut=0.04)
    k.weigh = W.weigh(["head", "body"], hold)
    build(k, voxel=0.0048, smooth=4, band=0.008, wband=0.02)
    E = [(q, w) for q, w in ((H.put(np.array((0.081 * sd, 0.073, 0.079)) + 0.045 * np.array(n)), H.way(n, 1)) for sd in (1, -1) for n in [np.array(unit(0.5 * sd, 0.85, 0.02))])]
    E = [(s.steady(k, q, w, reach=0.0022), w) for q, w in E]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0355, 0.0335), disc(), wide, c["lid"], c["ink"], rimwide=1.13, shut=1.02, line=0.13, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    goby(*args())
