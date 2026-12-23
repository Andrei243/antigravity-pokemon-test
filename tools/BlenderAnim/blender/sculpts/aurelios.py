# Aurelios (No. 2381 of our own, grown from Latios) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aurelios.py -- <the export's Aurelios.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2381-Aurelios.jpg): the other of the pair Aurelias is one of, royal
# blue with a periwinkle underside and a star of pale blue on the breast; navy horns ringed with gold and pale at their
# points; wings of true feathers, each blue in a case of gold, under a row of pale coverts and a gold wrist; gold plumes at
# the shoulders, navy arms, haunches that end in golden paws, a spray of gold-tipped feathers over the root of the tail,
# and a long tail that comes round behind it to end in a fan of pale plumes with a star of its own.
# The body's frame, the panes and the star are aurelias.py's (through sibling), as Latios is built by Latias's script.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, hull, outward, sibling, args

au = sibling("aurelias")
gl, lick, ramp, horn, Pane, H = au.gl, au.lick, au.ramp, au.horn, au.Pane, au.H

BLUE, ROYAL, NAVY, PERI = "#3049AE", "#3350BC", "#1F3266", "#93A9E2"
SKY, SKY2, STAR = "#A9CDEB", "#7FA9D8", "#C6EEFF"
GOLD, GOLD2, GOLD3, INK = "#C99A38", "#EFCB6A", "#A87A28", "#10193A"
GLOW = (0.3, 0.62, 0.8)
SPINE = [(0, -0.142, 0.555), (0, -0.11, 0.505), (0, -0.086, 0.45), (0, -0.08, 0.395), (0, -0.07, 0.34), (0, -0.025, 0.275), (0, 0.055, 0.215), (-0.012, 0.15, 0.155), (-0.055, 0.225, 0.108), (-0.12, 0.245, 0.08), (-0.19, 0.21, 0.07), (-0.243, 0.135, 0.076), (-0.268, 0.05, 0.102)]
RADII = [0.033, 0.034, 0.041, 0.058, 0.066, 0.06, 0.051, 0.037, 0.029, 0.0245, 0.02, 0.0155, 0.01]
gold = lambda x, y: ramp((x + 1.7 * (600 - y)) / 130 % 1.0, [(0, GOLD), (0.3, "#DDB353"), (0.5, GOLD2), (0.75, "#D2A544"), (1, GOLD)])


def plume(root, tip, w, bow=0.05, cut=0.0, thin=1.0):
    """A feather's outline in the drawing's pixels: round at the root, widest past its middle, drawn to a point; cut: how
    much is left bare at the point, thin: its width's share (the inner, coloured leaf of a gold-edged one)."""
    r, t = np.array(root, float), np.array(tip, float); d = t - r; L = np.linalg.norm(d); d /= L; s = np.array([-d[1], d[0]])
    f = np.array([0, 0.1, 0.3, 0.5, 0.68, 0.82, 0.93]); h = np.array([0.45, 0.7, 0.92, 1, 0.9, 0.62, 0.3]) * w / 2 * thin
    e = 1 - cut; mid = lambda q: r + d * L * q * e + s * bow * L * (q * e) * (1 - q * e) * 2
    return [tuple(mid(q) + s * k) for q, k in zip(f, h)] + [tuple(mid(1.0))] + [tuple(mid(q) - s * k) for q, k in zip(f[::-1], h[::-1])]


FEATHERS = [((640, 255), (942, 30), 64), ((645, 282), (968, 114), 64), ((645, 307), (958, 196), 62), ((640, 332), (906, 286), 58), ((630, 355), (862, 352), 54), ((615, 378), (795, 414), 52),
            ((598, 398), (742, 466), 50), ((578, 413), (706, 505), 46), ((556, 428), (662, 528), 44), ((532, 438), (612, 540), 42), ((508, 446), (562, 540), 38)]
COVERTS = [((600, 288), (772, 192), 50), ((604, 314), (768, 262), 46), ((598, 340), (722, 335), 44), ((584, 364), (690, 392), 40), ((564, 386), (652, 434), 38), ((540, 404), (610, 466), 36), ((514, 420), (566, 486), 34)]
DARK = [(478, 432), (520, 402), (560, 350), (585, 300), (640, 250), (694, 218), (684, 256), (646, 284), (664, 306), (624, 326), (636, 352), (594, 366), (602, 392), (560, 402), (564, 430), (522, 436), (512, 462), (470, 456)]
LEAD = [(464, 446), (520, 420), (558, 380), (576, 322), (548, 300), (580, 260), (640, 226), (720, 172), (694, 214), (642, 250), (604, 290), (602, 342), (578, 396), (530, 434), (480, 456)]


