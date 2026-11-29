# Terapagos-Stellar sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/terapagosstellar.py -- <the export's .glb> <out.glb>
#
# A form that is another body (kind b). The face, the eyes' five states and the navy skin are the Normal Form's
# (terapagos.py: its eye(), its colours, its crystal()); the crystal panels are made as the Terastal Form's are
# (terapagosterastal.py: its cells(), panel() and merged()), so the three read as one Pokemon.
#
# From the references, largest mass first, with its share of the whole's height (pictures without the star / here):
#   1. the orb: a great ball of crystal facets, deep violet-navy and shining, its panels holding glyphs of every
#      colour, the largest and brightest in its lower half (0.72 / 0.71);
#   2. a ring of hexagonal gems of many colours floating round the orb's upper half, a little wider than it (the
#      whole's width: 1.35 of the orb's / 1.33);
#   3. on top, the small crystal turtle: a faceted teal shell ringed by a crown of white crystal spikes, its navy
#      head raised at the front under a cap of blue crystal (the head 0.16 of the orb's width / 0.22), and a great
#      teal crystal fin swept up and back to its right (+X here, which the front camera sees).
# Left out: the Stellar star that floats over its head (a drawn emblem: it would set the height and shrink the
# whole), the sparkles round it.
#
# The skeleton: body (0, 0, 0.34), head (0, -0.1, 0.6).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, eye_look, outward, on_ell, args, sibling

base = sibling("terapagos")
terastal = sibling("terapagosterastal")
NAVY, MINT = base.NAVY, base.MINT

# From the pictures
ORB_DARK, ORB_MID, ORB_LIGHT = "#2C2478", "#3E3196", "#5546B0"
LINES = "#8A7CD2"
GLYPHS = ["#7AE070", "#F6A04A", "#5CD8F8", "#B98BF0", "#F08CC8", "#F5DC50", "#E86070", "#8FB8F8"]
TILES = ["#7AE070", "#F5DC50", "#B98BF0", "#E86070", "#5CD8F8", "#F08CC8", "#F6A04A", "#9ADFE8"]
TEAL, TEAL_LIGHT, SPIKE, CAP = "#6FDCC8", "#A8F0DC", "#F2F6FF", "#4F9EF0"

ORB_C, ORB_R = np.array([0.0, 0.0, 0.3]), np.array([0.26, 0.26, 0.265])
HEAD_C, HEAD_R = np.array([0.0, -0.105, 0.645]), np.array([0.058, 0.06, 0.056])
EYE_D, EYE_HALF = (0.74, -0.64, 0.16), (0.027, 0.028)
VOXEL = 0.004


def orb(k):
    k.add("lines", outward(ell(ORB_C, ORB_R * 0.995, sub=5)), LINES, "body", fuse=False, surface="shell",
          glow="#4A4470")
    plates = {ORB_DARK: [], ORB_MID: [], ORB_LIGHT: []}
    glyphs = {g: [] for g in GLYPHS}
    for i, (mid, corners) in enumerate(terastal.cells(64, 1.1)):
        if mid[2] > 0.9:
            continue                                # under the turtle on top
        plates[(ORB_DARK, ORB_MID, ORB_LIGHT)[i % 3]].append(
            terastal.panel(ORB_C, ORB_R, mid, corners, 0.93, 0.985, 1.022))
        if (i % 3 != 2) if mid[2] < 0.1 else (i % 3 == 0):   # fewer glyphs higher up
            size = 0.62 if mid[2] < 0.1 else 0.44     # the largest, brightest glyphs in the lower half
            glyphs[GLYPHS[i % len(GLYPHS)]].append(
                terastal.panel(ORB_C, ORB_R, mid, corners, size, 1.026, 1.036))
    for col, shapes in plates.items():
        k.add("orb" + col[1:], terastal.merged(shapes), col, "body", fuse=False, surface="shell")
    for col, shapes in glyphs.items():
        if shapes:
            k.add("glyph" + col[1:], terastal.merged(shapes), col, "body", fuse=False, surface="shell",
                  glow=dim(col))


def dim(col, f=0.35):
    return "#%02X%02X%02X" % tuple(int(int(col[j:j + 2], 16) * f) for j in (1, 3, 5))


