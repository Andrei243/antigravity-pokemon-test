# Ulcel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ulcel.py -- <the export's Ulcel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10207-Ulcel.jpg) and brief (CP-dex-4b-towns-more,
# 207): a small round clay jug glazed cream, a narrow neck flaring to a rolled lip with a taupe mouth inside it, one
# curved handle on its right from under the lip to the shoulder, two small dark dot eyes on the neck just under the
# lip, brown and green brushwork round its belly (brown curls on a brown wave, green leaf strokes, a dot) and a little
# rooster on the front, two stubby brown clay feet under it.
# Reference ratios (the picture): the belly 0.73 of the height wide and 0.66 tall; the neck at its narrowest 0.27 of
# the height across, the lip 0.40; the handle reaching 0.39 of the height out from the middle; the rooster 0.17 of
# the height across; the feet showing 0.07 of the height.
#
# Written to be grown from (ulcior.py imports it with sibling("ulcel")): the frame is a namespace, and the jug, the
# lip, a handle, the brushwork, a rooster and the eyes are functions of it; the build is under __main__.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, eye_look, args, outward, polygon

# --- the line's colours (sampled from the pictures) ----------------------------------------------------------------
GLAZE, GLAZE_SHADE = "#EFE4CC", "#D9C9A8"
CLAY, CLAY_DARK = "#B07A55", "#8E5E40"
BROWN, GREEN = "#9A5A36", "#6E9A52"
MOUTH = "#B49C82"
ROOSTER, COMB, TAIL, BEAK = srgb("#9C5E3C"), srgb("#C8452E"), srgb("#4F8A44"), srgb("#E0A83C")
LEGS = srgb("#4A3426")
EYE_INK, GLINT = srgb("#2A1E16"), srgb("#FFFFFF")
SHUT_LINE = srgb("#5A4232")


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r, unturned) along the direction d from its centre, and its normal."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def round_dir(theta, elev=0.0):
    """A direction round the jug's upright axis: theta 0 is the front (-Y), toward +X as it grows."""
    return (math.sin(theta) * math.cos(elev), -math.cos(theta) * math.cos(elev), math.sin(elev))


def frame():
    """Ulcel's frame (joints: body (0, 0, 0.18), head (0, 0, 0.28), tail (0.12, 0.04, 0.25), legs (+-0.07, -0.01,
    0.07))."""
    F = SimpleNamespace()
    F.BODY, F.BODY_R = np.array([0.0, 0.0, 0.168]), np.array([0.144, 0.137, 0.132])
    F.NECK = [(0, 0, 0.255), (0, 0, 0.3), (0, 0, 0.33)]
    F.NECK_R = [0.088, 0.056, 0.052]
    F.LIP_Z, F.LIP_R = 0.352, 0.078                 # the lip's foot on the neck and its outer radius
    F.LIP_H = 0.043
    F.HANDLE = [(0.04, 0.03, 0.338), (0.115, 0.035, 0.35), (0.185, 0.04, 0.3), (0.188, 0.04, 0.235),
                (0.13, 0.035, 0.195)]
    F.HANDLE_R = 0.0175
    F.LEG_X, F.LEG_Y = 0.07, -0.02
    F.FOOT_R = (0.042, 0.056, 0.032)
    F.EYE_C, F.EYE_CR = np.array([0, 0, 0.333]), np.array([0.052, 0.052, 0.05])
    F.EYE_D = unit(0.46, -0.89, 0.0)
    F.EYE_HALF = (0.0125, 0.0135)
    F.BAND_Z, F.BAND_W = 0.135, 0.009            # the brown wave round the belly, its height and half width
    F.ROOSTERS = [(0.3, 0.33, 0.058)]               # (theta, elevation, half size)
    F.CURLS = [(-0.55, 0.3), (0.95, 0.35), (1.75, -0.15), (2.6, 0.3), (-2.6, -0.1), (-1.6, 0.3), (3.14, 0.2)]
    F.VOXEL = 0.0042
    return F


# --- the parts -------------------------------------------------------------------------------------------------------
def jug(k, F, bone_neck="head"):
    """The round belly and the neck rising from it, one fused glazed surface."""
    k.add("belly", ell(F.BODY, F.BODY_R), GLAZE, "body", surface="shell")
    k.add("neck", tube(F.NECK, F.NECK_R, seg=24), GLAZE, bone_neck, surface="shell")


