# Loudred-Carpathia (plan 46, No. 11294, Sound): Loudred's body (loudred.py, through sibling; its loudred() copied
# here and changed) with the Carpathian form's changes, and Whismur-Carpathia's wooden horns and fleece
# (whismurcarpathia.py, through sibling), so the line reads as one family: wool-cream fleece over the stout body, the
# great mouth framed by a lip of brown wood, its ears grown into two long alphorns bound with dark bark bands, rising
# out of the crown, arching over and hanging out and down to open mouths; dark wooden claws on the fists and feet; an
# embroidered panel in red and black under the mouth.
#   blender --background --factory-startup --python sculpts/loudredcarpathia.py -- <the export's Loudred-Carpathia.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, outward, srgb, inside, unit, boxy, polygon, eye_look, args, sibling

L = sibling("loudred")
WC = sibling("whismurcarpathia")

WOOL, WOOL_DEEP = WC.WOOL, WC.WOOL_DEEP
WOOD = "#A46C44"          # the alphorns' wood
BARK = "#4A3828"          # their bands of bark
LIP = "#9C6A46"           # the lip of wood round the mouth
TOOTH = "#EEE6CE"
CLAW = "#5E4838"
IRIS = "#6A3C26"
RED = "#B8262E"
BLACK = "#241A18"

# --- the frame: loudred.py's (the body B, the front's mass H, the mouth at MZ, MW by MH) --------------------------------
B, BR, H, HR, MZ, MW, MH = L.B, L.BR, L.H, L.HR, L.MZ, L.MW, L.MH
HORN = [(0.07, 0.0, 0.46), (0.1, 0.01, 0.57), (0.16, 0.02, 0.645), (0.235, 0.012, 0.645), (0.29, -0.005, 0.59),
        (0.32, -0.025, 0.51), (0.335, -0.05, 0.465)]
HORN_R = [0.05, 0.049, 0.047, 0.045, 0.044, 0.043, 0.043]


def recolour(l):
    """loudred.py's colours its mouth and eyes are made of, set to the form's."""
    l.CREAM, l.WHITE = LIP, TOOTH          # the lip's ring and the teeth (add_mouth reads them as it runs)
    l.CB, l.CW, l.CI = srgb(WOOL), srgb("#F8F4EA"), srgb(IRIS)


def emblem(u, v):
    """The embroidered panel: cream, a red frame edged black, a red diamond star in its middle on a black cross."""
    c = np.tile(srgb(WOOL), (len(u), 1))
    au, av = np.abs(u), np.abs(v)
    edge = np.maximum(au, av)
    c[(edge > 0.7) & (edge < 0.98)] = srgb(RED)
    c[(edge > 0.6) & (edge <= 0.7)] = srgb(BLACK)
    c[(au + av) < 0.5] = srgb(RED)
    c[((au < 0.07) | (av < 0.07)) & ((au + av) < 0.36)] = srgb(BLACK)
    return c


CWL, CWH, CIR, CK = srgb(WOOL), srgb("#FBF8F0"), srgb(IRIS), srgb(BLACK)
# Loudred's eye outline, its top cut by a brow sloping down to the nose (+u is outward)
EYE_OUTLINE = polygon([(1.0, 0.35), (0.6, 0.45), (-0.2, 0.15), (-0.95, -0.15), (-0.8, -0.7), (0.1, -0.95),
                       (0.85, -0.6)])


def eye(u, v):
    """White ringed in dark, a brown iris low and toward the nose with a dark pupil."""
    r = np.hypot(u / 1.0, v / 0.95)
    c = np.tile(CWH, (len(u), 1))
    c[np.hypot((u + 0.12) / 0.46, (v + 0.15) / 0.6) < 1] = CIR
    c[np.hypot((u + 0.12) / 0.22, (v + 0.15) / 0.3) < 1] = CK
    c[r > 0.8] = CK
    return c


def lay_eyes(k, state):
    """Loudred's eyes where loudred.py lays them, a little larger and ringed, so they read on the pale wool."""
    p = L.on_front(L.EYE_X, L.EYE_Z, 0.0)
    n = L.W.normal_at(p, c=H, r=HR) + np.array([0, 0, 0.15]); n /= np.linalg.norm(n)
    look = eye_look(state, eye, CWL, CK, line=0.2)
    k.decal(p, n, (0.036, 0.031), look, eps=0.004, rings=20, segs=56, mirror=True,
            outline=EYE_OUTLINE if state in ("Open", "Fierce") else None)


