# Beartundra (No. 2614 of our own, grown from Beartic) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/beartundra.py -- <the export's Beartundra.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2614-Beartundra.jpg) and its three-view sheet: Beartic grown to a
# glacier: a hunched giant of a white bear whose head hangs low before its hump, snarling; its beard of ice now a curtain
# of icicles from cheek to cheek and down its breast; down its back, from the hump to the loins and out over the
# shoulders, the new thing, a ridge of glacier ice in broad crystals; ice again crusted on both forearms, small shards
# caught in the coat, and long curved claws of blue ice.
# The bones are Beartic's grown by a seventh. The arms are a mesh of their own, so that they drag no skin off the belly.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
crystal = sibling("borealeon").crystal
ragged, tips = sibling("throjutsu").ragged, sibling("remedino").tips
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
dr = sibling("dryadeon")
seen, stroke = dr.seen, dr.stroke
ease, clip = sibling("aurelias").ease, sibling("somnarna").clip

COAT, SNOW, SHADE, DEEP = "#AECEDB", "#DAEBF1", "#7EA9BB", "#6592A6"
ICE = ("#CFF0F6", "#92D0E0", "#66B0C6", "#3E86A2")
BEARD = ("#EEFBFD", "#B4E2EE", "#86C9DB", "#5AA5BE")
CLAW, CLAWLT, CLAWDK = "#62B6D2", "#C4F3F9", "#3C88A8"
NOSE, NOSELT, MOUTH, TONGUE, TOOTH, INK, EAR, PALE = "#27505F", "#5C8896", "#173B48", "#4E8796", "#F2FAFA", "#0F2C37", "#7FAFC0", "#F4FCFD"

HD = np.array([0, -0.145, 0.672])                                        # the skull's middle


