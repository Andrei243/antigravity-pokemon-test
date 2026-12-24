# Miraidon's four other modes, one body in four poses, on each mode's own export and skeleton (sculptkit.py):
#   blender --background --factory-startup --python sculpts/miraidonlowpowermode.py -- <Miraidon-Low-Power-Mode.glb> <out.glb>
# The other three modes' scripts call miraidon_mode(src, out, mode) here: "low", "drive", "aquatic", "glide".
#
# Kin of miraidon.py (the Ultimate Mode), whose palette, helmet, eyes, bolts and claws it takes through sibling():
# - Low-Power Mode (no picture; the export, its skeleton and the game's sculptor): the Ultimate Mode crouched small,
#   the lilac trunk swirled with white and banded yellow hunched forward on its hip pods, a short neck bent forward,
#   the head carried low and forward, the bolts laid back, the tail curled short beside it.
# - Drive Mode (the drawing): lying along two great wheels, each a fat lilac tyre swirled white round a glowing yellow
#   hub; a dark violet body with blue lines of light, the arms gripping the front wheel with white claws, the hind
#   legs laid back along the flanks, a tall dark fin on the back, a curling feeler, the helmeted head held forward
#   with two pale antennae swept back from it and its black crest drawn out behind, and a jet of yellow light behind.
# - Aquatic Mode (no picture): the Drive Mode's body laid low on the water, its wheels turned flat as floats.
# - Glide Mode (the drawing): the Drive Mode's body under a great fan of a sail spread from the head, white along its
#   leading edge, pale with a yellow and a lilac band across it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, slab, lathe, ring_band, torus, ribbon, spline, on_ell, inside, unit, srgb,
                       eye_look, sibling, args)

M = sibling("miraidon_first")
VIOLET, DARK, LILAC, SWIRL, BLUE, YELLOW = M.VIOLET, M.DARK, M.LILAC, M.SWIRL, M.BLUE, M.YELLOW
SILVER, HELM, VISOR, CLAW, BOLT, BOLTCORE = M.SILVER, M.HELM, M.VISOR, M.CLAW, M.BOLT, M.BOLTCORE
HR = M.HR
kite, bolt = M.kite, M.bolt
SAIL = "#F6F4EA"
SAIL_LILAC = "#9A94D2"
SAIL_YELLOW = "#F8E27A"
HEAD_OFF = np.array([0.0, -0.105, 0.08])        # the helmet's middle from the head's joint, as in the Ultimate Mode


# --- the head, as the Ultimate Mode's ---------------------------------------------------------------------------------
def head(k, HC, tilt=-12.0, crest=1.0, crest_d=(0, 1, 0.45)):
    k.add("helmet", ell(HC, HR, rot=(tilt, 0, 0)), VISOR, "head")
    k.add("chin", ell(HC + (0, -0.025, -0.068), (0.074, 0.11, 0.05), rot=(tilt + 2, 0, 0)), VISOR, "head")
    k.add("helmback", kite(HC + (0, 0.11, 0.05), crest_d, 0.12 * crest, 0.085, 0.06, up=(1, 0, 0), sink=0.04), HELM,
          "head", fuse=False, surface="metal")
    def dome(P):
        q = P - HC
        return inside(-q[:, 2] + 0.012 + 0.22 * (-q[:, 1]), 0.003)
    k.paint(dome, HELM, on=["helmet"])
    def stripe(P):
        q = P - HC
        return inside(np.abs(q[:, 0]) - 0.016, 0.003) * inside(-q[:, 2] + 0.04 + 0.22 * (-q[:, 1]), 0.003)
    k.paint(stripe, LILAC, on=["helmet"])
    k.paint(lambda P: inside(-(P[:, 1] - HC[1]) + 0.03, 0.006)
            * inside((P[:, 2] - HC[2]) - 0.012 - 0.22 * (HC[1] - P[:, 1]), 0.003), VIOLET, on=["helmet", "chin"])


