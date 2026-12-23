# Fluturel (Carpathia No. 10074), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluturel.py -- <the export's Fluturel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10074-Fluturel.jpg) and its brief (CP-dex-2, "74. Fluturel: a
# caterpillar"): a fat velvet-black caterpillar curled round asleep on the plump leaves of a stonecrop. A great round head,
# two short feelers, sleeping arcs of eyes under two pale dots of brows, ashen cheeks and a small smile; behind it the body
# in an arch of eight fat rolls that comes round to a blunt tail before the breast; orange spots in two rows down each side;
# broad tufts of white hair in the grooves; stub feet.
#
# Laid out on its picture by chirpet.py's Page: the arch stands in the picture's own plane, so that both cameras see the curl
# (lying flat it was a bar). The lines of the face are pale here, where the picture draws black on black. fluturapol.py takes
# the tufts (hairs) from here through sibling("fluturel").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, smoothstep, unit, spline, eye_look, outward, sibling, args

ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_
steady = sibling("tripluma").steady

BLACK, SHEEN, DEEP, ASH, LINE, ORANGE, ORANGED, HAIR, HAIRD = "#35343A", "#5C5B66", "#17161B", "#6F6D7A", "#C9C5D2", "#FF7A2A", "#D9561A", "#E2DBD6", "#A9A09F"
LEAF, LEAFD, LEAFL = "#78A86C", "#4F7A4A", "#A6D690"
HOLD = 0.33                                                                    # the head's own share of its bone, whose joint lies far off
D0 = -150                                                                      # how far the whole stands toward the viewer, over its bones
#        x    y    d   r : the body's line from the neck round to the tail
ROLLS = [(486, 446, 30, 112), (556, 412, 72, 112), (622, 424, 88, 100), (668, 468, 84, 92), (684, 530, 58, 88), (662, 594, 22, 82), (612, 634, -16, 73), (560, 634, -42, 66)]
SPOTS = ((530, 352, 14, 16), (604, 342, 14, 15), (548, 410, 14, 17), (604, 408, 14, 16), (684, 388, 14, 16), (652, 444, 13, 14), (727, 452, 12, 15), (678, 512, 15, 13), (732, 530, 12, 15), (646, 564, 14, 13), (700, 598, 13, 16), (616, 602, 11, 12), (650, 654, 12, 15), (570, 614, 10, 11), (580, 660, 10, 12))


def hairs(g, name, x, y, d, way, size, bone, share=None, tips=4, colours=(HAIR, HAIRD)):
    """A broad tuft of hair in the picture's plane: its root at (x, y), its points fanned about way (degrees up from the picture's right)."""
    a = math.radians(way); u = np.array((math.cos(a), -math.sin(a))); n = np.array((-u[1], u[0])); L, W = size; o = np.array((x, y), float); top = []
    for i in range(tips):
        f = (i + 0.5) / tips * 2 - 1; h = L * (1 - 0.3 * f * f) * (1.0 if i % 2 == 0 else 0.86); top += [(f * W * 1.45, h)] + ([(W * ((i + 1) / tips * 2 - 1) * 0.94, L * 0.58)] if i < tips - 1 else [])
    O = [tuple(o + n * p + u * h) for p, h in [(-W * 0.4, -L * 0.3), (-W * 0.66, L * 0.12)] + top + [(W * 0.66, L * 0.12), (W * 0.4, -L * 0.3)]]
    g.vane(name, O, (tuple(o - n * W * 1.3), tuple(o + n * W * 1.3)), lambda p, q: d + 0 * p, lambda p, q, e: mix(tone(colours[0], len(p)), colours[1], smoothstep(L * 0.42, 0, (np.stack([p, q], 1) - o) @ u)), bone, nu=tips * 8 + 1, nv=7, thick=5, fit=False, puff=(9, 9, 12), share=share, surface="hair")


