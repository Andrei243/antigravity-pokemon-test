# Sarmaluta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sarmaluta.py -- <the export's Sarmaluta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10203-Sarmaluta.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "203. Sarmaluta: a cabbage roll"): a round head of pickled cabbage leaves, pale green, sitting deep in a
# little terracotta pot with a thick rim. Its leaves wrap it, overlapping: one over its brow, one up its -X side, one
# folded up across its lower +X front, lighter veins on them; between them its face peeks out, smooth and paler: two
# round shiny dark eyes, a small open smile, pink cheeks. Two little leaf hands grip the pot's rim in front. A dollop of
# sour cream sits on its head like a cap, peaked and dripping down its +X side, and a sprig of dill stands in the cream
# leaning out to +X like a feather. (The brief calls it a rolled leaf: the picture draws a round head of leaves, built
# so.) The pot is the base the brief names, on root.
#
# Skeleton: root, body (0, 0, 0.2), arms (-+0.09, -0.06, 0.19). The pot on root, the cabbage, its cream and dill on
# body, the hands on the arms. Height 0.461, as the export (the dill's tip).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, slab, srgb, inside, unit, eye_look, outward, lumpy, polygon, args

POT, POT_RIM, POT_IN = "#B85C38", "#CC7246", "#5A2A1A"
FACE, LEAF, LEAF_LT, LEAF_DK, VEIN = "#CDDB94", "#B2C870", "#C4D688", "#869E50", "#D2E0A0"
HAND = "#9CBE62"
CREAM = "#F4F0E4"
DILL, DILL_DK = "#3E7E36", "#2C6228"
EYE, EYE_INK, WHITE = "#2C1A14", "#1E120C", "#FFFFFF"
MOUTH, TONGUE, CHEEK = "#6A2A22", "#E8848A", "#F0A8A4"

BALL_C, BALL_R = np.array([0.0, 0.0, 0.282]), np.array([0.148, 0.142, 0.136])
FACE_C = np.array([0.0, 0.262])          # the face's middle in x, z on the front
EYE_X, EYE_Z, EYE_HALF = 0.052, 0.272, (0.0175, 0.0215)
VOXEL = 0.004


def on_ell(c, r, d):
    """The point of an ellipsoid along direction d from its centre, and the outward normal there."""
    d = np.array(d, float)
    p = c + d / math.sqrt(float(((d / r) ** 2).sum()))
    n = (p - c) / (r * r)
    return p, n / np.linalg.norm(n)


def face_at(x, z):
    """A point of the ball's front at x, z, and its normal."""
    y = -BALL_R[1] * math.sqrt(max(1e-4, 1 - (x / BALL_R[0]) ** 2 - ((z - BALL_C[2]) / BALL_R[2]) ** 2))
    return on_ell(BALL_C, BALL_R, (x, y, z - BALL_C[2]))


