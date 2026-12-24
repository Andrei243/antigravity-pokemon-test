# Furfrou in its Heart Trim, and the dog the other trims are built on (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furfrouheart.py -- <the export's Furfrou-Heart.glb> <out.glb>
# Grown from furfrou.py (sibling: its head, long dark snout, blue nose, eyes in five states and its tufts' kite); the
# skeletons of the natural coat and of every trim are the same. What a trim changes is the coat, so the body, legs,
# ears and tail are this script's: a clipped poodle of dark grey skin with a great white cloud of a crown, a white
# cloud over the chest, long dark ears hanging in front of it, and the trim's colour on its brow, tail and feet.
#   Heart:     a pink heart on the brow and at the tip of a thin dark tail, a small white puff on the rump, pink boots.
#   Star:      the crown swept back in great spikes, a blue star on the brow and the tail, blue rolls at the ears'
#              ends, blue boots, no puff on the rump.
#   Diamond:   a tall crown of puffs, an orange diamond on the brow and the tail, the hind quarters and hind legs all
#              orange fluff, the forefeet bare.
#   Debutante: a white coat with a dark band at the waist, a wide pale sun hat with yellow bows, two long white
#              ringlets with yellow fringed ends, a yellow collar, yellow socks and a yellow plume of a tail.
#   Matron:    a white coat with a dark band at the waist and a pink side, a pink cap with a peak and white pom-poms,
#              long white ears with pink fringed ends, a pink collar, pink fringed cuffs and a pink ball of a tail.
# trimmed(src, out, trim) is what furfroustar.py, furfroudiamond.py, furfroudebutante.py and furfroumatron.py call.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, outward, inside, unit, on_ell, spread, torus, lumpy, args, sibling)

f = sibling("furfrou_first")

WHITE = f.WHITE
SKIN = "#4C4345"           # the clipped skin of the body, legs and ears (the pictures' dark grey-brown)
PAW, CLAW = "#3A3436", f.CLAW
HAT = "#DCD9D2"
TRIM = {"Heart": "#EE80AC", "Star": "#58D0EA", "Diamond": "#F2A228", "Debutante": "#F2DE78", "Matron": "#E08AB8"}

BODY_Z, LEG_X, FORE_Y, HIND_Y, LEG_TOP = f.BODY_Z, f.LEG_X, f.FORE_Y, f.HIND_Y, f.LEG_TOP
H = f.H
CROWN = np.array((0, -0.14, 0.635))     # the crown's cloud, down onto the brow and over the eyes
OFF_FACE = lambda d: not (d[1] < -0.3 and d[2] < -0.2)      # no puff over the eyes
TAIL = [(0.0, 0.14, 0.35), (0.02, 0.2, 0.42), (0.045, 0.23, 0.5), (0.06, 0.24, 0.56)]
TIP = np.array((0.07, 0.25, 0.625))      # the middle of the tail's shape
TAIL_U, TAIL_N = unit(0.707, 0.707, 0), unit(-0.707, 0.707, 0)     # its plane: back and out to +X, its face to both cameras
BROW = np.array((0, -0.285, 0.6))
Z = np.array((0, 0, 1.0))
k = None


def framed(shape, c, u, n):
    """A shape made in its own frame (x along u, y along n, z up) placed at c."""
    V, F = shape
    M = np.array([u, n, Z])
    return outward((np.array(c, float) + V @ M, F))


def heart(s):
    lobes = [ell((x * s, 0, 0.015 * s), (0.048 * s, 0.03 * s, 0.045 * s)) for x in (0.028, -0.028)]
    point = hull([(0.068 * s, y * s, 0.012 * s) for y in (0.022, -0.022)] + [(-0.068 * s, y * s, 0.012 * s) for y in (0.022, -0.022)]
                 + [(0, 0.016 * s, -0.078 * s), (0, -0.016 * s, -0.078 * s)])
    return lobes + [point]