# ==== the body =============================================================================================================
def add_body(b):
    k = b.k
    b.add("belly", ell((0, 0.006, 0.345), (0.168, 0.15, 0.165)), COAT, "body")
    b.add("chest", ell((0, -0.004, 0.5), (0.17, 0.132, 0.125)), COAT, "body")
    b.add("pec", ell((0.066, -0.088, 0.492), (0.085, 0.058, 0.07), rot=(0, 12, 0)), COAT, "body", mirror=True)
    b.add("hump", ell((0, 0.03, 0.612), (0.148, 0.128, 0.098)), COAT, "body")
    b.add("yoke", ell((0.125, 0.01, 0.585), (0.085, 0.09, 0.075)), COAT, "body", mirror=True)
    b.add("rump", ell((0, 0.055, 0.265), (0.14, 0.11, 0.1)), COAT, "body")
    b.add("tail", tube([(0, 0.155, 0.285), (0, 0.185, 0.27), (0, 0.202, 0.245)], [0.036, 0.034, 0.012]), COAT, "body")
    b.add("neck", tube([(0, 0.0, 0.6), (0, -0.06, 0.635), (0, -0.12, 0.665)], [0.118, 0.104, 0.082]), COAT, "head")
    # the legs: great thighs set wide, short shins, broad feet
    b.add("thigh", ell((0.112, -0.012, 0.225), (0.094, 0.108, 0.118), rot=(0, -10, 0)), COAT, "leg{s}", mirror=True)
    b.add("knee", ell((0.13, -0.055, 0.17), (0.072, 0.07, 0.075)), COAT, "leg{s}", mirror=True)
    b.add("shin", tube([(0.133, -0.02, 0.15), (0.142, -0.006, 0.105), (0.146, -0.01, 0.078)], [0.076, 0.069, 0.066]), COAT, "leg{s}", mirror=True)
    b.add("foot", ell((0.15, -0.062, 0.036), (0.075, 0.093, 0.0355)), COAT, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.05, -0.125), (-0.017, -0.143), (0.019, -0.142), (0.051, -0.122))):
        b.add(f"toe{i}", ell((0.15 + x, y, 0.027), (0.0215, 0.024, 0.0245)), COAT, "leg{s}", mirror=True)
    # the head: low and forward, a broad skull, heavy cheeks, a long muzzle over a dropped jaw
    b.add("skull", ell(HD, (0.08, 0.08, 0.066)), COAT, "head")
    b.add("cheek", ell((0.056, -0.128, 0.645), (0.042, 0.056, 0.052)), COAT, "head", mirror=True)
    b.add("brow", tube([(0.014, -0.212, 0.692), (0.042, -0.204, 0.71), (0.069, -0.178, 0.716)], [0.0135, 0.0155, 0.0115]), COAT, "head", mirror=True)
    b.add("muzzle", tube([(0, -0.18, 0.668), (0, -0.23, 0.659), (0, -0.268, 0.652)], [0.052, 0.041, 0.0335]), COAT, "head")
    b.add("lip", ell((0.02, -0.25, 0.641), (0.024, 0.034, 0.021)), COAT, "head", mirror=True)
    b.add("maw", ell((0, -0.188, 0.611), (0.041, 0.056, 0.026), rot=(-14, 0, 0)), MOUTH, "head")
    b.add("jaw", tube([(0, -0.14, 0.594), (0, -0.19, 0.578), (0, -0.228, 0.573)], [0.036, 0.029, 0.0255]), COAT, "head")
    b.add("jawside", tube([(0.046, -0.142, 0.612), (0.034, -0.19, 0.592), (0.016, -0.232, 0.582)], [0.017, 0.0115, 0.0105]), COAT, "head", mirror=True)
    b.add("ear", ell((0.073, -0.112, 0.735), (0.03, 0.019, 0.03), rot=(8, 18, 0)), COAT, "ear{s}", mirror=True)
    # snow on what looks up, a blue shade on what looks down and under
    k.paint(lambda P: 0.7 * smoothstep(0.55, 0.68, P[:, 2]), SNOW, on=["hump", "yoke", "neck", "skull", "brow", "ear", "chest", "cheek", "muzzle"])
    k.paint(lambda P: 0.75 * smoothstep(0.33, 0.06, P[:, 2]), SHADE, on=["thigh", "shin", "knee", "foot", "toe", "rump"])
    k.paint(lambda P: 0.7 * smoothstep(0.34, 0.2, P[:, 2]) * inside(np.abs(P[:, 0]) - 0.1, 0.03), SHADE, on=["belly", "thigh", "rump"])
    k.paint(lambda P: 0.6 * np.exp(-((P[:, 2] - (0.42 + 0.35 * np.abs(P[:, 0]))) / 0.016) ** 2) * inside(P[:, 1] + 0.05, 0.03) * inside(np.abs(P[:, 0]) - 0.13, 0.03), DEEP, on=["pec", "belly", "chest"])
    k.paint(lambda P: inside(np.hypot((np.abs(P[:, 0]) - 0.073 - 0.25 * (P[:, 2] - 0.735)) / 0.0185, (P[:, 2] - 0.737) / 0.0195) - 1, 0.16) * inside(P[:, 1] + 0.112, 0.004), EAR, on=["ear"])
    k.paint(lambda P: 0.55 * np.exp(-((P[:, 0] / 0.012) ** 2)) * inside(np.abs(P[:, 2] - 0.703) - 0.014, 0.008) * inside(P[:, 1] + 0.19, 0.006), DEEP, on=["skull", "brow", "muzzle"])