def claws(k, name, at, d, bone, n=3, spread=0.04, size=0.022, length=0.05):
    """Dark wooden claws: n flat-faced points along a row across `spread`, each pointing along d."""
    d = unit(*d)
    side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side)
    up = np.cross(side, d)
    for i in range(n):
        o = np.array(at, float) + side * spread * (i - (n - 1) / 2)
        pts = [o + side * size * 0.6, o - side * size * 0.6, o + up * size * 0.5, o - up * size * 0.5,
               o + d * length - up * size * 0.2]
        k.add(f"{name}{i}", hull(pts), CLAW, bone, fuse=False, mirror=True, surface="shell")


def loudredcarpathia(src, out):
    recolour(L)
    k = Kit(src, coat="fur")
    k.add("body", ell(B, BR, deform=L.pear), WOOL, "body")
    k.add("front", ell(H, HR, deform=boxy(2.3)), WOOL, "head")
    k.add("crown", ell((0, -0.02, 0.43), (0.16, 0.15, 0.085)), WOOL, "head")
    for x in (-0.022, 0.022):
        k.add("nostril", ell(L.on_front(x, 0.462, -0.004), (0.014, 0.012, 0.011)), WOOL, "head")
    # the fleece over the back, the crown's back and the shoulders: the front's face and mouth kept smooth
    WC.fleece(k, "puff", B + (0, 0.02, 0.01), BR * (1.0, 1.0, 0.98), 70, 0.058, (WOOL, WOOL, WOOL_DEEP),
              lambda q: "head" if q[2] > 0.4 else "body",
              skip=lambda p: (p[1] < -0.02 and abs(p[0]) < 0.2 and p[2] > 0.1) or p[2] < 0.16)
    L.add_mouth(k)
    # two more small teeth beside the middle, above and below
    for zc, s in ((MZ + MH - 0.03, -1), (MZ - MH + 0.03, 1)):
        p = L.on_front(0.042, zc)
        k.add("smalltooth" + ("u" if s < 0 else "d"), ell((0.042, p[1] + 0.008, zc + s * 0.014), (0.013, 0.011, 0.02),
                                                          deform=boxy(2.6)), TOOTH, "head", fuse=False, mirror=True,
              surface="shell")
    # the alphorns out of the crown
    WC.horn(k, "horn", HORN, HORN_R, "ear{s}", wood=WOOD, bands=(0.3, 0.72), band=BARK, band_len=0.75, bell=1.25,
            bore=0.8)
    # arms: Loudred's, in wool, a fleece puff at the shoulder, dark claws out of the fists
    k.add("arm", tube([(0.15, 0.0, 0.34), (0.215, -0.05, 0.31), (0.255, -0.11, 0.27)], [0.065, 0.058, 0.052]), WOOL,
          "arm{s}", mirror=True)
    k.add("shoulder", ell((0.19, -0.01, 0.35), (0.07, 0.07, 0.065)), WOOL, "arm{s}", mirror=True)
    k.add("fist", ell((0.265, -0.13, 0.255), (0.06, 0.058, 0.058), deform=boxy(2.4)), WOOL, "arm{s}", mirror=True)
    claws(k, "handclaw", (0.27, -0.165, 0.225), (0.05, -0.55, -0.85), "arm{s}", spread=0.034, size=0.024,
          length=0.055)
    # legs: fat woolly thighs, short shins, big feet with three dark claws
    k.add("thigh", ell((0.105, 0.0, 0.13), (0.1, 0.1, 0.1)), WOOL, "leg{s}", mirror=True)
    k.add("foot", ell((0.12, -0.07, 0.04), (0.08, 0.11, 0.042), rot=(0, 0, -12)), WOOL, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.042, 0.0, 0.042)):
        cx, y = 0.125 + dx, -0.168 + abs(dx) * 0.4
        k.add(f"claw{i}", ell((cx, y, 0.02), (0.017, 0.024, 0.02), deform=boxy(2.6)), CLAW, "leg{s}", fuse=False,
              mirror=True, surface="shell")
    k.add("tail", ell((0, 0.19, 0.16), (0.05, 0.05, 0.045)), WOOL, "tail")
    # the embroidered panel on the belly under the lip: a low belly filled in under the mouth to carry it
    k.add("belly", ell((0, -0.09, 0.1), (0.1, 0.085, 0.07)), WOOL, "body")
    p = np.array([0.0, -0.175, 0.085])
    k.decal(p, unit(0, -1, -0.15), (0.062, 0.04), emblem, eps=0.004, rings=24, segs=96, surface="cloth",
            outline=polygon([(1, 1), (-1, 1), (-1, -1), (1, -1)]))
    ob = k.build(voxel=0.007, band=0.005)
    WC.board(ob, "Loudred-Carpathia")
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(out)


if __name__ == "__main__":
    loudredcarpathia(*args())