def star(s):
    arms = []
    for j in range(5):
        a = math.radians(90 + 72 * j)
        arms.append(tube([(0, 0, 0), (math.cos(a) * 0.075 * s, 0, math.sin(a) * 0.075 * s)], [0.032 * s, 0.013 * s]))
    return [ell((0, 0, 0), (0.04 * s, 0.03 * s, 0.04 * s))] + arms


def diamond(s):
    return [hull([(0, 0, 0.078 * s), (0, 0, -0.068 * s), (0.048 * s, 0, 0.006 * s), (-0.048 * s, 0, 0.006 * s),
                  (0, 0.022 * s, 0.004 * s), (0, -0.022 * s, 0.004 * s)])]


SHAPES = {"Heart": heart, "Star": star, "Diamond": diamond}


def cloud(name, c, r, n, puff, color, bone, keep=None, turn=0.0):
    """A cloud of fur: a core and n round puffs on its surface (keep(d) leaves out the puffs it says no to)."""
    k.add(name, ell(c, r), color, bone)
    for j, d in enumerate(spread(n, turn)):
        if keep is not None and not keep(d):
            continue
        p, _ = on_ell(c, np.array(r) * 0.86, d)
        sz = puff * (0.8 + 0.4 * ((j * 0.618) % 1.0))
        k.add(f"{name}puff{j}", ell(p, (sz, sz, sz * 0.92)), color, bone)


# --- the body and legs --------------------------------------------------------------------------------------------
def add_body(color):
    k.add("chest", ell((0, -0.085, BODY_Z), (0.084, 0.09, 0.092)), color, "body")
    k.add("middle", ell((0, 0.02, BODY_Z - 0.005), (0.074, 0.12, 0.08)), color, "body")
    k.add("rump", ell((0, 0.13, BODY_Z), (0.08, 0.078, 0.086)), color, "body")
    k.add("neck", tube([(0, -0.1, 0.36), (0, -0.15, 0.44), (0, -0.175, 0.51)], [0.066, 0.058, 0.055]), color, "head")


def add_legs(color, paw=PAW):
    for bone, y, nm, top in (("leg{s}", FORE_Y, "fore", (0.05, 0.056, 0.095)), ("hind{s}", HIND_Y, "hind", (0.056, 0.068, 0.1))):
        k.add(f"{nm}top", ell((LEG_X - 0.004, y + 0.004, LEG_TOP), top), color, bone, mirror=True)
        k.add(f"{nm}leg", tube([(LEG_X, y, LEG_TOP), (LEG_X, y - 0.003, 0.15), (LEG_X, y - 0.006, 0.045)],
                               [0.04, 0.032, 0.029]), color, bone, mirror=True)
        k.add(f"{nm}paw", ell((LEG_X, y - 0.018, 0.02), (0.034, 0.044, 0.022)), paw, bone, mirror=True)
        for j, dx in enumerate((-0.016, 0.0, 0.016)):
            c = np.array((LEG_X + dx, y - 0.058, 0.012))
            k.add(f"{nm}claw{j}", hull([c + (-0.007, 0.012, -0.008), c + (0.007, 0.012, -0.008), c + (-0.006, 0.012, 0.007),
                                        c + (0.006, 0.012, 0.007), c + (0, -0.008, -0.004)]), CLAW, bone, fuse=False,
                  mirror=True, surface="shell")


def add_boots(color, which=("fore", "hind")):
    """Fluffy boots round the ankles in the trim's colour."""
    for bone, y, nm in (("leg{s}", FORE_Y, "fore"), ("hind{s}", HIND_Y, "hind")):
        if nm not in which:
            continue
        for side, s in ((1, "R"), (-1, "L")):
            cloud(f"{nm}boot{s}", (LEG_X * side, y - 0.008, 0.078), (0.043, 0.048, 0.042), 9, 0.022, color,
                  bone.format(s=s), keep=lambda d: d[2] < 0.75)


# --- the head ------------------------------------------------------------------------------------------------------
def add_head():
    f.add_head(color=SKIN, face=f.FACE)
    f.add_nose()


