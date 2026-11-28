# Cobzar (No. 10220, Carpathia, Sound/Dark), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/cobzar.py -- <the export's Cobzar.glb> <out.glb>
# Grown from Cobzel's script (sibling("cobzel")): its soundboard, rosette, strings, bridge, staves and pegbox.
# From the picture (docs/art/reference/gemini/carpathia/10220-Cobzar.jpg) and the brief (CP-dex-4b-towns-more.md, 220):
# a lean night musician whose body is a big cobza with a deep pear-shaped back: the lute's pale board on its front
# with the rosette, five strings and the moustache bridge, the ribbed back showing low under a long cape of dark
# indigo velvet that hangs from the shoulders over the back and sides, open at the front, folded, its hem dipping at
# the sides; a high velvet collar standing round the head, open at the front; the head the lute's narrow top, a dark
# band of a mask across it with two pale glinting almond eyes; a low wooden brim over them and the lute's neck rising
# through it as the hat's crown and curling over to -X (the picture's way), pegs out of its sides; long thin brown
# arms out of the cape's opening, long fingers on the strings at chest height (the +X hand over the board's top, the
# -X hand over the rosette); two long legs, knees a little bent, long flat feet.
#
# Reference ratios (picture, 950 px tall): the lute 0.36 of the height tall (built 0.35) and 0.33 wide (built 0.29,
# the cape 0.42: built 0.42); the head and hat with the pegbox 0.30 of the height (built 0.30); the legs showing under
# the lute 0.24 (built 0.23); an eye 0.035 of the height across (built 0.039).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, sheet, outward, srgb, inside, unit, polygon, eye_look, args, sibling

cz = sibling("cobzel")
P = dict(cz.P, wood="#B4783E", stave="#7C4822", board="#DDB97F", ring="#6A3E20", band="#D6B07A", hole="#2E1A10",
         string="#F6F0E2", edge="#5A3620", bridge="#5C3018", peg="#C98E4E")
VELVET, LINING, MASK, LIMB = "#3D3378", "#221C44", "#2A201E", "#8C5A30"
GLINT, PUPIL, PALE = "#E8F2B4", "#1E1A14", "#C9D69C"

HC, HR = (0.0, -0.005, 1.035), (0.08, 0.074, 0.082)


def cloth(k, name, zb, zt, rx, ry, gap, folds, col, bone="body"):
    """A cape or a collar: a sheet round the body from behind, open at the front by gap(v) degrees each side."""
    def at(u, v):
        g = np.radians(gap(v))
        th = (u * 2 - 1) * (math.pi - g)                 # 0 at the back (+Y), +-(180 - gap) at the front edges
        z = zb(th) + v * (zt - zb(th))
        f = 1 + folds(v) * np.sin(6 * th + 0.4)
        return np.stack([rx(v) * f * np.sin(th), ry(v) * f * np.cos(th), z], axis=-1)
    k.add(name, outward(sheet(at, 72, 26, 0.012)), col, bone, fuse=False, surface="cloth")


def drape(v, hem, shoulder, neck):
    """A cape's radius up its height: from the hem to the shoulders (v 0.85), then over them in to the neck."""
    v = np.asarray(v, float)
    low = hem + (shoulder - hem) * np.clip(v / 0.85, 0, 1)
    t = np.clip((v - 0.85) / 0.15, 0, 1)
    return np.where(v < 0.85, low, shoulder + (neck - shoulder) * np.sin(t * math.pi / 2) ** 1.5)


