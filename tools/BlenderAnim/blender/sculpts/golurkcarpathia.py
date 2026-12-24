# Golurk-Carpathia (plan 48, for plan 46) on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/golurkcarpathia.py -- <the export's Golurk-Carpathia.glb> <out.glb>
#
# Grown from Golurk's script (sibling("golurk_first")) and from Golett-Carpathia's (sibling("golettcarpathia")): Golurk's
# frame, head, skirt, legs, faceted shoulders, forearms and fists; Golett-Carpathia's grey stone, moss and pale gold.
# The form, from its picture and brief ("265. Carpathian Golurk: the giant of the mountain"): one of the uriasi, the
# giants of the old tales, with the same tall golem body and proportions as Golurk, of weathered grey mountain stone.
# Moss grows in its seams and over its tops; grass and small fir trees grow on its shoulders (and a few on the tops of
# its forearms); in place of the slanting seal, two broad olive-brown bands cross in an X over the chest, carved along
# their length with pale gold spirals; the belt, the bands at the elbows and ankles are the same weathered leather; the
# panels on the forearms keep Golurk's square spirals in gold on grey stone; the glyph eyes glow gold.
# Kept from Golurk as they are: head(), legs(), lay_eyes(), band(), the frame's constants. Copied and changed: chest()
# (grey, mossy, the crossed carved bands in place of the seal), shoulders() (no spiral; moss and fir trees on top) and
# arms() (grey panels, gold spirals, moss on the forearms).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, inside, args, boxy, hull, lathe, sheet, tri, outward, sibling

gu = sibling("golurk_first")
gc = sibling("golettcarpathia")
go = gu.go
stone = go.stone

STONE, ROCK, ROCKSHADE = gc.STONE, gc.ROCK, gc.ROCKSHADE
MOSS, STRAP, SPIRAL = gc.MOSS, gc.STRAP, gc.SPIRAL
GOLD = "#E3C46A"                   # the eyes and the carvings glow a deeper gold than the little one's
FIR, FIRDARK, TRUNK = "#3E6B47", "#2F5638", "#5E4A34"
UNDER = "#3A3D3A"

CHEST_C, CHEST_R, CHEST_BOX = gu.CHEST_C, gu.CHEST_R, 2.4
SHOULDER, FORE, FIST = gu.SHOULDER, gu.FORE, gu.FIST


def recolour():
    gc.recolour(go)
    go.SPIRAL = GOLD
    gu.DEEP, gu.ROCK, gu.ROCKSHADE, gu.STRAP, gu.SPIRAL, gu.GLOW = STONE, ROCK, ROCKSHADE, STRAP, GOLD, GOLD
    gu.UNDER = UNDER


def chest_point(w):
    """Where a ray from the chest's middle along w leaves its boxy shell (boxy(2.4) of CHEST_R)."""
    w = np.asarray(w, float)
    v = w / CHEST_R
    v = v / np.linalg.norm(v, axis=-1, keepdims=True)
    n = (np.abs(v) ** CHEST_BOX).sum(-1, keepdims=True) ** (1 / CHEST_BOX)
    return CHEST_C + CHEST_R * v / n


def cross_band(k, name, tilt, width, lift=0.008, thick=0.012):
    """
    A broad band of leather round the chest in the plane square to (cos tilt, 0, sin tilt): it runs from one shoulder
    across the front to the other side of the waist. Returns where it lies on the front, as (point, along, out) at a
    few places, for the carvings.
    """
    nrm = unit(math.cos(math.radians(tilt)), 0, math.sin(math.radians(tilt)))
    e1 = np.cross(nrm, (0, 1.0, 0)); e1 /= np.linalg.norm(e1)
    e2 = np.cross(nrm, e1)
    def ray(th):
        return np.cos(th)[..., None] * e1 + np.sin(th)[..., None] * e2
    def at(u, v):
        th = 2 * math.pi * (u + 0.25)
        w = ray(th)
        p = chest_point(w)
        return p + w * lift + nrm * ((v - 0.5) * width)[..., None]
    k.add(name, outward(sheet(at, 121, 3, thick)), STRAP, "body", fuse=False, surface="leather")
    return nrm, e1, e2, lift + thick / 2


