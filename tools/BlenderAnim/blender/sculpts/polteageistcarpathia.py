# Polteageist-Carpathia sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/polteageistcarpathia.py -- <the export's Polteageist-Carpathia.glb> <out.glb>
#
# Grown from Polteageist's script (sibling("polteageist")): its pot's profile and foot, its spout on -X and its handle
# on +X, the crack in its +X front, the ghost risen out of its top with its fingers on the front rim and an arm over
# the +X side, its legs under the foot, and the lid lifted on its head and tilted back. The line's colours and its
# spirals, bracts and flowers are Sinistea-Carpathia's (sibling("sinisteacarpathia")). What changes, from the project's
# own picture (11855-Carpathian-Polteageist.jpg) and its brief (CP-dex-5-forms.md, "272. Carpathian Polteageist: the
# clay teapot"): the pot is a village teapot glazed cream, a wavy green line under its shoulder with a row of brown
# dots, brown spirals and green curls round its belly, a brown line and dots at its waist and a pale beige glaze
# below; spout, handle and foot are terracotta clay; in the crack the gold tea shows with the painted rooster on it;
# the ghost is pale gold linden tea with bright green spirals for eyes and a dark smile, a linden bract and flower on
# its +X arm; the lid is cream with a brown band, a green line round its dome and an ochre rim and knob.
# Left out as drawn effects: the steam, the drifting petals, the drips falling from the crack and the tea ribbon
# looping down from the spout (a short band of tea round the spout's tip stands for it, as round Sinistea-Carpathia's
# handle). Simplified: the brown dashes on the shoulder and the dots and scallops of the lid.
# The skeleton: body (0, 0, 0.17) alone, the same as Polteageist's; everything is the body's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, lathe, outward, ring_band, args, sibling

pt = sibling("polteageist")
sc = sibling("sinisteacarpathia")
si = pt.si

CLAY, CLAY_DARK, CREAM, BROWN, GREEN = sc.CLAY, sc.CLAY_DARK, sc.CREAM, sc.BROWN, sc.GREEN
OCHRE, TEA_GREEN = sc.OCHRE, sc.TEA_GREEN
BEIGE = "#DCCDB2"                                # the pot's lower glaze
LID_RIM, KNOB = "#E2CB8C", "#E6D49A"             # the lid's pale ochre rim and knob
GHOST, GHOST_INK = "#E6CB60", "#6A4A1A"          # the linden tea risen as the ghost
EYE_GREEN, EYE_DARK, EYE_RIM = "#A6EA74", "#2E7A2E", "#3D5A1C"
CRACK_TEA, CRACK_LOW = "#E2BE4C", "#F0DA8E"      # the tea seen through the crack
ROOSTER, COMB, TAIL = "#8A3E24", "#C8382A", "#3F8A3A"

# --- the frame (the base's) ---------------------------------------------------------------------------------------
POT, TOP = pt.POT, pt.TOP
GHOST_C, GHOST_R = pt.GHOST_C, pt.GHOST_R
LID_C, LID_D = pt.LID_C, pt.LID_D
EYE_X, EYE_Z, EYE_HALF = pt.EYE_X, pt.EYE_Z, (0.019, 0.021)
WAVE_Z, DOTS_TOP = 0.226, 0.212
LINE_Z, DOTS_LOW = 0.092, 0.104
VOXEL = pt.VOXEL


def crack_look(u, v):
    """The tea in the crack, gold above and paler below, with the painted rooster standing on it."""
    t = np.clip((0.35 - v) / 0.9, 0, 1)[:, None]
    c = srgb(CRACK_TEA) * (1 - t) + srgb(CRACK_LOW) * t
    def disc(cu, cv, ru, rv):
        return ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 < 1
    c[disc(-0.3, 0.18, 0.34, 0.38) & (v > -0.1)] = srgb(TAIL)                  # the tail's fan behind
    c[disc(0.02, -0.06, 0.36, 0.26)] = srgb(ROOSTER)                          # the body
    c[disc(0.3, 0.26, 0.14, 0.16)] = srgb(ROOSTER)                            # the head
    c[disc(0.3, 0.06, 0.08, 0.16)] = srgb(ROOSTER)                            # the neck
    c[disc(0.32, 0.44, 0.1, 0.07)] = srgb(COMB)                               # the comb
    c[disc(0.33, 0.12, 0.05, 0.07)] = srgb(COMB)                              # the wattle
    c[(np.abs(u - 0.47) < 0.07) & (np.abs(v - 0.26) < 0.035)] = srgb(OCHRE)   # the beak
    for x in (-0.06, 0.1):                                                    # the legs
        c[(np.abs(u - x) < 0.04) & (v < -0.28) & (v > -0.66)] = srgb(ROOSTER)
    return c


def swirl_eye(u, v):
    """The ghost's eye: a bright green disc with a dark green spiral in it and a dark rim."""
    c = sc.spiral_look(EYE_GREEN, EYE_DARK, turns=2, width=0.12, centre=0.16)(u, v)
    c[np.hypot(u, v) > 0.84] = srgb(EYE_RIM)
    return c


