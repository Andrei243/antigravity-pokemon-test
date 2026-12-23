# Augurhawk (No. 6628 of our own, grown from Braviary-Hisui) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/augurhawk.py -- <the export's Augurhawk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6628-Augurhawk.jpg): Braviary's eagle grown tall and red: a white
# breast, a stern grey eye in a pale ring under a white brow, a heavy hooked beak of old ivory, a crest of long feathers that
# streams back and ends in lit pink, wings half open whose long feathers run from white through red to a pink glow, a train of
# a tail curling up at its ends, and in the air beside each wing the arcs and signs it draws as it flies.
# It stands on the frame of the three birds (glacirune.py): its measures are twice the model's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, unit, spline, on_ell, outward, tri, sibling, args

gr = sibling("glacirune"); Bird, ramp, vane, coat = gr.Bird, gr.ramp, gr.vane, gr.coat
lock = sibling("lancerow").lock
eyes_of = sibling("excavabbit").eyes_of
so = sibling("somnarna")
brush = sibling("pyropaladin").brush
ease_wings = sibling("ocellwing").ease_wings

CRIM, CRIMDK, CRIMLT = "#8E1D33", "#64162A", "#A82A40"
RED, REDLT = "#BF2E3A", "#D8463F"
WHITE, PALE, SHADE = "#C3C7D2", "#AFB2C4", "#9A97B0"
PINK, PINKLT, PINKHOT = "#EE5FB4", "#FF9FDC", "#FFC9EC"
LIT = (0.5, 0.12, 0.35)
IVORY, IVORYDK, TALON, INK = "#CFC4AC", "#9C8C74", "#DDD6C6", "#2A1620"

H, HR = np.array([0, -0.125, 1.165]), np.array([0.086, 0.1, 0.086])
SH = np.array([0.128, -0.03, 0.93])
BACK, UP = unit(0.6, 0.8, 0), np.array([0, 0, 1.0])


def add_body(b):
    b.add("breast", ell((0, -0.085, 0.86), (0.142, 0.128, 0.175), rot=(-8, 0, 0)), CRIM, "body")
    b.add("belly", ell((0, -0.055, 0.7), (0.128, 0.115, 0.16), rot=(-14, 0, 0)), CRIM, "body")
    b.add("rump", ell((0, 0.02, 0.58), (0.1, 0.1, 0.095)), CRIM, "body")
    b.add("neck", tube([(0, -0.07, 0.95), (0, -0.08, 1.04), H + (0, 0.015, -0.03)], [0.11, 0.083, 0.076]), CRIM, "head")
    b.add("head", ell(H, HR), CRIM, "head")
    b.add("crown", ell(H + (0, 0.02, 0.03), (0.07, 0.085, 0.07)), CRIM, "head")
    b.add("cheek", ell(H + (0.035, -0.03, -0.03), (0.05, 0.062, 0.05)), WHITE, "head", mirror=True)
    front = lambda P: np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] + 0.03)))
    b.paint(lambda P: inside(front(P) - 62 - 9 * tri(P[:, 2] * 11) + 60 * np.clip(0.62 - P[:, 2], 0, 1) * 2, 1.5) * (P[:, 2] < 1.12), WHITE, on=["breast", "belly", "neck"])
    # the face: white under the eye and down the throat, a flush of rose behind it, red over the brow
    def face(P):
        q = P - H; return inside(q[:, 2] - 0.004 + 0.5 * np.clip(q[:, 1] + 0.02, 0, 1), 0.004) * inside(q[:, 1] - 0.028, 0.004)
    b.paint(face, WHITE, on=["head", "neck", "crown", "cheek"])
    b.paint(lambda P: 0.75 * np.exp(-(((P[:, 1] - H[1] - 0.004) / 0.034) ** 2 + ((P[:, 2] - H[2] + 0.018) / 0.026) ** 2)) * (np.abs(P[:, 0]) > 0.03), "#B4707E", on=["head", "crown", "cheek"])


