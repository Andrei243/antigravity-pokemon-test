# Palafin's Hero Form sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/palafinhero.py -- <the export's Palafin-Hero.glb> <out.glb>
#
# Another body: the Zero Form (palafin.py, Finizen's dolphin a tenth larger) is a little dolphin lying level; the Hero
# Form stands as a man, on its own skeleton (body 0.52, head 0.68, arms 0.63, legs 0.4). It keeps of its kin the
# dolphin's rostrum, the light blue of the Zero Form's ring and fins, the heart (become its open mouth) and the way of
# making an eye and a mouth patch; nothing else of the base's body is the same.
#
# From the two pictures, largest mass first (shares of the height 1.06 with the fins; the pictures', then this build's):
#   1. one deep blue spindle of head and chest, widest at the chest (0.35 of the height across; 0.34), from the
#      crown (0.82 up; 0.82) tapering to a point at the waist (0.33 up; 0.34);
#   2. great light blue arms: deep blue upper arms off light blue shoulder knobs, light blue gauntlets and big round
#      fists (0.14 across; 0.13): the left (-X) flexed, its fist up beside the head, the right on the hip;
#   3. the wide open mouth on the chest under the rostrum: white, its upper edge in points at the cheeks, a deep
#      magenta heart inside it (0.17 across; 0.16), a white line running down from it to the waist;
#   4. two light blue fins sweeping up off the crown and curling out like a cape in the wind (up to 1.0; 1.0);
#   5. thin deep blue legs (0.05 across; 0.06) held together at the shin by a light blue ring, on wide flat flippers
#      for feet (0.42 across both; 0.44);
#   6. the face: a light blue mask across the eyes, determined white eyes with dark pupils, a pale grey-blue rostrum
#      pointing forward.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, torus, ribbon, on_ell, srgb, inside, unit, polygon, eye_look, args

NAVY, LIGHT, WHITE, BEAK = "#2258BE", "#7CC6F0", "#F4F6FA", "#A9C6E4"
FIN = "#8ED0F4"
MOUTH, MOUTH_DEEP = "#B8325E", "#8E2248"
EYE_W, PUPIL, INK = srgb("#F6F8FC"), srgb("#2A3048"), srgb("#1C2440")

HEAD_C, HEAD_R = np.array([0.0, -0.01, 0.72]), np.array([0.158, 0.148, 0.15])
CHEST_C, CHEST_R = np.array([0.0, -0.015, 0.56]), np.array([0.172, 0.15, 0.15])


def heart(n=64):
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = 16 * np.sin(th) ** 3
    y = 13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)
    return np.stack([x / 17.0, (y + 2.0) / 17.0], axis=1)


