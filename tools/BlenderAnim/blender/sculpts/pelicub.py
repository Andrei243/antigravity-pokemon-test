# Pelicub, the pelican chick (Carpathia No. 10007, the Water starter), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py), with the feathers of the birds' frame (acvilet.py) and Cocosel's Picture (cocosel.py):
#   blender --background --factory-startup --python sculpts/pelicub.py -- <the export's Pelicub.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10007-Pelicub.jpg) and its brief (CP-dex-1, "7. Pelicub: the Water
# starter"): a round chick, one smooth soft shape, white with a breath of blue in it and blue-grey underneath, its down seen
# only along its edge; a head as wide as its body is long, two round black eyes, and a pale yellow bill far too big for it, broad and
# blunt with a hooked nail at its end, from which a great soft pouch hangs down over its breast; stubby wings, a tuft of a
# tail and big orange webbed feet.
#
# The pelicans' frame is here (pelireed.py and buciumbill.py take it through sibling("pelicub")): bag (a form through
# sections along a bill, with bands of colour whose edges are its own rings), bill, lip, webfoot, tuft.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, gl, Fur, look, plume, mix = C.av, C.m, C.gl, C.Fur, C.look, C.plume, C.mix
Picture, Fold = C.Picture, C.Fold
ROUND, LEAF, FINGER, UP = C.ROUND, C.LEAF, C.FINGER, C.UP
WISP = ((0, 0.42), (0.15, 0.8), (0.36, 1), (0.6, 0.82), (0.8, 0.5), (0.93, 0.2), (1, 0.02))


# ==== the pelicans' frame =======================================================================================================
def I(*q):
    """Places of a picture whose bird faces left, turned round to face right as Picture has it."""
    return [(1024 - a, b) for a, b in q]


def bag(rows, seg=36, per=6, sq=2.2, sqt=None, cuts=(), skew=0.0, sag=0.0):
    """
    A closed form through sections along a bill: rows of (y, z, half its breadth, how far it reaches down, how far up).
    Gives the shape and for each of its points t (0 at its root to 1 at its end), how far round it is (-1 at the bottom to 1
    at the top) and how far out (-1 to 1). sq, sqt: how square a section is (2 is round), its upper half by sqt. cuts: places t where a ring stands on each side of an edge of colour. skew: how
    far a point is pushed on for each pixel it hangs, so that the bands run aslant; sag: how much they bow.
    """
    A = np.array(rows, float); K = np.concatenate([[0], np.cumsum(np.maximum(1, np.linalg.norm(np.diff(A[:, :2], axis=0), axis=1)))]); K /= K[-1]; g = np.linspace(0, 1, 121)
    M = np.gradient(A, K, axis=0); j = np.clip(np.searchsorted(K, g, side="right") - 1, 0, len(K) - 2); h = K[j + 1] - K[j]; q = ((g - K[j]) / h)[:, None]; h = h[:, None]      # one curve through every column
    R = (2 * q ** 3 - 3 * q ** 2 + 1) * A[j] + (q ** 3 - 2 * q ** 2 + q) * h * M[j] + (3 * q ** 2 - 2 * q ** 3) * A[j + 1] + (q ** 3 - q ** 2) * h * M[j + 1]
    t = np.unique(np.round(np.concatenate([np.linspace(0, 1, per * (len(rows) - 1) + 1), [c + e for c in cuts for e in (-0.002, 0.002)]]), 5))
    f = lambda c: np.interp(t, g, R[:, c]); Y, Zc, wd, lo, hi = f(0), f(1), np.maximum(f(2), 0.5), np.maximum(f(3), 0.5), np.maximum(f(4), 0.5)
    th = np.linspace(0, math.tau, seg, endpoint=False); c, s = np.cos(th), np.sin(th); top = s > 0; c, s = np.sign(c) * np.abs(c) ** (2 / np.where(top, sqt or sq, sq)), np.sign(s) * np.abs(s) ** (2 / np.where(top, sqt or sq, sq))
    V, T, B, O = [], [], [], []
    for i in range(len(t)):
        for e in ((0.45, 0.8) if i == 0 else ()) + (1.0,) + ((0.8, 0.45) if i == len(t) - 1 else ()):
            z = np.where(s > 0, hi[i], lo[i]) * s * e; hang = np.maximum(-z, 0); y = Y[i] - skew * hang + sag * hang * (np.abs(c) ** 2)
            y = y + (1 - e) * (6 if i == 0 else -6); V.append(np.stack([c * wd[i] * e, y, Zc[i] + z], 1)); T.append(np.full(seg, t[i])); B.append(s); O.append(c)
    n = len(V); V = np.vstack(V + [[[0, Y[0] + 5, Zc[0]]], [[0, Y[-1] - 5, Zc[-1]]]]); T, B, O = (np.concatenate(q + [[a, b]]) for q, a, b in ((T, 0, 1), (B, 0, 0), (O, 0, 0)))
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((V, F)), T, B, O


