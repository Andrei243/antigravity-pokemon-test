# Cramorant-Gulping sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cramorantgulping.py -- <the export's Cramorant-Gulping.glb> <out.glb>
# A form of the base with changes: cramorant.py's body, ruff, wings, tail feathers and legs as they are (through
# sibling), and above the neck a head thrown back with its beak open round its catch. From the references: the neck
# stretched straight up, thick; the head tipped back past upright so the beak points up and a little back, held wide
# open (some 35 degrees), its inside dark; an Arrokuda in it, brown with pale bands, its two-lobed brown tail fin
# sticking out past the beak's tip; the green eye wide, its pupil a short black dash; the crest's feathers hanging
# behind the head. The head is turned some 35 degrees so that the +X eye faces the front camera and the -X eye the
# back one. The game's sculptor has the Arrokuda's snout out of the beak; the pictures show its tail: they win.
# cramorant_prey(src, out, prey) builds both catches; cramorantgorging.py is the Pikachu.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, slab, srgb, unit, eye_look, args, blade, on_ell, ring_band, outward, sibling, polygon

c_ = sibling("cramorant")
BLUE, BLUE_DARK, RUFF, BEAK, LIP, PUPIL, INK = c_.BLUE, c_.BLUE_DARK, c_.RUFF, c_.BEAK, c_.LIP, c_.PUPIL, c_.INK
MOUTH = "#34302E"
FISH, FISH_BAND, FIN, FIN_DARK = "#7C5A3E", "#EEE4CC", "#8C6846", "#5C4330"

HR = np.array([0.071, 0.079, 0.07])         # the base head's radii, a tenth larger (the head reads small in the game)


class Head:
    """The head's frame: its middle, the beak's pitch above level (degrees) and a turn about the upright (degrees).
    Points are written as in the base's head (x, y backward, z up from its middle) and turned with it."""
    def __init__(self, centre, pitch, yaw):
        self.c = np.array(centre, float)
        self.pitch, self.yaw = pitch, yaw
        self.M = np.array(Euler((math.radians(-pitch), 0, math.radians(yaw)), "XYZ").to_matrix())

    def at(self, v):
        return self.c + self.M @ np.array(v, float)

    def dir(self, v):
        return self.M @ np.array(v, float)

    def shape(self, V):
        """A shape written in the head's frame about its middle, turned into place."""
        return V @ self.M.T + self.c


def trunk(k, head):
    """The base's body, chest and ruff mass (as in cramorant.py), and a neck rising straight into the turned head."""
    k.add("body", ell((0.0, 0.015, 0.195), (0.14, 0.13, 0.155), rot=(-6, 0, 0), deform=c_.pear), BLUE, "body")
    k.add("chest", ell((0.0, -0.035, 0.29), (0.097, 0.088, 0.088)), BLUE, "body")
    k.add("ruffmass", ell((0.0, -0.065, 0.265), (0.095, 0.06, 0.12), rot=(-8, 0, 0)), RUFF, "body")
    top = head.c + np.array([0.0, 0.004, -0.024])
    k.add("neck", tube([(0.0, -0.035, 0.32), (0.0, -0.032, 0.39), (0.0, -0.026, 0.45), top * (0, 1, 0) + (0, 0, top[2] - 0.035),
                        top], [0.058, 0.052, 0.05, 0.05, 0.052]), BLUE, "head")
    V, F = ell((0, 0, 0), HR * 1.04, rot=(-8, 0, 0))
    k.add("head", (head.shape(V), F), BLUE, "head")
    # the yellow face at the beak's root, wrapping back toward the eye
    V, F = ell((0, 0, 0), (0.05, 0.056, 0.042), rot=(-10, 0, 0))
    k.add("lips", (head.shape(V + np.array([0.0, -0.04, -0.03])), F), LIP, "head")


def crest(k, head):
    """The base's tuft of feathers, turned with the head (it hangs behind it once the head is thrown back)."""
    top = head.at((0.0, 0.02, HR[2] * 0.8))
    for j, (dx, dy, dz, ln, w) in enumerate(((0.0, 0.55, 1.0, 0.1, 0.04), (0.45, 0.75, 0.8, 0.085, 0.035),
                                              (-0.45, 0.75, 0.8, 0.085, 0.035), (0.0, 1.0, 0.45, 0.07, 0.032))):
        d = head.dir(unit(dx, dy, dz))
        k.add("crest", c_.spike(top, top + d * ln, w, 0.022, side=np.cross(d, head.dir((0, 1.0, 0.3))), at=0.55),
              BLUE if j else BLUE_DARK, "head", fuse=False, surface="fur")


