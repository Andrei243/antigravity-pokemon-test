# Ulcior sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ulcior.py -- <the export's Ulcior.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10208-Ulcior.jpg) and brief (CP-dex-4b-towns-more,
# 208): Ulcel grown into a big walking pitcher. The same cream glaze, round belly, narrow neck and rolled lip, but the
# mouth glows like a kiln, a low fire burning in it; two dark eyes on the neck under thick brows that glower down to
# the middle; a handle-arm on each side, arching up and out from the shoulder like a jug's handle and coming down to
# a big clay fist, with daylight under the arch; Ulcel's own handle still on its right behind the arm; brown and green
# brushwork with roosters on its belly, its right side, its back and its right forearm; two thick short brown legs on
# wide feet.
# Reference ratios (the picture, the lip's top 0.94 here): the belly 0.70 of the height wide and 0.61 tall; the neck
# at its narrowest 0.25 of the height across, the lip 0.38; the legs showing 0.21 of the height and 0.19 wide each;
# the fists 0.24 of the height across, their bottoms 0.11 of the height over the ground; the whole 1.28 of the height
# across with the arms out at the picture's width (brought in to 1.06: the cell).
#
# Grown from ulcel.py (sibling("ulcel")): its colours, its jug, lip, handle, brushwork, curls, roosters and eyes;
# the arms, the legs, the fire and the brows are this species' own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, eye_look, args, outward, polygon, boxy, sibling

u = sibling("ulcel")
GLAZE, CLAY, CLAY_DARK = u.GLAZE, u.CLAY, u.CLAY_DARK
EMBER, FLAME, FLAME_HOT = "#E8521A", "#FF8A24", "#FFD25A"
BROW = "#2A1E16"


def frame():
    """Ulcior's frame (joints: body (0, 0, 0.48), head (0, 0, 0.72), arms (+-0.24, 0, 0.66), legs (+-0.12, 0,
    0.26))."""
    F = u.frame()
    F.BODY, F.BODY_R = np.array([0.0, 0.0, 0.47]), np.array([0.315, 0.29, 0.28])
    F.NECK = [(0, 0, 0.66), (0, 0, 0.76), (0, 0, 0.82)]
    F.NECK_R = [0.18, 0.12, 0.112]
    F.LIP_Z, F.LIP_R, F.LIP_H = 0.845, 0.178, 0.09
    F.HANDLE = [(0.08, 0.06, 0.81), (0.22, 0.08, 0.84), (0.33, 0.09, 0.76), (0.33, 0.09, 0.66), (0.25, 0.07, 0.61)]
    F.HANDLE_R = 0.034
    F.EYE_C, F.EYE_CR = np.array([0, 0, 0.745]), np.array([0.125, 0.125, 0.1])
    F.EYE_D = unit(0.42, -0.9, 0.0)
    F.EYE_HALF = (0.027, 0.026)
    F.BAND_Z, F.BAND_W = 0.36, 0.016
    F.ROOSTERS = [(0.15, 0.16, 0.085), (0.85, -0.12, 0.07), (3.0, 0.14, 0.075)]
    F.CURLS = [(-0.55, 0.35), (0.55, 0.45), (2.3, 0.38), (2.6, -0.35), (-2.5, 0.35), (-0.6, -0.4), (-2.15, -0.1),
               (3.5, -0.4), (-0.95, 0.05)]
    F.VOXEL = 0.0088
    return F


def arm(k, F):
    """A handle-arm: from the shoulder up and out in a jug handle's arch, down the outside to a big clay fist, its
    fingers curled forward (authored on +X)."""
    pts = [(0.2, 0.0, 0.68), (0.31, -0.01, 0.775), (0.41, -0.03, 0.735), (0.445, -0.06, 0.6), (0.44, -0.09, 0.48),
           (0.43, -0.11, 0.4)]
    k.add("arm", tube(pts, [0.052, 0.049, 0.052, 0.062, 0.076, 0.085], seg=20), GLAZE, "arm{s}", mirror=True,
          surface="shell")
    fist = np.array([0.43, -0.125, 0.315])
    k.add("fist", ell(fist, (0.1, 0.098, 0.102), deform=boxy(2.6)), GLAZE, "arm{s}", mirror=True, surface="shell")
    for i, dz in enumerate((0.05, 0.0, -0.05)):
        k.add(f"finger{i}", ell(fist + np.array([-0.005, -0.085, dz - 0.01]), (0.075, 0.03, 0.026), rot=(0, 8, 0)),
              GLAZE, "arm{s}", mirror=True, surface="shell")
    k.add("thumb", ell(fist + np.array([-0.075, -0.06, 0.045]), (0.03, 0.045, 0.028), rot=(25, 0, -20)), GLAZE,
          "arm{s}", mirror=True, surface="shell")
    # the creases between the curled fingers
    def creases(P):
        x = np.abs(P[:, 0])
        m = inside(np.abs(x - fist[0]) - 0.085, 0.004) * inside(P[:, 1] - (fist[1] - 0.06), 0.004)
        z = P[:, 2] - fist[2]
        lines = np.minimum(np.abs(z - 0.015), np.abs(z + 0.035))
        return m * inside(lines - 0.0045, 0.002)
    k.paint(creases, u.GLAZE_SHADE, on=["finger", "fist"])