def bill(H, k, rows, stops, low=0.25, name="bill", bone="head", dark="#B89C5C", **kw):
    """The upper half of a bill: colours along it, darker toward its under edge."""
    (V, F), t, b, o = bag(rows, **{**dict(seg=28, per=5, sq=2.3), **kw})
    m.tint(k, name, outward(H.put((V, F))), mix(m.ramp(t, stops), dark, low * smoothstep(0.1, -0.9, b)), bone, surface="shell")


def lip(H, k, name, line, r, colour, bone="head"):
    """The line of the mouth along both edges of the bill, drawn up at its corner into a smile."""
    for s in (1, -1):
        k.add(f"{name}{s}", outward(H.put(tube([(x * s, y, z) for x, y, z in line], [r * q for q in np.interp(np.linspace(0, 1, len(line)), (0, 0.2, 0.8, 1), (0.7, 1, 1, 0.5))], seg=8, per=5))), colour, bone, fuse=False, surface="shell")


def webfoot(d, name, side, ankle, turn, L, h, colour, dark, lit, top=None, r=20, spread=33, u=1.0, scallop=0.17):
    """A broad webbed foot in one skin: three toes that stand out as ridges, the web sunk between them, its edge scalloped;
    ankle is the place on the ground under the leg, top the place its short leg comes out of the down. Sizes in pixels of u."""
    b = f"leg{side}"; a0 = np.array(ankle, float); L, h, r = L * u, h * u, r * u; K = math.radians(turn); W = math.radians(spread)
    o = np.array([math.sin(K), -math.cos(K), 0]) * -0.1 * L
    def at(q, v):
        a = (q * 2 - 1) * 1.16; c = np.clip(np.abs(a), 0, 1.0); toe = np.abs(np.cos(math.pi * np.clip(a, -1, 1))) ** 1.3 * (np.abs(a) <= 1.0) + (np.abs(a) > 1.0) * np.exp(-((np.abs(a) - 1) / 0.1) ** 2)
        R = L * (1 - scallop * (1 - toe)) * (1 - 0.05 * c); ang = a * W + K; v_ = v ** 0.9
        z = 0.012 * L + h * (1 - v_) ** 1.7 + (0.055 * L * toe ** 2.2 * np.sin(np.pi * np.clip(v * 0.86 + 0.12, 0, 1)) ** 0.6)
        e = np.stack([np.sin(ang), -np.cos(ang), np.zeros_like(ang)], -1); o = np.array([math.sin(K), -math.cos(K), 0]) * -0.1 * L
        return a0 + o + e * (R * (v_ * 0.96 + 0.04))[..., None] + np.stack([z * 0, z * 0, z], -1)
    nu, nv = 43, 10; V, F = sheet(at, nu, nv, 0.045 * L); V = np.asarray(V); V[:, 2] = np.maximum(V[:, 2], 0.0)
    q = np.repeat(np.linspace(0, 1, nu), nv); v = np.tile(np.linspace(0, 1, nv), nu); a = (q * 2 - 1) * 1.16; toe = np.abs(np.cos(math.pi * np.clip(a, -1, 1)))
    col = mix(m.ramp(toe, [(0, dark), (0.45, colour), (1, lit)]), colour, 0.6 * (v < 0.25)); col = np.vstack([col, np.tile(srgb(dark), (len(col), 1))])
    d.add(name + "foot" + side, outward((V, F)), None, b, tint=col, surface="skin")
    if top is not None:
        t = np.array(top, float); d.add(name + "heel" + side, ell(a0 - o * 0.9 + UP * h * 0.52, np.array([1.02 * r, 0.12 * L, h * 0.52]), rot=(0, 0, turn)), colour, b, fuse=False, surface="skin"); d.add(name + "shin" + side, outward(tube([t, (t + a0) / 2 + UP * h * 0.3, a0 - o * 0.7 + UP * h * 0.8], [r, r * 0.9, r * 1.0], seg=14, per=5)), colour, b, fuse=False, surface="skin")


