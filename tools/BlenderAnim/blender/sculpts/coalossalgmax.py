# Coalossal's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coalossalgmax.py -- <Coalossal-Gmax.glb> <out.glb>
# Grown from coalossal.py (sibling: its faceted stones, its eye and its glowing jaw) and rolycoly.py (the heap of
# coals over a glowing core).
#
# The design, from the two pictures (they overrule the game's older sculpt, which had the face low in the chest): a
# volcano that walks. Largest mass first: a great barrel of grey stone, as wide as half the height, built of
# upright basalt columns with orange lava glowing in the slits between some of them; out of its top a cone of dark
# red rock seamed with red-hot lava rising to two peaks, a little over half the height; on the cone's front, high
# up, Coalossal's own head, a small faceted block nearly all glowing jaw, its slanting white eyes under heavy brows;
# the right arm (+X) a great fist of boulders held up at the shoulder, small spikes over it; the left arm a small
# fist low at the side; a long spike of rock rising behind the right shoulder to the cone's height and two short ones
# behind the left; short legs, wide clawed feet. Crimson clouds about the peaks.
# The skeleton: body (0, 0, 0.45), arms (+-0.19, 0, 0.58), head (0, 0.02, 0.688), legs (+-0.1, 0, 0.24).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, hull, slab, srgb, unit, eye_look, polygon, args, sibling, axes, max_clouds, MAX_RED)

co = sibling("coalossal_first")
ro = co.ro
rg = co.rg

GREY, GREY_LT, GREY_DK = "#55535A", "#68666E", "#3E3C42"
ROCK, ROCK_DK, ROCK_LT, ROCK_RED = "#3A2226", "#2C1C20", "#4A2A2E", "#5E2228"
LAVA_CORE, LAVA_GLOW = "#7A1C1E", "#9E2020"
SLIT, SLIT_GLOW = "#FF8A22", "#FF7A1E"
EYE_INK = co.EYE_INK

BARREL_C, BARREL_R = np.array([0.0, 0.02, 0.37]), np.array([0.34, 0.3, 0.29])
CONE_BASE, CONE_R, APEX = np.array([0.0, 0.03, 0.56]), 0.31, np.array([-0.03, 0.03, 1.17])
PEAK2 = np.array([0.075, 0.05, 1.09])

HEAD_C, HEAD_R = np.array([-0.035, -0.235, 0.85]), (0.12, 0.105, 0.098)
FRONT_N, FRONT_D = unit(-0.16, -1, 0.05), 0.86
FACE_HALF = (0.1, 0.082)
EYE_OFF = np.array([0.046, 0.0, 0.044])
EYE_HALF = (0.033, 0.024)
JAW_OFF = np.array([0.0, 0.0, -0.022])
JAW_HALF = (0.082, 0.046)


def stone(c, r, seed):
    return co.stone(c, r, seed)


def column(lot, foot, top, half, seed, colour):
    """An upright basalt column: a hexagonal prism from foot to top, its top bevelled."""
    rs = np.random.RandomState(seed)
    d = unit(*(np.array(top) - np.array(foot)))
    a, b = axes(d)
    pts = []
    turn = rs.rand() * 60
    for t, k in ((0.0, 1.0), (0.88, 1.0), (1.0, 0.7)):
        c = np.array(foot) * (1 - t) + np.array(top) * t
        for i in range(6):
            th = math.radians(turn + 60 * i)
            pts.append(c + half * k * (math.cos(th) * a + math.sin(th) * b))
    lot.put(hull(pts), colour, "body")


