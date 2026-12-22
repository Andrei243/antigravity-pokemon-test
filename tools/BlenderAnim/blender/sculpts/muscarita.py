# Muscarita, the dancing fly agaric (Carpathia No. 10100), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/muscarita.py -- <the export's Muscarita.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10100-Muscarita.jpg) and its brief (CP-dex-2, "100. Muscarita: the
# dancing fly agaric"): a slim white dancer under a scarlet cap wider than her arms' span, worn aslant like a lady's hat, its
# rim torn in two places and drawn out to a point, white-spotted above, with a skirt of cream and mauve gills beneath that
# shows over her face. A round white face with a dark mask across it, amber eyes, a small sweet smile. A collar and cuffs of
# moss, a ruffled cape at the shoulders, a dress that flares in a ruffled hem, blushing at its edge; one arm raised, one
# low; long legs crossed in a dancer's step on the points of moss-trimmed slippers.
#
# In the spirits' frame of valvoara.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
Bunch = sibling("cerbel").Bunch

RED, REDLT, REDDK, SPOT = "#CB2E27", "#E4513F", "#8E1D1E", "#F4F0E6"
GILL, GILLDK, WHITE, SHADE = "#EDE6C8", "#A58C92", "#F1F1EE", "#C3C5CE"
MASK, INK, MOSS, MOSSLT, MOSSDK = "#33262F", "#2B1E28", "#6E9048", "#94B060", "#4C6A34"
RUFF, RUFFDK, BLUSH, BLUSHDK = "#E6E3BE", "#8FA060", "#ECCDC8", "#B79AA2"
AT = v_.Place(522, 970, 0.00105, 0.0)

C0, RIM, FORE, PEAK = (490, 306, -6), (296, 108, 6), (0, 122, 272), (-22, 236, -46)        # the cap: its middle; ways to its right rim, to the rim toward the camera and to its top, as (right, up, toward)
V3 = lambda q: (RIGHT * q[0] + UP * q[1] + TOWARD * q[2]) * AT.U


def rim(f):
    """How far out the cap's edge stands round it (f in degrees, 0 the picture's right, 90 toward the camera): waved, torn twice, drawn to a point."""
    tear = lambda c, w, d: d * np.clip(1 - np.abs((f - c + 180) % 360 - 180) / w, 0, 1) ** 0.8
    return 1 + 0.03 * np.sin(np.radians(3 * f + 30)) + 0.022 * np.sin(np.radians(7 * f)) - tear(121, 7, 0.17) - tear(62, 6, 0.14) - tear(250, 8, 0.12) + tear(4, 38, 0.05)


def top(f, q):
    """A place on the cap's upper side: q 0 at its crown, 1 at its rim."""
    a = np.radians(f); r = q * (1 + (rim(f) - 1) * smoothstep(0.55, 1.0, q)); h = np.cos(np.pi / 2 * np.clip(q, 0, 1) ** 1.12) ** 1.12
    sag = 0.05 * np.sin(np.radians(3 * f + 60)) * q ** 4
    return at0 + (np.cos(a) * r)[..., None] * V3(RIM) + (np.sin(a) * r)[..., None] * V3(FORE) + (h + sag)[..., None] * V3(PEAK)


at0 = AT(*C0)