def eyes(k, state, HC):
    E = on_ell(HC, HR, M.DE)[0] + np.array([0, -0.01, 0.0])
    look = eye_look(state, M.eye_open, M.LID, M.CK, line=0.2)
    m = np.array([-1, 1, 1.0])
    k.decal(E, M.DE, (0.04, 0.03), look, eps=0.002, rings=20, segs=56, outline=M.EYE_OUT)
    k.decal(E * m, M.DE * m, (0.04, 0.03), lambda u, v: look(-u, v), eps=0.002, rings=20, segs=56,
            outline=lambda th: M.EYE_OUT(math.pi - th))


def claws(k, sd, hand, fwd, bone, m):
    """Three great white claws: the two outer long and curved, a short inner one (the Ultimate Mode's)."""
    fwd = np.array(fwd, float)
    for j, (dx, dz, L) in enumerate(((0.03, 0.01, 0.1), (-0.005, 0.02, 0.11), (-0.035, -0.01, 0.07))):
        base = np.array(hand) + (dx, 0, dz)
        d = unit(dx * 2 + fwd[0], fwd[1], fwd[2])
        tip = base + d * L + (0, 0, -0.03)
        pts = np.array([base + (0, 0, 0.018), base - (0, 0, 0.018), base + (0.016, 0, 0), base - (0.016, 0, 0),
                        base + d * L * 0.55 + (0, 0, 0.012), base + d * L * 0.55 - (0, 0, 0.004), tip]) * m
        k.add(f"claw{sd}{j}", hull(list(pts)), CLAW, bone, fuse=False, surface="metal")


def tail_marks(k, TAIL):
    dense = spline(TAIL, per=20)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
    def nearest(P):
        return np.argmin(((P[:, None, :] - dense[None]) ** 2).sum(2), axis=1)
    k.paint(lambda P: inside(dense[nearest(P), 2] - P[:, 2] + 0.004, 0.004), YELLOW, on=["tail"])
    def bands(P):
        t = seg[nearest(P)]
        return ((t > 0.14) & ((t / 0.07) % 1 < 0.28)).astype(float)
    k.paint(bands, SILVER, on=["tail"])


# --- the Low-Power Mode: crouched ------------------------------------------------------------------------------------
LOW_HC = np.array([0.0, -0.16, 0.63]) + HEAD_OFF
LOW_TORSO_C = np.array([0.0, -0.06, 0.47])
LOW_TAIL = np.array([(0, 0.08, 0.33), (0, 0.2, 0.22), (0.05, 0.3, 0.12), (0.11, 0.36, 0.08), (0.17, 0.39, 0.09),
                     (0.22, 0.37, 0.13)])
LOW_NECK = np.array([(0, -0.1, 0.6), (0, -0.16, 0.67), (0, -0.22, 0.7)])


