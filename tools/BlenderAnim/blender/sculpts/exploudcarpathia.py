# Exploud-Carpathia (plan 46, No. 11295, Sound): Exploud's body (exploud.py, through sibling; its exploud() copied
# here and changed) with the Carpathian form's changes, and the line's wooden horns and fleece (whismurcarpathia.py,
# through sibling): bark-brown below and a sheepskin mantle of cream fleece over the head, shoulders and back; the
# gaping mouth framed in brown wood; every pipe turned into the mouth of a wooden bucium bound in bark (two great
# alphorns arching out of the crown, a cut log in the crown's middle, stubs at the sides of the head, two horns
# behind the shoulders, short ones on the thighs, the tail's end); a red and black embroidered belt round the waist
# under the mouth; dark wooden claws.
#   blender --background --factory-startup --python sculpts/exploudcarpathia.py -- <the export's Exploud-Carpathia.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, boxy, tri, eye_look, args, sibling

E = sibling("exploud_first")
WC = sibling("whismurcarpathia")

WOOL, WOOL_DEEP = WC.WOOL, WC.WOOL_DEEP
BROWN = "#946545"         # the bark-brown body
WOOD = "#A46C44"          # the horns' wood, as Loudred-Carpathia's
BARK = "#4A3828"          # their bands
LIP = "#76492E"           # the wooden frame round the mouth
TOOTH = "#EEE6CE"
CLAW = "#4E3E32"
IRIS = "#C8424E"
RED = "#B8262E"
BLACK = "#241A18"

# --- the frame: exploud.py's ------------------------------------------------------------------------------------------
B, BR, SK, SKR, SN, SNR, JW, JWR, MC, MR = E.B, E.BR, E.SK, E.SKR, E.SN, E.SNR, E.JW, E.JWR, E.MC, E.MR
BELT = (0.262, 0.322)     # the belt's bottom and top


def recolour(e):
    e.WHITE, e.MOUTH, e.THROAT, e.TONGUE = TOOTH, "#7A2A32", "#2E1A1E", "#DA7C86"


CWL, CWH, CIR, CK = srgb(WOOL), srgb("#FBF8F0"), srgb(IRIS), srgb(BLACK)


def eye(u, v):
    """White ringed in dark, a red iris low and toward the nose with a dark pupil."""
    c = np.tile(CWH, (len(u), 1))
    c[np.hypot((u + 0.1) / 0.5, (v + 0.25) / 0.62) < 1] = CIR
    c[np.hypot((u + 0.1) / 0.22, (v + 0.25) / 0.3) < 1] = CK
    c[np.hypot(u, v / 0.95) > 0.8] = CK
    return c


def lay_eyes(k, state):
    """Exploud's eyes where exploud.py lays them, white ringed, so they read on the pale wool."""
    n = unit(0.55, -0.78, 0.25)
    look = eye_look(state, eye, CWL, CK, line=0.2)
    if state in ("Open", "Fierce"):
        k.decal(E.EYE_AT, n, (0.046, 0.04), look, eps=0.004, rings=20, segs=56, mirror=True, outline=E.EYE_OUTLINE)
    else:
        k.decal(E.EYE_AT + (0, 0, -0.006), n, (0.046, 0.03), look, eps=0.004, rings=20, segs=56, mirror=True)


def belt(P):
    """The embroidered belt round the waist: red, black edges, a row of cream diamonds with a red heart."""
    z = P[:, 2]
    return inside(z - BELT[1], 0.002) * inside(BELT[0] - z, 0.002) * inside(np.hypot(P[:, 0], P[:, 1] + 0.03) - 0.3)


def belt_pattern(kind, size=1.0):
    """The belt's black edges ("edge"), or a row of diamonds round the waist `size` of their full size."""
    def m(P):
        z = P[:, 2]
        if kind == "edge":
            return belt(P) * np.maximum(inside(z - (BELT[0] + 0.008), 0.002), inside(BELT[1] - 0.008 - z, 0.002))
        s = np.arctan2(P[:, 0], -(P[:, 1] + 0.03)) * 0.24           # about the arc's length round the waist
        du = ((s / 0.07) % 1 - 0.5) * 0.07
        d = np.abs(du) / 0.032 + np.abs(z - sum(BELT) / 2) / 0.021
        return belt(P) * inside(d - size, 0.03)
    return m


