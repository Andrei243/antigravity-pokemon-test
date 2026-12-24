# Gardevoir (No. 282) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gardevoir.py -- <the export's Gardevoir.glb> <out.glb>
# From its two pictures, turned over left to right so that the open side of its face is the front camera's: a ball of
# green hair whose fringe falls in one sweep across half the face to the chin, a red eye under its edge, white points at
# the cheek; a stalk of a neck, a small bodice with a red blade standing out before it and one behind; thin arms that
# swell to long three-fingered hands; and a white gown that is most of it, narrow at the waist, open down the front on
# green, its hem in long points and its train swept out behind to the left.
# The gown is a surface round the upright axis: a place on it is an angle (0 straight ahead, 90 its +X side) and a share
# of the way down.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, hull, sheet, boxy, inside, smoothstep, unit, srgb, spline, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5

GREEN, GREENLT, GREENDK, LINE = "#83C268", "#9AD27C", "#5C9A50", "#3F7A3E"
WHITE, WHITEDK, FACE = "#CBD5DC", "#9DADBB", "#CDD5DC"
RED, REDDK, INK = "#DB5A7A", "#B9415F", "#1D1720"

HC, HR = np.array([0, -0.005, 0.878]), 0.143
az = lambda a: np.stack([np.sin(a), -np.cos(a), np.zeros_like(a)], -1)


def cloth(b, name, at, nu, nv, thick, over, under, bone, centre=(0, 0), **kw):
    """A thick sheet with colours of its own on each face: over and under give them from u and v; over is the face turned
    away from the upright line through centre."""
    V, F = sheet(at, nu, nv, thick); n = nu * nv; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    out = V[:n] - V[n:]; away = ((out[:, :2] * (V[:n, :2] - np.array(centre))).sum(1)).mean() > 0
    A, B = over(u.ravel(), v.ravel()), under(u.ravel(), v.ravel()); b.add(name, outward((V, F)), None, bone, tint=np.clip(np.concatenate([A, B] if away else [B, A]), 0, 1), fuse=False, **kw)


# ---- the gown ----------------------------------------------------------------------------------------------------------------
FRONT = np.array([(0.027, 0.64), (0.046, 0.5), (0.086, 0.33), (0.118, 0.17), (0.122, 0.012)])
TRAIN = np.array([(0.027, 0.64), (0.06, 0.47), (0.15, 0.295), (0.33, 0.185), (0.63, 0.135)])
TA = math.radians(128)
SLIT = math.radians(-16)


def gown(scale=1.0, short=0.0):
    pf = spline(np.pad(FRONT, ((0, 0), (0, 1))), n=41)[:, :2]; pt = spline(np.pad(TRAIN, ((0, 0), (0, 1))), n=41)[:, :2]; q = np.linspace(0, 1, 41)
    def at(u, v):
        gap = math.radians(3) + math.radians(23) * smoothstep(0.22, 0.95, v); a = SLIT + gap + (2 * math.pi - 2 * gap) * u
        s = np.clip((1 + np.cos(a - TA)) / 2, 0, 1) ** 2.3
        # the hem: five long points, the valleys between them drawn up
        w = (a - SLIT) / (2 * math.pi) * 5; dip = np.abs(np.sin(math.pi * w)) ** 0.8; e = (1 - short - 0.12 * dip) * v
        r = np.interp(e, q, pf[:, 0]) * (1 - s) + np.interp(e, q, pt[:, 0]) * s; z = np.interp(e, q, pf[:, 1]) * (1 - s) + np.interp(e, q, pt[:, 1]) * s
        r = r * scale * (1 + v ** 1.3 * (0.075 * np.cos(2 * math.pi * w) + 0.02 * np.cos(4 * math.pi * w + 1)))
        return az(a) * r[..., None] + np.stack([0 * r, 0 * r, z], -1)
    return at


def add_gown(b):
    fold = lambda u, v: np.clip(0.5 - 0.5 * np.cos(2 * math.pi * 5 * u), 0, 1) ** 2 * smoothstep(0.12, 0.6, v)
    over = lambda u, v: ramp(np.clip(0.1 + 0.62 * fold(u, v) - 0.08 * v, 0, 1), [(0, WHITE), (0.35, WHITE), (1, WHITEDK)])
    cloth(b, "gown", gown(), 121, 34, 0.011, over, lambda u, v: np.tile(srgb(WHITEDK), (len(u), 1)), "body", surface="cloth")
    # what stands under it, green to the floor
    A = lambda n, s, c, **kw: b.add(n, s, c, "body", **kw)
    A("under", tube([(0, 0, 0.62), (-0.004, -0.006, 0.45), (-0.012, -0.022, 0.28), (-0.02, -0.034, 0.15), (-0.024, -0.042, 0.072)], [0.022, 0.034, 0.058, 0.058, 0.03], seg=20), GREEN)


