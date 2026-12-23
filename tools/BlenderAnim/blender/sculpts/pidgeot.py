# Pidgeot sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pidgeot.py -- <the export's Pidgeot.glb> <out.glb>
# Pidgeotto grown (pidgeotto.py's body, wing and tail a fifth larger, as the export's joints are): a fuller breast, the great
# crest, gold above and red beneath, that streams from the beak back past the shoulders in one long wave, broad wings thrown
# up with every feather apart, a black chevron behind a narrow stern eye, a heavier hooked beak and a broad red tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, inside, unit, on_ell, sibling, args

po = sibling("pidgeotto"); pg = po.pg
RED, REDDK, REDLT, GOLD, GOLDDK, GOLDLT = "#CC3A40", "#9E2834", "#DE5A4C", "#E3AE3C", "#BE8630", "#EFCB6A"
H, HR, DE = po.H, po.HR, unit(0.74, -0.66, 0.04)


class Wing(po.Wing):
    EX = unit(0.96, 0.28, 0)
    ARM = [(-0.05, -0.08), (0.045, -0.01), (0.1, 0.09), (0.125, 0.22), (0.15, 0.35), (0.2, 0.42)]


CHEVRON = [(13, -8), (24, -10), (47, 14), (37, 33), (22, 50), (30, 28), (32, 17), (18, 7), (8, 5)]
EYE = [(-1.0, 0.2), (-0.45, 0.42), (0.2, 0.66), (0.98, 0.86), (0.96, 0.2), (0.6, -0.6), (0.1, -0.88), (-0.5, -0.72), (-0.9, -0.3)]


def add_head(b, tree):
    p = on_ell(H, HR, DE)[0]; q = 0.0019
    pg.on_face(b, tree, p, unit(0.93, -0.36, 0.0), [(X * q, -Y * q) for X, Y in CHEVRON], "chevron", po.BLACK)
    pg.beak(b, H + (0, -0.09, -0.012), size=1.12, gape=0)
    gold, red = [(0, GOLDDK), (0.12, GOLD), (0.45, GOLDLT), (0.8, GOLD), (1, "#D98A3A")], [(0, REDDK), (0.15, RED), (0.5, REDLT), (0.8, RED), (1, REDDK)]
    for i, (P, w, st, th) in enumerate((
            # gold over the crown, two broad and one between
            ([(0.012, -0.108, 0.02), (0.032, -0.09, 0.066), (0.036, -0.01, 0.112), (0.044, 0.1, 0.098), (0.095, 0.22, 0.094), (0.175, 0.33, 0.112), (0.25, 0.42, 0.095)], [0.007, 0.026, 0.04, 0.042, 0.036, 0.024, 0.0006], gold, 0.036),
            ([(-0.012, -0.108, 0.02), (-0.032, -0.09, 0.066), (-0.036, -0.01, 0.112), (-0.03, 0.1, 0.096), (0.012, 0.22, 0.085), (0.075, 0.34, 0.098), (0.14, 0.45, 0.075)], [0.007, 0.026, 0.04, 0.042, 0.036, 0.024, 0.0006], gold, 0.036),
            ([(0.0, -0.106, 0.03), (0.0, -0.085, 0.08), (0.0, -0.01, 0.122), (0.008, 0.1, 0.108), (0.055, 0.23, 0.1), (0.125, 0.34, 0.118)], [0.006, 0.02, 0.03, 0.032, 0.026, 0.0006], gold, 0.034),
            # red beneath, from the beak over each eye and back, the +X one ending in a long thin point
            ([(0.02, -0.104, 0.006), (0.07, -0.078, 0.032), (0.099, -0.01, 0.06), (0.104, 0.09, 0.052), (0.148, 0.21, 0.04), (0.225, 0.31, 0.046), (0.3, 0.4, 0.03), (0.37, 0.46, -0.015)], [0.005, 0.018, 0.028, 0.032, 0.03, 0.022, 0.012, 0.0006], red, 0.034),
            ([(-0.02, -0.104, 0.006), (-0.07, -0.078, 0.032), (-0.099, -0.01, 0.06), (-0.094, 0.09, 0.05), (-0.055, 0.21, 0.03), (0.01, 0.33, 0.035), (0.07, 0.43, 0.01)], [0.005, 0.018, 0.028, 0.032, 0.03, 0.018, 0.0006], red, 0.034))):
        m = P[2][0] / 0.09
        pg.plume(b, f"crest{i}", [H + np.array(a) for a in P], w, st, "head", unit(m * 1.1 + 0.15, -0.22, 0.75), thick=th, n=30, dark=0.1)


def pidgeot(src, out):
    k = Kit(src, coat="fur"); b = po.Bird(k, 1.2)
    b.add("keel", ell((0, -0.082, 0.36), (0.134, 0.13, 0.155), rot=(-12, 0, 0)), po.CREAM, "body")
    po.add_body(b)
    tree = b.skin(0.0082, 4)
    pg.foot(b, (0.082, -0.05), (0.075, -0.022, 0.13), r=0.019, long=0.112, turn=9)
    po.cuffs(b, (0.075, -0.022, 0.118), 0.042)
    add_head(b, tree)
    po.dress(Wing(b, (0.105, -0.01, 0.415), 0.78), long=0.4, width=0.088, near=16.0, far=146.0, primaries=9, secondaries=7, high=0.2)
    st = [(0, REDDK), (0.35, RED), (1, REDLT)]
    po.fan(b, (0, 0.14, 0.265), (0.42, 0.8, -0.3), (0.62, -0.2, 0.7), [(-0.5, 0.27, 0.041, st), (0.5, 0.27, 0.041, st), (-0.17, 0.29, 0.042, st), (0.17, 0.29, 0.042, st)])
    b.build(voxel=0.0082, smooth=4, band=0.005, wband=0.04)
    pg.ease_wings(k, 0.45)
    pg.lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.036, 0.026), outline=EYE, pupil=(0.33, 0.56, (-0.12, -0.14)), brow=(0.02, 0.45))
    k.export(out)


if __name__ == "__main__":
    pidgeot(*args())
