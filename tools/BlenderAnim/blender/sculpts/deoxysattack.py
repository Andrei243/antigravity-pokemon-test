# Deoxys-Attack sculpted on the skeleton and clips of the game's own export of it (sculptkit.py), and with it the
# frame of Deoxys's other two formes (deoxysdefense.py and deoxysspeed.py call forme() through sibling). Kin of
# deoxys.py, the Normal Forme: its orange, teal and grey, its helmet of a head with the teal stripe down the face, its
# narrow slanted eyes (copied to the digit), the purple crystal in its dark ring.
#   blender --background --factory-startup --python sculpts/deoxysattack.py -- <the export's .glb> <out.glb>
#
# The formes, from the references (each another body on the same joints):
# - Attack: the head drawn up into a tall spike, a long horn sweeping up and out from each side with a teal slot
#   along it; a dark grey trunk edged in orange from the shoulders down the sides, a seam down its middle, the crystal
#   high on the chest; orange hips; thin pointed orange legs with a teal slot and a teal fin standing out from each
#   shin; from each shoulder an orange and a teal tentacle hanging side by side (not twisted), their tips flicked out.
# - Defense: a big round domed head with a broad teal visor, no flanges; a stout orange chest with the crystal under
#   the chin, a narrow waist, round hips; thick bowed legs with a teal disc on each knee and broad feet; the arms two
#   broad flat bands arching from the shoulders and hanging to the ground, orange with a teal inner edge.
# - Speed: the head swept back into a long crest striped teal, a small point at each side of the head; a slim slate
#   trunk with orange shoulder caps and great round orange hip pads rimmed in teal; long pointed slate legs with
#   teal slots and small teal fins; one long thin tentacle an arm, trailing back and down, orange on +X, teal on -X.
# Bones: root 0; body (0, 0, 0.5); head (0, -0.01, 0.66); armR (0.09, 0, 0.62), Defense's (0.12, 0, 0.62);
# legR (0.06, 0, 0.42).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, inside, unit, eye_look, polygon, args, outward, hull, slab, ring_band,
                       lathe, on_ell, ribbon, torus)

ORANGE, TEAL, GREY, DARK = "#E5774F", "#45B8D4", "#7A7884", "#4A4552"
CORE_ATTACK, CORE_SPEED = "#5E5B66", "#464A57"
CRYSTAL, CRYSTAL_GLOW = "#A979DA", "#B88CF2"
INKH = "#141018"

HC, HR = np.array([0.0, -0.012, 0.732]), np.array([0.054, 0.05, 0.078])          # deoxys.py's, to the digit
DHC, DHR = np.array([0.0, -0.012, 0.708]), np.array([0.082, 0.072, 0.084])       # Defense's round head


def helmet(V):
    """deoxys.py's head: drawn up into a point at the top, a little narrower at the chin."""
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    s = 1 - 0.72 * t ** 1.5
    b = 1 - 0.2 * np.clip(-V[:, 2], 0, 1) ** 2
    V[:, 0] *= s * b; V[:, 1] *= s * b
    V[:, 1] += 0.12 * t ** 2
    return V


def dome(V):
    """Defense's head: a dome a little narrower at the top and at the chin."""
    V = V.copy()
    t = np.clip(V[:, 2], 0, 1)
    b = 1 - 0.15 * np.clip(-V[:, 2], 0, 1) ** 2
    s = (1 - 0.16 * t ** 2) * b
    V[:, 0] *= s; V[:, 1] *= s
    return V


def wider_top(V):
    V = V.copy()
    V[:, 0] *= 1 + 0.18 * V[:, 2]
    return V


def crystal(k, CC):
    """deoxys.py's crystal: a glowing gem set in a dark ring."""
    k.add("ring", lathe(CC + np.array([0, 0.008, 0]), (0, -1, 0),
                        [(0.021, 0.0), (0.032, 0.0), (0.033, 0.009), (0.022, 0.011), (0.021, 0.0)], seg=48),
          DARK, "body", fuse=False)
    gem = [CC + np.array(p) for p in ((0, -0.02, 0), (0.019, -0.006, 0), (-0.019, -0.006, 0), (0, -0.006, 0.019),
                                       (0, -0.006, -0.019), (0.013, -0.006, 0.013), (-0.013, -0.006, 0.013),
                                       (0.013, -0.006, -0.013), (-0.013, -0.006, -0.013), (0, 0.008, 0))]
    k.add("crystal", hull(gem), CRYSTAL, "body", fuse=False, glow=CRYSTAL_GLOW)


