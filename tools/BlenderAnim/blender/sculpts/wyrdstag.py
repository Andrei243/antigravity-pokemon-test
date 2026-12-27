# Wyrdstag (No. 2899 of our own, grown from Wyrdeer) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wyrdstag.py -- <the export's Wyrdstag.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2899-Wyrdstag.jpg, whose near antler is traced here in its own
# pixels) and the side view of its three-view sheet: Wyrdeer grown into the old lord of the hills: a mottled grey stag
# whose pale beard has become a mantle from the poll over the shoulders to the knees, and whose antlers have become a
# black crown of many tines with six lit orbs hanging in their crooks. Its eyes are lights.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho, sh = sibling("hoarsteed"), sibling("shadesteed")
M, Limb, ramp, Bird, cutout, so, ex, tone, tress, tier = ho.M, ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.tress, ho.tier
antler = sh.antler
Mane = sibling("glacipincer").Mane
build_worn = sibling("scimitail").build_worn

GREY, PALE, DARK = "#787C83", "#9CA0A6", "#555961"
WHITE, WHITED = "#BCC8D4", "#8E99AB"
FUR = [(0, "#A6B2C0"), (0.35, "#B7C3CF"), (0.75, "#C0CBD6"), (1, "#CFD8E0")]
HOOF, HORN = ("#211D1E", "#4C4546", "#121011"), ("#2E3844", "#5E6D7A", "#242D37")          # two blacks, since the shiny one's antlers are brown over the same dark hooves
INK = "#1B1F26"
ORB = (0.35, 0.75, 1.0)

TRUNK = Limb(M, [(0.268, 0.5, 0.05, 0, 0.05), (0.235, 0.495, 0.1, 0, 0.095), (0.15, 0.49, 0.127, 0, 0.122), (0.02, 0.476, 0.132, 0, 0.125), (-0.1, 0.474, 0.143, 0, 0.128), (-0.18, 0.478, 0.135, 0, 0.118), (-0.23, 0.482, 0.085, 0, 0.075)], ref=(0, 0, 1))
FORE = Limb(M, [(-0.165, 0.48, 0.09, 0.076, 0.062), (-0.168, 0.375, 0.064, 0.084, 0.052), (-0.17, 0.285, 0.046, 0.087, 0.041), (-0.172, 0.225, 0.044, 0.088, 0.041), (-0.167, 0.16, 0.034, 0.088, 0.034), (-0.17, 0.075, 0.036, 0.089, 0.036), (-0.174, 0.05, 0.036, 0.089, 0.036)])
HIND = Limb(M, [(0.18, 0.49, 0.115, 0.07, 0.064), (0.168, 0.37, 0.083, 0.083, 0.06), (0.2, 0.285, 0.055, 0.087, 0.045), (0.232, 0.232, 0.044, 0.088, 0.038), (0.224, 0.16, 0.034, 0.088, 0.034), (0.212, 0.075, 0.036, 0.089, 0.036), (0.208, 0.05, 0.036, 0.089, 0.036)])
SKULL = Limb(M, [(-0.215, 0.805, 0.05, 0, 0.05), (-0.255, 0.808, 0.08, 0, 0.074), (-0.305, 0.796, 0.081, 0, 0.074), (-0.352, 0.768, 0.063, 0, 0.056), (-0.4, 0.741, 0.049, 0, 0.044), (-0.432, 0.727, 0.036, 0, 0.034)], ref=(0, -0.35, 0.93))


