# Stelar, the carollers' great star (Carpathia No. 10227), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stelar.py -- <the export's Stelar.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10227-Stelar.jpg) and its brief (CP-dex-4b-towns-more.md, "227.
# Stelar: a carollers' star"), Fairy and Fire: Steluta grown into the star a whole village walks behind. Every point of
# its two tiers is edged in gold and capped with gold at the tip, and a third star, small and crimson and gold-edged too,
# stands out round the window. The candle has become a little sun, deep gold going to ember orange at the frame, cut like
# a gem; its face laughs, eyes shut in two arcs and its mouth wide open in song. From a gold bead at every tip stream
# ribbons of crimson, silver and gold, some ending in tassels; its stick is wound from the neck down with a crimson and a
# gold band, tied half way, and two small charms hang from it.
# The flames and sparks in the air are a drawn effect and are left out.
#
# It stands on Steluta's frame (sibling("steluta"): point, star, Window, boss, stick, binding, ribbon, tassel).
#
# Skeleton: body (0, 0, 1.05), ribbons (0, 0, 0.826), streamerL and streamerR (-+0.504, 0, 1.05). It hovers at 0.173.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, hull, ell, smoothstep, unit, outward, sibling, args

st = sibling("steluta")
cl, fr, u_, m, mix, flat, Place, TONES, C = st.cl, st.fr, st.u_, st.m, st.mix, st.flat, st.Place, st.TONES, st.C

GOLD = ("#D9A63C", "#F7DC8A", "#9A6A24")
AMBER = ("#F0A83E", "#FFD982", "#B8641E")
SUN = ("#FFEE9C", "#FFD25E", "#FA9C3C", "#DC6420")
CUTS, INK, MOUTH, TONGUE = "#F7A844", "#4A1E12", "#6E1D1E", "#F0806E"
AT = Place(530, 908, 0.00179, 0.187)
RED, SILVER = TONES["red"], TONES["silver"]
FRONT = tuple((t, n) for t, n in st.FRONT)
REAR = tuple((t, "silver") for t, _ in st.REAR)
INNER = ((536, 204), (656, 262), (742, 392), (656, 516), (450, 542), (358, 394), (418, 274))

# The streamers: whose they are, their tone, their way (px, py, t) from the tip, and the tassel at their end (long, tone, lean)
FLY = (("L", SILVER, ((391, 162, -34), (352, 190, -20), (308, 162, -10), (262, 186, -24)), None), ("L", RED, ((390, 168, -30), (374, 210, -10), (330, 212, 4), (300, 246, -6)), None),
       ("R", RED, ((626, 156, -34), (668, 176, -20), (712, 144, -12), (758, 164, -26)), None), ("R", SILVER, ((628, 162, -30), (658, 200, -10), (698, 184, 0), (728, 214, -10)), None),
       ("L", RED, ((288, 270, -34), (246, 300, -14), (204, 264, -6), (166, 268, -20)), (34, RED, -0.9)), ("L", SILVER, ((290, 274, -30), (272, 326, -4), (222, 312, 8), (192, 334, 0)), (36, SILVER, -0.3)),
       ("R", GOLD, ((729, 266, -34), (772, 296, -14), (806, 258, -4), (842, 250, -16)), (34, GOLD, 0.9)),
       ("L", RED, ((260, 394, -6), (252, 464, 20), (176, 506, 30), (148, 596, 10)), None), ("L", GOLD, ((264, 398, -2), (212, 516, 40), (284, 566, 46), (356, 602, 30)), None),
       ("R", RED, ((762, 372, -6), (846, 464, 24), (812, 552, 34), (768, 632, 14)), None), ("R", SILVER, ((758, 378, -2), (766, 470, 40), (812, 560, 46), (742, 626, 40)), None),
       ("L", SILVER, ((310, 510, -34), (292, 574, -8), (212, 616, 4), (190, 676, -6)), (44, GOLD, 0.0)), ("R", GOLD, ((731, 481, -34), (752, 540, -14), (830, 542, -2), (896, 566, -14)), None),
       ("R", RED, ((684, 560, -6), (690, 640, 18), (752, 706, 26), (828, 694, 12)), (40, GOLD, 0.95)), ("R", SILVER, ((688, 562, -2), (706, 632, 30), (670, 690, 36), (662, 752, 26)), (46, SILVER, 0.1)))


