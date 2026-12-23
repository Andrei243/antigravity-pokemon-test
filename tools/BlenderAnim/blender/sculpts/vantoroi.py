# Vantoroi, the howling whirlwind (Carpathia No. 10114), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vantoroi.py -- <the export's Vantoroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10114-Vantoroi.jpg) and its brief (CP-dex-2b-mountains-more.md, "114.
# Vantoroi: the howling whirlwind"): a tall funnel of pale grey air, its mouth tilted toward whoever meets it, a heavy rolled rim
# round a hollow that runs down in a spiral; under the rim two narrow lit eyes beneath brows of wind; then ring on thin ring,
# none of them level and none quite closed, narrowing and swinging to one side down to a bent point; four streamers of cloud
# that curl up at their ends for arms, and green leaves going round with it.
#
# Air, swirls and leaves are vantulet.py's, the lit eyes bradonor.py's. The pale rings of its howl are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v = sibling("vantulet"); b = sibling("bradonor")
m, mix, ramp, noise, RIGHT, NEAR = v.m, v.mix, v.ramp, v.noise, v.RIGHT, v.NEAR

LIGHT, AIR, SHADE, DEEP, NIGHT = "#D2DEE3", "#A3B5C0", "#728B9A", "#4F6777", "#3A4D5B"
FACE = "#475E6D"
at = v.View(530, 958, 0.00118, 0.123); UP = np.array((0, 0, 1.0))

# the funnel's line: the picture's middle of each ring, half its breadth there, how near
LINE = [((508, 262), 208, 0.0), ((520, 320), 206, 0.0), ((528, 385), 198, 0.0), ((548, 450), 172, 0.0), ((558, 515), 130, 0.0), ((535, 585), 120, 0.0), ((498, 650), 106, 0.0), ((470, 710), 92, 0.0), ((464, 770), 80, 0.0), ((482, 826), 62, 0.0), ((512, 872), 42, 0.0), ((543, 912), 22, 0.0), ((540, 952), 4, 0.0)]
CEN = np.array([at(x, y, d) for (x, y), _, d in LINE]); RAD = np.array([r * at.k for _, r, _ in LINE])
AXIS = unit(*(NEAR * 0.42 + RIGHT * 0.12 + UP * 0.9))                                       # the mouth's tilt


# an almond, sharp at both ends, its outer end lifted by nineteen degrees (in halves of its breadth and height)
ALMOND = [(math.cos(0.33) * x - math.sin(0.33) * y * 0.517, (math.sin(0.33) * x / 0.517 + math.cos(0.33) * y)) for x, y in ((-1, 0), (-0.55, -0.62), (0.05, -0.9), (0.62, -0.62), (1, 0.08), (0.5, 0.48), (0, 0.56), (-0.55, 0.38))]


NOD = {"head": 0.2, "body": 0.25, "root": 0.55}


def held(P):
    """The rim and the face go with the head, but only about half as far, or the rim comes down over the eyes; the middle goes
    with the body and the point with the tail. From the eyes up all of it has one share, which the eyes and brows have too."""
    h, t = smoothstep(0.6, 0.735, P[:, 2]), smoothstep(0.56, 0.36, P[:, 2]); return {"head": h * NOD["head"], "root": h * NOD["root"], "tail": t, "body": 1 - t - h * (1 - NOD["body"])}


def smooth(ob, parts, at):
    """The shares of the pieces laid on the skin as they were reckoned: the kit's tint rounds them to twentieths, which shows
    as steps along a streamer that swings."""
    for p in parts:
        if p.get("share"):
            for bone, q in p["share"](p["V"]).items():
                for i, x in enumerate(np.asarray(q, float).tolist()):
                    if x > 0.004: ob.vertex_groups[bone].add([at + i], x, "REPLACE")
                    else: ob.vertex_groups[bone].remove([at + i])
        at += len(p["V"])


def lean():
    """The eyes in every state on the shares of the face under them."""
    for o in bpy.data.objects:
        if o.name.startswith("eyes."):
            for bone, share in NOD.items(): o.vertex_groups[bone].add(list(range(len(o.data.vertices))), share, "REPLACE")


