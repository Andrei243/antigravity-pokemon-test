# Sporepugil (No. 2286 of our own, grown from Breloom) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sporepugil.py -- <the export's Sporepugil.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2286-Sporepugil.jpg): Breloom grown out of its round pear into a
# boxer: a broad brown cap over gills, studded with glowing spores, a scowling face under it with a dark mask over a
# pale jaw, a mane of leaves down its neck and back, a hard pale chest and belly, a kilt of leaves gone brown at their
# ends, bare olive shins on great clawed feet and a thick tail that ends in a knobbed spore pod. Its arms are wound of
# vines, and one of them ends in a glove of fungus as large as its head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, cord, srgb, inside, smoothstep, tri, unit, spline, spread, on_ell, outward, axes, sibling, args

gl = sibling("glacirune")
Bird, vane, ramp = gl.Bird, gl.vane, gl.ramp
steady, lay_eyes, lick = gl.steady, gl.lay_eyes, sibling("kirinine").lick
line_on = sibling("reefcrown").line_on

GREEN, GREEN_DARK, LEAF, VINE = "#637E50", "#465F3E", "#567448", "#709C48"
CREAM, CREAM_DARK, BROWN, BROWN_DARK = "#CFC7A8", "#A4977A", "#94754F", "#6C543A"
OLIVE, OLIVE_DARK, OLIVE_LIGHT = "#8C8560", "#645E42", "#A29C74"
CAP, CAP_DARK, CAP_LIGHT, GILL, GILL_DARK = "#8D7B52", "#604F33", "#A8966A", "#B9B08E", "#7C7458"
MINT, MINT_LIGHT, FUNGUS, FUNGUS_DARK = "#A3BE78", "#BDD393", "#8F9259", "#6F7044"
POD, POD_DARK = "#97955F", "#747246"
SPORE, MASK, MASK_DARK, NOSE, CLAW, INK = "#A9F7B6", "#6A6848", "#3E4630", "#3A2E2A", "#6B5D48", "#1C2018"

H, HR = np.array([0.0, -0.08, 0.557]), np.array([0.068, 0.071, 0.06])               # the skull
CAPC, TILT = np.array([0.0, -0.045, 0.608]), math.radians(8)                         # the cap's middle, its brim lifted in front