def leg_slots(k, P, n, half, up=(0.14, 0, 1)):
    """deoxys.py's slots: long teal diamonds down each leg's front."""
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        k.decal(np.array(P) * m, unit(*(np.array(n) * m)), half, TEAL, eps=0.004, up=unit(up[0] * s, up[1], up[2]),
                outline=polygon([(0, 1), (0.9, 0.2), (0.8, -0.3), (0, -1), (-0.8, -0.3), (-0.9, 0.2)]),
                rings=10, segs=56)


def fin(k, name, root, tip, w, colour=TEAL):
    """A flat-faced fin standing out of a shin: a hull from a root of three points to its tip."""
    root, tip = np.array(root, float), np.array(tip, float)
    d = unit(*(tip - root))
    a = unit(*np.cross(d, (0, 1.0, 0)))
    b = unit(*np.cross(d, a))
    pts = [root + a * w, root - a * w * 0.8, root + b * w * 0.45, root - b * w * 0.45, tip]
    k.add(name, hull(pts), colour, "leg{s}", fuse=False, mirror=True)


# --- the eyes: deoxys.py's narrow white almonds, slanted up and out, a black pupil toward the stripe -------------
def top(u):
    return 0.25 + 0.45 * u


ALMOND = [(u, top(u)) for u in np.linspace(1, -1, 9)] + \
         [(u, top(u) - 0.95 * (1 - u * u) ** 0.6 - 0.15) for u in np.linspace(-0.9, 0.9, 13)]


def eye(u, v):
    WHITE, INK = srgb("#F4F2EC"), srgb(INKH)
    c = np.tile(WHITE, (len(u), 1))
    c[((u + 0.25) / 0.36) ** 2 + ((v + 0.08) / 0.5) ** 2 < 1] = INK
    c[v > top(u) - 0.2] = INK
    return c


def lay_eyes(k, state, E, EN, half=(0.019, 0.016), lid=ORANGE):
    LID, INK = srgb(lid), srgb(INKH)
    for side in (1, -1):
        m = np.array([side, 1, 1.0])
        flip = (lambda f: f) if side == 1 else (lambda f: (lambda u, v: f(-u, v)))
        outline = polygon([(side * u, v) for u, v in (ALMOND if side == 1 else ALMOND[::-1])])
        k.decal(E * m, EN * m, half, flip(eye_look(state, eye, LID, INK, line=0.2)), eps=0.004,
                outline=outline, rings=20, segs=56)


def tentacle(k, name, pts, radii, colour, bone_side):
    for side, bone in ((1, "armR"), (-1, "armL")):
        if bone_side and side != bone_side:
            continue
        P = np.array(pts) * np.array([side, 1, 1.0])
        k.add(f"{name}{bone[-1]}", outward(tube(P, radii, seg=14, per=6)), colour, bone, fuse=False)