def funnel():
    """The rim rolled over, the hollow with its spiral, and the outside down to the point, as one dense skin."""
    nu, V, C = 96, [], []; a = np.linspace(0, 2 * math.pi, nu, endpoint=False); x = unit(*np.cross(AXIS, NEAR)); y = np.cross(AXIS, x); c0 = CEN[0]; R = RAD[0]; o = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    for p in np.linspace(0, 1, 46)[:-1]:                                                            # inside: from the middle of the hollow out to the rim
        s = p * 2.6 - a / (2 * math.pi); g = np.cos(2 * math.pi * s) * min(1.0, 3 * p) * (1 - p ** 6)
        V.append(c0 + o * R * 0.9 * p + AXIS * (-R * 0.52 * (1 - p ** 2.6) + R * 0.1 * g[:, None])); C.append(mix(ramp(0.5 + 0.5 * g, [(0, NIGHT), (0.3, DEEP), (0.7, SHADE), (1.0, AIR)]), LIGHT, np.full(nu, 0.75 * p ** 5)))
    for t in np.linspace(math.pi, -0.35 * math.pi, 14):                                             # the rim, a roll of air
        q = R * 0.115; V.append(c0 + o * (R * 0.985 + q * math.cos(t)) + AXIS * (q * 1.15 * math.sin(t))); C.append(ramp(np.full(nu, math.sin(t)), [(-1, SHADE), (-0.2, AIR), (0.5, LIGHT), (1, LIGHT)]))
    L, r = spline(CEN, per=6)[4:], np.interp(np.linspace(0, len(RAD) - 1, (len(RAD) - 1) * 6 + 1), np.arange(len(RAD)), RAD)[4:]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, (p, q) in enumerate(zip(L, r)):                                                          # outside, narrower than the rings that go round it
        g = smoothstep(9, 0, np.array([i]))[0]; ax = unit(*(-T[i] * (1 - g) + AXIS * g)); X = unit(*np.cross(ax, NEAR)); Y = np.cross(ax, X); s = np.sin(0.9 * i + a * 1.0); u = (i + 4) / 6
        o = np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y; f = smoothstep(0.1, 0.45, o @ NEAR) * smoothstep(0.7, 1.05, np.array([u]))[0] * smoothstep(2.95, 2.6, np.array([u]))[0]; s = s * (1 - f)       # the face: a smooth dark band under the rim
        V.append(p + o * (q * (0.955 - 0.025 * s))[:, None]); C.append(mix(mix(ramp(0.5 + 0.5 * s, [(0, AIR), (0.6, SHADE), (1, DEEP)]), DEEP, np.full(nu, 0.25 * smoothstep(20, 40, np.array([i]))[0])), FACE, f * 0.9))
    V = np.vstack(V); n = len(V) // nu; F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(n - 1) for j in range(nu)]; F += [list(range(nu))[::-1], [(n - 1) * nu + j for j in range(nu)]]
    return outward((V, F)), np.vstack(C)


