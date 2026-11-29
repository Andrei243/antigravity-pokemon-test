# Gigantamax Butterfree sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/butterfreegmax.py -- <the export's Butterfree-Gmax.glb> <out.glb>
#
# The design, from the two pictures: Butterfree's own small body, round purple head, red eyes, blue snout, hands and
# legs, under wings grown some three times its own: largest first, the upper pair tall and broad, rounded at their
# tips, which stand up and out; the lower pair half their size, rounded, hanging down and out. Each wing is mint green
# with a yellow-green light toward its top, rimmed in a thin pinkish red, with white cells fanning from its root,
# blushed pink at the root and parted by thin dark veins, rounded at their outer ends where the green shows between
# them, and white flecks along the green margin. A white ruff at the neck, pale curled feelers, the wisps of red cloud
# about the head.
#
# Copied from butterfree.py (which builds as it is read): its body, head, snout, fangs, arms, hands, legs and eyes,
# moved up to the form's joints (its skeleton is Butterfree's raised by 0.136); the wings are the form's own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, eye_look, slab, hull, args, max_cloud, MAX_RED

PURPLE, BLUE, INKC, WHITE, FANG = "#5A5090", "#5CC4DC", "#24222C", "#F4F4F6", "#FAFAFA"
GREEN, LIGHT, RIM, VEINC, BLUSH = "#74C49C", "#B6DA8E", "#D8405E", "#3C3C4A", "#F4D2DA"
FEELER = "#9ECFCA"
DZ = np.array([0, 0, 0.136])                      # the form's joints over Butterfree's


def body(k):
    """Butterfree's body as its script builds it, at its own heights (moved up as a whole before the build)."""
    BC = np.array([0.0, 0.0, 0.255])
    k.add("body", ell(BC, (0.066, 0.062, 0.07)), PURPLE, "body")
    k.add("head", ell(H0, (HR, HR * 0.94, HR * 0.96)), PURPLE, "head")
    k.add("neck", ell((0, -0.006, 0.322), (0.048, 0.044, 0.03)), PURPLE, "body")
    k.add("snout", ell((0.0, -0.083, 0.352), (0.026, 0.017, 0.019)), BLUE, "head")
    for s in (1, -1):
        x = 0.011 * s
        k.add(f"fang{'R' if s > 0 else 'L'}", hull([(x - 0.006, -0.09, 0.338), (x + 0.006, -0.09, 0.338), (x, -0.08, 0.338),
                                                      (x, -0.094, 0.324)]), FANG, "head", fuse=False, surface="shell")
    k.add("arm", tube([(0.05, -0.03, 0.289), (0.048, -0.055, 0.28), (0.036, -0.072, 0.272)], [0.015, 0.014, 0.013]),
          PURPLE, "arm{s}", mirror=True)
    k.add("hand", ell((0.032, -0.08, 0.27), (0.019, 0.015, 0.017)), BLUE, "arm{s}", mirror=True)
    for j, (dx, dz) in enumerate(((-0.012, 0.012), (-0.016, 0.0), (-0.012, -0.012))):
        k.add(f"finger{j}", ell((0.032 + dx, -0.086, 0.27 + dz), (0.008, 0.008, 0.008)), BLUE, "arm{s}", mirror=True)
    k.add("leg", tube([(0.034, -0.02, 0.2), (0.04, -0.032, 0.16), (0.042, -0.04, 0.128)], [0.017, 0.016, 0.015]), BLUE,
          "leg{s}", mirror=True)
    # The feelers, pale now, curled over at their tips
    k.add("feeler", tube([(0.02, -0.02, 0.44), (0.034, -0.03, 0.5), (0.05, -0.034, 0.55), (0.066, -0.03, 0.575),
                          (0.074, -0.022, 0.56)], [0.013, 0.012, 0.012, 0.011, 0.011]), FEELER, "ear{s}", fuse=False,
          mirror=True)
    k.add("club", ell((0.073, -0.022, 0.552), (0.016, 0.016, 0.018)), FEELER, "ear{s}", fuse=False, mirror=True)
    # A white ruff of puffs round the neck, under the head
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        o = np.array([math.sin(a), -math.cos(a), 0])
        k.add(f"ruff{i}", ell(np.array([0, -0.004, 0.318]) + o * 0.058, (0.03, 0.03, 0.022)), WHITE, "body",
              fuse=False)


