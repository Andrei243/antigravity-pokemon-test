# Tunetor, the thundercloud (Carpathia No. 10111), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tunetor.py -- <the export's Tunetor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10111-Tunetor.jpg) and its brief (CP-dex-2b, "111. Tunetor: the
# thundercloud"), the little storm cloud Norel grown great: a towering cloud of slate and indigo billows with a scowl of its
# own on the front of it, its eyes slits of white fire from which the lightning runs up over its brow, its teeth bared. Its
# lower half has torn open and the storm shows in the hole, gold, forked with bolts, between a scalloped lip of dark cloud
# above and the billows below, that go away in a curled wisp. From two arched shoulders of cloud hang its wings, which are
# falling rain: long feathers of it, dark where they leave the cloud and pale at their ragged points. Static stands up off
# its crown in black spines. The drops and sparks loose in the air are left out.
#
# Laid out on the plane of the game's front camera from the picture (ursivia's Place): its wings are broad to both cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, outward, polygon, eye_look, axes, sibling, args

c_ = sibling("clopotel")
v_, u_, m, mix, flat, stamp, ramp = c_.v_, c_.u_, c_.m, c_.mix, c_.flat, c_.stamp, c_.m.ramp
TOWARD, RIGHT, UP = c_.TOWARD, c_.RIGHT, c_.UP

SLATE, SLATELT, SLATEHI, INDIGO, DEEP, INK = "#4E5A70", "#66758C", "#8492A6", "#39425E", "#272D45", "#171B2C"
RAINDK, RAIN, RAINLT, RAINTIP = "#26344A", "#3F566F", "#64829C", "#93B4C8"
AMBER, GOLD, PALE, WHITE = "#EE9A1E", "#FFC933", "#FFEE96", "#FFFDEB"
AT = u_.Place(488, 950, 0.00088, 0.095); U = AT.U
VOXEL, SMOOTH = 0.0066, 2

# ---- the cloud: billows (px, py, depth, radius, how much of the deep tone it has) --------------------------------------------------
HEAD = [(440, 400, 40, 128, 0), (440, 470, 52, 108, 0), (356, 372, 78, 66, 0), (420, 338, 98, 60, 0), (492, 346, 94, 58, 0), (556, 376, 70, 62, 0), (318, 438, 62, 60, 0), (586, 446, 40, 66, 0),
        (328, 506, 72, 50, 0), (384, 536, 92, 48, 0), (446, 546, 98, 47, 0), (508, 536, 88, 48, 0), (562, 510, 66, 48, 0),
        (440, 436, 96, 92, 0), (378, 436, 112, 66, 0), (496, 432, 112, 68, 0),
        (506, 246, 0, 84, 0), (424, 270, 10, 54, 0), (372, 284, -14, 46, 0), (584, 272, -16, 58, 0), (636, 300, -20, 62, 0), (668, 250, -30, 42, 0), (698, 208, -34, 30, 0), (350, 240, -30, 28, 0),
        (470, 300, -80, 92, 1), (560, 350, -92, 96, 1), (400, 350, -84, 88, 1), (640, 370, -50, 62, 1), (500, 226, -62, 66, 0),
        (420, 276, -122, 62, 0), (520, 296, -138, 88, 0), (612, 300, -118, 50, 0), (652, 344, -90, 42, 0), (372, 350, -122, 48, 0), (440, 376, -138, 78, 0), (562, 402, -148, 84, 0), (642, 408, -112, 44, 0), (394, 452, -132, 46, 0), (480, 466, -160, 62, 0)]
BODY = [(500, 540, -30, 150, 1), (470, 560, -86, 104, 1), (570, 560, -80, 96, 1), (520, 660, -96, 98, 1), (440, 650, -80, 78, 1), (596, 660, -76, 78, 1), (520, 750, -60, 60, 1),
        (312, 556, 40, 44, 1), (354, 590, 80, 46, 1), (412, 606, 104, 46, 1), (474, 616, 114, 47, 1), (538, 616, 110, 47, 1), (600, 602, 90, 46, 1), (654, 572, 56, 48, 1), (690, 530, 14, 46, 1),
        (336, 646, 34, 40, 1), (350, 704, 44, 40, 1), (390, 756, 52, 40, 1), (446, 794, 58, 42, 1), (510, 806, 58, 42, 1), (572, 796, 52, 42, 1), (630, 762, 44, 44, 1), (674, 704, 32, 44, 1), (692, 640, 22, 44, 1),
        (412, 540, -128, 56, 1), (520, 566, -136, 92, 1), (622, 530, -128, 54, 1), (630, 616, -118, 58, 1), (440, 640, -128, 66, 1), (560, 674, -140, 74, 1), (486, 730, -122, 54, 1), (596, 752, -96, 46, 1), (424, 730, -92, 40, 1)]
