# Amorabat (No. 2528 of our own, grown from Swoobat) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/amorabat.py -- <the export's Amorabat.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2528-Amorabat.jpg): Swoobat grown from a ball with wings into a
# whole bat: a soft indigo fox of a face with tall rosy-lined ears, great wine-dark eyes and, for a nose, a heart alight
# with a second heart in it; a lilac ruff; broad wings, navy behind and wine before, their hems scalloped between the
# fingers; and a tail of fur as long as itself, violet and then pink, that swings behind it in a wide S to a forked tip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
lick = sibling("kirinine").lick
Fur = sibling("dambarel").Fur
ease_wings = sibling("ocellwing").ease_wings
so = sibling("somnarna")

NAVY, BLUE, VIOLET, PLUM, PINK = "#434A92", "#3A4C96", "#6B4C9E", "#8650A0", "#E287B8"
RUFF, RUFFL, RUFFD = "#D79BD6", "#F0B2DE", "#B287CE"
WINE, WINE2, BONE, LINING, LINING2 = "#7A2358", "#5E1A48", "#37458C", "#F5B4D8", "#D484B2"
HEART, HEARTL, HEARTD, RIM, INK = "#FF8FC4", "#FFC4E2", "#B8407E", "#D9508F", "#1B1540"

H, HR = np.array([0, -0.022, 0.603]), np.array([0.09, 0.08, 0.076])
TAIL = [(0.012, 0.03, 0.392), (0.06, 0.09, 0.345), (0.118, 0.142, 0.275), (0.144, 0.165, 0.206), (0.105, 0.165, 0.154), (0.028, 0.13, 0.154), (-0.05, 0.085, 0.18), (-0.115, 0.045, 0.206), (-0.16, 0.012, 0.184), (-0.156, -0.012, 0.142), (-0.112, -0.026, 0.123)]
TR = [0.034, 0.036, 0.037, 0.0375, 0.0375, 0.036, 0.0345, 0.0335, 0.032, 0.0275, 0.019]


def add_body(b):
    b.add("head", ell(H, HR), NAVY, "head")
    b.add("snout", ell((0, -0.082, 0.575), (0.047, 0.042, 0.036)), NAVY, "head")
    b.add("cheek", ell((0.05, -0.05, 0.572), (0.044, 0.045, 0.04)), NAVY, "head", mirror=True)
    b.add("neck", tube([(0, 0.008, 0.49), (0, -0.004, 0.56)], [0.052, 0.054]), NAVY, "body")
    b.add("ruff", ell((0, -0.004, 0.516), (0.09, 0.08, 0.045)), RUFF, "body")
    b.add("bib", ell((0, -0.046, 0.487), (0.064, 0.042, 0.058)), RUFF, "body")
    b.add("chest", ell((0, 0.004, 0.45), (0.06, 0.052, 0.07)), NAVY, "body")
    b.add("hips", ell((0, 0.01, 0.395), (0.067, 0.056, 0.058)), NAVY, "body")
    # short hanging legs, the toes together
    b.add("thigh", ell((0.04, -0.012, 0.372), (0.036, 0.04, 0.05), rot=(-14, 0, 0)), NAVY, "leg{s}", mirror=True)
    b.add("shin", tube([(0.044, -0.016, 0.345), (0.047, -0.002, 0.312), (0.048, -0.012, 0.29)], [0.026, 0.0165, 0.0155]), NAVY, "leg{s}", mirror=True)
    b.add("paw", ell((0.048, -0.02, 0.284), (0.0205, 0.0215, 0.017)), NAVY, "leg{s}", mirror=True)
    for i, x in enumerate((-0.0135, 0.0, 0.0135)):
        p = np.array([0.048 + x, -0.031, 0.282]); b.add(f"toe{i}", lick([p + (0, 0.008, 0.006), p + (x * 0.15, -0.006, -0.006), p + (x * 0.2, -0.006, -0.02), p + (x * 0.2, -0.002, -0.034)], [0.0085, 0.0088, 0.0068, 0.0012], (0, 1, 0), 0.95), "#565CA6", "leg{s}", fuse=False, mirror=True)
    b.add("tail", tube(TAIL, TR, seg=20), NAVY, "tail")
    # the chest's violet, and the tail's run of colour
    L = spline(TAIL, n=160); t = np.linspace(0, 1, 160)
    def along(P):
        D = np.linalg.norm(P[:, None] - L[None], axis=2); j = D.argmin(1); return t[j], D[np.arange(len(P)), j]
    b.paint(lambda P: smoothstep(0.26, 0.55, along(P)[0]) * (along(P)[1] < 0.06), VIOLET, on=["tail"])
    b.paint(lambda P: 0.85 * smoothstep(0.5, 0.78, along(P)[0]), PLUM, on=["tail"])
    b.paint(lambda P: smoothstep(0.84, 1.0, along(P)[0]), PINK, on=["tail"])
    b.paint(lambda P: 0.85 * inside(np.hypot(P[:, 0] / 0.047, (P[:, 2] - 0.412) / 0.062) - 1, 0.16) * (P[:, 1] < -0.012), "#7450A2", on=["chest", "hips", "thigh"])
    b.paint(lambda P: 0.55 * inside(np.hypot(P[:, 0] / 0.06, (P[:, 2] - 0.632) / 0.04) - 1, 0.45) * (P[:, 1] < -0.03), "#61489C", on=["head"])
    return L


