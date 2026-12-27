# Wobbulwark (No. 2202 of our own, grown from Wobbuffet) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wobbulwark.py -- <the export's Wobbulwark.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2202-Wobbulwark.jpg) and its three views: Wobbuffet grown to a bulwark:
# a deeper blue, a head of its own on a great sloping body with two soft flaps at its sides, long heavy arms, round feet
# of three toes, its eyes shut as ever, and over breast and belly a bulging mirror; and its black tail has got up behind
# it, a dark twin of smoke and violet that leans over it with burning eyes and claws held out above its head.
# Its face is the drawing's: two thin lines for eyes, shut and content, two marks of a nose, and great red lips in a long
# smile. The female (wobbulwarkf.py) has them fuller and pink, and lashes: wobbulwark(..., lips=, full=, lash=).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, boxy, sheet, ell, tube, slab, srgb, inside, smoothstep, unit, on_ell, spline, eye_look, outward, polygon, args, sibling

lick = sibling("kirinine").lick
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady

BLUE, BLUE2, DARK, INK = "#34608F", "#4B7AAA", "#274B75", "#101C30"
LIPS, PARTING = "#D8403E", "#7A1C24"
GLASS, GLASS2, SHINE, SHADE = "#9AACC1", "#7F93AE", "#E6F0F8", "#64788F"                  # steel, bright enough to be a mirror
BLACK, VIOLET, VIOLET2, EDGE, EYE = "#14101C", "#33244A", "#3F2D56", "#4E3969", "#F7F3AE"

HC, HR = np.array([0, -0.052, 0.618]), np.array([0.142, 0.136, 0.124])


def add_body(k):
    k.add("belly", ell((0, 0.0, 0.29), (0.222, 0.19, 0.19)), BLUE, "body")
    k.add("breast", ell((0, 0.002, 0.42), (0.205, 0.155, 0.135)), BLUE, "body")
    k.add("nape", ell((0, -0.005, 0.53), (0.142, 0.128, 0.09)), BLUE, "body")
    k.add("back", ell((0, 0.038, 0.45), (0.178, 0.138, 0.235), rot=(6, 0, 0)), BLUE, "body")
    k.add("head", ell(HC, HR), BLUE, "body")
    k.add("jowl", ell(HC + (0, -0.036, -0.058), (0.122, 0.112, 0.062)), BLUE, "body")
    # the flaps at the sides of its head
    k.add("flap", ell((0.178, -0.03, 0.592), (0.088, 0.036, 0.05), rot=(0, 24, -12)), BLUE, "body", mirror=True)
    k.add("thigh", ell((0.132, -0.012, 0.142), (0.112, 0.118, 0.1)), BLUE, "leg{s}", mirror=True)
    k.add("foot", ell((0.146, -0.038, 0.056), (0.088, 0.095, 0.056)), BLUE, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((0.092, -0.128), (0.152, -0.142), (0.21, -0.118))):
        k.add(f"toe{i}", ell((x, y, 0.046), (0.0385, 0.044, 0.0425)), BLUE, "leg{s}", mirror=True)
    # a shade where the mirror is set into it, and paler crowns
    k.paint(lambda P: np.maximum(inside(np.hypot(P[:, 0] / 0.21, (P[:, 2] - 0.285) / 0.176) - 1, 0.03), inside(np.hypot(P[:, 0] / 0.15, (P[:, 2] - 0.448) / 0.09) - 1, 0.03)) * (P[:, 1] < -0.02), DARK, on=["belly", "breast", "nape", "thigh"])
    for s in (1, -1):                                                       # light lying on the shoulders, thighs and brow
        k.paint(lambda P, s=s: 0.75 * inside(np.linalg.norm((P - (0.165 * s, -0.12, 0.165)) / (0.05, 0.06, 0.02), axis=1) - 1, 0.2), BLUE2, on=["thigh"])
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - (0.0, -0.13, 0.722)) / (0.055, 0.07, 0.022), axis=1) - 1, 0.2), BLUE2, on=["head"])
    k.paint(lambda P: 0.6 * inside(0.062 - P[:, 2], 0.012), BLUE2, on=["toe"])
    # the face: a small flat nose; the lips are laid on it after
    k.add("nose", ell(HC + (0, -0.135, 0.024), (0.027, 0.017, 0.015)), BLUE, "body")
    for s in (1, -1):                                                       # the light on its lids
        k.paint(lambda P, s=s: 0.8 * inside(np.hypot((P[:, 0] - 0.052 * s) / 0.013, (P[:, 2] - HC[2] - 0.064 + 0.35 * (P[:, 0] * s - 0.052)) / 0.0085) - 1, 0.4) * (P[:, 1] < -0.1), BLUE2, on=["head"])