# --- Attack ---------------------------------------------------------------------------------------------------
def attack(k):
    k.add("head", ell(HC, HR, deform=helmet, sub=5), ORANGE, "head")
    k.add("neck", tube([(0, 0.0, 0.64), (0, -0.006, 0.69)], [0.026, 0.024]), CORE_ATTACK, "head")
    # the tall spike the head is drawn up into
    k.add("spike", tube([(0, 0.0, 0.77), (0, 0.008, 0.83), (0, 0.022, 0.93)], [0.03, 0.017, 0.004]), ORANGE, "head")
    # a long horn sweeping up and out from each side, a teal slot along its front
    H = [(0.036, -0.022, 0.728), (0.04, 0.02, 0.732), (0.036, 0.0, 0.776), (0.034, 0.0, 0.702),
         (0.17, 0.03, 0.835), (0.162, 0.034, 0.842)]
    k.add("horn", hull(H), ORANGE, "head", fuse=False, mirror=True)
    # the slot lies on the horn's front-top face, between its front and top root corners and its tip
    fr, tp, tip = np.array(H[0]), np.array(H[2]), (np.array(H[4]) + np.array(H[5])) / 2
    n = unit(*np.cross(tp - fr, tip - fr))
    if n @ (fr - np.mean(np.array(H), axis=0)) < 0:
        n = -n
    root = (fr + tp) / 2
    along = tip - root
    La = np.linalg.norm(along)
    k.add("hornslot", slab([(0.18 * La, -0.0065), (0.8 * La, -0.003), (0.8 * La, 0.003), (0.18 * La, 0.0065)],
                           root + n * 0.0035, along, tp - fr, 0.005), TEAL, "head", fuse=False, mirror=True)

    # the trunk: dark grey, edged in orange from the shoulders down its sides, an hourglass waist
    k.add("chest", ell((0, 0.0, 0.598), (0.066, 0.052, 0.07), deform=wider_top), CORE_ATTACK, "body")
    k.add("shoulder", ell((0.075, 0.0, 0.634), (0.032, 0.033, 0.03)), ORANGE, "arm{s}", mirror=True)
    k.add("edge", tube([(0.078, 0.0, 0.632), (0.066, -0.004, 0.585), (0.042, -0.002, 0.53), (0.032, 0.0, 0.49)],
                       [0.024, 0.02, 0.014, 0.01]), ORANGE, "body", mirror=True)
    k.add("waist", tube([(0, 0.004, 0.44), (0, 0.004, 0.5), (0, 0.002, 0.555)], [0.034, 0.026, 0.04]), CORE_ATTACK,
          "body")
    k.add("hips", ell((0, 0.002, 0.425), (0.066, 0.052, 0.046)), ORANGE, "body")
    # the grey running down the front of the hips to a point
    k.paint(lambda Q: inside(Q[:, 2] - 0.452, 0.0015) * inside(np.abs(Q[:, 0]) - 0.07, 0.002), ORANGE)
    k.decal((0, -0.05, 0.432), unit(0, -1, -0.15), (0.032, 0.03), CORE_ATTACK, eps=0.004,
            outline=polygon([(-1, 0.85), (1, 0.85), (0.12, -0.9), (-0.12, -0.9)]), rings=10, segs=48)
    # the seam down the middle of the trunk, under the crystal
    k.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.0035, 0.0012) * inside(Q[:, 2] - 0.565, 0.002)
            * inside(0.43 - Q[:, 2], 0.002) * inside(Q[:, 1] + 0.012, 0.002), DARK)
    crystal(k, np.array([0.0, -0.054, 0.605]))

    # the legs: thin pointed blades, their tops rising in points beside the hips
    LEG = [(0.09, 0.004, 0.53), (0.082, 0.0, 0.45), (0.092, -0.006, 0.35), (0.112, -0.008, 0.18),
           (0.132, -0.006, 0.012)]
    k.add("leg", tube(LEG, [0.008, 0.038, 0.036, 0.024, 0.006]), ORANGE, "leg{s}", mirror=True)
    fin(k, "shinfin", (0.114, -0.012, 0.275), (0.19, -0.03, 0.215), 0.042)
    leg_slots(k, (0.106, -0.036, 0.3), (0.2, -1, 0.05), (0.009, 0.075))

    # the arms: an orange and a teal tentacle a side, hanging side by side, their tips flicked out
    tentacle(k, "armorange", [(0.08, 0.0, 0.645), (0.15, -0.005, 0.615), (0.2, -0.025, 0.5), (0.214, -0.035, 0.34),
                              (0.21, -0.03, 0.2), (0.235, -0.02, 0.11), (0.275, -0.01, 0.075)],
             [0.022, 0.021, 0.02, 0.019, 0.017, 0.011, 0.004], ORANGE, 0)
    tentacle(k, "armteal", [(0.085, -0.012, 0.625), (0.135, -0.03, 0.59), (0.168, -0.045, 0.48),
                            (0.176, -0.05, 0.33), (0.17, -0.045, 0.2), (0.19, -0.04, 0.12), (0.23, -0.035, 0.09)],
             [0.019, 0.018, 0.018, 0.017, 0.015, 0.01, 0.004], TEAL, 0)

    # the face's stripe: teal from the spike down the middle of the face to the chin
    k.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.0125, 0.0015) * inside(Q[:, 1] - (HC[1] + 0.012), 0.002)
            * inside(0.665 - Q[:, 2], 0.002) * inside(Q[:, 2] - 0.86, 0.002), TEAL)
    k.build(voxel=0.0055, smooth=4, band=0.005)
    E, EN = on_ell(HC, HR, (0.5, -0.84, 0.06))
    k.eye_states(lambda s: lay_eyes(k, s, E, EN))