TAIL = [(572, 822, 26, 36, 1), (612, 838, 20, 29, 1), (646, 846, 14, 22, 1)]
WINGR = [(640, 420, -24, 62, 0), (682, 372, -26, 52, 0), (728, 338, -30, 52, 0), (786, 318, -36, 60, 0), (836, 338, -42, 50, 0), (868, 384, -46, 43, 0), (880, 434, -48, 38, 0), (884, 482, -50, 29, 0), (740, 384, -40, 52, 1), (800, 378, -48, 54, 1)]
WINGL = [(302, 392, -24, 52, 0), (270, 352, -28, 48, 0), (226, 326, -34, 52, 0), (180, 340, -40, 48, 0), (150, 386, -44, 43, 0), (138, 436, -46, 38, 0), (134, 482, -48, 29, 0), (254, 392, -40, 46, 1), (206, 386, -46, 50, 1)]
ALL = [(L, b) for L, b in ((HEAD, "head"), (BODY, "body"), (TAIL, "tail"), (WINGR, "wingR"), (WINGL, "wingL"))]
BALLS = np.array([[*AT(x, y, t), r * U, d] for L, _ in ALL for x, y, t, r, d in L])
FACEBALL = 13                                                                                       # the smooth one the face is on


def cloud_tone(P):
    """Each billow lit from above on its own crown, dark below it, and a dark line where two meet."""
    D = np.linalg.norm(P[:, None] - BALLS[None, :, :3], axis=2) - BALLS[None, :, 3]; o = np.argsort(D, 1)[:, :2]; i = o[:, 0]; d1, d2 = np.take_along_axis(D, o, 1).T
    n = (P - BALLS[i, :3]) / np.maximum(BALLS[i, 3:4], 1e-6); px, py, t = AT.back(P); front = n @ TOWARD
    lit = n @ unit(*(UP * 0.86 - RIGHT * 0.42)); deep = BALLS[i, 4]; low = smoothstep(430, 640, py)
    C = mix(mix(flat(SLATE, len(P)), INDIGO, deep), INDIGO, low * 0.8); C = mix(C, mix(mix(flat(SLATELT, len(P)), SLATE, deep), INDIGO, low * 0.55), smoothstep(0.3, 0.42, lit)); C = mix(C, SLATEHI, smoothstep(0.86, 0.91, lit) * (1 - deep) * smoothstep(420, 380, py))
    C = mix(C, mix(flat(INDIGO, len(P)), DEEP, np.maximum(deep, low)), smoothstep(-0.12, -0.26, lit)); return mix(C, DEEP, smoothstep(7 * U, 2.0 * U, d2 - d1) * 0.85)