# --- the parts ----------------------------------------------------------------------------------------------------
def pot(k):
    k.add("pot", si.cup_solid(POT, TOP), CREAM, "body")
    az = lambda P: np.arctan2(P[:, 0], -P[:, 1])
    rad = lambda P: np.hypot(P[:, 0], P[:, 1])
    z = lambda P: P[:, 2]
    side = lambda P: (rad(P) > np.interp(P[:, 2], [p[1] for p in POT], [p[0] for p in POT]) - 0.006)
    k.paint(lambda P: inside(z(P) - (LINE_Z - 0.002), 0.0015), BEIGE, on=["pot"])
    k.paint(lambda P: inside(np.abs(z(P) - LINE_Z) - 0.0024, 0.0011) * side(P), BROWN, on=["pot"])
    k.paint(lambda P: inside(np.abs(z(P) - sc.wave(az(P), WAVE_Z, amp=0.005, n=8)) - 0.0028, 0.0011) * side(P),
            GREEN, on=["pot"])
    k.paint(lambda P: sc.dots(az(P), z(P), P, DOTS_TOP, n=16, r=0.0048, phase=0.07) * side(P), BROWN, on=["pot"])
    k.paint(lambda P: sc.dots(az(P), z(P), P, DOTS_LOW, n=16, r=0.0048, phase=0.21) * side(P), BROWN, on=["pot"])
    k.paint(lambda P: inside(TOP - 0.005 - z(P), 0.0015) * inside(rad(P) - 0.08, 0.0015), GHOST, on=["pot"])
    # the belly's pattern: a big brown spiral on the front, curls round the rest, none where the crack is
    p, n = pt.on_pot(0.0, 0.156)
    k.decal(p, n, (0.036, 0.036), sc.spiral_look(CREAM, BROWN, turns=2, width=0.11), eps=0.0025, rings=20, segs=64)
    for a, col, size, zz in ((-1.0, BROWN, 0.03, 0.158), (-1.95, GREEN, 0.026, 0.162), (math.pi, BROWN, 0.032, 0.158),
                             (2.3, GREEN, 0.026, 0.162), (-0.5, GREEN, 0.02, 0.17)):
        p, n = pt.on_pot(a, zz)
        k.decal(p, n, (size, size), si.curl_look(CREAM, col, width=0.11), eps=0.0025, rings=18, segs=64)
    # the crack on the +X front, the rooster in it
    p, n = pt.on_pot(1.0, 0.162)
    k.decal(p, n, (0.05, 0.064), crack_look, eps=0.0028, outline=pt.CRACK, rings=18, segs=80)
    # the rim of the opening, the foot and its ring, in clay
    k.add("rim", si.gold_ring((0, 0, TOP - 0.002), 0.083, 0.0065), CREAM, "body", fuse=False)
    k.add("foot", lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.056), (0.072, 0.056), (0.075, 0.064), (0.07, 0.072),
                                                (0.0, 0.074)], seg=64), CLAY, "body", fuse=False)
    k.add("footring", lathe((0, 0, 0), (0, 0, 1), [(0.0, 0.042), (0.082, 0.042), (0.088, 0.049), (0.085, 0.058),
                                                    (0.0, 0.058)], seg=64), CLAY_DARK, "body", fuse=False)


def spout(k):
    pts = [(-0.118, 0.0, 0.142), (-0.168, 0.0, 0.156), (-0.212, 0.0, 0.196), (-0.238, 0.0, 0.238),
           (-0.252, 0.0, 0.252)]
    k.add("spout", outward(tube(pts, [0.036, 0.026, 0.019, 0.016, 0.017])), CLAY, "body", fuse=False)
    # the tea at the spout's mouth: a band of the ghost's tea round its tip
    k.add("teaband", ring_band((-0.243, 0.0, 0.243), (-0.014, 0.0, 0.014), 0.0205, 0.012, thick=0.0056), TEA_GREEN,
          "body", fuse=False, surface="skin")


def handle(k):
    pts = [(0.122, 0.0, 0.222), (0.172, 0.0, 0.246), (0.214, 0.0, 0.226), (0.222, 0.0, 0.18), (0.198, 0.0, 0.132),
           (0.15, 0.0, 0.106), (0.13, 0.0, 0.104)]
    k.add("handle", outward(tube(pts, [0.012, 0.0115, 0.0115, 0.0115, 0.0115, 0.012, 0.013])), CLAY, "body",
          fuse=False)