def add_trunk(b):
    A = lambda n, s, c=GREEN, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("waist", tube([(0, 0, 0.6), (0, 0, 0.645), (0, 0.002, 0.7), (0, 0.004, 0.755)], [0.026, 0.028, 0.041, 0.034], seg=20))
    A("yoke", ell((0, 0.004, 0.752), (0.056, 0.032, 0.028)))
    A("neck", tube([(0, 0.0, 0.75), (0, -0.004, 0.83)], [0.022, 0.021]), FACE, "head")
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.034 * np.clip((P[:, 2] - 0.675) / 0.08, 0, 1), 0.003) * (P[:, 1] < 0.0) * (P[:, 2] > 0.67), FACE, on=["waist", "yoke"])
    # the red blade before it and the smaller one behind
    def fin(name, s, y, z, k):
        O = [(0, 0.052), (0.045, 0.055), (0.088, 0.053), (0.084, 0.02), (0.07, -0.014), (0.048, -0.042), (0.024, -0.06), (0.004, -0.052)]
        P = [(sx * 0.0155 * w, y + s * (0.022 + (a * k - 0.022) * w1), z + (c * w1 + 0.0 * (1 - w1)) * k) for a, c in O for sx, w, w1 in ((1, 1, 0.8), (-1, 1, 0.8), (1, 0.18, 1), (-1, 0.18, 1))]
        V, F = hull(P, merge=8); t = np.clip((V[:, 2] - z) / 0.1 + 0.55, 0, 1); A(name, (V, F), None, tint=ramp(t, [(0, REDDK), (0.5, RED), (1, "#D9607A")]), fuse=False, surface="shell")
    fin("fin", -1, -0.026, 0.694, 1.12); fin("finb", 1, 0.026, 0.68, 0.72)


def add_arms(b):
    """Thin at the shoulder, broad and flat from the elbow, three fingers at the end."""
    for s, tag, P in ((1, "R", [(0.042, 0.004, 0.752), (0.1, 0.022, 0.69), (0.155, 0.03, 0.62), (0.215, 0.008, 0.565), (0.27, -0.03, 0.525)]), (-1, "L", [(-0.042, 0.004, 0.752), (-0.1, -0.012, 0.69), (-0.15, -0.04, 0.625), (-0.205, -0.085, 0.575), (-0.262, -0.13, 0.545)])):
        P = np.array(P, float); P = P[0] + (P - P[0]) * 1.2; d = unit(*(P[-1] - P[-2])); n = unit(0.25 * s, -0.45, 0.85); n = unit(*(n - d * (n @ d))); w = np.cross(n, d)
        L = spline(P, n=30); t = np.linspace(0, 1, 30); R = np.interp(t, [0, 0.2, 0.45, 0.62, 0.85, 1], [0.0185, 0.0165, 0.0175, 0.027, 0.034, 0.026])
        V, F = blade(L, R, n, 0.62); C = ramp(np.clip(((V - P[0]) @ unit(*(P[-1] - P[0]))) / 0.32, 0, 1), [(0, GREEN), (0.6, GREEN), (1, GREENLT)])
        b.add("arm" + tag, outward((V, F)), None, "arm" + tag, tint=C, fuse=False, surface="skin")
        for i, q in enumerate((-0.42, 0.0, 0.42)):
            f = unit(*(d + w * q * 0.32 - n * 0.14)); p = P[-1] + w * q * 0.04 - d * 0.014
            b.add(f"finger{tag}{i}", outward(blade([p, p + f * 0.03, p + f * (0.062 if i == 1 else 0.052) - n * 0.006], [0.0125, 0.0115, 0.0015], n, 0.7)), GREENLT, "arm" + tag, fuse=False, surface="skin")


# ---- the head ------------------------------------------------------------------------------------------------------------------
def rows(P):
    P = np.array(P, float); return lambda a: np.interp(np.degrees(a), P[:, 0], P[:, 1])


# the lower edge of the hair by angle, degrees above the level of the ball's middle
EDGE = rows([(-180, -62), (-110, -62), (-60, -58), (-30, -54), (-8, -49), (2, -40), (10, -20), (18, -3), (27, 6), (45, 10), (66, 11), (84, 8), (92, -8), (104, -40), (125, -60), (180, -62)])


def ball(a, e, r=1.0):
    """A place on the ball of hair: its angle, its height in degrees, how far out."""
    e = np.radians(e); return HC + np.stack([np.sin(a) * np.cos(e) * r * 0.995, -np.cos(a) * np.cos(e) * r * 1.0, np.sin(e) * r * 0.95], -1) * HR


