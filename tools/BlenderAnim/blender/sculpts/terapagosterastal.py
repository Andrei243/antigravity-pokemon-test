# Terapagos-Terastal sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/terapagosterastal.py -- <the export's .glb> <out.glb>
#
# A form that is another body (kind b): not the Normal Form's high-legged turtle but a great low dome. The face, the
# eyes' five states, the navy skin and the mint crystals are the base's (terapagos.py: its colours, its eye(), its
# crystal()), so the two read as one Pokemon.
#
# From the references, largest mass first, with its share of the whole's length (pictures / here):
#   1. the shell: a broad dome of crystal panels, hexagons and pentagons, deep blue-violet with glowing mint lines
#      between them, many of them holding a glyph of another colour (yellow, pink, green, cyan, violet, orange),
#      a white cut gem on its top (0.62 / 0.6);
#   2. the fringe of glowing fur round its rim: spiky locks out and down all round the front and sides, three great
#      flame-like tufts streaming back and up behind; pale yellow-green at the root, mint, cyan at the tips (the
#      whole's outline: 1.0);
#   3. the head, small, navy, peering out under the shell's front: one great eye a side (the base's blue eye with its
#      white star and pink ring), a mint zigzag of crystal laid back over its crown (0.16 / 0.17);
#   4. short dark legs, only the front feet showing under the fringe, three mint claws each.
# Left out: the drawn glow and sparkles round it.
#
# The skeleton: body (0, 0, 0.18), head (0, -0.26, 0.16), legR/L (+-0.16, -0.12, 0.1), hindR/L (+-0.16, 0.12, 0.1).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, unit, eye_look, outward, spread, on_ell, args, sibling

base = sibling("terapagos")
NAVY, NAVY_DARK, MINT, LAVENDER = base.NAVY, base.NAVY_DARK, base.MINT, base.LAVENDER

# From the pictures
PANEL, PANEL_LIGHT = "#3B379C", "#4C54B8"
LINES = "#62E6D8"
GEM = "#EEF8F2"
GLYPHS = ["#F9DE0F", "#F49AD0", "#8FE07A", "#64DDF8", "#B98BF0", "#F6A04A", "#F4F4F8"]
FUR_ROOT, FUR_MID, FUR_TIP = "#D2F4A4", "#7FEFC6", "#4FCFEA"

DOME_C, DOME_R = np.array([0.0, 0.03, 0.115]), np.array([0.235, 0.27, 0.175])
HEAD_C, HEAD_R = np.array([0.0, -0.3, 0.118]), np.array([0.07, 0.074, 0.066])
EYE_D, EYE_HALF = (0.72, -0.66, 0.2), (0.032, 0.034)
VOXEL = 0.0056


def merged(shapes):
    """Several closed shapes as one (one piece, one material)."""
    V, F, n = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v, float))
        F += [[i + n for i in face] for face in f]
        n += len(v)
    return np.vstack(V), F


def cells(n, turn=0.0):
    """The sphere cut into n cells about n evenly spread points (hexagons, a few pentagons): each cell's middle and
    its corners, on the unit sphere."""
    D = spread(n, turn)
    V, F = hull(D, merge=0.0)
    idx = [int(np.argmin(((D - v) ** 2).sum(1))) for v in V]
    around = {i: [] for i in range(n)}
    for f in F:
        m = V[f].mean(0)
        m /= np.linalg.norm(m)
        for j in f:
            around[idx[j]].append(m)
    out = []
    for i in range(n):
        d = D[i]
        a, b = np.cross(d, (0.3, 0.2, 1.0)), None
        a /= np.linalg.norm(a)
        b = np.cross(d, a)
        Q = np.array(around[i])
        ang = np.arctan2(Q @ b, Q @ a)
        Q = Q[np.argsort(ang)]
        keep = [Q[0]] + [q for p, q in zip(Q[:-1], Q[1:]) if np.linalg.norm(p - q) > 1e-4]
        out.append((d, np.array(keep)))
    return out


