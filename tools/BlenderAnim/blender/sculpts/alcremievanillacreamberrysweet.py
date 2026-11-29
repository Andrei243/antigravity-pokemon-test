# Alcremie's creams and sweets (62 forms) as its Vanilla Cream with the Strawberry Sweet (alcremie.py, untouched)
# through the kit's variant():
#   blender --background --factory-startup --python sculpts/alcremievanillacreamberrysweet.py -- <export> <out.glb>
# The family's two tables are here, a table an axis: CREAMS (nine) and SWEETS (seven). Every other form's script
# calls alcremies() through sibling with its own cream and sweet.
# From the pictures:
# - The cream is the body's tone (every part of cream, the eyes' lids and the mouth's ground with it), its shade at the
#   puddle's rim, and the thin swirls' colour. Three creams and the three swirls grade some parts into another colour:
#   the peak's tip, the locks' hanging ends, the gown's hem with the puddle (Mint and Lemon: lilac-white lock ends and
#   Lemon a white tip; Ruby Swirl: pink tip, ends and hem; Caramel Swirl: white tip, ends and hem; Rainbow Swirl: a
#   pink tip, golden ends and a blue hem), with the swirls running on over the grading.
# - The sweet is the pair of pieces on the puffs (the base's strawberries left out and the sweet's own added in their
#   place) AND the eyes' colour: the iris, its deep pupil and its rim, and the two dots on the brow, take the sweet's
#   colour (red with the strawberry, blue with the berries, pink with the heart, yellow with the star, green with the
#   clover, orange with the flower, purple with the ribbon). The eye's rim colour is also the mouth's ink in the base:
#   the mouth takes the sweet's dark tone with it, which reads as the same small dark mouth.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ell, slab, unit, outward, smoothstep

al = sibling("alcremie")

# --- the creams ----------------------------------------------------------------------------------------------------
#            cream       shade      swirl      the peak's tip  the locks' ends  the hem
CREAMS = {
    "Vanilla-Cream": (al.CREAM, al.SHADE, al.SWIRL, None, None, None),
    "Ruby-Cream":    ("#F6D0DE", "#E6B2C6", "#E8829E", None, None, None),
    "Matcha-Cream":  ("#E0ECC4", "#C8DAA4", "#88C454", None, None, None),
    "Mint-Cream":    ("#D4EEEC", "#B4DAD6", "#46C2C8", None, "#E4DAF0", None),
    "Lemon-Cream":   ("#F8EE88", "#E4D866", "#EED618", "#FAF8EA", "#EAE2F0", None),
    "Salted-Cream":  ("#F4F3F7", "#DAD9E4", "#98C8E4", None, None, None),
    "Ruby-Swirl":    ("#F8EFC6", "#E6DAA6", "#DE9C46", "#F2A0BA", "#EE94B0", "#F2A0BA"),
    "Caramel-Swirl": ("#F2D9A8", "#DEC08A", "#C48C44", "#FAF6EE", "#ECE4EE", "#F6F2EE"),
    "Rainbow-Swirl": ("#F8EC9C", "#E4D67C", "#C48C2A", "#F2A6BE", "#E8B424", "#98C8EE"),
}

# --- the sweets ----------------------------------------------------------------------------------------------------
#          the iris    its pupil  its rim    the brow's dots  the sweet's colours (main, second)
SWEETS = {
    "Strawberry": (al.EYE_RED, al.EYE_DEEP, al.EYE_RIM, al.BERRY_DEEP, None),
    "Berry":      ("#3478D2", "#143E8C", "#0E2C64", "#2462B4", ("#2A66C4", "#A8D0F4")),
    "Love":       ("#F07898", "#B83E5E", "#882842", "#D45878", ("#F2849C", "#FBC4D2")),
    "Star":       ("#EED41E", "#A08A0E", "#6A5A08", "#C4A414", ("#F8DE24", "#FFF2A0")),
    "Clover":     ("#4CAA38", "#22661A", "#164812", "#3A8A2C", ("#7CC84A", "#3E9230")),
    "Flower":     ("#F07A22", "#A64810", "#78320A", "#D65E16", ("#F27426", "#F8E23E")),
    "Ribbon":     ("#A682D0", "#684896", "#48306E", "#8A66B6", ("#BC92DA", "#9A6CC2")),
}

