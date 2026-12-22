# Mioritar (Carpathia No. 10022) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/mioritar.py -- <the export's Mioritar.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10022-Mioritar.jpg) and its brief: the huge shepherd dog of the
# Carpathian folds. A square, heavy-boned body on thick legs with great paws, the whole of it under a long coat that
# falls in thick cords, fall over fall, cream over grey; a broad head as wide as the body with a fringe parted over the
# brow, a dark mask round calm brown eyes, a big dark nose and a beard; ears that hang, darker toward their ends; a tail
# carried over the back in one great curl; and a leather collar with iron spikes above a twisted cord of red and white
# wool with a tassel.
#
# mioritar(src, out, palette, voxel) takes other colours for the coat (mioritartale.py's black one), by the names of COAT
# below, and a coarser grain for the body under it, which that form's costume pays for.
# The coat is lupling.py's Fur; speleurs.py lends the round falls about the legs and the lines on the face.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

sp = sibling("speleurs")
lu, mu, f_ = sp.lu, sp.mu, sp.f_
loft, mix, limb, lick, Fur, Frame = sp.loft, sp.mix, sp.limb, sp.lick, sp.Fur, sp.Frame

COAT = dict(cream="#E3DAC7", cream2="#D3C9B4", shade="#BDB29D", grey="#AEA28D", under="#6A6157", mask="#4F4E49", lid="#6E6C65", ear="#A39B8E", earend="#6F6A61")
NOSE, INK, LEATHER, LEATHER2, IRON, IRON2 = "#35322F", "#1D1917", "#5A463A", "#3E3029", "#8C8E91", "#6C6E72"
RED, WOOL, CLAW = "#A8483F", "#E6DFCF", "#5B564F"

# Skeleton: body (0, 0.02, 0.45), head (0, -0.26, 0.58), ears (+-0.11, -0.3, 0.74), legs (+-0.12, -0.2, 0.32),
# hinds (+-0.12, 0.22, 0.32), tail (0, 0.32, 0.54).
VOXEL, SMOOTH = 0.0139, 3
SIDE = unit(0.62, 0.78, 0)                                                                    # the tail's curl is turned to the right
TAIL = [np.array([0, 0.25, 0.565]) + SIDE * a + (0, 0, b) for a, b in ((0, 0), (0.075, 0.01), (0.145, 0.065), (0.165, 0.15), (0.115, 0.225), (0.03, 0.24), (-0.035, 0.19), (-0.02, 0.125))]
TAILR = [0.05, 0.068, 0.078, 0.081, 0.076, 0.066, 0.05, 0.022]
COLLAR, AXIS = np.array([0, -0.235, 0.53]), unit(0, -0.42, 0.9)