def add_cap(k):
    n, nt, nu = 192, 17, 9; f = np.linspace(0, 360, n, endpoint=False); q = np.linspace(0, 1, nt) ** 0.9
    F, Q = np.meshgrid(f, q, indexing="ij"); P = top(F, Q); C = mix(flat(RED, n * nt), REDLT, smoothstep(0.75, 0.1, Q.ravel()) * 0.45); C = mix(C, REDDK, smoothstep(0.86, 1.0, Q.ravel()) * 0.55).reshape(n, nt, 3)
    # the underside: from the rim up to her head, pleated in gills
    g = np.linspace(1, 0.21, nu); G, S = np.meshgrid(f, g, indexing="ij"); a = np.radians(G); r = S * (1 + (rim(G) - 1) * smoothstep(0.55, 1.0, S)); w = np.arange(n) % 6; ridge = np.array([1.0, 0.5, -0.5, -1.0, -0.5, 0.5])[w][:, None] * np.sin(np.pi * np.clip((1.02 - S) / 0.9, 0, 1)) ** 1.2 * smoothstep(0.24, 0.62, S)
    h = u_.around([(0.2, -0.02), (0.27, 0.0), (0.38, 0.1), (0.58, 0.15), (0.82, 0.075), (1.01, -0.045)])(S); sag = 0.05 * np.sin(np.radians(3 * G + 60)) * S ** 4
    B = at0 + (np.cos(a) * r * 0.985)[..., None] * V3(RIM) + (np.sin(a) * r * 0.985)[..., None] * V3(FORE) + (h + sag - 0.02 * ridge)[..., None] * V3(PEAK)
    D = np.where((ridge > 0.3)[..., None], srgb("#F3EDD2"), np.where((ridge < -0.3)[..., None], srgb(GILLDK), srgb("#D8CBB8"))); D = D * (0.72 + 0.28 * smoothstep(0.2, 0.5, S))[..., None]
    lip = (P[:, -1] + B[:, 0]) / 2 + (P[:, -1] - at0) * 0.012 - V3(PEAK) * 0.018
    V = [P.reshape(-1, 3), lip, B.reshape(-1, 3)]; K = [C.reshape(-1, 3), flat(REDDK, n), D.reshape(-1, 3)]; o1, o2 = n * nt, n * nt + n; fs = []; j = np.arange(n); jj = (j + 1) % n
    def quads(A0, A1):
        fs.extend(np.stack([A0[j], A0[jj], A1[jj], A1[j]], 1).tolist())
    for i in range(1, nt - 1):
        quads(j * nt + i, j * nt + i + 1)
    fs.extend([[0, jj_ * nt + 1, j_ * nt + 1] for j_, jj_ in zip(j, jj)][::1]); quads(j * nt + nt - 1, o1 + j); quads(o1 + j, o2 + j * nu)
    for i in range(nu - 1):
        quads(o2 + j * nu + i, o2 + j * nu + i + 1)
    c = o2 + n * nu; V.append((B[:, -1].mean(0) + V3(PEAK) * 0.1)[None]); K.append(srgb(GILLDK)[None] * 0.6); fs.extend([[o2 + j_ * nu + nu - 1, o2 + jj_ * nu + nu - 1, c] for j_, jj_ in zip(j, jj)])
    fs = [[x for x in t] for t in fs]; m.tint(k, "cap", outward((np.vstack(V), fs)), np.vstack(K), "head", surface="shell")
    # its white spots, each a low button on the skin
    for i, (a, s, r) in enumerate(((128, 0.36, 21), (76, 0.42, 24), (108, 0.6, 19), (150, 0.74, 14), (52, 0.62, 12), (92, 0.22, 13), (30, 0.4, 19), (142, 0.52, 9), (66, 0.72, 9), (168, 0.5, 20), (100, 0.8, 9), (20, 0.68, 15), (190, 0.76, 18), (0, 0.42, 14), (215, 0.4, 24), (252, 0.55, 26), (285, 0.36, 18), (300, 0.64, 25), (330, 0.5, 17), (225, 0.7, 15), (275, 0.78, 16), (345, 0.74, 15), (250, 0.24, 13), (205, 0.6, 11))):
        rr = np.concatenate([[0], np.repeat([0.45, 0.8, 1.0], 14)]); th = np.concatenate([[0], np.tile(np.linspace(0, 2 * math.pi, 14, endpoint=False), 3)]); c = top(np.array(float(a)), np.array(s)); e = 0.01
        du = (top(np.array(a + 1.0), np.array(s)) - c) / 1.0; dv = (top(np.array(float(a)), np.array(s + e)) - c) / e; R = r * AT.U
        A = a + rr * np.cos(th) * R / np.linalg.norm(du); S_ = np.clip(s + rr * np.sin(th) * R / np.linalg.norm(dv), 0.01, 0.98); X = top(A, S_); N = unit(*np.cross(du, dv)); N = N if N @ (c - at0) > 0 else -N
        up = X + N * (np.array([5.5, 5, 3.5, 0.5])[np.concatenate([[0], np.repeat([1, 2, 3], 14)])] * AT.U)[:, None]; V = np.vstack([up, X[:1] - N * 3 * AT.U, X[-14:] - N * 3 * AT.U]); t = np.arange(14); tt = (t + 1) % 14
        Fc = [[0, 1 + x, 1 + y] for x, y in zip(t, tt)] + [[1 + 14 * b + x, 15 + 14 * b + x, 15 + 14 * b + y, 1 + 14 * b + y] for b in (0, 1) for x, y in zip(t, tt)] + [[29 + x, 44 + x, 44 + y, 29 + y] for x, y in zip(t, tt)] + [[43, 44 + y, 44 + x] for x, y in zip(t, tt)]
        k.add(f"spot{i}", outward((V, Fc)), SPOT, "head", fuse=False, surface="shell")


