# Gulpgorge (No. 2317 of our own, Poison) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gulpgorge.py -- <the export's Gulpgorge.glb> <out.glb>
#
# From its own drawing: a mountain of a creature slumped in its own folds, its brow leaning forward over a great bored face: heavy
# lids with pouches under small pale eyes, a full pout of lilac lips, jowls; two long whiskers from the lips' corners that hang and
# curl out; stubs of arms on its flanks; and black bands that run from its back down round its sides, the first closing under the
# chin like a collar (its own feature). Places are the side view's pixels. whiskers: how much of their length they have, for the
# female, whose are short (gulpgorgef.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, loop, srgb, inside, unit, spline, smoothstep, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
poly = sibling("voltcourser").poly
eyes5 = sibling("pharaurum").eyes5
build_worn = sibling("scimitail").build_worn

PURPLE, SHADE, LIGHT, BAND = "#4E346C", "#392552", "#60437F", "#1A1526"
LIP, LIPD, CREASE, INK = "#A06CAE", "#855395", "#4A2A60", "#150F20"
S = 0.0011


def px(X, Y):
    return np.array([(X - 705) * S, (625 - Y) * S])


def p3(x, X, Y):
    return (x, *px(X, Y))


def add_body(b):
    b.add("belly", ell(p3(0, 704, 478), (0.204, 0.212, 0.158)), PURPLE, "body")
    b.add("back", ell(p3(0, 742, 400), (0.182, 0.165, 0.19), rot=(-14, 0, 0)), PURPLE, "body")
    b.add("head", ell(p3(0, 668, 308), (0.156, 0.138, 0.126), rot=(12, 0, 0)), PURPLE, "body")
    b.add("jowl", ell(p3(0, 602, 338), (0.122, 0.068, 0.054)), PURPLE, "body")
    b.add("cheek", ell(p3(0.082, 607, 300), (0.05, 0.05, 0.052)), PURPLE, "body", mirror=True)
    b.add("chin", ell(p3(0, 582, 356), (0.1, 0.06, 0.034)), PURPLE, "body")
    # The folds it sits in: thick uneven rolls, spread widest behind
    for i, (Y, rx, ry, r, w, ph) in enumerate(((552, 0.182, 0.188, 0.025, 0.012, 0.4), (580, 0.19, 0.196, 0.03, 0.01, 1.9), (602, 0.194, 0.202, 0.026, 0.004, 3.3))):
        A = np.linspace(0, 2 * math.pi, 26, endpoint=False); c = px(712, Y)
        b.add(f"fold{i}", loop([((rx + 0.008 * math.sin(4 * a + ph)) * math.cos(a), c[0] + (ry + 0.01 * math.sin(3 * a + ph)) * math.sin(a), c[1] + w * math.sin(3 * a + ph)) for a in A], [r * (1 + 0.22 * math.sin(5 * a + ph)) for a in A], seg=14, per=4), PURPLE, "body")
    for i, (x, X, Y, r) in enumerate(((0.18, 640, 606, 0.036), (-0.176, 690, 604, 0.034), (0.04, 882, 602, 0.036), (-0.09, 886, 606, 0.036), (0.166, 770, 602, 0.03), (-0.18, 800, 604, 0.036), (0.1, 552, 606, 0.03), (-0.06, 540, 606, 0.03))):
        b.add(f"lobe{i}", ell(p3(x, X, Y), (r * 1.35, r * 1.3, r * 0.6), sub=3), PURPLE, "body")
    # The lids, the pouches under them, the nostrils' knobs
    b.add("lid", ell((0.066, -0.112, 0.4335), (0.044, 0.042, 0.0165), rot=(16, 9, 27)), PURPLE, "body", mirror=True, fuse=False)
    b.add("pouch", ell((0.07, -0.151, 0.3965), (0.031, 0.013, 0.0075), rot=(0, 12, 24)), SHADE, "body", mirror=True, fuse=False)
    b.add("nose", ell((0.0, -0.16, 0.424), (0.026, 0.022, 0.016)), PURPLE, "body")
    # Stubs of arms with three blunt fingers
    b.add("arm", tube([(0.14, -0.06, 0.305), (0.176, -0.088, 0.278), (0.194, -0.108, 0.244)], [0.037, 0.03, 0.02], seg=16), PURPLE, "arm{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.006, -0.015), (0.004, -0.002), (0.002, 0.012))):
        b.add(f"finger{i}", tube([(0.194 + dx * 0.4, -0.108 + dy, 0.242), (0.198 + dx, -0.114 + dy * 1.25, 0.219)], [0.0125, 0.0095], seg=10), PURPLE, "arm{s}", mirror=True)


BANDS = ([(663, 170), (706, 170), (706, 225), (692, 285), (666, 332), (625, 368), (575, 398), (530, 424), (500, 436), (440, 438), (440, 398), (500, 400), (525, 392), (570, 370), (615, 340), (645, 305), (662, 255), (668, 215)],
         [(790, 232), (850, 190), (870, 235), (822, 268), (800, 312), (765, 351), (725, 381), (690, 394), (666, 392), (672, 384), (700, 371), (738, 340), (768, 300), (784, 265)],
         [(876, 330), (945, 300), (950, 352), (898, 374), (868, 406), (810, 436), (755, 461), (700, 490), (663, 500), (661, 491), (690, 469), (735, 430), (790, 391), (840, 365)],
         [(896, 396), (950, 378), (955, 430), (908, 442), (888, 466), (850, 485), (803, 487), (807, 479), (845, 455), (878, 420)])


def paints(b):
    b.paint(lambda P: 0.75 * smoothstep(0.09, 0.0, P[:, 2]), SHADE)
    b.paint(lambda P: 0.55 * smoothstep(0.36, 0.47, P[:, 2]), LIGHT)
    b.paint(lambda P: 0.7 * inside(np.hypot((np.abs(P[:, 0]) - 0.067) / 0.042, (P[:, 2] - 0.413) / 0.034) - 1, 0.35) * inside(P[:, 1] + 0.09, 0.02), SHADE)
    ON = ["belly", "back", "head", "jowl", "chin", "cheek"]
    for O in BANDS:
        b.paint(poly(O, px, 0.004), BAND, on=ON)


def reach(z):
    """How much of the head bone's nod a height takes: the joint is at the crown, so the face goes only half with it."""
    return 0.5 * smoothstep(0.2, 0.36, z)


def add_lips(b, whiskers):
    """The pout, a mesh of its own: an upper lip in two lobes with a dip between, a fuller lower one; the whiskers from its corners."""
    b.add("upper", ell((0.03, -0.184, 0.378), (0.043, 0.036, 0.0275), rot=(0, 20, 18)), LIP, "head", mirror=True)
    b.add("upperm", ell((0, -0.186, 0.374), (0.03, 0.033, 0.021)), LIP, "head")
    b.add("upperc", tube([(0.04, -0.18, 0.372), (0.068, -0.163, 0.357), (0.092, -0.14, 0.343)], [0.022, 0.0165, 0.007], seg=12), LIP, "head", mirror=True)
    b.add("lower", ell((0, -0.188, 0.331), (0.066, 0.043, 0.0285)), LIP, "head"); b.add("lowers", ell((0.036, -0.18, 0.333), (0.044, 0.038, 0.0265), rot=(0, -8, 18)), LIP, "head", mirror=True)
    line = lambda x: 0.3515 - 0.0045 * np.cos(np.clip(np.abs(x) / 0.03, 0, 1) * math.pi) - 0.05 * np.clip(np.abs(x) - 0.04, 0, 1) * 1.6
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.322, 0.014), LIPD)
    b.paint(lambda P: inside(np.abs(P[:, 2] - line(P[:, 0])) - 0.0038, 0.0025), CREASE, on=["upper", "lower"])
    # Short puckers off the line, longest in the middle
    b.paint(lambda P: 0.75 * np.max([inside(np.abs(P[:, 0] - x - (P[:, 2] - 0.351) * k) - 0.0016, 0.002) * inside(np.abs(P[:, 2] - line(P[:, 0]) - (0.004 if up else -0.004)) - L, 0.004) for x, k, L, up in ((0.0, 0, 0.015, 1), (0.0, 0, 0.016, 0), (0.019, -0.35, 0.012, 0), (-0.019, 0.35, 0.012, 0))], axis=0), CREASE, on=["upper", "lower"])
    P = spline([(0.082, -0.145, 0.352), (0.118, -0.163, 0.366), (0.15, -0.18, 0.336), (0.164, -0.192, 0.276), (0.156, -0.202, 0.2), (0.158, -0.206, 0.138), (0.176, -0.204, 0.112)], n=80)
    n = max(int(80 * whiskers), 12); Q = P[:n][np.linspace(0, n - 1, 14).astype(int)]
    if whiskers < 1:                                                               # hers curl up where they end
        t = np.linspace(0, 1, 14)[:, None]; Q = Q + np.array([0.022, -0.004, 0.03]) * np.clip(t - 0.55, 0, 1) ** 1.5 * 3.2
    b.add("whisker", tube(Q, np.interp(np.linspace(0, 1, 14), [0, 0.15, 0.6, 1], [0.0125, 0.0115, 0.01, 0.0055]), seg=12, per=4), LIGHT, "head", mirror=True)
    b.k.weigh = share(0.36)