def shiny_eye(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    c[((u - 0.28) / 0.32) ** 2 + ((v - 0.34) / 0.3) ** 2 < 1] = srgb(WHITE)
    c[((u + 0.22) / 0.14) ** 2 + ((v + 0.38) / 0.13) ** 2 < 1] = srgb(WHITE)
    return c


def feather(L, W, n=5):
    """A frond of dill as a flat outline: a midrib from (0, 0) to (0, L) with n needles each side."""
    right, left = [], []
    for i in range(n):
        t0, t1 = (i + 0.35) / n, (i + 0.85) / n
        w = W * (1 - 0.55 * i / n)
        right += [(0.08 * W, t0 * L), (w, t1 * L + 0.12 * L / n), (0.08 * W, t1 * L)]
        left += [(-0.08 * W, t0 * L + 0.4 * L / n), (-w, t1 * L + 0.4 * L / n), (-0.08 * W, t1 * L + 0.3 * L / n)]
    return [(0.07 * W, 0.0)] + right + [(0.0, L * 1.06)] + left[::-1] + [(-0.07 * W, 0.0)]


def sarmaluta(src, dest):
    k = Kit(src, coat="leaf")

    # The pot: its body, the thick rim with the floor inside it, dark just under the rim
    k.add("pot", lathe((0, 0, 0), (0, 0, 1), [(0, 0.0), (0.1, 0.0), (0.108, 0.008), (0.142, 0.152), (0, 0.152)], seg=48),
          POT, "root", fuse=False, surface="plastic")
    k.add("rim", lathe((0, 0, 0), (0, 0, 1), [(0, 0.196), (0.127, 0.196), (0.127, 0.232), (0.16, 0.236),
                                               (0.168, 0.226), (0.168, 0.153), (0.158, 0.145), (0, 0.145)], seg=48),
          POT_RIM, "root", fuse=False, surface="plastic")
    k.add("potfloor", lathe((0, 0, 0), (0, 0, 1), [(0, 0.197), (0.126, 0.197), (0.126, 0.205), (0, 0.205)], seg=48),
          POT_IN, "root", fuse=False, surface="plastic")

    # The cabbage and its wrapping leaves, standing a little proud so that their edges throw lines
    k.add("ball", ell(BALL_C, BALL_R), FACE, "body")
    k.add("leafbrow", ell((0.01, -0.035, 0.36), (0.15, 0.11, 0.07), rot=(-18, 0, -6)), LEAF, "body")
    k.add("leafside", ell((-0.1, -0.05, 0.27), (0.06, 0.1, 0.12), rot=(0, 0, 25)), LEAF, "body")
    k.add("leaflow", ell((0.075, -0.1, 0.205), (0.095, 0.05, 0.06), rot=(0, -28, 12)), LEAF_LT, "body")
    k.add("leafback", ell((0.03, 0.06, 0.29), (0.13, 0.1, 0.13)), LEAF, "body")
    for s in (1, -1):
        nm = "R" if s > 0 else "L"
        k.add("hand" + nm, ell((s * 0.09, -0.15, 0.216), (0.03, 0.021, 0.026), rot=(20, 0, s * 15)), HAND,
              "arm" + nm)
        k.add("knuckle" + nm, ell((s * 0.092, -0.168, 0.2), (0.024, 0.013, 0.016)), HAND, "arm" + nm)

    # The face: paler, its edge where the leaves begin a soft darker line
    def face_d(P):
        e = np.hypot((P[:, 0] - FACE_C[0]) / 0.118, (P[:, 2] - FACE_C[1]) / 0.082)
        return e, P[:, 1] < -0.05
    k.paint(lambda P: (1 - inside(face_d(P)[0] - 1.0, 0.02)) * (P[:, 2] > 0.16), LEAF, on=["ball"])
    k.paint(lambda P: inside(np.abs(face_d(P)[0] - 1.0) - 0.045, 0.012) * face_d(P)[1] * (P[:, 2] > 0.2), LEAF_DK,
            on=["ball", "leaf"])
    # the leaves' own edges: a dark line where each meets what lies under it
    for nm, c, r, rot in (("leafbrow", (0.01, -0.035, 0.36), (0.15, 0.11, 0.07), (-18, 0, -6)),
                          ("leaflow", (0.075, -0.1, 0.205), (0.095, 0.05, 0.06), (0, -28, 12))):
        from mathutils import Euler
        m = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
        c, r = np.array(c), np.array(r)
        k.paint(lambda P, c=c, r=r, m=m: inside(np.abs(np.linalg.norm(((P - c) @ m) / r, axis=1) - 1.0) - 0.06, 0.02)
                * (P[:, 1] < 0.02), LEAF_DK, on=["leaf", "ball"])
    # veins fanning over the leaves
    def veins(P):
        q = P - BALL_C
        a = np.arctan2(q[:, 0], q[:, 2])
        b = np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2]))
        lines = inside(0.475 - np.abs(((a * 3.2 + b * 1.5) / (2 * math.pi) * 3) % 1 - 0.5), 0.012)
        e, front = face_d(P)
        return lines * (1 - inside(e - 1.15, 0.03)) * (P[:, 2] > 0.17)
    k.paint(veins, VEIN, on=["leaf", "ball"])
    k.paint(lambda P: inside(np.abs((np.arctan2(P[:, 0] * 1.0, P[:, 2] - 0.2) * 3) % 1 - 0.5) - 0.06, 0.02),
            VEIN, on=["hand", "knuckle"])

    # The sour cream on its head, peaked, dripping down its +X side, and the dill standing in it
    k.add("cream", outward(ell((0.012, 0.012, 0.4), (0.112, 0.1, 0.056), deform=lumpy(3, 2, 0.12))), CREAM, "body",
          fuse=False, surface="skin")
    k.add("cream2", outward(ell((0.0, 0.004, 0.43), (0.068, 0.062, 0.034), deform=lumpy(2, 2, 0.1))), CREAM, "body",
          fuse=False, surface="skin")
    k.add("creampeak", outward(tube([(-0.012, 0.0, 0.448), (-0.004, 0.0, 0.462), (0.016, 0.004, 0.466)],
                                    [0.022, 0.012, 0.006])), CREAM, "body", fuse=False, surface="skin")
    for i, (c, r) in enumerate((((0.1, -0.05, 0.37), (0.03, 0.026, 0.036)), ((0.112, 0.02, 0.366), (0.026, 0.026, 0.034)),
                                ((0.06, -0.09, 0.372), (0.026, 0.022, 0.028)))):
        k.add(f"drip{i}", outward(ell(c, r)), CREAM, "body", fuse=False, surface="skin")
    nrm = unit(0.45, -0.86, 0.1)
    base = np.array([0.06, 0.02, 0.425])
    tip = np.array([0.125, 0.0, 0.44])
    k.add("dillstem", outward(tube([base, (base + tip) / 2 + [0, 0, 0.004], tip], [0.0075, 0.0065, 0.005])), DILL_DK,
          "body", fuse=False, surface="leaf")
    for i, (d, L, W) in enumerate(((unit(1.0, -0.05, 0.16), 0.07, 0.028), (unit(0.75, -0.05, 0.42), 0.05, 0.024),
                                   (unit(1.0, 0.1, -0.25), 0.052, 0.022))):
        o = base + (tip - base) * (0.35 + 0.3 * i)
        ez = d - nrm * (d @ nrm); ez /= np.linalg.norm(ez)
        ex = np.cross(ez, nrm); ex /= np.linalg.norm(ex)
        k.add(f"dill{i}", slab(feather(L, W), o, ex, ez, 0.008), DILL if i != 1 else DILL_DK, "body", fuse=False,
              surface="leaf")

    # The mouth and cheeks, in every state
    pm, nm_ = face_at(0.0, 0.244)
    def mouth(u, v):
        c = np.tile(srgb(MOUTH), (len(u), 1))
        c[((u) / 0.6) ** 2 + ((v + 0.75) / 0.55) ** 2 < 1] = srgb(TONGUE)
        return c
    k.decal(pm, nm_, (0.0125, 0.0095), mouth, eps=0.0022, rings=10, segs=40,
            outline=polygon([(-1, 0.55), (-0.8, -0.2), (-0.45, -0.75), (0, -0.95), (0.45, -0.75), (0.8, -0.2), (1, 0.55),
                             (0.5, 0.7), (-0.5, 0.7)]))
    for s in (1, -1):
        pc, nc = face_at(s * 0.072, 0.262); nc = unit(s * 0.25, -1, 0.05)
        k.decal(pc, nc, (0.015, 0.009), CHEEK, eps=0.002, rings=8, segs=36)

    k.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.05)
    board(k.ob)

    def eyes(state):
        for s in (1, -1):
            pe, ne = face_at(s * EYE_X + 0.001, EYE_Z)
            f = eye_look(state, shiny_eye, srgb(FACE), srgb(EYE_INK), line=0.18)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(pe, ne, EYE_HALF, lk, eps=0.0028, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f of it)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


if __name__ == "__main__":
    sarmaluta(*args())
