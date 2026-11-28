# Dunel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunel.py -- <the export's Dunel.glb> <out.glb>
# Carpathia No. 10172, the little sand mound (CP-dex-3b-river-and-caves-more.md, 172). From its picture: a rounded
# mound of pale golden sand, broad at its foot and rounding to a blunt top, rippled all over by the wind in uneven
# wavy bands (darker grooves, paler crests, each band tilted its own way); a smooth patch at its front where two small
# dark eyes with a white glint peer out; a tuft of green dune grass out of the top, a fan of long pointed blades leaning
# out to the right and drooping at their tips; two tiny rounded paws of sand resting at its front sides.
# The export has no sculptor in the game: a generated body on root (0, 0, 0) and body (0, 0, 0.245), 0.49 tall. Every
# part is on `body` (the only bone it has).
# Written to be grown from (dunaroi.py imports it with sibling("dunel")): the palette, the ripples, the grass blade and
# the eyes are functions taking their places.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, outward, srgb, inside, smoothstep, unit, eye_look, args

# --- the line's palette (sampled from the pictures) ------------------------------------------------------------------
SAND = "#E4CC8E"           # the sand
GROOVE = "#CCAE6E"         # the ripples' shaded grooves
CREST = "#EEDCA4"          # their lit crests
GRASS = "#6F9C46"
GRASS_DARK = "#4C7A34"
INK = "#24180F"            # the eyes


# --- the ripples: uneven wavy bands round a body, each tilted its own way --------------------------------------------
def ripple_phase(P, c, every, wobble=1.0):
    """The ripples' phase at points P about an upright axis through c: rises with height, waved round the body and
    tilted by a slow turn, so that no two bands are level or alike."""
    q = P - np.array(c, float)
    th = np.arctan2(q[:, 1], q[:, 0])
    z = q[:, 2] + wobble * (0.018 * np.sin(2 * th + 1.1 + 22 * q[:, 2]) + 0.01 * np.sin(5 * th + 0.4)
                            + 0.012 * np.sin(3 * th - 9 * q[:, 2]))
    return z / every


def ripple_masks(c, every, keep=None, wobble=1.0, groove=0.2, crest=(0.42, 0.62)):
    """The grooves' and the crests' masks (soft-edged), kept off what keep(P) says (1 where they may lie)."""
    def frac(P):
        f = ripple_phase(P, c, every, wobble)
        return f - np.floor(f)
    def g(P):
        f = frac(P)
        m = inside(np.minimum(f, 1 - f) - groove * 0.5, 0.03)
        return m * (keep(P) if keep else 1)
    def l(P):
        f = frac(P)
        m = inside(np.abs(f - (crest[0] + crest[1]) / 2) - (crest[1] - crest[0]) / 2, 0.03)
        return m * (keep(P) if keep else 1)
    return g, l


def rippled(V, c, every, amp, keep=None):
    """A solid's points pushed out and in round an upright axis by its ripples: terraces that the outline shows."""
    q = V - np.array(c, float)
    f = ripple_phase(V, c, every)
    k = keep(V) if keep else 1
    s = 1 + amp * np.cos(2 * math.pi * f) * k
    V = V.copy()
    V[:, 0] = c[0] + q[:, 0] * s
    V[:, 1] = c[1] + q[:, 1] * s
    return V


# --- the grass: a fan of thick pointed blades, drooping at their tips ------------------------------------------------
def grass_blade(k, name, root, d, length, width, droop, bone, colour, twist=0.0):
    """One blade from root along d, bending over toward the ground by droop at its tip: thick at its root, pointed."""
    d = unit(*d)
    side = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(side) < 1e-3:
        side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    pts = []
    for t in (0.0, 0.3, 0.6, 0.85, 1.0):
        p = np.array(root, float) + d * length * t
        p = p + np.array([0, 0, -droop * length * t * t * 1.0]) + side * twist * length * t * t
        pts.append(p)
    radii = [width, width * 0.92, width * 0.72, width * 0.45, width * 0.14]
    flat = np.cross(d, side)                     # squashed across the blade's face
    k.add(name, outward(blade(pts, radii, flat, 0.42)), colour, bone, fuse=False, surface="leaf")


