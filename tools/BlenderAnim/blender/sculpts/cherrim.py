# Cherrim (No. 421, the Overcast Form) sculpted again from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cherrim.py -- <the export's Cherrim.glb> <out.glb>
# From its two pictures: a flower that has shut itself up for the rain. A purple bell of two petals lapped one over the
# other, its hem swung out like a skirt; a star of green sepals for a cap, a fat pink hook of a stalk; and under the hem
# a little of the rose body, asleep. In the picture's pixels (512) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
PURPLE, PURPLELT, PURPLEDK, INSIDE, GREEN, GREENLT, GREENDK, PINK, PINKLT, PINKDK, INK = "#84588C", "#A47AAA", "#5E3E68", "#4A3054", "#3AA850", "#6CCE74", "#257A3A", "#D87484", "#F0A2AC", "#A64E60", "#3C1C26"
B = L_.Short(250, 502, 0.0021, 0.96); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])
PROF = [(166, 4), (170, 34), (182, 66), (204, 92), (236, 109), (274, 116), (316, 114), (352, 106), (384, 103), (412, 110), (436, 126), (456, 146), (470, 160)]    # the bell: a row of the picture, its half breadth


def bell(a, v, off=0.0):
    """A point of the bell: a the angle from the viewer's side toward the right, v from the crown (0) to the hem (1)."""
    y, r = (np.interp(v * (len(PROF) - 1), range(len(PROF)), [p[i] for p in PROF]) for i in (0, 1)); fl = smoothstep(0.66, 1.0, v); s = np.sin(a); y = y - fl * (30 * s ** 2 + 3) - fl * 10 * smoothstep(0.55, 0.0, np.abs(np.angle(np.exp(1j * (a - 0.32))))); r = r * (1 - 0.13 * fl * (1 - s ** 2)) + off / Q; x = 250 + (y - 300) * 0.0
    return at(0, 0, 0) + np.multiply.outer((x - 0) * Q + r * Q * s, E) * 1.0 + np.multiply.outer(r * Q * np.cos(a), N) - np.multiply.outer(y * Q, UP) if np.ndim(a) or np.ndim(v) else np.array(at(250, y, 0.0)) + E * r * Q * s + N * r * Q * np.cos(a)


def grid(f, na, nv):
    V = np.array([f(a, v) for v in np.linspace(0, 1, nv) for a in np.linspace(0, 2 * math.pi, na, endpoint=False)]); F = [[i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j] for i in range(nv - 1) for j in range(na)]; return V, F