def ghost(k):
    """The base's ghost of tea, in the linden tea's gold, with a bract and a flower on its +X arm."""
    k.add("ghost", ell(GHOST_C, GHOST_R, deform=lambda V: V * (1 + 0.1 * np.clip(-V[:, 2:3], 0, 1))), GHOST, "body",
          surface="skin")
    k.add("ghostneck", ell((0.0, 0.0, 0.272), (0.07, 0.066, 0.03)), GHOST, "body", surface="skin")
    for s in (1, -1):
        nm = "R" if s > 0 else "L"
        k.add("palm" + nm, ell((0.036 * s, -0.084, 0.274), (0.022, 0.014, 0.012)), GHOST, "body", surface="skin")
        for j, dx in enumerate((-0.013, 0.0, 0.013)):
            k.add(f"finger{nm}{j}", tube([(0.036 * s + dx, -0.09, 0.276), (0.036 * s + dx, -0.098, 0.266)],
                                         [0.0075, 0.0068]), GHOST, "body", surface="skin")
    k.add("arm", tube([(0.05, 0.0, 0.31), (0.09, -0.006, 0.312), (0.11, -0.016, 0.29), (0.1, -0.03, 0.276)],
                      [0.016, 0.014, 0.013, 0.013]), GHOST, "body", surface="skin")
    k.add("hand", ell((0.096, -0.036, 0.272), (0.018, 0.016, 0.011)), GHOST, "body", surface="skin")
    for s in (1, -1):
        nm = "R" if s > 0 else "L"
        k.add("leg" + nm, tube([(0.03 * s, 0.0, 0.08), (0.038 * s, -0.006, 0.04), (0.044 * s, -0.012, 0.022)],
                               [0.017, 0.016, 0.015]), GHOST, "body", surface="skin")
        k.add("foot" + nm, ell((0.046 * s, -0.022, 0.013), (0.021, 0.027, 0.013)), GHOST, "body", surface="skin")
    def smile(u, v):
        c = np.tile(srgb(GHOST), (len(u), 1))
        line = -0.2 + 0.55 * u * u
        c[(np.abs(v - line) < 0.3) & (np.abs(u) < 0.9)] = srgb(GHOST_INK)
        return c
    p, n = pt.on_ell(GHOST_C, GHOST_R, (0.0, -1.0, -0.42))
    k.decal(p, n, (0.016, 0.008), smile, eps=0.0022, rings=10, segs=56)
    # the linden bract and flower lying on the +X arm, clear of the face
    sc.bract(k, (0.064, -0.012, 0.326), (0.75, -0.55, -0.15), 0.044, 0.011, up=(0.1, -0.3, 1.0), name="armbract")
    sc.flower(k, (0.104, -0.03, 0.302), r=0.0072, name="armflower", up=(0.4, -0.6, 0.7))


def lid(k):
    """The base's lid, lifted on the ghost's head and tilted back: cream, a brown band, a green line round its dome,
    a pale ochre rim and knob."""
    d = LID_D
    du = unit(*d)
    k.add("lidlow", lathe(LID_C, d, [(0.0, 0.0), (0.094, 0.0), (0.0935, 0.012), (0.0895, 0.022), (0.0, 0.022)],
                          seg=64), CREAM, "body", fuse=False)
    k.add("lidband", lathe(LID_C, d, [(0.0, 0.0215), (0.0905, 0.0215), (0.087, 0.0295), (0.0, 0.0295)], seg=64),
          CLAY, "body", fuse=False)
    k.add("lidtop", lathe(LID_C, d, [(0.0, 0.029), (0.087, 0.029), (0.0795, 0.0385), (0.062, 0.053), (0.036, 0.061),
                                     (0.0, 0.063)], seg=64), CREAM, "body", fuse=False)
    k.add("lidline", si.gold_ring(LID_C + du * 0.0455, 0.0712, 0.0034, axis=d), GREEN, "body", fuse=False)
    k.add("lidrim", si.gold_ring(LID_C, 0.094, 0.0055, axis=d), LID_RIM, "body", fuse=False)
    k.add("knob", lathe(LID_C, d, [(0.0, 0.058), (0.012, 0.058), (0.01, 0.07), (0.024, 0.076), (0.025, 0.085),
                                   (0.014, 0.092), (0.0, 0.094)], seg=40), KNOB, "body", fuse=False)


def lay_eyes(k, state):
    for s in (1, -1):
        p, n = pt.on_ell(GHOST_C, GHOST_R, (EYE_X * s / GHOST_R[0] * 1.2, -1.0, (EYE_Z - GHOST_C[2]) / GHOST_R[2]))
        look = eye_look(state, swirl_eye, srgb(GHOST), srgb(GHOST_INK), line=0.17)
        k.decal(p, n, EYE_HALF, look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0022, rings=20, segs=56)


def polteageistcarpathia(src, dst):
    k = Kit(src, coat="shell")
    pot(k)
    spout(k)
    handle(k)
    ghost(k)
    lid(k)
    k.build(voxel=VOXEL, smooth=3, band=0.004, wband=0.03)
    sc.board(k)
    k.eye_states(lambda st: lay_eyes(k, st))
    k.export(dst)


if __name__ == "__main__":
    polteageistcarpathia(*args())