def add_mouth(b):
    b.add("tongue", outward(ell((0, -0.2, 0.6), (0.024, 0.036, 0.0105), rot=(-10, 0, 0), sub=3)), TONGUE, "head", fuse=False, surface="skin")
    def tooth(n, p, d, l, w):
        d = unit(*d); x = unit(*np.cross(d, (0, 1.0, 0.1))); y = np.cross(d, x); p = np.array(p)
        b.add(n, hull([p + x * w * math.cos(q) + y * w * math.sin(q) for q in np.arange(6) * math.pi / 3] + [p + d * l * 0.55 + (x * math.cos(q) + y * math.sin(q)) * w * 0.62 for q in np.arange(6) * math.pi / 3] + [p + d * l]), TOOTH, "head", fuse=False, surface="shell")
    for s in (1, -1):
        tooth(f"fang{s}", (0.026 * s, -0.254, 0.632), (0, -0.05, -1), 0.034, 0.0078)
        tooth(f"tusk{s}", (0.0215 * s, -0.232, 0.588), (0.05 * s, -0.1, 1), 0.032, 0.0072)
        for i, (x, y) in enumerate(((0.007, -0.276), (0.034, -0.222), (0.038, -0.198))):
            tooth(f"up{s}{i}", (x * s, y, 0.629), (0, 0, -1), 0.015, 0.0062)
        for i, (x, y, z) in enumerate(((0.006, -0.247, 0.592), (0.031, -0.205, 0.596), (0.038, -0.182, 0.603))):
            tooth(f"lo{s}{i}", (x * s, y, z), (0, 0, 1), 0.0135, 0.0058)
    # the nose, broad and wet
    V, F = ell((0, -0.296, 0.67), (0.0285, 0.0175, 0.021), rot=(-14, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.18 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))
    b.add("nose", outward((V, F)), None, "head", tint=ramp((V[:, 2] - 0.655) / 0.034, [(0, INK), (0.45, NOSE), (0.8, NOSE), (1, NOSELT)]), fuse=False, surface="shell")


# ==== the beard ============================================================================================================
def add_beard(b):
    """A curtain of icicles: from under each ear down the cheeks, along the jaw, longest in the middle of the breast."""
    F = np.array([0.35, -0.9, 0.25]); n = 0
    def row(items):
        nonlocal n
        for x, y, z, l, w, lean in items:
            for s in ((1, -1) if x > 0 else (1,)):
                crystal(b, f"icicle{n}", (x * s, y, z), (lean * s, -0.06, -1), F, l * (1 if s > 0 else 0.93), w, "head", seed=n, thick=0.55, peak=0.16, tones=BEARD, root=0.85, sink=0.13); n += 1
    row([(0.076, -0.088, 0.66, 0.12, 0.056, 0.14), (0.08, -0.118, 0.64, 0.155, 0.06, 0.08), (0.072, -0.148, 0.615, 0.16, 0.06, 0.03)])
    row([(0.054, -0.176, 0.59, 0.16, 0.056, 0.0), (0.027, -0.2, 0.57, 0.175, 0.054, 0.0), (0.0, -0.212, 0.565, 0.215, 0.062, 0.02), (0.045, -0.14, 0.585, 0.195, 0.058, 0.03)])
    row([(0.066, -0.166, 0.605, 0.085, 0.04, 0.06), (0.042, -0.202, 0.58, 0.09, 0.038, 0.02), (0.014, -0.222, 0.568, 0.1, 0.038, 0.03)])
    # the fur of the cheeks falls over their roots
    pl = []
    for s in (1, -1):
        for y, z, l in ((-0.075, 0.68, 0.05), (-0.098, 0.668, 0.056), (-0.12, 0.65, 0.054), (-0.142, 0.63, 0.05), (-0.16, 0.612, 0.042)):
            pl.append(((s * (0.098 - 0.3 * max(-0.13 - y, 0)), y, z), (s, -0.25, 0), (0.12 * s, 0.12, -1), l))
    tips(b, "cheektip", pl, SNOW, "head", w=0.03, flat=0.45, off=0.5)


