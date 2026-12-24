# Alcremie's creams and sweets (62 forms): alcremie.py's own sculpt handed another cream and another sweet.
#   blender --background --factory-startup --python sculpts/alcremievanillacreamberrysweet.py -- <export> <out.glb>
# The family's two tables are here, a table an axis: CREAMS (nine) and SWEETS (seven). Every other form's script
# calls alcremies() through sibling with its own cream and sweet.
# From the pictures: the cream is the body's tone, its shade at the puddle's rim and the swirls' colour, and three
# creams and the three swirls grade the peak's tip, the locks' ends or the hem into another; the sweet is the pair of
# pieces on the puffs and the colour of the eyes and the brow's dots.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import args, sibling, ell, slab, unit, outward

al = sibling("alcremie")

# --- the creams ----------------------------------------------------------------------------------------------------
#            cream       shade      swirl      the peak's tip  the locks' ends  the hem
CREAMS = {
    "Vanilla-Cream": al.VANILLA,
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
    "Strawberry": (*al.STRAWBERRY, None),
    "Berry":      ("#3478D2", "#143E8C", "#0E2C64", "#2462B4", ("#2A66C4", "#A8D0F4")),
    "Love":       ("#F07898", "#B83E5E", "#882842", "#D45878", ("#F2849C", "#FBC4D2")),
    "Star":       ("#EED41E", "#A08A0E", "#6A5A08", "#C4A414", ("#F8DE24", "#FFF2A0")),
    "Clover":     ("#4CAA38", "#22661A", "#164812", "#3A8A2C", ("#7CC84A", "#3E9230")),
    "Flower":     ("#F07A22", "#A64810", "#78320A", "#D65E16", ("#F27426", "#F8E23E")),
    "Ribbon":     ("#A682D0", "#684896", "#48306E", "#8A66B6", ("#BC92DA", "#9A6CC2")),
}

THICK = 0.024                                   # a sweet's plates, before SIZE
SIZE = 1.42                                     # the pieces below were drawn on a smaller sculpt


# --- the sweets' pieces --------------------------------------------------------------------------------------------
def frame(spot):
    """Where a sweet sits on a puff and the plane it faces in: out, forward and a little up, as the strawberry leans."""
    (x, y, d), lean = spot
    t = unit(*(al.UP * 0.34 + al.E * lean * 1.6 + al.N * 0.86))
    ex = unit(*np.cross((0.0, 0.0, 1.0), t))
    return np.array(al.at(x, y, d)) + unit(*(al.UP * 0.5 + al.N * 0.8 + al.E * lean * 1.4)) * 46 * al.Q, ex, np.cross(t, ex), t


class Grown:
    """The kit as the pieces see it: what they add is grown about the sweet's own middle."""
    def __init__(self, J, at):
        self.J, self.at = J, at

    def add(self, name, shape, colour, bone, fuse=False, surface="skin"):
        V, F = shape
        self.J(name, (self.at + (np.array(V) - self.at) * SIZE, F), bone, colour, surface)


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
    *eyes, pair = SWEETS[sweet]

    def sweets(J):
        for spot, nm in zip(al.SPOTS, "LR"):
            at, ex, ez, f = frame(spot)
            PIECES[sweet](Grown(J, at), nm, at, ex, ez, f, *pair)

    al.alcremie(src, out, cream=CREAMS[cream], sweet=tuple(eyes), sweets=sweets if pair else al.strawberries)


if __name__ == "__main__":
    alcremies(*args(), "Vanilla-Cream", "Berry")
