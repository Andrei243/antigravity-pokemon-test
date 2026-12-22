# Doinatoare (Carpathia No. 10194) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), grown from Doinel's script (sibling("doinel")): its blues, its brows, its mouth open in song, its
# trailing curl, the board check:
#   blender --background --factory-startup --python sculpts/doinatoare.py -- <the export's Doinatoare.glb> <out.glb>
#
# The design, from the project's picture (docs/art/reference/gemini/carpathia/10194-Doinatoare.jpg): a tall mournful
# spirit floating; a dark embroidered headscarf framing a pale blue face, knotted under the chin with its two ends
# hanging; eyes closed in song under sad brows; the mouth open; slender hands held at the breast, one at the throat;
# a cape of veil hanging from the shoulders, falling to a ragged hem at mid height, longer at the sides; under it a long
# robe of dusk-blue mist with pale streaks, narrowing and sweeping out to one side (+X) into a curling tail. The song is
# kept as the brief and the skeleton's `song` bone have it: one flat ribbon of pale light leaving the lips, going out
# toward +X at the chin's height and curling back. The small spirits round it are drawn effects and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, outward, srgb, inside, smoothstep, unit, eye_look, args, sibling

d_ = sibling("doinel")
hit, board, wisp = d_.hit, d_.board, d_.wisp

# The picture's colours, sampled
VEIL, CAPE, HEM, STREAK = "#8FBFC3", "#7AAAB3", "#557C88", "#B4DADB"
SKIN, SCARF, STITCH, LIGHT = "#BCDCE2", "#3C4149", "#7D8B94", "#D6F2F5"
INK, BROW, MOUTH, MOUTHIN, BLUSH = "#2D3F4C", d_.BROW, "#384954", "#1F2A36", "#A6CCD6"

HC = np.array([0.0, -0.045, 1.355])         # the face's middle (the head's bone at 0, 0, 1.149)
HR = np.array([0.104, 0.1, 0.124])           # (2026-12-19: a little larger, the face read as a dot over the cape)


def closed_eye(ink=INK, skin=SKIN):
    """The eye shut in song: a thick arc bowed down with three short lashes under it (u outward, v up)."""
    K, S = srgb(ink), srgb(skin)
    def look(u, v):
        c = np.tile(S, (len(u), 1))
        arc = 0.25 - 0.55 * (1 - u * u)
        c[(np.abs(v - arc) < 0.27) & (np.abs(u) < 0.9)] = K
        return c
    return look


def fierce_closed(ink=INK, skin=SKIN):
    """Fierce for an eye always shut: the same slit tilted down toward the nose."""
    K, S = srgb(ink), srgb(skin)
    def look(u, v):
        c = np.tile(S, (len(u), 1))
        c[(np.abs(v - (-0.05 + 0.4 * u)) < 0.24) & (np.abs(u) < 0.9)] = K
        return c
    return look


