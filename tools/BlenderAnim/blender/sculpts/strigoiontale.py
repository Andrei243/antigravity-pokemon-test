# Strigoion's Tale Form (plan 46 · CP12a, the strigoi rising at night): Strigoion's own sculpt (strigoion.py), run in the
# colours of the night with a cape and a collar of its own:
#   blender --background --factory-startup --python sculpts/strigoiontale.py -- <the export's Strigoion-Tale.glb> <out.glb>
#
# The brief (CP12a): a great cape spread like a bat's wings, lined in blood red, with a high collar behind its head.
# So: its burial grey gone a near-black violet, its robe a dark wine and its sleeves a dusk violet; from the shoulders a
# cape held open on either side, four ribs to a wing and the cloth hung in scallops between them, black without and red
# within, so that the wraith stands against the red; and a collar of the same that stands up behind the hood in two points.
# The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import args, sibling, srgb, smoothstep, spline

sg = sibling("strigoion")
u_ = sg.u_
mix = u_.mix
TOWARD, UP = u_.TOWARD, u_.UP

CAPE, CAPELT, RED, REDLT, REDDK = "#1F1826", "#3A2D47", "#8E1C36", "#B62C46", "#4A0F24"
NIGHT = dict(sg.PALE, hood="#2C2236", hoodlt="#443652", hooddk="#120E18", inside="#0E0A12", cape="#271E30", capelt="#3E314B", cloak="#30263B", cloaklt="#4A3B59", cloakdk="#15101B", lining="#3C1224",
             sleeve="#5C4674", sleevelt="#7A6194", sleevedk="#2E2240", robe="#6E2846", robelt="#8E3C5C", robedk="#381226", stain="#2A101E", skin="#2E2838", skinlt="#4E4560", rope="#9A7E52", ropedk="#5E4A34",
             smoke="#3E3048", smokelt="#62506F", smokedk="#1E1726", leaf="#7A2E40", leafdk="#431A28")

# the wings' ribs, the picture's right one: where each leaves the back, how it bends, its tip (px off the middle, py, t)
RIBS = [((62, 262, -92), (190, 196, -128), (318, 176, -112), (404, 214, -84)), ((58, 330, -112), (196, 300, -150), (324, 330, -134), (412, 410, -98)), ((52, 420, -124), (166, 432, -162), (280, 496, -146), (352, 592, -108)), ((40, 520, -130), (112, 566, -162), (182, 648, -150), (222, 752, -118))]
MID = 500


def own(k, at, pal):
    n, v = 37, np.linspace(0, 1, 22)
    for s, b in ((1, "R"), (-1, "L")):
        lines = np.stack([spline(np.array([(x * s, y, t) for x, y, t in r], float), n=22) for r in RIBS]); w = np.linspace(0, 3, n); f = w % 1.0; f[-1] = 1.0; e = np.sin(np.pi * f)
        G = np.stack([np.stack([u_.around(list(zip(range(4), lines[:, j, c])))(w) for c in range(3)], -1) for j in range(22)], 1)                       # across the ribs, then out along them
        S = 1 - 0.17 * e[:, None] * v[None] ** 2; j = S * v[None] * 21; i = np.minimum(np.floor(j).astype(int), 20); a = (j - i)[..., None]; r = np.arange(n)[:, None]; G = G[r, i] * (1 - a) + G[r, i + 1] * a
        G[..., 2] -= 30 * e[:, None] * np.sin(np.pi * np.clip(v, 0, 1) * 0.8)[None]; P = at(MID + G[..., 0], G[..., 1], G[..., 2])
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N if (N @ TOWARD).mean() > 0 else -N; q = np.tile(v, n); g = np.repeat(e, 22)
        C = mix(np.tile(srgb(RED), (n * 22, 1)), REDLT, smoothstep(0.35, 1, g) * smoothstep(0.1, 0.6, q) * 0.7); C = mix(C, REDDK, smoothstep(0.45, 0.0, g) * 0.75); C = mix(C, REDDK, smoothstep(0.35, 0.05, q) * 0.8); C = mix(C, CAPE, smoothstep(0.955, 0.985, q)).reshape(P.shape)
        if (np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]) * N[:-1, :-1]).sum() > 0:
            P, N, C = P[::-1], N[::-1], C[::-1]
        W = u_.Cloth(P, N, C, at.U); W.sink = 1.0; W.lay(k, f"wing{b}", "body", thick=6, lining=CAPE, step=(2, 3))
        for i, r in enumerate(RIBS):                                                                                                             # each rib a ridge on both faces, run out in a hooked point
            L = [(MID + x * s, y, t - 3) for x, y, t in r]; x, y, t = r[-1]; px, py, _ = r[-2]; d = np.array((x - px, y - py), float); d /= np.linalg.norm(d); L.append((MID + (x + d[0] * 13) * s, y + d[1] * 13 + 5, t + 4))
            u_.cord_of(k, f"rib{b}{i}", spline(at.line(L), n=24), np.interp(np.linspace(0, 1, 24), [0, 0.5, 0.92, 1], [9, 7.5, 5.5, 0.8]) * at.U, CAPELT, "body", surface="leaf", seg=7)
    # the collar
    D = u_.Drape(at, [(40, 352, 688, -34, 60, 128), (110, 362, 668, -28, 74, 124), (190, 352, 658, -18, 92, 144), (262, 350, 652, -6, 98, 148), (300, 356, 646, 0, 98, 140)]); top = [(48, 236), (62, 150), (80, 62), (100, 92), (140, 126), (180, 134), (220, 126), (258, 92), (276, 62), (296, 150), (310, 236)]
    f = lambda T, Y, q: mix(np.tile(srgb(CAPE), (len(T), 1)), CAPELT, 0.6 * smoothstep(0.2, 1.0, np.sin(np.radians(T * 9))))
    C = D.cloth((48, 310), top, 292, tone=f, nu=64, nv=14); C.sink = 1.0; C.lay(k, "collar", "body", thick=8, lining=RED, step=(1, 2)); C.seam(k, "collaredge", [(x, 0.0) for x in np.linspace(0, 1, 44)], 5.0, CAPELT, "body", n=110, lift=0, seg=5, surface="cloth")


if __name__ == "__main__":
    src, out = args()
    sg.strigoion(src, out, pal=NIGHT, own=own)