def moss(B, at, L, r, n, seed, closed=True, rows=2, wide=0.55):
    """A roll of moss: lumps heaped round a line of places."""
    rs = np.random.RandomState(seed); P = spline(L, n=61, closed=False); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = at.U
    for i in range(n):
        q = (i + rs.uniform(-0.3, 0.3)) / n * 60; p = np.array([np.interp(q, np.arange(61), P[:, j]) for j in range(3)]); d = np.array(rs.normal(0, 1, 3)); d /= np.linalg.norm(d); g = r * rs.uniform(0.7, 1.1) * U
        V, F = ell(p + d * r * wide * U, (g, g, g * 0.9), sub=2 if r > 9 else 1); z = (V - p)[:, 2] / (g * 1.3); B.add((V, F), mix(mix(flat(MOSS, len(V)), MOSSLT, smoothstep(0.1, 0.9, z)), MOSSDK, smoothstep(0.0, -0.9, z)))


def ring(c, axis, a, b=None, face=None):
    """Places round a ring at c."""
    d = unit(*axis); x = unit(*np.cross(d, TOWARD)) if face is None else unit(*face); y = np.cross(d, x); return [np.array(c) + (x * math.cos(t) * a + y * math.sin(t) * (b or a)) * AT.U for t in np.linspace(0, 2 * math.pi, 13)]


def add_dress(k, at):
    D = v_.Drape(at, [(396, 486, 572, 0, 34, 34), (430, 478, 588, 0, 44, 42), (474, 494, 584, 0, 42, 40), (520, 492, 586, 0, 45, 44), (548, 482, 594, 0, 54, 52), (572, 448, 624, 0, 86, 84), (594, 408, 656, 0, 120, 118), (612, 386, 672, 0, 138, 136), (630, 380, 676, 0, 142, 140)])
    k_, n = 11, 11; wob = lambda T: np.radians(T * n) + 0.9 * np.sin(np.radians(2 * T + 40)) + 0.5 * np.sin(np.radians(3 * T))
    grow = lambda Y: smoothstep(540, 612, Y)
    rel = lambda T, Y: (17 * grow(Y) * np.sin(wob(T)) + 2.2 * smoothstep(515, 550, Y) * (1 - grow(Y)) * np.sin(wob(T) * 1.0), smoothstep(-0.35, -0.95, np.sin(wob(T))) * (0.25 + 0.6 * grow(Y)))
    tone = lambda T, Y, s: mix(mix(mix(flat(WHITE, len(T)), SHADE, smoothstep(0.2, 1.0, np.sin(np.radians(T * 1 + 150))) * 0.35), BLUSH, smoothstep(572, 622, Y) * 0.95), "#A79CA8", s * 0.85)
    C = D.cloth((-180, 180), 404, lambda T: 612 + 12 * np.sin(wob(T) + 0.6) + 5 * np.sin(np.radians(T * 31)), relief=rel, tone=tone, nu=168, nv=36, closed=True).lay(k, "dress", thick=4, lining="#BFA7AE", step=(2, 4))
    C.seam(k, "hem", [(v, 1.0) for v in np.linspace(0, 1, 169)], 3.4, "#C99FA2", n=336, lift=0, seg=5, surface="cloth")
    # the ruffled cape on her shoulders
    D = v_.Drape(at, [(394, 488, 566, 0, 34, 36), (412, 466, 590, 0, 52, 52), (436, 446, 612, 0, 68, 66), (462, 434, 622, 0, 78, 76), (480, 432, 624, 0, 80, 78)]); n2 = 13; w2 = lambda T: np.radians(T * n2) + 0.7 * np.sin(np.radians(2 * T))
    rel = lambda T, Y: (11 * smoothstep(400, 456, Y) * np.sin(w2(T)), smoothstep(-0.3, -0.95, np.sin(w2(T))) * smoothstep(396, 430, Y))
    C = D.cloth((-180, 180), 398, lambda T: 464 + 7 * np.sin(w2(T) + 0.5), relief=rel, tone=lambda T, Y, s: mix(mix(flat(RUFF, len(T)), RUFFDK, smoothstep(448, 468, Y) * 0.75), "#A9A878", s * 0.8), nu=156, nv=12, closed=True).lay(k, "ruff", thick=4, lining="#B9BC8A", step=(2, 3))


