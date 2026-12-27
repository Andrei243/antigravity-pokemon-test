# Naiadeon (No. 2134 of our own, grown from Vaporeon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/naiadeon.py -- <the export's Naiadeon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2134-Naiadeon.jpg): Vaporeon grown out of the pond into the tide: its
# blue sunk to deep teal, its frilled collar become a mane of fins, webs hung on dark rays, that stands over the crown,
# opens in a fan behind each cheek, falls down either side of the breast and streams back off the neck in long waves; a
# fin the whole length of its back, a tail that arches over and ends in one great pleated fluke, webbed feet, a
# breast gone pale from the chin to between the forelegs, and lines of water running over shoulder, flank and thigh.
#
# WRITTEN TO BE GROWN FROM (sibling("naiadeon")): the eight evolutions of Eevee's evolutions are one family and stand on
# what is here first: Frame (where one species' trunk, legs and head stand), add_trunk, add_paws, add_head, family_eyes
# and Lines. Each takes the kit, the frame and its colours and names no bone that only one of them has. Import those from
# here (fulgureon.py, pyreon.py and the five after them do); what is Naiadeon's alone comes after them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, on_ell, spline, outward, sibling, args


# ==== the family's =========================================================================================================
class Frame:
    """
    Where one of the family stands: leg_x the legs' distance from the middle, fore_y and hind_y where they stand, back
    and belly the trunk's top and underside, girth half the trunk's width, stout how thick the legs are (1: Naiadeon's),
    head the skull's middle and size its measure (1: a skull 0.2 wide), snout how long, wide and deep the muzzle is
    against the family's own.
    """

    def __init__(s, leg_x, fore_y, hind_y, back, belly, girth, head, size=1.0, stout=1.0, snout=(1.0, 1.0, 1.0)):
        s.leg_x, s.fore_y, s.hind_y, s.back, s.belly, s.girth, s.stout, s.size, s.snout = leg_x, fore_y, hind_y, back, belly, girth, stout, size, snout
        s.H, s.HR = np.array(head, float), np.array([0.1, 0.102, 0.09]) * size

    def at(s, x, y, z):
        """A place on the head, from the skull's middle, in the family's measure."""
        return s.H + np.array([x, y, z]) * s.size


def add_trunk(k, f, coat, neck_bone="head"):
    """A deep chest, a waist drawn up a little, a round rump, broad shoulders and haunches fused over the upper half of each
    leg, short tapering shins, the hocks set back, and a thick neck."""
    zc, d, g, x, w = (f.back + f.belly) / 2, (f.back - f.belly) / 2, f.girth, f.leg_x, f.stout
    k.add("chest", ell((0, f.fore_y + 0.012, zc + 0.006), (g, 0.098, d * 1.14)), coat, "body")
    k.add("middle", ell((0, (f.fore_y + f.hind_y) / 2, zc + 0.008), (g * 0.86, (f.hind_y - f.fore_y) * 0.66, d * 0.94)), coat, "body")
    k.add("rump", ell((0, f.hind_y - 0.008, zc + 0.008), (g * 0.94, 0.088, d * 1.0)), coat, "body")
    b = f.belly
    k.add("shoulder", ell((x - 0.004, f.fore_y + 0.006, b + 0.03), (0.047 * w, 0.058 * w, 0.085)), coat, "leg{s}", mirror=True)
    k.add("leg", tube([(x - 0.002, f.fore_y + 0.008, b + 0.02), (x + 0.002, f.fore_y + 0.012, b * 0.6), (x + 0.004, f.fore_y + 0.002, b * 0.3), (x + 0.005, f.fore_y - 0.004, 0.034)],
                      [0.048 * w, 0.041 * w, 0.034 * w, 0.033 * w]), coat, "leg{s}", mirror=True)
    k.add("thigh", ell((x + 0.002, f.hind_y + 0.002, b + 0.026), (0.059 * w, 0.08 * w, 0.1)), coat, "hind{s}", mirror=True)
    k.add("hind", tube([(x, f.hind_y + 0.004, b + 0.0), (x + 0.004, f.hind_y + 0.034, b * 0.62), (x + 0.005, f.hind_y + 0.036, b * 0.4), (x + 0.006, f.hind_y + 0.014, 0.034)],
                       [0.057 * w, 0.041 * w, 0.032 * w, 0.033 * w]), coat, "hind{s}", mirror=True)
    k.add("neck", tube([(0, f.fore_y + 0.03, f.back - 0.05), (0, f.fore_y - 0.02, (f.back + f.H[2]) / 2 - 0.02), f.at(0, 0.03, -0.03)], [0.078 * w ** 0.5, 0.066 * w ** 0.5, 0.064 * f.size]), coat, neck_bone)