def lay(c, r, d, s=1.0):
    """A point of the unit sphere laid on the ellipsoid, s times out."""
    return c + r * d * s


def panel(c, r, mid, corners, shrink, lo, hi):
    """A flat-topped plate of a cell, its corners drawn in toward the middle by shrink, from lo to hi times out."""
    pts = []
    for q in corners:
        q = mid + (q - mid) * shrink
        q /= np.linalg.norm(q)
        pts += [lay(c, r, q, lo), lay(c, r, q, hi)]
    pts.append(lay(c, r, mid, hi))         # its middle raised: a big cell's flat top would sink under the ground
    return hull(pts, merge=4.0)


def shell(k):
    # the glowing mint ground the panels stand on, its lower half drawn in under the fringe
    def squash(V):
        V = V.copy()
        V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.45, V[:, 2])
        return V
    k.add("lines", outward(ell(DOME_C, DOME_R * 0.995, deform=squash, sub=5)), LINES, "body", fuse=False,
          surface="shell", glow="#2C8A80")
    plates = {PANEL: [], PANEL_LIGHT: []}
    glyphs = {g: [] for g in GLYPHS}
    for i, (mid, corners) in enumerate(cells(44, 0.4)):
        if mid[2] < -0.3 or mid[2] > 0.97:        # under the fringe; the top is the gem's
            continue
        plates[PANEL if i % 5 else PANEL_LIGHT].append(panel(DOME_C, DOME_R, mid, corners, 0.91, 0.985, 1.024))
        if i % 4 != 1:
            glyphs[GLYPHS[i % len(GLYPHS)]].append(panel(DOME_C, DOME_R, mid, corners, 0.42, 1.026, 1.038))
    for col, shapes in plates.items():
        k.add("panel" + col[1:], merged(shapes), col, "body", fuse=False, surface="shell")
    for col, shapes in glyphs.items():
        if shapes:
            dim = "#%02X%02X%02X" % tuple(int(int(col[j:j + 2], 16) * 0.35) for j in (1, 3, 5))
            k.add("glyph" + col[1:], merged(shapes), col, "body", fuse=False, surface="shell", glow=dim)
    # the white cut gem on top
    top = lay(DOME_C, DOME_R, np.array([0, 0, 1.0]))
    ring = [top + (0.055 * math.cos(a), 0.055 * math.sin(a), -0.012) for a in np.radians(np.arange(8) * 45 + 22.5)]
    crown = [top + (0.032 * math.cos(a), 0.032 * math.sin(a), 0.026) for a in np.radians(np.arange(8) * 45)]
    k.add("gem", hull(ring + crown), GEM, "body", fuse=False, surface="shell", glow="#5E6A66")