def add_coat(b, tree):
    breast = lambda a, z, r, i: (WHITE, "#B7BAC9", "#CBCFD9")[(i + 2 * r) % 3]
    rows = [(0.66, -0.04, -40, 40, 5, 0.15, 0.085), (0.73, -0.05, -50, 50, 6, 0.15, 0.085), (0.8, -0.07, -56, 56, 7, 0.15, 0.082), (0.87, -0.08, -58, 58, 7, 0.145, 0.08), (0.94, -0.08, -60, 60, 7, 0.135, 0.074), (1.0, -0.08, -64, 64, 7, 0.115, 0.064)]
    coat(b, tree, "bib", rows, breast, "body", flick=0.12)
    coat(b, tree, "throat", [(1.06, -0.09, -70, 70, 6, 0.09, 0.054)], breast, "head", flick=0.1)
    back = lambda a, z, r, i: (CRIM, CRIMDK, CRIMLT)[(i + 2 * r) % 3]
    coat(b, tree, "mantle", [(0.62, 0.0, 100, 260, 7, 0.15, 0.09), (0.7, -0.02, 92, 268, 8, 0.15, 0.09), (0.78, -0.03, 84, 276, 8, 0.15, 0.088), (0.86, -0.04, 80, 280, 8, 0.145, 0.086), (0.94, -0.05, 78, 282, 8, 0.13, 0.078)], back, "body", flick=0.14)
    coat(b, tree, "nape", [(1.01, -0.07, 82, 278, 7, 0.12, 0.064), (1.07, -0.08, 84, 276, 7, 0.11, 0.058), (1.13, -0.1, 100, 260, 6, 0.1, 0.052)], back, "head", flick=0.16)


def add_head(b):
    gr.beak(b, H + (0, 0.006, -0.012), lambda t: ramp(t, [(0, "#B4A78E"), (0.35, IVORY), (0.75, "#DAD1BD"), (1, "#8E7F68")]), IVORYDK, size=1.12)
    for s in (1, -1):
        b.add(f"nostril{s}", outward(ell(H + (0.026 * s, -0.128, 0.004), (0.004, 0.011, 0.0055), sub=2)), INK, "head", fuse=False, surface="shell")
    # the white brow, thick over the eye and running back to a point that lifts
    P = [H + np.array(p) for p in ((0.024, -0.094, 0.014), (0.058, -0.078, 0.034), (0.082, -0.036, 0.05), (0.094, 0.02, 0.064), (0.1, 0.075, 0.1))]
    b.add("brow", outward(tube(P, [0.009, 0.0165, 0.018, 0.0145, 0.002], seg=10, per=5)), "#D0D4DE", "head", fuse=False, mirror=True)
    # the cap: short feathers rising off the crown
    for i, (x, y, z, d, L, w) in enumerate(((0.0, -0.05, 0.078, (0.1, 0.5, 1), 0.1, 0.05), (0.036, -0.045, 0.07, (0.5, 0.55, 0.9), 0.095, 0.046), (-0.036, -0.045, 0.07, (-0.3, 0.55, 0.9), 0.095, 0.046), (0.0, 0.0, 0.092, (0.2, 0.7, 0.85), 0.12, 0.054), (0.05, 0.0, 0.074, (0.7, 0.7, 0.6), 0.11, 0.05), (-0.05, 0.0, 0.074, (-0.4, 0.8, 0.6), 0.11, 0.05), (0.07, 0.03, 0.03, (0.8, 0.8, 0.15), 0.11, 0.048), (-0.07, 0.03, 0.03, (-0.5, 0.95, 0.15), 0.11, 0.048), (0.0, 0.05, 0.07, (0.2, 1, 0.4), 0.13, 0.055))):
        b.add(f"cap{i}", lock(H + (x, y, z - 0.02), d, L, w, 0.026, up=(0, -0.3, 1), flick=0.18), (CRIM, CRIMLT, CRIMDK)[i % 3], "head", fuse=False)
    # the crest, traced from the drawing about the eye's place in it
    q = 0.00158
    at = lambda X, Y, x: H + BACK * (X - 338) * q + UP * (222 - Y) * q + np.array([0.8, -0.6, 0]) * x
    long = (([(345, 180), (420, 152), (500, 144), (575, 152), (618, 118), (645, 62)], 15, 0.012, 0.66), ([(350, 196), (420, 174), (495, 164), (575, 180), (645, 164), (700, 100)], 17, -0.012, 0.68),
            ([(325, 176), (365, 122), (430, 106), (492, 122), (532, 116), (558, 88)], 9.5, -0.03, 0.72), ([(365, 200), (440, 184), (500, 204), (562, 200)], 10, 0.035, 0.62),
            ([(375, 208), (450, 196), (522, 226), (560, 236), (592, 208)], 10.5, -0.036, 0.72), ([(385, 218), (440, 210), (492, 246), (532, 268), (576, 258)], 12, 0.028, 0.6), ([(385, 228), (438, 226), (472, 256), (506, 284)], 9.5, -0.02, 0.62))
    for i, (P, w, x, t0) in enumerate(long):
        L = spline([at(X, Y, x * (0.5 + 1.6 * j / len(P))) for j, (X, Y) in enumerate(P)], n=30)
        lit_feather(b, f"crest{i}", L, w * q, t0, [(0, CRIMDK), (0.25, CRIM), (0.75, RED), (1, "#DC4A62")], "head", (0.55, -0.82, 0.15), fringe=i in (0, 1, 5))
    for i, (P, w, x) in enumerate((([(338, 184), (372, 140), (440, 132)], 9, 0.02), ([(360, 176), (430, 134), (505, 142)], 10, -0.004), ([(372, 204), (445, 192), (515, 214)], 9, 0.0))):
        L = spline([at(X, Y, x) for X, Y in P], n=16); t = np.linspace(0, 1, 16); W = w * q * np.interp(t, [0, 0.3, 0.7, 1], [0.6, 1, 0.8, 0.03])
        s, f, g, _ = vane(L, W, W, (0.55, -0.82, 0.15), 0.022); b.add(f"plume{i}", s, None, "head", tint=ramp(f, [(0, PALE), (0.5, "#CDD1DB"), (1, "#C2C5D2")]) * (1 - 0.14 * (g > 0.5))[:, None], fuse=False, surface="fur")