def share(least=0.0):
    def weigh(P, W, bi):
        r = reach(np.maximum(P[:, 2], least)); s = W[:, bi["body"]] + W[:, bi["head"]]; W[:, bi["head"]] = s * r; W[:, bi["body"]] = s * (1 - r)
        return W
    return weigh


ALMOND = [(-1.05, -0.1), (-0.6, 0.42), (0.0, 0.5), (0.6, 0.42), (1.06, 0.02), (0.7, -0.55), (0.05, -0.8), (-0.62, -0.62)]


def look(u, v):
    """A bored eye under its lid: dull ivory, a small grey iris half hidden."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#D8D3C0"), (len(u), 1)); r = np.hypot((u + 0.02) / 0.42, (v - 0.12) / 0.62)
    c[r < 1] = srgb("#7C7A6C"); c[r < 0.55] = srgb(INK); c[np.hypot(u - 0.14, v - 0.2) < 0.13] = srgb("#FFFFFF")
    return c


def gulpgorge(src, out, whiskers=1.0):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); paints(b); k.weigh = share()
    for s in (1, -1):
        k.decal((0.0135 * s, -0.178, 0.426), unit(0.35 * s, -0.9, 0.1), (0.0052, 0.0085), INK, eps=0.002, rings=5, segs=24)
    for p in k.parts:
        p["V"][:, 2] = np.maximum(p["V"][:, 2], 0.004)                               # it sits flat
    build_worn(b, ("lid", "pouch"), voxel=0.0058, smooth=5, band=0.006, wband=0.05)
    add_lips(b, whiskers); b.build(voxel=0.0056, smooth=5, band=0.006, name="lips", surface=k.name)
    n = unit(0.44, -0.89, 0.06)
    eyes5(b, k.name, [((0.067 * s, -0.16, 0.416), n * (s, 1, 1)) for s in (1, -1)], (0.0275, 0.0195), ALMOND, look, SHADE, "#A48BC0", rim=INK, rimwide=1.17, cut=(0.12, 0.3))
    k.export(out)


if __name__ == "__main__":
    gulpgorge(*args())