def add_ears(color, widths=(0.034, 0.04, 0.036, 0.024)):
    pts = [(0.07, -0.17, 0.6), (0.092, -0.2, 0.48), (0.1, -0.2, 0.4), (0.098, -0.19, 0.34)]
    k.add("ear", blade(pts, list(widths), unit(1, -0.5, 0), 0.5), color, "ear{s}", mirror=True)


def add_crown(trim, color=WHITE):
    for side in (1, -1):         # the temples, so that no skull shows between the crown and the ears
        k.add(f"temple{side}", ell((0.075 * side, -0.15, 0.56), (0.05, 0.06, 0.05)), color, "head")
    if trim == "Diamond":
        cloud("crown", CROWN + (0, 0, 0.025), (0.112, 0.118, 0.15), 22, 0.05, color, "head", keep=OFF_FACE, turn=0.4)
    elif trim == "Star":
        cloud("crown", CROWN, (0.12, 0.13, 0.115), 14, 0.048, color, "head", keep=OFF_FACE, turn=1.1)
        for j, (d, ln) in enumerate((((0, 0.8, 0.7), 0.13), ((0.55, 0.65, 0.55), 0.13), ((-0.55, 0.65, 0.55), 0.13),
                                     ((0.35, 1, 0.1), 0.12), ((-0.35, 1, 0.1), 0.12), ((0.8, 0.3, 0.6), 0.1),
                                     ((-0.8, 0.3, 0.6), 0.1))):
            d = unit(*d)
            base = CROWN + d * np.array((0.12, 0.13, 0.115)) * 0.62
            k.add(f"crownspike{j}", f.spike(base, d, ln, 0.055, 0.04), color, "head", fuse=False, surface="hair")
    else:
        cloud("crown", CROWN, (0.125, 0.125, 0.125), 18, 0.052, color, "head", keep=OFF_FACE, turn=0.7)


def add_brow(trim):
    for j, sh in enumerate(SHAPES[trim](0.75 if trim != "Star" else 0.8)):
        k.add(f"brow{j}", framed(sh, BROW + ((-0.025, 0, 0.012) if trim == "Star" else 0), np.array((1.0, 0, 0)), unit(0, -1, 0.35)), TRIM[trim], "head",
              fuse=False, surface="fur")


def add_tail(trim):
    k.add("tail", tube(TAIL, [0.016, 0.014, 0.013, 0.012]), SKIN, "tail")
    for j, sh in enumerate(SHAPES[trim](1.0)):
        k.add(f"tailshape{j}", framed(sh, TIP, TAIL_U, TAIL_N), TRIM[trim], "tail")


def add_chest(color=WHITE):
    cloud("chestpuff", (0, -0.125, 0.36), (0.105, 0.1, 0.13), 16, 0.045, color, "body",
          keep=lambda d: d[1] < 0.4)


# --- the clipped trims: Heart, Star, Diamond ---------------------------------------------------------------------
def clipped(trim):
    t = TRIM[trim]
    add_body(SKIN)
    add_legs(SKIN)
    add_head()
    add_crown(trim)
    add_chest()
    add_ears(SKIN)
    add_tail(trim)
    add_brow(trim)
    if trim == "Heart":
        cloud("rumppuff", (0, 0.14, 0.34), (0.072, 0.064, 0.066), 10, 0.034, WHITE, "body", keep=lambda d: d[1] > -0.4)
        add_boots(t)
    elif trim == "Star":
        add_boots(t)
        for side, s in ((1, "R"), (-1, "L")):
            c = np.array((0.098 * side, -0.19, 0.345))
            k.add(f"earroll{s}", ell(c, (0.042, 0.04, 0.034), deform=lumpy(5, 2, 0.1)), t, f"ear{s}")
    elif trim == "Diamond":
        cloud("rumpfluff", (0, 0.13, 0.32), (0.098, 0.1, 0.1), 14, 0.042, t, "body", keep=lambda d: d[1] > -0.5)
        for side, s in ((1, "R"), (-1, "L")):
            for i, z in enumerate((0.22, 0.15, 0.085)):
                cloud(f"hindfluff{s}{i}", (LEG_X * side, HIND_Y - 0.004, z), (0.05, 0.055, 0.045), 8, 0.026, t,
                      f"hind{s}", turn=i * 0.9)