def cherrim(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PINK: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="leaf": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the body asleep under it, its feet
    A("body", ell(at(250, 440, 0.0), (84 * Q, 82 * Q, 58 * Q), sub=5)); A("footL", tube([at(206, 474, 0.05), at(200, 494, 0.066)], [24 * Q, 12 * Q], seg=20), "legL"); A("footR", tube([at(290, 476, 0.03), at(296, 497, 0.044)], [25 * Q, 12 * Q], seg=20), "legR")
    # the bell: its outside and its dark inside one closed skin; the second petal's edge lapped over the first
    na, nv = 72, 40; Vo, F1 = grid(lambda a, v: bell(float(a), float(v)), na, nv); Vi, F2 = grid(lambda a, v: bell(float(a), float(v), -0.016), na, nv); n = len(Vo); F = list(F1) + [[n + i for i in f[::-1]] for f in F2]; F += [[(nv - 1) * na + j, (nv - 1) * na + (j + 1) % na, n + (nv - 1) * na + (j + 1) % na, n + (nv - 1) * na + j] for j in range(na)]; F += [list(range(na))[::-1], [n + j for j in range(na)]]
    a = np.tile(np.linspace(0, 2 * math.pi, na, endpoint=False), nv); v = np.repeat(np.linspace(0, 1, nv), na); edge = lambda v_: 1.32 - 1.18 * smoothstep(0.2, 1.0, v_) ** 1.25; ang = np.angle(np.exp(1j * a)); two = ((ang > edge(v)) & (ang < math.pi + 1)) | (ang < -math.pi + 1.18 * smoothstep(0.2, 1.0, v) ** 1.25 + 0.3); c = np.where(two[:, None], srgb("#75497E"), srgb(PURPLE)); lt = np.exp(-((ang + 0.35) / 0.4) ** 2 - ((v - 0.36) / 0.13) ** 2)[:, None] * 0.6; c = c * (1 - lt) + srgb(PURPLELT) * lt; lo = (0.35 * smoothstep(0.62, 0.74, v) * smoothstep(0.94, 0.8, v))[:, None]; c = c * (1 - lo) + srgb(PURPLEDK) * lo; hm = (0.55 * smoothstep(0.86, 1.0, v))[:, None]; c = c * (1 - hm) + srgb(PURPLELT) * hm; bk = (0.3 * smoothstep(0.2, -0.8, np.cos(ang)))[:, None]; c = c * (1 - bk) + srgb(PURPLEDK) * bk
    b.add("bell", outward((np.r_[Vo, Vi], F)), None, "body", tint=np.r_[c, np.tile(srgb(INSIDE), (n, 1))], fuse=False, surface="leaf")
    for i, f in enumerate((lambda t: float(edge(t)), lambda t: float(math.pi + 1.18 * smoothstep(0.2, 1.0, t) ** 1.25 + 0.3))):
        J(f"lap{i}", tube([bell(f(t), float(t), 0.0012) for t in np.linspace(0.24, 0.995, 26)], [0.0034] * 26, seg=8, per=1), "body", PURPLEDK)
    J("hem", tube([bell(float(t), 1.0, -0.006) for t in np.linspace(0, 2 * math.pi, 73)], [0.0085] * 73, seg=10, per=1), "body", PURPLELT)
    # the sepals: a star of five draped over the crown, their points lifted
    TIPS = [(-0.12, 0.50), (1.25, 0.42), (2.45, 0.36), (3.75, 0.40), (5.0, 0.42)]
    def reach(t):
        best = 0.2
        for c0, l in TIPS:
            dd = abs(np.angle(np.exp(1j * (t - c0)))); best = max(best, 0.2 + (l - 0.2) * max(0.0, 1 - dd / 0.64) ** 1.15)
        return best
    def sep(t, s, off):
        L = reach(float(t)); vv = s * L; lift = 0.02 * max(0.0, (s * L - 0.24) / 0.2) ** 1.6 * (L > 0.24); p = bell(float(t), float(vv), off + lift); return p + UP * lift * 0.9
    na, nv = 90, 16; Vo, F1 = grid(lambda t, s: sep(t, s, 0.013), na, nv); Vi, F2 = grid(lambda t, s: sep(t, s, 0.001), na, nv); n = len(Vo); F = list(F1) + [[n + i for i in f[::-1]] for f in F2]; F += [[(nv - 1) * na + j, (nv - 1) * na + (j + 1) % na, n + (nv - 1) * na + (j + 1) % na, n + (nv - 1) * na + j] for j in range(na)]; F += [list(range(na))[::-1], [n + j for j in range(na)]]; s = np.repeat(np.linspace(0, 1, nv), na)[:, None]; c = srgb(GREEN) * (1 - 0.5 * s) + srgb(GREENLT) * 0.5 * s; b.add("sepals", outward((np.r_[Vo, Vi], F)), None, "sepals", tint=np.r_[c, np.tile(srgb(GREENDK), (n, 1))], fuse=False, surface="leaf")
    for i, (c0, l) in enumerate(TIPS):
        J(f"rib{i}", tube([sep(c0, x, 0.0136) for x in np.linspace(0.3, 0.92, 10)], [0.0022 * (1 - 0.7 * x) for x in np.linspace(0, 1, 10)], seg=8, per=1), "sepals", GREENDK)
    # the stalk: a fat hook
    A("stalk", tube([at(240, 204, 0.075), at(247, 172, 0.066), at(238, 138, 0.05), at(206, 122, 0.04), at(174, 138, 0.036), at(162, 168, 0.036)], [3 * Q, 13 * Q, 23 * Q, 32 * Q, 38 * Q, 37 * Q], seg=30, per=10), "sepals", PINK); A("stub", tube([at(244, 178, 0.03), at(246, 160, 0.05)], [16 * Q, 14 * Q], seg=18), "sepals", PINK)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.7 * np.exp(-((X(P)[:, 0] - 160) / 13) ** 2 - ((X(P)[:, 1] - 148) / 10) ** 2) * (P @ N > 0.04), PINKLT, on=["stalk"]); b.paint(lambda P: 0.45 * smoothstep(172, 204, X(P)[:, 1]) * (X(P)[:, 1] < 260), PINKDK, on=["stalk"]); b.paint(lambda P: 0.35 * smoothstep(440, 498, X(P)[:, 1]), PINKDK, on=["body", "foot"])
    b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.03)
    EYE = [(math.cos(t), 0.3 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
    look = lambda u, v: np.tile(srgb(INK), (len(u), 1))
    L_.eyes(b, k, B, [(at(220, 477, 0.0), N * 0.96 - E * 0.2 - UP * 0.2), (at(268, 475, 0.0), N * 0.98 + E * 0.05 - UP * 0.2)], (0.024, 0.0155), EYE, look, PINK, rimwide=1.02, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    cherrim(*args())
