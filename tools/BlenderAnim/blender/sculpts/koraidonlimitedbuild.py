# Koraidon's four builds besides the Apex (koraidon.py), on each build's own export (sculptkit.py):
#   blender --background --factory-startup --python sculpts/koraidonlimitedbuild.py -- <Koraidon-Limited-Build.glb> <out.glb>
# The other three are a line each (koraidonsprintingbuild.py, koraidonswimmingbuild.py, koraidonglidingbuild.py) that
# call koraidon_build(src, out, build) here.
#
# Limited Build (no picture; the export, its skeleton and the game's sculptor): the Apex crouched, every joint at 0.8 of
# its height; the Apex's own parts through a kit that squashes the body, legs and tail to that height and carries the
# head and arms down whole (so the face is the Apex's to the digit), the crown of white feathers folded back flat, the
# plume curled up behind the head and the hip fans folded close.
# Sprinting Build (the drawing): the body lying long and level along two great black tyres, red hubs toothed in white;
# the head carried forward over the front tyre, a navy mane draped over the neck and shoulders, the braided plume
# trailing back over the body navy and violet at its root, the forelegs and hind legs folded under between the tyres
# with dark claws, white checks on the haunch and shoulder, the hip feathers folded back white over violet over navy,
# a short tail frilled red. Swimming Build (no picture): the same body low, its tyres laid flat at its sides as floats
# (white hubs toothed red), forelegs reaching onto the front floats, hind legs stretched back, the hip feathers spread
# out as fins. Gliding Build (the drawing): the Sprinting body with two great wings rooted at the base of the neck behind
# the crest (the drawing, where the old sculptor had them from the back), navy at the root of the leading edge, violet,
# then white, with long white flight feathers; no plume trails behind (the drawing shows none).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, axes, unit, inside, polygon, sibling, spline, args

kb = sibling("koraidon_first")
RED, REDD, TYRE, TREAD, WHITE, CREAM = kb.RED, kb.REDD, kb.TYRE, kb.TREAD, kb.WHITE, kb.CREAM
NAVY, ROSE, VIOLET, INK = kb.NAVY, kb.ROSE, kb.VIOLET, kb.INK
BRAIDGREY = "#C4C0CA"
CLAW = "#3A3740"
FEATHERGREY = "#DCDAE2"
HC = kb.lean(kb.H)                               # the Apex's skull middle as it stands leant


def merged(shapes):
    """Several closed shapes as one loose piece."""
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v, float)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


def braid_paint(k, pts, name, root=(0.0, 0.0)):
    """A plume's colours by its length: navy then violet at the root (root: the two shares), white beyond, banded grey."""
    dense = spline(pts, per=12)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
    total = seg[-1]
    def near(P):
        return np.argmin(((P[:, None, :] - dense[None]) ** 2).sum(2), axis=1)
    k.paint(lambda P: ((seg[near(P)] / 0.04) % 1 < 0.36).astype(float), BRAIDGREY, on=[name])
    if root[1] > 0:
        k.paint(lambda P: inside(seg[near(P)] / total - root[1], 0.01), VIOLET, on=[name])
    if root[0] > 0:
        k.paint(lambda P: inside(seg[near(P)] / total - root[0], 0.01), NAVY, on=[name])


# --- the Limited Build: the Apex's own parts, crouched ---------------------------------------------------------------
SQUASH = 0.8                     # the Limited skeleton's joints at 0.8 of the Apex's height
DROP = -0.144                    # the head's and arms' joints come down by this (0.8 -> 0.656, 0.74 -> 0.596)
CARRIED = ("head", "plume", "armR", "armL")
LEFT_OUT = ("crown", "braid", "fan")     # the Apex's crown, plume and hip fans: the Limited Build folds its own