def add_fur(b, tree, L):
    """The ruff's coat in four falls, tufts at the cheeks, the brow and the hips, and the tail's, each lying over the next."""
    f = Fur(b, tree); n = 0; rs = np.random.RandomState(3); st = dict(flick=0.012, sink=0.006, n=6)
    for r, (z, R, m, l, w) in enumerate(((0.487, 1.0, 19, 0.062, 0.025), (0.51, 1.0, 20, 0.058, 0.0245), (0.531, 0.98, 19, 0.052, 0.024), (0.552, 0.9, 17, 0.046, 0.023), (0.566, 0.8, 13, 0.036, 0.022))):
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / m; o = np.array([math.sin(a), -math.cos(a), 0]); p = np.array([0, -0.006, z]) + o * (0.085 * R, 0.078 * R, 0)
            q = 1 + 0.45 * max(0, math.cos(a)) * (r < 2) + 0.2 * (rs.rand() - 0.5); s = np.array([math.cos(a), math.sin(a), 0]) * 0.25 * math.sin(i * 2.3 + r)
            tone = [(0, RUFFD), (0.45, RUFF), (1, RUFFL)] if (i + r) % 3 else [(0, RUFFD), (0.6, RUFFD), (1, RUFF)]
            f.tuft("ruff", p, o * 0.25 + (0, 0, -1) + s, l * q, w, tone, "body", **st)
    dark = [(0, NAVY), (0.5, NAVY), (1, "#4C55A2")]
    for s in (1, -1):
        for i, (a, z, l) in enumerate(((68, 0.578, 0.048), (82, 0.603, 0.05), (88, 0.63, 0.045), (100, 0.578, 0.045))):
            o = np.array([math.sin(math.radians(a)) * s, -math.cos(math.radians(a)), 0]); f.tuft("cheek", H * (1, 1, 0) + o * 0.088 + (0, 0, z), o + (0, 0.5, -0.25), l, 0.026, dark, "head", flick=0.028, sink=0.006, n=6)
        for i, (x, y, z) in enumerate(((0.062, 0.0, 0.4), (0.05, 0.035, 0.375), (0.056, -0.03, 0.372))):
            f.tuft("hip", (x * s, y, z), (0.3 * s, 0.25, -1), 0.045, 0.027, dark, "leg" + ("R" if s > 0 else "L"), **st)
    for i, (x, l) in enumerate(((-0.016, 0.03), (0.0, 0.042), (0.017, 0.032))):
        f.tuft("brow", (x, -0.052, 0.665), (x * 6, 0.5, 1), l, 0.022, [(0, NAVY), (1, "#5B4FA4")], "head", flick=0.03, sink=0.006, n=6)
    # the tail's coat: along the outside of each bend and the top, tips raised a little off it
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); K = np.gradient(T, axis=0)
    for j, i in enumerate(range(8, 142, 5)):
        out_ = -unit(*(K[i] + 1e-6)); up = np.array([0, 0.25, 1.0]); up = unit(*(up - T[i] * (up @ T[i])))
        c = ramp(np.array([i / 160]), [(0, "#4C55A2"), (0.3, "#5A4EA2"), (0.55, "#7C50A4"), (0.82, "#9A58A8"), (1, PINK)])[0]; hexed = "#%02X%02X%02X" % tuple(int(255 * (1.055 * q ** (1 / 2.4) - 0.055)) for q in np.clip(c, 0.004, 1))
        for m, o in enumerate((out_, unit(*(out_ * 0.4 + up)), unit(*(out_ * 0.4 - up)))):
            f.tuft("coat", L[i] + o * 0.036, T[i] + o * 0.06, 0.056, 0.03, [(0, hexed), (1, hexed)], "tail", flick=0.016 if m == 0 else 0.007, sink=0.006, n=6)
    p, d = L[-4], unit(*(L[-1] - L[-9]))
    for i, (w, l) in enumerate((((0.1, -0.1, 0.62), 0.125), ((0.2, 0.1, 0.12), 0.115))):
        e = unit(*(d + np.array(w))); b.add(f"fork{i}", lick([p - d * 0.03, p + d * 0.012 + e * l * 0.2, p + e * l * 0.7 + (0, 0, 0.008 * (1 - i)), p + e * l * 1.15 + (0, 0, -0.014)], [0.018, 0.0135, 0.0085, 0.001], (0, 1, 0), 0.8), "#F09AC4", "tail", fuse=False)


