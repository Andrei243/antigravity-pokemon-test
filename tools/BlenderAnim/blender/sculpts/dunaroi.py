# Dunaroi sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunaroi.py -- <the export's Dunaroi.glb> <out.glb>
# Carpathia No. 10173, the great delta dune (CP-dex-3b-river-and-caves-more.md, 173), grown from Dunel (dunel.py: its
# palette, its wind ripples, its grass blades and its dark round eyes). From its picture: a great, low, broad beast of
# rippled golden sand lying long on the ground, its broad head the front of its mass with no neck, its back rising
# behind into a long ridge; deep patient eyes under heavy lids with soft folds below them, a wide gentle smile; four
# short heavy legs bent under it with broad rounded feet, toes lumped at their fronts; on the ridge a little old forest:
# twisted dark oaks with roots gripping the sand and round lumpy crowns, moss and trailing vines down the flanks, tufts
# of dune grass; along the flanks the crescent hoofprints of wild horses pressed into the sand.
# The export has no sculptor in the game: a generated body on root, body (0, 0, 0.163), head (0, 0, 0.242), sprout
# (0, -0.071, 0.598) and armL, armR (-+0.215, -0.03, 0.185). The picture's body is not that one: the head bone's joint
# is in the middle of the back, the sprout's over the trees (its clips throw it 0.4 to 0.8 in a hit), the arms'
# mid-flank (turned 96 to 99 degrees in a cheer): every part is on `body`, and those bones carry nothing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, lumpy, eye_look, args, sibling

du = sibling("dunel")

SAND, GROOVE, CREST = du.SAND, du.GROOVE, du.CREST
PRINT = "#A98A4C"           # the hoofprints
FOLD = "#B89A5C"            # the lids' and the folds' lines, the smile
SMILE = "#6E5432"
BARK = "#4C3A2A"
LEAF = "#4F7A36"
LEAF_LIT = "#6D9A4A"
MOSS = "#6E8C3E"

HUMP = np.array([0.0, 0.04, 0.17])
FACE_C = np.array([0.0, -0.235, 0.155])
EYE = np.array([0.082, -0.338, 0.205])
TREES = [((0.03, -0.12), 0.11, 1.0, 51), ((-0.08, 0.0), 0.1, 0.85, 52), ((0.07, 0.05), 0.15, 1.2, 53),
         ((-0.03, 0.17), 0.12, 0.95, 54), ((0.09, 0.24), 0.09, 0.8, 55)]


def ridge_z(x, y):
    """The top of the back over (x, y): the hump's surface."""
    q = 1 - (x / 0.205) ** 2 - ((y - HUMP[1]) / 0.31) ** 2
    return HUMP[2] + 0.175 * np.sqrt(np.clip(q, 0, 1))


def face_free(P):
    """1 away from the smooth places round the eyes."""
    m = np.ones(len(P))
    for s in (1, -1):
        d = np.sqrt(((P[:, 0] - EYE[0] * s) / 0.05) ** 2 + ((P[:, 2] - EYE[2]) / 0.04) ** 2)
        m = m * (1 - inside(d - 1, 0.3) * (P[:, 1] < -0.25))
    return m