def add_paws(k, f, coat, claw, web=None, claws=True):
    """The feet: a round paw of three toes; or, with a colour for its web, a fin of a foot, its toes long and spread."""
    w = f.stout
    for nm, bone, y in (("paw", "leg{s}", f.fore_y - 0.018), ("hpaw", "hind{s}", f.hind_y + 0.002)):
        x = f.leg_x + 0.006
        k.add(nm, ell((x, y, 0.023), (0.038 * w, 0.043 * w, 0.025)), coat, bone, mirror=True)
        for i, a in enumerate((-32, 0, 32) if web else (-20, 0, 20)):
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
            L = (0.074 if web else 0.045) * w
            p = np.array([x, y + 0.004, 0.019])
            k.add(f"{nm}toe{i}", tube([p, p + d * L * 0.6, p + d * L - (0, 0, 0.005)], [0.017 * w, 0.0165 * w, 0.0145 * w if not web else 0.0125]), coat, bone, mirror=True)
            if claws:
                t = p + d * (L + 0.004); c = 0.7 if web else 1.0
                k.add(f"{nm}claw{i}", outward(tube([t, t + d * 0.016 * w * c, t + d * 0.029 * w * c - (0, 0, 0.012 * c)], [0.0105 * w * c, 0.008 * w * c, 0.0012], seg=7, per=2)), claw, bone, fuse=False, mirror=True, surface="shell")
            if web and i < 2:
                e = np.array([math.sin(q + 0.28), -math.cos(q + 0.28), 0])
                k.add(f"{nm}web{i}", outward(ell(p + e * L * 0.55 - (0, 0, 0.006), (0.02, L * 0.42, 0.0065), rot=(0, 0, a + 16), sub=2)), web, bone, fuse=False, mirror=True, surface="skin")