# --- Defense --------------------------------------------------------------------------------------------------
def defense(k):
    k.add("head", ell(DHC, DHR, deform=dome, sub=5), ORANGE, "head")
    k.add("neck", tube([(0, 0.0, 0.62), (0, -0.006, 0.65)], [0.04, 0.04]), ORANGE, "head")
    # the trunk: a stout chest, a narrow waist, round hips, all orange
    k.add("chest", ell((0, 0.0, 0.585), (0.098, 0.072, 0.076), deform=wider_top), ORANGE, "body")
    k.add("shoulder", ell((0.11, 0.0, 0.632), (0.046, 0.044, 0.04)), ORANGE, "arm{s}", mirror=True)
    k.add("waist", tube([(0, 0.006, 0.45), (0, 0.006, 0.5), (0, 0.004, 0.535)], [0.044, 0.04, 0.05]), ORANGE, "body")
    k.add("hips", ell((0, 0.004, 0.425), (0.078, 0.06, 0.05)), ORANGE, "body")
    k.paint(lambda Q: inside(np.abs(Q[:, 2] - 0.49) - 0.006, 0.002) * inside(np.hypot(Q[:, 0], Q[:, 1]) - 0.05,
                                                                             0.003), "#C25E3E")
    CC = np.array([0.0, -0.071, 0.596])
    crystal(k, CC)

    # thick bowed legs, broad feet, a teal disc on each knee
    LEG = [(0.06, 0.0, 0.44), (0.1, -0.018, 0.31), (0.124, -0.028, 0.2), (0.116, -0.02, 0.08), (0.112, -0.014, 0.05)]
    k.add("leg", tube(LEG, [0.052, 0.054, 0.052, 0.05, 0.047]), ORANGE, "leg{s}", mirror=True)
    k.add("foot", ell((0.114, -0.03, 0.026), (0.052, 0.066, 0.026)), ORANGE, "leg{s}", mirror=True)
    for s in (1, -1):
        n = unit(0.55 * s, -0.83, 0.05)
        p = np.array([0.124 * s, -0.028, 0.2]) + n * 0.05
        k.decal(p, n, (0.021, 0.025), TEAL, eps=0.004, rings=12, segs=48)

    # the arms: broad rounded bands arching from the shoulders and hanging to the ground, a teal inner edge
    BAND = [(0.092, 0.0, 0.628), (0.155, 0.0, 0.69), (0.205, -0.004, 0.664), (0.226, -0.008, 0.5),
            (0.236, -0.008, 0.26), (0.242, -0.006, 0.034)]
    for side, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([side, 1, 1.0])
        P = np.array(BAND) * m
        k.add(f"band{bone[-1]}", outward(tube(P, [0.03, 0.031, 0.031, 0.032, 0.032, 0.032], seg=20, per=6)),
              ORANGE, bone, fuse=False)
        Q = P[2:] + np.array([-0.022 * side, 0.004, 0.0])
        Q = np.vstack([P[1] + np.array([0.0, 0.004, -0.02]), Q])
        k.add(f"bandteal{bone[-1]}", outward(tube(Q, [0.012, 0.02, 0.022, 0.022, 0.022], seg=16, per=6)),
              TEAL, bone, fuse=False)

    # a broad teal visor: a drop from the crown down the face, widest at the eyes (a patch, for its crisp edge)
    VP, VN = on_ell(DHC, DHR, (0, -1, 0.12))
    k.decal(VP, VN, (0.03, 0.072), TEAL, eps=0.003, up=(0, 0, 1),
            outline=polygon([(0, 1), (0.45, 0.62), (0.85, 0.15), (1, -0.15), (0.8, -0.55), (0.35, -0.9), (0, -1),
                             (-0.35, -0.9), (-0.8, -0.55), (-1, -0.15), (-0.85, 0.15), (-0.45, 0.62)]),
            rings=16, segs=64)
    k.build(voxel=0.0058, smooth=4, band=0.005)
    E, EN = on_ell(DHC, DHR, (0.5, -0.85, 0.08))
    k.eye_states(lambda s: lay_eyes(k, s, E, EN, half=(0.022, 0.019)))