def body_and_legs(k):
    k.add("belly", ell(DOME_C + (0, 0, -0.03), (0.2, 0.23, 0.08)), NAVY, "body")
    k.add("neck", tube([(0, -0.17, 0.11), (0, -0.25, 0.115)], [0.05, 0.05]), NAVY, "head")
    k.add("ghead", ell(HEAD_C, HEAD_R), NAVY, "head")
    for nm, y in (("leg", -0.13), ("hind", 0.13)):
        hip = np.array([0.15, y, 0.09])
        foot = np.array([0.165, y - 0.02, 0.03])
        k.add(nm, tube([hip, foot], [0.05, 0.045]), NAVY, nm + "{s}", mirror=True)
        k.add(nm + "foot", ell(foot + (0, -0.012, -0.004), (0.05, 0.058, 0.03)), NAVY, nm + "{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 2] - 0.012, 0.003), NAVY_DARK, on=["legfoot", "hindfoot"])
    # three mint claws on each front foot
    for s in (1, -1):
        f = np.array([0.165 * s, -0.162, 0.03])
        for j, dx in enumerate((-0.026, 0.0, 0.026)):
            p = f + (dx, -0.04 + 0.006 * abs(dx) / 0.026, 0.0)
            k.add(f"claw{'RL'[s < 0]}{j}", hull([p + (-0.009, 0.012, -0.012), p + (0.009, 0.012, -0.012),
                                                p + (-0.009, 0.012, 0.012), p + (0.009, 0.012, 0.012),
                                                p + (0, -0.014, -0.004)]), MINT, "leg" + "RL"[s < 0], fuse=False,
                  glow="#2E6E62")


def fringe(k):
    """The glowing fur round the rim: locks out and down all round but the face, three great tufts behind."""
    rim = DOME_C + (0, 0, -0.03)
    n = 0
    for a in np.arange(-157.5, 158, 15):          # degrees from straight ahead (-Y) round toward +X
        if abs(a) < 32:
            continue                              # the face
        t = math.radians(a)
        d = np.array([math.sin(t), -math.cos(t), 0.0])
        root = rim + np.array([d[0] * DOME_R[0], d[1] * DOME_R[1], 0]) * 0.9
        long = (0.09 + 0.045 * abs(a) / 157.5) * (1.0, 0.82, 1.12)[n % 3]
        sweep = np.array([0.0, 0.35 * abs(a) / 157.5, 0.0])     # the locks behind sweep back
        out = unit(*(d + sweep))
        tip = root + out * long + (0, 0, -0.035 + 0.025 * (n % 2))
        mid = root + out * long * 0.5 + (0, 0, 0.006)
        k.add(f"fur{n}", blade([root, mid, tip], [0.048, 0.034, 0.012], (0, 0, 1), 0.6), FUR_MID, "body")
        n += 1
    # the three great plumes behind, streaming back low and out, the middle one highest, their tips lifting
    for j, (x, h) in enumerate(((-0.11, 0.17), (0.0, 0.22), (0.11, 0.17))):
        root = np.array([x, 0.22, 0.13])
        pts = [root, root + (x * 0.5, 0.09, 0.025), root + (x * 0.6, 0.18, h * 0.4), root + (x * 0.6, 0.25, h * 0.68)]
        k.add(f"tuft{j}", blade(pts, [0.08, 0.07, 0.048, 0.015], (1, 0, 0), 0.62), FUR_MID, "body")

    def ring(P):
        q = (P[:, :2] - DOME_C[:2]) / DOME_R[:2]
        return np.hypot(q[:, 0], q[:, 1])
    k.paint(lambda P: inside(ring(P) - 1.04, 0.05), FUR_ROOT, on=["fur", "tuft"])
    k.paint(lambda P: inside(1.32 - ring(P), 0.06) * inside(P[:, 2] - 0.2, 0.04), FUR_TIP, on=["fur", "tuft"])
    k.paint(lambda P: inside(0.2 - P[:, 2], 0.04), FUR_TIP, on=["tuft"])


def crest(k):
    """The mint zigzag of crystal laid back over the crown, lavender at its far end."""
    a = HEAD_C + (0.0, -0.034, 0.058)
    b = a + (0.026, 0.024, 0.012)
    c = b + (-0.03, 0.026, 0.01)
    d = c + (0.026, 0.026, 0.008)
    k.add("cr0", base.crystal(a, b, 0.011), MINT, "head", fuse=False, glow="#2E6E62")
    k.add("cr1", base.crystal(b, c, 0.012), MINT, "head", fuse=False, glow="#2E6E62")
    k.add("cr2", base.crystal(c, d, 0.0115), LAVENDER, "head", fuse=False, glow="#4A3F70")


def lay_eyes(k, state):
    lid, ink = srgb(NAVY), srgb(MINT)
    for s in (1, -1):
        p, n = on_ell(HEAD_C, HEAD_R, (EYE_D[0] * s, EYE_D[1], EYE_D[2]))
        look = eye_look(state, base.eye, lid, ink, line=0.16)
        k.decal(p, n, EYE_HALF, look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0026, rings=20, segs=56)


def terastal(src, dst):
    k = Kit(src, coat="shell")
    body_and_legs(k)
    fringe(k)
    shell(k)
    crest(k)
    k.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.03)
    k.eye_states(lambda st: lay_eyes(k, st))
    k.export(dst)


if __name__ == "__main__":
    terastal(*args())