# ---- lightning ---------------------------------------------------------------------------------------------------------------------
def strip(P, w, n, thick):
    """A closed flat strip along corners P, w its half breadth at each, its face toward n."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, n); S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-9); w = np.asarray(w, float)[:, None]; h = n * thick / 2
    V = np.stack([P + S * w + h, P - S * w + h, P - S * w - h, P + S * w - h], 1).reshape(-1, 3); q = len(P); F = [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(q - 1) for j in range(4)] + [[0, 3, 2, 1], [4 * q - 4, 4 * q - 3, 4 * q - 2, 4 * q - 1]]; return outward((V, F))


def bolt(k, name, pts, w, bone, tree=None, share=None, lift=5, both=True, forks=()):
    """A bolt by its corners on the picture (px, py, depth), gold with a white heart, seen from both sides; with a tree it is
    laid on what stands there. forks: lesser bolts that leave it."""
    if tree is not None:
        Q = []
        for x, y in [p[:2] for p in pts]:
            p = u_.cast(tree, AT(x, y, 420), -TOWARD); Q.append(AT(x, y, 60) if p is None else p + TOWARD * lift * U)
        P = np.array(Q)
    else:
        P = np.array(AT.line(pts))
    t = np.linspace(0, 1, len(P)); W = w * np.interp(t, [0, 0.12, 0.6, 1], [0.6, 1, 0.8, 0.12]) * U
    for n, s, h, c in (("", 1.0, 5, GOLD), ("_", 0.5, 9, WHITE)):
        S = strip(P, W * s, TOWARD, h * U); m.tint(k, name + n, S, flat(c, len(S[0])), bone, share=share, glow=c)
    for i, (L, q) in enumerate(forks):
        bolt(k, f"{name}fork{i}", L, w * q, bone, tree, share, lift)


# ---- the rain -----------------------------------------------------------------------------------------------------------------------
def rain(k, s, bone, share):
    """A wing: feathers of falling rain in three sheets, the last the longest, each from the shoulder's arch to a point of its own."""
    rs = np.random.RandomState(11 + s)
    if s > 0:
        root = [(652, 430), (690, 404), (730, 384), (772, 372), (812, 374), (846, 398), (868, 436), (880, 480)]; tip = [(704, 640), (742, 742), (786, 806), (826, 868), (862, 916), (900, 934), (924, 850), (936, 720)]
    else:
        root = [(300, 412), (270, 394), (240, 380), (210, 374), (180, 382), (158, 404), (144, 440), (134, 482)]; tip = [(282, 622), (258, 724), (226, 792), (196, 850), (162, 900), (124, 928), (98, 846), (84, 716)]
    root, tip = np.array(root, float), np.array(tip, float); f = lambda A, q: np.array([np.interp(q, np.linspace(0, 1, 8), A[:, j]) for j in (0, 1)])
    for j, (cnt, short, dep, half, tones) in enumerate(((9, 1.0, -58, 25, (RAINDK, RAIN, RAINLT)), (8, 0.8, -36, 25, (RAINDK, RAIN, RAINTIP)), (8, 0.86, -80, 25, (RAINDK, RAIN, RAINTIP)))):
        for i in range(cnt):
            q = (i + (0.5 if j else 0.0)) / (cnt - 1 + (1 if j else 0)); a, b = f(root, q), f(tip, q); L = short * rs.uniform(0.86, 1.06); b = a + (b - a) * L; t = dep + 26 * abs(q - 0.55) + rs.uniform(-4, 4); c = a + (b - a) * 0.5 + np.array([(8 + 10 * q) * s, 0])
            V, u, x = m.tress(AT.line([(a[0], a[1] - 12, t + 8), (*(a * 0.75 + c * 0.25), t + 3), (*c, t), (*(c * 0.4 + b * 0.6), t - 6), (*b, t - 14)]), np.array([half * 0.86, half, half * 0.94, half * 0.66, 0.8]) * U, TOWARD, 0.3, seg=10, per=4)
            C = ramp(u, [(0, tones[0]), (0.28, tones[0]), (0.62, tones[1]), (0.9, tones[2]), (1, RAINTIP)]); C = mix(C, INK, smoothstep(0.72, 0.95, np.abs(x)) * 0.5 * (1 - u)); C = mix(C, tones[2], (np.abs(x - 0.31) < 0.2) * smoothstep(0.1, 0.3, u) * 0.75); m.tint(k, f"rain{s}{j}{i}", V, C, bone, share=share, surface="glass")


# ---- the face ----------------------------------------------------------------------------------------------------------------------
EYES = (((368, 432), -1), ((502, 428), 1))
HALF = (56, 45)
EYELINE = [(-1.02, -0.32), (-0.55, 0.02), (0.1, 0.42), (0.72, 0.86), (1.08, 0.9), (1.0, 0.15), (0.72, -0.55), (0.2, -0.92), (-0.4, -0.9), (-0.86, -0.7)]


def fire(u, v):
    e = np.hypot((u - 0.05) / 0.92, (v + 0.12) / 0.86); C = flat(AMBER, len(u)); C = mix(C, GOLD, smoothstep(1.02, 0.86, e)); C = mix(C, PALE, smoothstep(0.84, 0.66, e)); return mix(C, WHITE, smoothstep(0.66, 0.5, e))