def tree(k, base, height, scale, seed):
    """An old twisted oak: a fused trunk leaning and bending, roots gripping the sand, round lumpy crowns (loose)."""
    rs = np.random.RandomState(seed)
    bx, by = base
    z0 = float(ridge_z(np.array([bx]), np.array([by]))[0])
    b = np.array([bx, by, z0 - 0.02])
    lean = np.array([rs.uniform(-0.04, 0.04), rs.uniform(-0.03, 0.03), 0.0])
    p1 = b + (0, 0, height * 0.45) + lean * 0.6 + (rs.uniform(-0.02, 0.02), 0, 0)
    top = b + (0, 0, height) + lean
    k.add(f"trunk{seed}", tube([b, p1, top], [0.022 * scale, 0.017 * scale, 0.013 * scale]), BARK, "body",
          surface="shell")
    for j in range(3):
        a = 2 * math.pi * j / 3 + rs.uniform(0, 1.5)
        d = np.array([math.cos(a), math.sin(a), 0])
        r1 = b + (0, 0, 0.03)
        r2 = b + d * 0.05 * scale + (0, 0, 0.0)
        r2[2] = float(ridge_z(np.array([r2[0]]), np.array([r2[1]]))[0]) - 0.004
        k.add(f"root{seed}_{j}", tube([r1, (r1 + r2) / 2 + (0, 0, 0.004), r2], [0.014, 0.011, 0.009]), BARK, "body",
              surface="shell")
    # branches out of the top, each ending in a crown
    crowns = [top + (0, 0, 0.025)]
    for j in range(2):
        a = 2 * math.pi * j / 2 + rs.uniform(0, 3)
        d = np.array([math.cos(a), math.sin(a) * 0.8, 0.35])
        end = p1 + (top - p1) * 0.6 + d * 0.06 * scale
        k.add(f"branch{seed}_{j}", tube([p1 + (top - p1) * 0.5, end], [0.011, 0.009]), BARK, "body",
              surface="shell")
        crowns.append(end + (0, 0, 0.02))
    for j, c in enumerate(crowns):
        r = (0.052 if j == 0 else 0.04) * scale
        k.add(f"crown{seed}_{j}", ell(c, (r, r * 0.95, r * 0.62), rot=(0, 0, rs.uniform(0, 90)),
                                      deform=lumpy(4, 3, 0.18), sub=3), LEAF if (j + seed) % 2 else LEAF_LIT, "body",
              fuse=False, surface="leaf")
    return b