def add_arms(k):
    """A mesh of their own: fused to the flanks they hang against, they drag a web of skin when they swing."""
    # the arms: long and heavy, hanging from the shoulder's slope, with three thick fingers
    k.add("shoulder", ell((0.165, -0.002, 0.45), (0.085, 0.085, 0.09)), BLUE, "arm{s}", mirror=True)
    k.add("arm", tube([(0.182, -0.004, 0.45), (0.245, -0.022, 0.36), (0.274, -0.045, 0.262), (0.27, -0.064, 0.2)], [0.074, 0.074, 0.068, 0.062]), BLUE, "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((0.225, -0.1), (0.268, -0.112), (0.306, -0.078))):
        k.add(f"finger{i}", tube([(x, y + 0.02, 0.196), (x + 0.002, y, 0.158), (x, y - 0.004, 0.14)], [0.032, 0.03, 0.027]), BLUE, "arm{s}", mirror=True)
    for s in (1, -1):
        k.paint(lambda P, s=s: 0.75 * inside(np.linalg.norm((P - (0.215 * s, -0.075, 0.465)) / (0.036, 0.09, 0.046), axis=1) - 1, 0.16), BLUE2, on=["shoulder", "arm"])


def add_lips(k, tree, lips, full=1.0, lash=False):
    def at(u, z, off):
        h = tree.ray_cast(Vector((u, -0.6, z)), Vector((0, 1, 0))); return np.array(h[0]) + (0, 0.005 - off, 0)
    z0 = HC[2] - 0.043
    # the smile: a dark line past the corners of the lips, turned up at its ends
    L = [at(x, z0 - 0.004 + 7.5 * abs(x) ** 2.5 * (abs(x) > 0.02), 0.0) for x in np.linspace(-0.1, 0.1, 25)]
    k.add("smile", outward(tube(L, [0.0025] + [0.0056] * 23 + [0.0025], seg=6, per=1)), INK, "body", fuse=False)
    g = full; w = 1 + 0.5 * (g - 1)
    up = [(-0.068, 0.0), (-0.036, 0.0115), (-0.0145, 0.0185), (0.0, 0.0135), (0.0145, 0.0185), (0.036, 0.0115), (0.068, 0.0)]
    k.add("lipup", outward(tube([at(x * w, z0 + z * g, 0.002) for x, z in up], np.array([0.004, 0.0135, 0.0165, 0.015, 0.0165, 0.0135, 0.004]) * g, seg=12, per=3)), lips, "body", fuse=False, surface="skin")
    k.add("liplow", outward(tube([at(x * w, z0 + z * g, 0.004) for x, z in ((-0.058, -0.005), (-0.031, -0.0125), (0.0, -0.0175), (0.031, -0.0125), (0.058, -0.005))], np.array([0.004, 0.0165, 0.0195, 0.0165, 0.004]) * g, seg=12, per=4)), lips, "body", fuse=False, surface="skin")
    # where they meet, a dark line that dips under the bow
    M = np.linspace(-0.062, 0.062, 13); k.add("parting", outward(tube([at(x * w, z0 + (0.0005 - 0.0035 * math.cos(x / 0.0145 * math.pi) * math.exp(-(x / 0.02) ** 2)) * g, (0.0165 * math.sqrt(max(1 - (x / 0.066) ** 2, 0)) - 0.003) * g) for x in M], [0.002] + [0.0052 * g] * 11 + [0.002], seg=6, per=1)), PARTING, "body", fuse=False)
    # the nostrils: two short strokes
    for s in (1, -1):
        k.add(f"nostril{s}", outward(tube([at(x * s, HC[2] + z, 0.003) for x, z in ((0.0075, 0.008), (0.0145, 0.0125), (0.022, 0.0125))], [0.0024, 0.0042, 0.0022], seg=6, per=2)), INK, "body", fuse=False)
        for j, (dx, dz) in enumerate(((0.016, 0.021), (0.027, 0.008)) if lash else ()):
            p, q = at(s * (0.08 + 0.005 * j), HC[2] + 0.0235, 0.001), at(s * (0.088 + dx), HC[2] + 0.024 + dz, 0.007)
            k.add(f"lash{s}{j}", outward(tube([p, (p + q) / 2 - (0, 0.003, 0.0015), q], [0.0052, 0.0046, 0.0012], seg=6, per=3)), INK, "body", fuse=False)


def add_mirror(k):
    """The mirror: two bulges of bright glass, the breast's and the belly's, with what it reflects."""
    k.add("glass", ell((0, -0.106, 0.283), (0.196, 0.14, 0.163)), GLASS, "body", surface="metal")
    def dip(V):                                                                 # one broad bulge, its upper edge sunk in the middle
        V = boxy(2.6)(V); V[:, 2] -= 0.3 * np.exp(-(V[:, 0] / 0.42) ** 2) * np.clip(V[:, 2], 0, 1); return V
    k.add("glasstop", ell((0, -0.1, 0.446), (0.14, 0.08, 0.07), rot=(-14, 0, 0), deform=dip), GLASS, "body", surface="metal")
    x, z = (lambda P: P[:, 0]), (lambda P: P[:, 2])
    k.paint(lambda P: inside(np.abs(np.hypot(x(P) / 0.184, (z(P) - 0.335) / 0.155) - 1.0) - 0.13, 0.03) * inside(z(P) - 0.27, 0.02), GLASS2)            # the ground's dark arc
    k.paint(lambda P: inside(z(P) - 0.168 - 0.6 * np.abs(x(P)) ** 1.5, 0.012), SHADE)
    k.paint(lambda P: inside(np.abs(z(P) - 0.4 + 0.35 * x(P) ** 2 * 6) - 0.007, 0.004), SHADE)                                                      # the fold between them
    k.paint(lambda P: inside(np.abs(np.hypot(x(P) / 0.152, (z(P) - 0.29) / 0.128) - 0.88) - 0.075, 0.02) * inside(x(P) + 0.045, 0.01) * inside(0.215 - z(P), 0.015) * inside(z(P) - 0.385, 0.01), SHINE)    # a window's light down one side
    k.paint(lambda P: inside(np.hypot((x(P) + 0.035) / 0.026, (z(P) - 0.345) / 0.021) - 1, 0.1), SHINE)
    for s in (1, -1):
        k.paint(lambda P, s=s: inside(np.hypot((x(P) - 0.092 * s) / 0.011, (z(P) - 0.452) / 0.03) - 1, 0.12) * (s > 0 or 0.5), SHINE)


SPINE = [(0.02, 0.09, 0.17), (0.15, 0.24, 0.135), (0.25, 0.33, 0.215), (0.305, 0.365, 0.37), (0.31, 0.35, 0.53), (0.285, 0.29, 0.68), (0.262, 0.215, 0.79)]
TH, TR = np.array([0.255, 0.18, 0.83]), np.array([0.112, 0.112, 0.102])


def add_twin(k):
    k.add("twin", tube(SPINE, [0.066, 0.09, 0.108, 0.112, 0.112, 0.11, 0.1]), VIOLET, "tail")
    k.add("twinhead", ell(TH, TR), BLACK, "tail")
    k.add("twinface", ell(TH + (-0.005, -0.045, -0.03), (0.088, 0.075, 0.07)), BLACK, "tail")
    k.paint(lambda P: smoothstep(0.52, 0.68, P[:, 2]), BLACK)
    k.paint(lambda P: smoothstep(0.27, 0.15, P[:, 2]), BLACK)
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 2] - 0.4) - 0.05, 0.09) * inside(0.29 - P[:, 0] + 0.25 * (P[:, 1] - 0.3), 0.05), VIOLET2)
    k.paint(lambda P: 0.75 * np.maximum(smoothstep(0.91, 1.0, P[:, 2]), smoothstep(0.4, 0.44, P[:, 0]) * (P[:, 1] > 0.21)), EDGE, on=["wisp"])
    # its arms: thin, bent at the elbow, their claws held out over the other's head
    for n, A, F in (("a", [(0.35, 0.29, 0.69), (0.425, 0.2, 0.655), (0.388, 0.095, 0.69)], (0.02, -1, -0.12)), ("b", [(0.18, 0.25, 0.7), (0.122, 0.19, 0.732), (0.1, 0.095, 0.79)], (-0.25, -1, -0.05))):
        k.add(f"twinarm{n}", tube(A, [0.04, 0.0275, 0.024]), BLACK, "tail")
        h = np.array(A[-1]); f = unit(*F); s = unit(*np.cross((0, 0, 1), f))
        k.add(f"palm{n}", ell(h + f * 0.012, (0.03, 0.03, 0.021)), BLACK, "tail")
        for i, w in enumerate((-1, 0, 1)):
            p = h + f * 0.022 + s * w * 0.018; d = unit(*(f + s * w * 0.45))
            k.add(f"claw{n}{i}", outward(tube([p, p + d * 0.036 + (0, 0, 0.004), p + d * 0.054 + (0, 0, -0.03), p + d * 0.05 + (0, 0, -0.062)], [0.0145, 0.0135, 0.0105, 0.0012], seg=8, per=3)), VIOLET2, "tail", fuse=False)
    # the smoke that comes off it
    for i, (P, w, c) in enumerate((
            ([(0.2, 0.19, 0.89), (0.165, 0.18, 0.945), (0.178, 0.17, 0.985), (0.218, 0.165, 1.015)], 0.034, EDGE),
            ([(0.3, 0.19, 0.89), (0.335, 0.19, 0.95), (0.315, 0.185, 0.988), (0.35, 0.18, 1.018), (0.425, 0.175, 1.005)], 0.05, VIOLET2),
            ([(0.26, 0.2, 0.9), (0.255, 0.2, 0.95), (0.272, 0.195, 0.985)], 0.036, VIOLET),
            ([(0.36, 0.28, 0.74), (0.42, 0.27, 0.785), (0.408, 0.26, 0.84), (0.432, 0.25, 0.905)], 0.034, EDGE),
            ([(0.37, 0.33, 0.5), (0.435, 0.34, 0.54), (0.452, 0.345, 0.6), (0.442, 0.345, 0.66)], 0.032, VIOLET2),
            ([(0.33, 0.35, 0.23), (0.425, 0.35, 0.262), (0.468, 0.35, 0.335), (0.5, 0.345, 0.43)], 0.042, EDGE),
            ([(0.25, 0.3, 0.13), (0.34, 0.29, 0.112), (0.41, 0.285, 0.135), (0.468, 0.28, 0.19)], 0.034, VIOLET2),
            ([(0.215, 0.27, 0.32), (0.2, 0.285, 0.39), (0.222, 0.28, 0.47)], 0.034, VIOLET),
            ([(0.24, 0.43, 0.27), (0.215, 0.48, 0.34), (0.23, 0.475, 0.43)], 0.036, EDGE),
            ([(0.26, 0.3, 0.86), (0.25, 0.34, 0.9), (0.27, 0.35, 0.965)], 0.036, EDGE),
            ([(0.13, 0.29, 0.13), (0.1, 0.35, 0.13), (0.075, 0.385, 0.185)], 0.03, VIOLET2))):
        L = spline(P, n=9)
        V, F = tube(L, np.interp(np.linspace(0, 1, 9), [0, 0.3, 0.7, 1], [w, w * 0.86, w * 0.5, 0.0085]), seg=12, per=3)
        k.add(f"wisp{i}", (V, F), c, "tail")
    # its eyes: two slits of pale fire that slant down to the nose, burning whatever the other's do
    O = [(-1, -0.95), (-0.45, 0.2), (0.35, 0.85), (1.1, 1.1), (0.92, 0.2), (0.4, -0.55), (-0.3, -0.98)]
    tree = surface_of(k, 0.0098, 3)
    o = polygon(O)
    for s in (1, -1):
        d = unit(0.42 * s, -1, 0.02); p, n = on_ell(TH, TR, d); p = p + (0, 0, -0.008)
        x = unit(*np.cross((0, 0, 1), n)); z = np.cross(n, x); m = 28; G = np.zeros((m + 1, 5, 3))
        for i in range(m + 1):
            q = 2 * math.pi * (i % m) / m; e = o(q) if s > 0 else o(math.pi - q)
            for j, g in enumerate((0.02, 0.3, 0.6, 0.85, 1.0)):
                c = p + x * math.cos(q) * e * g * 0.0385 + z * math.sin(q) * e * g * 0.027
                h = tree.ray_cast(Vector(c + n * 0.2), Vector(-n)); G[i, j] = np.array(h[0]) + n * 0.0025
        k.add(f"twineye{s}", outward(sheet(lambda u, v: G, m + 1, 5, 0.009)), EYE, "tail", fuse=False, glow=EYE)


