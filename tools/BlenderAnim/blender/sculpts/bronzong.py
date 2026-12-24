# Bronzong sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bronzong.py -- <the export's Bronzong.glb> <out.glb>
#
# From the references: a great bronze bell, hollow and dark within, wider at its mouth than at the pale ring round its top.
# Its face is the bell's own front: two dark blocks for brows, each with a slot drawn in it; two round red eyes low on pale
# lobes that hang over its dark lower band, four teeth between them. Out of its top stands one thick flat plate: a crest
# with an arch cut through it, two round bosses on either side, whose shoulders run out into two long arms that sag and
# rise, banded dark, their ends dark.
# The bell is one sheet wrapped round (its marks are drawn on it unrolled: degrees round, share of its height) and the
# plate one pad with a hole, so every edge of colour is crisp and no two surfaces lie close. The eyes are the older
# sculpt's kind: a red round, a dark ring, a dark middle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, torus, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

fr = sibling("froslass")
Swim, ramp, cushion, curve, rig, eyes_of, so = fr.Swim, fr.ramp, fr.cushion, fr.curve, fr.rig, fr.eyes_of, fr.so

PALE, PALE2, MID, DARK, DARK2, LIP, LINE = "#8FC6CB", "#B4E0E2", "#5CA2A9", "#3E7D87", "#4C909A", "#2F6570", "#2E6068"
RING, RING2, HOLLOW, RED, RED2, TOOTH, INK = "#B7CDD0", "#DDEBEC", "#1F2A2C", "#E8402C", "#FF7058", "#E6F0F0", "#173036"
Z0, HIGH = 0.13, 0.465                                                                       # the mouth's height, the bell's


def radius(v):
    return np.interp(v, [-0.02, 0.0, 0.05, 0.12, 0.35, 0.7, 1.0], [0.25, 0.252, 0.246, 0.239, 0.222, 0.2, 0.182])


def bell(b):
    """The bell unrolled: u degrees round from its face (in fifths, so that a step is a like length both ways), v its height in hundredths."""
    K = 0.42                                                                                 # a degree is worth this many hundredths of the height
    def at(u, v, l):
        a = np.radians(np.ravel(u) / K); w = np.ravel(v) / 100; r = radius(w) + np.ravel(l); return np.stack([np.sin(a) * r, -np.cos(a) * r, Z0 + HIGH * w], 1)
    g = lambda P: [(u * K, v) for u, v in P]; both = lambda P: [P, [(-u, v) for u, v in P][::-1]]
    side = np.linspace(0, 100, 15); foot = np.linspace(-180 * K, 180 * K, 60)
    O = [(u, 0.0) for u in foot] + [(180 * K, v) for v in side[1:]] + [(u, 100.0) for u in foot[::-1][1:]] + [(-180 * K, v) for v in side[::-1][1:-1]]
    tone = lambda c, d: (lambda P: ramp(np.cos(np.radians(P[:, 0] / K)) * 0.5 + 0.5, [(0, d), (0.55, c), (1, c)]))
    fields = [(g([(-181, 0.5), (181, 0.5), (181, 27), (-181, 27)]), lambda P: ramp(P[:, 1] / 27, [(0, DARK), (1, DARK2)])), (g([(-181, -1), (181, -1), (181, 4), (-181, 4)]), LIP)]
    fields = [([(min(max(u, -179.4 * K), 179.4 * K), v) for u, v in p], c) for p, c in fields]
    lobe = curve([(14.5, 40), (14.5, 22), (17, 15), (24, 10.5), (34, 9), (43, 9.5), (48.5, 14), (50, 24), (50, 40)]); brow = [(9, 64), (9, 84), (11, 86), (60, 86), (104, 86), (104, 63), (60, 63), (11, 63)]
    for p in both(lobe) + both(brow):
        fields.append((g(p), PALE if p in both(lobe) else MID))
    fields.append((g([(-14.5, 24.5), (14.5, 24.5), (14.5, 34), (-14.5, 34)]), TOOTH))
    P = [(14.5, 26), (14.5, 50), (9, 51), (4, 53.5), (0, 57.5), (-4, 53.5), (-9, 51), (-14.5, 50), (-14.5, 26)]; T = lambda L: g(L); lines = [(T(P), 1.0, LINE)]
    for s in (1, -1):
        m = lambda L: g([(u * s, v) for u, v in L]); lines += [(m([(17, 69), (17, 80), (48, 80)]), 1.0, LINE), (m([(17.6, 69), (48, 69), (48, 79.2)]), 1.0, LINE), (m([(14.5, 25.5), (14.5, 22)] + lobe[4:-4] + [(50, 26), (49, 47), (60, 44.5), (76, 43)]), 1.0, LINE), (m([(17, 99), (8, 95), (0.6, 89)]), 1.0, LINE), (m([(4.9, 33.8), (4.9, 24.7)]), 0.9, LINE)]
    def ground(P):
        C = ramp(np.clip(1 - np.abs(P[:, 0] / K) / 130, 0, 1), [(0, "#6FACB3"), (0.6, PALE), (1, PALE2)]); e = (np.abs(P[:, 0] / K) > 178) & (P[:, 1] < 27)      # the bands go on over the seam behind
        C[e] = np.where(P[e, 1:] < 4, srgb(LIP), ramp(P[e, 1] / 27, [(0, DARK), (1, DARK2)])); return C
    (V, F), C = cushion(at, O, ground, fields, lines, thick=0.009, edge=0.009, round_=1.0, step=3.6, seam=0.12)
    inner = np.hypot(V[:, 0], V[:, 1]) < radius((V[:, 2] - Z0) / HIGH) - 0.004; C = np.where(inner[:, None], srgb(HOLLOW), C)
    # sewn up behind: the points of its two edges made one, the faces between them left out
    key, new = {}, np.empty(len(V), int)
    for i, p in enumerate(np.round(V, 4).tolist()):
        new[i] = key.setdefault(tuple(p) if p[1] > 0.1 and abs(p[0]) < 1e-3 else (i,), i)
    F = [[int(new[i]) for i in f] for f in F]; seen = {}
    for f in F:
        seen.setdefault(tuple(sorted(set(f))), []).append(f)
    F = [q[0] for t, q in seen.items() if len(q) == 1 and len(t) > 2]; used = sorted({i for f in F for i in f}); inv = {i: j for j, i in enumerate(used)}
    shape = outward((V[used], [[inv[i] for i in f] for f in F])); b.add("bell", shape, None, "body", tint=C[used], fuse=False, surface="metal")
    return BVHTree.FromPolygons(shape[0].tolist(), shape[1])