def coat(k):
    # the cape, outside and lining, hanging from the shoulders to the hem, dipping at the sides
    zb = lambda th: 0.245 - 0.065 * np.sin(th) ** 2 - 0.03 * np.abs(np.sin(3 * th)) ** 3
    gap = lambda v: 70 - 16 * v
    folds = lambda v: 0.015 + 0.05 * (1 - v)
    cloth(k, "cape", zb, 0.95, lambda v: drape(v, 0.272, 0.19, 0.082), lambda v: drape(v, 0.252, 0.165, 0.072), gap,
          folds, VELVET)
    cloth(k, "capelining", lambda th: zb(th) + 0.004, 0.94, lambda v: drape(v, 0.26, 0.178, 0.07),
          lambda v: drape(v, 0.24, 0.153, 0.06),
          gap, folds, LINING)
    # the high collar standing round the head, flaring, open at the front
    cloth(k, "collar", lambda th: 0.86 + 0 * th, 1.055, lambda v: 0.08 + 0.085 * v ** 1.2,
          lambda v: 0.075 + 0.07 * v ** 1.2, lambda v: 44 - 0 * v, lambda v: 0.0, VELVET, "head")
    cloth(k, "collarlining", lambda th: 0.862 + 0 * th, 1.05, lambda v: 0.07 + 0.083 * v ** 1.2,
          lambda v: 0.065 + 0.068 * v ** 1.2, lambda v: 44.5 - 0 * v, lambda v: 0.0, LINING, "head")


def limbs(k):
    for sx in (1, -1):
        s = "R" if sx > 0 else "L"
        if sx > 0:
            pts, hand = [(0.12, -0.03, 0.84), (0.165, -0.1, 0.8), (0.13, -0.15, 0.775), (0.085, -0.13, 0.775)], \
                (0.065, -0.128, 0.772)
            fingers = [((0.05, -0.13, 0.785), (0.01, -0.118, 0.76)), ((0.05, -0.135, 0.77), (0.012, -0.12, 0.735)),
                       ((0.052, -0.135, 0.756), (0.022, -0.118, 0.715))]
        else:
            pts, hand = [(-0.12, -0.03, 0.84), (-0.17, -0.11, 0.72), (-0.12, -0.155, 0.66), (-0.075, -0.135, 0.645)], \
                (-0.055, -0.13, 0.642)
            fingers = [((-0.04, -0.134, 0.655), (0.004, -0.122, 0.64)), ((-0.04, -0.138, 0.64), (0.004, -0.123, 0.618)),
                       ((-0.042, -0.135, 0.626), (-0.004, -0.12, 0.6))]
        # the lute stands 0.03 further forward than these were first laid for: the hands come forward with it
        fwd = np.array((0, -0.04, 0))
        pts = [np.array(pts[0]), np.array(pts[1]) + fwd * 0.5, np.array(pts[2]) + fwd, np.array(pts[3]) + fwd]
        hand = np.array(hand) + fwd
        fingers = [(np.array(a) + fwd, np.array(b) + fwd) for a, b in fingers]
        k.add(f"arm{s}", tube(pts,[0.026, 0.023, 0.021, 0.02]), LIMB, f"arm{s}", surface="shell")
        k.add(f"hand{s}", ell(hand, (0.022, 0.014, 0.022), sub=3), LIMB, f"arm{s}", fuse=False, surface="shell")
        for i, (a, b) in enumerate(fingers):
            k.add(f"finger{s}{i}", outward(tube([a, b], [0.0105, 0.0085], seg=12)), LIMB, f"arm{s}", fuse=False,
                  surface="shell")
        bone = f"leg{s}"
        k.add(f"leg{s}", tube([(sx * 0.06, 0, 0.5), (sx * 0.075, -0.03, 0.36), (sx * 0.092, -0.05, 0.24),
                               (sx * 0.105, -0.025, 0.12), (sx * 0.112, -0.01, 0.05)], [0.037, 0.034, 0.03, 0.027, 0.025]),
              LIMB, bone, surface="shell")
        k.add(f"foot{s}", ell((sx * 0.116, -0.052, 0.022), (0.034, 0.074, 0.022)), LIMB, bone, surface="shell")


ALMOND = [(1.0, 0.12), (0.62, 0.72), (0.0, 0.92), (-0.66, 0.58), (-1.0, -0.12), (-0.52, -0.72), (0.18, -0.85),
          (0.7, -0.5)]


