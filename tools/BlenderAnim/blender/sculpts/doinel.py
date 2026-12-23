# Doinel (Carpathia No. 10193, Ghost) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/doinel.py -- <the export's Doinel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10193-Doinel.jpg) and its brief (CP-dex-4, "193"): the small ghost of
# a lament: a long drop of pale blue mist that leans back as it sings, its eyes drooping at their outer ends under brows
# that rise in the middle, a small round mouth open; two little stubs of arms; a wisp that blows back off its crown; and a
# tail that swings out behind it, back under it and round again in a full S to a thin end. The staff of music, its notes and
# the little ghosts drawn round it are an effect, and are left out.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it; Cord, flesh).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta"); paddle = sibling("somnel").paddle
Swim, Cord, flesh, soft, UPZ, EYE, K, R = s.Swim, s.Cord, s.flesh, s.soft, s.UPZ, s.EYE, s.K, s.R
ramp, mix, tint, tress, build, surface_of, lay_eyes, steady = s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes, s.steady

C = dict(mist="#B4D8E6", lit="#D6F4F2", shade="#82AECB", deep="#6C9CBE", tail="#A4CCE0", end="#CFE5EC", glow="#B4F2EC", ink="#3C6080", mouth="#474F70", tongue="#9CC4DA", lid="#B9DDE8")
W = Swim(445, 430, 1250, 10, off=(0.0, 0.0, 0.345))
# down the middle of it from its crown to the end of its tail: the picture's x, y, half as wide (px), how far toward the camera
LINE = [(458, 340, 100, 0.0), (448, 392, 130, 0.0), (440, 455, 128, 0.0), (450, 530, 112, 0.0), (492, 598, 82, -0.008), (556, 628, 54, -0.025), (622, 612, 38, -0.045), (680, 588, 30, -0.062), (730, 600, 28, -0.078), (748, 650, 27, -0.09), (712, 706, 26, -0.1), (640, 728, 25, -0.1), (560, 712, 25, -0.092), (478, 684, 26, -0.07),
        (390, 668, 28, -0.03), (312, 688, 29, 0.015), (280, 744, 28, 0.05), (316, 798, 24, 0.072), (384, 806, 19, 0.082), (446, 780, 15, 0.086), (504, 774, 12, 0.09), (522, 804, 10, 0.095), (486, 828, 9, 0.1), (462, 850, 7.5, 0.1)]
CORD = Cord([W.deep(x, y, e) for x, y, _, e in LINE], [r / 1250 for _, _, r, _ in LINE], {0: (0.2, 1, 0.3), 23: (0.2, 1, 0.3)}, [(0, "body")], n=481)


def held(P):
    """How it hangs on its one tail bone: the root of the S wholly, its further swings less and less, or it would leave the cell."""
    q = CORD.k[CORD.near(np.asarray(P))[0]]; t = np.interp(q, [0, 3.2, 6.5, 9, 14, 23], [0, 0, 0.8, 0.75, 0.5, 0.38]); return {"tail": t, "body": 1 - t}


def sorrow(u, v):
    """A dark drooping eye, lighter below as if it were full, with two glints."""
    c = np.tile(srgb("#2C5476"), (len(u), 1)); c[v < -0.1 - 0.15 * u] = srgb("#4C7C9E"); c[v < -0.5 - 0.1 * u] = srgb("#8FBCD2")
    c[np.hypot((u + 0.05) / 0.36, (v - 0.12) / 0.42) < 1] = srgb("#152C44"); c[np.hypot((u + 0.4) / 0.24, (v - 0.32) / 0.25) < 1] = srgb("#F4FCFD"); c[np.hypot((u - 0.32) / 0.13, (v + 0.42) / 0.15) < 1] = srgb("#DDF2F6")
    return c


DROOP = soft([(-0.96, 0.98), (-0.5, 0.72), (0.0, 0.5), (0.55, 0.18), (1.02, -0.22), (0.8, -0.66), (0.3, -0.98), (-0.3, -1.0), (-0.8, -0.62), (-1.0, 0.1), (-1.02, 0.7)], 60)