def carvings(k, name, frame, angles, r1, radius):
    """Gold spirals carved along a band's front, each turning the other way from its neighbour."""
    nrm, e1, e2, out = frame
    for i, th in enumerate(angles):
        w = math.cos(th) * e1 + math.sin(th) * e2
        p = chest_point(w)
        q = chest_point(math.cos(th + 0.01) * e1 + math.sin(th + 0.01) * e2)
        along = (q - p) / np.linalg.norm(q - p)
        face = np.cross(along, nrm); face /= np.linalg.norm(face)
        if face @ w < 0:
            face = -face
        centre = p + w * 0.0 + face * 0.0
        # the band's surface here: the chest's point pushed out along the ray
        centre = p + np.asarray(w) * out
        turns = 1.5
        th2 = np.linspace(0, 2 * math.pi * turns, 46)
        rr = 0.004 + (r1 - 0.004) * th2 / th2[-1]
        sgn = 1 if i % 2 == 0 else -1
        pts = [centre + along * (r * math.cos(t)) + nrm * (sgn * r * math.sin(t)) + face * 0.003 for r, t in zip(rr, th2)]
        k.add(f"{name}{i}", outward(tube(pts, [radius] * len(pts), seg=10, per=3)), GOLD, "body", fuse=False,
              surface="shell")


CHEST_SEAMS = [[(-0.2, 0.71), (-0.15, 0.69), (-0.1, 0.72)],
               [(0.09, 0.735), (0.15, 0.7), (0.2, 0.72)],
               [(-0.26, 0.57), (-0.21, 0.53), (-0.15, 0.55)],
               [(0.17, 0.56), (0.22, 0.6), (0.27, 0.58)],
               [(0.33, 0.7), (0.4, 0.64), (0.48, 0.67)], [(-0.33, 0.62), (-0.41, 0.58), (-0.49, 0.6)],
               [(0.3, 0.53), (0.37, 0.57), (0.43, 0.52)], [(-0.36, 0.71), (-0.44, 0.73)]]


def chest(k):
    """Golurk's chest in grey stone, moss on its top and in its seams, two carved bands crossing over it."""
    k.add("chest", ell(CHEST_C, CHEST_R, deform=boxy(CHEST_BOX)), STONE, "body")
    k.add("waist", ell((0, 0.0, 0.49), (0.158, 0.13, 0.06)), ROCK, "body")
    k.add("belt", lathe((0, 0, 0.468), (0, 0, 1), [(0.12, -0.024), (0.168, -0.024), (0.174, 0.0), (0.168, 0.024),
                                                     (0.12, 0.024), (0.12, -0.024)], seg=56), STRAP, "body",
          fuse=False, surface="leather")
    def top(P):
        th = np.arctan2(P[:, 0], -P[:, 1])
        edge = 0.705 + 0.02 * tri(th * 2.6) + 0.012 * tri(th * 5.3 + 0.3)
        return inside(edge - P[:, 2], 0.0025)
    k.paint(top, MOSS, on=["chest"])
    k.paint(gc.seams((0, 0), 0.16, CHEST_SEAMS, 0.014), MOSS, on=["chest"])
    for name, tilt in (("bandA", 33), ("bandB", -33)):
        # the second band lies over the first where they cross, its inner face on the first's outer one
        fr = cross_band(k, name, tilt, 0.094, lift=0.004 if name == "bandA" else 0.016)
        # the front of the band runs from angle 0.25 turn (its seam at the back is at 0) round; the carvings on
        # the front third, clear of the crossing in the middle
        carvings(k, name + "spiral", fr, [math.pi * a for a in (0.19, 0.33, 0.67, 0.81)], 0.03, 0.0062)


def fir(k, name, base, height, bone):
    """A small fir tree growing from a stone: three tiers of dark green on a short brown trunk."""
    h, r = height, height * 0.4
    prof = [(0, h), (r * 0.55, h * 0.68), (r * 0.32, h * 0.66), (r * 0.82, h * 0.4), (r * 0.5, h * 0.38),
            (r, h * 0.12), (r * 0.25, h * 0.1), (r * 0.25, -0.01), (0, -0.01)]
    k.add(name, lathe(base, (0, 0, 1), prof, seg=14), FIR, bone, fuse=False, surface="leaf")


