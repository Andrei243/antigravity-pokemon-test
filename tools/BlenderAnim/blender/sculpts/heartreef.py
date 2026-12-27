# Heartreef (No. 2370 of our own, Water/Fairy) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heartreef.py -- <the export's Heartreef.glb> <out.glb>
#
# From its own drawing: a plump rose fish, round in front and drawn to a point behind, with a paler face in the shape of a heart,
# great lashed eyes and full lips; winged fins of three feathers, pale at their tips; a tail of two broad ribbons that curl over
# and under; and along its back a reef of branching coral in four pinks, its tips grown into hearts (its own feature), which runs
# down to the tail as a ridge of coral knobs. Its flanks behind the face carry broad soft scales.
# Places are the side view's pixels; the tail's ribbons lie in a plane turned out to +X, broad to both of the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp, vane = _gr.Bird, _gr.ramp, _gr.vane
poly = sibling("voltcourser").poly
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout
ease = sibling("aurelias").ease

ROSE, ROSE2, FACE, LIP, LIP2 = "#CF6590", "#B04B78", "#DC9DB6", "#D0486A", "#A83252"
RIB, RIB2, MINT, INK = "#D893B3", "#B76E95", "#B5D0CC", "#2B1626"
CORALS = ("#A93670", "#C44A7C", "#D9809C", "#D85C78")
S = 0.00085
E, N = unit(0.66, 0.75, 0), unit(0.75, -0.66, 0)


def px(X, Y):
    return np.array([(X - 622) * S, 0.042 + (605 - Y) * S])


def p3(x, X, Y):
    return np.array([x, *px(X, Y)])


BODY = [(566, 405, 66), (590, 402, 100), (625, 398, 116), (668, 396, 100), (712, 393, 72), (752, 391, 44), (792, 392, 20)]
AROUND = 10                                                                     # scales to a row


def rows():
    """The rows of scales, from behind the face to the root of the tail: each one's place along the body and how long its scales are."""
    X, out = 600.0, []
    while X < 772:
        w = 2 * math.pi * np.interp(X, [x for x, _, _ in BODY], [q for _, _, q in BODY]) / AROUND; out.append((X, w)); X += 0.56 * w
    return out


def scaled(P):
    """Each place's share of the scale that lies over it: how far it is inside that scale's free edge (in the scale's own length), 9 where there is none."""
    X = 622 + P[:, 1] / S; z = P[:, 2] - px(0, 1)[1] + (np.interp(X, [x for x, _, _ in BODY], [y for _, y, _ in BODY]) - 1) * S; a = np.arctan2(P[:, 0] / 0.97, z) / (2 * math.pi / AROUND); d = np.full(len(P), 9.0)
    for j, (X0, w) in reversed(list(enumerate(rows()))):                        # the forward scale lies over the one behind it
        h = 0.5 * (j % 2); u = a - h; u = u - np.round(u); v = (X - X0) / w; q = 0.66 - np.hypot(u * 1.12, v); on = (q > 0) & (v > -0.3); d[on] = q[on]
    return d


def add_body(b):
    V, F = tube([p3(0, x, y) for x, y, _ in BODY], [r * S for *_, r in BODY], seg=32, per=7); b.add("body", (V * (0.97, 1, 1), F), ROSE, "body")
    b.add("brow", ell(p3(0, 566, 392), (0.078, 0.052, 0.07)), ROSE, "body")
    b.paint(lambda P: 0.6 * smoothstep(px(0, 440)[1], px(0, 520)[1], P[:, 2]), ROSE2)
    # Broad scales over the flanks and the back, each lined dark along its free edge and a little paler behind it; they fade out toward the face and the tail
    fade = lambda P: smoothstep(622, 652, 622 + P[:, 1] / S) * (1 - smoothstep(730, 756, 622 + P[:, 1] / S))
    b.paint(lambda P: 0.5 * fade(P) * inside(np.abs(scaled(P) - 0.16) - 0.05, 0.05), "#E08CAE")
    b.paint(lambda P: 0.9 * fade(P) * inside(scaled(P) - 0.05, 0.022), "#915277")
    # The face: a heart, its two lobes over the eyes and its dip between them
    O = [(400, 330), (546, 322), (572, 322), (590, 338), (595, 362), (588, 392), (594, 420), (592, 452), (572, 482), (545, 500), (515, 520), (400, 520)]
    b.paint(lambda P: poly(O, px, 0.0035)(P) * inside(P[:, 2] - (px(0, 368)[1] + np.minimum(np.abs(P[:, 0]) * 1.5, 0.06)), 0.0035), FACE)


