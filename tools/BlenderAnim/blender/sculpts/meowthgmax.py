# Meowth-Gmax sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meowthgmax.py -- <the export's Meowth-Gmax.glb> <out.glb>
# The design, from the two pictures: Meowth stretched up immeasurably tall. Largest first: the body, one long column
# from the hips to the head, a little wider at the hips, pale cream over its lower front and running up into reddish
# brown over the shoulders and back; the head at its top, brown, wide at the cheeks, with Meowth's black ears lined
# brown, the gold coin glowing on its brow, narrow gold eyes under a flat lid with a thin slit pupil, a small shut mouth
# with two fangs and long dark whiskers; the arms raised high on either side of the head, dark brown paws at the top;
# short cream legs on tan feet; a thin brown tail curling up on the +X side into a spiral. The red clouds wind round
# the neck under the head. Built by Meowth's own functions where they are pure (ears, coin, tail, whiskers).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, srgb, inside, smoothstep, unit, eye_look, args, sibling, on_ell,
                       max_cloud, MAX_RED)

mw = sibling("meowth")
BROWN, PAW, CREAM, FOOT = "#94604A", "#6E4234", "#F4E8C4", "#D8B888"
EAR, LINING = mw.EAR, mw.LINING
GOLD, RIDGE = "#FFD64A", "#A8641E"
EYE_GOLD, INK = "#F4DC5A", "#221C20"
MOUTH, FANG = "#4A2228", "#FFFFFF"
WHISKER = "#3A2C2A"

G = 1.25                                  # the head a quarter larger than the first build's, its face with it
H, HR = np.array([0.0, -0.025, 1.3]), np.array([0.145, 0.115, 0.112]) * G


def at(x, y, z):
    """A place laid out on the first build's head, on the grown head."""
    return H + G * np.array([x, y, z])


def lid_cut(top):
    """An eye's outline cut flat along its top at v = top: its reach at each angle."""
    def cut(th):
        s = math.sin(th)
        return min(1.0, top / s) if s > 1e-6 else 1.0
    return cut