def add_body(k, c):
    k.add("trunk", loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in (
        (-0.315, 0.45, 0.09, 0.1, 0.1), (-0.28, 0.455, 0.15, 0.16, 0.15), (-0.19, 0.465, 0.182, 0.185, 0.175), (-0.06, 0.465, 0.18, 0.175, 0.16),
        (0.08, 0.465, 0.175, 0.165, 0.16), (0.18, 0.47, 0.172, 0.165, 0.158), (0.25, 0.47, 0.145, 0.15, 0.14), (0.29, 0.47, 0.08, 0.09, 0.085))], (0, 0, 1), sq=2.15, seg=30), c["cream"], "body")
    k.add("neck", loft([((0, -0.13, 0.5), 0.16, 0.16, 0.16), ((0, -0.22, 0.56), 0.152, 0.15, 0.15), ((-0.01, -0.33, 0.66), 0.14, 0.14, 0.14)], (0, 0, 1)), c["cream"], "head")
    for s, side, dy in ((1, "R", -0.02), (-1, "L", 0.045)):
        limb(k, f"fore{side}", s, [((0.11, -0.19, 0.44), 0.09, 0.11, 0.11), ((0.14, -0.19, 0.33), 0.092, 0.1, 0.105), ((0.15, -0.18 + dy * 0.4, 0.23), 0.084, 0.086, 0.09),
                                   ((0.153, -0.195 + dy * 0.8, 0.14), 0.08, 0.08, 0.08), ((0.154, -0.205 + dy, 0.06), 0.082, 0.08, 0.078)], c["cream"], f"leg{side}")
        sp.bear_foot(k, f"f{side}", (0.157 * s, -0.24 + dy, 0), 0.19, 0.195, 0.09, c["cream"], c["grey"], f"leg{side}", yaw=8 * s, claws=CLAW, claw=(0.13, 0.05))
    for s, side, dy in ((1, "R", 0.03), (-1, "L", -0.04)):
        limb(k, f"hind{side}", s, [((0.1, 0.18, 0.45), 0.09, 0.12, 0.11), ((0.135, 0.17, 0.34), 0.1, 0.115, 0.11), ((0.15, 0.145 + dy * 0.5, 0.245), 0.09, 0.094, 0.098),
                                   ((0.155, 0.18 + dy * 0.8, 0.16), 0.076, 0.076, 0.082), ((0.156, 0.195 + dy, 0.07), 0.08, 0.077, 0.077)], c["cream"], f"hind{side}")
        sp.bear_foot(k, f"h{side}", (0.158 * s, 0.16 + dy, 0), 0.18, 0.185, 0.085, c["cream"], c["grey"], f"hind{side}", yaw=7 * s, claws=CLAW, claw=(0.13, 0.05))
    lu.brush(k, "plume", TAIL, TAILR, c["cream"])


def head_frame(k):
    return Frame(k, (-0.022, -0.385, 0.715), 0.158, yaw=-26, pitch=-2, roll=-3)


