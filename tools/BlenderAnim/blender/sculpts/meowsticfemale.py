# Meowstic-Female sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meowsticfemale.py -- <the export's Meowstic-Female.glb> <out.glb>
#
# The base with changes: meowstic.py's (the male's) function copied and changed, its frame kept to the digit (the head,
# the neck, the body, arms, legs, the tails' lines, the nose, the eyes' places and cut), in her own colours, those of
# her Mega (meowsticfemalemega.py): white where he is navy, navy marks. From her two pictures: a white cat; on her
# crown a navy cap of hair, a round roll over the brow with a point flicking up at the back on her left; great white
# ears spread out and up, each rolled at its root into a round lobe beside the cheek; a navy ruff under the chin with a
# curl in front; short white arms tipped broadly in navy; a white body flaring at the hem into points; navy legs and
# feet under it; two great white tails, plain, navy at their roots behind the hips, each curling round at its end;
# almond eyes, yellow, a large red pupil.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, scroll, srgb, inside, unit, eye_look, polygon, args, sibling

es = sibling("espurr")
m0 = sibling("meowstic")          # the frame is that script's; its function is copied here, not called
NAVY, WHITE = "#3258A8", "#F3F2F9"
IRIS, IRIS_D, PUPIL, GLINT = "#F2C232", "#D6921E", "#D8443A", "#FFF6D8"
NOSE, INK = "#1A2440", "#18203A"