# --- the wings --------------------------------------------------------------------------------------------------------
Aq, Bq = 0.001184 * 1.3, 0.001184 * 1.18                                    # a pixel of the sheet's front view, out and up
px = lambda P: [((206 - x) * Aq, (332 - y) * Bq) for x, y in P]


def add_wings(b):
    ex, ez = unit(0.9, 0.36, 0.1), unit(-0.06, 0.1, 1); N = unit(*np.cross(ex, ez)); O = np.array([0.04, 0.03, 0.5])
    if N[1] > 0:
        N = -N
    def at(u, v, l):
        u, v = np.asarray(u, float), np.asarray(v, float); return O + ex * u[:, None] + ez * v[:, None] + N * (0.55 * u * u + 0.12 * np.minimum(v, 0) ** 2 + np.asarray(l))[:, None]
    lead = [(212, 318), (188, 322), (165, 312), (145, 298), (124, 286), (104, 302), (78, 336), (56, 376), (40, 424), (30, 492)]
    hem = [(30, 492), (46, 456), (62, 441), (78, 437), (97, 442), (122, 466), (132, 432), (147, 414), (163, 409), (178, 415), (195, 434), (200, 412), (210, 402), (222, 400)]
    O_ = px([tuple(q[:2]) for q in spline([(x, y, 0) for x, y in lead], n=26)] + hem[1:])
    P, F = cutout(at, O_, 0.0035, 0.0035, 0.024); t = np.hypot(P[:, 0], P[:, 2] - 0.5)
    b.add("wine", (P, F), None, "wing{s}", tint=ramp(t, [(0, WINE2), (0.12, WINE), (0.3, "#862A60")]), fuse=False, mirror=True, surface="leather")
    P, F = cutout(at, O_, 0.0002, 0.0035, 0.024)
    b.add("back", (P, F), None, "wing{s}", tint=ramp(P[:, 2], [(0.3, "#35397E"), (0.45, BLUE), (0.6, "#4658A4")]), fuse=False, mirror=True, surface="leather")
    line = lambda L, n: at(*np.array([p[:2] for p in spline([(*q, 0) for q in px(L)], n=n)]).T, np.full(n, 0.002))
    def rod(name, L, r, n=14, seg=8, tone=BONE):
        P = line(L, n); b.add(name, outward(tube(P, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r), seg=seg, per=1)), tone, "wing{s}", fuse=False, mirror=True, surface="leather")
    rod("arm", [(226, 326), (195, 324), (165, 313), (145, 299), (124, 285)], [0.03, 0.0245, 0.0165, 0.013, 0.0125], seg=12)
    rod("lead", [(124, 285), (104, 302), (78, 336), (56, 376), (40, 424), (29, 497)], [0.0125, 0.0105, 0.009, 0.0078, 0.006, 0.0012], n=20)
    rod("finger0", [(125, 288), (117, 340), (114, 400), (122, 468)], [0.009, 0.0072, 0.006, 0.0012]); rod("finger1", [(126, 288), (142, 340), (166, 394), (196, 436)], [0.009, 0.0072, 0.006, 0.0012])
    p = line([(124, 285), (123, 284)], 2)[0]
    b.add("thumb", lick([p, p + (0.004, -0.004, 0.02), p + (0.02, -0.01, 0.034), p + (0.043, -0.014, 0.028)], [0.011, 0.0095, 0.007, 0.001], (0, 1, 0), 0.8), "#6A4C78", "wing{s}", fuse=False, mirror=True, surface="shell")
    for i, (x, y, l) in enumerate(((200, 338, 0.045), (184, 334, 0.04))):                                                    # fur under the arm
        q = line([(x, y), (x - 1, y)], 2)[0]; b.add(f"armfur{i}", lick([q + (-0.01, 0, 0.016), q + (0.008, -0.004, -0.004), q + (0.02, -0.006, -l * 0.7)], [0.013, 0.0125, 0.001], (0, 1, 0), 0.6), BONE, "wing{s}", fuse=False, mirror=True)