HALF = [(27, 131), (29, 124), (36, 121), (44, 123), (49, 130), (48.5, 140), (55, 139.5), (63, 142), (68.5, 150), (67, 160), (61.5, 167), (62, 176), (71, 189), (85, 201), (103, 211), (125, 217), (150, 218), (175, 212), (198, 202), (206, 200), (211, 205), (218, 236), (214, 241), (195, 246), (170, 250), (145, 251), (120, 248), (98, 240), (78, 228), (60, 214)]


def plate(b):
    """The crest and the arms in one: pixels of the picture's plane, 258 its middle; the arms a little shorter than drawn."""
    s = 0.00262; near = lambda u: np.sign(u) * (np.minimum(np.abs(u), 60) + np.maximum(np.abs(u) - 60, 0) * 0.86)
    def at(u, v, l):
        u, v = near(np.ravel(u).astype(float)), np.ravel(v).astype(float); a = np.clip(np.abs(u) - 60, 0, None) * s
        return np.stack([u * s, 0.02 - np.ravel(l) - 0.25 * a ** 2, 0.608 + (196 - v) * s * 0.97], 1)
    O = curve([(0, 128), (16, 128.5)], per=3) + curve(HALF, per=3); O = O + [(-u, v) for u, v in O[::-1] if u > 0]; arch = lambda r, y=176: [(r * math.cos(t), y - r * 0.95 * math.sin(t)) for t in np.linspace(0, math.pi, 22)]
    F = [(arch(40) + [(-40, 200), (40, 200)], MID)]; L = [([(0, 138), (0, 147), (0, 156)], 3.0, LINE)]
    for m in (1, -1):
        q = lambda P, m=m: [(u * m, v) for u, v in P]
        F += [(q(so.oval(6, 6, (38, 133), n=18)), MID), (q(so.oval(6, 6, (57, 153), n=18)), MID), (q([(97, 200), (76, 240), (108, 256), (124, 256), (121, 205)]), MID), (q([(189, 192), (199, 258), (228, 258), (226, 192)]), MID)]
        L.append((q([(109, 216), (105, 227), (101, 238)]), 3.2, LINE))
    sh, C = cushion(at, O, lambda P: ramp((P[:, 1] - 125) / 125, [(0, PALE2), (1, PALE)]), F, L, thick=0.031, edge=0.024, round_=8, step=7, hole=arch(20) + [(-20, 186), (20, 186)])
    b.add("plate", sh, None, "body", tint=C, fuse=False, surface="metal")


def bronzong(src, out):
    k = Kit(src, coat="metal"); b = Swim(k, (0, 0, 0.36), yaw=-10, pitch=-7)
    tree = bell(b); top = Z0 + HIGH; plate(b)
    V, F = torus((0, 0, top + 0.004), (0, 0, 1), 0.172, 0.0265, seg=60, rseg=16); b.add("ring", (V, F), None, "body", tint=ramp((V[:, 2] - top) / 0.05 + 0.5, [(0, "#8FA9AD"), (0.45, RING), (1, RING2)]), fuse=False, surface="metal")
    b.add("cap", lathe((0, 0, top - 0.02), (0, 0, 1), [(0, 0), (0.17, 0), (0.17, 0.022), (0.1, 0.036), (0, 0.04)], seg=40), MID, "body", surface="metal")
    # the arms swing from the bell's shoulders, the crest stays
    def swing(V):
        x = b.back(V)[:, 0]; a = smoothstep(0.17, 0.27, np.abs(x)); return {"armR": a * (x > 0), "armL": a * (x < 0), "body": 1 - a}
    rig(b, {"plate": swing}, voxel=0.0085, smooth=2)
    v = 0.265; r = float(radius(v)); a = math.radians(32); p = np.array([math.sin(a) * r, -math.cos(a) * r, Z0 + HIGH * v]); n = unit(math.sin(a), -math.cos(a), 0.14)
    red = lambda u, w: ramp((w + 1) / 2, [(0, "#C62E1E"), (0.5, RED), (1, RED2)])
    eyes_of(b, tree, p, n, (0.0435, 0.047), so.oval(1, 1), [(None, red, None), (so.oval(0.42, 0.44, (-0.03, 0)), INK, None), (so.oval(0.3, 0.32, (-0.03, 0)), "#3F8791", None)], "#8E2418", brow=(0.32, 0.45), line=0.26, fine=0.012, rim=1.07, shut=INK, base=0.002, head="body")
    k.export(out)


if __name__ == "__main__":
    bronzong(*args())