def meowstic_female(src, dest):
    k = Kit(src, coat="fur")

    # --- the head (the male's), white ------------------------------------------------------------------------------
    H = np.array([0.0, -0.02, 0.298])
    HR = np.array([0.098, 0.08, 0.082])
    def skull(V):
        V = V.copy()
        V[:, 1] = np.where(V[:, 1] < 0, V[:, 1] * 0.9, V[:, 1])
        V[:, 0] *= 1 + 0.08 * np.clip(-V[:, 2], 0, 1)
        return V
    k.add("head", ell(H, HR, deform=skull), WHITE, "head")
    k.add("neck", tube([(0, -0.005, 0.22), (0, -0.012, 0.26)], [0.036, 0.04]), WHITE, "head")

    # The ears: great and broad, spread out and up some 40 degrees, rolled at the root into a round lobe by the cheek
    EAR = [(0.06, -0.02, 0.34), (0.095, -0.022, 0.39), (0.13, -0.018, 0.44), (0.165, -0.008, 0.48)]
    k.add("ear", blade(EAR, [0.054, 0.058, 0.046, 0.009], (0, 1, 0), 0.42), WHITE, "ear{s}", mirror=True)
    k.add("rollear", blade([(0.08, -0.036, 0.36), (0.112, -0.036, 0.405), (0.142, -0.028, 0.45)],
                           [0.015, 0.013, 0.006], (0, 1, 0), 0.7), WHITE, "ear{s}", mirror=True)
    k.add("earlobe", ell((0.092, -0.028, 0.318), (0.03, 0.028, 0.032)), WHITE, "ear{s}", mirror=True)

    # The cap of hair: a navy dome over the crown, a round roll across the brow, a point flicking up behind on the left
    k.add("cap", ell(H + (0.004, 0.0, 0.052), (0.086, 0.078, 0.045)), NAVY, "head")
    k.add("roll", tube([(-0.07, -0.05, 0.352), (-0.03, -0.074, 0.362), (0.02, -0.074, 0.364), (0.062, -0.05, 0.356)],
                       [0.02, 0.026, 0.025, 0.018]), NAVY, "head")
    k.add("flick", blade([(-0.04, 0.0, 0.37), (-0.058, 0.01, 0.405), (-0.072, 0.025, 0.44)], [0.026, 0.016, 0.004],
                         (1, 0, 0.3), 0.5), NAVY, "head")
    k.paint(lambda P: inside(0.355 - 0.25 * np.abs(P[:, 0]) - P[:, 2], 0.0025) * (np.abs(P[:, 0]) < 0.09)
            * (P[:, 2] > 0.32), NAVY, on=["head"])

    # --- the body (the male's), white, flaring at its hem into points --------------------------------------------------
    def pear(V):
        V = V.copy()
        V[:, :2] *= (1 + 0.15 * np.clip(-V[:, 2], 0, 1))[:, None]
        return V
    k.add("torso", ell((0, 0.0, 0.185), (0.046, 0.04, 0.078), deform=pear), WHITE, "body")
    for i, (z, d, ln) in enumerate(((0.135, unit(1, -0.25, -0.6), 0.04), (0.128, unit(0.3, -1, -0.7), 0.03))):
        base = np.array((0.035, -0.012 * i, z))
        k.add(f"hem{i}", blade([base, base + d * ln * 0.5, base + d * ln], [0.016, 0.01, 0.003], (0, 0, 1), 0.5),
              WHITE, "body", mirror=True)
    # The navy ruff under the chin, and a curl of it in front on her left
    for i, (x, y, z, r) in enumerate(((0.0, -0.05, 0.245, 0.03), (0.032, -0.042, 0.248, 0.026),
                                      (0.05, -0.02, 0.25, 0.022))):
        k.add(f"ruff{i}", ell((x, y, z), (r, r * 0.85, r * 0.8)), NAVY, "body", mirror=x > 0)
    es.collar(k, (0, -0.012), 0.04, 0.036, 0.238, 9, 0.03, 0.013, NAVY, front_only=True, droop=0.8)
    k.add("curl", scroll((-0.014, -0.083, 0.24), (0, -1, 0), (0, 0, 1), 0.004, 0.024, 1.1, 0.0068), NAVY, "body",
          fuse=False, surface="fur")

    # Short arms forward and down, white, broadly tipped in navy
    ARM = [(0.036, -0.012, 0.268), (0.05, -0.04, 0.235), (0.052, -0.066, 0.21)]
    k.add("arm", tube(ARM, [0.016, 0.014, 0.013]), WHITE, "arm{s}", mirror=True)
    k.add("hand", blade([(0.052, -0.062, 0.214), (0.054, -0.078, 0.2), (0.055, -0.09, 0.19)], [0.017, 0.014, 0.005],
                        (1, 0, 0), 0.6), NAVY, "arm{s}", mirror=True)

    # Navy legs and feet under the hem
    k.add("thigh", ell((0.031, 0.002, 0.125), (0.034, 0.036, 0.055)), WHITE, "leg{s}", mirror=True)
    es.legs(k, 0.029, 0.12, -0.006, NAVY, toe=NAVY, r=0.021)
    k.paint(lambda P: inside(0.108 - P[:, 2], 0.0015), WHITE, on=["leg", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - 0.108, 0.0015), NAVY, on=["thigh", "leg", "foot"])

    # --- the two tails (the male's lines), white, navy at their roots, plain -----------------------------------------
    TAILS = [
        ([(0.0, 0.03, 0.19), (0.04, 0.085, 0.24), (0.09, 0.14, 0.3), (0.14, 0.18, 0.315), (0.18, 0.2, 0.28),
          (0.19, 0.19, 0.235), (0.175, 0.165, 0.215)], [0.022, 0.044, 0.054, 0.048, 0.036, 0.02, 0.008]),
        ([(0.0, 0.03, 0.17), (0.045, 0.09, 0.16), (0.095, 0.14, 0.145), (0.14, 0.17, 0.11), (0.16, 0.17, 0.06),
          (0.15, 0.14, 0.032), (0.125, 0.12, 0.035)], [0.022, 0.044, 0.052, 0.046, 0.034, 0.018, 0.008]),
    ]
    for j, (pts, radii) in enumerate(TAILS):
        k.add(f"tail{j}", tube(pts, radii, seg=18), WHITE, "tail")
        def roots(P, pts=pts):
            t, off = es.along(P, pts, absx=False)
            return inside(t - 0.2, 0.003) * (np.linalg.norm(off, axis=1) < 0.065)
        k.paint(roots, NAVY, on=[f"tail{j}"])

    # --- the face: a small dark nose and a short mouth (the male's) --------------------------------------------------
    k.decal((0, -0.092, 0.268), unit(0, -1, 0.05), (0.006, 0.0048), NOSE, eps=0.002,
            outline=polygon([(-1, 0.7), (1, 0.7), (0, -1)]), rings=5, segs=20)
    CW, CI = srgb(WHITE), srgb(INK)
    def mouth(u, v):
        c = np.tile(CW, (len(u), 1))
        c[(np.abs(v - (-0.1 + 1.2 * (np.abs(u) - 0.4) ** 2)) < 0.28) & (np.abs(u) < 0.85)] = CI
        return c
    k.decal((0, -0.09, 0.255), unit(0, -1, -0.05), (0.012, 0.007), mouth, eps=0.002, rings=8, segs=40)

    k.build(voxel=0.0042, band=0.005, wband=0.035)

    # The eyes (the male's places and cut): yellow almonds, a darker rim, a large red pupil looking in, a pale glint
    ci, cd, cg, cp = srgb(IRIS), srgb(IRIS_D), srgb(GLINT), srgb(PUPIL)
    def eye(u, v):
        r = np.hypot(u, v)
        c = np.tile(ci, (len(u), 1))
        c[r > 0.8] = cd
        c[np.hypot((u + 0.14) / 0.4, (v + 0.08) / 0.55) < 1] = cp
        c[np.hypot((u - 0.25) / 0.2, (v - 0.22) / 0.16) < 1] = cg
        c[v > 0.4 + 0.08 * u] = srgb(INK)                     # her heavy upper lid along the cut
        return c
    # The cut: her lids lie flatter than his, the top line nearly level
    CUT = [(-1.2, 0.55), (1.2, 0.72), (1.2, -1.2), (-1.2, -1.2)]
    out_r = lambda th, p=polygon(CUT): min(1.0, p(th))
    out_l = lambda th, p=polygon([(-a, b) for a, b in CUT]): min(1.0, p(th))
    de = unit(0.5, -0.84, 0.0)
    E = np.array((0.052, -0.078, 0.302))
    m = np.array([-1, 1, 1.0])
    def eyes(state):
        look = eye_look(state, eye, srgb(WHITE), srgb(INK))
        k.decal(E, de, (0.026, 0.026), look, eps=0.002, rings=20, segs=56, outline=out_r)
        k.decal(E * m, de * m, (0.026, 0.026), lambda u, v: look(-u, v), eps=0.002, rings=20, segs=56,
                outline=out_l)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    meowstic_female(*args())