def doinatoare(src, out):
    k = Kit(src, coat="skin")

    # The head: a pale face standing out of the scarf, which frames it, covers the crown and falls to the shoulders
    FACE = ell(HC, HR)
    k.add("face", FACE, SKIN, "head")
    k.add("scarf", ell(HC + (0, 0.058, 0.045), (0.142, 0.128, 0.152)), SCARF, "head", surface="cloth")
    # The kerchief's point falling behind the neck, and its sides draped over the shoulders
    def point(V):
        V = V.copy()
        s = 1 - 0.75 * np.clip(-V[:, 2], 0, 1) ** 1.2
        V[:, 0] *= s
        return V
    k.add("kerchief", ell((0, 0.08, 1.24), (0.17, 0.085, 0.17), deform=point), SCARF, "head", surface="cloth")
    k.add("drape", ell((0.1, -0.02, 1.215), (0.05, 0.06, 0.05), rot=(0, 0, -30)), SCARF, "head", mirror=True, surface="cloth")
    k.add("knot", ell((0, -0.1, 1.205), (0.034, 0.028, 0.028)), SCARF, "head", surface="cloth")
    for s in (1, -1):
        b = np.array([0.01 * s, -0.105, 1.195])
        k.add(f"end{'RL'[s < 0]}", hull([b + (0.018, 0.012, 0.012), b + (-0.018, 0.012, 0.012), b + (0.018, -0.012, 0.012),
                                         b + (-0.018, -0.012, 0.012), b + (0.07 * s, -0.012, -0.075),
                                         b + (0.05 * s, 0.01, -0.07)]), SCARF, "head", fuse=False, surface="cloth")
    # The scarf's embroidery: a row of pale motifs along its edge round the face, and scattered sprigs over the crown
    def stitches(P):
        q = (P - HC) / HR
        r = np.linalg.norm(q, axis=1)
        a = np.arctan2(q[:, 2], q[:, 0])
        edge = inside(np.abs(r - 1.3) - 0.07, 0.02) * (np.cos(a * 14) > 0.2) * (P[:, 1] < HC[1] + 0.03)
        crown = (np.sin(P[:, 0] * 55) * np.sin(P[:, 2] * 50 + P[:, 1] * 30) > 0.9) * (P[:, 1] > HC[1] + 0.03) \
            * (P[:, 2] > 1.15)
        return np.maximum(edge, crown)
    k.paint(stitches, STITCH, on=["scarf", "kerchief", "drape"])

    # The body under it: a chest, then the long robe of mist sweeping out toward +X into a curling tail
    k.add("chest", ell((0, 0.0, 1.06), (0.11, 0.085, 0.16)), VEIL, "body")
    wisp(k, "robe", [(0, 0, 1.02), (0, -0.01, 0.85), (0.02, 0.0, 0.66), (0.06, 0.02, 0.47)],
         [0.15, 0.2, 0.185, 0.135], VEIL, "body")
    wisp(k, "tail", [(0.06, 0.02, 0.47), (0.12, 0.04, 0.32), (0.2, 0.04, 0.23), (0.26, 0.0, 0.235), (0.27, -0.05, 0.28)],
         [0.1, 0.075, 0.05, 0.035, 0.024], VEIL, "tail")
    # Pale streaks of mist down the robe, uneven
    def streaks(P):
        a = np.arctan2(P[:, 0] - 0.02 * (1.0 - P[:, 2]), -P[:, 1])
        w = np.sin(a * 7 + P[:, 2] * 4.0 + 0.6 * np.sin(P[:, 2] * 9))
        return inside(0.85 - w, 0.05) * smoothstep(0.35, 0.55, P[:, 2]) * smoothstep(1.0, 0.86, P[:, 2]) * 0.85
    k.paint(streaks, STREAK, on=["robe", "tail", "cape"])

    # The cape: a thick mass from the shoulders, behind and to the sides of the robe, to a ragged hem, longer at the sides
    def cape(V):
        V = V.copy()
        s = 1 - 0.7 * np.clip(V[:, 2], 0, 1) ** 0.8
        V[:, 0] *= s; V[:, 1] *= s
        th = np.arctan2(V[:, 1], V[:, 0])
        low = np.clip(-V[:, 2], 0, 1)
        V[:, 2] -= low * (0.16 * np.sin(4 * th + 0.5) ** 2 + 0.34 * np.abs(np.cos(th)) ** 2)
        return V
    k.add("cape", ell((0, 0.085, 0.93), (0.25, 0.13, 0.34), deform=cape), CAPE, "body", surface="cloth")
    k.paint(lambda P: smoothstep(0.82, 0.7, P[:, 2]) * 0.9, HEM, on=["cape"])

    # Slender arms in their sleeves, the hands at the breast, the one on +X raised to the throat
    for s, nm, hand in ((1, "R", (0.035, -0.125, 1.13)), (-1, "L", (-0.03, -0.13, 1.03))):
        sh = np.array([0.1 * s, 0.0, 1.13])
        elbow = np.array([0.15 * s, -0.06, 0.98 if s > 0 else 0.95])
        k.add("arm" + nm, tube([sh, elbow, np.array(hand) * (1, 1, 1) + (0.03 * s, 0.01, -0.02)], [0.042, 0.036, 0.032]),
              VEIL, "arm" + nm)
        k.add("hand" + nm, ell(hand, (0.04, 0.032, 0.048), rot=(15, 0, 20 * s)), SKIN, "arm" + nm)

    # The face: sad brows and the mouth open in song (in every state)
    for s in (1, -1):
        dd = unit(0.4 * s, -0.86, 0.42)
        k.decal(hit(FACE, HC + dd * 0.4, -dd), dd, (0.021, 0.0055), BROW, up=unit(0.45 * s, 0, 1), eps=0.003, rings=8,
                segs=40)
        dd = unit(0.6 * s, -0.8, -0.2)
        k.decal(hit(FACE, HC + dd * 0.4, -dd), dd, (0.016, 0.01), BLUSH, eps=0.003, rings=8, segs=40)
    dm = unit(0, -1, -0.45)
    def mouth(u, v):
        c = np.tile(srgb(MOUTH), (len(u), 1))
        c[np.hypot(u, v * 0.85) < 0.62] = srgb(MOUTHIN)
        return c
    k.decal(hit(FACE, HC + dm * 0.4, -dm), dm, (0.016, 0.02), mouth, eps=0.003, rings=10, segs=44)

    # The song: one short flat wisp of pale light from the lips, curling out toward +X at the chin's height and back,
    # never over the face and nothing above the head (the scarf's top sets the height)
    # (2026-12-19: the first was a white hook at the chin no bigger than the hand; the picture's melody streams well
    # out from the lips and curls, which is half of what makes it a singer.)
    path = np.array([(0.02, -0.135, 1.29), (0.09, -0.12, 1.27), (0.18, -0.08, 1.3), (0.26, -0.03, 1.36),
                     (0.31, 0.02, 1.43), (0.3, 0.05, 1.49), (0.25, 0.04, 1.5), (0.23, 0.02, 1.45), (0.26, 0.0, 1.42)])
    # The centre line sampled finely by the kit's own spline (the one its tubes are drawn through)
    ts = np.linspace(0, 1, 60)
    seg = len(path) - 1
    ext = np.vstack([2 * path[0] - path[1], path, 2 * path[-1] - path[-2]])
    C = []
    for t in ts:
        i = min(int(t * seg), seg - 1); f = t * seg - i
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        C.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                        + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    C = np.array(C)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross(T, (0, -1.0, 0.2)); A /= np.linalg.norm(A, axis=1, keepdims=True)
    width = 0.007 + 0.024 * np.sin(np.pi * np.clip(ts * 1.1, 0, 1)) ** 0.7
    def at(u, v):
        i = np.clip((u * (len(ts) - 1)).round().astype(int), 0, len(ts) - 1)
        return C[i] + A[i] * ((v - 0.5) * 2 * width[i])[..., None]
    k.add("song", outward(sheet(at, 60, 4, 0.009)), LIGHT, "song", fuse=False, glow=LIGHT)

    k.build(voxel=0.0085, band=0.006, wband=0.06)
    board(k.ob)

    shut = closed_eye()
    eyes = []
    for s in (1, -1):
        dd = unit(0.38 * s, -0.9, 0.12)
        eyes.append((s, hit(FACE, HC + dd * 0.4, -dd), dd))
    def lay(state):
        if state in ("Open", "Shut"):
            f = shut
        elif state == "Fierce":
            f = fierce_closed()
        else:
            f = eye_look(state, shut, srgb(SKIN), srgb(INK), line=0.18)
        for s, E, dd in eyes:
            fn = (lambda u, v, f=f: f(u, v)) if s > 0 else (lambda u, v, f=f: f(-u, v))
            k.decal(E, dd, (0.022, 0.016), fn, eps=0.0035, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    doinatoare(*args())