def add_head(b):
    A = lambda n, s, c=FACE, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC + (0, -0.006, -0.012), (0.124, 0.121, 0.112)))
    A("chin", ell(HC + (0, -0.056, -0.076), (0.062, 0.052, 0.034)))
    A("nose", ell(HC + (0, -0.124, -0.036), (0.012, 0.012, 0.012)))
    def cap(u, v):
        a = -math.pi + 2 * math.pi * u; e1 = EDGE(a); e = 89.0 - (89.0 - e1) * v
        r = 1.0 + 0.03 * np.exp(-((np.degrees(a) + 6) / 26) ** 2) * v + 0.1 * smoothstep(0.8, 1, v) * (np.abs(np.degrees(a) + 180) % 360 < 75) * 0
        return ball(a, e, r)
    def shade(u, v):
        d = -180 + 360 * u; e = 89.0 - (89.0 - EDGE(np.radians(d))) * v
        C = ramp(np.clip((e + 60) / 150, 0, 1), [(0, GREENDK), (0.3, GREEN), (0.75, GREENLT), (1, GREENLT)])
        return C
    cloth(b, "hair", cap, 145, 40, 0.012, shade, lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "head", surface="hair")
    # the side and back hair: it hangs from behind the cheek and turns out at its end
    def side(u, v):
        e = 14 - 84 * v; fr = np.interp(e, [-70, -50, -30, -10, 14], [50, 49, 56, 68, 84]) + 17 * (1 - ((v * 5.2 + 0.1) % 1)) * smoothstep(0.02, 0.06, v) * (1 - smoothstep(0.5, 0.56, v))
        a = np.radians(fr + (318 - fr) * u); r = 0.965 + 0.15 * v + 0.17 * smoothstep(0.7, 1, v) ** 1.5
        return ball(a, e, r)
    cloth(b, "fall", side, 90, 64, 0.012, lambda u, v: ramp(1 - v, [(0, GREENLT), (0.25, GREEN), (1, GREEN)]), lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "head", surface="hair")
    # the little lock that turns out under the chin at the far side
    V, F = blade([ball(np.radians(-28), -48, 0.94), ball(np.radians(-20), -62, 1.02), ball(np.radians(-6), -66, 1.16), ball(np.radians(4), -58, 1.3)], [0.032, 0.036, 0.024, 0.002], (0.3, -0.5, 0.8), 0.5)
    A("curl", outward((V, F)), GREEN, fuse=False, surface="hair")
    # two dark partings over the fringe
    for i, (a0, a1, e0, e1) in enumerate(((36, -10, 74, -44), (-20, -44, 70, -50))):
        t = np.linspace(0, 1, 22); a = np.radians(a0 + (a1 - a0) * np.sin(t * math.pi / 2)); P = ball(a, e0 + (e1 - e0) * t, 1.045 + 0.022 * np.exp(-((np.degrees(a) + 6) / 26) ** 2) * t)
        A(f"part{i}", outward(tube(P, np.interp(t, [0, 0.2, 0.9, 1], [0.0008, 0.0024, 0.0026, 0.0012]), seg=6, per=1)), LINE, fuse=False)
    # and two behind, from the crown to the ends that turn out
    for i, (a0, a1) in enumerate(((165, 128), (205, 236))):
        t = np.linspace(0, 1, 26); a = np.radians(a0 + (a1 - a0) * t); e = 62 - 128 * t; v = np.clip((14 - e) / 84, 0, 1)
        P = ball(a, e, np.maximum(1.0, 0.965 + 0.15 * v + 0.17 * smoothstep(0.7, 1, v) ** 1.5) + 0.044)
        A(f"partb{i}", outward(tube(P, np.interp(t, [0, 0.2, 0.9, 1], [0.0008, 0.0024, 0.0026, 0.0012]), seg=6, per=1)), LINE, fuse=False)


def add_mouth(b):
    tree = b.skin(0.008, 3); L = []
    for x, z in ((0.006, -0.071), (0.018, -0.0725), (0.03, -0.07), (0.038, -0.066)):
        h = tree.ray_cast(Vector(HC + (x, -0.4, z)), Vector((0, 1, 0))); L.append(np.array(h[0]) - (0, 0.001, 0))
    b.add("mouth", outward(tube(L, [0.0008, 0.0024, 0.0024, 0.0008], seg=6, per=4)), "#7A4A56", "head", fuse=False)


EYE = [(-1.0, -0.42), (-0.72, 0.3), (-0.2, 0.86), (0.4, 1.02), (0.86, 0.72), (1.02, 0.1), (0.84, -0.55), (0.3, -0.95), (-0.35, -0.95), (-0.8, -0.78)]


EYE = [tuple(p[:2]) for p in spline(np.pad(np.array(EYE), ((0, 0), (0, 1))), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#EDEFF2"), (len(u), 1)); d = np.hypot((u - 0.3) / 0.62, (v - 0.12) / 0.84)
    c[d < 1] = srgb("#7E1F3C"); c[d < 0.88] = srgb("#D2405F"); c[np.hypot((u - 0.24) / 0.2, (v - 0.02) / 0.36) < 1] = srgb("#160E14"); c[np.hypot((u - 0.36) / 0.17, (v - 0.42) / 0.2) < 1] = 1.0
    return c


def gardevoir(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_gown(b); add_trunk(b); add_arms(b); add_head(b); add_mouth(b)
    b.build(voxel=0.0075, smooth=3, band=0.004, wband=0.025)
    p, n = HC + (0.056, -0.104, -0.02), unit(0.5, -1, 0.0)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.038, 0.037), EYE, look, FACE, INK, rim=INK, rimwide=1.12, cut=(0.14, 0.4), shut=0.95, lw=0.16)
    k.export(out)


if __name__ == "__main__":
    gardevoir(*args())