def lit_feather(b, name, L, w, t0, stops, bone, face, fringe=False, thick=0.024, tilt=0.0, mirror=False, shape=None, keel=True):
    """A long feather whose end gives light: up to t0 of its length its own colours, past it a blade of pink that shines."""
    n = len(L); t = np.linspace(0, 1, n); W = w * np.interp(t, *(shape or ([0, 0.1, 0.45, t0, t0 + 0.05, t0 + 0.14, 0.93, 1], [0.6, 0.78, 0.9, 1.0, 0.86, 1.02, 0.5, 0.03]))); m = int(round(t0 * (n - 1)))
    s, f, g, _ = vane(L[:m + 2], W[:m + 2], W[:m + 2], face, thick, tilt); C = ramp(f, stops) * (1 - 0.27 * (g > 0.5) - 0.08 * (g < -0.5))[:, None]
    if keel:
        C = C + (srgb("#E98AB8") - C) * (0.4 * (g == 0) * smoothstep(0.2, 0.6, f))[:, None]
    b.add(name, s, None, bone, tint=C, fuse=False, mirror=mirror, surface="fur")
    k = np.maximum(W[m:], 6e-4); s, f, g, _ = vane(L[m:], k * 1.06, k * 1.06, face, thick * 1.12, tilt)
    b.add(name + "lit", s, None, bone, tint=ramp(f, [(0, "#CC3A5E"), (0.14, "#DC4A82"), (0.36, PINK), (0.75, "#F478C6"), (1, PINKLT)]) + (srgb(PINKHOT) - srgb(PINK)) * (0.7 * (g == 0) * smoothstep(0.15, 0.4, f) * smoothstep(0.95, 0.6, f))[:, None], fuse=False, glow=LIT, mirror=mirror, surface="skin")
    if fringe:                                              # two barbs torn free where the light begins
        T = np.gradient(L, axis=0)
        for j, sd in ((m - 1, 1), (m + 1, -1)):
            d = unit(*T[j]); o = unit(*np.cross(face, d)) * sd; p = L[j] + o * W[j] * 0.7
            b.add(f"{name}barb{sd}", lock(p - d * w, d + o * 0.35, w * 4.4, w * 1.1, thick * 0.7, up=face, flick=0.1), "#DA4E8E", bone, fuse=False, glow=LIT, mirror=mirror)