def add_ears(b):
    """Tall ears, broad at the middle, their hollows rosy with paler ridges, turned to the front and a little out."""
    n = 15; t = np.linspace(0, 1, n); up = unit(0.26, 0.05, 1); f = unit(0.36, -0.93, 0.0); f = unit(*(f - up * (f @ up))); s = np.cross(up, f); s = s * np.sign(s[0]); O = np.array([0.053, -0.004, 0.65])
    half = np.interp(t, [0, 0.15, 0.4, 0.62, 0.82, 0.94, 1], [0.03, 0.041, 0.049, 0.0465, 0.031, 0.014, 0.002]); mid = O + np.outer(t * 0.152, up) + np.outer(0.012 * np.sin(np.pi * t), s)
    def shell(k, front, back, m=11):
        u = np.linspace(-1, 1, m); V = []
        for lift in (front, back):
            for i in range(n):
                for a in u:
                    V.append(mid[i] + s * half[i] * k * a + f * (lift + 0.024 * min(half[i] / 0.04, 1) * a * a * (1 if a > 0 else 1.0)))
        g = lambda i, j: i * m + j; q = n * m; F = []
        for i in range(n - 1):
            for j in range(m - 1):
                F += [[g(i, j), g(i, j + 1), g(i + 1, j + 1), g(i + 1, j)], [q + g(i, j), q + g(i + 1, j), q + g(i + 1, j + 1), q + g(i, j + 1)]]
            F += [[g(i, 0), g(i + 1, 0), q + g(i + 1, 0), q + g(i, 0)], [g(i, m - 1), q + g(i, m - 1), q + g(i + 1, m - 1), g(i + 1, m - 1)]]
        for i in (0, n - 1):
            for j in range(m - 1):
                r = [g(i, j), q + g(i, j), q + g(i, j + 1), g(i, j + 1)]; F.append(r if i == 0 else r[::-1])
        return outward((np.array(V), F))
    P, F = shell(1.0, 0.0, -0.016); b.add("ear", (P, F), None, "ear{s}", tint=ramp((P[:, 2] - 0.65) / 0.15, [(0, NAVY), (1, "#4C559E")]), fuse=False, mirror=True)
    P, F = shell(0.76, 0.0045, -0.006); r = np.hypot((P - O) @ s / 0.05, ((P - O) @ up - 0.0) / 0.05)
    C = ramp((P[:, 2] - 0.65) / 0.14, [(0, LINING2), (0.45, LINING), (1, "#F9C6E2")]); b.add("lining", (P, F), None, "ear{s}", tint=C, fuse=False, mirror=True, surface="skin")
    for i, (z, w) in enumerate(((0.045, 0.6), (0.075, 0.62), (0.105, 0.5))):                                                  # the ridges
        a = np.linspace(-1, 1, 9); k = np.interp(z / 0.152, t, half) * w; Q = O + up * z + s * 0.012 * math.sin(math.pi * z / 0.152) + np.outer(a * k, s) + np.outer(-0.022 * a * a, up) + np.outer(0.0062 + 0.024 * (a * w) ** 2, f)
        b.add(f"ridge{i}", outward(tube(Q, 0.0042 * np.interp(np.abs(a), [0, 0.7, 1], [1, 0.8, 0.25]), seg=6, per=1)), "#DE8CBC", "ear{s}", fuse=False, mirror=True, surface="skin")