def limited_crown(k):
    """The crown of white feathers rosy at the root, folded back flat over the back of the head."""
    crown = np.array((0.0, -0.254, 0.855))
    back, up = np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
    for j, (x, a, L) in enumerate(((0.0, 22, 0.19), (0.5, 16, 0.18), (-0.5, 16, 0.18), (0.85, 6, 0.16), (-0.85, 6, 0.16))):
        d = unit(*(math.cos(math.radians(a)) * back + math.sin(math.radians(a)) * up + np.array((x * 0.4, 0, 0))))
        n = unit(*np.cross(d, (1, 0, 0))) if abs(x) < 0.6 else unit(*np.cross(d, (0, 1, 0)))
        r0 = crown + np.array((x * 0.04, 0.01 * abs(x), -0.006 * abs(x)))
        k.add(f"lcrown{j}", kb.feather(r0, d, L, 0.07, 0.03, n), WHITE, "head", fuse=False, surface="fur")
        k.add(f"lcrownroot{j}", kb.feather(r0 - d * 0.01, d, L * 0.34, 0.065, 0.036, n), ROSE, "head", fuse=False,
              surface="fur")


CURL = np.array([(0.0, -0.262, 0.862), (0.02, -0.225, 0.915), (0.05, -0.16, 0.945), (0.085, -0.085, 0.93), (0.1, -0.03, 0.88),
                 (0.09, -0.03, 0.82), (0.07, -0.085, 0.8), (0.055, -0.125, 0.835)])
STANCE = 0.24                    # the crouch's feet set this much wider at the ground, the knees out


def limited_plume(k):
    """The braided plume curled up into a loop behind the head."""
    k.add("lplume", tube(CURL, [0.027, 0.027, 0.026, 0.025, 0.024, 0.023, 0.022, 0.021]), WHITE, "plume")
    braid_paint(k, CURL, "lplume")


def limited_fans(k):
    """The hip fans folded close along the flanks: white over a violet root, pointing back and down."""
    for s, sd in ((1, "R"), (-1, "L")):
        Z = np.array([0, 0, 1.0])
        root = np.array((0.12 * s, 0.046, 0.43))
        for j, (a, L) in enumerate(((18, 0.2), (2, 0.22), (-14, 0.2), (-30, 0.16))):
            B = unit(0.42 * s, 0.85, 0)
            d = math.cos(math.radians(a)) * B + math.sin(math.radians(a)) * Z
            n = np.cross(B, Z) * s
            r0 = root + d * 0.02 + Z * 0.008 * (1.5 - j)
            k.add(f"lfan{sd}{j}", kb.feather(r0, d, L, 0.085, 0.032, n), WHITE, "body", fuse=False, surface="fur")
            k.add(f"lfanroot{sd}{j}", kb.feather(r0 - d * 0.01, d, L * 0.32, 0.08, 0.038, n), VIOLET, "body",
                  fuse=False, surface="fur")


class LimitedKit(Kit):
    """The Apex's kit, crouched: at the body's build its parts, patches and paints are brought to the Limited joints."""
    def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
        if not getattr(self, "raw", False) and any(name.startswith(p) for p in LEFT_OUT):
            return
        Kit.add(self, name, shape, color, bone, fuse=fuse, mirror=mirror, glow=glow, surface=surface, carve=carve)

    def decal(self, center, normal, half, color, **kw):
        if getattr(self, "built", False):                          # the eyes, laid on the head carried down
            center = np.asarray(center, float) + (0, 0, DROP)
        Kit.decal(self, center, normal, half, color, **kw)

    def build(self, *a, **kw):
        if kw.get("name") is None and not getattr(self, "built", False):
            self.built = True
            for p in self.parts:
                V = np.array(p["V"], float)
                if p["bone"] in CARRIED:
                    V[:, 2] += DROP
                else:
                    if p["bone"].startswith("leg"):
                        V[:, 0] *= 1 + STANCE * np.clip(1 - V[:, 2] / 0.42, 0, 1)
                    V[:, 2] *= SQUASH
                p["V"] = V
            for d in self.decals:                                   # the arms' checks and the mouth go down whole
                d["c"] = d["c"] + (0, 0, DROP)
            self.paints = [(lambda P, f=m: f(P * (1, 1, 1 / SQUASH)), col, on) for m, col, on in self.paints]
            self.raw = True
            limited_crown(self)
            limited_plume(self)
            limited_fans(self)
            self.raw = False
        return Kit.build(self, *a, **kw)


def limited(src, out):
    kb.Kit = LimitedKit
    try:
        kb.koraidon(src, out)
    finally:
        kb.Kit = Kit


# --- the riding builds: a body of their own, the Apex's head carried onto it ------------------------------------------
HEAD_S = 1.1                     # the head a tenth larger than the Apex's


