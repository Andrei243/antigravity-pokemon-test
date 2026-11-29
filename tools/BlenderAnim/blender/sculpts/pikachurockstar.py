# Pikachu-Rock-Star sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachurockstar.py -- <the export's Pikachu-Rock-Star.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): the costumed Pikachu of pikachucosplay.py (its body, face and
# black heart of a tail) in a rock star's clothes. Largest first: a shaggy grey fur collar standing round the neck, open
# at the front; a short red jacket over the chest and the arms, studded in silver along its hem; black trousers to the
# ankles; red boots; a dark red belt with a yellow buckle; a black shirt with a green collar in the jacket's opening;
# red studded cuffs at the wrists; a red streak of face paint slanting up over each eye; a closed w of a smile. No wig:
# the old sculptor's grey wig is the collar in the drawing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args, hull, ring_band, torus, ell, inside, polygon, unit

p = sibling("pikachucosplay")

JACKET, JACKET_DARK, FUR, FUR_DARK = "#C8302E", "#8E1E22", "#A0A2AC", "#6E707A"
TROUSERS, BOOTS, GREEN, BUCKLE, STUD = "#2A2830", "#B82A28", "#5FB548", "#F2C83A", "#DCE0EA"
WEAR = ["body", "chest", "arm", "thigh", "foot"]


def spike(base, d, length, width):
    """A tuft of fur: a four-sided point from base along d, width across at its root."""
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a)
    b = np.cross(d, a)
    base = np.array(base, float)
    pts = [base + (a * x + b * y) * width / 2 for x, y in ((1, 0), (0, 1), (-1, 0), (0, -0.6))]
    return hull(pts + [base + d * length, base - d * width * 0.3])


def stud(c, n, s):
    """A silver diamond stud standing on the surface at c."""
    n = np.array(n, float)
    a = np.cross(n, (0, 0, 1.0)); a /= np.linalg.norm(a)
    b = np.cross(n, a)
    c = np.array(c, float)
    return hull([c + a * s, c - a * s, c + b * s * 1.3, c - b * s * 1.3, c + n * s * 0.9, c - n * s * 0.4])


def clothes(k):
    z = lambda P: P[:, 2]
    # Black trousers, red boots
    k.paint(lambda P: inside(z(P) - 0.155, 0.003), TROUSERS, on=["body", "thigh", "foot", "tailroot"])
    k.paint(lambda P: inside(z(P) - 0.05, 0.003), BOOTS, on=["foot"])
    # The jacket over the chest and the sleeves, the belt under it
    k.paint(lambda P: inside(0.15 - z(P), 0.003) * inside(z(P) - 0.335, 0.004), JACKET, on=["body", "chest", "arm"])
    k.paint(lambda P: inside(0.148 - z(P), 0.0025) * inside(z(P) - 0.176, 0.0025), JACKET_DARK, on=["body"])
    # The black shirt in the jacket's opening at the front, widening up to the collar
    k.paint(lambda P: inside(np.abs(P[:, 0]) - (0.022 + (z(P) - 0.176) * 0.32), 0.0025) * inside(P[:, 1] + 0.03, 0.003)
            * inside(0.176 - z(P), 0.0025) * inside(z(P) - 0.34, 0.003), TROUSERS, on=["body", "chest"])
    # The green collar of the shirt: a V under the chin
    for side in (1, -1):
        a, _ = p.body_at(10 * side, 0.29)
        b, _ = p.body_at(42 * side, 0.318)
        c0, _ = p.body_at(0, 0.262)
        k.paint(p.stroke([c0, a, b], 0.007), GREEN, on=["body", "chest"])
    # The belt's buckle
    c, n = p.body_at(0, 0.162)
    k.decal(c, n, (0.02, 0.013), BUCKLE, eps=0.003, outline=polygon([(-1, -1), (1, -1), (1, 1), (-1, 1)]), rings=8, segs=40)
    # Silver studs along the jacket's hem and up its fronts
    for th, zz in ((-75, 0.19), (-50, 0.188), (50, 0.188), (75, 0.19), (-28, 0.215), (28, 0.215), (-24, 0.25), (24, 0.25),
                   (110, 0.2), (-110, 0.2)):
        c, n = p.body_at(th, zz, lift=0.002)
        k.add("stud", stud(c, n, 0.0115), STUD, "body", fuse=False, surface="metal")
    # Red cuffs at the wrists, a stud on each
    A = np.array(p.ARM)
    ax = (A[2] - A[1]) / np.linalg.norm(A[2] - A[1])
    wrist = A[2] - ax * 0.004
    k.add("cuff", ring_band(wrist, ax, 0.031, 0.026, thick=0.009), JACKET, "arm{s}", fuse=False, mirror=True,
          surface="leather")
    k.add("cuffstud", stud(wrist + np.array([0, -0.025, 0.018]), unit(0.1, -0.7, 0.7), 0.009), STUD, "arm{s}",
          fuse=False, mirror=True, surface="metal")
    # The shaggy grey fur collar round the neck, open at the front: a roll and tufts standing out and up from it
    # (on the shoulders, under the cheeks: a thick roll, fat round puffs over it and a few fat uneven tufts)
    O = np.array([0, 0.02, 0.282])
    k.add("furroll", torus(O, (0, 0, 1), 0.118, 0.04), FUR, "body", fuse=False, surface="fur")
    for i, th in enumerate(range(48, 320, 28)):
        t = math.radians(th)
        out = np.array([math.sin(t), -math.cos(t), 0])
        k.add("furpuff", ell(O + out * 0.135 + np.array([0, 0, 0.012 + 0.006 * (i % 2)]), (0.042, 0.042, 0.036)),
              FUR if i % 2 else FUR_DARK, "body", fuse=False, surface="fur")
    for i, th in enumerate(range(58, 310, 23)):
        t = math.radians(th)
        out = np.array([math.sin(t), -math.cos(t), 0])
        lift = 0.25 + 0.2 * (i % 2)
        base = O + out * 0.15 + np.array([0, 0, 0.01])
        length = 0.05 + 0.018 * ((i * 7) % 3) / 2
        k.add("tuft", spike(base, out + np.array([0, 0, lift]), length, 0.07),
              FUR if i % 2 else FUR_DARK, "body", fuse=False, surface="fur")
    # The collar's fronts turned up beside the chin, low enough to leave the mouth and cheeks clear
    for side in (1, -1):
        t = math.radians(36 * side)
        out = np.array([math.sin(t), -math.cos(t), 0])
        k.add("lapel", ell(O + out * 0.128 + np.array([0, 0, 0.016]), (0.038, 0.034, 0.04)), FUR, "body",
              fuse=False, surface="fur")
    # The red streaks of face paint slanting up and out over the eyes
    pt, n, up, side = p.face_frame(unit(0.36, -0.78, 0.5))
    k.decal(pt, n, (0.034, 0.026), JACKET, eps=0.003, rings=8, segs=48, mirror=True, mirror_outline=True,
            outline=polygon([(-1, -0.9), (1, 0.25), (1, 0.85), (-1, -0.35)]))


def dress(P):
    P.mouth = "cat"
    P.stripes = False             # the jacket covers the back
    P.clothes = clothes


if __name__ == "__main__":
    src, out = args()
    p.pikachu(src, out, dress)