def add_body(b):
    b.add("trunk", TRUNK.shape(28), GREY, "body"); b.add("fore", FORE.shape(20), GREY, "leg{s}", mirror=True); b.add("hind", HIND.shape(20), GREY, "hind{s}", mirror=True)
    # the mass of the mantle and the beard
    b.add("fleece0", ell((0, -0.115, 0.575), (0.142, 0.155, 0.105)), WHITE, "body"); b.add("fleece1", ell((0, -0.262, 0.53), (0.142, 0.142, 0.175)), WHITE, "body")
    b.add("fleece2", ell((0, -0.262, 0.385), (0.092, 0.088, 0.12)), WHITE, "body"); b.add("fleecethroat", tube([(0, -0.27, 0.735), (0, -0.312, 0.66), (0, -0.33, 0.58)], [0.05, 0.078, 0.07]), WHITE, "head")
    b.add("fleeceneck", tube([(0, -0.17, 0.62), (0, -0.215, 0.71), (0, -0.24, 0.78)], [0.125, 0.104, 0.074]), WHITE, "head")
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.375, 0.012) * inside(np.abs(P[:, 1] - 0.03) - 0.17, 0.02) * inside(np.abs(P[:, 0]) - 0.085, 0.015), "#A3A9B6", on=["trunk"])
    # mottles: broken bands of the paler grey over the flank, the haunch and the shoulder
    def mottle(P):
        y, z = P[:, 1], P[:, 2]; n = np.sin(46 * y + 24 * z + 2.2 * np.sin(31 * z)) + np.sin(52 * z - 21 * y + 2.6 * np.sin(27 * y + 1)) + 0.5 * np.sin(88 * y + 61 * z); return 0.75 * smoothstep(0.35, 0.75, n) * smoothstep(0.27, 0.36, z)
    b.paint(mottle, PALE, on=["trunk", "fore", "hind"])
    b.paint(lambda P: 0.55 * smoothstep(0.06, 0.03, np.abs(P[:, 0])) * (P[:, 2] < 0.4), DARK, on=["fore", "hind"])
    b.paint(lambda P: inside(P[:, 2] - 0.166 - 0.017 * np.sin(7 * np.arctan2(np.abs(P[:, 0]) - 0.088, P[:, 1] - np.where(P[:, 1] < 0, -0.17, 0.215))), 0.006), WHITE, on=["fore", "hind"])


def add_skull(b):
    b.add("skull", SKULL.shape(24), GREY, "head"); b.add("cheek", ell((0.038, -0.285, 0.765), (0.036, 0.055, 0.045)), GREY, "head", mirror=True)
    b.add("lip", ell((0, -0.41, 0.707), (0.034, 0.038, 0.019), rot=(24, 0, 0)), "#A3A9B2", "head")
    b.paint(lambda P: 0.9 * inside(P[:, 1] + 0.375, 0.02) * inside(P[:, 2] - 0.75, 0.015), "#AFB6BF", on=["skull", "lip"])
    b.paint(lambda P: 0.85 * inside(((P[:, 1] + 0.322) / 0.052) ** 2 + ((P[:, 2] - 0.808 + 0.25 * (P[:, 1] + 0.322)) / 0.037) ** 2 - 1, 0.16) * (np.abs(P[:, 0]) > 0.03), "#A9B0B8", on=["skull"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.0, np.abs(P[:, 0])) * (P[:, 2] > 0.77), DARK, on=["skull"])


def add_face(b, tree):
    V, F = ell((0, -0.44, 0.746), (0.03, 0.022, 0.0215), rot=(20, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)); b.add("nose", outward((V, F)), None, "head", tint=tone(V, F, ("#2B2627", "#6B6364", "#171415")), fuse=False, surface="skin")
    for s in (1, -1):
        L = [np.array(tree.find_nearest(Vector((x * s, y, z)))[0]) for x, y, z in ((0.002, -0.446, 0.716), (0.02, -0.438, 0.712), (0.035, -0.412, 0.712), (0.044, -0.38, 0.72))]
        b.add(f"mouth{s}", outward(tube(spline(L, n=12), np.interp(np.linspace(0, 1, 12), [0, 0.6, 1], [0.0036, 0.0036, 0.0014]), seg=6, per=1)), "#3A3F48", "head", fuse=False)
        # the ears: long leaves held out and a little down, pale within
        for nm, k, c, dy in (("ear", 1.0, GREY, 0.0), ("earin", 0.66, "#847E86", -0.0085)):
            P = [(0.05 * s, -0.232 + dy, 0.845), (0.1 * s, -0.226 + dy, 0.858), (0.15 * s, -0.222 + dy, 0.852), (0.198 * s, -0.215 + dy, 0.828)]; P = P if k == 1 else [P[0], P[1], P[2], (0.182 * s, -0.217 + dy, 0.838)]
            V, F = tube(P, np.array([0.022, 0.038, 0.034, 0.003]) * k, seg=12, per=5); V[:, 1] = -0.226 + dy + (V[:, 1] + 0.226 - dy) * 0.32; b.add(f"{nm}{s}", outward((V, F)), c, "ear" + "RL"[s < 0], fuse=False, surface="fur")