BERRY_AT = np.array([0.14, -0.032, 0.462])      # where the base's strawberry sits on the +X puff
THICK = 0.024                                   # a sweet's plates: over 0.03 of the model's height of 0.6 at their rim


# --- the creams' grading -------------------------------------------------------------------------------------------
def az(P):
    return np.arctan2(P[:, 0], -P[:, 1])


def peak_swirl(P):
    return al.stripes(az(P) * 2 / (2 * math.pi) + P[:, 2] / 0.07, 0.085)


def lock_swirl(P):
    X = np.abs(P[:, 0]) - 0.15
    return al.stripes(np.arctan2(X, -P[:, 1]) / (2 * math.pi) + P[:, 2] / 0.075, 0.1)


def gown_swirl(P):
    return al.stripes(az(P) * 3 / (2 * math.pi) + P[:, 2] / 0.08, 0.09) * (P[:, 2] > 0.03)


def grade(k, swirl, tip, ends, hem):
    """Each grading laid over the base's paint, and the swirls laid again over it, as the pictures run them on."""
    if tip:
        m = lambda P: smoothstep(0.47, 0.53, P[:, 2])
        k.paint(m, tip, on=["peak"])
        k.paint(lambda P: m(P) * peak_swirl(P), swirl, on=["peak"])
    if ends:
        m = lambda P: smoothstep(0.24, 0.19, P[:, 2])
        k.paint(m, ends, on=["lock"])
        k.paint(lambda P: m(P) * lock_swirl(P), swirl, on=["lock"])
    if hem:
        m = lambda P: smoothstep(0.075, 0.035, P[:, 2])
        k.paint(m, hem, on=["gown", "puddle"])
        k.paint(lambda P: m(P) * gown_swirl(P), swirl, on=["gown"])


# --- the sweets' pieces --------------------------------------------------------------------------------------------
def frame(side):
    """Where a sweet sits on a puff and the plane it faces in: out, forward and a little up, as the strawberry leans."""
    f = unit(0.4 * side, -1.0, 0.45)
    ex = np.cross((0.0, 0.0, 1.0), f); ex /= np.linalg.norm(ex)
    ez = np.cross(f, ex)
    return BERRY_AT * np.array([side, 1, 1]), ex, ez, f


def ring(n, r, start=90.0):
    return [(r(a) * math.cos(a), r(a) * math.sin(a)) for a in
            (math.radians(start) + 2 * math.pi * i / n for i in range(n))]


def berries(k, nm, at, ex, ez, f, main, light):
    """Three blueberries in a cluster and a fourth over them, each with a pale glint."""
    for j, (a, b, r) in enumerate(((-0.02, -0.012, 0.021), (0.02, -0.012, 0.021), (0.0, 0.004, 0.02),
                                   (0.0, -0.032, 0.019))):
        c = at + ex * a + ez * b + f * (0.012 if j == 2 else 0.0)
        k.add(f"blueberry{j}{nm}", outward(ell(c, (r, r, r))), main, "head", fuse=False, surface="skin")
        g = c + f * r * 0.8 + ez * r * 0.3 + ex * r * 0.25
        k.add(f"glint{j}{nm}", outward(ell(g, (0.0075, 0.0075, 0.0075))), light, "head", fuse=False, surface="skin")


def heart(k, nm, at, ex, ez, f, main, light):
    """A plump heart, a paler heart laid on its face."""
    def outline(s):
        pts = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x * s, (y + 2) * s))
        return pts
    k.add("heart" + nm, slab(outline(0.0032), at, ex, ez, THICK), main, "head", fuse=False, surface="skin")
    k.add("heartface" + nm, slab(outline(0.0015), at + f * (THICK / 2 + 0.0015) + ez * 0.008 + ex * 0.008, ex, ez,
                                 0.004), light, "head", fuse=False, surface="skin")