def meowth_gmax(src, out):
    k = Kit(src, coat="fur")

    # The column of the body: a soft loaf, 0.19 of the height across at mid and 0.25 at the hips, the shoulders as
    # wide as the hips, leaning a hair forward at the top
    COL = [(0, 0.005, 0.2), (0, 0.0, 0.38), (0, -0.005, 0.58), (0, -0.01, 0.78), (0, -0.014, 0.97), (0, -0.018, 1.12)]
    k.add("column", tube(COL, [0.165, 0.152, 0.142, 0.142, 0.152, 0.16]), BROWN, "body")
    k.add("hips", ell((0, 0.0, 0.23), (0.185, 0.155, 0.16)), BROWN, "body")
    k.add("shoulders", ell((0, -0.018, 1.12), (0.18, 0.13, 0.095)), BROWN, "body")

    # Short cream legs on tan feet; the -X foot lifted a little forward, its sole to the front, as the pictures do
    k.add("legR", tube([(0.08, 0.0, 0.17), (0.088, -0.006, 0.09), (0.09, -0.012, 0.05)], [0.07, 0.06, 0.052]),
          CREAM, "legR")
    k.add("footR", ell((0.092, -0.055, 0.032), (0.064, 0.09, 0.036)), FOOT, "legR")
    k.add("legL", tube([(-0.08, 0.0, 0.17), (-0.088, -0.05, 0.13), (-0.092, -0.1, 0.1)], [0.07, 0.06, 0.054]),
          CREAM, "legL")
    k.add("footL", ell((-0.094, -0.13, 0.105), (0.064, 0.05, 0.08), rot=(-30, 0, 0)), FOOT, "legL")

    # The cream over the lower front, running up into brown; all round below the hips' top
    def cream(P):
        front = inside(P[:, 1] - 0.01, 0.03) * inside(P[:, 2] - (0.86 - 0.25 * smoothstep(0.0, 0.08, P[:, 1] + 0.08)), 0.09)
        low = inside(P[:, 2] - 0.42, 0.08)
        return np.maximum(front, low) * inside(P[:, 2] - 1.0, 0.01)
    k.paint(cream, CREAM, on=["column", "hips", "leg"])

    # The arms raised high on either side of the head, elbows out, dark paws at the top
    k.add("arm", tube([(0.1, -0.02, 1.14), (0.2, -0.03, 1.17), (0.26, -0.04, 1.27), (0.27, -0.045, 1.4)],
                      [0.056, 0.052, 0.05, 0.048]), BROWN, "arm{s}", mirror=True)
    k.add("paw", ell((0.272, -0.05, 1.45), (0.06, 0.053, 0.055)), PAW, "arm{s}", mirror=True)

    # The head: brown, wide at the cheeks, on the column's top
    k.add("head", ell(H, HR), BROWN, "head")
    k.add("cheek", ell(at(0.06, -0.025, -0.045), np.array((0.1, 0.082, 0.07)) * G), BROWN, "head", mirror=True)
    mw.add_ears(k, base=at(0.075, 0.01, 0.07), tip=at(0.15, 0.03, 0.21),
                radii=[r * G for r in (0.06, 0.046, 0.024, 0.006)], coat=BROWN, root=0.1)

    # The tail: thin and brown, out behind and curling up on the +X side into its spiral
    pts, spiral = mw.curled_tail((0, 0.08, 0.2), [(0.04, 0.15, 0.14), (0.12, 0.2, 0.13), (0.2, 0.22, 0.17)],
                                 (0.25, 0.22, 0.26), (0.92, -0.38, 0), 0.08, 0.02, 0.012, turns=1.35)
    k.add("tail", tube(pts + spiral[:1], [0.032, 0.03, 0.029, 0.028, 0.028]), BROWN, "tail")
    k.add("tailcurl", tube(spiral, np.linspace(0.028, 0.023, len(spiral))), BROWN, "tail")

    # The coin on its brow, glowing, a brown mark across it
    c, n = on_ell(H, HR, (0, -0.55, 0.85), lift=0.01)
    up = np.array([0, 0, 1.0]) - n * n[2]; up /= np.linalg.norm(up)
    side = np.cross(up, n)
    half = (0.05 * G, 0.062 * G)
    k.add("coin", mw.coin(c, n, up, half=half, thick=0.03), GOLD, "head", fuse=False, surface="metal", glow=GOLD)
    for i, s in enumerate((-0.15, -0.45)):
        p = c + n * 0.016 + up * s * half[1]
        w = half[0] * 0.6 * math.sqrt(max(0.0, 1 - s * s))
        k.add(f"ridge{i}", hull([p + side * sx * w + up * sz * 0.008 + n * sn * 0.004
                                 for sx in (-1, 1) for sz in (-1, 1) for sn in (-1, 1)]), RIDGE, "head", fuse=False,
              surface="metal")

    # Dark whiskers, two a side from the cheeks: few, short and thick enough to stay in the game's pixels
    for i, (a, b) in enumerate([(at(0.12, -0.08, -0.045), at(0.2, -0.07, -0.02)),
                                (at(0.12, -0.075, -0.07), at(0.195, -0.06, -0.095))]):
        k.add(f"whisker{i}", tube([a, (a + b) / 2, b], [0.016, 0.013, 0.009], seg=10, per=6), WHISKER, "head",
              fuse=False, mirror=True, surface="hair")

    # A small shut mouth, a dark line curving down at its corners, two fangs from it
    CB, CM = srgb(BROWN), srgb(MOUTH)
    def mouth(u, v):
        col = np.tile(CB, (len(u), 1))
        col[(np.abs(v - (0.3 - 0.55 * u * u)) < 0.26) & (np.abs(u) < 0.9)] = CM
        return col
    pm, nm = on_ell(at(0, -0.02, -0.045), np.array((0.11, 0.105, 0.08)) * G, (0, -1, -0.15))
    k.decal(pm, nm, (0.04 * G, 0.022 * G), mouth, eps=0.003, rings=12, segs=48)
    for s in (1, -1):
        t = pm + G * np.array([0.02 * s, -0.004, 0.0])
        k.add(f"fang{'R' if s > 0 else 'L'}", hull([t + G * np.array(p) for p in ((0.013, 0.003, 0.003),
                                                    (-0.013, 0.003, 0.003), (0, -0.01, 0.003), (0.0, -0.003, -0.03))]),
              FANG, "head", fuse=False, surface="shell")

    # The red clouds: a short wisp off each shoulder in open air, trailing out and down, none behind the neck or
    # before the face (a ring round the neck read as a collar of beads from behind)
    size = 0.045 * 1.55
    path = [(0.255, -0.05, 1.02), (0.31, -0.025, 1.0), (0.345, 0.02, 0.985), (0.355, 0.07, 1.0), (0.34, 0.1, 1.03)]
    k.add("cloud", max_cloud(path, size), MAX_RED, "body", fuse=False, glow=MAX_RED, mirror=True)

    # The eyes: narrow and gold under a flat lid, a thin dark slit, a dark rim
    cut = lid_cut(0.4)
    CG, CI, CW = srgb(EYE_GOLD), srgb(INK), srgb("#FFFFFF")
    def eye(u, v):
        reach = np.array([cut(t) for t in np.arctan2(v, u)])
        rho = np.sqrt(u * u + v * v) / reach
        col = np.tile(CI, (len(u), 1))
        col[rho < 0.78] = CG
        col[(np.abs(u + 0.05) < 0.13 * np.sqrt(np.clip(1 - (v / 0.7) ** 2, 0, 1))) & (rho < 0.78)] = CI
        return col
    de = unit(0.5, -0.82, 0.24)
    E = on_ell(H, HR, de)[0]
    eup = unit(0.2, 0, 1)
    def eyes(state):
        look = eye_look(state, eye, CB, CI, line=0.17)
        k.decal(E, de, (0.04 * G, 0.042 * G), look, eps=0.005, rings=20, segs=56, outline=cut, up=eup, mirror=True)

    k.build(voxel=0.0072, band=0.008)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    meowth_gmax(*args())