# ==== the glacier ==========================================================================================================
def add_ridge(b, tree):
    """The crystals of its back, broad and unlike one another: tall at the hump, lower and rounder toward the loins, out
    over both shoulders."""
    def back(x, z, lean, l, w, seed, top=False, out=None):
        o, d = ((x, 0.045, 1.2), (0, 0, -1)) if top else ((x, 0.6, z), (0, -1, 0)); q = tree.ray_cast(Vector(o), Vector(d)); p = np.array(q[0])
        crystal(b, f"ridge{seed}", p, out or (x * 2.2, *lean), (0.45, -0.25, 0.85) if top else (0.25, 0.75, 0.6), l, w, "body", seed=seed, thick=0.72, peak=0.5, tones=ICE, root=0.8, sink=0.22)
    T = [(0.012, (0.42, 1.0), 0.185, 0.094), (0.082, (0.38, 1.0), 0.15, 0.08), (-0.066, (0.4, 1.0), 0.16, 0.086), (0.142, (0.3, 0.9), 0.105, 0.062), (-0.134, (0.3, 0.9), 0.11, 0.064)]
    for i, (x, e, l, w) in enumerate(T):
        back(x, 0, e, l, w, i, True)
    M = [(0.05, 0.64, (0.8, 0.95), 0.18, 0.1), (-0.034, 0.645, (0.75, 1.0), 0.165, 0.098), (0.122, 0.612, (0.75, 0.8), 0.14, 0.082), (-0.112, 0.612, (0.75, 0.85), 0.14, 0.084),
         (0.006, 0.585, (0.95, 0.75), 0.16, 0.1), (0.084, 0.562, (0.95, 0.65), 0.145, 0.09), (-0.078, 0.562, (0.95, 0.66), 0.14, 0.09), (0.15, 0.545, (0.8, 0.5), 0.105, 0.066), (-0.146, 0.545, (0.8, 0.5), 0.105, 0.066),
         (0.044, 0.515, (1, 0.5), 0.125, 0.086), (-0.04, 0.51, (1, 0.48), 0.12, 0.084), (0.116, 0.5, (0.95, 0.4), 0.098, 0.07), (-0.114, 0.498, (0.95, 0.4), 0.098, 0.07),
         (0.0, 0.468, (1, 0.35), 0.088, 0.066), (0.072, 0.462, (1, 0.28), 0.076, 0.058), (-0.072, 0.462, (1, 0.28), 0.076, 0.058)]
    for i, (x, z, e, l, w) in enumerate(M):
        back(x, z, e, l, w, 10 + i)
    # the shoulders' own small peaks
    for s in (1, -1):
        for i, (x, y, l, w, o) in enumerate(((0.166, 0.0, 0.092, 0.05, (0.5, -0.05, 1)), (0.186, -0.03, 0.06, 0.036, (0.7, -0.4, 0.8)), (0.194, 0.025, 0.062, 0.038, (0.9, 0.3, 0.75)), (0.142, -0.036, 0.055, 0.034, (0.25, -0.4, 1)))):
            q = tree.ray_cast(Vector((x * s, y, 1.0)), Vector((0, 0, -1)))
            if q[0] is not None:
                crystal(b, f"peak{s}{i}", np.array(q[0]) - (0, 0, 0.004), (o[0] * s, *o[1:]), (0.4, -0.6, 0.6), l, w, "body", seed=40 + i + (s < 0) * 7, thick=0.8, peak=0.45, tones=ICE, root=0.85, sink=0.25)


def shards(b, at, places, bone, tag):
    """Splinters of ice caught in the coat: small lozenges in two tones, laid flat."""
    for i, (u, v, h, w, turn) in enumerate(places):
        q = math.radians(turn); R = lambda x, y: (u + x * math.cos(q) - y * math.sin(q), v + x * math.sin(q) + y * math.cos(q))
        b.add(f"shard{tag}{i}", cutout(at, [R(0, h), R(-w, 0.1 * h), R(0, -h), R(w * 0.15, 0)], 0.0062, 0.012, 0.03), ICE[0], bone, fuse=False, surface="shell")
        b.add(f"shard{tag}{i}b", cutout(at, [R(0, h), R(w * 0.15, 0), R(0, -h), R(w, 0.1 * h)], 0.0062, 0.012, 0.03), ICE[2], bone, fuse=False, surface="shell")


