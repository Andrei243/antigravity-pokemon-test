# Skiddo-Carpathia (the dancing kid of the New Year's goat dance), grown from Skiddo's script (skiddo.py, imported as
# sibling("skiddo")): its body, legs, head, face, eyes, ears, horns, white bib and shaggy fringe are Skiddo's, built by
# a copy of skiddo() below with only what the form changes changed (the colours, the collar, the back and the tail).
#   blender --background --factory-startup --python sculpts/skiddocarpathia.py -- <the export's Skiddo-Carpathia.glb> <out.glb>
# Written to be grown from: gogoatcarpathia.py imports its pieces (sibling("skiddocarpathia")): the woven collar of
# rolls, the bell, the blanket of ribbons painted over the back with its loose ribbon ends, the tuft of ribbons for a
# tail, the ribbon knots on the horns.
#
# The form, from its picture (docs/art/reference/gemini/carpathia/11672-Carpathian-Skiddo.jpg) and its brief
# (CP-dex-5-forms.md, 257): the same small kid goat as Skiddo, its coat darker (a dark brown body, the crown and the
# round ears a lighter brown, the face white as Skiddo's); the leafy collar is a thick woven collar of four rolls (red,
# green, yellow and blue; the picture's zigzag embroidery is left to the rolls' colours) with little gold bells hanging
# round its lower edge; the sprig on the back is a blanket of ribbons in red, yellow, green and blue laid over the back
# and hanging down the flanks, bells at some of their ends; the tail is a tuft of the same ribbons curling up and back;
# small ribbons are knotted round the horns' roots and two hang from the +X horn; dark grey legs, white socks, orange
# hooves.
# Picture ratios: head 0.36 of the height (Skiddo's build 0.37), collar 0.22 of the height deep at the front (here 0.2),
# ribbon ends hanging some 0.12 of the height under the blanket's edge (here 0.11 to 0.14), a bell 0.03 of the height
# across (here 0.045, raised so it reads at the game's size).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, slab, lathe, ring_band, outward, srgb, inside, unit, args, sibling

sk = sibling("skiddo")
t, dl = sk.t, sk.dl

BODY, HEADC, DARK, SOCK, HOOF = "#4C3E3A", "#6A5A4F", "#4A484D", "#EEF0F3", "#D8643E"
WHITE, NOSE, HORN, BAND = "#F7F6F2", "#55534E", "#4E4B4A", "#2F2D30"
MOUTH, TONGUE, INK = "#8C2E38", "#EE8A92", "#16141A"
RED, YELLOW, GREEN, BLUE = "#D2343A", "#F2CE45", "#2E9A4C", "#3B7EC2"
GOLD, GOLDDARK = "#D9A63A", "#7A5A1E"
RIBBONS = [GREEN, RED, YELLOW, BLUE]


# --- the form's own pieces (gogoatcarpathia.py builds with them too) ---------------------------------------------------

def bell(k, name, top, r, bone, mirror=False):
    """A little gold bell hanging from top: round, with a flared lip; a dark mouth under it."""
    top = np.array(top, float)
    c = top - np.array([0, 0, 1.05 * r])
    k.add(name, lathe(c, (0, 0, 1), [(0, -0.08 * r), (0.8 * r, -0.08 * r), (1.0 * r, 0.12 * r), (0.98 * r, 0.5 * r),
                                     (0.72 * r, 0.88 * r), (0.32 * r, 1.04 * r), (0, 1.06 * r)], seg=20),
          GOLD, bone, fuse=False, mirror=mirror, surface="metal")
    k.add(name + "m", lathe(c, (0, 0, 1), [(0, -0.13 * r), (0.55 * r, -0.13 * r), (0.55 * r, -0.03 * r),
                                           (0, -0.03 * r)], seg=16),
          GOLDDARK, bone, fuse=False, mirror=mirror, surface="metal")