def add_limbs(k, at):
    U = at.U; B = {b: Bunch() for b in ("armL", "armR", "legL", "legR", "body")}
    arms = lambda P: mix(flat(WHITE, len(P)), "#DAD9C8", smoothstep(0.0, 1.0, np.sin(P[:, 0] * 50 + 1)) * 0.4)
    v_.arm(k, at, "armskinL", [(486, 440, 4), (440, 470, 12), (398, 488, 24), (344, 512, 44)], (17, 15.5, 13.5, 10), arms, "armL", fw=-RIGHT * 0.72 - UP * 0.72 + TOWARD * 0.18, side=RIGHT * 0.5 - UP * 0.3 + TOWARD * 0.8, size=84, curls=((-6, 24, 14), (-2, 12, 10), (2, 8, 8), (-10, 6, 6)), thumb=(0.5, 0.4), splay=0.15)
    v_.arm(k, at, "armskinR", [(566, 424, 4), (624, 420, 10), (684, 414, 18), (706, 370, 34), (722, 326, 46)], (17, 15.5, 14, 12.5, 10), arms, "armR", fw=RIGHT * 0.95 + UP * 0.2 + TOWARD * 0.2, side=UP * 0.8 + TOWARD * 0.5, size=84, curls=((6, 16, 12), (2, 10, 10), (4, 14, 10), (10, 18, 12)), thumb=(0.35, 0.5), splay=0.15)
    moss(B["armL"], at, ring(at(346, 512, 43), RIGHT * 0.9 + UP * 0.4, 15), 9.5, 26, 1); moss(B["armR"], at, ring(at(721, 328, 45), UP + RIGHT * 0.35, 15), 9.5, 26, 2)
    # the legs, one crossed before the other, on their points
    def leg(name, bone, L, toe, seed):
        R = np.array([36, 31, 25.5, 21, 16.5, 13, 11.5])
        def tone(P):
            py = at.back(P)[1]; C = mix(flat(WHITE, len(P)), "#EFE8CC", smoothstep(700, 770, py) * 0.8); C = mix(C, "#E3C9C0", smoothstep(780, 850, py) * 0.8); return mix(C, SHADE, smoothstep(660, 620, py) * 0.6)
        u_.skin_piece(k, name, [tube(at.line(L), R * U, seg=18, per=5)], tone, bone, 0.0058); a = np.array(at(*L[-1])); e = np.array(at(*toe)); d = unit(*(e - a)); s = unit(*np.cross(d, TOWARD))
        shoe = [a - d * 6 * U, a + (e - a) * 0.22 + TOWARD * 3 * U, a + (e - a) * 0.5 + TOWARD * 6 * U, a + (e - a) * 0.78 + TOWARD * 4 * U, e]
        V = m.loft([(p, w * U, w * f * U, w * U) for p, w, f in zip(shoe, (15, 19, 20, 15, 7), (1.0, 1.1, 1.25, 1.1, 1.0))], TOWARD, per=5, seg=18, side=RIGHT); q = np.clip(((V[0] - a) @ d) / np.linalg.norm(e - a), 0, 1)
        m.tint(k, name + "shoe", V, mix(mix(flat(MOSS, len(V[0])), MOSSLT, smoothstep(0.2, 0.9, (V[0] - a) @ TOWARD / (18 * U)) * 0.7), MOSSDK, smoothstep(0.8, 1.0, q) * 0.5), bone, surface="cloth")
        c = a + (e - a) * 0.1; moss(B[bone], at, [c + (RIGHT * 21 * math.cos(t) + TOWARD * 21 * math.sin(t) - UP * (12 * max(math.sin(t), 0) + 0) + UP * 8) * U for t in np.linspace(0, 2 * math.pi, 13)], 9.5, 30, seed)
        moss(B[bone], at, [a + (e - a) * v + (RIGHT * x + TOWARD * 21) * U for v, x in ((0.08, -18), (0.24, -13), (0.38, 0), (0.24, 13), (0.08, 18))], 8, 14, seed + 9)
    leg("legskinL", "legL", [(494, 590, 6), (498, 650, 18), (510, 710, 30), (526, 762, 36), (538, 812, 36), (546, 856, 34), (549, 882, 32)], (553, 966, 40), 3)
    leg("legskinR", "legR", [(552, 590, -8), (550, 650, -16), (534, 708, -26), (508, 758, -34), (490, 806, -36), (482, 836, -34), (479, 856, -32)], (500, 932, -10), 4)
    moss(B["body"], at, [at(522 + 52 * math.sin(a), 392 + 14 * math.cos(a) - 4 * abs(math.sin(a)), 46 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)], 14, 62, 5, wide=0.7); moss(B["body"], at, [at(498, 402, 48), at(518, 420, 56), at(528, 426, 58), at(544, 418, 54), at(560, 400, 44)], 11, 16, 6)
    for b, q in B.items():
        q.put(k, "moss" + b, b)