# --- the dressed trims: Debutante, Matron -----------------------------------------------------------------------
def waist_band():
    k.paint(lambda P: inside(0.035 - P[:, 1], 0.006) * inside(P[:, 1] - 0.085, 0.006) * (P[:, 2] > 0.2), SKIN,
            on=["middle", "rump", "chest"])


def under_the_hat():
    """The mop white at the sides and behind, under a hat: the dark face goes up to the brim in the middle."""
    k.paint(lambda P: np.maximum(1 - inside(np.abs(P[:, 0]) - 0.055, 0.01), 1 - inside(P[:, 1] + 0.17, 0.01)), WHITE, on=["mop"])


def socks(color, top):
    k.paint(lambda P: inside(P[:, 2] - top, 0.008), color, on=["foreleg", "hindleg"])


def bib(color):
    """The trim's colour down the front of the chest and over the shoulders, under the ears."""
    k.paint(lambda P: inside(P[:, 1] + 0.06, 0.01) * inside(0.27 - P[:, 2], 0.01) * inside(P[:, 2] - 0.47, 0.01), color,
            on=["chest", "neck", "foretop"])


def debutante():
    t = TRIM["Debutante"]
    add_body(WHITE)
    add_legs(WHITE)
    add_head()
    under_the_hat()
    # the hair under the hat, and the hat: a great pale brim tipped up at the front, a low crown, two yellow bows
    k.add("hair", ell((0, -0.12, 0.61), (0.105, 0.11, 0.085)), WHITE, "head")
    k.add("brim", ell((0, -0.16, 0.635), (0.25, 0.25, 0.014), rot=(-16, -6, 0)), HAT, "head", fuse=False, surface="skin")
    k.add("hatcrown", ell((0, -0.14, 0.665), (0.105, 0.105, 0.065)), HAT, "head", fuse=False, surface="skin")
    for side in (1, -1):
        for j, (dx, dz, rot) in enumerate(((0.032, 0.0, 30), (0.065, 0.012, 60))):
            k.add(f"bow{side}{j}", ell((dx * side, -0.09, 0.72 + dz), (0.034, 0.024, 0.04), rot=(0, rot * side, 0)), t,
                  "head", fuse=False, surface="fur")
    # the ringlets: thick balls stacked down each side of the face to the chest, their ends yellow and fringed
    for side, s in ((1, "R"), (-1, "L")):
        for i, z in enumerate((0.56, 0.5, 0.44, 0.38, 0.32, 0.27)):
            k.add(f"ringlet{s}{i}", ell((0.098 * side, -0.205, z), (0.043, 0.04, 0.036)), WHITE if i < 5 else t, f"ear{s}")
        for j, d in enumerate(((0.0, -0.3, -1), (0.6, -0.2, -0.8), (-0.5, -0.2, -0.8))):
            d = unit(d[0] * side, d[1], d[2])
            k.add(f"fringe{s}{j}", f.spike((0.098 * side, -0.205, 0.245), d, 0.06, 0.022), t, f"ear{s}", fuse=False,
                  surface="fur")
    # the collar and the yellow bib under it
    k.add("collar", torus((0, -0.17, 0.46), unit(0, -0.6, 1), 0.06, 0.018), t, "head")
    bib(t)
    waist_band()
    socks(t, 0.1)
    # the tail: a great yellow plume shaped like an egg, on a short stalk close to the rump
    k.add("tail", tube(TAIL[:2], [0.03, 0.028]), t, "tail")
    k.add("plume", ell((0.03, 0.225, 0.5), (0.07, 0.065, 0.11), rot=(-25, 15, 0)), t, "tail")