def jaws(k, head, gape, length=0.21):
    """The beak held open: two loose jaws each half the base beak's depth, a dark lining just inside each."""
    for s, name in ((1, "upper"), (-1, "lower")):
        g = math.radians(gape / 2) * s
        d = np.array([0.0, -math.cos(g), math.sin(g)])            # in the head's frame
        n = np.array([0.0, math.sin(g), math.cos(g)]) * s          # away from the mouth's middle
        root = np.array([0.0, -0.05, -0.008 + 0.012 * s])
        hook = -n * (0.014 if s > 0 else 0.004)
        pts = [root, root + d * length * 0.35, root + d * length * 0.75, root + d * length, root + d * (length + 0.006) + hook]
        P = [head.at(p) for p in pts]
        V, F = blade(P, [0.031, 0.026, 0.019, 0.012, 0.006], head.dir(n), 0.72)
        k.add(f"jaw{name}", outward((V, F)), BEAK, "head", fuse=False, surface="shell")
        L = [head.at(p - n * 0.011) for p in pts[:4]]
        V, F = blade(L, [0.025, 0.021, 0.015, 0.009], head.dir(n), 0.5)
        k.add(f"lining{name}", outward((V, F)), MOUTH, "head", fuse=False, surface="shell")
    V, F = ell((0, 0, 0), (0.02, 0.016, 0.017))
    k.add("throat", (head.shape(V + np.array([0.0, -0.052, -0.008])), F), MOUTH, "head", fuse=False)


def arrokuda(k, head, length=0.21):
    """The catch, tail first out of the beak: a brown body down the mouth's middle with pale bands round it, and its
    two-lobed tail fin past the tip, broad to the sides."""
    a, b = -0.075, -0.235                                      # the fish's ends along the mouth (head's y)
    mid = (a + b) / 2
    half = (a - b) / 2
    V, F = ell((0.0, mid, -0.008), (0.019, half, 0.021))
    k.add("fish", (head.shape(V), F), FISH, "head", fuse=False, surface="scales")
    for y in (-0.115, -0.15, -0.185):
        r = 0.0215 * math.sqrt(max(1 - ((y - mid) / half) ** 2, 0.05)) + 0.003
        V, F = ring_band((0, y, -0.008), (0, 1, 0), r, 0.011, thick=0.005)
        k.add("fishband", (head.shape(V), F), FISH_BAND, "head", fuse=False, surface="scales")
    tail = head.at((0.0, b + 0.012, -0.008))
    out_ = head.dir((0, -1, 0))
    X = head.dir((1, 0, 0))
    LOBE = [(0.0, 0.0), (0.018, 0.013), (0.042, 0.017), (0.064, 0.011), (0.075, 0.0), (0.064, -0.009), (0.04, -0.011),
            (0.016, -0.007)]
    VEIN = [(0.01, 0.0), (0.03, 0.006), (0.06, 0.004), (0.068, 0.0), (0.055, -0.003), (0.03, -0.004)]
    for s in (1, -1):
        d = head.dir(unit(0, -1, 0.62 * s))
        ez = np.cross(X, d)
        k.add("fin", slab(LOBE, tail, d, ez, 0.016), FIN, "head", fuse=False, surface="scales")
        k.add("finvein", slab(VEIN, tail, d, ez, 0.021), FIN_DARK, "head", fuse=False, surface="scales")


EYE_HALF = 0.046
EYEDIR = (0.74, -0.46, 0.3)


def eye_open(u, v):
    G, P, K = srgb("#A9E04A"), srgb(PUPIL), srgb(INK)
    c = np.tile(G, (len(u), 1))
    c[u * u + v * v > 0.86 ** 2] = K
    c[((u + 0.36) / 0.12) ** 2 + ((v - 0.38) / 0.12) ** 2 < 1] = srgb("#FFFFFF")
    return c


def eyes(k, head, half=EYE_HALF):
    """The base's green eye, wider, each laid on its own (the head is turned, so no mirror): u is toward the back of
    the head on both, as the base's mirrored pair has it; the pupil a dash of its own."""
    spots = []
    for s in (1, -1):
        p, n = on_ell((0, 0, 0), HR * 1.04, (EYEDIR[0] * s, EYEDIR[1], EYEDIR[2]))
        spots.append((s, head.at(p), head.dir(n)))
    up = head.dir((0, 0, 1))
    lid, ink = srgb(BLUE), srgb(INK)

    def lay(state):
        look = eye_look(state, eye_open, lid, ink, line=0.18)
        for s, P, N in spots:
            f = look if s > 0 else (lambda u, v, f=look: f(-u, v))
            k.decal(P, N, (half, half), f, up=up, eps=0.0025, rings=20, segs=56)
            if state == "Open":
                k.decal(P, N, (half * 0.46, half * 0.13), PUPIL, up=up, eps=0.0042, rings=6, segs=40)
    return lay


def cramorant_prey(src, out_path, prey="arrokuda"):
    k = Kit(src, coat="fur")
    if prey == "arrokuda":
        head = Head((0.0, -0.028, 0.562), 108, -35)
        gape = 36
    else:
        head = Head((0.0, -0.012, 0.548), 145, -35)
        gape = 54
    trunk(k, head)
    c_.ruff(k)
    c_.wings(k)
    c_.tail(k)
    crest(k, head)
    jaws(k, head, gape)
    if prey == "arrokuda":
        arrokuda(k, head)
    else:
        sibling("cramorantgorging").pikachu(k, head)
    c_.legs(k)
    k.build(voxel=c_.VOXEL, smooth=4, band=0.006, wband=0.05)
    k.eye_states(eyes(k, head))
    k.export(out_path)


if __name__ == "__main__":
    cramorant_prey(*args())