def shoulders(k):
    """Golurk's faceted shoulders and horns in grey stone; moss over their tops, fir trees growing out of the moss."""
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"shoulder{side}", stone(SHOULDER * m, (0.09, 0.088, 0.092), rot=(0, 0, 8 * s), seed=21 + (s > 0),
                                       cham=0.32, jit=0.06), ROCK, f"arm{side}", fuse=False)
        base = (SHOULDER + (0.035, 0.0, 0.07)) * m
        tip = (SHOULDER + (0.085, 0.01, 0.175)) * m
        pts = [base + np.array([dx, dy, 0.0]) for dx in (-0.035, 0.035) for dy in (-0.034, 0.034)]
        pts += [base + np.array([dx * 0.6, dy * 0.6, -0.02]) for dx in (-0.035, 0.035) for dy in (-0.034, 0.034)]
        pts.append(tip)
        k.add(f"horn{side}", hull(pts), ROCK, f"arm{side}", fuse=False)
        gc.moss_cap(k, f"shouldermoss{side}", SHOULDER * m + np.array([-0.012 * s, 0.0, 0.072]), (0.068, 0.068, 0.03),
                    f"arm{side}", seed=5 + (s > 0))
        for j, (dx, dy, hh) in enumerate(((-0.03, -0.03, 0.092), (-0.005, 0.035, 0.078), (-0.058, 0.018, 0.064))):
            fir(k, f"fir{side}{j}", SHOULDER * m + np.array([dx * s, dy, 0.088]), hh, f"arm{side}")


def arms(k):
    """Golurk's arms in grey stone: the panels grey with gold square spirals, moss and a fir on each forearm's top."""
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"arm{side}", tube([np.array([0.2, 0.0, 0.6]) * m, np.array([0.255, -0.03, 0.53]) * m,
                                  (FORE + (0, 0.02, 0.05)) * m], [0.048, 0.044, 0.048]), STONE, f"arm{side}")
        k.add(f"fore{side}", stone(FORE * m, (0.086, 0.084, 0.08), rot=(0, 0, 0), seed=31 + (s > 0), cham=0.42,
                                   jit=0.05), ROCK, f"arm{side}", fuse=False)
        k.add(f"fist{side}", stone(FIST * m, (0.09, 0.088, 0.072), rot=(0, 0, -6 * s), seed=35 + (s > 0), cham=0.36,
                                   jit=0.07), ROCK, f"arm{side}", fuse=False)
        k.add(f"knuckle{side}", stone((FIST + (0.0, -0.055, -0.01)) * m, (0.08, 0.04, 0.055), seed=39 + (s > 0),
                                      cham=0.4), ROCKSHADE, f"arm{side}", fuse=False)
        k.add(f"elbowband{side}", gu.band((FORE + (0.0, 0.0, 0.045)) * m, 0.07, 0.094, 0.055, capped=True), STRAP,
              f"arm{side}", fuse=False, surface="leather")
        nrm = unit(0.8 * s, -0.6, 0.0)
        c = FORE * m + np.array([0.0, 0.0, -0.01]) + nrm * 0.088
        go.spiral_panel(k, f"forepanel{side}", c, nrm, (0, 0, 1), 0.048, f"arm{side}", plate=ROCK, ink=GOLD, turn=0)
        # moss over the elbow band's top and one small fir on its outer edge
        gc.moss_cap(k, f"foremoss{side}", (FORE + (0.012, 0.01, 0.073)) * m,
                    (0.07, 0.07, 0.018), f"arm{side}", seed=8 + (s > 0))
        fir(k, f"forefir{side}", (FORE + (0.045, 0.02, 0.082)) * m, 0.065, f"arm{side}")
    def armmoss(P):
        ax = np.abs(P[:, 0])
        return inside(np.linalg.norm(np.stack([ax - 0.2, P[:, 1], P[:, 2] - 0.62], 1), axis=1) - 0.05, 0.003)
    k.paint(armmoss, MOSS, on=["arm"])


def legmoss(k):
    LEG_SEAMS = [[(0.03, 0.33), (0.0, 0.28), (0.03, 0.23)], [(-0.04, 0.2), (-0.01, 0.16)],
                 [(0.09, 0.3), (0.12, 0.25)], [(-0.09, 0.32), (-0.12, 0.27), (-0.1, 0.22)]]
    for s in (1, -1):
        k.paint(gc.seams((s * gu.LEG_X, -0.005), 0.066, LEG_SEAMS, 0.013), MOSS, on=["legR" if s > 0 else "legL"])
        gc.moss_cap(k, f"footmoss{'R' if s > 0 else 'L'}", (s * (gu.LEG_X + 0.01), -0.02, 0.058), (0.06, 0.07, 0.012),
                    f"leg{'R' if s > 0 else 'L'}", seed=11 + (s > 0))


def build(k):
    recolour()
    chest(k)
    gu.head(k)
    shoulders(k)
    arms(k)
    gu.legs(k)
    legmoss(k)
    k.build(voxel=gu.VOXEL, smooth=4, band=0.005)
    k.eye_states(lambda state: gu.lay_eyes(k, state))


if __name__ == "__main__":
    src, dst = args()
    k = Kit(src, coat="shell")
    build(k)
    k.export(dst)