def ring(k):
    """The ring of hexagonal gems floating round the orb's upper half, tipped a little up behind."""
    tilt = math.radians(10)
    for j in range(12):
        a = math.radians(j * 30 + 15)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        c = ORB_C + (0, 0, 0.09) + d * 0.33 + (0, 0, math.tan(tilt) * 0.33 * math.sin(a))
        n = unit(*(d + (0, 0, 0.15)))
        u = np.cross((0, 0, 1.0), n); u /= np.linalg.norm(u)
        v = np.cross(n, u)
        pts = []
        for h in range(6):
            t = math.radians(h * 60)
            p = c + 0.05 * (math.cos(t) * u + math.sin(t) * v)
            pts += [p - n * 0.012, p + n * 0.012]
        col = TILES[j % len(TILES)]
        k.add(f"tile{j}", hull(pts), col, "body", fuse=False, surface="shell", glow=dim(col, 0.3))


def crystal_turtle(k):
    # the faceted teal shell on the orb's top
    top = ORB_C + (0, 0.02, ORB_R[2] - 0.03)
    pts = [top + (0.1 * math.cos(a), 0.11 * math.sin(a), 0.0) for a in np.radians(np.arange(10) * 36)]
    pts += [top + (0.065 * math.cos(a), 0.075 * math.sin(a), 0.055) for a in np.radians(np.arange(8) * 45 + 20)]
    pts += [top + (0.0, 0.01, 0.085)]
    k.add("shell", hull(pts, merge=6.0), TEAL, "body", fuse=False, surface="shell", glow="#2E6E62")
    # the crown of white crystal spikes round its foot
    for j in range(12):
        a = math.radians(j * 30)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        root = top + d * np.array([0.1, 0.11, 0]) + (0, 0, 0.004)
        tip = root + d * 0.03 + (0, 0, 0.055 + 0.02 * (j % 2))
        k.add(f"spike{j}", base.spike(root, tip, 0.014), SPIKE, "body", fuse=False, glow="#6A7078")
    # the neck and the head, raised at the front
    k.add("neck", tube([top + (0, -0.04, 0.03), (0, -0.09, 0.6), HEAD_C + (0, 0.01, -0.02)],
                       [0.047, 0.045, 0.042]), NAVY, "head")
    k.add("ghead", ell(HEAD_C, HEAD_R), NAVY, "head")
    k.add("snout", ell(HEAD_C + (0, -0.04, -0.012), (0.04, 0.032, 0.032)), NAVY, "head")
    # the cap of blue crystal over the crown, laid back
    c = HEAD_C + (0, 0.008, 0.045)
    k.add("cap", hull([c + (-0.04, -0.02, 0.0), c + (0.04, -0.02, 0.0), c + (-0.035, 0.04, -0.005),
                       c + (0.035, 0.04, -0.005), c + (0.0, -0.01, 0.03), c + (0.0, 0.05, 0.022)]), CAP, "head",
          fuse=False, glow="#203F66")
    # the great teal crystal fin swept up and back to +X
    r0 = top + (0.06, 0.06, 0.05)
    k.add("fin0", base.crystal(r0, r0 + (0.13, 0.07, 0.09), 0.03), TEAL, "body", fuse=False, glow="#2E6E62")
    k.add("fin1", base.crystal(r0 + (0.02, 0.03, -0.01), r0 + (0.15, 0.13, 0.02), 0.026), TEAL_LIGHT, "body",
          fuse=False, glow="#3A6E64")


def lay_eyes(k, state):
    lid, ink = srgb(NAVY), srgb(MINT)
    for s in (1, -1):
        p, n = on_ell(HEAD_C, HEAD_R, (EYE_D[0] * s, EYE_D[1], EYE_D[2]))
        look = eye_look(state, base.eye, lid, ink, line=0.16)
        k.decal(p, n, EYE_HALF, look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0026, rings=20, segs=56)


def stellar(src, dst):
    k = Kit(src, coat="shell")
    crystal_turtle(k)
    orb(k)
    ring(k)
    k.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.03)
    k.eye_states(lambda st: lay_eyes(k, st))
    k.export(dst)


if __name__ == "__main__":
    stellar(*args())