def eyes(k, state):
    def opened(u, v):
        return np.tile(srgb(GLINT), (len(u), 1))
    for sx in (1, -1):
        cen = cz.on_ell(HC, HR, (sx * 0.034 / HR[0], -1.0, (1.04 - HC[2]) / HR[2]))
        n = unit(sx * 0.4, -1, 0.0)
        outline = polygon(ALMOND) if sx > 0 else polygon([(-a, b) for a, b in ALMOND])
        look = eye_look(state, opened, srgb(MASK), srgb(PALE), line=0.18)
        lk = look if sx > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
        k.decal(cen, n, (0.026, 0.0145), lk, up=(0, 0, 1), eps=0.0026, outline=outline, rings=20, segs=56,
                surface="shell")
        if state in ("Open", "Fierce"):
            dz = -0.0035 if state == "Fierce" else 0.0
            pc = cz.on_ell(HC, HR, (sx * 0.031 / HR[0], -1.0, (1.039 + dz - HC[2]) / HR[2]))
            k.decal(pc, n, (0.0068, 0.0075), PUPIL, up=(0, 0, 1), eps=0.0042, rings=8, segs=40, surface="shell")


def body(k):
    flat = lambda V: V * np.where(V[:, 1:2] < 0, np.array([[1, 0.85, 1]]), 1.0)
    k.add("bulb", ell((0, -0.02, 0.55), (0.195, 0.165, 0.235), deform=flat), P["wood"], "body", surface="shell")
    k.add("upper", ell((0, -0.01, 0.78), (0.105, 0.09, 0.11)), P["wood"], "body", surface="shell")
    k.add("neck", tube([(0, 0, 0.82), (0, 0, 0.9), (0, -0.003, 0.97)], [0.06, 0.055, 0.058]), P["wood"], "head",
          surface="shell")
    k.add("head", ell(HC, HR), P["wood"], "head", surface="shell")
    # the hat's crown, the lute's neck rising through it and curling over to -X, its pegs
    k.add("crown", tube([(0, 0.012, 1.085), (0, 0.016, 1.14), (0, 0.02, 1.2)], [0.062, 0.045, 0.031]), P["wood"],
          "head", surface="shell")
    cz.pegbox(k, P, [(0, 0.02, 1.19), (-0.004, 0.03, 1.24), (-0.02, 0.04, 1.288), (-0.05, 0.045, 1.318),
                     (-0.085, 0.045, 1.314), (-0.102, 0.04, 1.29), (-0.094, 0.035, 1.268)],
              [0.031, 0.028, 0.026, 0.025, 0.024, 0.021, 0.017],
              [((0.02, 0.03, 1.225), (1, 0, 0.1)), ((0.018, 0.036, 1.262), (1, 0, 0.2)),
               ((-0.026, 0.03, 1.21), (-1, 0, -0.05)), ((-0.02, 0.034, 1.245), (-1, 0, 0.1))], "head", peg=1.35)
    # the low brim, a little lower toward +X as the picture tilts it, raised a hair at the front so the eyes show
    k.add("brim", lathe((0, 0.018, 1.095), unit(0.16, 0.05, 1),
                        [(0, 0.006), (0.07, 0.008), (0.142, -0.004), (0.147, -0.014), (0.07, -0.006), (0, -0.008)],
                        seg=56), P["wood"], "head", fuse=False, surface="shell")
    # the dark mask across the face
    def mask(Q):
        x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        return inside(np.abs(z - 1.04) - 0.024, 0.003) * inside(np.abs(x) - 0.1, 0.004) * inside(y + 0.01, 0.006)
    k.paint(mask, MASK, on=["head"])
    # the instrument on the front, the staves low behind
    on = ["bulb", "upper"]
    cz.soundboard(k, P, 0.0, 0.6, 0.132, 0.175, 0.775, 1.0, on)
    cz.staves(k, P, 0.0, 0.3, 0.8, 0.3, 0.005, on)
    n = unit(0, -1, 0.15)
    cz.rosette(k, P, (0, -0.1, 0.66), n, 0.046, 0.0026)
    cz.strings(k, P, (-0.032, -0.016, 0.0, 0.016, 0.032), 0.6225, 0.1525, -0.1, unit(0, -1, 0.08), 0.0048, 0.0038)
    cz.bridge(k, P, (0, -0.099, 0.47), unit(0, -1, 0.3), (0.072, 0.019), 0.005)
    coat(k)
    limbs(k)


def cobzar(src, out):
    k = Kit(src, coat="shell")
    body(k)
    k.build(voxel=0.0068, smooth=4, band=0.007, wband=0.05)
    k.eye_states(lambda st: eyes(k, st))
    k.export(out)


if __name__ == "__main__":
    cobzar(*args())
