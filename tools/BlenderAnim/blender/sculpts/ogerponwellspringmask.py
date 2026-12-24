# Ogerpon in the Wellspring Mask, grown from ogerpon.py (the Teal Mask) by the kit's variant(): the base's body,
# face, eyes, arms and legs to the vertex, its flaps in the mask's colours, its own mask left out and this form's
# held up in its place (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ogerponwellspringmask.py -- <Ogerpon-Wellspring-Mask.glb> <out.glb>
# The three masks share this script: ogerpon_mask(src, out, mask) with mask "wellspring", "hearthflame" or
# "cornerstone" (ogerponhearthflamemask.py and ogerponcornerstonemask.py are a line each).
# From the pictures (both of each mask): the body is the Teal Mask's, tunic still green; the two great flaps take the
# mask's colours in three tones (a root, an outer end, a pale band along the lower edge), and the face has a green
# patch over its upper left in all three. The masks, held up beside the head on its left as the base holds its own:
#   Wellspring: two rounded light-blue lobes over a deep blue hood that runs down to a point below, a light-blue rim
#     round a white face with closed eyes curving down, a rainbow tear under each, a small mouth.
#   Hearthflame: a red ogre's face with swirled brows over white sparkling eyes, red cheeks and chin, a turquoise lip
#     with two white fangs, a white star on the brow, and golden petals round it (a crown, two at the sides, two low).
#   Cornerstone: a grey block of stone with a crown of stone pillars, glowing cyan bands over the eyes, a nose ridge,
#     a black open mouth with a row of grey teeth and a tusk at each corner, a heavy jaw.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (ell, tube, hull, slab, outward, srgb, inside, unit, polygon, scroll, flame, args, sibling,
                       variant)

og = sibling("ogerpon_first")

GREEN = og.GREEN
U = np.array((0.0, 0.0, 1.0))
FWD = np.array(og.MN, float)                       # the way the mask looks
ACROSS = np.cross(U, FWD); ACROSS /= np.linalg.norm(ACROSS)
BACK = -FWD
LIFT = np.array((0.0, 0.0, 0.02))                  # held a little higher than the Teal Mask, clear of the hand
# the mask's own space: x across it (the viewer's right), y back into it (its front is -y), z up; right-handed


def W(p):
    p = np.asarray(p, float)
    return og.MASK + LIFT + p[..., 0, None] * ACROSS + p[..., 1, None] * BACK + p[..., 2, None] * U


def Wd(d):
    d = np.asarray(d, float)
    return d[0] * ACROSS + d[1] * BACK + d[2] * U


def place(shape):
    V, F = shape
    return W(np.asarray(V, float)), F


def front(x, z, c, r):
    """The point of an ellipsoid of the mask's space (centre c, half sizes r) seen from the front at x, z."""
    q = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
    return np.array((x, c[1] - r[1] * math.sqrt(max(q, 0.0)), z))


def box(c, h, ch):
    """A box with chamfered edges as a hull: centre c, half sizes h, chamfer ch."""
    c, h = np.array(c, float), np.array(h, float)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array((sx, sy, sz))
                for i in range(3):
                    p = h.copy(); p[i] -= ch
                    pts.append(c + s * p)
    return hull(pts)


TABLES = {
    "wellspring": dict(flap="#2068C0", tip="#44AEEA", low="#DCEAF4"),
    "hearthflame": dict(flap="#BE2A2A", tip="#8C1C22", low="#F0BE3E"),
    "cornerstone": dict(flap="#5E6670", tip="#2E3034", low="#8A9098"),
}