# --- Speed ----------------------------------------------------------------------------------------------------
def speed(k):
    k.add("head", ell(HC, HR, deform=helmet, sub=5), ORANGE, "head")
    k.add("neck", tube([(0, 0.0, 0.64), (0, -0.006, 0.69)], [0.026, 0.024]), CORE_SPEED, "head")
    # the long crest swept back and up, a little toward +X, striped teal along its sides
    A, B = np.array([0.0, 0.012, 0.77]), np.array([0.07, 0.26, 0.905])
    k.add("crest", tube([A, (0.025, 0.1, 0.83), B], [0.042, 0.027, 0.005]), ORANGE, "head")
    u = (B - A) / np.linalg.norm(B - A)
    L = np.linalg.norm(B - A)
    side_ax = unit(*np.cross(u, (0, 0, 1.0)))

    def stripes(Q):
        w = Q - A
        t = (w @ u) / L
        r = 0.042 + (0.005 - 0.042) * np.clip(t, 0, 1)
        lat = np.abs(w @ side_ax)
        return inside(0.3 - t, 0.01) * inside(t - 0.88, 0.01) * inside(0.45 * r - lat, 0.002)
    k.paint(stripes, TEAL, on=["crest"])
    # a small point at each side of the head
    k.add("ear", hull([(0.04, -0.012, 0.745), (0.042, 0.012, 0.75), (0.038, 0.0, 0.775), (0.074, 0.006, 0.81)]),
          ORANGE, "head", fuse=False, mirror=True)

    # the trunk: slim, slate, orange caps on the shoulders, great round orange pads on the hips rimmed in teal
    k.add("chest", ell((0, 0.0, 0.598), (0.062, 0.05, 0.068), deform=wider_top), CORE_SPEED, "body")
    k.add("shoulder", ell((0.074, 0.0, 0.634), (0.033, 0.034, 0.03)), ORANGE, "arm{s}", mirror=True)
    k.add("waist", tube([(0, 0.004, 0.44), (0, 0.004, 0.5), (0, 0.002, 0.555)], [0.034, 0.026, 0.038]), CORE_SPEED,
          "body")
    k.add("pelvis", ell((0, 0.004, 0.428), (0.05, 0.046, 0.042)), CORE_SPEED, "body")
    k.add("pad", ell((0.072, 0.0, 0.43), (0.05, 0.056, 0.056)), ORANGE, "leg{s}", mirror=True)
    for s, bone in ((1, "legR"), (-1, "legL")):
        k.add(f"padrim{bone[-1]}", torus((0.074 * s, 0.0, 0.388), unit(0.25 * s, 0, 1), 0.038, 0.0075), TEAL, bone,
              fuse=False)
    k.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.0035, 0.0012) * inside(Q[:, 2] - 0.565, 0.002)
            * inside(0.43 - Q[:, 2], 0.002) * inside(Q[:, 1] + 0.012, 0.002), "#2E313B")
    crystal(k, np.array([0.0, -0.052, 0.605]))

    # the legs: long pointed slate blades, teal slots, small teal fins
    LEG = [(0.074, 0.004, 0.45), (0.084, 0.0, 0.36), (0.104, -0.006, 0.18), (0.126, -0.006, 0.012)]
    k.add("leg", tube(LEG, [0.036, 0.034, 0.024, 0.006]), CORE_SPEED, "leg{s}", mirror=True)
    fin(k, "shinfin", (0.106, -0.01, 0.25), (0.16, -0.022, 0.205), 0.026)
    leg_slots(k, (0.1, -0.034, 0.27), (0.2, -1, 0.05), (0.008, 0.07))

    # the arms: one long thin tentacle each, trailing back and down; orange on +X, teal on -X
    T = [(0.08, 0.0, 0.645), (0.145, 0.015, 0.615), (0.195, 0.06, 0.48), (0.215, 0.1, 0.3), (0.205, 0.12, 0.15),
         (0.185, 0.115, 0.08)]
    rad = [0.022, 0.02, 0.019, 0.017, 0.015, 0.008]
    tentacle(k, "armorange", T, rad, ORANGE, 1)
    tentacle(k, "armteal", T, rad, TEAL, -1)

    k.paint(lambda Q: inside(np.abs(Q[:, 0]) - 0.0125, 0.0015) * inside(Q[:, 1] - (HC[1] + 0.012), 0.002)
            * inside(0.665 - Q[:, 2], 0.002) * inside(Q[:, 2] - 0.8, 0.002), TEAL)
    k.build(voxel=0.0055, smooth=4, band=0.005)
    E, EN = on_ell(HC, HR, (0.5, -0.84, 0.06))
    k.eye_states(lambda s: lay_eyes(k, s, E, EN))


def forme(src, out, which):
    k = Kit(src, coat="shell")
    {"attack": attack, "defense": defense, "speed": speed}[which](k)
    k.export(out)


if __name__ == "__main__":
    forme(*args(), "attack")