# ==== the coat's tufts =====================================================================================================
def limb_at(tree, A, B, lift0, lift1, wob=0.0, ph=0.0):
    """A sleeve of places round a limb or the trunk: u turns (0 to 1, from behind) about the line A to B, v runs along it;
    wob lets it dip and rise as it goes round."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); f = np.array([0, -1.0, 0]); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    def at(u, v):
        S = u.shape; P = np.zeros((*S, 3))
        for i in np.ndindex(S):
            q = 2 * math.pi * (u[i] - 0.5); o = f * math.cos(q) + s * math.sin(q); c = A + (B - A) * (v[i] + wob * math.sin(2 * q + ph) + 0.5 * wob * math.sin(5 * q + 2 * ph)); h = tree.ray_cast(Vector(c + o * 0.32), Vector(-o))
            r = (np.array(h[0]) - c) @ o if h[0] is not None else 0.05
            P[i] = c + o * (r + lift0 + (lift1 - lift0) * min(v[i] * 1.6, 1.0))
        k = np.array([0.25, 0.5, 0.25])
        for _ in range(3):
            P[1:-1] = P[:-2] * k[0] + P[1:-1] * k[1] + P[2:] * k[2]
        return P
    return at


def shaded(P, arm):
    """The coat's own colour at a place, as it is painted: snow above, blue shade below."""
    z = P[:, 2]; m = lambda a, c, t: a * (1 - t[:, None]) + srgb(c) * t[:, None]; C = np.tile(srgb(COAT), (len(P), 1))
    if arm:
        return m(m(C, SNOW, 0.65 * smoothstep(0.52, 0.62, z)), SHADE, 0.7 * smoothstep(0.4, 0.22, z))
    return m(m(C, SNOW, 0.7 * smoothstep(0.55, 0.68, z)), SHADE, 0.75 * smoothstep(0.33, 0.06, z) * (z < 0.4))


def hem(b, name, tree, A, B, teeth, deep, bone, seed, wob=0.14, rise=0.011, nu=121, nv=7, a=(0.0, 1.0), arm=False, lit=0.3, **kw):
    """A fall of fur: it leaves the coat unseen, in the coat's own colour, and ends in torn points a little paler."""
    ragged(b, name, limb_at(tree, A, B, -0.0125, rise, wob, seed * 1.3), teeth, deep, [(0, COAT), (1, COAT)], bone, seed, nu=nu, nv=nv, thick=0.0105, a=a, surface="fur", **kw)
    v = np.tile(np.linspace(0, 1, nv), nu * 2)
    for p in b.k.parts[-(2 if kw.get("mirror") else 1):]:
        C = shaded(p["V"], arm); w = (smoothstep(0.35, 1.0, v) * lit)[:, None]; p["tint"] = C * (1 - w) + srgb(SNOW) * w


def add_fur(b, trunk, leg):
    """The shag, in a few short falls of fur close to the coat: the mantle under the ridge and the breast's."""
    hem(b, "mantle", trunk, (0, 0.01, 0.49), (0, 0.012, 0.36), 13, 0.4, "body", 3, 0.1, 0.007, a=(-0.3, 0.3))
    hem(b, "breast", trunk, (0, 0.0, 0.49), (0, 0.0, 0.385), 11, 0.4, "body", 8, 0.14, nu=91, a=(0.32, 0.68))


# ==== the arms, a mesh of their own ========================================================================================
SHO, ELB, WRI, PAW = np.array([0.176, 0.004, 0.545]), np.array([0.243, 0.004, 0.418]), np.array([0.262, -0.052, 0.292]), np.array([0.262, -0.074, 0.236])