# --- the crown: the drawing's near antler in the pixels of its own enlargement (twice, from 280, 20), its smallest tines
# left out so that air stands between the others -----------------------------------------------------------------------
BEAMS = [[(660, 625, 33), (590, 562, 32), (480, 545, 29), (380, 505, 28), (300, 440, 28), (250, 360, 28), (180, 285, 24), (150, 220, 21), (148, 130, 17), (200, 22, 1)],
         [(262, 350, 28), (268, 240, 20), (300, 150, 16), (395, 50, 1)],
         [(310, 440, 25), (190, 390, 20), (105, 340, 18), (58, 260, 15), (30, 190, 13), (36, 110, 1)], [(120, 352, 16), (60, 352, 14), (4, 318, 1)],
         [(500, 540, 25), (442, 470, 21), (424, 390, 19), (430, 300, 17), (458, 215, 14), (520, 150, 1)], [(425, 340, 16), (385, 290, 13), (372, 220, 1)],
         [(610, 575, 23), (558, 495, 19), (540, 420, 16), (548, 350, 13), (580, 290, 1)], [(655, 600, 25), (676, 535, 20), (690, 465, 15), (668, 385, 1)],
         [(480, 552, 24), (390, 590, 21), (310, 628, 18), (235, 618, 16), (165, 570, 14), (120, 490, 1)], [(315, 628, 16), (240, 672, 13), (150, 676, 1)]]
ORBS = [(338, 236), (262, 528), (622, 440)]


def crown(gx, gy, s, fwd=0.0):
    """A place of the drawing's antler, on the right (s 1) or the left (-1). Both of the game's cameras look along one
    slant of it, so the right one leans back as it goes out and the left one stands square: each is seen broad."""
    x = max(0.036 + (660 - gx) * 0.00073, 0.014); z = 0.855 + (625 - gy) * 0.00066; return np.array([x * s, -0.262 + (0.2 if s > 0 else -0.03) * x + 0.1 * (z - 0.855) - fwd, z])


def add_crown(b):
    for s in (1, -1):
        for i, B in enumerate(BEAMS):
            f = 0.05 if i == 7 else 0.0; m = len(B)
            antler(b, f"beam{i}{s}", [crown(x, y, s, f * j / (m - 1)) for j, (x, y, r) in enumerate(B)], [max(r * 0.00086, 0.0125) if r > 1 else 0.001 for x, y, r in B], HORN, "head", n=4 * m if m > 4 else 11, seg=9, ref=(0.2, -1, 0) if s > 0 else (0.03, -1, 0), flat=0.85)
        for i, (x, y) in enumerate(ORBS):
            p = crown(x, y, s); V, F = ell(p, (0.034, 0.034, 0.034), sub=3); g = (V - p) @ unit(0.2, -0.6, 0.5) / 0.034
            b.add(f"orb{i}{s}", (V, F), None, "head", tint=ramp(g, [(-1, "#4B9BDD"), (-0.1, "#7CC2F5"), (0.55, "#B2E1FD"), (0.9, "#F0FBFF")]), fuse=False, glow=ORB, surface="skin")