H0 = np.array([0.0, -0.012, 0.386])          # the head's middle in Butterfree's script
HR = 0.078


# --- the wings ---------------------------------------------------------------------------------------------------
def polar(anchors):
    a = np.array(anchors, float)
    th = np.arange(a[0, 0], a[-1, 0] + 0.5, 1.0)
    R = np.interp(th, a[:, 0], a[:, 1])
    for _ in range(8):
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    return lambda t: np.interp(t, th, R)


UPPER = polar([(-10, 0.32), (0, 0.42), (14, 0.56), (30, 0.74), (44, 0.9), (54, 1.0), (62, 0.98), (70, 0.86),
               (80, 0.62), (88, 0.42), (94, 0.3)])
LOWER = polar([(-100, 0.14), (-90, 0.3), (-76, 0.44), (-60, 0.52), (-44, 0.52), (-28, 0.44), (-14, 0.32),
               (-6, 0.24)])


def ring(R, t0, t1, rin, rout, step=1.5, inner=12.0):
    """An outline between rin(t) and rout(t) from t0 to t1 in the wing's plane."""
    t = np.arange(t0, t1 + 1e-6, step)
    a = np.radians(t)
    ro = rout(t)
    o = np.stack([ro * np.cos(a), ro * np.sin(a)], 1)
    # the inner side at a tenth of the outer's points: crowded there (an arc a few hundredths out), the triangulation
    # gives up and spans the plate with a stray triangle
    ti = np.linspace(t1, t0, max(2, int((t1 - t0) / inner) + 1))
    ai, ri = np.radians(ti), rin(ti)
    i = np.stack([ri * np.cos(ai), ri * np.sin(ai)], 1)
    return np.vstack([o, i])


def cell(t0, t1, rin, rout, gap, n=16):
    """A white cell between two veins, its sides kept gap off each vein whatever the radius."""
    out_ = []
    tt = np.linspace(t0, t1, n)
    for side in (tt, tt[::-1]):
        for t in side:
            r = rout(t) if side is tt else rin(t)
            d = math.degrees(gap / max(r, 1e-3))
            tc = min(max(t, t0 + d), t1 - d)
            out_.append((r * math.cos(math.radians(tc)), r * math.sin(math.radians(tc))))
    keep = [out_[0]]
    for p in out_[1:]:
        if math.dist(p, keep[-1]) > 2e-3:
            keep.append(p)
    return np.array(keep)