def lay_eyes(k, tree, share):
    lid = srgb(INDIGO)
    def lay(state):
        for i, ((x, y), s) in enumerate(EYES):
            o = [(x + a * s * HALF[0], y - b * HALF[1]) for a, b in EYELINE]; look = eye_look(state, fire, lid, srgb(PALE), line=0.17)
            col = lambda Q, x=x, y=y, s=s: look((Q[:, 0] - x) * s / HALF[0], -(Q[:, 1] - y) / HALF[1])
            shut = state in ("Shut", "Squeeze", "Smile")
            if state == "Fierce":                                                                              # it burns through: the slits wider, whiter
                o = [(x + (a * 1.14) * s * HALF[0], y - (b * 1.06) * HALF[1]) for a, b in EYELINE]; col = lambda Q, x=x, y=y, s=s: mix(fire((Q[:, 0] - x) * s / HALF[0] / 1.14, -(Q[:, 1] - y) / HALF[1] / 1.06), WHITE, 0.45)
            stamp(k, tree, AT, f"socket{i}", [(x + (px - x) * 1.24, y + (py - y) * 1.3) for px, py in o], INK if not shut else INDIGO, "head", lift=0.0036, centre=(x, y + 5), rings=8, share=share)
            stamp(k, tree, AT, f"eye{i}", o, col, "head", lift=0.0062, centre=(x, y + 5), rings=16, n=64, share=share, **({} if shut else {"glow": GOLD}))
    c_.eye_states(k, lay)


def brow(k, s, x, y, share):
    """The cloud drawn down over an eye, heaviest at the root of the nose."""
    P = [(x - 60 * s, y - 2, 188), (x - 28 * s, y - 27, 196), (x + 14 * s, y - 50, 190), (x + 52 * s, y - 72, 168), (x + 78 * s, y - 80, 142)]
    V, u, b = m.tress(AT.line(P), np.array([15, 21, 21, 16, 5]) * U, None, 1.0, seg=12, per=5); m.tint(k, f"brow{s}", V, mix(flat(INDIGO, len(V[0])), SLATE, smoothstep(0.0, 0.3, (V[0] - spline(AT.line(P), n=24)[np.argmin(np.linalg.norm(V[0][:, None] - spline(AT.line(P), n=24)[None], axis=2), 1)]) @ UP / (20 * U))), "head", share=share, surface="fur")


def spine(k, name, a, b, r, bone, share):
    """A spine of static: a four-sided needle."""
    a, b = np.array(a, float), np.array(b, float); d = unit(*(b - a)); x, y = axes(d)
    S = hull([a + (x * math.cos(q) + y * math.sin(q)) * r * U for q in np.arange(4) * math.pi / 2 + 0.4] + [b]); m.tint(k, name, S, flat(DEEP, len(S[0])), bone, share=share, surface="shell")


def share_of(b, q):
    return v_.part(b, q)


NOD, BEAT, WAG = 0.4, 0.42, 0.5