def tuft(F, p, d, L, r, lift=0.22, f=0.62):
    """A soft pointed tuft of down to be fused with the skin, so that it has no root to show: it rises out of the surface
    near p, lies along d and lifts at its point. L how long, r half how broad at its root."""
    q, n = F.near(p); d = unit(*d); d = unit(*(d - n * (d @ n))); q1, n1 = F.near(q + d * L * 0.4)
    P = [q - n * r * 0.75 - d * r * 0.6, q + d * L * 0.12 - n * r * 0.12, q1 + n1 * r * 0.12, q1 + d * L * 0.36 + n1 * L * lift * 0.6, q1 + d * L * 0.62 + n1 * L * lift]
    return outward(m.tress(P, [r * 0.95, r, r * 0.9, r * 0.54, r * 0.1], n, f=f, seg=14, per=5)[0])


# ==== Pelicub ===================================================================================================================
DOWN, DOWNLT, DOWNDK, LOW = "#DCF3F4", "#E6F6F6", "#C3DFE3", "#A6C8CF"
BILL, BILLLT, BILLDK, POUCH, POUCHDK, LINE = "#EFDC9E", "#F7E9B8", "#CDB577", "#F0DC98", "#C9B079", "#8A7444"
FOOT, FOOTDK, FOOTLT, INK = "#EE9850", "#CB7A3C", "#F8AC66", "#0E1013"
U, X0, GROUND, YAW = 0.00077, 470, 880, 8