def dunaroi(src, out):
    k = Kit(src, coat="skin")
    # the body: a long low hump, its back the ridge; the broad head the front of the mass
    def low(V):
        V = V.copy()
        V[:, 2] = np.maximum(V[:, 2], -0.72)
        return V
    V, F = ell(HUMP, (0.205, 0.31, 0.175), deform=low)
    k.add("hump", (du.rippled(V, HUMP, 0.05, 0.02, keep=face_free), F), SAND, "body")
    V, F = ell(FACE_C, (0.18, 0.135, 0.125), deform=low)
    k.add("face", (du.rippled(V, FACE_C, 0.045, 0.016, keep=face_free), F), SAND, "body")
    k.add("jowls", ell((0, -0.25, 0.09), (0.17, 0.12, 0.075)), SAND, "body")
    k.add("rump", ell((0, 0.27, 0.1), (0.17, 0.12, 0.1)), SAND, "body")
    # four short heavy legs, bent under the flanks, with broad rounded feet and lumped toes
    for name, y, fwd in (("fore", -0.18, -1), ("hind", 0.22, 1)):
        top = np.array([0.15, y, 0.14])
        knee = np.array([0.17, y + 0.02 * fwd, 0.07])
        foot = np.array([0.165, y + 0.05 * fwd, 0.05])
        k.add(f"{name}leg", tube([top, knee, foot], [0.07, 0.06, 0.05]), SAND, "body", mirror=True)
        k.add(f"{name}foot", ell(foot + (0, 0.01 * fwd, -0.02), (0.05, 0.065, 0.032)), SAND, "body", mirror=True)
        for j, dx in enumerate((-0.028, 0.0, 0.028)):
            k.add(f"{name}toe{j}", ell(foot + (dx, 0.058 * fwd, -0.03), (0.018, 0.02, 0.018)), SAND, "body",
                  mirror=True)

    # the ripples, the face kept smoother round the eyes
    groove, crest = du.ripple_masks(HUMP, 0.05, groove=0.16, crest=(0.47, 0.57),
                                    keep=lambda P: face_free(P) * smoothstep(0.03, 0.06, P[:, 2]))
    k.paint(crest, CREST)
    k.paint(groove, GROOVE)
    k.paint(lambda P: np.ones(len(P)), BARK, on=["trunk", "root", "branch"])
    # the heavy lids over the eyes and the soft folds under them, and the wide gentle smile
    def lids(P):
        m = np.zeros(len(P))
        for s in (1, -1):
            dx = P[:, 0] - EYE[0] * s
            for zc, w, bend in ((0.03, 0.05, -6.0), (-0.032, 0.042, 5.0), (-0.048, 0.034, 5.0)):
                zl = EYE[2] + zc + bend * dx * dx
                m = np.maximum(m, inside(np.abs(P[:, 2] - zl) - 0.0032, 0.0014) * inside(np.abs(dx) - w, 0.004))
        return m * (P[:, 1] < -0.27)
    k.paint(lids, FOLD)
    def smile(P):
        zl = 0.122 + 1.2 * P[:, 0] ** 2
        return inside(np.abs(P[:, 2] - zl) - 0.0042, 0.0016) * inside(np.abs(P[:, 0]) - 0.135, 0.004) \
            * (P[:, 1] < -0.28)
    k.paint(smile, SMILE)
    # the hoofprints along both flanks: crescents pressed into the sand
    def prints(P):
        m = np.zeros(len(P))
        rs = np.random.RandomState(173)
        for i in range(9):
            y = -0.1 + 0.042 * i + rs.uniform(-0.01, 0.01)
            z = 0.2 + (0.035 if i % 2 else -0.0) + rs.uniform(-0.01, 0.01)
            d = np.sqrt((P[:, 1] - y) ** 2 + (P[:, 2] - z) ** 2)
            m = np.maximum(m, inside(np.abs(d - 0.017) - 0.0055, 0.0015) * (P[:, 2] > z - 0.009))
        return m * (np.abs(P[:, 0]) > 0.1)
    k.paint(prints, PRINT)

    # the little old forest on the ridge, moss round the roots and vines trailing down the flanks
    bases = [tree(k, xy, h, sc, sd) for xy, h, sc, sd in TREES]
    def moss(P):
        m = np.zeros(len(P))
        for b in bases:
            d = np.sqrt((P[:, 0] - b[0]) ** 2 + (P[:, 1] - b[1]) ** 2)
            m = np.maximum(m, inside(d - 0.05 - 0.012 * np.sin(9 * np.arctan2(P[:, 1] - b[1], P[:, 0] - b[0])), 0.006))
        # vines: wavy strands hanging from the ridge down each flank
        for i, y in enumerate((-0.15, -0.07, 0.02, 0.1, 0.19, 0.27)):
            yy = y + 0.01 * np.sin(40 * P[:, 2] + i)
            reach = 0.2 + 0.03 * (i % 3)
            m = np.maximum(m, inside(np.abs(P[:, 1] - yy) - 0.0055, 0.002) * (P[:, 2] > reach)
                           * (np.abs(P[:, 0]) > 0.05))
        return m * (P[:, 2] > 0.19) * (P[:, 1] > -0.22)
    k.paint(moss, MOSS, on=["hump", "rump"])
    # tufts of dune grass between the trees, as Dunel's
    for i, (x, y) in enumerate(((-0.1, -0.15), (0.12, 0.14), (-0.1, 0.27))):
        z = float(ridge_z(np.array([x]), np.array([y]))[0])
        rs = np.random.RandomState(1730 + i)
        for j in range(6):
            a = 2 * math.pi * j / 6 + rs.uniform(-0.3, 0.3)
            du.grass_blade(k, f"tuft{i}_{j}", (x + 0.01 * math.cos(a), y + 0.01 * math.sin(a), z - 0.01),
                           (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0), rs.uniform(0.05, 0.075), 0.009, 0.3, "body",
                           du.GRASS if j % 2 else du.GRASS_DARK)

    # the eyes: Dunel's dark eye, deep under a heavy lid (its top cut level)
    look = du.dark_eye(glint=(0.3, 0.2, 0.28))
    def cut(th):
        c, s = math.cos(th), math.sin(th)
        top = 0.62 - 0.22 * c * c
        return min(1.0, top / s) if s > top else 1.0
    lid = srgb(SAND)
    def lay(state):
        fn = eye_look(state, look, lid, srgb(du.INK), line=0.2)
        for s in (1, -1):
            f = fn if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(fn)
            k.decal(EYE * (s, 1, 1), unit(0.32 * s, -1.0, 0.18), (0.026, 0.028), f, eps=0.004, rings=20, segs=56,
                    outline=cut)
    k.build(voxel=0.0055, smooth=3, band=0.006, wband=0.05)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    dunaroi(*args())
