# Urshifu's Rapid Strike Style sculpted on the skeleton and clips of the game's own export of it (sculptkit.py). Its
# frame is urshifu.py's (the Single Strike Style), copied to the digit (that script's function reaches no colour or
# part): the same deep chest under huge shoulders, the same round thighs in a wide stance, and through sibling("kubfu")
# the same brows and eyes, muzzle, tufts and clawed feet.
#   blender --background --factory-startup --python sculpts/urshifurapidstrike.py -- <Urshifu-Rapid-Strike.glb> <out.glb>
#
# What the two pictures change from the Single Strike Style, largest first: (1) the chest: a great white collar of
# fur over the chest and the tops of the shoulders, its lower edge in points, a black band under it, no zigzag; a
# white ruff behind the neck; (2) the robe: grey pointed fur draping off the hips over the thighs, and long black tails
# of fur flowing from the back of the waist out and down to both sides, their tips turned up; no black apron (a dark
# grey one); (3) the head: a grey hood with its tufts swept back, two tall black horns rising over the brows (no black
# band between them), white cheeks, long white hair falling back off each cheek over the shoulder, its end ragged;
# no streamer; (4) a black ring of trim round each shoulder's cap, where the white collar meets the arm; (5) white
# knuckles with yellow claws in place of the yellow fists; dark feet with white toes and yellow claws, no white cuff.
# Reference ratios (3D picture, the horns left out): head 0.24 of the height (kept at the base's 0.3), the white
# collar 0.25 of the height deep and 0.75 of the shoulders wide, the robe's tails each reach 0.45 of the height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, ribbon, srgb, inside, unit, tri, args, sibling

kb = sibling("kubfu")
hit, sk = kb.hit, kb.sk

GREY, BLACK, WHITE, YELLOW = "#6E6F7A", "#262B2A", "#F2F2EF", "#EBD33A"
SHIN, HAIR, SKIRT, APRON, BEARD = "#30353A", "#7E7F8A", "#7C7D88", "#55565F", "#E6E6EA"