def matron():
    t = TRIM["Matron"]
    add_body(WHITE)
    add_legs(WHITE)
    add_head()
    under_the_hat()
    # the cap: a pink dome with a peak over the brow, white scallops, white pom-poms at the back
    k.add("hair", ell((0, -0.12, 0.605), (0.105, 0.115, 0.085)), WHITE, "head")
    k.add("cap", ell((0, -0.15, 0.632), (0.118, 0.135, 0.09)), t, "head", fuse=False, surface="fur")
    k.add("peak", ell((0, -0.275, 0.65), (0.098, 0.088, 0.013), rot=(-22, 0, 0)), t, "head", fuse=False, surface="fur")
    for j, x in enumerate((-0.055, 0.0, 0.055)):
        k.add(f"scallop{j}", ell((x, -0.16, 0.712 - abs(x) * 0.5), (0.03, 0.034, 0.014)), WHITE, "head", fuse=False,
              surface="fur")
    # the white pom-poms: a great ball over each ear's root and a cluster up the back of the cap
    for side in (1, -1):
        k.add(f"pompom{side}", ell((0.112 * side, -0.11, 0.6), (0.056, 0.056, 0.056)), WHITE, "head", fuse=False, surface="fur")
        k.add(f"pompomhi{side}", ell((0.07 * side, -0.06, 0.695), (0.05, 0.05, 0.05)), WHITE, "head", fuse=False, surface="fur")
    k.add("pompomtop", ell((0, -0.04, 0.73), (0.046, 0.046, 0.046)), WHITE, "head", fuse=False, surface="fur")
    # the ears: long white flaps down to the chest, pink at the ends with a fringe of round pink lobes
    pts = [(0.07, -0.17, 0.6), (0.1, -0.2, 0.48), (0.108, -0.2, 0.38), (0.104, -0.19, 0.29)]
    k.add("lock", blade(pts, [0.045, 0.052, 0.05, 0.04], unit(1, -0.5, 0), 0.5), WHITE, "ear{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 2] - 0.33, 0.006), t, on=["lock"])
    for j, dx in enumerate((-0.026, 0.0, 0.026)):
        k.add(f"locklobe{j}", ell((0.104 + dx, -0.19, 0.27 - (0.008 if dx == 0 else 0)), (0.014, 0.014, 0.03)), t,
              "ear{s}", fuse=False, mirror=True, surface="fur")
    # the collar and the pink bib over the chest and shoulders
    k.add("collar", torus((0, -0.165, 0.455), unit(0, -0.6, 1), 0.062, 0.02), t, "head")
    bib(t)
    waist_band()
    # the cuffs: pink lower legs with a fringe of pink tufts flaring up and out
    socks(t, 0.13)
    for bone, y, nm in (("leg{s}", FORE_Y, "fore"), ("hind{s}", HIND_Y, "hind")):
        for j, a in enumerate(np.linspace(-1.6, 1.6, 4)):
            d = unit(math.sin(a), -math.cos(a), 0.9)
            base = np.array((LEG_X, y - 0.006, 0.12)) + np.array((math.sin(a), -math.cos(a), 0)) * 0.026
            k.add(f"{nm}cuffspike{j}", f.spike(base, d, 0.05, 0.022), t, bone, fuse=False, mirror=True, surface="fur")
    # the tail: a great pink ball close behind the rump
    k.add("tail", tube(TAIL[:2], [0.026, 0.024]), WHITE, "tail")
    k.add("tailball", ell((0.03, 0.235, 0.46), (0.078, 0.078, 0.078)), t, "tail")


def trimmed(src, out, trim):
    global k
    k = Kit(src, coat="fur")
    f.k = k
    if trim in SHAPES:
        clipped(trim)
    elif trim == "Debutante":
        debutante()
    else:
        matron()
    k.build(voxel=0.007, smooth=4, band=0.005, wband=0.06)
    k.eye_states(f.eyes)
    k.export(out)


if __name__ == "__main__":
    trimmed(*args(), "Heart")