def add_lips(b):
    c = p3(0, 505, 436)
    b.add("upper", ell(c + (0.0125, 0, 0.0095), (0.0175, 0.0135, 0.0105), rot=(0, 18, 16)), LIP, "body", mirror=True); b.add("lower", ell(c + (0, 0.0, -0.0085), (0.0215, 0.014, 0.0115)), LIP, "body")
    b.add("corner", tube([c + (0.017, 0.003, 0.003), c + (0.034, 0.013, 0.0045)], [0.0075, 0.003], seg=10), LIP, "body", mirror=True)
    line = lambda x: c[2] + 0.0015 - 0.002 * np.cos(np.clip(np.abs(x) / 0.013, 0, 1) * math.pi) + 0.05 * np.clip(np.abs(x) - 0.012, 0, 1)
    b.paint(lambda P: inside(np.abs(P[:, 2] - line(P[:, 0])) - 0.0016, 0.0013), "#7E2140")


def feathered(b, name, root, tip, wide, normal, bone, mirror=True, feathers=3):
    """A winged fin: feathers fanned from one root, each longer than the one under it, rose at the root and mint at the tip."""
    r, t, n = np.array(root, float), np.array(tip, float), unit(*normal); d = t - r; L = np.linalg.norm(d); d = d / L; s = unit(*np.cross(n, d))
    for i in range(feathers):
        g = i / max(feathers - 1, 1); k = 1 - 0.36 * g; q = [r + s * wide * (0.15 + 0.35 * g), r + d * L * k * 0.42 + s * wide * (0.25 + 0.95 * g), r + d * L * k * 0.8 + s * wide * (0.12 + 0.95 * g), r + d * L * k + s * wide * (-0.05 + 0.7 * g)]
        P = spline(q, n=18); u = np.linspace(0, 1, 18); W = wide * np.interp(u, [0, 0.25, 0.6, 0.86, 1], [0.35, 0.58, 0.55, 0.32, 0.03]); sh, f, a, _ = vane(P + n * 0.0026 * (feathers - i), W, W, n, 0.0085)
        b.add(f"{name}{i}", sh, None, bone, tint=ramp(f, [(0, RIB), (0.3, "#DDA3BC"), (0.68, MINT), (1, "#C4DAD4")]) * (1 - 0.12 * np.abs(a))[:, None], fuse=False, mirror=mirror, surface="skin")


def ribboned(b, name, P, wide, bone):
    """A broad ribbon of the tail with two furrows down it, curling at its end."""
    o = p3(0, 792, 392); L = spline([o + E * (x - 792) * S + np.array([0, 0, (392 - y) * S]) + N * n for x, y, n in P], n=44); t = np.linspace(0, 1, 44); W = np.interp(t, np.linspace(0, 1, len(wide)), wide) * S; m = 11
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(N, T); u = np.linspace(-1, 1, m); h = 0.0062 * (0.35 + 0.65 * np.sqrt(1 - u ** 2)) * (1 - 0.25 * np.exp(-((np.abs(u) - 0.36) / 0.14) ** 2)); bow = 0.35 * (1 - u ** 2)
    top = L[:, None] + A[:, None] * (W[:, None] * u)[..., None] + N * (h + bow * W[:, None])[..., None]; low = L[:, None] + A[:, None] * (W[:, None] * u)[..., None] + N * (-h + bow * W[:, None])[..., None]
    V = np.concatenate([top, low[:, ::-1]], 1); c = 2 * m; V = V.reshape(-1, 3); F = [[i * c + j, i * c + (j + 1) % c, i * c + c + (j + 1) % c, i * c + c + j] for i in range(43) for j in range(c)] + [list(range(c))[::-1], [43 * c + j for j in range(c)]]
    U = np.tile(np.concatenate([u, u[::-1]]), 44); tt = np.repeat(t, c); C = ramp(tt, [(0, ROSE), (0.12, RIB), (0.7, RIB), (1, "#E0AFC4")]) * (1 - 0.2 * np.exp(-((np.abs(U) - 0.36) / 0.12) ** 2) + 0.06 * np.exp(-(U / 0.2) ** 2))[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="skin")