def rapid(src, out_path):
    k = Kit(src, coat="fur")
    H = np.array([0.0, -0.085, 0.8])          # the head's middle (its bone is at 0, -0.03, 0.7)
    HR = np.array([0.122, 0.115, 0.122])

    # --- the trunk: a deep chest under huge shoulders, a heavy belly (urshifu.py's) --------------------------------
    k.add("chest", ell((0, -0.015, 0.6), (0.2, 0.15, 0.13)), GREY, "body")
    k.add("belly", ell((0, 0.0, 0.46), (0.17, 0.14, 0.14)), GREY, "body")
    k.add("neck", ell((0, -0.04, 0.69), (0.11, 0.1, 0.07)), GREY, "body")

    # --- huge shoulders and arms carried forward and down; white knuckles with yellow claws ------------------------
    for s, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([s, 1, 1.0])
        k.add("shoulder" + bone[-1], ell(np.array((0.2, 0.0, 0.635)) * m, (0.11, 0.11, 0.1)), GREY, bone)
        k.add("arm" + bone[-1], tube([np.array(p) * m for p in [(0.2, 0.0, 0.62), (0.265, -0.07, 0.52),
                                                                 (0.2, -0.2, 0.465)]], [0.095, 0.08, 0.064]),
              GREY, bone)
        FC = np.array((0.165, -0.255, 0.45)) * m
        k.add("fist" + bone[-1], ell(FC, (0.064, 0.06, 0.062)), WHITE, bone)
        for i, dz in enumerate((0.03, 0.0, -0.03)):
            KC = FC + np.array([0.012 * s, -0.052, dz])
            k.add(f"knuckle{bone[-1]}{i}", ell(KC, (0.03, 0.02, 0.016)), WHITE, bone)
        # three yellow claws side by side across the fist's front, curling down
        for i, dx in enumerate((-0.028, 0.0, 0.028)):
            r0 = FC + np.array([dx, -0.062, -0.03])
            d = unit(0.0, -0.5, -0.87)
            k.add(f"fclaw{bone[-1]}{i}", tube([r0, r0 + d * 0.028, r0 + d * 0.05], [0.016, 0.012, 0.005]),
                  YELLOW, bone)

    # --- huge round thighs in a wide stance, dark shins and feet, white toes, yellow claws -------------------------
    for s, bone in ((1, "legR"), (-1, "legL")):
        m = np.array([s, 1, 1.0])
        k.add("thigh" + bone[-1], ell(np.array((0.16, 0.0, 0.31)) * m, (0.14, 0.15, 0.155)), GREY, bone)
        k.add("shin" + bone[-1], tube([np.array(p) * m for p in [(0.21, -0.02, 0.2), (0.245, -0.02, 0.1),
                                                                  (0.255, -0.02, 0.06)]], [0.085, 0.075, 0.07]),
              SHIN, bone)
        F = np.array((0.26, -0.05, 0.036)) * m
        FR = (0.075, 0.095, 0.038)
        kb.clawed_foot(k, bone, F, FR, s, SHIN, YELLOW, 0.06, 0.024, 0, tag="claw")
        for i, dx in enumerate((-0.7, 0.0, 0.7)):
            k.add(f"toe{bone[-1]}{i}", ell(F + np.array([dx * FR[0] * s, -FR[1] * 0.5, 0.012]), (0.022, 0.02, 0.02)),
                  WHITE, bone)
        K = np.array((0.215, -0.02, 0.2)) * m
        def knee(P, K=K):
            a = np.arctan2(P[:, 1] - K[1], P[:, 0] - K[0])
            top = 0.21 + 0.03 * (1 - np.abs(tri(a / 1.1)))
            return inside(P[:, 2] - top, 0.003) * inside(np.hypot(P[:, 0] - K[0], P[:, 1] - K[1]) - 0.11, 0.003)
        k.paint(knee, SHIN, on=["thigh" + bone[-1], "shin" + bone[-1]])
        # (2) grey pointed fur draping off the hips over the thighs, out and down
        for i, (o, d, L) in enumerate([((0.26, 0.02, 0.38), (1, 0.2, -0.45), 0.15),
                                      ((0.24, 0.09, 0.32), (0.8, 0.6, -0.7), 0.14),
                                      ((0.2, -0.08, 0.38), (0.6, -0.6, -0.6), 0.13),
                                      ((0.27, -0.03, 0.28), (0.9, -0.1, -0.85), 0.12)]):
            sk.spike(k, f"hipfur{bone[-1]}{i}", np.array(o) * m, np.array(d) * m, L, 0.055, 0.024, bone, SKIRT,
                     mid=0.3, belly=0.8)
        # (2) a long black tail of the robe from the back of the waist, out and down, its tip turned up
        path = [(0.1 * s, 0.09, 0.46), (0.23 * s, 0.13, 0.33), (0.32 * s, 0.13, 0.18), (0.41 * s, 0.08, 0.07),
                (0.47 * s, 0.03, 0.12)]
        k.add("robetail" + bone[-1], ribbon(path, [0.15, 0.17, 0.14, 0.08, 0.0], thick=0.03,
                                            face=(0.52 * s, -0.85, 0.17)), BLACK, "body", fuse=False)
        sk.spike(k, f"robejag{bone[-1]}", np.array((0.3 * s, 0.14, 0.25)), np.array((0.85 * s, 0.3, -0.2)), 0.11,
                 0.035, 0.016, "body", BLACK, mid=0.3, belly=0.8)

    # --- the apron of fur between the legs, dark grey, its hem in points -------------------------------------------
    hem = []
    xs = np.linspace(0.11, -0.11, 9)
    for i, x in enumerate(xs):
        hem.append((x, 0.11 + (0.0 if i % 2 == 0 else 0.06)))
    jags = [(0.15, 0.39), (0.115, 0.34), (0.155, 0.27), (0.11, 0.21), (0.135, 0.16)]
    outline = ([(-0.13, 0.47), (0.0, 0.44), (0.13, 0.47)] + jags + hem + [(-x, z) for x, z in jags[::-1]])
    k.add("apron", slab(outline, (0, -0.175, 0.0), (1, 0, 0), unit(0, 0.07, 1), 0.026), APRON, "body", fuse=False)
    k.add("aprontop", ell((0, -0.12, 0.43), (0.11, 0.05, 0.06)), APRON, "body")

    # --- (1) the white collar over the chest and shoulder tops, its lower edge in points, a black band under it ----
    def bottom(P):
        x = np.abs(P[:, 0])
        return 0.52 + 0.32 * x + 0.04 * (1 - np.abs(tri(x / 0.09)))
    front = lambda P: inside(P[:, 1] + 0.02, 0.004)
    k.paint(lambda P: inside(bottom(P) - 0.06 - P[:, 2], 0.003) * inside(np.abs(P[:, 0]) - 0.22, 0.003)
            * front(P), BLACK, on=["chest", "belly", "neck"])
    k.paint(lambda P: inside(bottom(P) - P[:, 2], 0.003) * inside(np.abs(P[:, 0]) - 0.24, 0.003) * front(P),
            WHITE, on=["chest", "neck", "shoulder"])
    # the ruff behind the neck and over the shoulders' tops
    k.paint(lambda P: inside(0.665 - P[:, 2], 0.004) * inside(P[:, 2] - 0.76, 0.004)
            * inside(np.abs(P[:, 0]) - 0.24, 0.004), WHITE, on=["chest", "neck", "shoulder"])

    # --- (3) the head: grey, its tufts swept back, white cheeks under the eyes -----------------------------
    HEAD = ell(H, HR)
    k.add("head", HEAD, GREY, "head")
    E = hit(HEAD, H + (0.05, -0.5, 0.012), (0, 1, 0))
    # white cheeks under the eyes, beside the muzzle
    k.paint(lambda P: inside(P[:, 1] - (H[1] - 0.06), 0.004) * inside(P[:, 2] - (E[2] - 0.025), 0.004)
            * inside(0.725 - P[:, 2], 0.004) * inside(0.055 - np.abs(P[:, 0]), 0.004), WHITE, on=["head"])
    kb.spikes(k, H, [((0.0, 0.03, 0.11), (0.0, 0.9, 0.6), 0.11, 0.045, 0.02),
                     ((-0.05, 0.05, 0.09), (-0.4, 0.9, 0.45), 0.09, 0.04, 0.019),
                     ((0.05, 0.05, 0.09), (0.4, 0.9, 0.45), 0.09, 0.04, 0.019)], HAIR, tag="crown")
    kb.spikes(k, H, [((0.09, 0.03, 0.07), (0.6, 0.8, 0.35), 0.08, 0.04, 0.018),
                     ((0.07, 0.1, 0.02), (0.4, 1, 0.1), 0.08, 0.04, 0.018),
                     ((0.06, 0.11, -0.05), (0.35, 1, -0.3), 0.075, 0.038, 0.018)], HAIR, tag="hood", mirror=True)
    # two tall black horns rising over the brows, a little out and back
    for s, nm in ((1, "R"), (-1, "L")):
        sk.spike(k, "horn" + nm, H + np.array((0.05 * s, -0.075, 0.075)), np.array((0.28 * s, 0.12, 1)), 0.13,
                 0.024, 0.016, "head", BLACK, mid=0.3, belly=0.8)

    kb.MUZZLE = YELLOW
    MZ = H + (0, -0.112, -0.045)
    kb.muzzle_face(k, MZ, (0.058, 0.05, 0.048), MZ + (0, -0.03, 0.022), (0.02, 0.013), MZ + (0, -0.03, -0.024),
                   (0.03, 0.016))

    # the long white hair falling off each cheek over the shoulder's top and down behind it, its end ragged
    for s, nm in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        pts = [np.array(p) * m for p in ((0.08, -0.1, 0.77), (0.15, -0.04, 0.765), (0.215, 0.05, 0.755),
                                         (0.245, 0.125, 0.67), (0.255, 0.165, 0.58))]
        k.add("beard" + nm, ribbon(pts, [0.05, 0.075, 0.07, 0.05, 0.0], thick=0.026, face=(0.6 * s, 0.3, 0.75)), BEARD,
              "head", fuse=False)
        for j, (o, d) in enumerate((((0.25, 0.14, 0.62), (0.8, 0.4, -0.5)), ((0.255, 0.165, 0.57), (0.3, 0.6, -0.85)))):
            sk.spike(k, f"beardtip{nm}{j}", np.array(o) * m, np.array(d) * m, 0.07, 0.024, 0.012, "head", BEARD, mid=0.3)

    # --- (4) the black ring of trim round each shoulder's cap ------------------------------------------------------
    def trim(P):
        r = np.hypot(P[:, 1] - 0.0, P[:, 2] - 0.63)
        return inside(np.abs(r - 0.085) - 0.017, 0.003) * inside(0.235 - np.abs(P[:, 0]), 0.003)
    k.paint(trim, BLACK, on=["shoulder", "arm"])


    # --- the eyes: small and fierce, black with a glint, under heavy black brows (urshifu.py's) --------------------
    de = unit(0.35, -0.93, 0.05)
    lay = kb.brow_eyes(k, HEAD, E, de, (0.025, 0.024), 0.3, 0.45, srgb(GREY), BLACK, 0.016,
                       look=kb.bear_eye(at=(0.3, 0.2), size=0.32), line_col=kb.INK)

    k.build(voxel=0.008, smooth=4, band=0.005, wband=0.06)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    rapid(*args())