def add_rings(k):
    """Ring on thin ring: each a band of air that goes once round or a little more, thick before and drawn out at both ends."""
    rs = np.random.RandomState(114); S, C = [], []; m_ = len(LINE); behind = [(0.75, 2.3), (1.15, 2.5), (1.55, 2.2), (1.95, 2.6), (2.25, 2.4)]; f = 3.0 + np.r_[0, np.cumsum(rs.uniform(0.36, 0.62, 40))]; f = f[f < m_ - 2.2]
    for i, u in enumerate(np.r_[[x for x, _ in behind], f]):
        c = np.array([np.interp(u, range(m_), CEN[:, j]) for j in range(3)]); r = np.interp(u, range(m_), RAD); d = np.array([np.interp(min(u + 0.4, m_ - 1), range(m_), CEN[:, j]) - np.interp(u - 0.4, range(m_), CEN[:, j]) for j in range(3)])
        ax = unit(*(unit(*-d) * 0.55 + UP * 0.6 + NEAR * rs.uniform(0.05, 0.3) + RIGHT * rs.uniform(-0.2, 0.2) + (AXIS * 0.6 if u < 3.0 else 0))); X = unit(*np.cross(ax, NEAR)); Y = np.cross(ax, X)
        a0 = rs.uniform(0, 2 * math.pi); turn = 2 * math.pi * rs.uniform(1.02, 1.22); n = 13; e = np.linspace(0, 1, n); th = a0 + turn * e; g = np.sin(math.pi * e) ** 0.45
        if i < len(behind):                                                                         # round the back of the rim, dying away on the cheeks: nothing crosses the eyes
            w_ = behind[i][1]; mid = math.pi + math.atan2(NEAR @ Y, NEAR @ X) + rs.uniform(-0.25, 0.25); th = mid + w_ * (2 * e - 1) * 0.78
        q = r * (0.965 + (0.1 if i % 4 == 0 else 0.02) * rs.uniform(0.5, 1)) + r * rs.uniform(0.15, 0.5) * (i >= len(behind)) * np.maximum(0, (e - 0.8) / 0.2) ** 1.6; o = np.cos(th)[:, None] * X + np.sin(th)[:, None] * Y

        P = c + o * q[:, None] - ax * (r * 0.16 * (e - 0.5))[:, None]; hb = (0.017 + 0.085 * r) * rs.uniform(0.8, 1.25) * g; s_, t, cc, ss = v.sweep(P, o + ax * 0.25, hb, np.minimum(0.4 * hb + 0.0015, 0.0105), n=int(34 + 90 * r), seg=8, sq=1.8)
        up = 1.0 if np.cross(P[1] - P[0], o[0]) @ ax > 0 else -1.0; S.append(s_); C.append(v.airy(t, cc, ss, up=up, light=LIGHT, air=AIR, shade=SHADE, deep=DEEP, lines=0.0))
    V, F = m.join(S); m.tint(k, "rings", (V, F), np.vstack(C), "body", share=held, surface="leaf")


def add_streamers(k):
    for nm, line, r in (("armL", [(398, 446, 0.085), (355, 488, 0.13), (285, 515, 0.12), (200, 552, 0.1), (138, 610, 0.09), (138, 680, 0.09), (185, 712, 0.09), (222, 688, 0.09), (212, 660, 0.09), (196, 672, 0.09)], [0.01, 0.02, 0.026, 0.033, 0.042, 0.042, 0.031, 0.021, 0.013, 0.006]),
                        ("armL", [(420, 466, 0.11), (395, 528, 0.16), (330, 570, 0.15), (270, 602, 0.14), (268, 636, 0.14), (292, 640, 0.14), (292, 624, 0.14)], [0.007, 0.014, 0.017, 0.018, 0.015, 0.01, 0.005]),
                        ("armR", [(600, 455, 0.17), (680, 420, 0.17), (760, 390, 0.12), (838, 345, 0.08), (892, 270, 0.06), (912, 190, 0.05), (888, 122, 0.05), (836, 116, 0.05), (818, 155, 0.05), (842, 172, 0.05), (850, 152, 0.05)], [0.007, 0.02, 0.029, 0.041, 0.037, 0.033, 0.029, 0.025, 0.02, 0.013, 0.006]),
                        ("armR", [(672, 440, 0.1), (725, 482, 0.12), (800, 500, 0.12), (872, 520, 0.12), (892, 565, 0.12), (862, 598, 0.12), (828, 588, 0.12), (832, 568, 0.12)], [0.009, 0.017, 0.022, 0.033, 0.036, 0.028, 0.016, 0.006])):
        S, u, c, s = v.swirl(at, line, r, n=74, seg=12); up = -1.0 if nm == "armL" else 1.0; C = ramp((c * up + 1) / 2, [(0, SHADE), (0.35, AIR), (0.72, LIGHT), (1, LIGHT)]); C = mix(C, SHADE, smoothstep(0.3, 0.12, np.abs(np.sin(3 * c + 4 * u))) * smoothstep(0.06, 0.2, u) * smoothstep(0.95, 0.75, u) * 0.6)
        m.tint(k, f"stream{len(k.parts)}", S, C, nm, surface="leaf", share=lambda P, nm=nm, g=smoothstep(0.02, 0.5, np.asarray(u, float)): {nm: g, **{b_: q * (1 - g) for b_, q in held(P).items()}})       # rooted in the funnel, the arm's swing coming on slowly along it