def palafinhero(src, out):
    k = Kit(src, coat="scales")

    # --- 1. the spindle of head and chest, to a point at the waist ---------------------------------------------
    k.add("head", ell(HEAD_C, HEAD_R), NAVY, "head")
    k.add("chest", ell(CHEST_C, CHEST_R), NAVY, "body")
    k.add("waist", tube([(0, -0.012, 0.47), (0, -0.004, 0.41), (0, 0.004, 0.355)], [0.12, 0.075, 0.04], seg=24),
          NAVY, "body")
    # the rostrum, pointing forward from the middle of the face
    k.add("rostrum", tube([(0, -0.12, 0.745), (0, -0.175, 0.742), (0, -0.215, 0.735)], [0.042, 0.032, 0.02],
                          seg=20), BEAK, "head", surface="shell")
    # the light blue mask: a shape round each eye, joined over the rostrum
    de = unit(0.42, -0.8, 0.45)
    E, nrm = on_ell(HEAD_C, HEAD_R, de)

    def mask(P):
        m = np.zeros(len(P))
        for e in (E, E * np.array([-1, 1, 1.0])):
            d = (P - e) / np.array([0.072, 0.07, 0.05])
            m = np.maximum(m, inside(np.linalg.norm(d, axis=1) - 1, 0.04))
        bridge = inside(np.abs(P[:, 0]) - 0.05, 0.004) * inside(np.abs(P[:, 2] - E[2] + 0.005) - 0.022, 0.004)             * inside(P[:, 1] + 0.08, 0.004)
        return np.maximum(m, bridge)
    k.paint(mask, LIGHT, on=["head"])
    # the white line from the mouth down the front to the waist
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.012, 0.003) * inside(P[:, 2] - 0.5, 0.003) * inside(P[:, 1] + 0.02),
            WHITE, on=["chest", "waist"])

    # --- 2. the arms: shoulder knobs, deep blue upper arms, light blue gauntlets and fists ----------------------
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add("knob" + side, ell(np.array((0.158, 0.0, 0.645)) * m, (0.052, 0.05, 0.05)), LIGHT, "arm" + side,
              surface="skin")
        if s > 0:        # the right on the hip
            elbow, fist = np.array((0.225, 0.03, 0.5)), np.array((0.14, -0.075, 0.415))
            fore = [elbow, np.array((0.19, -0.03, 0.44)), fist]
        else:            # the left flexed, its fist up beside the head
            elbow, fist = np.array((-0.27, -0.03, 0.62)), np.array((-0.24, -0.075, 0.83))
            fore = [elbow, np.array((-0.265, -0.06, 0.73)), fist]
        k.add("upper" + side, tube([np.array((0.15, 0.0, 0.635)) * m, (np.array((0.15, 0.0, 0.635)) * m + elbow) / 2,
                                    elbow], [0.046, 0.044, 0.044]), NAVY, "arm" + side)
        k.add("gauntlet" + side, tube(fore, [0.05, 0.05, 0.052]), LIGHT, "arm" + side, surface="skin")
        k.add("fist" + side, ell(fist, (0.066, 0.062, 0.064)), LIGHT, "arm" + side, surface="skin")

    # --- 5. the legs, the ring at the shins, the flippers ---------------------------------------------------
    k.add("leg", tube([(0.024, 0.006, 0.39), (0.04, 0.004, 0.22), (0.058, -0.005, 0.05)], [0.034, 0.03, 0.03]), NAVY,
          "leg{s}", mirror=True)
    k.add("flipper", ell((0.13, -0.04, 0.024), (0.115, 0.07, 0.024), rot=(0, 0, 20)), NAVY, "leg{s}", mirror=True)

    # --- 3. the mouth: white, points at its upper corners, a deep magenta heart in it -------------------------
    shape = polygon([(-1.0, 0.95), (-0.55, 0.5), (0.0, 0.62), (0.55, 0.5), (1.0, 0.95), (0.9, 0.2), (0.55, -0.45),
                     (0.0, -1.0), (-0.55, -0.45), (-0.9, 0.2)])
    hp = heart()

    def mouth(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1))
        # the heart: inside its outline (scaled to 0.62 about (0, -0.05))
        hu, hv = u / 0.74, (v + 0.14) / 0.74
        th = np.arctan2(hv, hu)
        r = np.hypot(hu, hv)
        ht = np.arctan2(hp[:, 1], hp[:, 0])
        hr = np.hypot(hp[:, 0], hp[:, 1])
        o = np.argsort(ht)
        edge = np.interp(th, ht[o], hr[o], period=2 * math.pi)
        c[r < edge] = srgb(MOUTH)
        c[(r < edge) & (v < -0.5)] = srgb(MOUTH_DEEP)
        return c
    k.decal((0, -0.162, 0.575), unit(0, -1, 0.12), (0.165, 0.145), mouth, up=(0, 0, 1), eps=0.003, rings=28, segs=96,
            outline=shape)

    # --- 4. the fins off the crown, up and curling out ------------------------------------------------------
    for s, side in ((1, "R"), (-1, "L")):
        P = [(0.045 * s, 0.05, 0.85), (0.08 * s, 0.07, 0.92), (0.1 * s, 0.06, 0.975), (0.15 * s, 0.035, 1.0),
             (0.205 * s, 0.03, 0.985)]
        k.add("fin" + side, ribbon(P, [0.07, 0.06, 0.05, 0.035, 0.0], thick=0.032, face=(0.35 * s, -0.9, 0.2)),
              FIN, "head", fuse=False, surface="shell")
    # the ring holding the shins together
    k.add("ring", torus((0, 0.0, 0.25), (0, 0, 1), 0.077, 0.019), LIGHT, "root", fuse=False, surface="shell")

    k.build(voxel=0.0065, smooth=4, band=0.005, wband=0.05)

    # --- 6. the eyes: determined, white, a dark pupil, in the mask --------------------------------------------
    # narrow and determined: a flat upper lid sloping down to the nose (+u is outward), a rounded lower edge
    cut = polygon([(-1, -0.05), (1, 0.5), (0.92, -0.2), (0.45, -0.6), (-0.3, -0.62), (-0.85, -0.38)])

    def open_eye(u, v):
        c = np.tile(EYE_W, (len(u), 1))
        c[((u + 0.12) / 0.26) ** 2 + ((v + 0.2) / 0.34) ** 2 < 1] = PUPIL
        c[((u + 0.2) / 0.1) ** 2 + ((v - 0.0) / 0.11) ** 2 < 1] = (1.0, 1.0, 1.0)
        return c
    LID = srgb(LIGHT)

    def eyes(state):
        lk = eye_look(state, open_eye, LID, INK, line=0.17)
        k.decal(E, nrm, (0.052, 0.034), lk, eps=0.003, rings=20, segs=56, outline=cut, mirror=True, mirror_outline=True)

    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    palafinhero(*args())