def lip(k, F, mouth=MOUTH, bone="head", glow=None, inside_col=None):
    """The rolled lip, a loose turned piece with a crisp edge, and the mouth's floor just inside it (a cup shows its
    far wall through its opening otherwise)."""
    z, R, h = F.LIP_Z, F.LIP_R, F.LIP_H
    prof = [(0.0, -0.01), (0.66 * R, -0.01), (0.72 * R, 0.25 * h), (0.93 * R, 0.6 * h), (1.0 * R, 0.82 * h),
            (0.96 * R, 1.0 * h), (0.82 * R, 1.0 * h), (0.74 * R, 0.84 * h), (0.0, 0.84 * h)]
    k.add("lip", lathe((0, 0, z), (0, 0, 1.0), prof, seg=48), GLAZE, bone, fuse=False, surface="shell")
    k.add("mouth", lathe((0, 0, z + 0.845 * h), (0, 0, 1.0), [(0.0, 0.0), (0.76 * R, 0.0), (0.76 * R, 0.012 * R * 4),
                                                             (0.0, 0.012 * R * 4)], seg=48),
          mouth, bone, fuse=False, glow=glow, surface="shell")


def handle(k, F, pts=None, r=None, bone="tail", name="handle"):
    """A curved handle, fused into the glaze at both ends with daylight through its loop."""
    pts = F.HANDLE if pts is None else pts
    r = F.HANDLE_R if r is None else r
    k.add(name, tube(pts, [r * 1.15] + [r] * (len(pts) - 2) + [r * 1.2], seg=16), GLAZE, bone, surface="shell")


def feet(k, F):
    """Two stubby brown clay feet under the belly."""
    k.add("shin", ell((F.LEG_X, F.LEG_Y + 0.012, 0.062), (0.034, 0.034, 0.035)), CLAY, "leg{s}", mirror=True,
          surface="shell")
    k.add("foot", ell((F.LEG_X, F.LEG_Y - 0.012, F.FOOT_R[2]), F.FOOT_R, rot=(-6, 0, 0)), CLAY, "leg{s}",
          mirror=True, surface="shell")
    k.paint(lambda P: inside(P[:, 2] - 0.012, 0.004) * inside(np.abs(np.abs(P[:, 0]) - F.LEG_X) - 0.05, 0.004),
            CLAY_DARK, on=["foot"])


def brushwork(k, F, c=None, r=None, on=("belly",)):
    """The glaze's brushwork round the belly: a brown wave all round, green leaf strokes over and under it, and a
    brown dot under the rooster."""
    c = F.BODY if c is None else c
    r = F.BODY_R if r is None else r
    zc, w = F.BAND_Z, F.BAND_W
    def ang(P):
        return np.arctan2(P[:, 0] - c[0], -(P[:, 1] - c[1]))
    def wave(P):
        th = ang(P)
        z = zc + 0.18 * r[2] * np.sin(3 * th - 2.47) + 0.05 * r[2] * np.sin(7 * th)
        return inside(np.abs(P[:, 2] - z) - w, 0.0025)
    k.paint(wave, BROWN, on=list(on))
    def leaves(P):
        th = ang(P)
        m = np.zeros(len(P))
        for j in range(10):
            a = -math.pi + (j + 0.5) * 2 * math.pi / 10
            up = 1 if j % 2 else -1
            zl = zc + up * 0.36 * r[2] + 0.18 * r[2] * math.sin(3 * a - 2.47)
            dt = np.angle(np.exp(1j * (th - a))) * r[0]
            tilt = 0.6 * up
            du = dt * math.cos(tilt) + (P[:, 2] - zl) * math.sin(tilt)
            dv = -dt * math.sin(tilt) + (P[:, 2] - zl) * math.cos(tilt)
            m = np.maximum(m, inside(np.hypot(du / (0.26 * r[0]), dv / (0.06 * r[0])) - 1, 0.03))
        return m
    k.paint(leaves, GREEN, on=list(on))
    def dot(P):
        th = F.ROOSTERS[0][0]
        p, _ = on_ell(c, r, round_dir(th, -0.72))
        return inside(np.linalg.norm(P - p, axis=1) - 0.06 * r[0], 0.003)
    k.paint(dot, BROWN, on=list(on))