def add_fins(b):
    feathered(b, "wing", p3(0.094, 606, 446), p3(0.15, 700, 338), 0.028, (0.9, -0.42, 0.05), "body")
    feathered(b, "belly", p3(0.05, 590, 490), p3(0.098, 684, 598), 0.021, (0.72, -0.5, 0.45), "body")
    feathered(b, "rear", p3(0.022, 684, 466), p3(0.082, 722, 560), 0.021, (0.12, -1.0, 0.3), "body", feathers=2)                 # under the belly, never through the flank
    ribboned(b, "tailup", [(782, 390, 0), (836, 368, 0), (868, 318, 0.004), (896, 274, 0.008), (932, 264, 0.012), (954, 292, 0.014), (940, 340, 0.014)], [13, 32, 41, 38, 26, 18, 1.2], "tail")
    ribboned(b, "taillow", [(782, 396, 0), (832, 420, 0), (866, 466, 0.004), (898, 504, 0.008), (934, 504, 0.012), (954, 474, 0.014), (956, 440, 0.014)], [13, 32, 40, 32, 22, 15, 1.2], "tail")


def add_reef(b):
    """The reef, a mesh of its own: stalks that fork, round at their ends, the tallest of them ending in hearts."""
    r = np.random.RandomState(5); n = [0]
    def heart(p, up, size, c, f):
        a = unit(*np.cross(up, f)); up = unit(*up)
        for s in (1, -1):
            b.add(f"h{n[0]}", tube([p + a * s * size * 0.72 + up * size * 0.5, p + a * s * size * 0.34 - up * size * 0.25, p - up * size * 0.95], [size * 0.62, size * 0.5, size * 0.12], seg=14), c, "body"); n[0] += 1
    def twig(p, q, w, c):
        m = (np.asarray(p) + q) / 2 + r.uniform(-0.12, 0.12, 3) * np.linalg.norm(np.asarray(q) - p) * 0.6; b.add(f"t{n[0]}", tube([p, m, q], [w * 1.12, w * 0.92, w], seg=10, per=4), c, "body"); n[0] += 1
    #     x, X, foot Y, top Y, lean (x, y), stalk, colour, heart size, forks
    for x, X, Y, Z, lx, ly, w, c, hs, fk in ((0.0, 620, 300, 206, 0.0, 0.0, 9.5, 0, 0.0185, 3), (0.026, 664, 300, 212, 0.012, 0.014, 8, 1, 0.0155, 2), (-0.03, 660, 300, 214, -0.014, 0.012, 8, 0, 0.0155, 2), (0.004, 696, 302, 218, 0.002, 0.012, 8.5, 1, 0.0165, 2),
                                             (0.032, 588, 306, 244, 0.018, -0.006, 7.5, 2, 0.0165, 2), (-0.03, 578, 308, 226, -0.014, -0.012, 7.5, 0, 0.0, 3), (0.004, 556, 318, 258, 0.0, -0.014, 7.5, 3, 0.0145, 2), (-0.036, 546, 332, 252, -0.01, -0.02, 6.5, 2, 0.0, 3), (0.04, 548, 330, 262, 0.014, -0.018, 6.5, 2, 0.0, 3),
                                             (0.03, 716, 322, 258, 0.02, 0.014, 7, 2, 0.014, 2), (-0.022, 728, 326, 262, -0.016, 0.016, 7, 3, 0.013, 2), (0.008, 744, 336, 278, 0.006, 0.018, 7, 1, 0.0135, 2), (0.0, 768, 358, 318, 0.004, 0.018, 6, 1, 0.0, 3)):
        p, q = p3(x, X, Y + 6), p3(x + lx, X, Z) + (0, ly, 0); d = q - p; L = np.linalg.norm(d); d = d / L; f = unit(0.5, -0.82, 0.1); a = unit(*np.cross(d, f)); col = CORALS[c]; w *= S
        e = p + d * L * (0.74 if hs else 0.66); twig(p, e, w, col)
        for j in range(fk):
            s = 1 if j % 2 else -1; t = 0.36 + 0.2 * j; o = p + d * L * t; m = o + a * s * L * 0.22 + d * L * 0.1; twig(o, m, w * 0.8, col); twig(m, m + d * L * (0.24 - 0.03 * j) + a * s * L * 0.05, w * 0.76, col)
        if hs:
            heart(q, d + a * r.uniform(-0.12, 0.12), hs, col, f)
        else:
            twig(e, q + a * L * 0.12, w * 0.84, col)
    # the ridge: knobs of coral down the spine from the reef to the tail, each less than the one before
    for i, (X, Y, g) in enumerate(((690, 296, 0.021), (714, 310, 0.0195), (737, 327, 0.0176), (757, 344, 0.0155), (775, 360, 0.0133), (790, 374, 0.011))):
        for s in (1, -1):
            b.add(f"knob{i}{s}", ell(p3(0.55 * g * s, X, Y - 4), (g * 0.72, g * 0.86, g), rot=(-38, 16 * s, 0)), CORALS[i % 2], "body")
    b.add("bed", tube([p3(0, 548, 332), p3(0, 585, 308), p3(0, 640, 294), p3(0, 700, 312), p3(0, 752, 346), p3(0, 792, 380)], np.array([12, 20, 24, 21, 16, 9]) * S, seg=16), "#AE3C74", "body")