def add_arms(b):
    k = b.k
    b.add("delt", ell(SHO + (0.004, 0, 0.0), (0.088, 0.086, 0.09), rot=(0, -20, 0)), COAT, "arm{s}", mirror=True)
    b.add("upper", tube([SHO, (SHO + ELB) / 2 + (0.01, 0.004, 0), ELB], [0.078, 0.074, 0.066]), COAT, "arm{s}", mirror=True)
    b.add("bicep", ell((0.225, -0.034, 0.468), (0.055, 0.05, 0.066), rot=(0, -20, 0)), COAT, "arm{s}", mirror=True)
    b.add("fore", tube([ELB, ELB * 0.55 + WRI * 0.45 + (0.006, 0, 0), WRI], [0.066, 0.07, 0.058]), COAT, "arm{s}", mirror=True)
    b.add("paw", ell(PAW, (0.064, 0.058, 0.05)), COAT, "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.036, -0.03), (-0.004, -0.046), (0.028, -0.04), (0.052, -0.012))):
        b.add(f"knuckle{i}", ell(PAW + (x, y, -0.022), (0.0215, 0.023, 0.024)), COAT, "arm{s}", mirror=True)
    b.add("thumb", ell(PAW + (-0.054, 0.008, -0.004), (0.021, 0.023, 0.026)), COAT, "arm{s}", mirror=True)
    k.paint(lambda P: 0.65 * smoothstep(0.52, 0.62, P[:, 2]), SNOW); k.paint(lambda P: 0.7 * smoothstep(0.4, 0.22, P[:, 2]), SHADE)
    al = k.parts[:]; k.parts = [p for p in al if p["name"].endswith("R")]; one = b.skin(0.0088, 4); k.parts = al; tree = b.skin(0.0088, 4)
    hem(b, "cuff", one, ELB * 0.35 + WRI * 0.65, PAW * 0.95 + WRI * 0.05, 12, 0.4, "arm{s}", 23, 0.14, 0.007, arm=True, mirror=True)
    for s, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([s, 1, 1.0])
        def claw(n, p, d, l, r):
            p = p * m; d = unit(*(np.array(d) * m)); c = unit(0.05 * s, -0.75, 0.2)
            L = [p - d * 0.012, p + d * l * 0.3 + c * l * 0.11, p + d * l * 0.68 + c * l * 0.1, p + d * l - c * l * 0.12]
            V, F = tube(L, [r * 0.92, r, r * 0.62, 0.0012], seg=10, per=5); V2 = V.copy()
            t = np.clip((V - p) @ d / l, 0, 1); up = ((V - p) @ c) / r * 0.12
            b.add(n, outward((V2, F)), None, bone, tint=ramp(np.clip(t + up, 0, 1), [(0, CLAWDK), (0.2, CLAW), (0.6, CLAW), (1, CLAWLT)]), fuse=False, surface="shell")
        for i, (x, y, dx, dy, l) in enumerate(((-0.036, -0.046, -0.12, -0.32, 0.096), (-0.004, -0.063, -0.02, -0.36, 0.108), (0.028, -0.056, 0.1, -0.33, 0.106), (0.055, -0.024, 0.26, -0.2, 0.094))):
            claw(f"claw{s}{i}", PAW + (x, y, -0.034), (dx, dy, -1), l, 0.0148)
        claw(f"spur{s}", PAW + (-0.064, -0.002, -0.014), (-0.22, -0.3, -1), 0.078, 0.0135)
        # the crust of ice on the forearm's outer side, and the crystals that stand up out of it
        ax = unit(*((ELB - WRI) * m)); ou = unit(0.8 * s, -0.6, 0.0); ou = unit(*(ou - ax * (ou @ ax))); c0 = (ELB * 0.35 + WRI * 0.65) * m
        at = seen(tree, c0, ou, up=ax)
        O = [(-0.048, -0.066), (-0.03, -0.074), (-0.012, -0.058), (0.012, -0.075), (0.036, -0.062), (0.05, -0.04), (0.046, -0.01), (0.055, 0.016), (0.036, 0.034), (0.03, 0.062), (0.008, 0.046), (-0.012, 0.07), (-0.026, 0.04), (-0.05, 0.036), (-0.044, 0.006), (-0.056, -0.02)]
        b.add(f"crust{s}", cutout(at, O, 0.0075, 0.014, 0.02), ICE[1], bone, fuse=False, surface="shell")
        b.add(f"crustb{s}", cutout(at, [(-0.034, -0.05), (0.0, -0.045), (0.024, -0.052), (0.034, -0.02), (0.022, 0.012), (0.0, 0.022), (-0.028, 0.014), (-0.038, -0.02)], 0.0105, 0.012, 0.02), ICE[2], bone, fuse=False, surface="shell")
        for i, (u, v, l, w, lu) in enumerate(((0.028, 0.012, 0.125, 0.05, 0.3), (-0.012, 0.022, 0.098, 0.046, 0.0), (0.012, -0.03, 0.094, 0.044, 0.12), (-0.036, -0.012, 0.075, 0.038, -0.25), (0.04, -0.036, 0.075, 0.036, 0.45), (-0.02, -0.05, 0.056, 0.032, -0.1))):
            p = at([u], [v], [0.0])[0]; x = np.cross(ax, ou)
            crystal(b, f"spike{s}{i}", p, ax * 1.0 + ou * 0.62 + x * lu * 0.6, ou, l, w, bone, seed=70 + i + (s < 0) * 9, thick=0.72, peak=0.42, tones=ICE, root=0.85, sink=0.22)
        shards(b, seen(tree, SHO * m, unit(0.75 * s, -0.65, 0.2)), [(-0.02 * s, 0.03, 0.017, 0.0115, 20), (0.02 * s, 0.012, 0.013, 0.009, -10), (0.0, -0.028, 0.014, 0.009, 30)], bone, f"a{s}")


ALMOND = [(-1.02, -0.72), (-0.45, -0.12), (0.15, 0.3), (0.72, 0.68), (1.04, 0.72), (0.86, 0.05), (0.42, -0.52), (-0.2, -0.86), (-0.72, -0.92)]


def look(u, v):
    C = np.tile(srgb(PALE), (len(u), 1)); C[np.hypot((u + 0.02) / 0.23, (v + 0.12) / 0.42) < 1] = srgb(INK)
    return C


def beartundra(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0088, 4)
    al = k.parts[:]; k.parts = [p for p in al if p["bone"] == "body"]; trunk = b.skin(0.0088, 4); k.parts = al
    add_mouth(b); add_beard(b); add_ridge(b, trunk)
    al = k.parts[:]; k.parts = [p for p in al if p["bone"] == "legR"]; leg = b.skin(0.0088, 4); k.parts = al; add_fur(b, trunk, leg)
    legs = [seen(tree, (0.13 * s, -0.05, 0.2), unit(0.55 * s, -0.83, 0.05)) for s in (1, -1)]
    for s, at in zip((1, -1), legs):
        shards(b, at, [(0.0, 0.03, 0.022, 0.0115, 12 * s), (0.022 * s, -0.012, 0.014, 0.008, -8 * s), (0.02 * s, -0.09, 0.013, 0.008, 5)], "legR" if s > 0 else "legL", f"l{s}")
    shards(b, seen(trunk, (0, -0.1, 0.36), (0.3, -0.95, 0)), [(0.07, 0.04, 0.015, 0.0095, 25), (-0.085, -0.02, 0.013, 0.008, -20), (0.055, 0.12, 0.012, 0.009, 60)], "body", "b")
    for s in (1, -1):
        for i, (x, y) in enumerate(((-0.05, -0.142), (-0.017, -0.16), (0.019, -0.159), (0.051, -0.139))):
            p = np.array([(0.15 + x) * s, y, 0.031]); d = unit(x * 1.6 * s, -1, -0.2)
            V, F = tube([p - d * 0.008, p + d * 0.018 + (0, 0, 0.004), p + d * 0.046 - (0, 0, 0.0095)], [0.0125, 0.0125, 0.0012], seg=9, per=4)
            b.add(f"toeclaw{s}{i}", outward((V, F)), None, "legR" if s > 0 else "legL", tint=ramp(np.clip((V - p) @ d / 0.046, 0, 1), [(0, CLAWDK), (0.3, CLAW), (1, CLAWLT)]), fuse=False, surface="shell")
    # the head a little larger than drawn, or it is lost under the hump at the game's size
    c, big = np.array([0, -0.05, 0.635]), 1.14
    for p in k.parts:
        if p["bone"][:3] in ("hea", "ear") and p["name"] != "neck":
            p["V"] = c + (p["V"] - c) * big
    P0 = k.paints; k.paints = [((lambda P, m=m: m(np.where((P[:, 1] < -0.1)[:, None] * (P[:, 2] > 0.6)[:, None], c + (P - c) / big, P))), q, o) for m, q, o in P0]
    b.build(voxel=0.0096, smooth=4, band=0.006, wband=0.045)
    n = unit(0.6, -0.78, 0.2); p = c + (np.array([0.0475, -0.206, 0.689]) - c) * big
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        O, st = (clip(ALMOND, 0.06, 0.6), "Open") if state == "Fierce" else (ALMOND, state)
        lay_eyes(k, st, E, (0.034, 0.0225), O, look, "#C2DAE4", INK, rimwide=1.22, shut=1.0, line=0.2, rings=21, segs=80)
    k.eye_states(lay)
    add_arms(b); b.build(voxel=0.0096, smooth=4, band=0.006, wband=0.045, name="arms")
    ease(k.ob, {"arm": 0.75})
    k.export(out)


if __name__ == "__main__":
    beartundra(*args())