def tunetor(src, out):
    k = Kit(src, coat="fur"); hd = share_of("head", NOD)
    for L, bone in ALL:
        for i, (x, y, t, r, d) in enumerate(L):
            k.add(f"{bone}{i}", ell(AT(x, y, t), (r * U,) * 3, sub=3), SLATE, bone)
    V, u, b = m.tress(AT.line([(624, 834, 18), (656, 854, 12), (690, 856, 8), (712, 836, 6), (720, 812, 6)]), np.array([24, 20, 14, 8, 1]) * U, None, 1.0, seg=12, per=5); k.add("wisp", V, INDIGO, "tail")
    P, F = k._fuse(VOXEL, SMOOTH); tree = m.tree_of((P, F))

    # the storm in its belly: gold in the hole, palest at its heart, and the bolts that stand in it
    V, F = ell(AT(515, 704, 14), np.array((156, 86, 86)) * U, sub=4, deform=lambda V: np.stack([V[:, 0] * RIGHT[0] + V[:, 1] * -TOWARD[0], V[:, 0] * RIGHT[1] + V[:, 1] * -TOWARD[1], V[:, 2]], 1)); c = AT(515, 704, 14); q = V - c
    x, z, t = q @ RIGHT / (156 * U), q[:, 2] / (86 * U), q @ TOWARD / (86 * U); r = np.hypot(x * 0.95, z * 0.9 + 0.05) + 0.07 * np.sin(np.arctan2(z, x) * 7); m.tint(k, "storm", outward((V, F)), ramp(r, [(0, WHITE), (0.3, PALE), (0.62, GOLD), (0.95, AMBER)]), "body", glow=GOLD)
    bolt(k, "belly0", [(480, 612, 172), (458, 668, 150), (496, 694, 140), (462, 750, 128), (488, 772, 120), (478, 838, 100)], 13, "body", forks=[([(476, 746, 126), (508, 764, 120), (532, 800, 104)], 0.6)])
    bolt(k, "belly1", [(566, 610, 164), (592, 664, 140), (568, 690, 134), (612, 744, 118), (598, 764, 112), (640, 820, 92)], 12, "body", forks=[([(600, 716, 122), (640, 726, 104), (664, 764, 86)], 0.6)])
    bolt(k, "flank0", [(322, 540, 96), (284, 596, 90), (308, 618, 90), (246, 694, 78)], 13, "body", forks=[([(300, 610, 90), (262, 618, 84), (240, 648, 78)], 0.6)])
    bolt(k, "flank1", [(662, 552, 112), (696, 604, 96), (672, 638, 92), (716, 704, 74)], 13, "body", forks=[([(688, 594, 98), (726, 596, 80), (752, 620, 66)], 0.6)])
    # lightning over the brow, from the corners of its eyes; on the crown; down the edges of its wings
    bolt(k, "browR", [(536, 384), (548, 352), (560, 356), (588, 306)], 10, "head", tree, hd, lift=7); bolt(k, "browL", [(334, 388), (326, 360), (312, 364), (292, 322)], 10, "head", tree, hd, lift=7)
    bolt(k, "crown0", [(612, 262, 60), (636, 236, 44), (628, 214, 36), (664, 180, 20), (656, 158, 14), (672, 120, 8)], 10, "head", None, hd); bolt(k, "crown1", [(392, 260, 40), (404, 226, 30), (390, 206, 26), (408, 140, 16)], 9, "head", None, hd)
    wr, wl = share_of("wingR", BEAT), share_of("wingL", BEAT)
    bolt(k, "wingboltR", [(868, 382, 6), (900, 440, -6), (876, 470, -8), (914, 540, -14), (892, 566, -14), (928, 664, -24)], 12, "wingR", None, wr, forks=[([(906, 524, -12), (880, 548, -4), (872, 600, -4)], 0.6)])
    bolt(k, "wingboltL", [(150, 384, 8), (116, 440, -4), (142, 470, -4), (102, 544, -12), (126, 566, -12), (92, 664, -22)], 12, "wingL", None, wl, forks=[([(112, 526, -10), (138, 548, -2), (150, 598, -2)], 0.6)])
    rain(k, 1, "wingR", wr); rain(k, -1, "wingL", wl)
    for i, (a, b, r) in enumerate((((352, 226, -30), (322, 132, -44), 15), ((334, 246, -20), (276, 210, -30), 12), ((590, 226, -30), (618, 130, -50), 15), ((566, 224, -20), (566, 150, -36), 11), ((700, 200, -34), (764, 112, -50), 17), ((680, 270, -34), (752, 252, -50), 12), ((470, 200, -90), (452, 122, -120), 14), ((410, 262, -80), (366, 184, -120), 13))):
        spine(k, f"spine{i}", AT(*a), AT(*b), r, "head", hd)
    for (x, y), s in EYES:
        brow(k, s, x, y, hd)
    # a sneer: the lip drawn up off its teeth on one side
    stamp(k, tree, AT, "lip", [(384, 486), (410, 478), (440, 476), (470, 466), (482, 474), (478, 500), (458, 512), (428, 514), (400, 508), (384, 500)], INK, "head", lift=0.003, share=hd, rings=6, smooth=True)
    stamp(k, tree, AT, "teeth", [(394, 488), (436, 483), (472, 474), (472, 496), (456, 504), (428, 506), (402, 501)], lambda Q: mix(flat("#F1EFE2", len(Q)), INK, (np.abs(Q[:, 1] - 494 + (Q[:, 0] - 430) * 0.14 - 5 * (np.abs(((Q[:, 0] - 390) / 20) % 1 - 0.5) * 4 - 1)) < 2.2) * 1.0), "head", lift=0.0046, share=hd, rings=8, n=60)

    def weigh(P, W, bi):
        W = W.copy()
        for b, q in (("head", NOD), ("wingR", BEAT), ("wingL", BEAT), ("tail", WAG)):
            W[:, bi["body"]] += W[:, bi[b]] * (1 - q); W[:, bi[b]] *= q
        return W
    k.weigh = weigh
    u_.build(k, lambda P, C: cloud_tone(P), voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.05)
    lay_eyes(k, tree, hd)
    k.export(out)


if __name__ == "__main__":
    tunetor(*args())