def legs(k, F):
    """Two thick short brown legs, a little apart at the feet, on wide flat feet."""
    k.add("leg", tube([(0.12, 0.0, 0.3), (0.135, -0.005, 0.17), (0.148, -0.012, 0.11)], [0.1, 0.098, 0.1],
                      seg=20), CLAY, "leg{s}", mirror=True, surface="shell")
    k.add("foot", ell((0.155, -0.05, 0.048), (0.11, 0.135, 0.054)), CLAY, "leg{s}", mirror=True, surface="shell")
    k.paint(lambda P: inside(P[:, 2] - 0.02, 0.006) * inside(P[:, 2] - 0.3, 0.01), CLAY_DARK, on=["foot"])


def fire(k, F):
    """The kiln's fire low in the mouth: a glowing bed of embers and a few short tongues of flame standing on it,
    one piece a colour, none much taller than the lip."""
    top = F.LIP_Z + 0.84 * F.LIP_H
    rs = np.random.RandomState(8)
    def tongue(x, y, h, r):
        def shape(V):
            V = V.copy(); t = np.clip((V[:, 2] + 1) / 2, 0, 1)
            w = (1 - t) ** 0.8 * (0.6 + 0.8 * t * (1 - t))
            V[:, 0] *= w; V[:, 1] *= w
            return V
        return ell((x, y, top + h / 2 - 0.01), (r, r, h / 2), deform=shape, sub=3)
    def join(shapes):
        V, Fs, off = [], [], 0
        for v, f in shapes:
            V.append(v); Fs += [[i + off for i in g] for g in f]; off += len(v)
        return outward((np.vstack(V), Fs))
    outer, inner = [], []
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        rr = 0.075 + rs.uniform(-0.01, 0.01)
        outer.append(tongue(rr * math.sin(a), -rr * math.cos(a), rs.uniform(0.06, 0.085), 0.05))
    for x, y, h in ((0.0, -0.01, 0.11), (0.045, 0.03, 0.08)):
        inner.append(tongue(x, y, h, 0.055))
    k.add("flame", join(outer), FLAME, "head", fuse=False, glow=FLAME, surface="shell")
    k.add("flamehot", join(inner), FLAME_HOT, "head", fuse=False, glow=FLAME_HOT, surface="shell")


def forearm_leaves(k, F):
    """The brushwork carried onto the forearms: a brown curl's ring and two green leaf strokes on the outside of each
    (paint, limited to the arm: a patch on a tube this thin streaks onto the belly behind it)."""
    def mask(P, col):
        x = np.abs(P[:, 0])
        q = np.stack([x, P[:, 1], P[:, 2]], 1)
        m = np.zeros(len(P))
        if col == "green":
            for c, ax in (((0.508, -0.07, 0.55), (0, 0.45, 0.89)), ((0.515, -0.09, 0.47), (0, 0.6, 0.8))):
                d = q - np.array(c)
                along = d @ np.array(ax)
                m = np.maximum(m, inside(np.hypot(along / 0.04, np.linalg.norm(d - np.outer(along, ax), axis=1)
                                                  / 0.012) - 1, 0.15))
        else:
            d = np.linalg.norm(q - np.array([0.505, -0.06, 0.63]), axis=1)
            m = inside(np.abs(d - 0.022) - 0.0075, 0.003)
        return m
    k.paint(lambda P: mask(P, "green"), u.GREEN, on=["arm"])
    k.paint(lambda P: mask(P, "brown"), u.BROWN, on=["arm"])


def brows(k, F):
    """Thick dark brows over the eyes, sloping down toward the middle: the glower."""
    E, N = u.on_ell(F.EYE_C, F.EYE_CR, F.EYE_D)
    side = np.cross((0, 0, 1.0), N); side /= np.linalg.norm(side)
    up = np.array([0, 0, 1.0]) * math.cos(0.45) - side * math.sin(0.45)
    p, n = u.on_ell(F.EYE_C, F.EYE_CR, unit(0.4, -0.9, 0.3))
    k.decal(p, n, (0.038, 0.016), BROW, up=up, eps=0.0022, rings=10, segs=40, mirror=True)


def kiln_eyes(k, F):
    """Ulcel's dot eyes grown, their tops cut by a line that slopes down toward the middle, under the brows."""
    cut = polygon([(-1.4, -0.15), (1.4, 0.75), (1.4, -1.4), (-1.4, -1.4)])
    return u.eyes(k, F, cut=cut)


def ulcior(src, out_path):
    F = frame()
    k = Kit(src, coat="shell")
    u.jug(k, F)
    u.lip(k, F, mouth=EMBER, glow=EMBER)
    fire(k, F)
    u.handle(k, F, bone="body")
    arm(k, F)
    legs(k, F)
    k.paint(lambda P: inside(P[:, 2] - 0.28, 0.06) * 0.3 * inside(np.abs(P[:, 0]) - 0.34, 0.01), u.GLAZE_SHADE,
            on=["belly"])
    u.brushwork(k, F)
    u.roosters(k, F, eps=0.003)
    u.curls(k, F)
    forearm_leaves(k, F)
    brows(k, F)
    k.build(voxel=F.VOXEL, smooth=4, band=0.006, wband=0.05)
    k.eye_states(kiln_eyes(k, F))
    k.export(out_path)


if __name__ == "__main__":
    ulcior(*args())