def tuft(k, top, n, length, bone, seed, spread=1.0, lean=(0.35, -0.05)):
    """A tuft of n blades from the point top, fanned up and out and leaning by lean (x, y)."""
    rs = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + rs.uniform(-0.25, 0.25)
        tilt = rs.uniform(0.35, 1.0) * spread
        d = (math.cos(a) * tilt * 0.75 + lean[0], math.sin(a) * tilt * 0.6 + lean[1], 1.0)
        ln = length * rs.uniform(0.62, 1.0)
        root = np.array(top, float) + (math.cos(a) * 0.022, math.sin(a) * 0.018, -0.018)
        grass_blade(k, f"blade{i}", root, d, ln, length * 0.075, rs.uniform(0.15, 0.55) * tilt, bone,
                    GRASS if i % 3 else GRASS_DARK, twist=rs.uniform(-0.12, 0.12))


# --- the eyes: small, dark, round, a white glint high on the outer side -----------------------------------------------
def dark_eye(ink=INK, glint=(0.3, 0.32, 0.3)):
    I = srgb(ink)
    def look(u, v):
        c = np.tile(I, (len(u), 1))
        c[((u - glint[0]) / glint[2]) ** 2 + ((v - glint[1]) / glint[2]) ** 2 < 1] = (1.0, 1.0, 1.0)
        return c
    return look


def lay_eyes(k, E, de, half, lid, ink=INK, line=0.2):
    """lay(state) for eye_states: a dark eye a side at E (on +X) and its mirror, the lid the colour round it."""
    look = dark_eye(ink)
    lid = srgb(lid) if isinstance(lid, str) else lid
    def lay(state):
        k.decal(E, de, half, eye_look(state, look, lid, srgb(ink), line=line), eps=0.004 * half[0] / 0.017,
                rings=20, segs=56, mirror=True)
    return lay


# --- Dunel ------------------------------------------------------------------------------------------------------------
MOUND = [(0.205, 0.0), (0.212, 0.03), (0.208, 0.07), (0.196, 0.115), (0.177, 0.16), (0.152, 0.205), (0.12, 0.25),
         (0.084, 0.288), (0.045, 0.316), (0.0, 0.328)]
SQUASH = 0.86
FACE = np.array([0.0, -0.13, 0.182])        # the smooth patch's middle
EYE = np.array([0.054, -0.128, 0.19])


def face_free(P):
    """1 away from the smooth face patch, 0 on it."""
    x = P[:, 0] / 0.125
    z = (P[:, 2] - FACE[2]) / 0.085
    return 1 - inside(np.sqrt(x * x + z * z) - 1, 0.25) * (P[:, 1] < -0.04)


def dunel(src, out):
    k = Kit(src, coat="skin")
    # The mound: a lathe of its outline, squashed front to back, rippled where the face isn't
    V, F = lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.0)] + MOUND, seg=64)
    V = V.copy()
    V[:, 1] *= SQUASH
    V = rippled(V, (0, 0, 0), 0.06, 0.02, keep=lambda P: face_free(P) * smoothstep(0.0, 0.05, P[:, 2])
                * smoothstep(0.33, 0.27, P[:, 2]))
    k.add("mound", outward((V, F)), SAND, "body")
    # the smooth face: a soft swelling at the front, set into the mound
    k.add("face", ell((0, -0.1, 0.178), (0.115, 0.04, 0.08)), SAND, "body")
    # the two tiny paws at the front sides, rounded nubs of sand
    k.add("paw", ell((0.172, -0.118, 0.026), (0.048, 0.036, 0.027), rot=(0, 0, -30)), SAND, "body", mirror=True)

    groove, crest = ripple_masks((0, 0, 0), 0.06, groove=0.14, crest=(0.47, 0.57), keep=lambda P: face_free(P) * smoothstep(0.012, 0.03, P[:, 2]))
    k.paint(crest, CREST)
    k.paint(groove, GROOVE)

    # the tuft of dune grass out of the top, leaning out to +X
    tuft(k, (0.0, 0.0, 0.325), 16, 0.205, "body", 1720, spread=1.15)

    lay = lay_eyes(k, EYE, unit(0.32, -1.0, 0.12), (0.0175, 0.02), SAND)
    k.build(voxel=0.0046, smooth=3, band=0.006, wband=0.05)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    dunel(*args())