def add_head(k, F, c):
    F.add("skull", ell((0, 0.02, 0.06), (1.0, 0.95, 0.96)), c["cream"])
    F.add("brow", ell((0.42, -0.62, 0.36), (0.4, 0.34, 0.24)), c["cream"], both=True)
    F.add("cheek", ell((0.5, -0.15, -0.4), (0.56, 0.72, 0.55)), c["cream"], both=True)
    F.add("muzzle", loft([((0, -0.4, -0.12), 0.56, 0.52, 0.34), ((0, -0.8, -0.2), 0.5, 0.46, 0.34), ((0, -1.12, -0.27), 0.45, 0.4, 0.31), ((0, -1.3, -0.31), 0.36, 0.32, 0.25)], (0, 0, 1), sq=2.3), c["cream"])
    F.add("chin", ell((0, -0.78, -0.72), (0.42, 0.42, 0.24)), c["cream"])
    F.add("nose", outward(ell((0, -1.34, -0.1), (0.29, 0.19, 0.23), sub=3, deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    F.add("noselit", outward(ell((0, -1.41, 0.02), (0.13, 0.07, 0.04), sub=2)), "#77716A", fuse=False, surface="skin")
    for s in (1, -1):
        F.add(f"nostril{s}", outward(ell((0.11 * s, -1.47, -0.14), (0.05, 0.04, 0.045), sub=2)), INK, fuse=False, surface="skin")


def add_ears(k, F, c):
    """Heavy ears that hang from the crown's corners in front of the cheeks, darker toward their ends, in a few locks."""
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); at = lambda p: F.at(np.array(p) * m); n = F.way(np.array((1, -0.45, 0.1)) * m)
        for i, (dy, L, w, off) in enumerate(((0.0, 1.0, 0.3, 0.1), (0.24, 0.86, 0.24, 0.05), (-0.2, 0.8, 0.2, 0.06))):
            P = [at((0.7, 0.02 + dy * 0.6, 0.74)), at((0.98 + off * 0.5, -0.02 + dy, 0.52)), at((1.13 + off, -0.06 + dy * 1.1, 0.52 - 0.5 * L)), at((1.13 + off, -0.12 + dy, 0.52 - 0.95 * L)), at((1.03 + off, -0.16 + dy * 0.8, 0.52 - 1.3 * L))]
            V, Q = lick(P, [w * g * F.g for g in (0.5, 0.95, 1.08, 0.85)] + [0.004], n, 0.3); V = np.asarray(V, float); t = np.clip((P[0][2] - V[:, 2]) / (P[0][2] - P[-1][2]), 0, 1)
            C = mix(np.tile(srgb(c["cream2"]), (len(V), 1)), c["ear"], smoothstep(0.12, 0.35, t)); C = mix(C, c["earend"], 0.9 * smoothstep(0.55, 0.95, t))
            mu.tint(k, f"ear{side}{i}", outward((V, Q)), C, f"ear{side}")


def skin(F, c):
    def colour(P, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; q = F.back(P); a = np.abs(q[:, 0]); hd = inside(np.linalg.norm(q * (0.88, 0.6, 0.9), axis=1) - 1.25, 0.05) * (q[:, 1] < 0.4)
        tail = np.min([np.linalg.norm(P - p, axis=1) for p in spline(TAIL, n=17)], axis=0) < 0.085
        C = mix(C, c["shade"], 0.8 * smoothstep(0.4, 0.33, z) * smoothstep(0.11, 0.09, x) * smoothstep(0.1, 0.16, z) * (1 - hd) * (1 - tail)); C = mix(C, c["under"], smoothstep(0.14, 0.04, y) * smoothstep(0.35, 0.3, z) * smoothstep(0.2, 0.24, z) * smoothstep(0.1, 0.06, x) * (1 - hd) * (1 - tail))
        C = mix(C, c["shade"], 0.55 * smoothstep(0.24, 0.17, z) * (z > 0.09))
        C = mix(C, c["shade"], 0.7 * smoothstep(-0.6, -0.8, q[:, 2]) * hd)
        # the mask: a dark patch round each eye that runs out and down
        u, v = a - 0.5, q[:, 2] - 0.06; r = np.hypot((u + 0.15 * v) / (0.25 + 0.03 * np.sin(v * 26) - 0.12 * v), (v + 0.07) / (0.31 + 0.05 * np.sin(u * 30)))
        return mix(C, c["mask"], smoothstep(1.06, 0.94, r) * (q[:, 1] < -0.25) * hd)
    return colour


def ring(fur, z, y0, y1, a0, a1, s, wave, n=17):
    """Places on the trunk's skin at height z, from a0 to a1 degrees round it on the side s (0 the front, 180 the back),
    and the ways its hair falls there; its middle runs from y0 to y1."""
    P, W = [], []
    for i, a in enumerate(np.radians(np.linspace(a0, a1, n))):
        d = np.array([math.sin(a) * s, -math.cos(a), 0]); o = np.array([0, (y0 + y1) / 2 - (y1 - y0) / 2 * math.cos(a), z + wave * math.sin(i * 2.3 + z * 60)])
        h = fur.tree.ray_cast(Vector(o + d * 0.45), Vector(-d))[0]; P.append(np.array(h) if h is not None else o + d * 0.15); W.append(d * 0.22 + (0, 0.16 * math.sin(a), -1))
    return P, W


def add_coat(k, F, c, voxel):
    fur = Fur(k, voxel, SMOOTH, 17); g = F.g; tones = [c[n] for n in ("cream", "cream2", "shade", "grey")]
    CR, C2, SH, GR = tones
    # the body: falls all round, the lowest first, each side its own
    for j, (z, n, L, t, a0, a1) in enumerate(((0.355, 11, 0.135, GR, 34, 146), (0.425, 11, 0.165, C2, 28, 148), (0.495, 12, 0.18, SH, 22, 150), (0.545, 11, 0.185, CR, 16, 138), (0.595, 8, 0.175, C2, 34, 122))):
        for s, side in ((1, "R"), (-1, "L")):
            P, W = ring(fur, z, -0.2, 0.17, a0, a1, s, 0.006)
            fur.tier(f"coat{j}{side}", P, W, n, L, 0.045, t, "body", flick=0.09, lift=0.007, thick=0.0045, wild=0.45, ridge=0.32, sway=0.25, per=4, m=6)
    # the breast between the forelegs
    for j, (z, w, n, L, t) in enumerate(((0.35, 0.075, 5, 0.08, SH), (0.41, 0.095, 6, 0.1, C2), (0.455, 0.1, 6, 0.1, CR))):
        line = [fur.tree.ray_cast(Vector((x, -0.8, z)), Vector((0, 1, 0)))[0] or (x, -0.28, z) for x in np.linspace(-w, w, 9)]
        fur.tier(f"breast{j}", [np.array(p) for p in line], [(-0.15, -0.05, -1), (0, -0.05, -1), (0.15, -0.05, -1)], n, L, 0.04, t, "body", flick=0.08, lift=0.006, thick=0.0045, wild=0.4, ridge=0.3, sway=0.2, per=4, m=6)
    # the rump between the hind legs, under the tail
    for j, (z, w, n, L, t) in enumerate(((0.4, 0.09, 5, 0.07, SH), (0.455, 0.1, 6, 0.09, C2), (0.505, 0.1, 6, 0.09, CR))):
        line = [fur.tree.ray_cast(Vector((x, 0.12, z)), Vector((0, 1, 0)))[0] or (x, 0.28, z) for x in np.linspace(-w, w, 9)]
        fur.tier(f"rump{j}", [np.array(p) for p in line], [(-0.15, 0.1, -1), (0, 0.1, -1), (0.15, 0.1, -1)], n, L, 0.04, t, "body", flick=0.08, lift=0.006, thick=0.0045, wild=0.4, ridge=0.3, sway=0.15, per=4, m=6)
    # along the spine, back toward the tail
    for j, (y, w, n, t) in enumerate(((0.12, 0.09, 5, SH), (0.04, 0.1, 6, CR), (-0.05, 0.1, 6, C2), (-0.13, 0.1, 6, CR))):
        line = [fur.tree.ray_cast(Vector((x, y - 1.2 * x * x, 0.9)), Vector((0, 0, -1)))[0] for x in np.linspace(-w, w, 9)]
        fur.tier(f"spine{j}", [np.array(p) for p in line], [(-0.7, 0.9, -0.3), (0, 1, 0), (0.7, 0.9, -0.3)], n, 0.1, 0.04, t, "body", flick=0.12, lift=0.012, thick=0.0045, wild=0.4, ridge=0.3, sway=0.2, per=5, m=6)
    # the legs, shaggy down to the paws
    for s, side in ((1, "R"), (-1, "L")):
        dy, hy = (-0.02, 0.03) if s > 0 else (0.045, -0.04)
        for j, (o, L, t, a0, a1) in enumerate((((0.153, -0.195 + dy * 0.8, 0.135), 0.075, SH, -178, 178), ((0.15, -0.18 + dy * 0.5, 0.195), 0.085, CR, -178, 178), ((0.147, -0.182 + dy * 0.3, 0.25), 0.085, SH, -178, 178), ((0.143, -0.187, 0.305), 0.095, C2, 0, 230))):
            sp.fall_round(fur, f"foref{j}{side}", s, o, a0, a1, 12, L, 0.035, t, f"leg{side}", down=(0, 0.06, -1), spread=0.18, flick=0.1, lift=0.005, thick=0.0045, ridge=0.3, bury_=False, per=4, m=6)
        for j, (o, L, t, a0, a1) in enumerate((((0.155, 0.18 + hy * 0.8, 0.145), 0.075, SH, -178, 178), ((0.152, 0.16 + hy * 0.6, 0.21), 0.085, CR, -178, 178), ((0.142, 0.165, 0.28), 0.095, C2, -40, 170))):
            sp.fall_round(fur, f"hindf{j}{side}", s, o, a0, a1, 12, L, 0.035, t, f"hind{side}", down=(0, 0.06, -1), spread=0.18, flick=0.1, lift=0.005, thick=0.0045, ridge=0.3, bury_=False, per=4, m=6)
    # the tail's plume: falls round it, longest on the outside of the curl
    lu.brush_fur(fur, "plume", TAIL, TAILR, [(0.1, -180, 180, 9, 0.085, SH), (0.22, -180, 180, 10, 0.095, CR), (0.34, -180, 180, 10, 0.1, C2), (0.46, -180, 180, 10, 0.1, CR), (0.58, -180, 180, 10, 0.095, SH), (0.7, -180, 180, 9, 0.085, CR), (0.82, -180, 180, 7, 0.07, C2)],
                 end=(5, 0.07, 0.024, (CR, C2)), spread=0.3, flick=0.16)
    add_hair(fur, F, tones)
    return fur


def add_hair(fur, F, tones):
    """The head's: long falls down the cheeks and the back of the neck, a beard, a moustache and the parted fringe."""
    CR, C2, SH, GR = tones; g = F.g
    kw = dict(flick=0.1, thick=0.0045, wild=0.4, ridge=0.3, sway=0.2, per=4, m=6)
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); at = lambda L: [F.at(np.array(p) * m) for p in L]; way = lambda *W: [F.way(np.array(w, float) * m) for w in W]
        for i, p in enumerate(((0.62, 0.6, -0.42), (0.82, 0.36, -0.5), (0.9, 0.12, -0.55), (0.86, -0.12, -0.6), (0.76, -0.34, -0.66), (0.6, -0.5, -0.74))):
            fur.lay(f"cheekc{side}{i}", at([p])[0], way((0.12 + fur.rs.uniform(-0.12, 0.12), 0.05 + 0.3 * p[1], -1))[0], (0.78 - 0.04 * i) * fur.rs.uniform(0.72, 1.15) * g, 0.17 * fur.rs.uniform(0.85, 1.2) * g, (SH, C2)[i % 2], "head", flick=0.04, lift=0.3, free=0.85, sink=0.5, f=0.42)
        fur.tier(f"cheekb{side}", at([(0.25, 0.9, 0.1), (0.8, 0.6, -0.05), (1.02, 0.12, -0.2), (0.9, -0.35, -0.35), (0.62, -0.62, -0.48)]), way((0.1, 0.5, -1), (0.35, 0.1, -1), (0.15, -0.05, -1)), 9, 0.8 * g, 0.25 * g, C2, "head", lift=0.01, **kw)
        # the beard, the moustache that parts under the nose
        for i, (p, L, t) in enumerate((((0.09, -0.98, -0.7), 0.74, CR), ((0.28, -0.94, -0.7), 0.6, C2), ((0.42, -0.78, -0.68), 0.7, C2), ((0.2, -0.8, -0.8), 0.84, SH), ((0.5, -0.62, -0.72), 0.55, SH))):
            fur.lay(f"beard{side}{i}", at([p])[0], way((0.05 + fur.rs.uniform(-0.16, 0.16), -0.08, -1))[0], L * fur.rs.uniform(0.8, 1.15) * g, 0.14 * fur.rs.uniform(0.85, 1.25) * g, t, "head", flick=0.05, lift=0.2, free=0.85, sink=0.7, f=0.45)
        fur.tier(f"beardb{side}", at([(0.52, -0.4, -0.34), (0.5, -0.8, -0.38), (0.44, -1.1, -0.36), (0.14, -1.36, -0.34)]), way((0.35, 0.1, -1), (0.3, -0.05, -1), (0.35, -0.1, -1)), 7, 0.68 * g, 0.2 * g, CR, "head", lift=0.006, **kw)
        # over the crown to the side, and the fringe over the brow
        fur.tier(f"crownb{side}", at([(0.45, 0.72, 0.7), (0.62, 0.2, 0.82), (0.66, -0.25, 0.78), (0.6, -0.6, 0.62)]), way((0.6, 0.6, -0.8), (0.9, 0.1, -0.8), (0.8, -0.3, -0.7)), 7, 0.5 * g, 0.25 * g, C2, "head", lift=0.03, **kw)
        fur.tier(f"crown{side}", at([(0.04, 0.8, 0.8), (0.05, 0.3, 1.02), (0.05, -0.2, 1.02), (0.05, -0.6, 0.86)]), way((0.6, 0.9, -0.3), (1, 0.1, 0.1), (0.8, -0.55, -0.1)), 7, 0.55 * g, 0.3 * g, CR, "head", lift=0.03, **kw)
        for i, (p, d, L, w, t) in enumerate((((0.08, -0.66, 0.84), (0.42, -0.55, -0.75), 0.72, 0.13, CR), ((0.3, -0.6, 0.82), (0.55, -0.4, -0.75), 0.68, 0.13, C2), ((0.5, -0.45, 0.8), (0.62, -0.2, -0.85), 0.75, 0.13, CR), ((0.05, -0.74, 0.72), (0.12, -0.5, -0.9), 0.5, 0.1, CR))):
            fur.lay(f"fringe{side}{i}", F.at(np.array(p) * m), F.way(np.array(d) * m), L * g, w * g, t, "head", flick=0.1, lift=0.4, free=0.35, sink=0.4, f=0.4)
    P = [F.at((x, 0.85, 0.45 - 0.5 * x * x)) for x in np.linspace(-0.8, 0.8, 9)]
    fur.tier("nape", P, [F.way((-0.3, 0.5, -1)), F.way((0, 0.6, -1)), F.way((0.3, 0.5, -1))], 9, 0.8 * g, 0.3 * g, C2, "head", lift=0.02, **kw)


def add_collar(k):
    """A broad band of leather over the coat, set with iron spikes; a twisted cord of wool under it with its tassel."""
    a = AXIS; e1 = np.array([1.0, 0, 0]); e2 = np.cross(a, e1); n = 60; bones = "body"
    R = lambda t, off=0.0: 0.192 - 0.01 * math.cos(2 * t) + off
    e = lambda t: math.cos(t) * e1 + math.sin(t) * e2
    sec = [(-0.029, -0.012), (-0.031, 0.006), (-0.022, 0.013), (0.022, 0.013), (0.031, 0.006), (0.029, -0.012)]; V, C = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        for h, o in sec:
            V.append(COLLAR + e(t) * R(t, o) + a * h); C.append(mix(srgb(LEATHER)[None], LEATHER2, np.array([0.8 if abs(h) > 0.025 else 0.25 + 0.25 * math.sin(i * 2.7)]))[0])
    m = len(sec); Q = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    mu.tint(k, "collar", outward((np.array(V), Q)), np.array(C), bones, surface="skin")
    for i in range(12):
        t = 2 * math.pi * (i + 0.5) / 12; p = COLLAR + e(t) * R(t, 0.01)
        k.add(f"stud{i}", outward(loft([(p + e(t) * h, r, r, r) for h, r in ((-0.004, 0.0165), (0.006, 0.0165), (0.008, 0.0125), (0.046, 0.0012))], tuple(a), seg=12)), IRON if i % 2 else IRON2, bones, fuse=False, surface="metal")
    n = 40
    for i in range(n):
        t = 2 * math.pi * i / n; r = R(t, 0.004); p = COLLAR - a * 0.044 + e(t) * r; tan = -math.sin(t) * e1 + math.cos(t) * e2; d = unit(*(tan * 0.8 + a * 0.6)); side = unit(*np.cross(d, e(t)))
        V, Q = ell((0, 0, 0), (0.0125, 0.0125, 0.0235), sub=1); M = np.stack([side, np.cross(d, side), d], 1)
        k.add(f"cord{i}", outward((V @ M.T + p, Q)), RED if i % 2 else WOOL, bones, fuse=False, surface="cloth")
    t = min(np.linspace(0, 2 * math.pi, 361), key=lambda t: (COLLAR + e(t) * R(t))[1])
    top = COLLAR - a * 0.05 + e(t) * R(t, 0.024) + (0.004, 0, -0.008); g = 0.085                       # the tassel, as long as g
    k.add("tasselknot", ell(top, (g * 0.3, g * 0.28, g * 0.28), sub=3), RED, bones, fuse=False, surface="cloth")
    k.add("tassel", lathe(top - (0, 0, g * 0.18), (0, 0, -1), [(0, 0), (g * 0.2, 0.0), (g * 0.26, g * 0.25), (g * 0.4, g * 1.02), (g * 0.3, g * 1.08), (0, g * 1.06)], seg=20), RED, bones, fuse=False, surface="cloth")
    k.add("tasselband", lathe(top - (0, 0, g * 0.18), (0, 0, -1), [(0, g * 0.1), (g * 0.27, g * 0.1), (g * 0.29, g * 0.26), (0, g * 0.26)], seg=20), WOOL, bones, fuse=False, surface="cloth")
    for i in range(9):                                                                              # its threads part at the end
        th = 2 * math.pi * i / 9; p = top + (g * 0.3 * math.cos(th), g * 0.3 * math.sin(th), -g * 0.95)
        k.add(f"thread{i}", lick([p + (0, 0, g * 0.3), p, p + (g * 0.07 * math.cos(th), g * 0.07 * math.sin(th), -g * (0.3 + 0.08 * (i % 3)))], [g * 0.08, g * 0.12, 0.0015], (math.cos(th), math.sin(th), 0), 0.6), (RED, WOOL)[i % 3 == 0], bones, fuse=False, surface="cloth")


def add_face(k, F, fur):
    line = lambda name, pts, r, m=(1, 1, 1): sp.crease_line(fur, name, [F.at(np.array(p) * m) for p in pts], r, INK, way=F.way((0.3 * m[0] if name[-1] in "RL" else 0, -1, 0)))
    line("philtrum", ((0, -1.6, -0.26), (0, -1.6, -0.44)), [0.004, 0.004])
    for s, side in ((1, "R"), (-1, "L")):
        line(f"mouth{side}", ((0.0, -1.5, -0.44), (0.12, -1.48, -0.47), (0.24, -1.3, -0.54), (0.32, -1.1, -0.64)), [0.005, 0.0055, 0.005, 0.002], (s, 1, 1))


EYE = f_.smooth([(-1.0, -0.12), (-0.75, 0.26), (-0.15, 0.5), (0.45, 0.42), (1.0, -0.06, 1), (0.72, -0.5), (0.2, -0.78), (-0.35, -0.76), (-0.82, -0.42)])


def mioritar(src, out, palette=None, voxel=VOXEL):
    c = dict(COAT, **(palette or {}))
    k = Kit(src, coat="fur")
    add_body(k, c)
    F = head_frame(k)
    add_head(k, F, c)
    fur = add_coat(k, F, c, voxel)
    add_ears(k, F, c)
    add_collar(k)
    add_face(k, F, fur)
    lu.build(k, skin(F, c), voxel=voxel, smooth=SMOOTH, band=0.006, wband=0.045)
    lu.eyes(k, F, (0.48, -0.92, 0.04), (0.42, -0.9, 0.05), (0.205, 0.198), EYE, sp.stone_eye(white="#E4DCCB", iris="#7A4E2C", lid=0.44, slope=-0.24, drop=-0.08, size=(0.52, 0.6)), c["lid"], INK, rim=INK, up=(0, 0, 1), line=0.16, rimwide=1.15)
    k.export(out)


if __name__ == "__main__":
    mioritar(*args())