def barrel(lot):
    lot.put(stone(BARREL_C, BARREL_R, 41), GREY, "body")
    lot.put(stone(BARREL_C + (0, 0, 0.16), BARREL_R * (0.88, 0.86, 0.6), 42), GREY, "body")
    # the columns standing round it, the front ones longer, some running up into the cone's foot
    rs = np.random.RandomState(5)
    n = 22
    for i in range(n):
        th = 2 * math.pi * (i + 0.5 * rs.rand()) / n
        cx, cy = math.cos(th), math.sin(th)
        r = 1.0 / math.sqrt((cx / BARREL_R[0]) ** 2 + (cy / BARREL_R[1]) ** 2)
        lo = 0.12 + 0.06 * rs.rand()
        hi = 0.5 + 0.12 * rs.rand() + (0.06 if cy < -0.3 and i % 3 == 0 else 0)
        rad = r * 0.9
        foot = (cx * rad * 0.92, cy * rad * 0.92 + BARREL_C[1], lo)
        top = (cx * rad * 0.97, cy * rad * 0.97 + BARREL_C[1], hi)
        col = (GREY_LT, GREY, GREY_DK)[i % 3]
        column(lot, foot, top, 0.055 + 0.015 * rs.rand(), 100 + i, col)


def slits(lot):
    """Lava glowing in the slits between the front columns: three short ones low on the front-left, a long one
    high on the front-right, and two on the back."""
    for (th, z0, z1, w) in ((-112, 0.26, 0.36, 0.022), (-100, 0.24, 0.37, 0.024), (-88, 0.27, 0.35, 0.02),
                            (-55, 0.36, 0.52, 0.026), (-140, 0.32, 0.42, 0.02), (40, 0.3, 0.44, 0.024),
                            (130, 0.28, 0.4, 0.022)):
        t = math.radians(th)
        cx, cy = math.cos(t), math.sin(t)
        r = 1.0 / math.sqrt((cx / BARREL_R[0]) ** 2 + (cy / BARREL_R[1]) ** 2) * 1.0
        n = unit(cx / BARREL_R[0] ** 2, cy / BARREL_R[1] ** 2, 0)
        side = np.array([-n[1], n[0], 0])
        base = np.array([cx * r, cy * r + BARREL_C[1], 0])
        pts = []
        for z, k in ((z0, 0.45), ((z0 + z1) / 2, 1.0), (z1, 0.45)):
            for s_ in (1, -1):
                for dn in (0.012, -0.03):
                    pts.append(base + (0, 0, z) + side * s_ * w * k + n * dn)
        lot.put(hull(pts), SLIT, "body", SLIT_GLOW)


def legs(lot):
    for s, bone in ((1, "legR"), (-1, "legL")):
        lot.put(stone((s * 0.17, -0.0, 0.17), (0.14, 0.14, 0.13), 11 + (s > 0)), GREY, bone)
        lot.put(rg.chunk((s * 0.18, -0.04, 0.045), (0.11, 0.125, 0.045), 31 + (s > 0), n=6, squash_bottom=0.0),
                GREY_DK, bone)
        for dx in (-0.06, 0.0, 0.06):
            b = np.array([s * 0.18 + dx, -0.155, 0.026])
            lot.put(hull([b + (-0.026, 0.035, -0.026), b + (0.026, 0.035, -0.026), b + (-0.024, 0.035, 0.026),
                          b + (0.024, 0.035, 0.026), b + (0.0, -0.04, -0.016), b + (0.0, -0.024, 0.01)]),
                    GREY_LT, bone)


def spike(lot, b0, b1, hw, seed, colour, bone):
    rs = np.random.RandomState(seed)
    b0, b1 = np.array(b0, float), np.array(b1, float)
    a, b = axes(b1 - b0)
    pts = []
    for t, k in ((0.0, 1.0), (0.45, 0.78), (0.82, 0.42)):
        c = b0 * (1 - t) + b1 * t
        for i in range(5):
            th = 2 * math.pi * i / 5 + 0.4 * t
            pts.append(c + hw * k * (0.85 + 0.3 * rs.rand()) * (math.cos(th) * a + math.sin(th) * b))
    pts.append(b1)
    lot.put(hull(pts), colour, bone)


