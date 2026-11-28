# Pricolici (Carpathia No. 10235) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pricolici.py -- <the export's Pricolici.glb> <out.glb>
# Pricolel grown (pricolel.py, whose colours, locks, ragged ears, glowing eyes and stockings it keeps). From its
# picture (docs/art/reference/gemini/carpathia/10235-Pricolici.jpg) and its brief (CP-dex-4b-towns-more.md, 235): the
# werewolf-dog of the tales, a huge black shaggy dog up on its hind legs, hunched forward; its largest mass a great
# mane of thick black locks over the shoulders, the back and the neck, streaked charcoal grey; the chest charcoal with
# dark chevrons; a wolf's long head carried low and forward, a charcoal muzzle drawn back in a snarl over a fang, a
# black nose, eyes burning orange like coals under a scowling black brow; ragged ears with mauve linings, one standing
# and the other flopped and torn, as the pup's; long arms hanging with the hands at the knees, the forearms and the
# hands charcoal, long curved dark claws; digitigrade legs, great black thighs, charcoal shins and big clawed paws; a
# huge bushy tail hanging behind. The grey mist that trails from it is a drawn effect, left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, outward, srgb, inside, tri, unit, args, sibling

pl = sibling("pricolel")
BLACK, CHAR, GREYP, LINING, NOSE, LINE, INK = pl.BLACK, pl.CHAR, pl.GREYP, pl.LINING, pl.NOSE, pl.LINE, pl.INK
spike, locks, ear, ragged, on_ell = pl.spike, pl.locks, pl.ear, pl.ragged, pl.on_ell
EMBER, CORE = "#FF9A1E", "#FFE27A"
CLAWD, GUM, TOOTH = "#4A464E", "#2A1418", "#EEEAE0"

# joints: body (0, 0, 0.78), arms (+-0.18, -0.1, 0.96), head (0, -0.17, 1.08), ears (+-0.06, -0.21, 1.21),
# tail (0, 0.17, 0.66), legs (+-0.12, 0.05, 0.62)
HC = np.array([0.0, -0.265, 1.14])
HR = np.array([0.122, 0.118, 0.112])
BROW = (0.14, 0.5)


def eye_top(u):
    return BROW[0] + BROW[1] * u