def pillow(O, at, high, back=0.004, fine=0.01):
    """A cushion of any star-shaped outline: O its rim about (0, 0), at(u, v, lift) where it lies, high its height."""
    O = np.array(O); m = len(O); rows = [(1.0, -back), (1.0, 0.25), (0.93, 0.62), (0.78, 0.88), (0.5, 0.99), (0.2, 1.0)]; V = []
    for r, h in rows:
        V.append(at(O[:, 0] * r, O[:, 1] * r, np.full(m, h * high if h > 0 else h)))
    V = np.vstack(V + [at(np.zeros(1), np.zeros(1), np.array([high])), at(np.zeros(1), np.zeros(1), np.array([-back]))]); c = len(rows) * m
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(len(rows) - 1) for j in range(m)]
    F += [[(len(rows) - 1) * m + j, (len(rows) - 1) * m + (j + 1) % m, c] for j in range(m)] + [[(j + 1) % m, j, c + 1] for j in range(m)]
    return outward((V, F))


def heart(r, n=44):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t) + 1.5
    return [(a * r / 16, c * r / 16) for a, c in zip(x, y)]


def add_nose(b, tree):
    """The heart, a cushion of light on the muzzle's tip, with a second, smaller heart in its middle."""
    n = unit(0, -1, 0.16); y = np.cross(n, (1.0, 0, 0)); y = y if y[2] > 0 else -y; p = np.array([0, -0.1225, 0.584])
    at = lambda u, v, l: p + np.outer(np.asarray(u, float), (1.0, 0, 0)) + np.outer(np.asarray(v, float), y) + np.outer(np.asarray(l, float) + 0.0 - 5.0 * np.asarray(u, float) ** 2, n)
    b.add("noserim", pillow(heart(0.0405), at, 0.012, 0.005), RIM, "head", fuse=False, glow=RIM, surface="skin")
    V, F = pillow(heart(0.0345), at, 0.0185, 0.004); b.add("nose", (V, F), None, "head", tint=ramp((V[:, 2] - 0.553) / 0.06, [(0, "#FF9ACB"), (0.6, HEART), (1, HEARTL)]), fuse=False, glow=(1.0, 0.45, 0.7), surface="skin")
    q = lambda u, v, l: at(np.asarray(u), np.asarray(v) - 0.0075, l)
    b.add("heartrim", pillow(heart(0.0215, 30), q, 0.0205, 0.0), "#E0559A", "head", fuse=False, glow="#E0559A", surface="skin")
    b.add("heart", pillow(heart(0.016, 30), q, 0.0232, 0.0), "#8E2C68", "head", fuse=False, surface="skin")
    for i, (u, v, r) in enumerate(((-0.017, 0.0165, 0.0056), (0.016, 0.0175, 0.0062))):
        b.add(f"noselit{i}", pillow(so.oval(r, r * 0.8, n=12), lambda a, c, l, u=u, v=v: at(np.asarray(a) + u, np.asarray(c) + v, l), 0.0195, 0.0), "#FFF0F8", "head", fuse=False, glow="#FFF0F8", surface="skin")