def add_body(b, e):
    e.body(BLUE, (("neck", 0, 3, "head"), ("trunk", 2, 7, "body"), ("tail", 7, 12, "tail")))
    au.head(b, BLUE)
    e.under(PERI, ["neck", "trunk", "tail"], wide=0.52, end=0.62)
    b.paint(lambda P: inside(P[:, 2] - (H[2] - 0.026 + 0.28 * (P[:, 1] - H[1] + 0.03)), 0.0035) * inside(P[:, 1] - (H[1] + 0.03), 0.01), PERI, on=["jaw", "snout", "skull", "neck"])
    # a dark ridge of small pale scales down the back
    for i, j in enumerate(range(20, 62, 5)):
        p, n = e.line[j], -e.F[j]
        b.add(f"scale{i}", ell(p + n * e.r[j] * 0.99, (0.0065, 0.0075, 0.0085), sub=2), SKY2, "head" if j < 28 else "body", fuse=False)


ARM = [(0.054, -0.054, 0.36), (0.086, -0.028, 0.306), (0.09, -0.066, 0.252), (0.08, -0.108, 0.212)]
LEG = [(0.04, 0.035, 0.232), (0.066, 0.002, 0.178), (0.068, 0.052, 0.128), (0.066, 0.03, 0.078)]


def add_limbs(b):
    au.limbs(b, BLUE, ARM, LEG, ra=(0.03, 0.022, 0.016, 0.0155), rl=(0.046, 0.034, 0.0175, 0.018))
    b.add("haunch", ell((0.05, 0.028, 0.222), (0.036, 0.046, 0.05), rot=(28, 0, 0)), BLUE, "body", mirror=True)
    b.add("paw", ell((0.066, 0.016, 0.07), (0.0205, 0.028, 0.014)), GOLD, "body", mirror=True)
    b.paint(lambda P: inside(P[:, 2] - 0.31 - 0.5 * P[:, 1], 0.014), NAVY, on=["arm"])
    b.paint(lambda P: inside(P[:, 2] - 0.178 + 0.5 * (P[:, 1] - 0.02), 0.012), NAVY, on=["leg", "haunch"])
    b.paint(lambda P: inside(P[:, 2] - 0.106, 0.012), GOLD, on=["leg", "paw"])
    a = np.array(ARM[-1])
    for i, x in enumerate((-0.0135, 0.0, 0.0135)):
        b.add(f"finger{i}", outward(tube([a + (x * 0.7, -0.006, 0), a + (x * 1.25, -0.022, -0.008), a + (x * 1.4, -0.028, -0.022)], [0.0078, 0.007, 0.0058], seg=8, per=3)), NAVY, "arm{s}", fuse=False, mirror=True)
        b.add(f"claw{i}", lick([a + (x * 1.4, -0.028, -0.02), a + (x * 1.45, -0.029, -0.031), a + (x * 1.4, -0.022, -0.043)], [0.0054, 0.0044, 0.0008], (1, 0, 0), 0.9), GOLD2, "arm{s}", fuse=False, mirror=True, surface="shell")
        p = np.array([0.066 + x * 1.05, -0.004, 0.066])
        b.add(f"toe{i}", ell(p, (0.0078, 0.0135, 0.0088), sub=2), GOLD2, "body", fuse=False, mirror=True)
        b.add(f"toeclaw{i}", lick([p + (0, -0.009, 0), p + (0, -0.02, -0.004), p + (0, -0.026, -0.016)], [0.0056, 0.0046, 0.0008], (1, 0, 0), 0.9), "#F4E3B0", "body", fuse=False, mirror=True, surface="shell")
    # pale tufts at the elbow and the hock
    for i, (d, L) in enumerate((((0.35, 1, 0.5), 0.062), ((0.5, 1, 0.1), 0.055), ((0.3, 1, -0.25), 0.045))):
        for n, o, bone in (("elbow", np.array(ARM[1]) + (0.006, 0.0, -0.018), "arm{s}"), ("hock", np.array(LEG[2]) + (0.004, 0.0, 0.006), "body")):
            q = unit(*d); b.add(f"{n}{i}", lick([o, o + q * L * 0.45, o + q * L * 0.8 + (0, 0, 0.006), o + q * L + (0, 0, 0.014)], [0.008, 0.0115, 0.0075, 0.0008], (1, -0.3, 0), 0.5), (SKY, SKY2, SKY)[i], bone, fuse=False, mirror=True)