def trail(at, side, tip, long=230.0, most=0.7):
    """A streamer's own bone takes hold of it along its way from the tip."""
    p = at(*tip)
    def f(P):
        w = smoothstep(0, long, np.linalg.norm(P - p, axis=1) / at.U) * most; return {f"streamer{side}": w, "body": 1 - w}
    return f


def bead(k, at, name, p, r, tone, share=None, bone="body"):
    c = at(*p); V, F = outward(ell(c, np.full(3, r * at.U), sub=2)); q = ((V - c) / (r * at.U)) @ unit(*(u_.UP * 0.8 - u_.RIGHT * 0.45 + u_.TOWARD * 0.4)); m.tint(k, name, (V, F), np.array([st.light(tone, x) for x in q]), bone, share=share, surface="metal")


def wound(k, at, name, L, R, y0, y1, turns, half, tone, phase, bone="body"):
    """A band wound round the stick from the height y0 down to y1."""
    s = np.linspace(0, 1, int(turns * 18)); a = phase + s * turns * 2 * math.pi; y = y0 + (y1 - y0) * s; b = np.array([-1, -0.4, 0.4, 1.0]); Y = y[:, None] + half * b[None]; ly = [p[1] for p in L]; x, t, r = (np.interp(Y, ly, v) for v in ([p[0] for p in L], [p[2] for p in L], R)); r = r + np.array([0.6, 4.6, 4.6, 0.6])[None]
    P = at(x + np.cos(a)[:, None] * r, Y, t + np.sin(a)[:, None] * r); K = np.array([[st.light(tone, 0.45 - 0.75 * abs(q) ** 3 - 0.45 * math.cos(v)) for q in b] for v in a]); F, V = [], P.reshape(-1, 3); ix = np.arange(len(V)).reshape(len(s), 4)
    for i in range(len(s) - 1):
        for j in range(3):
            f = [int(ix[i, j]), int(ix[i + 1, j]), int(ix[i + 1, j + 1]), int(ix[i, j + 1])]; c = V[f].mean(0); yy = (Y[i, j] + Y[i + 1, j + 1]) / 2; o = c - at(np.interp(yy, ly, [p[0] for p in L]), yy, np.interp(yy, ly, [p[2] for p in L])); F.append(f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ o > 0 else f[::-1])
    m.tint(k, name, (V, F), K.reshape(-1, 3), bone, surface="cloth")