def pad(g, name, x, y, d, half, tilt, turn, bone="root", way=0.0, colours=(LEAF, LEAFD, LEAFL), side=1, seg=44):
    """A plump leaf: half its length and width, tilted (degrees from lying flat) toward the viewer (side 1) or away (-1), its length turned by turn in its own plane."""
    up = np.array((0, 0, 1.0)); s = math.radians(tilt); w = math.radians(way); to = -B_ * side * math.cos(w) + R_ * math.sin(w); n = up * math.cos(s) + to * math.sin(s); e = unit(*np.cross(to, up)) * side; f = np.cross(n, e); t = math.radians(turn); a, b = e * math.cos(t) + f * math.sin(t), -e * math.sin(t) + f * math.cos(t)
    L, W, T = half; th = np.linspace(0, 2 * math.pi, seg, endpoint=False); prof = [(0.0, 0.93), (0.4, 0.98), (0.7, 0.92), (0.86, 0.72), (0.955, 0.42), (1.0, 0.0), (0.97, -0.42), (0.88, -0.72), (0.6, -0.92), (0.0, -1.0)]; V, q, F = [], [], []
    for r, z in prof[1:-1]:
        for h in th:
            c, v = math.cos(h), math.sin(h); m = 1 - 0.16 * c; V.append(a * L * r * c + b * W * r * v * m + n * T * z); q.append((r * c, r * v, z))
    V += [n * T * 0.93, -n * T]; q += [(0, 0, 0.93), (0, 0, -1.0)]; m = len(prof) - 2
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[m * seg, (j + 1) % seg, j] for j in range(seg)] + [[m * seg + 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
    q = np.array(q); r = np.hypot(q[:, 0], q[:, 1]); C = tone(colours[0], len(q)); C = mix(C, colours[2], inside(np.abs(r - 0.7) - 0.05, 0.06) * smoothstep(0.1, 0.4, (q[:, 0] * -0.6 + q[:, 1] * 0.8) / np.maximum(r, 1e-6)) * (q[:, 2] > 0)); C = mix(C, colours[1], smoothstep(0.3, -0.1, q[:, 2]))
    tint(g.k, name, outward((np.array(V) * g.U + g.at(x, y, d), F)), C, bone, surface="leaf")


def fluturel(src, out):
    k = Kit(src, coat="fur"); U = 0.00052; g = Page(k, U, 480, 790); at = g.at; V = 5.0 * U; o = D0
    # ---- the head; the body, one long form that swells and is drawn in from roll to roll
    F = Frame(k, at(404, 482, o - 38), 129 * U, yaw=17, pitch=-6)
    F.add("head", ell((0, 0, 0), (1.04, 0.96, 0.98), sub=5), BLACK); F.add("jowl", ell((0, -0.12, -0.3), (0.98, 0.84, 0.66)), BLACK)
    n = len(ROLLS); t = np.linspace(0, n - 1, (n - 1) * 10 + 1); S = spline(ROLLS, per=10); R = np.array([[a, b, c] for a, b, c, _ in S]); r = S[:, 3] * (0.9 + 0.115 * np.abs(np.cos(np.pi * t)) ** 0.55)          # a roll's middle stands at each point of the line
    side = -B_
    g.barrel("worm", [(x, y, d + o, w, w, w) for (x, y, d), w in zip(R, r)][::1], BLACK, "seg4", ref=(0, 0, 1), seg=30)
    line = np.array([at(x, y, d + o) for x, y, d in R])
    def along(P):
        return t[np.argmin(((np.asarray(P)[:, None] - line[None]) ** 2).sum(2), 1)]
    T, B = [0, 1.2, 2.6, 4.2, 7.0], ("seg5", "seg4", "seg3", "seg2")
    def held(P):
        """The bones' hold on the body by how far along it a point lies; the most of it is the ground's, or idle swings the curl out of its cell."""
        s = along(P); w = {"seg5": smoothstep(1.8, 0.2, s) * 0.34, "seg4": smoothstep(0.2, 1.8, s) * smoothstep(3.6, 2.0, s) * 0.3, "seg3": smoothstep(2.0, 3.6, s) * 0.2}; return dict(w, root=1 - sum(w.values()))
    nod = lambda P: {"head": np.full(len(P), HOLD), "root": np.full(len(P), 1 - HOLD)}
    def weigh(P, W, bi):
        h = W[:, bi["head"]] / np.maximum(W.sum(1), 1e-9); W = np.zeros_like(W); W[:, bi["head"]] = h * HOLD; W[:, bi["root"]] = h * (1 - HOLD)
        for b, w in held(P).items():
            W[:, bi[b]] += w * (1 - h)
        return W
    k.weigh = weigh
    # ---- stub feet
    for i, (x, y, d, L) in enumerate(((372, 606, -70, 26), (452, 602, -56, 28), (530, 536, 40, 22))):
        g.rod(f"foot{i}", [(x, y - L, d + o, 20), (x, y, d + o, 19), (x - 2, y + L * 0.7, d + o - 4, 17)], BLACK, "seg5" if i > 1 else "head", seg=12, per=4, fuse=True)
    for i, (x, y, d) in enumerate(((528, 642, -52), (532, 678, -48))):
        g.rod(f"foot{i + 4}", [(x + 26, y, d + o, 18), (x, y, d + o, 17), (x - 12, y + 2, d + o, 14)], BLACK, "seg3", seg=12, per=4, fuse=True)
    # ---- the feelers
    fe = lambda j, P: mix(tone(BLACK, len(P)), SHEEN, 0.9 * smoothstep(1.6, 3.4, j) * smoothstep(0.0, 0.5, (P - at(0, 0, 0)) @ np.array((0, 0, 1.0)) * 0 + 1))
    g.rod("feelerR", [(424, 372, o - 60, 13), (424, 342, o - 66, 12.5), (416, 312, o - 70, 14), (402, 290, o - 72, 15), (392, 284, o - 72, 12)], fe, "head", seg=14, per=5, soft=2, share=nod); g.rod("feelerL", [(338, 384, o - 50, 13), (318, 356, o - 54, 12.5), (292, 340, o - 58, 14), (276, 334, o - 60, 15), (268, 336, o - 60, 12)], fe, "head", seg=14, per=5, soft=2, share=nod)
    # ---- the face that stays: the smile, a breath of a nose, brows and cheeks
    ink = lambda f: (lambda u, v: np.where((f(u, v))[:, None], srgb(LINE), srgb(BLACK)))
    F.patch((0.03, -0.93, -0.36), (0.03, -1, -0.3), (0.27, 0.13), ink(lambda u, v: (np.abs(v - (1.25 * u * u - 0.62)) < 0.27) & (np.abs(u) < 0.92)), eps=0.0011, rings=16, segs=60)
    F.patch((0.0, -0.98, -0.03), (0, -1, 0), (0.1, 0.05), ASH, eps=0.0011); F.patch((0.4, -0.8, 0.42), (0.4, -0.85, 0.4), (0.115, 0.07), "#5D5B67", both=True, up=(-0.2, 0, 1), eps=0.0011); F.patch((0.72, -0.66, -0.28), (0.72, -0.7, -0.26), (0.17, 0.115), ASH, both=True, eps=0.0011)
    # ---- the orange spots, on both flanks of the curl
    for x, y, a, b in SPOTS:
        for s in (-1, 1):
            c = at(x, y, 0); n_ = B_ * s; i = np.argmin(np.hypot(R[:, 0] - x, R[:, 1] - y)); q = np.array((x, y)) - R[i, :2]; e = np.clip(np.hypot(*q) / r[i], 0, 0.8); m = unit(*(n_ * math.sqrt(1 - e * e) + (R_ * q[0] - np.array((0, 0, 1.0)) * q[1]) / r[i] * 0.55)); p = at(x, y, R[i, 2] + o + s * r[i] * math.sqrt(1 - e * e))
            k.decal(p, m, (a * 1.12 * U, b * 1.12 * U), lambda u, v: mix(tone(ORANGE, len(u)), ORANGED, smoothstep(0.72, 0.95, np.hypot(u, v))), eps=0.0011, rings=5, segs=22)
    # ---- the hair in the grooves
    for i, (x, y, w, L) in enumerate(((524, 310, 98, 34), (598, 316, 72, 34), (682, 356, 46, 36), (756, 436, 22, 36), (760, 580, -22, 34), (530, 540, 262, 36), (590, 530, 215, 34))):
        d = float(np.interp(along([at(x, y, o + 40)])[0], t, R[:, 2])); hairs(g, f"tuft{i}", x, y, d + o, w, (L * 1.2, 29), "root", share=held)
    # ---- the leaves, before and behind
    for i, (x, y, d, h, ti, tu, wy, s) in enumerate(((330, 660, -84, (116, 74, 26), 38, -14, -20, 1), (446, 716, -140, (92, 76, 27), 40, 8, -8, 1), (626, 742, -100, (124, 66, 27), 38, -6, 14, 1), (738, 690, 10, (92, 68, 24), 34, 24, 30, 1),
                                                      (420, 716, 70, (120, 74, 25), 36, 8, -14, -1), (610, 726, 120, (112, 76, 26), 38, -6, 16, -1), (500, 700, -20, (130, 110, 22), 0, 0, 0, 1))):
        pad(g, f"leaf{i}", x, y, d + o, h, ti, tu, way=wy, side=s)

    def skin(P, C0):
        x, y, d = g.on(P); c = np.array(C0); q = F.back(P); hd = inside(np.linalg.norm(q * (0.96, 1, 1.0), axis=1) - 1.03, 0.04); s = along(P); m = line[np.round(s * 10).astype(int)]; v = (P - m) / U
        i = np.round(s * 10).astype(int); G = np.gradient(R[:, :2], axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); g_ = G[i]; out_ = (v @ R_ * g_[:, 1] + v[:, 2] * g_[:, 0]) / r[i]                # out of the curl, 1 at its rim
        f = np.abs((s + 0.5) % 1 - 0.0); f = np.minimum(f, 1 - f)                                                                                    # how near a groove
        w = (1 - hd); c = mix(c, DEEP, w * inside(f - 0.075, 0.05) * (s > 0.4)); c = mix(c, SHEEN, 0.75 * w * inside(np.hypot((f - 0.42) / 0.24, (out_ - 0.74) / 0.14) - 1, 0.45)); c = mix(c, DEEP, 0.55 * w * smoothstep(-0.35, -0.9, out_))
        c = mix(c, SHEEN, 0.75 * hd * inside(np.hypot((q[:, 0] + 0.28) / 0.24, (q[:, 2] - 0.78) / 0.1) - 1, 0.5) * (q[:, 1] < 0.2)); return mix(c, DEEP, 0.6 * hd * smoothstep(-0.6, -0.98, q[:, 2]))
    build(k, skin, voxel=V, smooth=2, band=0.003, wband=0.022)
    spots = [(s, F.way((0.46 * s, -0.87, 0.0)), F.way((0, 0, 1))) for s in (1, -1)]; spots = [(s, steady(k, F.at((0.46 * s, -0.84, 0.02)), n_, u, 0.0014), n_, u) for s, n_, u in spots]; lid, ln = srgb(BLACK), srgb(LINE)
    def lay(state):
        def look(u, v):
            if state == "Fierce":                                             # one eye opened a crack: the arc drawn down to the nose
                c = np.tile(lid, (len(u), 1)); c[(np.abs(u) < 0.84) & (np.abs(v - (0.02 + 0.46 * u)) < 0.19)] = ln; return c
            if state in ("Open", "Shut"):
                c = np.tile(lid, (len(u), 1)); c[(np.abs(u) < 0.88) & (np.abs(v - (0.42 - 0.8 * (1 - u * u))) < 0.19 + 0.05 * (1 - u * u))] = ln; return c
            return eye_look(state, None, lid, ln, line=0.18)(u, v)
        for s, p, n_, u in spots:
            k.decal(p, n_, (0.27 * F.g, 0.21 * F.g), lambda a, b, s=s: look(a * s, b), up=u, eps=0.0013, rings=18, segs=56)
    k.eye_states(lay); k.export(out)


if __name__ == "__main__":
    fluturel(*args())