def add_wings(b):
    w = Pane(b, (0.038, 0.012, 0.392), (478, 432), (0.96, 0.08, 0.23), (0, 0.2, 0.97), 0.00089, bow=0.06)
    b.add("shoulder", tube([(0.034, -0.012, 0.37), w.place(500, 425), w.place(545, 372), w.place(572, 318)], [0.041, 0.028, 0.0195, 0.013]), BLUE, "wing{s}", mirror=True)
    tone = lambda x, y: ramp((x - 560) / 330, [(0, "#22357A"), (0.35, "#2C45A4"), (1, "#3A58C4")])
    for i, (r, t, wd) in enumerate(FEATHERS):
        l = 0.0026 * (i % 3)
        w.cut(f"case{i}", plume(r, t, wd), 0.005 + l, None, "wing{s}", tint=gold, surface="metal")
        w.cut(f"vane{i}", plume(r, t, wd, cut=0.17, thin=0.68), 0.0064 + l, None, "wing{s}", tint=tone)
    for i, (r, t, wd) in enumerate(COVERTS):
        l = 0.0009 * (i % 2)
        w.cut(f"rim{i}", plume(r, t, wd), 0.013 + l, None, "wing{s}", tint=gold, surface="metal")
        w.cut(f"cov{i}", plume(r, t, wd, cut=0.12, thin=0.74), 0.0152 + l, SKY, "wing{s}")
    w.cut("dark", DARK, 0.0178, NAVY, "wing{s}")
    w.cut("lead", LEAD, 0.0215, None, "wing{s}", tint=gold, surface="metal")
    # gold plumes standing off the shoulder
    for i, (d, L) in enumerate((((0.34, 0.6, 1.0), 0.13), ((0.5, 0.75, 0.7), 0.112), ((0.2, 0.42, 1.0), 0.1))):
        q = unit(*d); o = np.array([0.046, -0.028 + 0.012 * i, 0.392 - 0.006 * i])
        horn(b, f"epaulet{i}", [o, o + q * L * 0.4 + (0.006, 0.01, -0.004), o + q * L * 0.75 + (0.004, 0.008, 0), o + q * L], [0.0125, 0.0185, 0.0125, 0.001], [(0, GOLD), (0.5, GOLD2), (1, GOLD)], axis=(1, -0.5, 0), f=0.45, bone="body", surface="metal")


def add_head(b):
    X = lambda x, y, z: H + (x, y, z)
    P = [X(0.022, 0.01, 0.03), X(0.033, 0.05, 0.054), X(0.05, 0.098, 0.062), X(0.066, 0.135, 0.088), X(0.069, 0.142, 0.138)]
    R = [0.0195, 0.0205, 0.017, 0.0115, 0.001]
    band = lambda t: [(t - 0.021, NAVY), (t - 0.02, GOLD), (t + 0.02, GOLD2), (t + 0.021, NAVY)]
    horn(b, "horn", P, R, [(0, GOLD), (0.06, GOLD2), (0.061, NAVY)] + band(0.2) + band(0.36) + band(0.52) + [(0.6, NAVY), (0.7, "#5E82B8"), (0.8, SKY), (1, "#E4F4FC")])
    horn(b, "sidehorn", [X(0.036, 0.014, -0.002), X(0.056, 0.05, -0.002), X(0.078, 0.086, 0.004), X(0.092, 0.108, 0.028)], [0.0145, 0.0165, 0.012, 0.001], [(0, BLUE), (0.35, SKY2), (0.7, SKY), (1, "#E4F4FC")])
    horn(b, "brow", [X(0.012, -0.079, 0.006), X(0.029, -0.06, 0.0165), X(0.0445, -0.026, 0.028), X(0.052, 0.014, 0.034), X(0.054, 0.05, 0.044)], [0.004, 0.0076, 0.0084, 0.0066, 0.001], [(0, SKY2), (0.5, SKY), (1, SKY2)], f=0.75, surface="fur")
    # the ruff behind the jaw, and the lozenge on the brow
    for i, (x, y, z, d, L) in enumerate(((0.034, 0.02, -0.022, (0.5, 1, -0.3), 0.06), (0.026, 0.028, -0.036, (0.35, 1, -0.75), 0.058), (0.0, 0.036, -0.01, (0, 1, -0.35), 0.066), (0.0, 0.03, -0.04, (0, 1, -0.8), 0.06))):
        q = unit(*d); o = X(x, y, z)
        b.add(f"ruff{i}", lick([o - q * 0.012, o + q * L * 0.35, o + q * L * 0.72, o + q * L], [0.01, 0.0145, 0.0095, 0.0008], np.cross(q, (1, 0, 0)) if x == 0 else (1, -0.3, 0.3), 0.55), (SKY2, BLUE, ROYAL, SKY2)[i], "head", fuse=False, mirror=x > 0)
    c, n = X(0, -0.05, 0.034), unit(0, -0.62, 0.78); u = unit(0, 0.78, 0.62)
    b.add("lozenge", hull([c + u * 0.017, c - u * 0.017, c + (0.0095, 0, 0), c - (0.0095, 0, 0), c + n * 0.0065, c - n * 0.006]), STAR, "head", fuse=False, glow=GLOW)
    b.add("nostril", ell(H + (0.0085, -0.1125, -0.0135), (0.0022, 0.0034, 0.0022), sub=2), INK, "head", fuse=False, mirror=True)