def stelar(src, out):
    k = Kit(src, coat="cloth"); at = AT; st.star(k, at, front=FRONT, rear=REAR, edge=12, gold=(GOLD, 0.72), half=(78, 68))
    for i, tip in enumerate(INNER):
        st.point(k, at, f"inner{i}", C, tip, 58, 96, RED, 26, 10, t=32, tipt=22, edge=11, gold=(GOLD, 0.72))
    w = st.Window(k, at, C, 108, 87, 80, 18, AMBER, SUN, turn=-6, wide=9)
    for i in range(10):                                                                             # the gem's cuts
        a, b = (st.polygon(C, r, 10, -6) for r in (62, 86)); w.band(f"cut{i}", [a[i], a[(i + 1) % 10]], 2.6, CUTS, raw=True, across=2); k.parts[-1]["glow"] = CUTS; w.band(f"ray{i}", [a[i], b[i]], 2.6, CUTS, raw=True, across=2); k.parts[-1]["glow"] = CUTS
    st.boss(k, at, C, 100, -48, 46, (GOLD,), n=14, turn=-6)
    L, R = ((543, 480, -14), (533, 560, -8), (527, 680, -4), (533, 780, -6), (522, 893, -2)), (21, 21, 20.5, 22, 23)
    st.stick(k, at, L, R, (((536, 772, 0), (552, 752, 8), (560, 730, 12)), (15, 13, 11.5)))
    st.binding(k, at, 535, 520, 25, (GOLD, SILVER, RED)); wound(k, at, "windA", L, R, 566, 812, 3.1, 10, RED, 0.4); wound(k, at, "windB", L, R, 566, 812, 3.1, 7.5, GOLD, 0.4 + math.pi); st.binding(k, at, 528, 704, 26, (RED,), lean=3)
    hang = lambda P: (lambda q: {"ribbons": q, "body": 1 - q})(smoothstep(548, 640, at.back(P)[1]) * 0.9)
    for i, (P, tone) in enumerate((([(520, 552, 14), (500, 590, 28), (476, 632, 26), (452, 680, 16)], SILVER), ([(526, 556, 20), (506, 606, 38), (482, 652, 36), (490, 708, 26)], RED), ([(546, 552, 18), (568, 596, 34), (590, 640, 36), (580, 712, 26)], SILVER), ([(550, 548, 10), (576, 578, 24), (596, 612, 22), (608, 656, 10)], RED))):
        st.ribbon(k, at, f"tail{i}", P, (9, 13, 13), tone, "ribbons", share=hang, twist=25)
    st.tassel(k, at, "tasselL", (407, 622, -4), 74, (SILVER, RED, SILVER), GOLD, "body", lean=-0.16, r=14); st.tassel(k, at, "tasselR", (614, 614, -30), 70, (RED, SILVER, RED), GOLD, "body", lean=0.2, r=14)
    for i, (side, tone, P, end) in enumerate(FLY):
        sh = trail(at, side, P[0]); st.ribbon(k, at, f"fly{i}", P, (9, 11.5, 11.5), tone, f"streamer{side}", share=sh, thick=10, twist=32, tail=0 if end else 18)
        if end:
            d = np.array(P[-1], float) - P[-2]; d /= np.linalg.norm(d); st.tassel(k, at, f"end{i}", tuple(np.array(P[-1]) + d * 5), end[0], (end[1],) * 3, GOLD, f"streamer{side}", share=sh, lean=end[2], r=11, spread=0.9)
    for i, (tip, _) in enumerate(FRONT + REAR):
        bead(k, at, f"bead{i}", (*tip, -6 if i < len(FRONT) else -34), 9.5, GOLD)
    low = lambda P: (lambda q: {"ribbons": q, "body": 1 - q})(smoothstep(706, 800, at.back(P)[1]) * 0.55)                          # the tie half way and the two charms
    st.ribbon(k, at, "strand", [(516, 712, 22), (488, 744, 34), (462, 778, 30), (456, 812, 20)], (8, 10, 9), RED, "ribbons", share=low, tail=0); V, F = hull([at(456, 806, 20), at(456, 848, 20), at(438, 827, 20), at(474, 827, 20), at(456, 827, 33), at(456, 827, 7)]); m.tint(k, "charm", (V, F), np.array([st.light(SILVER, x) for x in np.linspace(0.9, -0.5, len(V))]), "ribbons", share=low, surface="metal"); st.tassel(k, at, "charmT", (456, 852, 20), 32, (GOLD,) * 3, GOLD, "ribbons", share=low, r=8, spread=0.7)
    st.ribbon(k, at, "cord", [(544, 600, 24), (562, 650, 34), (568, 700, 32), (576, 744, 26)], (7, 8, 7), GOLD, "ribbons", share=low, tail=0); st.tassel(k, at, "cordT", (577, 752, 26), 42, (RED,) * 3, SILVER, "ribbons", share=low, r=11, spread=0.7)
    q = lambda P, z=1.0: [(558 + (x - 558) * z, 420 + (y - 420) * z) for x, y in P]; o = [(526, 410), (540, 409), (560, 406), (580, 401), (592, 398), (590, 420), (578, 441), (560, 449), (543, 441), (531, 426)]
    w.patch("mouth", q(o, 1.0), INK, centre=(560, 422), rings=2, lift=w.lift + 0.0005); w.patch("maw", q(o, 0.88), lambda Q: mix(flat(MOUTH, len(Q)), TONGUE, smoothstep(1.06, 0.92, np.hypot((Q[:, 0] - 563) / 21, (Q[:, 1] - 440) / 15))), centre=(560, 422), rings=9, n=44, lift=w.lift + 0.001)
    u_.build(k, None)
    st.fl.eyes(w, ((515, 385), (597, 378)), (25, 21), None, INK, w=6.4, arcs=(25, 21), lift=0.0014)                      # shut in laughter, whatever comes
    k.export(out)


if __name__ == "__main__":
    stelar(*args())