def carried_head(k, Hn, s=HEAD_S):
    """The Apex's head (skull, snout, jaw, brow, navy crest, mouth and nostrils) moved whole to Hn, its crown and plume
    left out: those are each build's own."""
    n0, d0, p0 = len(k.parts), len(k.decals), len(k.paints)
    kb.head(k)
    keep = []
    for p in k.parts[n0:]:
        if p["name"].startswith("crown") or p["name"].startswith("braid"):
            continue
        p["V"] = (kb.lean(p["V"]) - HC) * s + Hn
        keep.append(p)
    k.parts[n0:] = keep
    for d in k.decals[d0:]:
        d["c"] = (kb.lean(d["c"]) - HC) * s + Hn
        d["half"] = (d["half"][0] * s, d["half"][1] * s)
    del k.paints[p0:]                                    # the Apex braid's own paint


def carried_eyes(k, state, Hn, s=HEAD_S):
    d0 = len(k.decals)
    kb.eyes(k, state)
    for d in k.decals[d0:]:
        d["c"] = (d["c"] - HC) * s + Hn
        d["half"] = (d["half"][0] * s, d["half"][1] * s)
        d["eps"] = d["eps"] * s


def wheel(k, name, c, axis, R, w, hub, teeth):
    """A tyre round a hub: the black tyre with knobs of tread round its outside, the hub with teeth round its rim."""
    c, d = np.array(c, float), unit(*axis)
    a, b = axes(d)
    ri = 0.6 * R
    k.add(name + "tyre", lathe(c, d, [(ri, -w * 0.42), (R * 0.9, -w / 2), (R, -w * 0.3), (R, w * 0.3), (R * 0.9, w / 2),
                                      (ri, w * 0.42), (ri, -w * 0.42)], seg=56), TYRE, "body", fuse=False, surface="shell")
    k.add(name + "hub", lathe(c, d, [(0, -w * 0.44), (ri * 1.03, -w * 0.44), (ri * 1.03, w * 0.44), (0, w * 0.44)], seg=48),
          hub, "body", fuse=False, surface="shell")
    knobs, fangs = [], []
    for i in range(16):
        t = 2 * math.pi * (i + 0.5) / 16
        P = []
        for dt in (-0.1, 0.1):
            for r in (R - 0.012, R + 0.014):
                for x in (-w * 0.33, w * 0.33):
                    e = math.cos(t + dt * (0.9 if r > R else 1)) * a + math.sin(t + dt * (0.9 if r > R else 1)) * b
                    P.append(c + d * x + e * r)
        knobs.append(hull(P))
    for i in range(10):
        t = 2 * math.pi * i / 10
        for side in (-1, 1):
            P = []
            for x in (side * w * 0.43, side * w * 0.49):
                for dt, r in ((-0.27, ri * 1.03), (0.27, ri * 1.03), (0.0, ri * 0.58)):
                    e = math.cos(t + dt) * a + math.sin(t + dt) * b
                    P.append(c + d * x + e * r)
            fangs.append(hull(P))
    k.add(name + "tread", merged(knobs), TREAD, "body", fuse=False, surface="shell")
    k.add(name + "teeth", merged(fangs), teeth, "body", fuse=False, surface="shell")


def triad(k, name, root, d, L, width, n, bone):
    """A Koraidon feather as its hip fans have them in the riding builds: white, a violet band, a navy root."""
    k.add(name, kb.feather(root, d, L, width, 0.03, n), WHITE, bone, fuse=False, surface="fur")
    k.add(name + "v", kb.feather(root - d * 0.006, d, L * 0.6, width * 0.95, 0.034, n), VIOLET, bone, fuse=False, surface="fur")
    k.add(name + "n", kb.feather(root - d * 0.012, d, L * 0.3, width * 0.9, 0.038, n), NAVY, bone, fuse=False, surface="fur")


FRONT_Y, FRONT_R, FRONT_W = -0.24, 0.24, 0.2      # the tyres, the drawing's two largest masses: half the body's length
BACK_Y, BACK_R, BACK_W = 0.29, 0.22, 0.19
KNOB = 0.015                                       # the tread's knobs stand this far out: the tyres are lifted by it