def petal(b, name, p, d, n, L, w, stops, bone, curl=0.1, thick=0.011, mirror=False, shape=(0.5, 0.95, 1.0, 0.72, 0.03), sway=0.0):
    """A leaf from p along d, its face looking along n: a ridge down its middle, colours running to its tip, which
    lifts by curl of its length (below nought it hooks inward)."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    P = spline([p, p + d * L * 0.3 + n * L * 0.04 + s * L * sway * 0.6, p + d * L * 0.65 + n * L * (0.04 + curl * 0.35) + s * L * sway, p + d * L + n * L * curl], n=9)
    W = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, len(shape)), shape) * w / 2
    (V, F), t, u, f = vane(P, W, W, n, thick)
    C = ramp(t, stops) * (1 - 0.2 * np.abs(u))[:, None]
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="leaf")


def mushroom(b, name, c, up, R, tall, bone, lobes=(0.018, 3, 1.0), seg=72, colours=(CAP, CAP_DARK, CAP_LIGHT, GILL, GILL_DARK), gills=3, spin=0.0):
    """A cap: a dome drawn down to a rolled brim, uneven round its rim, and pale gills under it. Gives back at(a, f): the
    place on its top at the angle a (0 is straight ahead) and the share f of the way to the rim, and the normal there."""
    c, up = np.array(c, float), unit(*up); x = unit(*np.cross((0, -1.0, 0), up)) if abs(up[1]) < 0.95 else unit(*np.cross((0, 0, 1.0), up)); y = np.cross(up, x)
    top = [(0.0, 1.0), (0.14, 0.98), (0.3, 0.88), (0.48, 0.68), (0.66, 0.44), (0.82, 0.24), (0.93, 0.11), (0.99, 0.03)]
    under = [(1.005, -0.05), (0.965, -0.115), (0.9, -0.07), (0.72, 0.06), (0.45, 0.17), (0.2, 0.22)]
    amp, m, ph = lobes
    def place(r, h, a):
        g = 1 + amp * r * np.sin(m * a + ph) + 0.6 * amp * r * np.sin((2 * m + 1) * a)
        z = h * tall + tall * amp * 3.0 * r ** 3 * np.sin(2 * a + ph)
        return c + x * (r * R * g * np.sin(a + spin))[..., None] - y * (r * R * g * np.cos(a + spin))[..., None] * -1 + up * z[..., None]
    A = np.linspace(0, 2 * math.pi, seg, endpoint=False); V, C = [place(np.zeros(1), np.ones(1), np.zeros(1))[0]], [srgb(colours[2])]
    for i, (r, h) in enumerate(top[1:] + under):
        V.extend(place(np.full(seg, r), np.full(seg, h), A))
        if i < len(top) - 1:
            k = smoothstep(0.15, 1.0, r); w = (0.5 + 0.5 * np.sin(5 * A + 9 * r))[:, None] * 0.12
            C.extend((srgb(colours[2]) * (1 - k) * 0.55 + srgb(colours[0]) * (1 - (1 - k) * 0.55)) * (1 - w) + srgb(colours[1]) * w)
        elif i < len(top) + 1:
            C.extend(np.tile(srgb(colours[1]), (seg, 1)))
        else:
            q = (np.arange(seg) // 1 % gills == 0)[:, None]
            C.extend(np.where(q, srgb(colours[4]), srgb(colours[3])) * (0.62 + 0.38 * r))
    V.append(place(np.zeros(1), np.full(1, 0.23), np.zeros(1))[0]); C.append(srgb(colours[4])); e = len(V) - 1; n = len(top) + len(under) - 1
    F = [[0, 1 + j, 1 + (j + 1) % seg] for j in range(seg)]
    F += [[1 + i * seg + j, 1 + (i + 1) * seg + j, 1 + (i + 1) * seg + (j + 1) % seg, 1 + i * seg + (j + 1) % seg] for i in range(n - 1) for j in range(seg)]
    F += [[e, 1 + (n - 1) * seg + (j + 1) % seg, 1 + (n - 1) * seg + j] for j in range(seg)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="leaf")
    T = np.array(top)
    def at(a, f):
        q = lambda f, a: place(np.array([f]), np.array([np.interp(f, T[:, 0], T[:, 1])]), np.array([a]))[0]
        p = q(f, a); n = unit(*np.cross(q(f + 0.02, a) - q(f - 0.02, a), q(f, a + 0.05) - q(f, a - 0.05)))
        return p, n * (1 if n @ up > 0 else -1)
    return at


def claw(b, name, p, d, L, r, bone, mirror=False, droop=0.5):
    d = unit(*d); p = np.array(p, float); s = unit(*np.cross(d, (0, 0, 1.0)))
    b.add(name, lick([p, p + d * L * 0.5 - (0, 0, L * 0.04), p + d * L - (0, 0, L * droop)], [r, r * 0.82, 0.0012], s, 0.85), CLAW, bone, fuse=False, mirror=mirror, surface="shell")


TAIL = [(0.0, 0.045, 0.262), (0.012, 0.125, 0.18), (0.05, 0.215, 0.108), (0.108, 0.285, 0.1), (0.148, 0.312, 0.152), (0.155, 0.31, 0.225)]
PODC = np.array([0.155, 0.308, 0.305])


def add_body(b):
    b.add("pelvis", ell((0, 0.018, 0.272), (0.086, 0.074, 0.064)), GREEN, "body")
    b.add("pouch", ell((0, -0.03, 0.262), (0.054, 0.05, 0.066)), GREEN, "body")
    b.add("waist", tube([(0, 0.004, 0.28), (0, 0.0, 0.335), (0, 0.002, 0.39)], [0.072, 0.066, 0.078], seg=20), GREEN, "body")
    b.add("chest", ell((0, 0.004, 0.42), (0.107, 0.078, 0.074)), GREEN, "body")
    b.add("pec", ell((0.044, -0.054, 0.428), (0.049, 0.03, 0.035), rot=(0, 10, 0)), GREEN, "body", mirror=True)
    b.add("lat", ell((0.082, 0.014, 0.378), (0.034, 0.05, 0.055)), GREEN, "body", mirror=True)
    for i, (z, w) in enumerate(((0.374, 0.0205), (0.341, 0.02), (0.309, 0.019))):
        b.add(f"ab{i}", ell((0.0205, -0.062, z), (w, 0.0165, 0.0165)), GREEN, "body", mirror=True)
    b.add("trap", tube([(0.02, 0.012, 0.51), (0.07, 0.008, 0.482), (0.11, 0.002, 0.462)], [0.042, 0.037, 0.034]), GREEN, "body", mirror=True)
    b.add("neck", tube([(0, 0.0, 0.47), (0, -0.024, 0.515), (0, -0.045, 0.55)], [0.056, 0.048, 0.047]), GREEN, "head")
    # the legs: heavy thighs set wide, a knob of a knee, the shin drawn back to a hock, a long clawed foot
    b.add("thigh", ell((0.083, -0.012, 0.225), (0.058, 0.066, 0.078), rot=(-14, 14, 0)), GREEN, "leg{s}", mirror=True)
    b.add("knee", ell((0.112, -0.052, 0.176), (0.035, 0.036, 0.038)), OLIVE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.112, -0.04, 0.168), (0.12, 0.004, 0.118), (0.123, 0.012, 0.085), (0.126, -0.012, 0.04)], [0.034, 0.028, 0.0265, 0.029]), OLIVE, "leg{s}", mirror=True)
    b.add("foot", ell((0.129, -0.05, 0.0285), (0.0345, 0.06, 0.0225)), OLIVE, "leg{s}", mirror=True)
    for i, a in enumerate((-20, 6, 32)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.128, -0.062, 0.025])
        b.add(f"toe{i}", tube([p, p + d * 0.036, p + d * 0.06 - (0, 0, 0.003)], [0.0185, 0.0185, 0.0165]), OLIVE, "leg{s}", mirror=True)
        claw(b, f"claw{i}", p + d * 0.062 + (0, 0, 0.004), d, 0.034, 0.0135, "leg{s}", mirror=True)
    b.add("tail", tube(TAIL, [0.062, 0.054, 0.046, 0.038, 0.032, 0.031], seg=20), GREEN, "tail")


def add_head(b):
    b.add("skull", ell(H, HR), MASK, "head")
    b.add("muzzle", tube([H + (0, -0.03, -0.008), H + (0, -0.08, -0.009), H + (0, -0.103, -0.011)], [0.05, 0.042, 0.035]), MASK, "head")
    b.add("jaw", tube([H + (0, -0.02, -0.038), H + (0, -0.07, -0.045), H + (0, -0.094, -0.044)], [0.044, 0.037, 0.03]), CREAM, "head")
    b.add("cheek", ell(H + (0.042, -0.024, -0.026), (0.031, 0.04, 0.034)), CREAM, "head", mirror=True)
    b.add("brow", tube([H + (0.066, -0.032, 0.046), H + (0.043, -0.062, 0.043), H + (0.015, -0.08, 0.027)], [0.013, 0.0155, 0.0125]), MASK, "head", mirror=True)
    b.add("nose", ell(H + (0, -0.134, 0.004), (0.021, 0.014, 0.014), sub=3), NOSE, "head", fuse=False, surface="shell")


def paint(b):
    k = b.k
    # the pale front: chin to groin, waisted, narrowing down the pouch
    def front(P):
        w = np.interp(P[:, 2], [0.19, 0.24, 0.3, 0.36, 0.4, 0.45, 0.49, 0.53], [0.03, 0.05, 0.045, 0.05, 0.072, 0.078, 0.042, 0.036])
        w = w + 0.006 * tri(P[:, 2] / 0.04) * (P[:, 2] < 0.41)
        return inside(np.abs(P[:, 0]) - w, 0.003) * (P[:, 1] < -0.012)
    k.paint(front, CREAM, on=["pelvis", "pouch", "waist", "chest", "pec", "lat", "ab", "neck", "trap"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.066, 0.004) * inside(P[:, 2] - 0.262, 0.01) * (P[:, 1] < -0.02), CREAM, on=["thigh"])
    # the mask over the pale jaw, its lower edge cut in points
    k.paint(lambda P: inside(P[:, 2] - (H[2] - 0.026 + 0.0085 * tri(P[:, 1] / 0.032)), 0.002) * (P[:, 1] < -0.03), CREAM, on=["skull", "muzzle", "cheek", "jaw"])
    k.paint(lambda P: inside(H[2] - 0.026 + 0.0085 * tri(P[:, 1] / 0.032) - P[:, 2], 0.002) * (P[:, 1] < -0.03), MASK, on=["skull", "muzzle", "cheek", "jaw", "brow"])
    k.paint(lambda P: 0.85 * inside(np.hypot((np.abs(P[:, 0]) - 0.043) / 0.042, (P[:, 2] - H[2] - 0.01) / 0.027) - 1, 0.35) * (P[:, 1] < -0.07), MASK_DARK, on=["skull", "muzzle", "brow", "cheek"])
    k.paint(lambda P: smoothstep(-0.075, -0.045, P[:, 1]), GREEN_DARK, on=["skull", "cheek"])
    k.paint(lambda P: 0.7 * (1 - smoothstep(0.02, 0.06, P[:, 2])), OLIVE_DARK, on=["shin", "foot", "toe"])
    k.paint(lambda P: 0.45 * smoothstep(0.02, 0.07, P[:, 1]), GREEN_DARK, on=["pelvis", "chest", "lat", "waist", "trap"])
    # the tail's pale underside, by the tail's own line
    L = spline(TAIL, per=10); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = unit(0.87, -0.5, 0); O = np.cross(T, S); O /= np.linalg.norm(O, axis=1, keepdims=True); O = O * np.sign(-O[0, 2])
    def under(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); q = P - L[j]
        return inside(0.35 * np.linalg.norm(q, axis=1) - (q * O[j]).sum(1), 0.007)
    k.paint(under, CREAM, on=["tail"])


def add_arms(b):
    """The arms, a piece of their own: leafy shoulders, forearms wound of vines, a fist at the breast on one side and on the
    other, out beside it, the wrist the glove grows from."""
    for s, side, E, W in ((1, "R", (0.176, -0.012, 0.335), (0.206, -0.092, 0.342)), (-1, "L", (-0.172, -0.03, 0.332), (-0.116, -0.104, 0.366))):
        bone = f"arm{side}"; E, W = np.array(E), np.array(W); A = np.array([0.122 * s, 0.002, 0.452])
        b.add(f"delt{side}", ell(A, (0.046, 0.052, 0.054)), GREEN, bone)
        b.add(f"upper{side}", tube([A + (0.012 * s, 0, -0.02), (A + E) / 2 + (0.012 * s, 0, 0), E], [0.041, 0.041, 0.031]), GREEN, bone)
        b.add(f"fore{side}", tube([E, (E + W) / 2 + (0.006 * s, 0, 0), W], [0.031, 0.036, 0.026]), OLIVE_DARK, bone)
        for i, shp in enumerate(cord([E - unit(*(W - E)) * 0.012, (E + W) / 2 + (0.006 * s, 0, 0), W], [0.036, 0.0425, 0.031], strands=5, turns=0.8, seg=7, per=5)):
            b.add(f"vine{side}{i}", shp, (OLIVE, GREEN, OLIVE_LIGHT, OLIVE, OLIVE_DARK)[i], bone, fuse=False, surface="leaf")
    F = np.array([-0.092, -0.132, 0.384])
    b.add("fist", ell(F, (0.032, 0.03, 0.032)), OLIVE, "armL")
    for i, dz in enumerate((0.021, 0.007, -0.007, -0.021)):
        b.add(f"finger{i}", tube([F + (-0.012, -0.022, dz), F + (0.014, -0.03, dz), F + (0.03, -0.012, dz)], [0.0095, 0.01, 0.009]), OLIVE, "armL")
    b.add("thumb", tube([F + (0.004, -0.005, 0.03), F + (0.014, -0.028, 0.026), F + (0.012, -0.038, 0.01)], [0.011, 0.0105, 0.009]), OLIVE, "armL")


GLOVE = np.array([0.236, -0.15, 0.4])


def add_fungus(b):
    """The glove of fungus and the tail's pod, fused lumps with brackets grown out of the glove's outer side."""
    G = GLOVE; rs = np.random.RandomState(2286); away = unit(0.75, 0.25, 0.5)
    b.add("glovecore", ell(G, (0.07, 0.068, 0.076)), MINT, "armR")
    for i, d in enumerate(spread(17, turn=0.6)):
        out_ = d @ away > 0.25
        b.add(f"glovelump{i}", ell(G + d * (0.054, 0.053, 0.06), np.array([1, 1, 0.95]) * rs.uniform(0.034, 0.047), sub=3), FUNGUS if out_ else (MINT, MINT_LIGHT)[i % 2], "armR")
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 7, endpoint=False)):
        b.add(f"cuff{i}", ell(G + (0.03 * math.cos(a) - 0.016, 0.028 * math.sin(a) + 0.028, -0.062 + 0.008 * (i % 2)), (0.021, 0.021, 0.017), sub=3), (MINT, FUNGUS)[i % 2], "armR")
    for i, d in enumerate(spread(26, turn=1.3)):                                # warts
        r = np.linalg.norm(d * (0.083, 0.082, 0.09))
        b.add(f"wart{i}", ell(G + d * r, (0.0095,) * 3, sub=2), FUNGUS_DARK if d @ away > 0.25 else MINT_LIGHT, "armR")
    b.add("podcore", ell(PODC, (0.052, 0.05, 0.06)), POD, "tail")
    b.add("podneck", ell(PODC - (0, -0.002, 0.066), (0.037, 0.036, 0.03)), POD_DARK, "tail")
    # the clefts between the lumps lie in shade
    b.k.paint(lambda P: 0.75 * (1 - smoothstep(0.88, 1.06, np.linalg.norm((P - PODC) / (0.074, 0.072, 0.086), axis=1))), "#5C5A36", on=["pod"])
    b.k.paint(lambda P: 0.6 * (1 - smoothstep(0.86, 1.04, np.linalg.norm((P - GLOVE) / (0.086, 0.085, 0.094), axis=1))), "#6C7F48", on=["glove"])
    for i, d in enumerate(spread(23, turn=0.2)):
        b.add(f"podlump{i}", ell(PODC + d * (0.054, 0.052, 0.064), (rs.uniform(0.024, 0.033),) * 3, sub=3), POD, "tail")
    for i, d in enumerate(spread(30, turn=2.0)):
        b.add(f"podwart{i}", ell(PODC + d * (0.072, 0.07, 0.083), (0.0105,) * 3, sub=2), "#ABA873", "tail")


def add_brackets(b):
    G = GLOVE; tones = (FUNGUS, FUNGUS_DARK, "#A7A86C", "#C9C99A", "#8A8A5C")
    for i, (o, up, R) in enumerate((((0.036, 0.012, 0.058), (0.4, 0.05, 1), 0.068), ((0.066, 0.008, 0.006), (0.85, 0.05, 0.6), 0.06), ((0.05, 0.022, -0.046), (0.9, 0.2, 0.25), 0.05))):
        mushroom(b, f"bracket{i}", G + o, up, R, R * 0.52, "armR", lobes=(0.05, 3, i * 2.0), seg=36, colours=tones)


def add_leaves(b):
    tip = ((0, GREEN), (0.4, LEAF), (0.62, BROWN), (1, BROWN_DARK))
    # the kilt: broad leaves over the hips, green gone brown
    for i, (a, L, w) in enumerate(((44, 0.12, 0.07), (80, 0.135, 0.078), (118, 0.125, 0.075), (150, 0.115, 0.07))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([o[0] * 0.092, 0.008 + o[1] * 0.078, 0.326])
        petal(b, f"kilt{i}", p, o * (0.95, 0.85, 1) - (0, 0, 1), o + (0, 0, 0.6), L, w, tip, "body", curl=0.0, mirror=True, sway=0.06 * (-1) ** i)
    # jagged leaves down the flanks, behind the pale front
    for i, (z, L) in enumerate(((0.405, 0.062), (0.375, 0.062), (0.345, 0.055))):
        petal(b, f"flank{i}", (0.088 - 0.006 * i, -0.022, z), (-0.55, -0.6, -0.75), (0.7, -0.7, 0.1), L, 0.034, ((0, GREEN), (0.5, LEAF), (1, BROWN)), "body", curl=0.02, mirror=True)
    # the mane: rows of leaves from under the cap down the neck and the back
    n = 0
    for r, (z, R0, A, L, w) in enumerate(((0.36, (0.09, 0.088), (150, 180, 210), 0.11, 0.05), (0.42, (0.1, 0.086), (122, 146, 169, 191, 214, 238), 0.115, 0.05), (0.475, (0.088, 0.075), (100, 124, 148, 171, 194, 217, 240, 262), 0.115, 0.05),
                                          (0.535, (0.07, 0.066), (76, 104, 130, 156, 182, 208, 234, 260, 286), 0.115, 0.046), (0.59, (0.066, 0.062), (62, 92, 122, 152, 182, 212, 242, 272, 300), 0.105, 0.044))):
        for j, a in enumerate(A):
            q = math.radians(a + 5 * math.sin(3.1 * j + r)); o = np.array([math.sin(q), -math.cos(q), 0]); cy = -0.03 if r >= 3 else 0.004
            p = np.array([o[0] * R0[0], cy + o[1] * R0[1], z])
            c = (GREEN, LEAF, GREEN_DARK)[(j + r) % 3]
            petal(b, f"mane{n}", p, o * (0.3 if r < 4 else 0.12) + (0, 0.12, -1), o + (0, 0, 0.12), L * (1 + 0.16 * math.sin(2.3 * j + r)), w, ((0, GREEN_DARK), (0.45, c), (1, c)), "head" if r >= 3 else "body", curl=0.13, sway=0.08 * math.sin(4.0 * j + r), thick=0.015); n += 1
    # the shoulders: withered leaves, and a living vine over them that hangs to the breast
    for i, (p, d, L, w) in enumerate((((0.088, -0.04, 0.512), (0.85, -0.55, -0.75), 0.088, 0.066), ((0.1, 0.0, 0.52), (1, 0.05, -0.75), 0.1, 0.07), ((0.085, 0.04, 0.512), (0.85, 0.6, -0.75), 0.09, 0.066))):
        petal(b, f"pauldron{i}", p, d, np.array(d) * (1, 1, 0) + (0, 0, 0.9), L, w, ((0, BROWN_DARK), (0.5, BROWN), (1, BROWN_DARK)), "body", curl=0.08, mirror=True, shape=(0.6, 1.0, 0.95, 0.8, 0.2))
    b.add("creeper", tube([(0.135, 0.0, 0.517), (0.1, -0.032, 0.516), (0.068, -0.066, 0.495), (0.044, -0.09, 0.462), (0.034, -0.096, 0.432)], [0.007, 0.0088, 0.0088, 0.0078, 0.004], seg=8, per=4), VINE, "body", fuse=False, mirror=True, surface="leaf")
    for i, (p, d, L) in enumerate((((0.132, -0.002, 0.518), (0.8, 0.0, 0.75), 0.05), ((0.115, -0.018, 0.518), (0.1, -0.15, 1), 0.046), ((0.092, -0.04, 0.512), (0.8, -0.65, 0.35), 0.042), ((0.048, -0.086, 0.468), (0.75, -0.3, -0.8), 0.042), ((0.036, -0.096, 0.44), (-0.45, -0.1, -1), 0.04))):
        petal(b, f"sprig{i}", p, d, (0.35, -0.85, 0.35), L, 0.021, ((0, VINE), (1, "#8FBF5A")), "body", curl=0.12, mirror=True, thick=0.009)


def add_cap(b):
    at = mushroom(b, "cap", CAPC, (0, math.sin(TILT), math.cos(TILT)), 0.186, 0.118, "head")
    SPOTS = [(-8, 0.42, 0.0115), (18, 0.66, 0.0125), (42, 0.45, 0.0105), (52, 0.82, 0.014), (-30, 0.7, 0.0105), (-52, 0.5, 0.0125), (-66, 0.86, 0.0125), (76, 0.6, 0.0085), (96, 0.85, 0.0125), (8, 0.88, 0.009), (30, 0.2, 0.0085), (-95, 0.66, 0.01),
             (124, 0.55, 0.0135), (142, 0.86, 0.0105), (170, 0.66, 0.0155), (-158, 0.42, 0.0105), (-135, 0.8, 0.0145), (-176, 0.9, 0.0085), (-20, 0.93, 0.0095), (-115, 0.45, 0.009)]
    for i, (a, f, r) in enumerate(SPOTS):
        p, n = at(math.radians(a), f); u, v = axes(n)
        V, F = ell((0, 0, 0), (r * 1.15, r * 0.92, r * 0.5), sub=2)
        b.add(f"spore{i}", outward((p + V @ np.stack([u, v, n]), F)), SPORE, "head", fuse=False, glow=SPORE)


def sporepugil(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k)
    add_body(b)
    add_head(b)
    paint(b)
    add_leaves(b)
    add_cap(b)
    tree = b.skin(0.0056, 3)
    # the mouth's line, one stroke round the muzzle from cheek to cheek, turned down at its ends
    P = []
    for a in np.linspace(-1.35, 1.35, 21):
        d = np.array([math.sin(a), -math.cos(a), 0]); o = H + (0, -0.05, -0.031 - 0.012 * smoothstep(0.7, 1.35, abs(a)))
        P.append(np.array(tree.ray_cast(Vector(o + d * 0.2), Vector(-d))[0]) + d * 0.0005)
    b.add("lips", tube(P, [0.0014] + [0.0036] * 19 + [0.0014], seg=7, per=2), INK, "head", fuse=False)
    for i, (P, h, m) in enumerate((([(0.004, -0.3, 0.404), (0.03, -0.3, 0.394), (0.06, -0.3, 0.398), (0.082, -0.3, 0.418)], 0.0032, True), ([(0, -0.3, 0.462), (0, -0.3, 0.38), (0, -0.3, 0.3)], 0.003, False),
                                   ([(0.003, -0.3, 0.357), (0.022, -0.3, 0.354), (0.04, -0.3, 0.361)], 0.0025, True), ([(0.003, -0.3, 0.325), (0.022, -0.3, 0.322), (0.038, -0.3, 0.329)], 0.0025, True),
                                   ([(0.0, -0.3, 0.284), (0.025, -0.3, 0.296), (0.05, -0.3, 0.3)], 0.003, True))):
        line_on(k, tree, f"crease{i}", P, (0, 1, 0), h, CREAM_DARK, "body", mirror=m)
    b.build(voxel=0.0056, smooth=3, band=0.005, wband=0.03)
    add_arms(b)
    b.build(voxel=0.0056, smooth=3, band=0.005, name="arms")
    add_fungus(b)
    add_brackets(b)
    b.build(voxel=0.0058, smooth=2, band=0.008, name="fungus")

    CE, CW = srgb("#9FEDB2"), srgb("#F4FFF2")
    def look(u, v):
        c = np.tile(CE, (len(u), 1))
        c[np.hypot((u + 0.1) / 0.55, (v + 0.12) / 0.6) < 1] = CW
        return c
    EYE = [(-1.0, -0.66), (-0.4, -0.1), (0.25, 0.4), (1.0, 0.86), (0.96, 0.1), (0.55, -0.6), (-0.1, -0.9), (-0.65, -0.92)]
    n0 = unit(0.62, -0.78, 0.06); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, H + (0.041 * s, -0.064, 0.006), n, reach=0.0022), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.027, 0.0225), EYE, look, MASK_DARK, INK if state in ("Open", "Fierce") else "#C9D8B0", rimwide=1.2, shut=1.0, line=0.17, rings=32, segs=112, lift=-0.0012))
    k.export(out)


if __name__ == "__main__":
    sporepugil(*args())