def pricolici(src, out_path):
    k = Kit(src, coat="fur")

    # --- a hunched trunk leaning forward: the hips over the legs, the chest thrust ahead, a hump of shoulders -----
    k.add("hips", ell((0, 0.06, 0.7), (0.15, 0.13, 0.13)), BLACK, "body")
    k.add("waist", ell((0, 0.0, 0.83), (0.135, 0.13, 0.14), rot=(-25, 0, 0)), BLACK, "body")
    k.add("chest", ell((0, -0.1, 0.96), (0.18, 0.15, 0.15), rot=(-30, 0, 0)), BLACK, "body")
    k.add("hump", ell((0, 0.01, 1.05), (0.2, 0.15, 0.13), rot=(-20, 0, 0)), BLACK, "body")
    k.add("neck", tube([(0, -0.06, 1.04), (0, -0.15, 1.09), (0, -0.21, 1.12)], [0.1, 0.095, 0.09]), BLACK, "head")

    # --- the legs: great thighs fused into the hips, the knee forward, a short charcoal shin back to the hock -----
    for s in (1, -1):
        b = "legR" if s > 0 else "legL"
        x = 0.13 * s
        k.add(f"thigh{b}", ell((x, 0.02, 0.5), (0.105, 0.125, 0.2), rot=(22, 0, 0)), BLACK, b)
        k.add(f"shin{b}", tube([(x, -0.05, 0.36), (0.145 * s, -0.02, 0.27), (0.15 * s, 0.05, 0.15), (0.155 * s, 0.0, 0.06)],
                               [0.08, 0.07, 0.058, 0.052]), BLACK, b)
        k.add(f"paw{b}", ell((0.158 * s, -0.07, 0.036), (0.068, 0.095, 0.037)), CHAR, b)
        for i, dx in enumerate((-0.035, 0.0, 0.035)):
            a = np.array([0.158 * s + dx, -0.155, 0.024])
            k.add(f"toe{b}{i}", spike(a + (0, 0.02, 0), (dx * 2.5, -1, -0.45), 0.055, 0.017, 0.013), CLAWD, b,
                  fuse=False, surface="shell")
        k.paint(lambda P, s=s: ragged(P - np.array([0.13 * s, 0, 0]), 0.3, 0.03, 7) * (P[:, 0] * s > 0.05), CHAR,
                on=[f"shin{b}", f"paw{b}", f"thigh{b}"])

    # --- the long arms: black upper arms, charcoal forearms, the hands at the knees with long curved claws -------
    for s in (1, -1):
        b = "armR" if s > 0 else "armL"
        sh, el, wr = np.array([0.19 * s, -0.08, 0.97]), np.array([0.26 * s, -0.04, 0.73]), np.array([0.235 * s, -0.2, 0.52])
        k.add(f"upper{b}", tube([sh, (sh + el) / 2 + (0.01 * s, 0, 0), el], [0.075, 0.068, 0.058]), BLACK, b)
        k.add(f"fore{b}", tube([el, (el + wr) / 2, wr], [0.058, 0.052, 0.046]), BLACK, b)
        hc = wr + np.array([0.0, -0.03, -0.045])
        k.add(f"hand{b}", ell(hc, (0.055, 0.062, 0.058)), CHAR, b)
        k.paint(lambda P, s=s, el=el: inside(P[:, 2] - (el[2] - 0.02 + 0.02 * tri(np.arctan2(P[:, 1] - el[1], P[:, 0] - el[0]) * 1.1)), 0.004)
                * (P[:, 0] * s > 0.15), CHAR, on=[f"fore{b}", f"hand{b}", f"upper{b}"])
        # four long claws curling down and forward
        for i, (dx, dy) in enumerate(((-0.035, -0.02), (-0.012, -0.045), (0.012, -0.045), (0.035, -0.02))):
            root = hc + np.array([dx * s, dy, -0.035])
            k.add(f"claw{b}{i}", spike(root, (0.15 * dx * s * 10, -0.55, -0.85), 0.1, 0.02, 0.014), CLAWD, b,
                  fuse=False, surface="shell")
        # shaggy locks off the elbow
        locks(k, f"elb{b}", [(el + (0.03 * s, 0.03, 0.02), (0.6 * s, 0.6, -0.4), 0.09),
                             (el + (0.04 * s, 0.0, 0.1), (0.8 * s, 0.4, -0.2), 0.08)], BLACK, b, 0.035, 0.022)

    # --- the wolf's head, carried low and forward ---------------------------------------------------------------
    k.add("head", ell(HC, HR), BLACK, "head")
    k.add("cheek", ell(HC + (0.062, -0.04, -0.045), (0.055, 0.058, 0.05)), CHAR, "head", mirror=True)
    k.add("snout", ell(HC + (0, -0.13, -0.035), (0.058, 0.1, 0.052), rot=(4, 0, 0)), CHAR, "head")
    k.add("jaw", ell(HC + (0, -0.1, -0.08), (0.048, 0.08, 0.03)), CHAR, "head")
    k.add("nose", outward(ell(HC + (0, -0.232, -0.018), (0.027, 0.02, 0.022))), NOSE, "head", fuse=False,
          surface="skin")
    def brow(P):
        d = (P - HC) / HR
        crown = inside(-(d[:, 2] - (0.1 + 0.25 * np.clip(np.abs(d[:, 0]) - 0.15, 0, None))), 0.05)
        return crown * inside(np.linalg.norm(d, axis=1) - 1.25, 0.05)
    k.paint(brow, BLACK, on=["head", "cheek", "snout"])
    # the snarl: lips drawn back along each side over white teeth, a fang at each corner
    CG, CT, CC = srgb(GUM), srgb(TOOTH), srgb(CHAR)
    def snarl(u, v):
        c = np.tile(CC, (len(u), 1))
        r = np.abs(v) < 0.6 * (1 - np.abs(u) ** 2)
        c[r] = CG
        teeth = r & (v > 0.15 - 0.45 * np.abs(tri(u * 2.0 + 0.25))) & (np.abs(u) < 0.85)
        c[teeth] = CT
        return c
    k.decal(HC + (0.044, -0.165, -0.068), unit(1, -0.55, -0.3), (0.06, 0.024), snarl, up=unit(0, 0.1, 1), eps=0.003,
            rings=12, segs=56, mirror=True)
    for s in (1, -1):
        a = HC + np.array((0.034 * s, -0.215, -0.07))
        k.add(f"fang{'R' if s > 0 else 'L'}", spike(a, (0.1 * s, -0.25, -1), 0.04, 0.014, 0.011, side=(1, 0, 0)),
              TOOTH, "head", fuse=False, surface="shell")

    # --- ragged ears as the pup's: the left standing, the right flopped and torn ------------------------------
    ear(k, "earL", [(-0.064, -0.245, 1.235), (-0.085, -0.232, 1.31), (-0.112, -0.215, 1.39)], 0.055,
        unit(-0.35, 1, 0.2), BLACK, LINING, "earL")
    ear(k, "earR", [(0.064, -0.245, 1.235), (0.11, -0.24, 1.3), (0.165, -0.232, 1.325), (0.21, -0.245, 1.285)], 0.054,
        unit(0.25, 1, 0.45), BLACK, LINING, "earR")
    k.add("tear", ell((0.19, -0.245, 1.3), (0.014, 0.035, 0.016)), BLACK, "earR", carve=True)
    k.add("nick", ell((-0.114, -0.232, 1.345), (0.014, 0.035, 0.013)), BLACK, "earL", carve=True)

    # --- the chest charcoal, dark chevrons across it --------------------------------------------------------------
    def chest(P):
        front = inside(P[:, 1] - (-0.14 + 0.02 * tri(P[:, 2] * 18)), 0.004) * inside(np.abs(P[:, 0]) - 0.12, 0.008)
        return front * (P[:, 2] > 0.8) * (P[:, 2] < 1.08)
    k.paint(chest, CHAR, on=["chest", "waist", "neck"])
    def chevrons(P):
        v = P[:, 2] - 0.55 * np.abs(P[:, 0])
        band = (np.abs(((v - 0.86) / 0.07) % 1 - 0.5) < 0.13) * (v > 0.82) * (v < 1.02)
        return band * inside(P[:, 1] - (-0.15), 0.004) * inside(np.abs(P[:, 0]) - 0.11, 0.008)
    k.paint(chevrons, BLACK, on=["chest", "waist"])

    # --- the great mane: thick locks over the shoulders, the hump, the neck and the back, some streaked grey ----
    mane = []
    for i, (y, z, ln) in enumerate(((-0.13, 1.15, 0.15), (-0.07, 1.17, 0.17), (0.0, 1.15, 0.17), (0.07, 1.1, 0.15),
                                    (0.12, 1.0, 0.13))):
        mane.append(((0.0, y, z - 0.05), (0.0, 0.6, 0.8), ln))
    locks(k, "maneT", mane, BLACK, "body", 0.05, 0.03)
    side = [((0.12, -0.1, 1.1), (0.55, 0.2, 0.75), 0.15), ((0.17, -0.03, 1.07), (0.8, 0.35, 0.4), 0.15),
            ((0.18, 0.05, 1.0), (0.75, 0.55, 0.1), 0.13), ((0.13, 0.08, 1.1), (0.45, 0.7, 0.55), 0.14),
            ((0.17, -0.12, 0.98), (0.85, 0.1, -0.35), 0.12)]
    locks(k, "maneS", side, BLACK, "body", 0.05, 0.03, mirror=True)
    locks(k, "maneG", [((0.16, -0.08, 1.04), (0.85, 0.15, 0.3), 0.12), ((0.1, 0.02, 1.13), (0.4, 0.5, 0.75), 0.12)],
          CHAR, "body", 0.04, 0.025, mirror=True)
    locks(k, "nape", [((0.07, -0.18, 1.2), (0.4, 0.5, 0.75), 0.1), ((-0.07, -0.18, 1.2), (-0.4, 0.5, 0.75), 0.1),
                      ((0.0, -0.17, 1.22), (0, 0.5, 0.85), 0.11)], BLACK, "head", 0.04, 0.024)
    locks(k, "ruff", [((0.09, -0.27, 1.03), (0.55, -0.2, -0.8), 0.09), ((0.11, -0.2, 1.02), (0.85, 0.1, -0.5), 0.1),
                      ((0.04, -0.3, 1.04), (0.2, -0.45, -0.85), 0.08)], CHAR, "head", 0.035, 0.02, mirror=True)
    locks(k, "flank", [((0.14, 0.08, 0.78), (0.8, 0.4, -0.45), 0.09), ((0.14, 0.12, 0.68), (0.8, 0.5, -0.3), 0.08)],
          BLACK, "body", 0.035, 0.022, mirror=True)
    locks(k, "thighs", [((0.2, 0.05, 0.58), (0.85, 0.3, -0.4), 0.08)], BLACK, "body", 0.035, 0.022, mirror=True)

    # --- the huge bushy tail hanging behind, out toward +X ---------------------------------------------------
    TAIL = [(0, 0.15, 0.66), (0.05, 0.27, 0.57), (0.12, 0.38, 0.45), (0.18, 0.45, 0.35), (0.21, 0.48, 0.28)]
    k.add("tail", tube(TAIL, [0.07, 0.105, 0.115, 0.085, 0.03], seg=24), BLACK, "tail")
    locks(k, "tailtuft", [((0.2, 0.47, 0.3), (0.35, 0.45, -0.85), 0.13), ((0.19, 0.46, 0.31), (0.75, 0.55, -0.5), 0.11),
                          ((0.18, 0.47, 0.32), (-0.2, 0.75, -0.6), 0.11), ((0.15, 0.43, 0.42), (0.6, 0.75, 0.2), 0.11),
                          ((0.13, 0.4, 0.45), (-0.3, 0.85, 0.4), 0.1), ((0.08, 0.32, 0.53), (0.2, 0.8, 0.6), 0.1),
                          ((0.16, 0.37, 0.4), (0.9, 0.1, -0.3), 0.1), ((0.05, 0.27, 0.5), (0.85, 0.2, -0.4), 0.09)],
          BLACK, "tail", 0.045, 0.028)

    k.build(voxel=0.0085, smooth=3, band=0.008, wband=0.07)

    # --- the eyes: burning orange like coals under the black brow ---------------------------------------------
    de = unit(0.55, -0.78, 0.22)
    E = on_ell(HC, HR, de) + (0, 0, 0.004)
    out_ = pl.clipped(eye_top)
    look = pl.eye_open(EMBER, CORE, eye_top)

    def eyes(state):
        pl.lay_eyes(k, state, E, de, (0.03, 0.023), look, out_, BLACK, LINE, eps=0.0035)
    k.eye_states(eyes)
    k.export(out_path)


if __name__ == "__main__":
    pricolici(*args())