def riding(src, out, build):
    swim, glide = build == "swimming", build == "gliding"
    dz = -0.208 if swim else 0.0
    up = np.array((0.0, 0.0, dz))
    def p(*xyz):
        return np.array(xyz, float) + up
    def pts(L):
        return np.array(L, float) + up
    k = Kit(src, coat="scales")
    Hn = p(0.0, -0.355, 0.59)

    # the body lying long and level over the tyres
    k.add("trunk", ell(p(0, 0.05, 0.4), (0.12, 0.24, 0.12)), RED, "body")
    k.add("chest", ell(p(0, -0.15, 0.43), (0.13, 0.12, 0.12)), RED, "body")
    k.add("rump", ell(p(0, 0.26, 0.42), (0.125, 0.13, 0.115)), RED, "body")
    k.add("neck", tube(pts([(0, -0.18, 0.46), (0, -0.25, 0.51), (0, -0.3, 0.545)]), [0.1, 0.085, 0.075]), RED, "head")
    k.paint(lambda P: inside(P[:, 2] - (0.31 + dz), 0.006) * inside(np.abs(P[:, 1] - 0.05) - 0.17, 0.008)
            * inside(np.abs(P[:, 0]) - 0.075, 0.008), CREAM, on=["trunk"])

    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        arm, hind = f"arm{sd}", f"hind{sd}"
        # forelegs: folded back beside the front tyre, or reaching onto the front floats
        k.add(f"shoulder{sd}", ell(p(0.115, -0.14, 0.42) * m, (0.074, 0.08, 0.074)), RED, arm)
        if swim:
            A = pts([(0.12, -0.14, 0.41), (0.18, -0.21, 0.36), (0.2, -0.27, 0.32), (0.2, -0.3, 0.305)])
            hand, cd = p(0.2, -0.32, 0.3), (0, -1, -0.5)
        else:
            A = pts([(0.12, -0.14, 0.41), (0.175, -0.1, 0.33), (0.175, -0.03, 0.28), (0.165, 0.01, 0.265)])
            hand, cd = p(0.165, 0.03, 0.26), (0, 1, -0.6)
        k.add(f"arm{sd}", tube(A * m, [0.054, 0.05, 0.045, 0.042]), RED, arm)
        k.add(f"hand{sd}", ell(hand * m, (0.047, 0.047, 0.041)), RED, arm)
        for j, dx in enumerate((-0.026, 0.0, 0.026)):
            c = hand + unit(*cd) * 0.03 + (dx, 0, -0.008)
            k.add(f"claw{sd}{j}", kb.kite(c * m, np.array((dx * 3, cd[1], cd[2])) * m, 0.042, 0.026, 0.02, up=(0, 0, 1)),
                  CLAW, arm, fuse=False, surface="shell")
        # hind legs: folded forward under the haunch, or stretched back on the water
        k.add(f"thigh{sd}", ell(p(0.135, 0.22, 0.38) * m, (0.09, 0.14, 0.12)), RED, hind)
        if swim:
            S = pts([(0.17, 0.29, 0.35), (0.18, 0.4, 0.33), (0.175, 0.49, 0.32)])
            foot, fd = p(0.17, 0.54, 0.315), (0, 1, -0.2)
            k.add(f"foot{sd}", ell(foot * m, (0.042, 0.075, 0.03)), RED, hind)
        else:
            S = pts([(0.175, 0.18, 0.31), (0.19, 0.1, 0.25), (0.178, 0.15, 0.2)])
            foot, fd = p(0.172, 0.11, 0.185), (0, -1, -0.3)
            k.add(f"foot{sd}", ell(foot * m, (0.044, 0.08, 0.032)), RED, hind)
        k.add(f"shin{sd}", tube(S * m, [0.064, 0.056, 0.05]), RED, hind)
        for j, dx in enumerate((-0.03, 0.0, 0.03)):
            c = foot + unit(*fd) * 0.07 + (dx, 0, -0.004)
            k.add(f"toeclaw{sd}{j}", kb.kite(c * m, np.array((dx * 3, fd[1], fd[2])) * m, 0.04, 0.026, 0.02),
                  CLAW, hind, fuse=False, surface="shell")
        # the navy mane over the neck and shoulders
        for j, (b, d, L, bone) in enumerate((((0.035, -0.28, 0.61), (0.5, 0.6, -0.6), 0.2, "head"),
                                             ((0.05, -0.21, 0.58), (0.65, 0.5, -0.75), 0.22, "head"),
                                             ((0.05, -0.14, 0.545), (0.6, 0.6, -0.7), 0.21, "body"),
                                             ((0.035, -0.07, 0.52), (0.45, 0.8, -0.5), 0.18, "body"))):
            k.add(f"mane{sd}{j}", kb.feather(p(*b) * m, np.array(d) * m, L, 0.09, 0.036, np.array((0.3 * s, -0.3, 1))),
                  NAVY, bone, fuse=False, surface="fur")
        # the hip feathers: folded back, or spread out to the sides as fins on the water
        if swim:
            for j in range(4):
                d = unit(s, 0.2 + 0.32 * j, 0.42)
                triad(k, f"fin{sd}{j}", p(0.11 * s, 0.14 + 0.035 * j, 0.43 - 0.01 * j), d, 0.28 - 0.025 * j, 0.11,
                      unit(-0.42 * s, -0.35, 1), "body")
        else:
            for j, (d, L) in enumerate((((0.45, 0.75, 0.55), 0.26), ((0.6, 0.78, 0.3), 0.24), ((0.3, 0.85, 0.75), 0.21))):
                dd = unit(*np.array(d) * m)
                n = unit(*np.cross(dd, (0, 0, 1))) * s
                triad(k, f"hipfan{sd}{j}", p(0.1 * s, 0.18 + 0.02 * j, 0.48), dd, L, 0.09, n, "body")
    # white checks on the haunch and the shoulder
    SQ = polygon([(0, -1), (1, 0), (0, 1), (-1, 0)])
    for c, h in (((0.222, 0.19, 0.44), 0.024), ((0.226, 0.225, 0.405), 0.026), ((0.222, 0.26, 0.37), 0.022),
                 ((0.186, -0.15, 0.41), 0.021), ((0.184, -0.12, 0.375), 0.018)):
        k.decal(p(*c), unit(1, 0, 0.2), (h, h), WHITE, eps=0.003, outline=SQ, rings=6, segs=48, mirror=True)

    # the tail, short, frilled red, bent toward +X; it ends at the back tyre's rear
    T = pts([(0, 0.32, 0.43), (0.01, 0.41, 0.435), (0.045, 0.48, 0.46), (0.09, 0.53, 0.5)])
    TR = [0.085, 0.064, 0.042, 0.022]
    k.add("tail", tube(T, TR), RED, "tail")
    dense = spline(T, per=6)
    rad = np.interp(np.linspace(0, len(T) - 1, len(dense)), np.arange(len(T)), TR)
    for j, i in enumerate(range(2, len(dense) - 2, 3)):
        q, d = dense[i], unit(*(dense[i + 1] - dense[i - 1]))
        u = np.array([0, 0, 1.0]) - d * d[2]; u /= np.linalg.norm(u)
        k.add(f"saw{j}", kb.kite(q + u * rad[i] * 0.75, unit(*(u * 0.8 + d * 0.6)), 0.03 + 0.05 * rad[i] / 0.085,
                                 0.05 * (0.4 + rad[i] / 0.085 * 0.6), 0.024, up=d, sink=0.02), REDD, "tail",
              fuse=False, surface="scales")
        for s in (1, -1):
            sd = unit(*(np.array((s, 0, 0)) * 0.8 + d * 0.7 + u * 0.25))
            k.add(f"spike{'RL'[s < 0]}{j}", kb.kite(q + np.array((s, 0, 0)) * rad[i] * 0.8, sd, 0.045 + 0.05 * rad[i] / 0.085,
                                                     0.045, 0.024, up=u, sink=0.02), RED, "tail", fuse=False,
                  surface="scales")

    # the head, its crown's navy feathers and, but gliding, the plume trailing back over the body
    carried_head(k, Hn)
    crown = Hn + np.array((0.0, 0.064, 0.064))
    for s in (1, -1):
        for j, (dx, d, L) in enumerate(((0.025, (0.3, 0.55, 0.8), 0.13), (0.045, (0.55, 0.6, 0.5), 0.11))):
            dd = unit(d[0] * s, d[1], d[2])
            k.add(f"tuft{'RL'[s < 0]}{j}", kb.feather(crown + (dx * s, 0, -0.01), dd, L, 0.05, 0.03,
                                                       unit(*np.cross(dd, (0, 1, 0))) * s), NAVY, "head", fuse=False,
                  surface="fur")
    if not glide:
        plume = pts([(0, -0.313, 0.65), (0.01, -0.26, 0.73), (0.03, -0.13, 0.775), (0.07, 0.03, 0.765), (0.12, 0.2, 0.725),
                     (0.17, 0.34, 0.675), (0.21, 0.44, 0.625)])
        k.add("plume", tube(plume, [0.027, 0.026, 0.025, 0.024, 0.023, 0.022, 0.021]), WHITE, "plume")
        braid_paint(k, plume, "plume", root=(0.12, 0.3))

    # the tyres: two great wheels, or four floats laid flat
    if swim:
        for y in (-0.2, 0.24):
            for s in (1, -1):
                wheel(k, f"float{'RL'[s < 0]}{'fb'[y > 0]}", p(0.235 * s, y, 0.27), (0, 0, 1), 0.14, 0.09, WHITE, RED)
    else:
        wheel(k, "front", (0, FRONT_Y, FRONT_R + KNOB), (1, 0, 0), FRONT_R, FRONT_W, RED, WHITE)
        wheel(k, "back", (0, BACK_Y, BACK_R + KNOB), (1, 0, 0), BACK_R, BACK_W, RED, WHITE)

    if glide:
        wings(k)

    k.build(voxel=0.0065, smooth=4, band=0.006)
    k.eye_states(lambda state: carried_eyes(k, state, Hn))
    k.export(out)