def add_leaves(k):
    for x0, y0, x1, y1, d, f, wd, bone in ((168, 372, 236, 450, 0.1, (0.3, 1, 0.2), 0.062, "body"), (308, 715, 372, 822, 0.12, (0.2, 1, 0.3), 0.07, "tail"), (738, 692, 628, 788, 0.1, (-0.2, 1, 0.4), 0.075, "tail"), (716, 545, 668, 645, 0.17, (-0.3, 1, 0.1), 0.056, "body"), (790, 250, 762, 336, 0.02, (0.3, 1, 0.1), 0.05, "body"), (616, 478, 556, 502, 0.215, (0, 1, 0.5), 0.042, "body"),
                                           (360, 560, 300, 640, -0.2, (0.2, -1, 0.2), 0.066, "body"), (700, 330, 760, 420, -0.22, (0.2, -1, 0.2), 0.066, "body"), (600, 720, 660, 640, -0.14, (0.2, -1, 0.2), 0.06, "tail")):
        S, C = v.leaf(at(x0, y0, d), at(x1, y1, d + 0.03), RIGHT * f[0] + NEAR * f[1] + UP * f[2], wd, bend=0.12, stem=0.22, turn=0.08, nv=11, nu=7); m.tint(k, f"leaf{x0}", S, C, bone, surface="leaf")


def vantoroi(src, out):
    k = Kit(src, coat="leaf")
    S, C = funnel(); k.add("funnel", S, AIR, "body"); add_rings(k); add_streamers(k); add_leaves(k)
    def weigh(P, W, bi):
        W = np.zeros_like(W)
        for n, g in held(P).items(): W[:, bi[n]] = g
        return W
    loose = [p for p in k.parts if not p["fuse"]]; k.weigh = weigh; ob = m.build(k, v.look(S[0], C), voxel=0.0118, smooth=1); smooth(ob, loose, len(k.surfaces[k.name][0]))
    # the eyes, lit, under two brows of wind that run off outward
    c = np.array([np.interp(1.75, range(len(LINE)), CEN[:, j]) for j in range(3)]); place = lambda x, y: (at(x, y, 0.22), unit(*((at(x, y, 0.22) - c) * (1, 1, 0.3))))
    q = {1: place(540, 392), -1: place(406, 400)}
    P_, F_, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P_.tolist(), F_)
    def on(x, y, up): h = T.find_nearest(Vector(at(x, y, 0.3))); return np.array(h[0]) + NEAR * up
    for s, line in ((1, [(480, 386), (506, 369), (546, 354), (597, 347), (650, 351)]), (-1, [(462, 392), (440, 377), (404, 364), (362, 356), (324, 349)])):
        n = len(line); S, u, c_, s_ = v.sweep([on(x, y, 0.012 + 0.012 * i / n) for i, (x, y) in enumerate(line)], [NEAR + UP * 0.35] * n, [0.012, 0.017, 0.018, 0.013, 0.002], [0.013, 0.02, 0.02, 0.013, 0.002], n=34, seg=10); m.tint(k, f"brow{s}", S, ramp((outward(S)[0] @ UP - S[0] @ UP + c_ * (1 if s < 0 else -1) + 1) / 2, [(0, AIR), (0.6, LIGHT), (1, LIGHT)]), "head", share=held, surface="leaf")
    m.build(k, name="brows")
    b.lights(k, [(s, p, n) for s, (p, n) in q.items()], (0.058, 0.03), ALMOND, "#9DEFFA", "#38C4DC", "#5B7484", "#33454F", cut=(0.16, 0.66), deep=0.012, up=UP + RIGHT * 0.1, rim="#1E2D38")
    lean(); k.export(out)


if __name__ == "__main__":
    vantoroi(*args())