def curl_look(u, v):
    """A brown curl: an open ring round a small dot, with a tail stroke out of it."""
    G = np.tile(srgb(GLAZE), (len(u), 1))
    rr = np.hypot(u, v); a = np.arctan2(v, u)
    ring = (np.abs(rr - 0.58) < 0.17) & ~((a > -1.9) & (a < -0.9))
    G[ring] = srgb(BROWN)
    G[rr < 0.2] = srgb(BROWN)
    return G


def curls(k, F, c=None, r=None, half=None):
    """The brown curls of the brushwork, a patch each on the belly, set on the wave all round."""
    c = F.BODY if c is None else c
    r = F.BODY_R if r is None else r
    half = 0.19 * r[0] if half is None else half
    for th, el in F.CURLS:
        p, n = on_ell(c, r, round_dir(th, el))
        k.decal(p, n, (half, half), curl_look, outline=lambda th: 0.78, eps=0.0014 * r[0] / 0.144, rings=14, segs=48)


def rooster_look(u, v):
    """A little rooster facing left: a brown body, a head with a red comb and a yellow beak, a green tail fanned
    up behind it, two dark legs."""
    col = np.tile(srgb(GLAZE), (len(u), 1))
    body = ((u - 0.02) / 0.5) ** 2 + ((v + 0.08) / 0.34) ** 2 < 1
    neck = ((u + 0.32) / 0.17) ** 2 + ((v - 0.2) / 0.28) ** 2 < 1
    head = np.hypot(u + 0.36, v - 0.42) < 0.17
    comb = np.hypot(u + 0.36, v - 0.62) < 0.12
    beak = (u < -0.5) & (u > -0.68) & (np.abs(v - 0.42) < 0.06 + (u + 0.5) * 0.3)
    ta = np.arctan2(v - 0.0, u - 0.3); tr = np.hypot(u - 0.3, v - 0.0)
    tail = (tr < 0.62) & (tr > 0.12) & (ta > 0.15) & (ta < 1.55)
    legs = ((np.abs(u + 0.1) < 0.05) | (np.abs(u - 0.12) < 0.05)) & (v < -0.35) & (v > -0.78)
    col[tail] = TAIL
    col[body | neck | head] = ROOSTER
    col[comb] = COMB
    col[beak] = BEAK
    col[legs] = LEGS
    return col


def roosters(k, F, c=None, r=None, eps=0.0016):
    c = F.BODY if c is None else c
    r = F.BODY_R if r is None else r
    for th, el, half in F.ROOSTERS:
        p, n = on_ell(c, r, round_dir(th, el))
        k.decal(p, n, (half, half), rooster_look, eps=eps, rings=22, segs=60)


# --- the eyes ----------------------------------------------------------------------------------------------------
def dot_eye(u, v):
    """A small dark dot eye with a white glint."""
    col = np.tile(EYE_INK, (len(u), 1))
    col[np.hypot(u - 0.28, v - 0.32) < 0.3] = GLINT
    return col


def eyes(k, F, look=dot_eye, cut=None, lid=GLAZE):
    E, N = on_ell(F.EYE_C, F.EYE_CR, F.EYE_D)
    outline = (lambda th: min(1.0, cut(th))) if cut is not None else None
    def lay(state):
        k.decal(E, N, F.EYE_HALF, eye_look(state, look, srgb(lid), SHUT_LINE, line=0.18), eps=0.0012, rings=20,
                segs=56, mirror=True, outline=outline)
    return lay


# --- Ulcel -------------------------------------------------------------------------------------------------------
def ulcel(src, out_path):
    F = frame()
    k = Kit(src, coat="shell")
    jug(k, F)
    lip(k, F)
    handle(k, F)
    feet(k, F)
    # a soft shade under the belly, where the glaze turns under toward the feet
    k.paint(lambda P: inside(P[:, 2] - 0.07, 0.03) * 0.6, GLAZE_SHADE, on=["belly"])
    brushwork(k, F)
    roosters(k, F)
    curls(k, F)
    k.build(voxel=F.VOXEL, smooth=4, band=0.004, wband=0.03)
    k.eye_states(eyes(k, F))
    k.export(out_path)


if __name__ == "__main__":
    ulcel(*args())