def look(u, v):
    """Its eye, always shut: one thin line that rises from the nose and bends over, as a contented eye does."""
    c = np.tile(srgb(BLUE), (len(u), 1))
    c[(np.abs(v - (0.12 + 0.2 * u - 0.38 * u * u)) < 0.2 * np.sqrt(np.clip(1 - (u / 0.92) ** 2, 0, 1)))] = srgb(INK)
    return c


def state_look(state):
    if state == "Open":
        return look
    if state == "Fierce":
        def fierce(u, v):
            c = np.tile(srgb(BLUE), (len(u), 1))
            c[(np.abs(v - (0.55 * u - 0.05)) < 0.21 * np.sqrt(np.clip(1 - (u / 0.9) ** 2, 0, 1)))] = srgb(INK)
            return c
        return fierce
    return eye_look(state, look, srgb(BLUE), srgb(INK), line=0.17)


def wobbulwark(src, out, lips=LIPS, full=1.0, lash=False):
    k = Kit(src, coat="scales")
    add_body(k)
    voxel, smooth = 0.0092, 4
    add_lips(k, surface_of(k, voxel, smooth), lips, full, lash)
    k.build(voxel=voxel, smooth=smooth, band=0.005, wband=0.035)
    add_arms(k)
    k.build(voxel=voxel, smooth=smooth, name="arms", band=0.005, wband=0.02)
    add_mirror(k)
    k.build(voxel=0.0088, smooth=5, name="mirror")
    add_twin(k)
    k.build(voxel=0.0098, smooth=3, name="twin", band=0.02)
    d = unit(0.5, -0.84, 0.2); p, _ = on_ell(HC, HR, d)
    E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.0025), d * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        f = state_look(state)
        for s, (q, n) in zip((1, -1), E):
            k.decal(q, n, (0.036, 0.029), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.004, rings=32, segs=96)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    wobbulwark(*args())
