# Vulpoi (Carpathia No. 10090) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/vulpoi.py -- <the export's Vulpoi.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10090-Vulpoi.jpg) and its brief (CP-dex-2b-mountains-more.md, 90): the
# trickster fox of the tales, Vulpita grown: the same sly seat, its head tilted and one eye half closed; a full white
# breast; brown claws; the lifted forepaw reaching out and let fall; and the great brush, red over maroon and black,
# whose end is no longer white but a live ember: the black fur glows dull red toward it and flames stand about an orange
# heart. The sparks in the air are a drawn effect and are left out.
#
# The body, the head and the brush are vulpita.py's fox(), drawn in the cub's measures and made SIZE times as large.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, srgb, smoothstep, unit, outward, sibling, args

vu = sibling("vulpita")
mix, lick, mu = vu.mix, vu.lick, vu.mu

ELDER = dict(vu.CUB, red="#7E2427", maroon="#571A1D", deep="#371117", black="#242026", black2="#352E36", claw="#7A4038", lining="#613437")
CHAR, GLOW, FIRE, HEART, CORE = "#5A1C16", "#C2401A", "#F27A24", "#FFB648", "#FFE08A"
SIZE = 1.55


def ember(C, t, b, points, soft, mix):
    """The brush's end: black fur from its middle on, that glows from beneath toward the fire."""
    C = mix(C, ELDER["black2"], smoothstep(-soft, soft, t - 0.6 + points(7, 0.3, 0.14)))
    C = mix(C, CHAR, smoothstep(-soft, soft, t - 0.79 + points(7, 0.1, 0.1))); return mix(C, GLOW, smoothstep(-soft, soft, t - 0.9 + points(6, 0.4, 0.07)))


# the brush's end is round, and the fire stands in it
END = [(866, 726, 130), (848, 780, 122), (830, 818, 104), (814, 850, 76), (802, 874, 42), (796, 886, 8)]
# a flame's parts on the picture: its ball (px, py, radius) and its tongues, each a line with the half width of its root
FLAMES = ((GLOW, (818, 832, 76), (([(792, 802), (782, 760), (826, 726), (858, 694), (850, 640)], 48), ([(850, 846), (906, 826), (944, 776), (950, 712), (930, 640)], 38), ([(764, 836), (742, 800), (750, 764), (740, 722)], 28))),
          (FIRE, (816, 838, 58), (([(794, 812), (796, 772), (828, 750), (838, 700)], 36), ([(846, 846), (890, 830), (924, 784), (930, 734)], 25), ([(776, 838), (762, 804), (766, 768)], 19))),
          (HEART, (812, 846, 40), (([(796, 826), (804, 794), (820, 764)], 26), ([(832, 846), (852, 828), (856, 804)], 15))), (CORE, (808, 850, 22), ()))
# those that leave the fur altogether, off its outline
FREE = (([(912, 836), (968, 818), (1012, 776), (1022, 704)], 34), ([(880, 872), (936, 880), (986, 860), (1012, 816)], 25))


def reach(px, py, ball, tongues):
    """How far each point is from a flame's edge, in pixels, below nought within."""
    d = np.hypot(px - ball[0], py - ball[1]) - ball[2]
    for P, w in tongues:
        L = vu.spline([(*p, 0) for p in P], n=25); W = w * (1 - np.linspace(0, 1, 25) ** 1.6)
        d = np.minimum(d, (np.hypot(px[:, None] - L[:, 0], py[:, None] - L[:, 1]) - W).min(1))
    return d


def fire(k, V):
    """The ember, laid on the brush's own skin: flames one within the other, on both its faces, as a thin shell that gives
    its light; and tongues of fire that leave the outline."""
    X, Q = np.asarray(V[0]), V[1]; px, py = vu.seen(X); D = [reach(px, py, b, t) for _, b, t in FLAMES]
    C = np.tile(srgb(GLOW), (len(X), 1))
    for (colour, _, _), d in zip(FLAMES[1:], D[1:]):
        C = mix(C, colour, smoothstep(3.5, -3.5, d))
    for p in k.parts:                                                                                 # the same figure painted on the fur itself, a little wider and soft at its edge
        if p["name"] == "tail":
            p["tint"] = mix(mix(p["tint"], CHAR, 0.8 * smoothstep(34, 4, D[0])), GLOW, smoothstep(4, -4, D[0]))
    keep = [f for f in Q if np.max(D[0][list(f)]) < -1]; used = np.unique(np.concatenate([np.array(f) for f in keep])); to = np.full(len(X), -1); to[used] = np.arange(len(used))
    N = np.zeros_like(X)
    for f in Q:
        n = np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]); N[list(f)] += n
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    vu.tint(k, "ember", ((X + N * 0.0022)[used], [[int(to[i]) for i in f] for f in keep]), C[used], "tail", glow=FIRE)
    rest = [f for f in Q if np.max(D[0][list(f)]) > -14]; used = np.unique(np.concatenate([np.array(f) for f in rest])); to[:] = -1; to[used] = np.arange(len(used))
    for p in k.parts:                                                                                 # the fur that lies wholly under the fire is taken away
        if p["name"] == "tail":
            p["V"], p["F"], p["tint"] = X[used], [[int(to[i]) for i in f] for f in rest], p["tint"][used]
    ax = unit(*np.cross(vu.SIDE, (0, 0, 1.0)))
    for i, (P, w) in enumerate(FREE):
        for j, (g, col) in enumerate(((1.0, GLOW), (0.62, FIRE))):
            L = [vu.spread(*p) for p in P]; L = [L[0]] + [L[0] + (np.array(q) - L[0]) * (0.86 if j else 1.0) for q in L[1:]]
            k.add(f"tongue{i}{j}", lick(L, [w * g * vu.U, w * g * vu.U, w * g * 0.62 * vu.U, 0.001], ax, 0.55 if j == 0 else 1.2), col, "tail", fuse=False, glow=col)


def vulpoi(src, out):
    vu.fox(src, out, ELDER, elder=True, size=SIZE, ember=(ember, fire, END))


if __name__ == "__main__":
    vulpoi(*args())