def arms(lot):
    # the right arm: a great fist of boulders held up beside the cone, forward of the shoulder
    lot.put(stone((0.27, 0.0, 0.64), (0.11, 0.1, 0.1), 51), GREY, "armR")
    lot.put(stone((0.35, -0.04, 0.6), (0.09, 0.09, 0.09), 53), GREY_DK, "armR")
    fist = np.array([0.4, -0.12, 0.64])
    lot.put(stone(fist, (0.1, 0.095, 0.105), 55), GREY, "armR")
    for j, (dx, dz) in enumerate(((-0.05, 0.05), (0.0, 0.07), (0.05, 0.045), (0.0, 0.0))):
        lot.put(stone(fist + (dx * 0.9, -0.085, dz - 0.03), (0.042, 0.04, 0.045), 60 + j), GREY_LT, "armR")
    lot.put(stone(fist + (-0.07, -0.05, -0.06), (0.04, 0.045, 0.04), 66), GREY_DK, "armR")
    for j, (o, t) in enumerate((((0.28, 0.05, 0.72), (0.36, 0.1, 0.86)), ((0.36, 0.02, 0.68), (0.47, 0.04, 0.78)),
                                ((0.22, 0.1, 0.72), (0.26, 0.16, 0.84)))):
        spike(lot, o, t, 0.026, 80 + j, GREY_DK, "armR")
    # the left arm: a small fist low at the side
    lot.put(stone((-0.3, -0.02, 0.5), (0.085, 0.08, 0.08), 52), GREY, "armL")
    fl = np.array([-0.38, -0.08, 0.43])
    lot.put(stone(fl, (0.07, 0.068, 0.07), 56), GREY_LT, "armL")
    for j, dx in enumerate((-0.03, 0.0, 0.03)):
        lot.put(stone(fl + (dx, -0.06, 0.005 * j), (0.026, 0.026, 0.028), 70 + j), GREY_DK, "armL")


def cone(k, lot):
    ro.heap(k, lot, CONE_BASE, CONE_R, APEX, 120, 0.05, 31, "head",
            coals=(ROCK, ROCK_DK, ROCK_RED, ROCK_LT), fat=1.05, shrink=0.55, core=LAVA_CORE, glow=LAVA_GLOW,
            clear=((-0.16, -1, 0), 34, 0.62))
    # the second, lower peak beside the first, and lava glowing in specks over the cone
    spike(lot, (0.05, 0.05, 0.8), PEAK2, 0.075, 3, ROCK_DK, "head")
    rs = np.random.RandomState(9)
    for i in range(16):
        t = 0.08 + 0.7 * rs.rand()
        th = rs.rand() * 2 * math.pi
        if math.cos(th - math.radians(-99)) > 0.85 and t < 0.65:
            continue
        r = CONE_R * (1 - t) ** 1.05 * 1.02 + 0.03
        c = CONE_BASE * (1 - t) + APEX * t + r * np.array([math.cos(th), math.sin(th), 0])
        n = unit(math.cos(th), math.sin(th), 0.45)
        lot.put(ro.plate(c, n, 0.016 + 0.01 * rs.rand(), 0.008, rs.rand() * 60), SLIT, "head", SLIT_GLOW)


def back_spikes(lot):
    # the long spike out of the back behind the right shoulder, and two short ones behind the left
    spike(lot, (0.12, 0.16, 0.6), (0.28, 0.27, 1.13), 0.065, 7, GREY_DK, "body")
    spike(lot, (-0.18, 0.14, 0.64), (-0.36, 0.2, 0.73), 0.03, 8, GREY_DK, "body")
    spike(lot, (-0.15, 0.1, 0.72), (-0.31, 0.16, 0.84), 0.026, 9, GREY_DK, "body")