def torus(c, d, R, r, off=0.0, seg=48, n=14):
    """A ring of round section (a roll of a collar) round the axis d through c, its middle off along d."""
    prof = [(R + r * math.cos(a), off + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return lathe(c, d, prof + prof[:1], seg=seg)


def collar(k, c, d, rolls, bells, bone="body", bell_r=0.01, sway=0.0):
    """
    A woven collar of rolls round the neck's root: each roll (offset along d, R, r, colour); bells (angles from straight
    ahead in degrees) hang from under the lowest roll.
    """
    c, d = np.array(c, float), unit(*d)
    for i, (off, R, r, col) in enumerate(rolls):
        k.add(f"collar{i}", torus(c, d, R, r, off), col, bone, fuse=False, surface="cloth")
    off, R, r, _ = rolls[0]
    a = np.cross(d, (1.0, 0, 0)); a /= np.linalg.norm(a)          # in the ring's plane, toward the front-ish
    if a[1] > 0:
        a = -a
    b = np.array([1.0, 0, 0])
    for j, ang in enumerate(np.radians(bells)):
        p = c + d * (off - r * 0.6) + (a * math.cos(ang) + b * math.sin(ang)) * (R + r * 0.2)
        bell(k, f"cbell{j}", p - np.array([0, 0, 0.002]), bell_r, bone)


def surface_x(shapes, y, z):
    """The outermost x of the given parts' meshes at (y, z): a ray from far out on +X."""
    best = None
    for V, F in shapes:
        h = BVHTree.FromPolygons(V.tolist(), F).ray_cast(Vector((1.0, y, z)), Vector((-1.0, 0, 0)))
        if h[0] is not None and (best is None or h[0][0] > best):
            best = h[0][0]
    return best if best is not None else 0.0


def blanket(k, shapes, y0, y1, stripes, edge, drop, length, width, thick, bone="body", bell_r=0.01, bells=(1, 3),
            colours=RIBBONS, mask=None):
    """
    A blanket of ribbons over the back: stripes across the body from y0 to y1 painted down to an edge that steps
    (edge - drop on every other stripe), and on both flanks each ribbon's loose end hanging from under the paint,
    longer and shorter in turn, cut in a swallowtail; bells hang from the ends of the stripes named in bells (by index
    modulo 4). shapes are the trunk's parts, which the ends are hung against.
    """
    w = (y1 - y0) / stripes
    for i in range(stripes):
        lo, hi = y0 + i * w, y0 + (i + 1) * w
        ze = edge - drop * (i % 2)
        col = colours[i % len(colours)]
        lim = mask if mask is not None else (lambda P: 1.0)
        k.paint(lambda P, lo=lo, hi=hi, ze=ze, lim=lim: inside(ze - P[:, 2], 0.0025) * inside(lo - P[:, 1], 0.0022)
                * inside(P[:, 1] - hi, 0.0022) * lim(P), col)
        yc = (lo + hi) / 2
        L = length * (1.0, 0.72, 0.88, 0.62)[i % 4]
        ztop = ze + 0.35 * length
        zbot = ze - L
        xt = surface_x(shapes, yc, ztop)
        xm = max(surface_x(shapes, yc, z) for z in np.linspace(zbot, ztop, 7))
        h = w * 0.46 * 0.5 * 2 * width
        for s in (1, -1):
            a = np.array([s * (xt - 0.004), yc, ztop])
            b = np.array([s * (xm + 0.005), yc, zbot])
            ez = b - a
            outline = [(-h, 0), (h, 0), (h, np.linalg.norm(ez)), (0, np.linalg.norm(ez) - h * 0.9),
                       (-h, np.linalg.norm(ez))]
            k.add(f"rib{i}{'R' if s > 0 else 'L'}", slab(outline, a, (0, 1.0, 0), ez, thick), col, bone,
                  fuse=False, surface="cloth")
            if i % 4 in bells:
                bell(k, f"rbell{i}{'R' if s > 0 else 'L'}", b + np.array([0, 0, 0.004]), bell_r, bone)


def ribbon_tuft(k, root, ribbons, bone="tail", f=0.35, bells=(), rise=0.5, fall=0.3):
    """A tuft of ribbons from root: each (direction, curl (a second direction the ribbon bends toward), length, half
    width, colour); flattened across their bend. rise is the share of the length along the direction, fall the share
    of the last stretch along the curl. Bells hang from the ends named in bells."""
    root = np.array(root, float)
    for i, (d, curl, L, hw, col) in enumerate(ribbons):
        d, curl = unit(*d), unit(*curl)
        p1 = root + d * L * rise
        p2 = p1 + (d * 0.55 + curl * 0.6) * L * 0.42
        p3 = p2 + curl * L * fall
        face = np.cross(d, curl)
        if np.linalg.norm(face) < 1e-3:
            face = np.array([1.0, 0, 0])
        k.add(f"tuft{i}", outward(blade([root, p1, p2, p3], [hw, hw, hw * 0.95, hw * 0.8], face, f)), col, bone,
              fuse=False, surface="cloth")
        if i in bells:
            bell(k, f"tbell{i}", p3 - np.array([0, 0, hw * 0.6]), hw * 0.9, bone)


def knot(k, name, P, radii, at, colours, bone="head"):
    """Narrow ribbon bands knotted round a horn at its point at, one beside another along it."""
    c, ax = P[at], P[at + 1] - P[at - 1]
    ax = ax / np.linalg.norm(ax)
    n = len(colours)
    for j, col in enumerate(colours):
        k.add(f"{name}{j}", ring_band(c + ax * (j - (n - 1) / 2) * radii[at] * 0.62, ax, radii[at] + 0.0012,
                                      radii[at] * 0.55, thick=0.0035), col, bone, fuse=False, surface="cloth")


def hanging(k, name, root, ribbons, bone="head", f=0.4):
    """Short ribbon ends hanging from a point: each (direction, length, half width, colour)."""
    root = np.array(root, float)
    for i, (d, L, hw, col) in enumerate(ribbons):
        d = unit(*d)
        p = [root, root + d * L * 0.5 + np.array([0, 0.004, 0]), root + d * L]
        k.add(f"{name}{i}", outward(blade(p, [hw, hw, hw * 0.85], (1.0, 0, 0), f)), col, bone, fuse=False,
              surface="cloth")


HORN_PTS = [(0.018, -0.15, 0.385), (0.024, -0.134, 0.418), (0.034, -0.1, 0.436), (0.046, -0.062, 0.438),
            (0.058, -0.028, 0.426), (0.066, -0.004, 0.406)]
HORN_R = [0.0135, 0.0125, 0.011, 0.0095, 0.008, 0.0065]


def skiddo_carpathia(src, out_path):
    k = Kit(src, coat="fur")
    H = np.array([0, -0.155, 0.33])             # the head's middle (its bone is at 0, -0.12, 0.27)
    HR = np.array([0.066, 0.066, 0.068])
    B = np.array([0, 0.015, 0.2])               # the trunk's middle

    # --- Skiddo's trunk, legs and socks, in the form's colours ---------------------------------------------------
    TRUNK = [ell(B, (0.078, 0.15, 0.082)), ell((0, 0.105, 0.205), (0.08, 0.07, 0.08)),
             ell((0, -0.08, 0.205), (0.075, 0.07, 0.08)), ell((0, 0.015, 0.155), (0.07, 0.125, 0.06)),
             ell((0.056, 0.12, 0.155), (0.044, 0.054, 0.07))]
    k.add("barrel", TRUNK[0], BODY, "body")
    k.add("rump", TRUNK[1], BODY, "body")
    k.add("chest", TRUNK[2], BODY, "body")
    k.add("belly", TRUNK[3], BODY, "body")
    k.add("shoulder", ell((0.054, -0.11, 0.15), (0.04, 0.048, 0.066)), BODY, "leg{s}", mirror=True)
    k.add("thigh", TRUNK[4], BODY, "hind{s}", mirror=True)
    dl.leg(k, "fore", 0.058, -0.115, 0.13, (0.032, 0.027, 0.024), "leg{s}", color=DARK, hoof=HOOF)
    dl.leg(k, "hind", 0.059, 0.122, 0.13, (0.033, 0.027, 0.024), "hind{s}", color=DARK, hoof=HOOF, knee=0.006)
    k.paint(lambda P: inside(P[:, 2] - 0.068, 0.0022) * inside(np.abs(P[:, 0]) - 0.12, 0.004), SOCK)

    # --- Skiddo's neck, head, muzzle and nose; the crown a lighter brown than the body ----------------------------
    k.add("neck", tube([(0, -0.095, 0.235), (0, -0.125, 0.29)], [0.048, 0.044]), BODY, "head")
    HEAD = ell(H, HR)
    k.add("head", HEAD, HEADC, "head")
    MUZ = ell(H + (0, -0.046, -0.032), (0.046, 0.044, 0.038), rot=(10, 0, 0))
    k.add("muzzle", MUZ, HEADC, "head")
    k.add("nose", outward(ell(H + (0, -0.085, -0.02), (0.026, 0.018, 0.02), rot=(-15, 0, 0))), NOSE, "head",
          fuse=False, surface="skin")

    FRONT = lambda P: (P[:, 1] < H[1] + 0.025) * (P[:, 2] > 0.24)
    z0 = H[2]
    FACE = t.mirrored([(0.0, z0 + 0.05), (0.028, z0 + 0.042), (0.055, z0 + 0.034), (0.08, z0 + 0.024),
                       (0.098, z0 + 0.012), (0.085, z0 - 0.02), (0.07, z0 - 0.06), (0.055, z0 - 0.12),
                       (0.0, z0 - 0.12)])
    k.paint(lambda P: t.poly_mask(*t.round_about(P, H, HR[0]), FACE, edge=0.002) * FRONT(P), WHITE,
            on=["head", "muzzle"])

    CM, CT = srgb(MOUTH), srgb(TONGUE)
    def mouth(u, v):
        c = np.tile(CM, (len(u), 1))
        c[(v < -0.15) & (np.hypot(u / 0.7, (v + 0.6) / 0.45) < 1)] = CT
        return c
    MC = t.hit(MUZ, H + (0, -1, -0.058), (0, 1, 0))
    k.decal(MC, unit(0, -1, -0.45), (0.026, 0.016), mouth, eps=0.003, rings=10, segs=56,
            outline=lambda th: 1.0 if math.sin(th) < 0 else 0.55)

    k.add("ear", ell((0.072, -0.145, 0.378), (0.034, 0.016, 0.024), rot=(0, -28, -18)), HEADC, "ear{s}", mirror=True)

    # --- the horns, darker, with ribbons knotted round their roots; two ribbon ends from the +X horn's tip ------
    for s in (1, -1):
        sk.horn(k, HORN_PTS, HORN_R, [3], s, colour=HORN, band=BAND)
        P = [np.array(p) * np.array([s, 1, 1.0]) for p in HORN_PTS]
        knot(k, "knot" + ("R" if s > 0 else "L"), P, HORN_R, 1, [RED, GREEN, YELLOW, BLUE])
    tip = np.array(HORN_PTS[4]) + (0.001, 0.0, -0.006)
    k.add("tipknot", ring_band(tip + (0, 0, 0.006), np.array(HORN_PTS[5]) - np.array(HORN_PTS[3]), HORN_R[4] + 0.0012,
                               HORN_R[4] * 0.9, thick=0.0035), GREEN, "head", fuse=False, surface="cloth")
    hanging(k, "hornrib", tip, [((0.25, 0.25, -1), 0.04, 0.0075, RED), ((0.45, 0.05, -1), 0.032, 0.0075, YELLOW)])

    # --- the white bib under the chin (Skiddo's) ------------------------------------------------------------------
    for i, (x, d) in enumerate(((0.0, (0, -0.35, -1)), (0.013, (0.4, -0.3, -1)), (-0.013, (-0.4, -0.3, -1)))):
        sk.spike(k, f"bib{i}", (x, -0.188, 0.262), d, 0.03, 0.011, 0.006, "head", WHITE, side=(1, 0, 0))

    # --- the woven collar of four rolls round the neck's root, bells round its lower edge -------------------------
    collar(k, (0, -0.105, 0.236), (0, -0.5, 1), [(-0.02, 0.072, 0.0115, BLUE), (-0.0005, 0.068, 0.0115, YELLOW),
                                                 (0.019, 0.063, 0.0115, GREEN), (0.0385, 0.057, 0.0115, RED)],
           np.linspace(-125, 125, 9), bell_r=0.0098)

    # --- Skiddo's shaggy fringe, in the body's brown --------------------------------------------------------------
    roots = [((0.064, y, 0.145), (0.6, 0, -1)) for y in np.linspace(-0.05, 0.15, 6)]
    roots += [((0.03, y, 0.11), (0.3, 0.1, -1)) for y in (-0.02, 0.05)]
    roots += [((0.045, 0.175, 0.18), (0.4, 0.8, -0.6)), ((0.0, 0.185, 0.21), (0, 1, -0.4))]
    sk.fringe(k, roots, BODY, 0.042, 0.018, 0.0075)

    # --- the blanket of ribbons over the back, bells at some of their ends ----------------------------------------
    blanket(k, TRUNK, -0.062, 0.128, 7, 0.172, 0.012, 0.05,
            1.0, 0.006, bell_r=0.0095)

    # --- the tail: a tuft of ribbons curling up and back, swept a little toward +X --------------------------------
    ribbon_tuft(k, (0, 0.165, 0.258), [((0.15, 0.45, 1), (0.3, 1, -0.6), 0.1, 0.0085, BLUE),
                                       ((0.35, 0.55, 0.85), (0.6, 0.8, -0.7), 0.095, 0.0085, YELLOW),
                                       ((-0.1, 0.6, 0.8), (-0.2, 1, -0.7), 0.09, 0.0085, RED),
                                       ((0.25, 0.8, 0.55), (0.4, 0.7, -0.9), 0.085, 0.0085, GREEN),
                                       ((0.05, 0.75, 0.65), (0.1, 0.9, -0.8), 0.08, 0.0085, RED)], bells=(3,))

    # --- Skiddo's eyes ----------------------------------------------------------------------------------------------
    de = unit(0.55, -0.82, 0.1)
    E = t.hit(HEAD, H + (0.036, -1, 0.006), (0, 1, 0))
    lay = t.eyes(k, E, de, (0.016, 0.022), srgb(WHITE), srgb(INK), sk.goat_eye(srgb(INK)))

    k.build(voxel=0.0045, band=0.005, wband=0.04)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    skiddo_carpathia(*args())