# --- the masks ----------------------------------------------------------------------------------------------------------
def wellspring(k):
    DEEP, LOBE, RIM, FACEW, INKB = "#2068C0", "#44AEEA", "#90D2F2", "#F0F4F8", "#2E3E58"
    k.add("wshell", place(ell((0, 0.012, -0.01), (0.105, 0.036, 0.12))), DEEP, "armL", surface="shell")
    for s in (1, -1):
        k.add(f"wlobe{s}", place(ell((0.052 * s, -0.004, 0.068), (0.066, 0.042, 0.062))), LOBE, "armL",
              surface="shell")
    k.add("wpoint", place(tube([(0, 0.0, -0.08), (0, -0.008, -0.13), (0, -0.014, -0.172)], [0.055, 0.032, 0.012])),
          DEEP, "armL", surface="shell")
    k.add("wrim", place(ell((0, -0.022, -0.03), (0.07, 0.024, 0.086))), RIM, "armL", surface="shell")
    FC, FRR = (0, -0.03, -0.03), (0.06, 0.022, 0.074)
    k.add("wface", place(ell(FC, FRR)), FACEW, "armL", surface="shell")
    CF, CK = srgb(FACEW), srgb(INKB)
    def shut(u, v):
        c = np.tile(CF, (len(u), 1))
        c[(np.abs(v - (0.3 - 0.9 * u ** 2)) < 0.24) & (np.abs(u) < 0.92)] = CK
        return c
    CT, CP, CM, CH = srgb("#6CCCF2"), srgb("#F48EC4"), srgb("#7EE2A8"), srgb("#FFFFFF")
    def tear(u, v):
        t = np.clip((v + 1) / 2, 0, 1)[:, None]
        c = CM[None] * (1 - t) + CP[None] * np.clip(1 - np.abs(t - 0.5) * 2, 0, 1) + CT[None] * t
        c[(np.hypot(u + 0.3, v - 0.1) < 0.28)] = CH
        return c
    drop = polygon([(0, 1), (0.45, 0.25), (0.75, -0.35), (0.55, -0.8), (0, -1), (-0.55, -0.8), (-0.75, -0.35),
                    (-0.45, 0.25)])
    for s in (1, -1):
        p = front(0.028 * s, 0.002, FC, FRR)
        k.decal(W(p), Wd((0.25 * s, -1, 0.1)), (0.024, 0.016), shut, eps=0.0016, rings=8, segs=40, up=U)
        p = front(0.03 * s, -0.03, FC, FRR)
        k.decal(W(p), Wd((0.25 * s, -1, 0.0)), (0.013, 0.019), tear, eps=0.0018, outline=drop, rings=8, segs=40,
                up=U)
    p = front(0.0, -0.062, FC, FRR)
    k.decal(W(p), Wd((0, -1, -0.15)), (0.015, 0.005), CK, eps=0.0016, rings=6, segs=32, up=U)