def amorabat(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    L = add_body(b); tree = b.skin(0.0062)
    add_fur(b, tree, L); add_wings(b); add_ears(b); add_nose(b, tree)
    for s in (1, -1):                                                             # brow spots, a small smile, a spark on the cheek
        f = so.Face(tree, (0.034, -0.08, 0.643), (0.38, -0.86, 0.34), s)
        b.add(f"spot{s}", cutout(f.at, [(x * math.cos(0.5) + y * math.sin(0.5), -x * math.sin(0.5) + y * math.cos(0.5)) for x, y in so.oval(0.0072, 0.0115, n=16)], 0.003, 0.006, 0.02), "#DDA6E4", "head", fuse=False, surface="skin")
        g = so.Face(tree, (0.03, -0.1, 0.552), (0.45, -0.88, -0.12), s)
        b.add(f"smile{s}", cutout(g.at, so.stroke([(-0.028, -0.006), (-0.008, -0.0095), (0.012, -0.002), (0.022, 0.0075)], 0.0058), 0.002, 0.006, 0.02), INK, "head", fuse=False, surface="skin")
        h = so.Face(tree, (0.077, -0.056, 0.585), (0.8, -0.58, 0), s)
        b.add(f"spark{s}", cutout(h.at, so.star(0.0085, 0.3, 4), 0.003, 0.006, 0.02), "#FFB9E2", "head", fuse=False, glow="#FFB9E2", surface="skin")
    b.build(voxel=0.0062, smooth=5, band=0.007, wband=0.035)
    ease_wings(k, 0.62)
    E = [so.Face(tree, (0.05, -0.082, 0.607), (0.56, -0.82, 0.08), s) for s in (1, -1)]
    a, h = 0.0245, 0.0235
    iris = lambda u, v: ramp((v + h) / (2 * h), [(0, "#FF9E8A"), (0.25, "#E8607E"), (0.55, "#A3307A"), (0.85, "#4E1C5C"), (1, "#32124A")])
    dot = lambda r, c: so.oval(r[0], r[1], c, n=14)
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            s = 1 - 2 * i                                                          # the lights fall on the same side of both eyes
            so.eye(b, f, "eye" + sd, state, [(so.oval(a * 1.2, h * 1.18, (0.0006, 0.0012)), INK, None, 0.0025), (so.oval(a, h * 0.98, (0, -0.001)), iris, None, 0.0045), (dot((a * 0.34, h * 0.52), (-0.1 * a, 0.02 * h)), "#1A0C2A", None, 0.0062),
                                              (dot((a * 0.25, h * 0.27), ((-0.34 * a if s > 0 else 0.2 * a), 0.4 * h)), "#FFFFFF", None, 0.0078), (dot((a * 0.12, h * 0.12), ((0.42 * a if s > 0 else -0.5 * a), -0.35 * h)), "#FFD6EE", None, 0.0078)],
                   (a, h), "#C9A6F0" if state in ("Shut", "Smile", "Squeeze") else INK, brow=(0.3, 0.55), line=0.26, fine=0.012)
            if state == "Open":
                b.add("lash" + sd, cutout(f.at, [(-a * 1.1, 0.55 * h), (-a * 0.4, 1.2 * h), (a * 0.4, 1.28 * h), (a * 1.0, 0.95 * h), (a * 1.65, 1.12 * h), (a * 1.25, 0.4 * h), (a * 0.85, 0.62 * h), (a * 0.3, 0.95 * h), (-a * 0.4, 0.92 * h)], 0.0085, 0.006, 0.02), INK, "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    amorabat(*args())