def low_power(k):
    k.add("torso", ell(LOW_TORSO_C, (0.175, 0.155, 0.17), rot=(-25, 0, 0)), LILAC, "body")
    k.add("abdomen", ell((0, 0.0, 0.31), (0.12, 0.11, 0.095)), DARK, "body")
    k.add("neckroot", ell((0, -0.11, 0.6), (0.08, 0.075, 0.065)), VIOLET, "neck")
    def band(P):
        w = 0.04 + 0.02 * np.clip((0.6 - P[:, 2]) / 0.22, 0, 1)
        return inside(np.abs(P[:, 0]) - w, 0.003) * inside(P[:, 1] + 0.1, 0.004) * inside(P[:, 2] - 0.66, 0.004) \
            * inside(0.34 - P[:, 2], 0.004)
    k.paint(band, YELLOW, on=["torso", "neckroot"])
    def swirl(P, z0, slope, w):
        return inside(np.abs(P[:, 2] - (z0 + slope * P[:, 1] + 0.9 * P[:, 0] ** 2)) - w, 0.003) \
            * inside(0.065 - np.abs(P[:, 0]) - (P[:, 1] > -0.06) * 0.2, 0.004)
    for z0, slope in ((0.40, -0.75), (0.53, -0.6)):
        k.paint(lambda P, z0=z0, slope=slope: swirl(P, z0 - 0.034, slope, 0.015), BLUE, on=["torso"])
        k.paint(lambda P, z0=z0, slope=slope: swirl(P, z0, slope, 0.02), SWIRL, on=["torso"])
    k.add("feeler", tube([(0.05, -0.0, 0.63), (0.11, 0.07, 0.63), (0.17, 0.11, 0.58), (0.19, 0.09, 0.51),
                          (0.16, 0.05, 0.48)], [0.03, 0.028, 0.026, 0.025, 0.024]), VIOLET, "neck", mirror=True)
    k.add("backblade", kite((0.08, 0.08, 0.5), (0.45, 0.75, 0.5), 0.15, 0.055, 0.032, up=(0, -0.5, 1)), HELM, "body",
          fuse=False, mirror=True, surface="metal")
    # the hip pods (its wheels, folded) on short legs
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        bone = f"leg{sd}"
        k.add(f"pod{sd}", ell(np.array((0.15, 0.02, 0.24)) * m, (0.105, 0.125, 0.125)), VIOLET, bone)
        k.add(f"hub{sd}", lathe(np.array((0.248, 0.02, 0.24)) * m, (s, 0, 0),
                                [(0, -0.01), (0.037, -0.01), (0.045, 0.004), (0.033, 0.016), (0, 0.016)], seg=36),
              SILVER, bone, fuse=False, surface="metal")
        k.add(f"shin{sd}", tube(np.array([(0.16, 0.06, 0.15), (0.165, 0.05, 0.09), (0.165, 0.03, 0.06)]) * m,
                                [0.044, 0.041, 0.039]), DARK, bone)
        k.add(f"ring{sd}", ring_band(np.array((0.165, 0.048, 0.095)) * m, (0, -0.15, 1), 0.041, 0.022, thick=0.01),
              SILVER, bone, fuse=False, surface="metal")
        k.add(f"foot{sd}", ell(np.array((0.165, -0.03, 0.032)) * m, (0.054, 0.082, 0.032)), SILVER, bone)
        for j, dx in enumerate((-0.03, 0.0, 0.03)):
            k.add(f"toe{sd}{j}", kite(np.array((0.165 + dx, -0.1, 0.03)) * m, np.array((dx * 3, -1, -0.3)) * m, 0.05,
                                      0.03, 0.022), CLAW, bone, fuse=False, surface="metal")
        # the arms, bent, the claws held forward and down before the chest
        bone = f"arm{sd}"
        k.add(f"shoulder{sd}", ell(np.array((0.165, -0.08, 0.53)) * m, (0.068, 0.068, 0.066)), VIOLET, bone)
        k.add(f"upper{sd}", tube(np.array([(0.175, -0.08, 0.52), (0.21, -0.14, 0.43)]) * m, [0.05, 0.045]), VIOLET, bone)
        k.add(f"elbow{sd}", ell(np.array((0.21, -0.145, 0.425)) * m, (0.042, 0.042, 0.042)), SILVER, bone,
              fuse=False, surface="metal")
        k.add(f"fore{sd}", tube(np.array([(0.205, -0.15, 0.42), (0.17, -0.24, 0.37), (0.14, -0.31, 0.35)]) * m,
                                [0.045, 0.045, 0.048]), DARK, bone)
        claws(k, sd, (0.14, -0.34, 0.35), (0, -1, -0.5), bone, m)
    k.add("neck", tube(LOW_NECK, [0.078, 0.068, 0.062]), VIOLET, "neck")
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.022, 0.003)
            * inside(P[:, 1] - np.interp(P[:, 2], LOW_NECK[:, 2], LOW_NECK[:, 1]) + 0.04, 0.004)
            * inside(P[:, 2] - 0.66, 0.004), YELLOW, on=["neck"])
    k.add("tail", tube(LOW_TAIL, [0.07, 0.058, 0.047, 0.038, 0.031, 0.025]), LILAC, "tail")
    tail_marks(k, LOW_TAIL)
    bolt(k, "tailfin", LOW_TAIL[-1] + (-0.01, -0.005, 0.0), (0.7, 0.35, 0.4), (-0.2, 0.75, -0.6), "tail", scale=0.62)
    head(k, LOW_HC)
    # the bolts laid back along the helmet
    bolt(k, "antenna", LOW_HC + (0.07, 0.045, 0.065), (0.45, 0.85, 0.28), (0.3, -0.55, 0.75), "ear{s}", scale=0.95,
         mirror=True)
    return LOW_HC