def add_tail(b):
    # over the tail's root: a spray of blue feathers tipped with gold, and two pale ones under them
    r = Pane(b, (0.022, 0.085, 0.225), (600, 600), (0.66, 0.75, 0), (0, 0, 1), 0.00082, bow=0.0)
    for i, (t, w, c) in enumerate((((752, 598), 42, ROYAL), ((742, 688), 44, ROYAL), ((702, 742), 42, BLUE), ((728, 640), 40, SKY))):
        l = 0.0016 * i
        r.cut(f"spray{i}", plume((598, 612), t, w), 0.0045 + l, None, "body", tint=lambda x, y: gold(x, y), surface="metal")
        r.cut(f"sprayin{i}", plume((598, 612), t, w * 1.02, cut=0.3, thin=0.99), 0.0053 + l, c, "body")
    # the fan at its end, turned broad to both cameras
    f = Pane(b, SPINE[-1], (330, 880), (0.86, 0.5, 0), (0, 0.1, 1), 0.00091)
    root = (338, 892)
    for i, (t, w) in enumerate((((176, 655), 66), ((133, 783), 60), ((262, 716), 58), ((202, 868), 50), ((334, 764), 44))):
        l = 0.0018 * (4 - i)
        f.cut(f"fan{i}", plume(root, t, w, bow=-0.04), 0.0045 + l, None, "tail", mirror=False, tint=gold, surface="metal")
        f.cut(f"fanin{i}", plume(root, t, w, bow=-0.04, cut=0.2, thin=0.74), 0.0055 + l, SKY, "tail", mirror=False)
        if i < 3:
            q = np.array(root) + (np.array(t) - root) * 0.56; e = np.array(root) + (np.array(t) - root) * 0.36
            f.cut(f"fanmark{i}", plume(e, q + (q - e) * 0.35, w * 0.34, bow=0), 0.0064 + l, GOLD, "tail", mirror=False, surface="metal")
    S = [(root[0] - 34 + 30 * q * math.sin(a), root[1] - 34 - 30 * q * math.cos(a)) for a, q in [(math.radians(36 * i + 10), (1.0, 0.45)[i % 2]) for i in range(10)]]
    f.cut("tailstar", S, 0.0165, STAR, "tail", mirror=False, glow=GLOW)


def look(u, v):
    """An eye of pale blue light, whiter toward its middle."""
    return ramp(np.clip(np.hypot(u, v), 0, 1), [(0, "#FFFFFF"), (0.45, "#DDF6FF"), (0.95, "#7FD4F4"), (1, "#7FD4F4")])


def aurelios(src, out):
    k = Kit(src, coat="fur"); b = gl.Bird(k)
    e = au.Eon(b, SPINE, RADII)
    add_body(b, e)
    tree = b.skin(0.0062)
    e.star(tree, 0.352, 0.074, au.STAR, STAR, "#4F74C8", GLOW)
    add_limbs(b); add_wings(b); add_head(b); add_tail(b)
    au.ease(b.build(voxel=0.0062, band=0.005, wband=0.04), dict(wing=0.42, arm=0.25, tail=0.5))
    gl.eyes(b, H, au.HR, look, BLUE, INK, line="#A9CDEB", de=(0.72, -0.69, 0.12), half=(0.0265, 0.0205), glow=(0.75, 0.95, 1.0))
    k.export(out)


if __name__ == "__main__":
    aurelios(*args())