def add_head(k, f, coat):
    """The family's head: a broad round skull, full cheeks and a short tapering muzzle set a little down."""
    L, W, D = f.snout
    s = f.size
    k.add("head", ell(f.H, f.HR), coat, "head")
    k.add("cheek", ell(f.at(0.047, -0.04, -0.032), (0.05 * s, 0.056 * s, 0.045 * s)), coat, "head", mirror=True)
    def taper(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.26 * t; V[:, 2] *= 1 - 0.18 * t
        return V
    k.add("muzzle", ell(f.at(0, -0.075 - 0.02 * L, -0.033), (0.053 * W * s, 0.086 * L * s, 0.043 * D * s), rot=(8, 0, 0), deform=taper), coat, "head")


ALMOND = [(-1.0, -0.6), (-0.55, 0.1), (0.0, 0.6), (0.55, 0.84), (1.0, 0.8), (0.95, 0.15), (0.5, -0.5), (-0.05, -0.8), (-0.6, -0.82)]


def iris(colour, deep, pupil, light=None, slit=0.36):
    """The look of the family's eye: all iris, darker round its edge and paler below, a round pupil and a white glint."""
    C, D, P, W = srgb(colour), srgb(deep), srgb(pupil), srgb(light or colour)
    def eye(u, v):
        c = np.tile(C, (len(u), 1))
        c[v < -0.28 + 0.2 * u * u] = W
        c[np.hypot(u / 0.98, (v + 0.02) / 0.92) > 0.86] = D
        c[np.hypot((u - 0.02) / slit, (v - 0.06) / 0.56) < 1] = P
        c[np.hypot((u + 0.26) / 0.19, (v - 0.34) / 0.22) < 1] = (1, 1, 1)
        return c
    return eye


def family_eyes(k, f, look, lid, rim, half=(0.032, 0.027), d=(0.6, -0.79, 0.12), out_=(0.0, 0.0, 0.0), outline=ALMOND, rimwide=1.24, line=0.18, also=None):
    """The family's eyes in their five states: almonds lifted at their outer corners in one dark line, whose lids are the
    coat's own colour. After build(). half and out_ are in the family's measure. also(state): marks of a species' own that
    come and go with a state (a lash, a streak), laid before the eye."""
    lay = sibling("pincerex").lay_eyes
    steady = sibling("tripluma").steady
    n = unit(*d)
    p = on_ell(f.H, f.HR, d)[0] + np.array(out_) * f.size
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    h = (half[0] * f.size, half[1] * f.size)
    def states(state):
        if also:
            also(state)
        lay(k, state, E, h, outline, look, lid, rim, rimwide=rimwide, shut=1.18, line=line, rings=24, segs=72)
    k.eye_states(states)


def add_mouth(k, f, ink, wide=0.036, z=-0.05, smile=0.35):
    """One quiet line from under the nose back along each side of the muzzle, turned up at its end."""
    L = f.snout[0]
    k.decal(f.at(0.034 * f.snout[1], -0.108 - 0.022 * L, z), unit(0.86, -0.5, -0.22), (wide * f.size, 0.0044 * f.size), ink, up=(-0.05, smile * -0.35, 1), eps=0.003, rings=5, segs=36, mirror=True)


class Lines:
    """Lines and marks drawn from the side as (y, z), laid on the fused body as crisp inlays on both its sides (kirinine's)."""

    def __init__(s, k, voxel, smooth):
        q = sibling("kirinine")
        s.k, s.q, s.tree = k, q, q.surface_of(k, voxel, smooth)

    def __call__(s, name, pts, half, colour, bone, thick=0.0068, n=None):
        L = spline([(y, z, 0) for y, z in pts], n=n or max(6 * len(pts), 13))[:, :2]
        t = np.linspace(0, 1, len(L))
        s.q.inlay(s.k, s.tree, name, L, np.maximum(half * np.sin(np.pi * (0.06 + 0.9 * t)) ** 0.6, 0.0012), colour, bone, thick=thick)


# ==== Naiadeon's own =======================================================================================================
COAT, DEEP, THROAT = "#2A6B77", "#1B4F5D", "#A9B9BC"
FINS = ("#2C767E", "#4B989B", "#7DBFB9", "#C2EBE3")
WAVES = FINS[:3] + ("#ABDDD4",)                             # the mane's streaming waves, their hems not so near white
FANS = ("#3C858B", "#5FA9AB", "#8FCBC6", "#BFE8E0")
RIB, WAVE, WAVE2 = "#1C5560", "#D3E8EE", "#93BBD8"
INK, NOSE = "#0D222C", "#163C48"

NAIAD = Frame(leg_x=0.058, fore_y=-0.1, hind_y=0.15, back=0.41, belly=0.236, girth=0.077, head=(0, -0.19, 0.64), size=0.79, stout=0.84, snout=(1.1, 0.96, 0.95))


def billow(k, name, bone, rays, tones=FINS, bite=0.1, thick=0.0085, rib=0.0062, mirror=False, n=5, puff=0.0, tips=(), draw=0.24, ribs=None):
    """
    A soft fin that streams: a web hung on rays (each a line of points from its root), pleated between them (puff: how far
    it stands out there, in units), its edge in round lobes, in four tones from root to edge; tips: the
    rays that run on past the edge, the web drawn out with them to a wisp, by draw of their length. ribs: the rays that
    show dark, all of them unless told.
    """
    R = [spline(r, n=17) for r in rays]; m = len(R)
    up = unit(*np.cross(R[-1][8] - R[0][8], R[m // 2][16] - R[m // 2][0]))
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i
        E = 1 - bite * (0.5 - 0.5 * np.cos(2 * np.pi * g))
        if len(tips):
            far = np.abs(x[..., None] - np.array(tips, float)).min(-1)
            E = E * (1 - draw * (1 - np.exp(-(far / 0.17) ** 1.15)))
        q = np.clip(u * E, 0, 1) * 16
        A = np.stack([np.stack([np.interp(q, np.arange(17), r[:, c]) for c in range(3)], -1) for r in R])
        a = np.take_along_axis(A, i[None, ..., None], 0)[0]; b = np.take_along_axis(A, i[None, ..., None] + 1, 0)[0]
        return a + (b - a) * g[..., None] + (puff * np.sin(np.pi * g) * np.sin(np.pi * np.clip(u, 0, 1) * 0.62))[..., None] * up
    U = (0.0, 0.4, 0.68, 0.88, 1.0)
    for c in range(4):
        V, F = outward(sheet(lambda u, v: at(U[c] + (U[c + 1] - U[c]) * u, 0.002 + 0.996 * v), 4 if c == 0 else 3, n * (m - 1) + 1, thick * (1 - 0.12 * c)))
        V, ends = list(V), 2 * (n * (m - 1))                         # the bands' ends get points of their own, so the light runs on
        for i in range(len(F) - ends, len(F)):
            V += [V[g] for g in F[i]]; F[i] = list(range(len(V) - 4, len(V)))
        k.add(f"{name}web{c}", (np.array(V), F), tones[c], bone, fuse=False, mirror=mirror, surface="skin")
    for j in (range(m) if ribs is None else ribs):
        k.add(f"{name}rib{j}", outward(tube(R[j][:16:3] if not len(tips) else spline(R[j][:12], n=6), np.array([1, 1, 0.95, 0.8, 0.55, 0.3]) * rib, seg=6, per=2)), RIB, bone, fuse=False, mirror=mirror, surface="skin")


def add_fins(k, f):
    at = f.at
    webbed = sibling("typhonarch").fin

    def stream(b, d, L, lift=0.0, wave=1.0):
        """A ray that streams: it sinks, swells, sinks again and flicks up at its end."""
        b, d = np.array(b, float), unit(*d)
        up = np.array([0, 0, 1.0]); up = unit(*(up - d * (up @ d)))
        return [b, b + d * L * 0.26 - up * L * 0.05 * wave, b + d * L * 0.52 + up * L * (0.06 * wave + lift * 0.3), b + d * L * 0.78 + up * L * (0.02 * wave + lift * 0.6), b + d * L + up * L * (0.1 * wave + lift)]

    # the mass under it, over the nape and down the neck
    k.add("mane", ell(at(0, 0.055, 0.0), (0.069, 0.06, 0.072)), FINS[0], "head")
    k.add("manelow", tube([at(0, 0.075, -0.05), (0, -0.092, 0.515), (0, f.fore_y + 0.012, 0.435)], [0.058, 0.055, 0.066]), FINS[0], "head")

    # a fan behind each cheek, on the ears' bones: this one is webbed from point to point
    R = []
    for d, L in (((0.42, 0.1, 1.0), 0.145), ((0.72, 0.28, 0.72), 0.155), ((0.92, 0.42, 0.28), 0.145), ((0.95, 0.45, -0.2), 0.12), ((0.7, 0.35, -0.62), 0.095)):
        d = unit(*d); b = at(0.084, 0.002, 0.012) + d * 0.004; L = L * 0.9
        R.append([b, b + d * L * 0.5 + (0, 0.004, 0.004), b + d * L + (0, 0.012, 0.008)])
    webbed(k, "fan", "ear{s}", R, cut=0.24, tones=FANS, mirror=True, rib=0.007, thick=0.0085, n=4)

    # the crest: from the brow back over the crown, a pair that lean apart
    R = [stream(at(x, y, z), d, L, lift=l) for (x, y, z), d, L, l in (((0.016, -0.05, 0.07), (0.08, 0.42, 1), 0.095, 0.1), ((0.022, -0.02, 0.08), (0.16, 0.75, 1), 0.155, 0.08), ((0.026, 0.015, 0.078), (0.2, 1, 0.8), 0.2, 0.08), ((0.032, 0.045, 0.06), (0.26, 1, 0.5), 0.245, 0.1))]
    billow(k, "crest", "head", R, mirror=True, bite=0.1, tips=(0, 1, 3), n=5)

    # the mane's waves on each side, one over another down the whole of the neck
    N = lambda x, y, z: np.array([x, y, z])
    billow(k, "wave0", "head", [stream(at(*b), d, L, lift=l) for b, d, L, l in (((0.05, 0.03, 0.068), (0.26, 1, 0.38), 0.33, 0.08), ((0.068, 0.03, 0.042), (0.36, 1, 0.2), 0.36, 0.05), ((0.08, 0.025, 0.012), (0.42, 1, 0.04), 0.41, 0.07), ((0.084, 0.02, -0.022), (0.44, 1, -0.14), 0.3, 0.0))],
           mirror=True, tones=WAVES, bite=0.1, puff=0.008, tips=(0, 2), draw=0.3, n=7)
    billow(k, "wave1", "head", [stream(at(*b), d, L, lift=l) for b, d, L, l in (((0.078, 0.02, -0.012), (0.3, 1, 0.06), 0.35, 0.04), ((0.084, 0.015, -0.05), (0.36, 1, -0.05), 0.41, 0.07), ((0.08, 0.02, -0.1), (0.36, 1, -0.2), 0.35, 0.05), ((0.072, 0.03, -0.15), (0.32, 1, -0.34), 0.25, 0.0))],
           mirror=True, tones=WAVES, bite=0.1, puff=0.008, tips=(1,), draw=0.3, n=7)
    billow(k, "wave2", "head", [stream(b, d, L, lift=l) for b, d, L, l in ((N(0.05, -0.1, 0.535), (0.3, 1, 0.0), 0.3, 0.04), (N(0.056, -0.098, 0.495), (0.36, 1, -0.1), 0.35, 0.07), (N(0.06, -0.092, 0.455), (0.4, 1, -0.22), 0.27, 0.03), (N(0.06, -0.085, 0.43), (0.42, 1, -0.4), 0.17, 0.0))],
           mirror=True, tones=WAVES, bite=0.1, puff=0.008, tips=(1,), draw=0.3, n=7)
    # and down the nape: broad aprons that hang one over the next from the crown to the withers, in tones that lie near one
    # another, so that from behind it is one fall of fins and not a ladder of hems
    for r, (z, L, w) in enumerate(((-0.15, 0.165, 0.07), (-0.055, 0.2, 0.078), (0.045, 0.2, 0.07))):
        R = []
        for i, x in enumerate((-1, -0.4, 0.4, 1)):
            b = at(x * w, 0.122 - 0.055 * x * x - 0.016 * (r == 2), z); d = unit(x * 0.42, 0.55, -1.0 if r else -0.8); L2 = L * (1.0 + 0.14 * (-1) ** (i + r))
            R.append([b, b + d * L2 * 0.4 + (0, 0.012, 0), b + d * L2 * 0.72 + (0, 0.012, 0), b + d * L2 + (0, 0.045, 0.014)])
        billow(k, f"apron{r}", "head", R, tones=(FINS[0], FINS[0], FINS[1], FINS[2]), bite=0.12, puff=-0.008, n=6, tips=((1, 3), (0, 2), (1, 3))[r])

    # what falls from it down either side of the breast
    R = []
    for (x, y, z), d, L in (((0.058, -0.045, -0.055), (0.2, -0.12, -1), 0.25), ((0.07, -0.015, -0.055), (0.32, -0.06, -1), 0.31), ((0.077, 0.012, -0.06), (0.38, 0.12, -1), 0.28), ((0.078, 0.035, -0.07), (0.44, 0.36, -1), 0.23)):
        b, d = at(x, y, z), unit(*d)
        R.append([b, b + d * L * 0.35 + (0.014, -0.008, 0), b + d * L * 0.7 + (0.0, 0.004, 0), b + d * L + (0.014, -0.006, 0)])
    billow(k, "fall", "head", R, mirror=True, bite=0.1, puff=0.006, tips=(1, 3), n=5)

    # the fin down its back, each length leaning to its right so that it shows from before and behind
    def ridge(y, z, h, back=0.7):
        b = np.array([0.0, y, z - 0.012]); d = unit(0.42, back, 1)
        return [b, b + d * h * 0.5, b + d * h + (0.0, h * 0.18, -h * 0.05)]
    billow(k, "ridge", "crest", [ridge(y, z, h) for y, z, h in ((0.03, 0.412, 0.03), (0.065, 0.414, 0.06), (0.1, 0.414, 0.08), (0.14, 0.412, 0.08), (0.175, 0.408, 0.075))], bite=0.26, n=4)


TAIL = [(0, 0.165, 0.308), (0.004, 0.25, 0.358), (0.022, 0.325, 0.332), (0.05, 0.374, 0.247), (0.085, 0.39, 0.15), (0.135, 0.385, 0.09)]


def add_tail(k):
    fin0 = sibling("typhonarch").fin
    k.add("tail", tube(TAIL, [0.062, 0.05, 0.042, 0.035, 0.029, 0.021]), COAT, "tail")
    L = spline(TAIL, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    # the back's fin runs on along it
    R = []
    for j, h in ((9, 0.08), (17, 0.1), (25, 0.115), (33, 0.115), (41, 0.1), (48, 0.07)):
        o = np.array([0.35, 0.75, 0.35]) if j > 20 else np.array([0.42, 0.25, 1.0])
        o = unit(*(o - T[j] * (o @ T[j])))
        b = L[j] + o * 0.02
        R.append([b, b + o * h * 0.5 + T[j] * h * 0.1, b + o * h + T[j] * h * 0.42])
    billow(k, "tailridge", "tail", R, bite=0.2, n=4)
    # the fluke: one great pleated fan that opens along the ground to its right, broad to both cameras
    o, ex, z = np.array(TAIL[-1]) - (0.02, 0, 0), unit(1, -0.24, 0), np.array([0, 0, 1.0])
    ey = np.cross(z, ex)
    R = []
    for i, (a, l, bend) in enumerate(((100, 0.15, 0.3), (74, 0.215, 0.24), (53, 0.27, 0.12), (36, 0.31, 0.03), (21, 0.325, -0.05), (7, 0.325, -0.1), (-8, 0.29, -0.03))):
        q = math.radians(a); d = ex * math.cos(q) + z * math.sin(q); m = -ex * math.sin(q) + z * math.cos(q)
        w = 0.007 * (-1) ** i
        R.append([o + d * 0.012, o + d * l * 0.35 - ey * 0.014, o + d * l * 0.7 + m * l * bend * 0.3 - ey * (0.022 + w), o + d * l + m * l * bend * 0.7 - ey * (0.004 + w)])
    billow(k, "fluke", "tail", R, bite=0.1, thick=0.0105, rib=0.0072, n=6)


def add_waves(k, voxel, smooth):
    line = Lines(k, voxel, smooth)
    for i, (bone, w, c, pts) in enumerate((("body", 0.0078, WAVE, ((-0.112, 0.262), (-0.122, 0.3), (-0.09, 0.325), (-0.05, 0.312), (-0.01, 0.305), (0.03, 0.33), (0.075, 0.345), (0.115, 0.325), (0.155, 0.33), (0.195, 0.338))),
                                           ("leg{s}", 0.0072, WAVE, ((-0.07, 0.268), (-0.095, 0.275), (-0.098, 0.24), (-0.075, 0.205), (-0.08, 0.165), (-0.1, 0.13))),
                                           ("body", 0.0062, WAVE2, ((-0.045, 0.28), (-0.01, 0.268), (0.025, 0.282), (0.055, 0.305))), ("body", 0.0055, WAVE2, ((-0.03, 0.352), (0.0, 0.342), (0.03, 0.358))),
                                           ("hind{s}", 0.0074, WAVE, ((0.125, 0.3), (0.142, 0.26), (0.128, 0.215), (0.15, 0.17), (0.178, 0.135))), ("hind{s}", 0.006, WAVE2, ((0.165, 0.295), (0.182, 0.255), (0.17, 0.215), (0.19, 0.17))),
                                           ("hind{s}", 0.0058, WAVE2, ((0.095, 0.285), (0.105, 0.245), (0.095, 0.21))), ("leg{s}", 0.0055, WAVE2, ((-0.105, 0.115), (-0.09, 0.09), (-0.1, 0.065))),
                                           ("leg{s}", 0.0055, WAVE2, ((-0.125, 0.235), (-0.112, 0.2), (-0.122, 0.165))))):
        # drawn on the trunk and legs as they first stood; each place is carried up with them
        line(f"wave_{i}", [(y, z * 0.236 / 0.182 if z < 0.182 else 0.236 + (z - 0.182) * 0.174 / 0.19) for y, z in pts], w * 1.12, c, "under")


def naiadeon(src, out):
    k = Kit(src, coat="scales")
    f = NAIAD
    add_trunk(k, f, COAT)
    add_paws(k, f, COAT, DEEP, web=FANS[1])
    add_head(k, f, COAT)
    add_tail(k)
    add_fins(k, f)
    # the throat and breast pale, to between the forelegs, and the back a little darker
    k.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.215, 0.26, 0.33, 0.41, 0.52, 0.59], [0.0, 0.03, 0.05, 0.043, 0.032, 0.027]), 0.005) * (P[:, 1] < f.fore_y - 0.02) * inside(P[:, 2] - 0.592, 0.004), THROAT, on=["neck", "chest", "cheek", "muzzle", "head"])
    k.paint(lambda P: 0.55 * inside(P[:, 2] - f.belly - 0.012, 0.02) * (P[:, 1] > -0.08), DEEP, on=["middle", "chest", "rump"])
    # the face: nostrils, the quiet mouth, two pale strokes under each eye
    k.decal(f.at(0.015, -0.17, -0.026), unit(0.35, -1, 0.25), (0.0062, 0.0044), INK, up=(0.5, 0, 1), eps=0.003, rings=4, segs=20, mirror=True)
    add_mouth(k, f, INK)
    for i, (x, y, z, a) in enumerate(((0.092, -0.052, -0.024, 0.021), (0.098, -0.03, -0.034, 0.018))):
        k.decal(f.at(x, y, z), unit(0.93, -0.36, -0.08), (a, 0.0052), WAVE, up=(0.0, -0.75, 1), eps=0.003, rings=5, segs=30, mirror=True)
    # the shoulders and haunches stand over their joints: their upper halves go with the trunk
    def upper(P, W, at):
        t = smoothstep(0.2, 0.3, P[:, 2])[:, None] * 0.85
        legs_ = [at[b] for b in ("legL", "legR", "hindL", "hindR")]
        W[:, at["body"]] += (W[:, legs_] * t).sum(1); W[:, legs_] *= 1 - t
        return W
    k.weigh = upper
    voxel, smooth = 0.0066, 4
    add_waves(k, voxel, smooth)
    k.build(voxel=voxel, smooth=smooth, band=0.006, wband=0.04)
    family_eyes(k, f, iris("#4F97DA", "#1E5B96", "#0B1B34", "#8FC6F2"), COAT, INK, half=(0.042, 0.0365))
    k.export(out)


if __name__ == "__main__":
    naiadeon(*args())