# --- the riding modes: lying along two wheels ------------------------------------------------------------------------
def wheel(k, name, c, axis, R, r, bone):
    """A fat lilac tyre swirled with white strokes on both faces, open in the middle, its inner rim a band of yellow light."""
    c, axis = np.array(c, float), unit(*axis)
    k.add(name + "tyre", torus(c, axis, R, r, seg=72, rseg=18), LILAC, bone, fuse=False, surface="metal")
    # its hub open, a band of yellow light round the tyre's inner rim
    k.add(name + "hub", torus(c, axis, R - r * 0.92, r * 0.48, seg=72, rseg=14),
          BOLTCORE, bone, fuse=False, glow=BOLTCORE, surface="metal")
    a = np.cross(axis, (0, 0, 1.0)) if abs(axis[2]) < 0.9 else np.array([1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    for side in (1, -1):
        for i in range(7):
            th0 = 2 * math.pi * i / 7 + (0.25 if side < 0 else 0)
            pts = []
            for f in np.linspace(0, 1, 6):
                th = th0 + 0.8 * f
                rho = R + r * (0.62 - 1.15 * f)
                h = math.sqrt(max(r * r - (rho - R) ** 2, 0)) + 0.002
                pts.append(c + rho * (math.cos(th) * a + math.sin(th) * b) + axis * side * h)
            k.add(f"{name}swirl{'p' if side > 0 else 'm'}{i}",
                  ribbon(pts, [0.006, 0.026, 0.03, 0.026, 0.016, 0.004], thick=0.008, face=axis * side), SWIRL, bone,
                  fuse=False, surface="metal")


def riding(k, mode):
    dz = -0.261 if mode == "aquatic" else 0.0
    Z = lambda p: np.array(p, float) + (0, 0, dz)
    # the body, lying along its wheels
    k.add("torso", ell(Z((0, -0.02, 0.42)), (0.13, 0.30, 0.115)), VIOLET, "body")
    k.add("chest", ell(Z((0, -0.17, 0.445)), (0.135, 0.14, 0.125)), VIOLET, "body")
    k.add("belly", ell(Z((0, -0.06, 0.37)), (0.1, 0.2, 0.07)), DARK, "body")
    # lines of blue light along the flanks, a bolt on each haunch
    def flank(P):
        y, z = P[:, 1], P[:, 2] - dz
        zig = 0.425 + 0.03 * np.abs(((y - 0.06) / 0.08) % 2 - 1)
        return inside(np.abs(z - zig) - 0.008, 0.003) * inside(0.075 - np.abs(P[:, 0]), 0.003) \
            * inside(y - 0.32, 0.004) * inside(0.05 - y, 0.004)
    k.paint(flank, BLUE, on=["haunch"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - dz - 0.47) - 0.008, 0.003) * inside(0.1 - np.abs(P[:, 0]), 0.003)
            * inside(P[:, 1] + 0.02, 0.004) * inside(-0.26 - P[:, 1], 0.004), BLUE, on=["chest", "torso"])
    k.add("feeler", tube([Z((0.04, -0.2, 0.53)), Z((0.08, -0.12, 0.61)), Z((0.1, -0.02, 0.63)), Z((0.13, 0.07, 0.63)),
                          Z((0.15, 0.13, 0.6))], [0.03, 0.028, 0.026, 0.024, 0.022]), VIOLET, "neck", mirror=True)
    k.add("backfin", kite(Z((0.03, 0.05, 0.49)), (0.14, 0.6, 0.79), 0.26, 0.1, 0.045, up=(0, -0.8, 0.6)), HELM,
          "body", fuse=False, mirror=True, surface="metal")
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        bone = f"hind{sd}"
        # the hind legs laid back along the flanks
        k.add(f"haunch{sd}", ell(Z((0.085, 0.19, 0.41)) * m, (0.085, 0.16, 0.1)), VIOLET, bone)
        k.add(f"knee{sd}", ell(Z((0.13, 0.06, 0.36)) * m, (0.04, 0.05, 0.04)), SILVER, bone, fuse=False, surface="metal")
        k.add(f"shin{sd}", tube(np.array([Z((0.13, 0.08, 0.36)), Z((0.13, 0.2, 0.355)), Z((0.125, 0.32, 0.37))]) * m,
                                [0.045, 0.041, 0.038]), DARK, bone)
        k.add(f"ring{sd}", ring_band(Z((0.128, 0.24, 0.358)) * m, (0, 1, 0.05), 0.04, 0.022, thick=0.01), SILVER, bone,
              fuse=False, surface="metal")
        k.add(f"foot{sd}", ell(Z((0.125, 0.36, 0.375)) * m, (0.042, 0.06, 0.036)), SILVER, bone)
        for j, dz2 in enumerate((-0.022, 0.0, 0.022)):
            k.add(f"toe{sd}{j}", kite(Z((0.125, 0.41, 0.375 + dz2)) * m, np.array((0.15, 1, dz2 * 6)) * m, 0.05, 0.03,
                                      0.022, up=(0, 0, 1)), CLAW, bone, fuse=False, surface="metal")
        # the arms, reaching forward over the front wheel
        bone = f"arm{sd}"
        k.add(f"shoulder{sd}", ell(Z((0.13, -0.2, 0.445)) * m, (0.062, 0.062, 0.06)), VIOLET, bone)
        k.add(f"upper{sd}", tube(np.array([Z((0.14, -0.2, 0.43)), Z((0.16, -0.28, 0.37))]) * m, [0.046, 0.042]), VIOLET,
              bone)
        k.add(f"elbow{sd}", ell(Z((0.162, -0.285, 0.365)) * m, (0.04, 0.04, 0.04)), SILVER, bone, fuse=False,
              surface="metal")
        if mode == "aquatic":
            k.add(f"fore{sd}", tube(np.array([Z((0.16, -0.29, 0.365)), Z((0.155, -0.37, 0.37)), Z((0.14, -0.43, 0.38))]) * m,
                                    [0.043, 0.043, 0.046]), DARK, bone)
            claws(k, sd, Z((0.14, -0.46, 0.38)), (0, -1, -0.3), bone, m)
        else:
            k.add(f"fore{sd}", tube(np.array([Z((0.16, -0.29, 0.365)), Z((0.145, -0.36, 0.43)), Z((0.125, -0.41, 0.465))]) * m,
                                    [0.043, 0.043, 0.046]), DARK, bone)
            claws(k, sd, Z((0.122, -0.44, 0.47)), (-0.1, -0.9, -0.4), bone, m)
    # the neck, a ring of light round it, the tail and its jet
    NECK = np.array([Z((0, -0.2, 0.46)), Z((0, -0.31, 0.51)), Z((0, -0.4, 0.555))])
    k.add("neck", tube(NECK, [0.075, 0.066, 0.06]), VIOLET, "neck")
    k.add("neckring", torus(Z((0, -0.29, 0.5)), (0, -0.75, 0.45), 0.074, 0.013, seg=48, rseg=10), BOLT, "neck",
          fuse=False, glow=BOLT, surface="metal")
    TAIL = np.array([Z((0, 0.22, 0.42)), Z((0, 0.37, 0.43)), Z((0, 0.5, 0.435))])
    k.add("tail", tube(TAIL, [0.065, 0.05, 0.034]), VIOLET, "tail")
    k.add("jet", tube([Z((0, 0.5, 0.435)), Z((0, 0.56, 0.44)), Z((0, 0.61, 0.445)), Z((0, 0.65, 0.45))],
                      [0.04, 0.03, 0.019, 0.008]), BOLTCORE, "tail", fuse=False, glow=BOLTCORE, surface="metal")
    # the wheels: upright under it, or turned flat as floats
    if mode == "aquatic":
        wheel(k, "floatR", Z((0.215, -0.03, 0.36)), (0, 0, 1), 0.15, 0.055, "body")
        wheel(k, "floatL", Z((-0.215, -0.03, 0.36)), (0, 0, 1), 0.15, 0.055, "body")
    else:
        wheel(k, "front", (0, -0.33, 0.255), (1, 0, 0), 0.19, 0.065, "body")
        wheel(k, "rear", (0, 0.33, 0.255), (1, 0, 0), 0.19, 0.065, "body")
    HC = Z((0, -0.4, 0.54)) + HEAD_OFF
    head(k, HC, tilt=-6, crest=1.5, crest_d=(0, 1, 0.3))
    if mode == "glide":
        sail(k, HC)
    else:
        # two pale antennae swept back from the helmet, a light at each tip
        for s, sd in ((1, "R"), (-1, "L")):
            m = np.array([s, 1, 1.0])
            pts = np.array([HC + (0.07, 0.03, 0.05), HC + (0.1, 0.12, 0.07), HC + (0.12, 0.21, 0.095), HC + (0.13, 0.28, 0.11)])
            k.add(f"antenna{sd}", ribbon(pts * m, [0.05, 0.045, 0.038, 0.03], thick=0.02,
                                         face=np.array((0.6, -0.45, 0.66)) * m), BOLT, f"ear{sd}", fuse=False,
                  surface="metal")
            k.add(f"antennatip{sd}", ell((HC + (0.13, 0.285, 0.11)) * m, (0.022, 0.022, 0.022)), BLUE, f"ear{sd}",
                  fuse=False, glow=BLUE, surface="metal")
    return HC


def sail(k, HC):
    """A great fan of a sail from the helmet: a white leading edge, pale with a yellow and a lilac band across it."""
    root = HC + (0.03, 0.04, 0.085)
    L = unit(1, 0.22, 0.62)
    T = unit(0.12, 1, -0.05)
    T = T - L * (T @ L); T /= np.linalg.norm(T)
    span = math.acos(np.clip(unit(0.12, 1, -0.05) @ L, -1, 1))
    R1 = 0.6
    def arc(r0, r1, n=24):
        out = [(r1 * math.cos(span * f), r1 * math.sin(span * f)) for f in np.linspace(0, 1, n)]
        if r0 <= 0:
            return [(0.0, 0.0)] + out
        return out + [(r0 * math.cos(span * f), r0 * math.sin(span * f)) for f in np.linspace(1, 0, n)]
    k.add("sail", slab(arc(0, R1), root, L, T, 0.012), SAIL, "ear{s}", fuse=False, mirror=True, surface="cloth")
    k.add("sailyellow", slab(arc(0.27, 0.39), root, L, T, 0.02), SAIL_YELLOW, "ear{s}", fuse=False, mirror=True,
          surface="cloth")
    k.add("saillilac", slab(arc(0.39, 0.515), root, L, T, 0.02), SAIL_LILAC, "ear{s}", fuse=False, mirror=True,
          surface="cloth")
    k.add("sailedge", tube([root - L * 0.01, root + L * R1 * 0.5, root + L * (R1 + 0.005)], [0.016, 0.014, 0.011]),
          CLAW, "ear{s}", fuse=False, mirror=True, surface="metal")


def miraidon_mode(src, out_path, mode):
    k = Kit(src, coat="metal")
    HC = low_power(k) if mode == "low" else riding(k, mode)
    k.build(voxel=0.0062 if mode == "low" else 0.007, smooth=4, band=0.006)
    k.eye_states(lambda state: eyes(k, state, HC))
    k.export(out_path)


if __name__ == "__main__":
    miraidon_mode(*args(), "low")