ROUND = ((0.42, 0.22, 0.2, 0.24), (0.32, 0.36, 0.34, 0.38), (0.14, 0.45, 0.43, 0.46), (-0.05, 0.465, 0.45, 0.44), (-0.2, 0.425, 0.435, 0.36), (-0.31, 0.32, 0.39, 0.22), (-0.38, 0.18, 0.31, 0.08))
EYE, EYEN, EYEH = (0.245, -0.41, 0.045), (0.42, -1, 0.0), (0.158, 0.13)
CAT = v_.soft([(-1.05, -0.2), (-0.6, 0.5), (-0.05, 0.88), (0.5, 0.9), (1.12, 0.56), (0.98, 0.0), (0.5, -0.66), (-0.1, -0.88), (-0.7, -0.72)])


def muscarita(src, out):
    k = Kit(src, coat="skin"); at = AT; H = m.Head(at(506, 322, 14), 2, -17, 164 * at.U); r = math.radians(11); H.M = H.M @ np.array([[math.cos(r), 0, -math.sin(r)], [0, 1, 0], [math.sin(r), 0, math.cos(r)]])
    v_.visage(k, H, WHITE, rows=ROUND, nose=0)
    k.add("neck", tube(at.line([(516, 356, -2), (522, 400, -2), (526, 440, 0)]), np.array([24, 20, 34]) * at.U, seg=16, per=5), WHITE, "head", surface="skin"); v_.body(k, at, "yoke", ((524, 410, 0, 30, 24, 24), (530, 440, 0, 46, 34, 32), (538, 480, 0, 38, 32, 30)), WHITE)
    tree = m.tree_of(k._fuse(0.006, 3)); v_.smile(k, H, tree, "mouth", [(-0.09, -0.205), (-0.04, -0.243), (0.03, -0.243), (0.085, -0.2)], 0.0165, INK)
    add_cap(k); add_dress(k, at); add_limbs(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q, axis=1) < 0.72) * 1.0; C = flat(WHITE, len(P)); C = mix(C, SHADE, f * smoothstep(-0.27, -0.4, q[:, 2]) * 0.6)
        x = np.abs(q[:, 0]); lo, hi = -0.115 - 0.05 * np.exp(-((x - 0.25) / 0.14) ** 2) + 0.07 * np.exp(-(x / 0.06) ** 2), 0.8; return mix(C, MASK, f * smoothstep(-0.012, 0.018, q[:, 2] - lo) * smoothstep(0.02, -0.02, q[:, 2] - hi))
    u_.build(k, skin, voxel=0.0056, smooth=2, band=0.006, wband=0.026)
    look = v_.gaze([(0, "#FFC93C"), (0.5, "#F0912A"), (1, "#C4551C")], white="#F0912A", lash=INK, pupil="#2A1512", size=(1.0, 1.0), glint=0.2, slit=(0.2, 0.62), outline=CAT, lid=0.14)
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb(MASK), srgb("#F0912A"), line=0.15, lift=0.0032, rings=22, segs=64, outline=CAT)
    k.export(out)


if __name__ == "__main__":
    muscarita(*args())