def ghost(src, out):
    c = C; k = Kit(src, coat="ghost")
    k.add("drop", flesh(CORD, 5.6, 23, lambda q: 1.0, seg=30, step=3), c["mist"], "body")
    for i, q in enumerate(np.linspace(0.3, 6.0, 40)):                            # the drop itself: balls drawn close along it, since rings would cross where it bends
        u = CORD.i(q); k.add(f"drop{i}", ell(CORD.C[u], (CORD.R[u],) * 3), c["mist"], "body")
    k.add("crown", ell(W.deep(447, 382, 0.0), (0.1045, 0.1045, 0.112)), c["mist"], "body")
    P = [W.deep(x, y, e) for x, y, e in ((488, 326, -0.015), (526, 300, -0.032), (560, 278, -0.045), (592, 262, -0.053), (618, 240, -0.058), (626, 214, -0.061), (644, 196, -0.065), (676, 194, -0.07))]
    k.add("wisp", tube(P, [q / 1250 for q in (74, 58, 41, 28, 20, 15.5, 12, 7)], seg=18), c["mist"], "body")
    tree = surface_of(k, 0.0043, 4); near = lambda x, y: (W.cast(tree, x, y)[0] - W.o) @ K
    # ---- its arms, two stubs that hang before it
    T = (c["mist"], c["lit"], c["shade"])
    for nm, q, r, ax in (("armR", [(492, 498), (478, 530), (462, 558), (450, 576)], (13, 23, 24, 17), EYE), ("armL", [(322, 486), (318, 516), (322, 546), (330, 570)], (12, 19, 19, 13), EYE)):
        e = near(*q[0]) if nm == "armR" else near(330, 490); paddle(k, nm, [W.deep(x, y, e + d) for (x, y), d in zip(q, (-0.006, 0.012, 0.022, 0.028))], [z / 1250 for z in r], ax, "body", T, f=0.55, end=0.7)
    # ---- the face
    ov = lambda x, y, a, b, m=20: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    W.patch(k, tree, "mouthrim", ov(389, 465, 21, 19), c["ink"], "body", rings=3, n=30, lift=0.0026, sides=(1,)); W.patch(k, tree, "mouth", ov(389, 465, 17, 15), c["mouth"], "body", rings=3, n=30, lift=0.0045, sides=(1,)); W.patch(k, tree, "tongue", ov(393, 474, 10, 5), c["tongue"], "body", rings=2, n=20, lift=0.0062, sides=(1,))
    W.line(k, tree, "lip", [(376, 495), (391, 500), (407, 496)], [1, 4, 1], c["deep"], "body", sides=(1,))
    for nm, q in (("browR", [(424, 330, 2), (436, 346, 5.5), (458, 358, 5.5), (486, 366, 2)]), ("browL", [(372, 332, 2), (364, 346, 5), (350, 357, 5), (331, 364, 2)])): W.bar(k, tree, nm, q, c["ink"], "body", lift=0.003, sides=(1,))
    W.patch(k, tree, "shine", [(384, 304), (398, 278), (424, 268), (444, 276), (436, 298), (410, 318), (390, 322)], "#ECFDFB", "body", rings=4, n=36, lift=0.0026, sides=(1,))
    # ---- its mist: lit from before and above, a clean shade along its far edge and under each swing of the tail

    def skin(P, D):
        j, _, _ = CORD.near(P); q = CORD.k[j]; n = P - CORD.C[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); wisp = smoothstep(0.0, 0.03, np.min(np.linalg.norm(P[:, None] - np.array(P_)[None], axis=2), axis=1) * -1 + 0.045)
        wisp = wisp * smoothstep(-0.02, 0.05, (P - P_[4]) @ unit(*(P_[-12] - P_[4])))
        base = ramp(q, [(0, c["mist"]), (3, c["mist"]), (6, c["tail"]), (13, c["tail"]), (18, c["end"]), (23, c["lit"])])
        base = mix(base, c["lit"], 0.9 * smoothstep(455, 285, W.shown(P)[:, 1]) * smoothstep(4.5, 2.5, q)); sh = n @ unit(*(R * 0.75 - UPZ * 0.55)); base = mix(base, c["shade"], (1 - wisp) * smoothstep(0.6, 0.68, sh) * np.interp(q, [0, 1, 14, 20], [0.9, 0.9, 0.85, 0.3])); lit = n @ unit(*(-R * 0.4 + UPZ * 0.8 + K * 0.3)); base = mix(base, c["lit"], 0.75 * smoothstep(0.72, 0.9, lit) * (q > 4.5))
        for x, y in ((470, 448), (336, 440)): base = mix(base, c["glow"], 0.85 * inside(np.linalg.norm((P - W.cast(tree, x, y)[0]) / 0.027, axis=1) - 1, 0.35))
        return mix(base, c["lit"], wisp * 0.6)
    P_ = spline(P, per=4)
    k.weigh = lambda Q, X, bi: weighed(Q, X, bi)
    def weighed(Q, X, bi):
        X = np.zeros_like(X)
        for b, w in held(Q).items(): X[:, bi[b]] = w
        return X
    build(k, skin=skin, voxel=0.0043, smooth=9, band=0.01, wband=0.02)
    E = []
    for x, y, a in ((458, 403, 0.35), (347, 401, -0.35)):
        p, n = W.cast(tree, x, y); w = unit(*(n + EYE * 0.55)); E.append((steady(k, p, w, reach=0.0019), w))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0315, 0.0265), DROOP, sorrow, c["lid"], "#1F3E5A", rimwide=1.14, shut=0.96, line=0.17, rings=24, segs=88))
    k.export(out)


if __name__ == "__main__":
    ghost(*args())