def claws(k, name, at, d, bone, n=3, spread=0.045, size=0.03, length=0.07):
    """Dark wooden claws: n flat-faced points in a row, each pointing along d."""
    d = unit(*d)
    side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
    up = np.cross(side, d)
    for i in range(n):
        o = np.array(at, float) + side * spread * (i - (n - 1) / 2)
        pts = [o + side * size * 0.6, o - side * size * 0.6, o + up * size * 0.5, o - up * size * 0.5,
               o + d * length - up * size * 0.2]
        k.add(f"{name}{i}", hull(pts), CLAW, bone, fuse=False, mirror=True, surface="shell")


def exploudcarpathia(src, out):
    recolour(E)
    k = Kit(src, coat="fur")
    # Exploud's one mass: the trunk, the skull and snout, the jaw and chest, the head low and forward
    k.add("body", ell(B, BR, deform=E.L.pear), WOOL, "body")
    k.add("hump", ell((0, 0.06, 0.6), (0.19, 0.17, 0.13)), WOOL, "body")
    k.add("skull", ell(SK, SKR, deform=boxy(2.3)), WOOL, "head")
    k.add("snout", ell(SN, SNR, deform=boxy(2.4)), WOOL, "head")
    k.add("jaw", ell(JW, JWR, deform=boxy(2.3)), WOOL, "body")
    k.add("brow", ell((0.09, -0.205, 0.735), (0.05, 0.03, 0.022), rot=(0, -18, 0)), WOOL, "head", mirror=True)
    k.add("nostril", ell((0.035, -0.295, 0.67), (0.014, 0.012, 0.011)), WOOL, "head", mirror=True)
    # the sheepskin mantle: a fleece over the hump, the shoulders and the back of the head
    WC.fleece(k, "mantle", (0, 0.04, 0.56), (0.25, 0.23, 0.2), 64, 0.065, (WOOL, WOOL, WOOL_DEEP),
              lambda q: "head" if q[2] > 0.66 and q[1] < 0.0 else "body",
              skip=lambda p: (p[1] < -0.08 and abs(p[0]) < 0.19) or p[2] < 0.43)
    k.add("shoulder", ell((0.2, -0.01, 0.56), (0.1, 0.1, 0.085)), WOOL, "arm{s}", mirror=True)
    # below the belt the body is bark-brown; the belt itself; the wooden frame round the mouth
    k.paint(lambda P: inside(P[:, 2] - BELT[0], 0.002), BROWN, on=["body", "jaw"])
    k.paint(belt, RED, on=["body", "jaw"])
    k.paint(belt_pattern("edge"), BLACK, on=["body", "jaw"])
    k.paint(belt_pattern("diamond", 1.0), BLACK, on=["body", "jaw"])
    k.paint(belt_pattern("diamond", 0.72), WOOL, on=["body", "jaw"])
    k.paint(belt_pattern("diamond", 0.34), RED, on=["body", "jaw"])

    def frame(P):
        q = (P - MC) / (MR * np.array([1.42, 1.0, 1.32]))
        return inside(np.maximum(np.abs(q[:, 0]), np.abs(q[:, 2])) - 1, 0.004) * inside(P[:, 1] + 0.1, 0.004)
    k.paint(frame, LIP)
    E.add_mouth(k)
    k.add("fang", ell((0.085, -0.262, MC[2] + MR[2] - 0.014), (0.019, 0.013, 0.028), deform=boxy(2.6)), TOOTH,
          "head", fuse=False, mirror=True, surface="shell")
    # the horns, every one a bucium's wooden mouth bound in bark
    WC.horn(k, "alphorn", [(0.1, -0.06, 0.74), (0.14, -0.05, 0.85), (0.22, -0.04, 0.93), (0.31, -0.05, 0.925),
                           (0.375, -0.07, 0.85), (0.41, -0.09, 0.76), (0.425, -0.115, 0.7)],
            [0.058, 0.057, 0.055, 0.053, 0.052, 0.05, 0.05], "head", wood=WOOD, bands=(0.3, 0.72), band=BARK,
            band_len=0.75, bell=1.25, bore=0.8)
    WC.horn(k, "log", [(0.0, -0.05, 0.74), (0.0, -0.025, 0.84), (0.0, -0.005, 0.9)], [0.06, 0.06, 0.058], "head",
            wood=WOOD, bands=(0.45,), band=BARK, bell=1.06, bell_len=0.9, bore=0.5, mirror=False)
    WC.horn(k, "cheek", [(0.12, -0.09, 0.66), (0.18, -0.085, 0.7), (0.215, -0.08, 0.735)], [0.042, 0.041, 0.04],
            "head", wood=WOOD, band=BARK, bell=1.15, bell_len=1.0, bore=0.6)
    WC.horn(k, "back", [(0.11, 0.12, 0.6), (0.2, 0.16, 0.67), (0.29, 0.19, 0.72)], [0.072, 0.07, 0.068], "body",
            wood=WOOD, bands=(0.55,), band=BARK, bell=1.18, bell_len=1.1, bore=0.7)
    WC.horn(k, "thighhorn", [(0.22, -0.02, 0.21), (0.27, -0.05, 0.21), (0.3, -0.065, 0.212)], [0.036, 0.035, 0.034],
            "leg{s}", wood=WOOD, band=BARK, bell=1.2, bell_len=1.0, bore=0.7)
    # the thick tail rising behind toward +X, ending in a wooden bell
    TP = [(0.0, 0.2, 0.3), (0.02, 0.32, 0.32), (0.04, 0.41, 0.42), (0.055, 0.45, 0.54)]
    td = unit(*(np.array(TP[-1]) - np.array(TP[-2])))
    k.add("tail", tube(TP[:-1] + [np.array(TP[-1]) - td * 0.065], [0.1, 0.09, 0.08, 0.075]), BROWN, "tail")
    WC.horn(k, "tailend", [np.array(TP[-1]) - td * 0.07, np.array(TP[-1]) + td * 0.02], [0.08, 0.08], "tail",
            wood=WOOD, bands=(0.3,), band=BARK, bell=1.12, bell_len=1.0, bore=0.6, mirror=False)
    # arms: bark-brown under the mantle's shoulder, round fists, three dark claws each
    k.add("arm", tube([(0.17, -0.02, 0.55), (0.25, -0.08, 0.47), (0.28, -0.17, 0.36)], [0.085, 0.075, 0.068]), BROWN,
          "arm{s}", mirror=True)
    k.add("fist", ell((0.285, -0.2, 0.315), (0.075, 0.07, 0.07), deform=boxy(2.4)), BROWN, "arm{s}", mirror=True)
    claws(k, "handclaw", (0.29, -0.245, 0.275), (0.05, -0.55, -0.85), "arm{s}", spread=0.042, size=0.03, length=0.07)
    # legs: fat thighs fused into the body, short shins, big feet with three dark claws
    k.add("thigh", ell((0.15, 0.04, 0.2), (0.12, 0.13, 0.13)), BROWN, "leg{s}", mirror=True)
    k.add("foot", ell((0.17, -0.06, 0.04), (0.095, 0.13, 0.045), rot=(0, 0, -12)), BROWN, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.05, 0.0, 0.05)):
        cx, y = 0.18 + dx, -0.18 + abs(dx) * 0.4
        k.add(f"claw{i}", ell((cx, y, 0.022), (0.02, 0.028, 0.023), deform=boxy(2.6)), CLAW, "leg{s}", fuse=False,
              mirror=True, surface="shell")
    ob = k.build(voxel=0.0086, band=0.005)
    WC.board(ob, "Exploud-Carpathia")
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(out)


if __name__ == "__main__":
    exploudcarpathia(*args())