class Wings(gr.Wing):
    """Glacirune's wing with a higher wrist and far longer feathers."""
    EX = unit(0.86, 0.51, 0)
    ARM = [(-0.075, -0.07), (0.035, -0.02), (0.115, 0.045), (0.165, 0.14), (0.2, 0.235), (0.245, 0.255)]

    def quill(self, root, ang, length, width, stops, t0, off, bow=0.1, tilt=9.0):
        a = math.radians(ang); d, s = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)]); t = np.linspace(0, 1, 20)
        L = np.array([self.at(*(np.array(root) + d * length * f + s * length * bow * (f - f * f * 1.35)), off) for f in t])
        lit_feather(self.b, f"quill{self.count}", L, width / 2, t0, stops, "wing{s}", self.n, thick=0.019, tilt=tilt, mirror=True, shape=([0, 0.16, 0.4, 0.66, 0.8, 0.9, 0.97, 1], [0.6, 0.86, 1, 1, 0.86, 0.6, 0.27, 0.03]), keel=False); self.count += 1


def add_wings(b):
    w = Wings(b, SH); w.arm(CRIM, radii=(0.085, 0.066, 0.052, 0.045, 0.042, 0.028))
    hand = [(0, "#A9ACBE"), (0.3, WHITE), (0.53, WHITE), (0.61, "#DE6A62"), (0.68, REDLT), (0.86, RED), (1, "#D0405E")]
    inner = [(0, WHITE), (0.55, "#B9BBC9"), (0.6, CRIM), (0.86, CRIM), (1, RED)]
    def plain(f, g, s):
        return ramp(f, inner) * (1 - 0.18 * (g > 0.5))[:, None]
    for i in range(7):                                      # the inner feathers, white above and crimson below, no light in them
        t = i / 6; r = w.on(0.02 + 0.86 * t); w.feather(r + (0, -0.015), -8 + 9 * t, 0.36 + 0.17 * t, 0.092, plain, off=-0.008 + 0.0012 * i, thick=0.018)
    for i in range(8):                                      # the hand's
        t = i / 7; r = w.on(1.0) + np.array([-0.03 + 0.07 * t, -0.012 - 0.02 * t])
        w.quill(r, 1 + 24 * t ** 1.1, 0.72 + 0.17 * math.sin(math.pi * (0.1 + 0.72 * t)), 0.086 - 0.012 * t, hand, 0.64 + 0.03 * math.sin(i * 2.1), 0.002 + 0.0018 * i)
    pale = lambda f, g, s: ramp(f, [(0, SHADE), (0.5, "#B8BACA"), (1, "#CFD2DC")]) * (1 - 0.14 * (g > 0.5))[:, None]
    ruddy = lambda f, g, s: ramp(f, [(0, CRIM), (0.45, RED), (1, REDLT)]) * (1 - 0.2 * (g > 0.5))[:, None]
    dark = lambda f, g, s: ramp(f, [(0, CRIMDK), (0.5, CRIM), (1, CRIMLT)]) * (1 - 0.18 * (g > 0.5))[:, None]
    w.coverts((0.27, 0.24), 0.082, pale, 9, 0.013, far=8, near=-10, drop=0.03)
    for sg in (1, -1):                                      # red over the wrist in two falls, over the white
        for i in range(6):
            t = i / 5; r = w.on(0.62 + 0.38 * t) + np.array([0.045 * max(t - 0.6, 0) / 0.4, 0.0]); w.feather(r, -2 + 24 * t, 0.225 + 0.09 * math.sin(math.pi * t), 0.09, lambda f, g, s: ruddy(f, g, s), off=(0.024 + 0.001 * (i % 2)) * sg, tilt=9)
        for i in range(8):
            t = i / 7; r = w.on(0.12 + 0.88 * t) + (0, 0.014); w.feather(r, -14 + 34 * t ** 1.4, 0.115 + 0.075 * t, 0.076, lambda f, g, s: dark(f, g, s), off=(0.034 + 0.001 * (i % 2)) * sg, tilt=9, thick=0.02)
    for i, (t, d) in enumerate(((0.74, (-0.25, 0.9)), (0.9, (0.1, 1)), (1.0, (0.6, 0.85)), (1.0, (1.0, 0.35)))):     # points that stand off the wrist
        p = w.at(*(w.on(t) + (0.01, 0.005))); b.add(f"wristpt{i}", lock(p, w.EX * d[0] + UP * d[1], 0.095, 0.05, 0.026, up=w.n, flick=0.16), CRIMLT if i % 2 else CRIM, "wing{s}", fuse=False, mirror=True)
    add_signs(b, w)