def star(k, nm, at, ex, ez, f, main, light):
    """A five-pointed star, thick, with a paler star on its face."""
    def pts(R, r):
        return [((R, r)[i % 2] * math.cos(math.pi / 2 + math.pi * i / 5),
                 (R, r)[i % 2] * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)]
    k.add("star" + nm, slab(pts(0.054, 0.025), at, ex, ez, THICK + 0.004), main, "head", fuse=False, surface="skin")
    k.add("starface" + nm, slab(pts(0.026, 0.012), at + f * (THICK / 2 + 0.0035), ex, ez, 0.004), light, "head",
          fuse=False, surface="skin")


def clover(k, nm, at, ex, ez, f, main, dark):
    """Four leaves, light and dark in turn, each a rounded leaf from the middle out."""
    for j in range(4):
        a = math.radians(45 + 90 * j)
        d = np.array([math.cos(a), math.sin(a)])
        side_ = np.array([-d[1], d[0]])
        leaf = []
        for i in range(24):
            t = 2 * math.pi * i / 24
            p = d * (0.024 + 0.024 * math.cos(t)) + side_ * 0.019 * math.sin(t)
            leaf.append((p[0], p[1]))
        k.add(f"clover{j}{nm}", slab(leaf, at + f * (0.003 * (j % 2)), ex, ez, THICK),
              (main, dark)[j % 2], "head", fuse=False, surface="skin")


def flower(k, nm, at, ex, ez, f, main, middle):
    """Five round petals and a yellow middle."""
    pts = ring(60, lambda a: 0.048 * (0.74 + 0.26 * math.cos(5 * (a - math.pi / 2))))
    k.add("flower" + nm, slab(pts, at, ex, ez, THICK), main, "head", fuse=False, surface="skin")
    k.add("flowermid" + nm, outward(ell(at + f * (THICK / 2), (0.016, 0.016, 0.016))), middle, "head", fuse=False,
          surface="skin")


def ribbon_bow(k, nm, at, ex, ez, f, main, knot):
    """A bow: two broad lobes and a knot between them, tipped a little round."""
    bow = [(0.0, 0.012), (0.024, 0.03), (0.048, 0.032), (0.06, 0.012), (0.058, -0.014), (0.044, -0.032),
           (0.022, -0.028), (0.0, -0.012), (-0.022, -0.028), (-0.044, -0.032), (-0.058, -0.014), (-0.06, 0.012),
           (-0.048, 0.032), (-0.024, 0.03)]
    t = math.radians(-14)
    ex2, ez2 = ex * math.cos(t) + ez * math.sin(t), -ex * math.sin(t) + ez * math.cos(t)
    k.add("bow" + nm, slab(bow, at, ex2, ez2, THICK), main, "head", fuse=False, surface="skin")
    k.add("bowknot" + nm, outward(ell(at + f * 0.006, (0.016, 0.016, 0.018))), knot, "head", fuse=False,
          surface="skin")


PIECES = {"Berry": berries, "Love": heart, "Star": star, "Clover": clover, "Flower": flower, "Ribbon": ribbon_bow}


# --- the family ----------------------------------------------------------------------------------------------------
def alcremies(src, out, cream, sweet):
    body, shade, swirl, tip, ends, hem = CREAMS[cream]
    iris, pupil, rim, dots, pair = SWEETS[sweet]
    recolor = {al.CREAM: body, al.SHADE: shade, al.SWIRL: swirl,
               al.EYE_RED: iris, al.EYE_DEEP: pupil, al.EYE_RIM: rim, al.BERRY_DEEP: dots}
    recolor = {a: b for a, b in recolor.items() if a != b}

    def own(k):
        grade(k, swirl, tip, ends, hem)
        if pair:
            for side, nm in ((1, "R"), (-1, "L")):
                PIECES[sweet](k, nm, *frame(side), *pair)

    return variant("alcremie", "alcremie", src, out, recolor=recolor, skip=("berry*",) if pair else (), own=own)


if __name__ == "__main__":
    alcremies(*args(), "Vanilla-Cream", "Berry")