# --- the fur ---------------------------------------------------------------------------------------------------------
def add_fur(b, tree):
    f = Mane(b, tree); rs = np.random.RandomState(2899)
    def at(x, y, z, frm):
        """The skin seen from a side: frm the way out of the middle."""
        d = unit(*frm); h = tree.ray_cast(Vector(np.array([x, y, z]) + d * 0.4), Vector(-d)); return np.array(h[0]) if h[0] is not None else np.array([x, y, z])
    # over the back, the last row first; then forward and up to the poll
    for r, (y, z, A, way, L, w) in enumerate(((-0.03, 0.56, (-84, -44, 0, 44, 84), (0.75, -0.5), 0.2, 0.125), (-0.115, 0.565, (-100, -62, -22, 22, 62, 100), (0.6, -0.9), 0.26, 0.122), (-0.18, 0.67, (-104, -56, 0, 56, 104), (0.6, -1), 0.24, 0.118), (-0.22, 0.765, (-96, -34, 34, 96), (0.55, -1), 0.19, 0.105))):
        for a in A:
            a = math.radians(a + rs.uniform(-5, 5)); o = (math.sin(a), 0.0, math.cos(a))
            if r > 1: o = (math.sin(a), max(math.cos(a), -0.35), 0.15)
            f.tuft("mantle", at(0, y, z, o), (0.25 * math.sin(a), way[0], way[1]), L * rs.uniform(0.88, 1.15), w, FUR, "head" if r > 1 else "body", flick=0.028, thick=0.11)
    # the breast, from the lowest row up
    for r, (z, wide, n, L, w) in enumerate(((0.4, 0.06, 3, 0.2, 0.1), (0.525, 0.115, 5, 0.27, 0.112), (0.655, 0.11, 5, 0.27, 0.11))):
        for i in range(n):
            q = (i + 0.5) / n * 2 - 1; q += 0.12 * (r % 2) - 0.06; p = at(wide * q * 1.1, -0.2, z + 0.012 * math.sin(4 * i + r), (0.75 * q, -1, 0)); f.tuft("beard", p, (0.12 * math.sin(5 * i + r) - 0.25 * q, 0.02, -1), L * rs.uniform(0.88, 1.12), w, FUR, "head" if r > 1 else "body", flick=0.024, thick=0.11)
    # the beard proper: three long waved falls from the chin, over all the rest
    for i, (x, L, w, a) in enumerate(((0.0, 0.42, 0.06, 0.02), (0.042, 0.36, 0.052, -0.018), (-0.042, 0.34, 0.052, 0.018))):
        P = [np.array([x + a * math.sin(t * 6.5), -0.392 + 0.055 * t, 0.702 - L * t]) for t in np.linspace(0, 1, 7)]
        for q in P[1:]:                                                      # they lie on the breast, not before it
            h = tree.ray_cast(Vector((q[0], -1, q[2])), Vector((0, 1, 0))); q[1] = min(h[0][1] - 0.02, -0.37) if h[0] is not None else q[1]
        for q in P:
            q[1] -= 0.012 * (i == 0)
        tress(b, f"fall{i}", P, [w * 0.34, w * 0.46, w * 0.52, w * 0.5, w * 0.42, w * 0.26, 0], [w * 0.26, w * 0.3, w * 0.3, w * 0.28, w * 0.22, w * 0.14, 0], "head", stops=[(0, "#A9B5C3"), (0.4, "#BECAD5"), (1, "#D0D9E1")], ridges=3, face=(0, -1, 0.1), n=20, m=14, seed=i * 2.0, deep=0.2)
    # the tail: curled up, grey above, a brush of white beneath and at its end
    C = [(0, 0.235, 0.535), (0.005, 0.305, 0.522), (0.02, 0.362, 0.545), (0.035, 0.385, 0.605), (0.04, 0.378, 0.67)]
    tress(b, "tail", C, [0.036, 0.043, 0.045, 0.034, 0], [0.034, 0.038, 0.036, 0.025, 0], "tail", stops=[(0, GREY), (0.45, "#8A8E95"), (0.7, WHITE), (1, "#D8E0E8")], ridges=3, face=(0.7, 0.5, 0.5), n=18, m=14, seed=1, deep=0.18)
    for i, (P, w) in enumerate((([(0.005, 0.27, 0.51), (0.012, 0.325, 0.485), (0.02, 0.375, 0.487), (0.026, 0.412, 0.515)], 0.056), ([(0.012, 0.315, 0.512), (0.026, 0.37, 0.52), (0.038, 0.41, 0.556), (0.044, 0.42, 0.605)], 0.056), ([(0.02, 0.35, 0.53), (0.012, 0.372, 0.575), (0.01, 0.362, 0.62), (0.012, 0.345, 0.648)], 0.046))):
        tress(b, f"brush{i}", P, [w * 0.4, w * 0.5, w * 0.36, 0], [w * 0.26, w * 0.28, w * 0.18, 0], "tail", stops=FUR, ridges=3, face=(0.8, 0.3, -0.3), n=12, m=12, seed=i, deep=0.2)