WING_ROOT = np.array((0.07, -0.19, 0.555))         # at the base of the neck, behind the crest, as the drawing roots them
WING_SPAN = unit(0.72, 0.42, 0.5)                   # out, back and up: a V, swept back
WING_L = 0.58


def wings(k):
    """Two great wings from the base of the neck: one broad white plate a side with its flight feathers' tips scalloped
    along the trailing edge, and along its leading edge a thicker band, navy at the root and violet beyond."""
    S = WING_SPAN
    C = np.array((0.0, 0.75, -0.66)); C = C - S * (C @ S); C /= np.linalg.norm(C)
    L = WING_L
    depth = lambda a: np.interp(a, [0.0, 0.2 * L, 0.6 * L, L], [0.2, 0.3, 0.34, 0.12])
    edge = [(0.0, 0.0), (L, 0.0), (L + 0.03, 0.05)]
    n = 8
    for i in range(n + 1):
        a = L * (1 - i / n)
        edge.append((a, depth(a)))
        if i < n:
            b = a - L / (2 * n)
            edge.append((b, depth(b) * 0.8))
    edge.append((0.0, 0.12))
    k.add("wing", slab(edge, WING_ROOT, S, C, 0.03), WHITE, "wing{s}", fuse=False, mirror=True, surface="fur")
    # every other flight feather a shade greyer, so the feathers read apart
    w = L / (2 * n)
    for i in range(1, n, 2):
        a = L * (1 - i / n)
        f = [(a - w, 0.08), (a + w, 0.08), (a + w * 0.7, depth(a) * 0.86), (a, depth(a) - 0.004), (a - w * 0.7, depth(a) * 0.86)]
        k.add(f"wquill{i}", slab(f, WING_ROOT, S, C, 0.034), FEATHERGREY, "wing{s}", fuse=False, mirror=True, surface="fur")
    for name, a0, a1, d0, d1, col, th in (("wnavy", -0.01, 0.25, 0.12, 0.1, NAVY, 0.038),
                                          ("wviolet", 0.24, 0.45, 0.1, 0.075, VIOLET, 0.037)):
        k.add(name, slab([(a0, -0.006), (a1, -0.006), (a1, d1), (a0, d0)], WING_ROOT, S, C, th), col, "wing{s}",
              fuse=False, mirror=True, surface="fur")


def koraidon_build(src, out, build):
    if build == "limited":
        limited(src, out)
    else:
        riding(src, out, build)


if __name__ == "__main__":
    koraidon_build(*args(), "limited")