def hearthflame(k):
    RED, DEEPRED, GOLD, LIP, WHITE = "#C42A26", "#8E1C1E", "#EEB23A", "#3EB8D0", "#F6F6F2"
    MC, MR = (0, 0.0, 0.0), (0.09, 0.045, 0.1)
    k.add("hface", place(ell(MC, MR)), RED, "armL", surface="shell")
    for s in (1, -1):
        k.add(f"hcheek{s}", place(ell((0.05 * s, -0.022, -0.045), (0.042, 0.034, 0.042))), RED, "armL",
              surface="shell")
        k.add(f"hbrow{s}", place(ell((0.036 * s, -0.03, 0.045), (0.036, 0.024, 0.018), rot=(0, 18 * s, 0))),
              DEEPRED, "armL", surface="shell")
    k.add("hchin", place(ell((0, -0.006, -0.095), (0.07, 0.036, 0.034))), DEEPRED, "armL", surface="shell")
    # the swirled brows: a curl standing proud on each ridge
    for s in (1, -1):
        c = front(0.036 * s, 0.052, MC, MR) + (0, -0.02, 0)
        k.add(f"hcurl{s}", place(outward(scroll(c, (0, -1, 0), (s, 0, 0.4), 0.006, 0.024, 0.65, (0.008, 0.011),
                                                hand=s))), DEEPRED, "armL", fuse=False, surface="shell")
    # the turquoise lip and its two fangs
    lip = [(-0.054, -0.05), (-0.036, -0.036), (-0.014, -0.031), (0.0, -0.038), (0.014, -0.031), (0.036, -0.036),
           (0.054, -0.05)]
    pts = [front(x, z, MC, MR) + (0, -0.018, 0) for x, z in lip]
    k.add("hlip", place(tube(pts, [0.011, 0.013, 0.013, 0.013, 0.013, 0.013, 0.011])), LIP, "armL", fuse=False,
          surface="shell")
    for s in (1, -1):
        b = front(0.013 * s, -0.035, MC, MR) + (0, -0.024, 0)
        k.add(f"hfang{s}", place(hull([b + (-0.012, 0, 0), b + (0.012, 0, 0), b + (0, 0.01, 0), b + (0, -0.009, 0),
                                       b + (0.003 * s, -0.006, 0.032)])), WHITE, "armL", fuse=False,
              surface="shell")
    # the white star on the brow
    star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else 0.45),
             math.sin(math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
    sc = front(0.0, 0.075, MC, MR) + (0, -0.004, 0)
    k.add("hstar", place(slab([(x * 0.022, y * 0.022) for x, y in star], sc, (1, 0, 0), (0, 0.3, 1), 0.01)), WHITE,
          "armL", fuse=False, surface="shell")
    # the golden petals: a crown of five, a great one at each side, a small pair beside the chin
    petals = [((x, 0.01, 0.085), (math.sin(a), 0.1, math.cos(a)), 0.075 - 0.012 * abs(i - 2), 0.05)
              for i, (x, a) in enumerate(zip((-0.06, -0.03, 0.0, 0.03, 0.06), np.radians((-55, -25, 0, 25, 55))))]
    petals += [((-0.085, 0.01, 0.01), (-1, 0.1, 0.3), 0.09, 0.064), ((0.085, 0.015, 0.01), (1, 0.2, 0.3), 0.06, 0.05),
               ((-0.06, 0.01, -0.09), (-0.8, 0.1, -0.55), 0.055, 0.042), ((0.06, 0.01, -0.09), (0.8, 0.1, -0.55),
                                                                           0.05, 0.04)]
    for i, (b, d, ln, wd) in enumerate(petals):
        k.add(f"hpetal{i}", place(flame(b, d, ln, wd, thick=0.022, lean=0.15 * (1 if d[0] >= 0 else -1),
                                        face=(0, -1, 0.15))), GOLD, "armL", fuse=False, surface="shell")
    # white sparkling eyes under the brows, cut by them along the top
    CW, CR, CS = srgb("#F8F8F4"), srgb("#4A0E12"), srgb("#C8E4F4")
    def eye(u, v):
        c = np.tile(CW, (len(u), 1))
        r = np.hypot(u, v)
        c[((np.abs(u) < 0.13) | (np.abs(v) < 0.13)) & (r < 0.5)] = CS
        c[r > 0.82] = CR
        return c
    # the cut runs down toward the nose: a glare (+u is toward the mask's own right, the viewer's)
    outer_right = [(1, 0.0), (0.6, 0.75), (-0.2, 0.45), (-1, 0.1), (-0.85, -0.6), (0, -1), (0.85, -0.6)]
    for s in (1, -1):
        p = front(0.034 * s, 0.014, MC, MR)
        shape = outer_right if s > 0 else [(-x, y) for x, y in outer_right]
        k.decal(W(p), Wd((0.3 * s, -1, 0.1)), (0.026, 0.023), eye if s > 0 else (lambda u, v: eye(-u, v)),
                eps=0.0016, outline=polygon(shape), rings=8, segs=44, up=U)


def cornerstone(k):
    STONE, DARK, LIGHT, BLACK, TOOTH, CYAN, EYE = "#8C9096", "#6C7076", "#A2A6AC", "#18181C", "#C8CCD0", "#3CC8F0", \
        "#F4EAA6"
    k.add("cblock", place(box((0, 0.005, 0), (0.085, 0.04, 0.1), 0.014)), STONE, "armL", fuse=False, surface="shell")
    k.add("cjaw", place(box((0, -0.012, -0.096), (0.074, 0.045, 0.024), 0.01)), DARK, "armL", fuse=False,
          surface="shell")
    for i, (c, h, col) in enumerate((((-0.042, 0.004, 0.125), (0.027, 0.03, 0.035), LIGHT),
                                     ((0.0, 0.01, 0.138), (0.025, 0.03, 0.045), STONE),
                                     ((0.043, 0.004, 0.12), (0.023, 0.028, 0.03), LIGHT))):
        k.add(f"cpillar{i}", place(box(c, h, 0.007)), col, "armL", fuse=False, surface="shell")
    k.add("cnose", place(box((0, -0.044, 0.0), (0.013, 0.012, 0.036), 0.005)), DARK, "armL", fuse=False,
          surface="shell")
    k.add("cmouth", place(box((0, -0.037, -0.052), (0.062, 0.006, 0.026), 0.003)), BLACK, "armL", fuse=False,
          surface="shell")
    for i, x in enumerate((-0.038, -0.013, 0.013, 0.038)):
        k.add(f"ctooth{i}", place(box((x, -0.042, -0.036), (0.01, 0.007, 0.009), 0.003)), TOOTH, "armL", fuse=False,
              surface="shell")
    for s in (1, -1):
        k.add(f"ctusk{s}", place(box((0.066 * s, -0.044, -0.05), (0.013, 0.012, 0.032), 0.004)), DARK, "armL",
              fuse=False, surface="shell")
        k.add(f"csocket{s}", place(outward(ell((0.038 * s, -0.035, 0.02), (0.024, 0.004, 0.021), sub=3))), BLACK,
              "armL", fuse=False, surface="shell")
        k.add(f"ceye{s}", place(outward(ell((0.038 * s, -0.038, 0.02), (0.018, 0.005, 0.016), sub=3))), EYE, "armL",
              fuse=False, surface="shell", glow=EYE)
        k.add(f"cglint{s}", place(outward(ell((0.034 * s, -0.0425, 0.025), (0.006, 0.002, 0.006), sub=2))),
              "#FFFFFF", "armL", fuse=False, surface="shell")
        band = [(0.074 * s, -0.04, -0.004), (0.072 * s, -0.042, 0.036), (0.05 * s, -0.043, 0.05),
                (0.02 * s, -0.043, 0.047)]
        k.add(f"cband{s}", place(tube(band, [0.011, 0.012, 0.012, 0.01])), CYAN, "armL", fuse=False,
              surface="shell", glow=CYAN)


MASKS = {"wellspring": wellspring, "hearthflame": hearthflame, "cornerstone": cornerstone}


def own(k, mask):
    t = TABLES[mask]
    MASKS[mask](k)
    # the green patch over the face's upper left, which the pictures of every other mask show
    def leafy(P):
        x, z = P[:, 0], P[:, 2]
        return inside(0.47 + 0.96 * (x + 0.074) - z, 0.003)
    k.paint(leafy, GREEN, on=["face"])
    # the flaps' outer ends in the mask's third tone, the pale band below left as it is
    def tip(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        pale = inside(z - (0.405 - 0.35 * (x - 0.14)), 0.003)
        return inside(0.235 + 1.5 * (z - 0.48) ** 2 - x, 0.008) * (1 - pale)
    k.paint(tip, t["tip"], on=["flap"])


def nothing(k):
    pass


def ogerpon_mask(src, out_path, mask):
    t = TABLES[mask]
    return variant("ogerpon_first", "ogerpon", src, out_path, recolor={og.FLAP: t["flap"], og.FLAPLIGHT: t["low"]},
                   own=lambda k: own(k, mask), mask=nothing, face=nothing)


if __name__ == "__main__":
    ogerpon_mask(*args(), "wellspring")