def trunk(p):
    p.ball("body", 1024 - 580, 612, (206, 214, 168), DOWN, "body", rot=(-4, 0, 0))
    p.ball("breast", 1024 - 520, 640, (170, 150, 138), DOWN, "body")
    p.ball("rump", 1024 - 706, 572, (112, 108, 88), DOWN, "tail", rot=(30, 0, 0))
    p.d.add("neck", tube([p.at(*q) for q in I((566, 520), (556, 440), (550, 380))], [146 * p.u, 130 * p.u, 130 * p.u]), DOWN, "head")
    p.d.add("neckroot", tube([p.at(*q) for q in I((566, 540), (558, 480))], [150 * p.u, 134 * p.u]), DOWN, "body")
    for s, b in ((1, "R"), (-1, "L")):
        p.d.add(f"thigh{b}", ell(np.array([92 * s, 0, 0]) * p.u + p.at(X0, 742), np.array([60, 62, 44]) * p.u), LOW, f"leg{b}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 543, 312)), 4, 12, p.u)
    k.add("skull", H.put(ell((0, 4, 0), (163, 164, 154))), DOWN, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", H.put(ell((70 * s, -58, -62), (92, 94, 84))), DOWN, "head")
    B = [(-92, -30, 134, 18, 20), (-140, -34, 118, 22, 46), (-185, -38, 92, 24, 50), (-250, -52, 70, 24, 38), (-330, -72, 58, 26, 34), (-405, -92, 57, 34, 36), (-450, -106, 52, 46, 34), (-480, -114, 38, 40, 26)]
    bill(H, k, B, [(0, BILLDK), (0.12, BILL), (0.45, BILL), (0.8, BILLLT), (1, "#F2E0A4")], sqt=1.75)
    (V, F_), t, b, o = bag([(-88, -50, 122, 70, 10), (-140, -58, 114, 176, 12), (-196, -66, 110, 246, 12), (-256, -76, 104, 272, 12), (-314, -88, 92, 256, 12), (-364, -100, 74, 196, 12), (-404, -110, 54, 104, 12), (-428, -116, 40, 40, 10)], seg=40, per=6, sq=2.2)
    D = m.ramp((b + 1) / 2, [(0, POUCHDK), (0.12, "#DCC586"), (0.34, POUCH), (0.6, "#F3E1A4")])
    D = mix(D, "#FBF0C6", 0.85 * np.exp(-(((t - 0.52) / 0.12) ** 2 + ((b + 0.62) / 0.12) ** 2)) * (o > 0))                         # the wet shine on it
    m.tint(k, "pouch", outward(H.put((V, F_))), D, "jaw", surface="skin")
    lip(H, k, "lip", [(138, -78, -34)] + [(w * 0.985, y, z - l * 0.42) for y, z, w, l, _ in B[1:-1]], 5.2, LINE)
    for s in (1, -1):
        k.add(f"corner{s}", H.put(ell((122 * s, -92, -32), (17, 26, 17), rot=(-14, 0, 0))), BILL, "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((34 * s, -186, 6), (4, 13, 4.4), rot=(12, 0, -14 * s), sub=2)), LINE, "head", fuse=False, surface="shell")
    return H


def tone(p, P):
    """The down's colour at places of the bird: a breath of blue, blue-grey underneath, a shade in the crease of the neck."""
    x, px, py = p.seen(P); D = np.tile(srgb(DOWN), (len(P), 1)); D = mix(D, DOWNLT, smoothstep(330, 220, py) * 0.8); D = mix(D, DOWNLT, np.exp(-((py - 560) / 60) ** 2) * 0.5)
    D = mix(D, LOW, smoothstep(600, 740, py)); return mix(D, DOWNDK, np.exp(-((py - 466) / 24) ** 2) * 0.8)


def skin(p, H):
    return lambda P, D: tone(p, P)


def down(p, F, H):
    """The down, only where it breaks the outline: tufts fused into one smooth skin at the crown, the nape, the cheeks, the
    lower edge of the breast and flanks, the rump and the tail."""
    k, u = p.k, p.u; n = 0
    def add(q, d, L, r, bone, **kw):
        nonlocal n
        k.add(f"tuft{n}", tuft(F, np.array(q, float), np.array(d, float), L * u, r * u, **kw), DOWN, bone); n += 1
    for x, y, z, dx, L, r in ((-10, 2, 152, -0.2, 84, 33), (10, 36, 146, 0.2, 90, 35), (-6, 76, 132, -0.1, 88, 35), (20, 108, 110, 0.15, 88, 36)):              # the crown, blown back
        add(H.at(x, y, z), H.way(dx, 1, 0.3), L, r, "head", lift=0.3, f=0.5)
    for x, y, z, L, r in ((56, 124, 76, 88, 38), (84, 122, 36, 88, 39), (100, 114, -6, 88, 39), (108, 98, -48, 84, 38)):        # the nape
        add(H.at(x, y, z), H.way(x * 0.007, 0.9, -0.75), L, r, "head", lift=0.27, f=0.5)
    for s in (1, -1):                                                                                                 # behind each cheek
        add(H.at(140 * s, 40, -84), H.way(0.4 * s, 0.9, -0.6), 82, 38, "head", lift=0.26, f=0.5)
    c = 1024 - 586
    for a, py, L, r in ((-26, 716, 80, 34), (4, 722, 80, 34), (32, 718, 84, 35), (60, 710, 88, 37), (88, 702, 92, 38), (116, 695, 92, 38), (144, 694, 90, 37), (-56, 710, 86, 37), (-88, 700, 92, 38), (-118, 694, 92, 38), (-148, 694, 90, 37), (176, 700, 86, 36)):      # the lower edge, each lapping the next, swept back
        q = math.radians(a); g = 1 if a > 0 else -1; add(p.d.out(p.at(c, py) + np.array([math.sin(q) * 180, -math.cos(q) * 188, 0]) * u), p.d.out(np.array([math.cos(q) * g * 0.42 + math.sin(q) * 0.3, math.sin(q) * g * 0.42 - math.cos(q) * 0.3, -0.9])), L, r, "body", lift=0.3, f=0.55)
    for x, px, py, L, r in ((48, 768, 600, 84, 40), (-50, 768, 604, 84, 40)):                                         # the rump
        add(p.d.out(p.at(1024 - px, py) + np.array([x, 0, 0]) * u), p.d.out(np.array([x * 0.006, 1, -0.5])), L, r, "tail", lift=0.22, f=0.5)
    # the tail, three points turned up
    for i, (a, b, c_, r, x0, x1) in enumerate((((736, 562), (790, 532), (834, 470), 48, 0, 0), ((736, 572), (794, 552), (838, 508), 44, 14, 32), ((736, 572), (792, 552), (834, 508), 44, -14, -32))):
        P = [p.d.out(p.at(1024 - q[0], q[1]) + np.array([x, 0, 0]) * u) for q, x in zip((a, b, c_), (x0, (x0 + x1) / 2, x1))]
        k.add(f"tail{i}", outward(tube(P, [r * u, r * 0.82 * u, r * 0.14 * u], seg=16, per=8)), DOWN, "tail")


def wing(p):
    """A stub of a wing in one skin: a soft pad with four points along its hem."""
    w = Fold(p, I((622, 516))[0], I((792, 612))[0], (196, 214, 208, 180), 66, sag=(8, 30)); u = p.u
    S = [tube([w.at(*q, 2) for q in I((628, 528), (664, 548), (708, 568), (742, 584))], [40 * u, 58 * u, 56 * u, 40 * u], seg=20)]
    for (a, b, c_), r in (((716, 572), (774, 590), (830, 588)), 34), (((700, 586), (752, 624), (800, 644)), 33), (((674, 590), (712, 636), (746, 672)), 32), (((642, 576), (664, 624), (684, 662)), 28):
        S.append(tube([w.at(*q, 2) for q in I(a, b, c_)], [r * u, r * 0.8 * u, r * 0.16 * u], seg=14))
    n = w.n; mid = w.at(*I((690, 570))[0], 2)
    S = [(V - np.outer((V - mid) @ n, n) * 0.52, F_) for V, F_ in ((np.asarray(V, float), F_) for V, F_ in S)]              # pressed flat against its side
    V, F_ = m.melt(p.k, S, 0.0050, 5); V = np.asarray(V, float)
    t = (V[:, 2] / u - (p.g - 640)) / 120; D = mix(np.tile(srgb(DOWNDK), (len(V), 1)), DOWNLT, smoothstep(0.0, 0.55, t))
    p.d.add("wing", outward((V, F_)), None, "wing{s}", tint=D, mirror=True)


def feet(p, colour, dark, lit, x=92, L=196, far=I((440, 0))[0][0], near=I((626, 0))[0][0]):
    """The two broad feet, the -X one ahead."""
    for side, s, px, turn, y in (("R", 1, near, 12, 0), ("L", -1, far, -20, 0)):
        t = p.at(X0 * 0.65 + px * 0.35, 742) + np.array([x * s, 0, 0]) * p.u * np.array([1, 1, 1]); g = p.at(px, p.g, x * s)
        webfoot(p.d, "web", side, g, turn, L, 46, colour, dark, lit, top=t, r=27, spread=37, u=p.u)


def pelicub(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p)
    F = Fur(k, 0.0056, 4, seed=7)
    down(p, F, H); wing(p); feet(p, FOOT, FOOTDK, FOOTLT)
    m.build(k, skin(p, H), voxel=0.0056, smooth=5, band=0.01, wband=0.035)
    E = av.eye_places(k, H, (96, -122, 42), (0.6, -0.78, 0.16))
    def eye(u, v):
        D = np.tile(srgb(INK), (len(u), 1)); r_ = np.hypot(u, v)
        D[(v < -0.34) & (r_ < 0.86)] = srgb("#33454A"); D[np.hypot(u + 0.2, v - 0.4) < 0.3] = 1.0
        return D
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (27 * p.u, 30 * p.u), C.OVAL, eye, DOWNLT, INK, rimwide=1.05, shut=1.1, line=0.15, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    pelicub(*args())