OVAL = [(math.cos(a) * (1.0 if math.cos(a) < 0 else 1.04), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def look(u, v):
    """A great soft eye: plum above, grey-lilac below, two lights."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#E8DDE4"), (len(u), 1)); q = np.hypot((u + 0.1) / 0.78, (v - 0.02) / 0.94); m = q < 1
    c[m] = ramp((v[m] + 1) / 2, [(0, "#A897B6"), (0.45, "#6E587E"), (1, "#352139")]); c[q < 0.46] = srgb(INK); c[np.hypot(u + 0.34, v - 0.38) < 0.24] = srgb("#FFFFFF"); c[np.hypot(u - 0.12, v + 0.42) < 0.11] = srgb("#EADFF2")
    return c


def heartreef(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tree = b.skin(0.0042, 5); n = unit(0.72, -0.69, 0.08); e = p3(0.062, 533, 388)
    # A lid's dark line over each eye that runs out into two lashes, and two flecks of light on each cheek
    for s in (1, -1):
        d = n * (s, 1, 1); x = unit(*np.cross((0, 0, 1.0), d)) * s; y = np.array([0, 0, 1.0])
        def at(u, v, l):
            P = []
            for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                o = e * (s, 1, 1) + x * a + y * c; q = tree.ray_cast(Vector(o + d * 0.15), Vector(-d)); P.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else o)
            return np.array(P)
        a = np.linspace(math.radians(168), math.radians(24), 13); I = [(math.cos(q) * 0.0245, math.sin(q) * 0.0235) for q in a]; O = [(math.cos(q) * 0.0275, math.sin(q) * 0.0245 + 0.0035 * math.sin(q)) for q in a[::-1]]
        b.add(f"lash{s}", cutout(at, I + [(0.036, 0.0125), (0.0315, 0.0155), (0.0365, 0.0225), (0.0285, 0.0195)] + O[1:], 0.0052, 0.007, 0.006), INK, "body", fuse=False)
        for j, (u, v, r) in enumerate(((0.036, 0.0, 0.0032), (0.014, -0.0315, 0.0036))):
            q = np.linspace(0, 2 * math.pi, 10, endpoint=False); b.add(f"fleck{s}{j}", cutout(at, list(zip(u + np.cos(q) * r * 1.3, v + np.sin(q) * r)), 0.002, 0.005, 0.01), "#EBC8D6", "body", fuse=False)
    add_fins(b); ease(b.build(voxel=0.0042, smooth=5, band=0.004), {"tail": 0.55})           # its joint lies far forward: the whole tail swings half as far
    add_lips(b); b.build(voxel=0.0026, smooth=4, band=0.003, name="lips"); add_reef(b); b.build(voxel=0.003, smooth=2, band=0.003, name="reef")
    eyes5(b, k.name, [(e * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.0245, 0.0235), OVAL, look, FACE, INK, rim=INK, rimwide=1.07, cut=(0.35, 0.4), lw=0.16, bone="body")
    k.export(out)


if __name__ == "__main__":
    heartreef(*args())