def add_feet(b):
    for tag, y, bone, sd in (("fore", -0.172, "leg{s}", 3), ("hind", 0.21, "hind{s}", 8)):
        ho.hoof(b, tag + "hoof", (0.089, y - 0.006), 0.043, 0.056, HOOF, bone, ahead=0.42, cleft=0.34, m=28)
        def S(u, s, y=y):
            a = 2 * math.pi * np.asarray(u, float); r = 0.0335 + 0.022 * np.clip(np.asarray(s, float), 0, 1) ** 1.2 * (1 + 0.45 * np.clip(-np.cos(a), 0, 1)); return np.stack(np.broadcast_arrays(0.089 + r * np.sin(a), y - r * np.cos(a) + 0.004 * np.asarray(s), 0.128 - 0.09 * np.asarray(s)), -1)
        tier(b, tag + "sock", S, 9, lambda u: 0 * u, lambda u: 0 * u + 0.98, bone, (WHITED, WHITE, "#D8E0E8"), deep=0.38, bump=0.006, thick=0.012, rise=0.004, per=5, nv=6, seed=sd, closed=True, tilt=0, mirror=True, mix=0.4)


def wyrdstag(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); skin = b.skin(0.009); add_skull(b); tree = b.skin(0.0085)
    add_face(b, tree); add_crown(b); add_fur(b, skin); add_feet(b)
    def weigh(P, W, bi):                                                      # the neck follows the head more and more on its way up
        h = W[:, bi["head"]] * (1 - smoothstep(0.58, 0.74, P[:, 2])) * smoothstep(-0.36, -0.29, P[:, 1]); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh
    big = b.grow((0, -0.2, 0.785), 1.13, keep=("fleece", "mantle", "beard", "fall", "beam", "orb")); tree = b.skin(0.0085)       # the head a little larger than drawn
    build_worn(b, ["fall", "beard", "mantle"], voxel=0.0085, smooth=4, band=0.006, wband=0.05)
    almond = [(-1.0, -0.5), (-0.5, 0.25), (0.05, 0.66), (0.6, 0.6), (1.0, 0.2), (0.6, -0.5), (0.0, -0.78), (-0.55, -0.72)]
    look = lambda u, v: ramp(np.hypot(u + 0.1, v), [(0, "#6FB4E6"), (0.2, "#7FC2EE"), (0.3, "#D6F2FE"), (0.7, "#C2E9FC"), (1, "#8CCAF2")])
    ex.eyes_of(b, tree, big((0.066, -0.324, 0.8)), (0.82, -0.56, 0.1), (0.0425, 0.028), almond, [(None, look, ORB)], "#31465C", brow=(0.12, 0.45), line=0.32, rim=1.26, shut=INK)
    k.export(out)


if __name__ == "__main__":
    wyrdstag(*args())