def head(k, lot):
    planes = rg.ball_planes(71, jitter=0.035, turn=(9, 27, 14), keep_off=(FRONT_N, 34))
    planes.append((FRONT_N, FRONT_D))
    lot.put(rg.stone(HEAD_C, HEAD_R, planes), GREY, "head")
    sc, sn = rg.plane_world(HEAD_C, HEAD_R, FRONT_N, FRONT_D)
    up = np.array([0, 0, 1.0]) - sn * sn[2]; up /= np.linalg.norm(up)
    ex = np.cross(up, sn)
    for s in (1, -1):
        # the brow: a heavy block over the eye, sloping down to the nose
        e = sc + ex * s * EYE_OFF[0] + up * (EYE_OFF[2] + 0.032) - sn * 0.004
        lot.put(hull([e + ex * s * 0.042 + up * 0.016 + sn * 0.0, e + ex * s * 0.042 + up * 0.016 - sn * 0.03,
                      e + ex * s * 0.042 - up * 0.004 + sn * 0.012, e - ex * s * 0.036 - up * 0.006 - sn * 0.03,
                      e - ex * s * 0.036 - up * 0.022 + sn * 0.014, e - ex * s * 0.036 + up * 0.0 + sn * 0.012,
                      e + ex * s * 0.042 + up * 0.008 - sn * 0.03 + sn * 0.0, e - ex * s * 0.036 - up * 0.02 - sn * 0.03]),
                GREY_DK, "head")
    return sc, sn, up, ex


def clouds(k):
    for i, sh in enumerate(max_clouds(APEX + (0.02, 0.0, -0.1), 0.18, 0.052, n=3, arc=270, turn=35, rise=0.25)):
        k.add(f"maxcloud{i}", sh, MAX_RED, "head", fuse=False, glow=MAX_RED)


def coalossalgmax(src, out):
    k = Kit(src, coat="shell")
    lot = ro.Lot()
    legs(lot)
    barrel(lot)
    slits(lot)
    arms(lot)
    back_spikes(lot)
    cone(k, lot)
    sc, sn, up, ex = head(k, lot)
    lot.flush(k, "coal")
    clouds(k)
    # a thin fused plate on the face's facet for the eyes and the jaw
    outline = [(FACE_HALF[0] * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.25,
                FACE_HALF[1] * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.25)
               for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    k.add("face", slab(outline, sc - sn * 0.004, ex, up, 0.012), GREY, "head", surface="shell")
    front = sc + sn * 0.002
    jc = front + ex * JAW_OFF[0] + up * JAW_OFF[2]
    k.decal(jc, sn, JAW_HALF, co.jaw, up=up, eps=0.002, rings=14, segs=64)
    for j, du in enumerate((-0.56, -0.19, 0.19, 0.56)):
        tc = jc + ex * du * JAW_HALF[0] + up * 0.6 * JAW_HALF[1]
        k.decal(tc, sn, (0.015, 0.019), GREY, up=up, eps=0.0035, rings=6, segs=24,
                outline=polygon([(-1, 1), (1, 1), (0, -1)]))
    for j, du in enumerate((-0.38, 0.0, 0.38)):
        tc = jc + ex * du * JAW_HALF[0] - up * 0.62 * JAW_HALF[1]
        k.decal(tc, sn, (0.013, 0.015), GREY, up=up, eps=0.0035, rings=6, segs=24,
                outline=polygon([(-1, -1), (1, -1), (0, 1)]))
    k.build(voxel=0.004, smooth=2)

    def lay(state):
        look = eye_look(state, co.eye_open, srgb(GREY), srgb(EYE_INK))
        for s in (1, -1):
            c = front + ex * s * EYE_OFF[0] + up * EYE_OFF[2]
            if s > 0:
                k.decal(c, sn, EYE_HALF, look, up=up, eps=0.0022, rings=20, segs=56, outline=polygon(co.EYE_PTS))
            else:
                k.decal(c, sn, EYE_HALF, lambda u, v: look(-u, v), up=up, eps=0.0022, rings=20, segs=56,
                        outline=polygon([(-a, b) for a, b in co.EYE_PTS]))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    src, out = args()
    coalossalgmax(src, out)