GLYPHS = (([(-0.6, 0.7), (-0.52, 0.0), (0.0, -0.25), (0.52, 0.0), (0.6, 0.7)], [(0.0, 0.8), (0.0, -0.95)]), ([(-0.85, 0.0), (0.0, 0.55), (0.85, 0.0)], [(-0.85, 0.0), (0.0, -0.55), (0.85, 0.0)], [(-0.12, 0.0), (0.12, 0.0)]),
          ([(0.45, 0.8), (-0.4, 0.42), (-0.4, -0.42), (0.45, -0.8)], [(0.05, 0.0), (0.7, 0.0)]), ([(-0.8, 0.5), (-0.2, -0.25), (0.15, 0.3), (0.8, -0.55)], [(0.4, 0.75), (0.75, 0.6)]))


def add_signs(b, w):
    """The augury: two open arcs of light across the wing's outer half, and two great signs that stand on them."""
    nn = w.n * 0.075
    ell_ = lambda c, a, h, q, tilt: np.array([c[0] + a * math.cos(q) * math.cos(tilt) - h * math.sin(q) * math.sin(tilt), c[1] + a * math.cos(q) * math.sin(tilt) + h * math.sin(q) * math.cos(tilt)])
    for i, (c, a, h, q0, q1, tl, wd) in enumerate((((0.27, -0.17), 0.25, 0.125, -150, 30, 0.62, 0.0165), ((0.3, -0.29), 0.23, 0.115, -165, 0, 0.62, 0.014))):
        L = np.array([w.at(*ell_(c, a, h, math.radians(q), tl)) + nn * (1 + 0.25 * i) for q in np.linspace(q0, q1, 30)]); W = wd * np.interp(np.linspace(0, 1, 30), [0, 0.3, 0.75, 1], [0.1, 1, 0.8, 0.1])
        s, f, g, _ = vane(L, W, W, w.n, 0.018); b.add(f"arc{i}", s, None, "wing{s}", tint=ramp(np.abs(f - 0.5) * 2, [(0, PINKHOT), (1, PINK)]), fuse=False, glow=LIT, mirror=True, surface="skin")
    for i, (u, v) in enumerate(((0.4, 0.115), (0.475, -0.085))):
        o = w.at(u, v) + nn * 1.5
        for j, line in enumerate(GLYPHS[i]):
            O = brush([(x * 0.072, y * 0.078) for x, y in line], 0.0138, (0.6, 1, 0.9, 0.5), n=max(2, 3 * len(line)) if len(line) > 2 else None)
            b.add(f"sign{i}{j}", slab(O, o + w.n * 0.002 * j, w.EX, UP, 0.018), PINKLT, "wing{s}", fuse=False, glow=LIT, mirror=True, surface="skin")