def wing(k, name, R, t0, t1, veins, reach, origin, ex, ez, flecks, light=None, turn=0.0):
    """A wing in the plane of ex and ez (angles from ex toward ez), turned in that plane by turn degrees."""
    ex = np.array(ex, float) / np.linalg.norm(ex); ez = np.array(ez, float); ez = ez - ex * (ez @ ex); ez /= np.linalg.norm(ez)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    ex, ez = c * ex + s * ez, -s * ex + c * ez
    f = lambda t: R(t)
    k.add(name + "rim", slab(ring(R, t0, t1, lambda t: 0.0 * t + 0.004, lambda t: R(t) + 0.014), origin, ex, ez, 0.006),
          RIM, "wing{s}", fuse=False, mirror=True)
    k.add(name, slab(ring(R, t0, t1, lambda t: 0.0 * t + 0.002, f), origin, ex, ez, 0.01), GREEN, "wing{s}",
          fuse=False, mirror=True)
    if light:
        a, b = light
        lens = lambda t: np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)) ** 0.8          # meeting the rim at both ends
        k.add(name + "light", slab(ring(R, a, b, lambda t: R(t) - 0.05 - 0.4 * R(t) * lens(t), lambda t: R(t) - 0.05, inner=2.0),
                                   origin, ex, ez, 0.013),
              LIGHT, "wing{s}", fuse=False, mirror=True)
    # The dark veins: a fan under the cells as far as they lie side by side
    k.add(name + "veins", slab(ring(R, veins[0] + 2.5, veins[-1] - 2.5, lambda t: 0.0 * t + 0.025, lambda t: R(t) * reach * 0.66),
                               origin, ex, ez, 0.015), VEINC, "wing{s}", fuse=False, mirror=True)
    for i, (a, b) in enumerate(zip(veins[:-1], veins[1:])):
        tip = lambda t, a=a, b=b: R(t) * reach * (0.78 + 0.22 * np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)) ** 0.7)
        k.add(f"{name}cell{i}", slab(cell(a, b, lambda t: 0.0 * t + 0.03, tip, 0.006), origin, ex, ez, 0.02), WHITE,
              "wing{s}", fuse=False, mirror=True)
        k.add(f"{name}blush{i}", slab(cell(a, b, lambda t: 0.0 * t + 0.03, lambda t: R(t) * reach * 0.3, 0.007), origin, ex, ez,
                                      0.024), BLUSH, "wing{s}", fuse=False, mirror=True)
    # White flecks along the green margin
    for j, (t, s, w) in enumerate(flecks):
        r = R(t) * s
        c = np.array([r * math.cos(math.radians(t)), r * math.sin(math.radians(t))])
        d = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))])
        q = np.array([-d[1], d[0]])
        pts = [c + d * w * math.cos(u) * 1.4 + q * w * math.sin(u) * 0.8 for u in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        k.add(f"{name}fleck{j}", slab(pts, origin, ex, ez, 0.02), WHITE, "wing{s}", fuse=False, mirror=True)


SWEEP_UP, SWEEP_LO = 24, 36
EXU = (math.cos(math.radians(SWEEP_UP)), math.sin(math.radians(SWEEP_UP)), 0.0)
EXL = (math.cos(math.radians(SWEEP_LO)), math.sin(math.radians(SWEEP_LO)), 0.0)
EZ = (0.0, 0.14, 1.0)
WO = np.array([0.034, 0.036, 0.31]) + DZ


def butterfreegmax(src, out):
    k = Kit(src, coat="fur")
    body(k)
    for p in k.parts:
        p["V"] = p["V"] + DZ
    k.paint(lambda P: inside(P[:, 2] - 0.168 - DZ[2], 0.002) * inside(np.abs(P[:, 0]) - 0.07, 0.002), BLUE)
    k.add("wingroot", ell(np.array([0.03, 0.04, 0.3]) + DZ, (0.02, 0.022, 0.03)), PURPLE, "body", mirror=True)

    wing(k, "upper", UPPER, -10, 94, [-10, 4, 18, 31, 44, 57, 70, 82, 94], 0.7, WO, EXU, EZ,
         [(-4, 0.86, 0.022), (8, 0.88, 0.026), (22, 0.89, 0.028), (36, 0.9, 0.03), (50, 0.9, 0.03), (64, 0.88, 0.028),
          (76, 0.86, 0.024), (88, 0.82, 0.02), (28, 0.78, 0.018), (58, 0.8, 0.02)], light=(36, 90), turn=-8)
    wing(k, "lower", LOWER, -100, -6, [-100, -82, -64, -46, -28, -6], 0.68, WO + np.array([0, 0.016, -0.006]),
         EXL, EZ, [(-86, 0.84, 0.02), (-68, 0.86, 0.024), (-50, 0.86, 0.024), (-32, 0.84, 0.022), (-16, 0.8, 0.018)],
         turn=6)

    H = H0 + DZ
    # Two wisps above and behind the head, between the wings' roots, in open air: none beside the face
    for i, pts in enumerate(([(0.022, 0.09, 0.66), (0.03, 0.12, 0.72), (0.034, 0.16, 0.77), (0.03, 0.2, 0.8)],
                             [(-0.022, 0.12, 0.7), (-0.03, 0.15, 0.76), (-0.034, 0.19, 0.81), (-0.028, 0.23, 0.84)])):
        k.add(f"maxcloud{i}", max_cloud(pts, 0.049), MAX_RED, "head", fuse=False, glow=MAX_RED)

    RED, DEEP, GLINT, LID, INK = srgb("#E0404E"), srgb("#A8222E"), srgb("#FFE6E8"), srgb(PURPLE), srgb("#1C1A24")
    def eye(u, v):
        c = np.tile(RED, (len(u), 1))
        c[(v < -0.25) & (u * u + v * v > 0.35)] = DEEP
        c[((u + 0.25) / 0.24) ** 2 + ((v - 0.38) / 0.18) ** 2 < 1] = GLINT
        c[u * u + v * v > 0.84] = INK
        return c
    de = unit(0.5, -0.8, 0.3)
    def eyes(state):
        k.decal(H + de * HR * 0.96, de, (0.036, 0.042), eye_look(state, eye, LID, INK), eps=0.006, rings=20, segs=56,
                mirror=True)

    k.build(voxel=0.005, smooth=3, band=0.005)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    butterfreegmax(*args())