def add_tail(b):
    """A train: broad feathers down and back from the rump, lifting at their ends where the light is."""
    d = unit(0.42, 0.9, 0); side = np.array([0.9, -0.42, 0]); q = np.array([0, 0.09, 0.56])
    for i, (x, L, drop, up, w, kind) in enumerate(((-0.21, 0.5, 0.33, 0.1, 0.045, 0), (-0.14, 0.62, 0.36, 0.14, 0.048, 1), (-0.07, 0.72, 0.38, 0.15, 0.05, 2), (0.0, 0.79, 0.385, 0.17, 0.052, 0), (0.07, 0.72, 0.37, 0.16, 0.05, 2), (0.14, 0.62, 0.34, 0.15, 0.048, 1), (0.21, 0.5, 0.3, 0.12, 0.045, 0))):
        P = [q + side * x * 0.25 + d * 0.0, q + d * L * 0.24 + side * x * 0.55 - UP * drop * 0.55, q + d * L * 0.52 + side * x * 0.9 - UP * drop * 0.92, q + d * L * 0.82 + side * x * 1.2 - UP * drop * 0.96, q + d * L * 1.02 + side * x * 1.35 - UP * (drop - up)]
        st = {0: [(0, CRIMDK), (0.4, CRIM), (1, RED)], 1: [(0, CRIM), (0.5, RED), (1, REDLT)], 2: [(0, SHADE), (0.3, WHITE), (0.7, WHITE), (0.8, REDLT), (1, "#DC4A62")]}[kind]
        lit_feather(b, f"train{i}", spline(P, n=26), w, 0.72, st, "tail", (0.25, 0.6, 0.75), thick=0.024, shape=([0, 0.1, 0.4, 0.7, 0.84, 0.94, 1], [0.5, 0.8, 1, 0.95, 0.7, 0.38, 0.03]), tilt=x * 60)
    for i, (x, L, a) in enumerate(((-0.075, 0.3, -0.35), (0.0, 0.34, 0.0), (0.075, 0.3, 0.35), (-0.035, 0.24, -0.15), (0.04, 0.24, 0.2))):
        b.add(f"rumppt{i}", lock(q + side * x + UP * (0.045 - 0.02 * (i > 2)), d * 0.75 + side * a - UP * 0.75, L, 0.095, 0.034, up=(0.2, 0.7, 0.7), flick=0.1), (CRIM, CRIMLT, CRIMDK)[i % 3], "body", fuse=False)


EYE = [(1.0, 0.3), (0.62, 0.62), (0.05, 0.5), (-0.5, 0.14), (-1.0, -0.42), (-0.55, -0.74), (0.05, -0.86), (0.62, -0.62), (0.95, -0.12)]


def augurhawk(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.5)
    add_body(b)
    gr.legs(b, [CRIM, "#C6CAD4", "#B4B7C6", "#C6CAD4"], IVORY, TALON, hip=(0.088, -0.005, 0.555), knee=(0.1, 0.055, 0.385), foot=(0.112, 0.012, 0.248), r=0.027, toes=0.115, thigh=0.083, cuff=9)
    tree = b.skin(0.0115, 3)
    add_coat(b, tree); add_head(b); add_wings(b); add_tail(b)
    b.build(voxel=0.0115, smooth=3, band=0.004, wband=0.03)
    ease_wings(k, 0.5)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    de = unit(0.7, -0.7, 0.08); p = b.out(on_ell(H, HR, de)[0])
    grey = lambda u, v: ramp(np.hypot((u + 0.05) / 0.52, (v + 0.08) / 0.72), [(0, "#6E6A7C"), (0.55, "#8F8C9E"), (0.8, "#B9B8C6"), (1.05, "#5A5668")])
    eyes_of(Bird(k), tree, p, de, (0.0215, 0.0158), EYE, [(None, "#D3D6DE", None), (so.oval(0.6, 0.86, (-0.05, -0.08), n=20), grey, None), (so.oval(0.28, 0.42, (-0.05, -0.08), n=14), "#1C141E", None), (so.oval(0.12, 0.17, (0.1, 0.12), n=8), "#FFFFFF", None)],
            "#4E1E2C", brow=(0.08, 0.4), line=0.3, fine=0.008, rim=1.13)
    k.export(out)


if __name__ == "__main__":
    augurhawk(*args())
