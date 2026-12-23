# Zenitheon (No. 2196 of our own, grown from Espeon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zenitheon.py -- <the export's Zenitheon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2196-Zenitheon.jpg): Espeon at its height: longer and finer, its
# lilac coat gone cream at the throat and breast and dusk violet down the nape and back, great ears that open like
# wings and darken to their points, the fur of its cheeks swept back in long curling locks, scrolls written on shoulder
# and haunch; the red gem on its brow stands in a small halo of pale gold light; and the forked tail has grown into
# three, long cords that part from one root and end each in a dark flame with gold at its heart.
# One of the family of the eight: its frame, its head and its eyes' make are naiadeon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, loop, srgb, inside, smoothstep, tri, unit, frames, on_ell, spline, outward, sibling, args

n8 = sibling("naiadeon")
g = sibling("glacirune")
Bird, vane, ramp = g.Bird, g.vane, g.ramp
lick = sibling("kirinine").lick
lay = sibling("pyreon").lay

COAT, SHADE, CREAM, CREAM2 = "#DFC5E2", "#C2A4C8", "#F3E6DC", "#DCC9BC"
DUSK, DUSK2, NIGHT, DEEP = "#766693", "#8A7AA6", "#5D4A79", "#4C3C68"
GOLD, LIGHT, GEM, INK, NOSE = "#E9D2A2", "#FFD777", "#C01C40", "#33264A", "#6C5879"

F = n8.Frame(leg_x=0.052, fore_y=-0.112, hind_y=0.15, back=0.392, belly=0.2, girth=0.07, head=(0, -0.205, 0.55), size=0.99, stout=0.82, snout=(0.72, 0.84, 0.9))


def add_coat(k):
    f = F
    jag = lambda P, w=0.05, h=0.012: h * tri((P[:, 1] + 0.3 * P[:, 2]) / w)
    # the dusk of its back: a stripe from the crown down the nape, spreading over the withers and drawn in to the tail
    def back(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        low = np.interp(y, [-0.09, -0.05, 0.02, 0.09, 0.14, 0.2, 0.24], [0.42, 0.352, 0.342, 0.362, 0.37, 0.352, 0.34])
        trunk = inside(low + jag(P) - z, 0.004) * (y > -0.09) * (z < 0.44)
        half = np.interp(z, [0.4, 0.44, 0.5, 0.56, 0.65], [0.075, 0.05, 0.032, 0.021, 0.015])
        nape = inside(x - half - 0.006 * tri(z / 0.04), 0.004) * (y > np.interp(z, [0.42, 0.5, 0.6, 0.62], [-0.1, -0.135, -0.19, -0.215])) * (z > 0.41)
        return np.maximum(trunk, nape)
    k.paint(back, DUSK)
    # cream from the chin down the breast to between the forelegs, and along the belly
    def breast(P):
        half = np.interp(P[:, 2], [0.2, 0.25, 0.33, 0.42, 0.5], [0.012, 0.036, 0.056, 0.042, 0.04])
        return inside(np.abs(P[:, 0]) - half - 0.005 * tri(P[:, 2] / 0.05), 0.004) * (P[:, 1] < -0.125) * inside(P[:, 2] - 0.492 - 0.35 * (P[:, 1] + 0.2), 0.004)
    k.paint(breast, CREAM)
    k.paint(lambda P: inside(P[:, 2] - f.belly - 0.034 + 0.4 * np.abs(P[:, 0]) - 0.008 * tri(P[:, 1] / 0.045), 0.005) * (P[:, 1] > -0.085) * (P[:, 1] < 0.13), CREAM2, on=["middle", "chest", "rump"])
    # the light of the halo on its brow
    c, _ = on_ell(f.H, f.HR, (0, -0.8, 0.55))
    k.paint(lambda P: 0.6 * smoothstep(0.056, 0.02, np.linalg.norm(P - c, axis=1)), "#F6E2CC", on=["head"])
    # the lines between the toes
    for dx in (-0.0105, 0.0115):
        k.decal((f.leg_x + 0.006 + dx, f.fore_y - 0.068, 0.017), (dx * 6, -1, 0.35), (0.0028, 0.013), "#A98BB4", eps=0.003, rings=4, segs=18, mirror=True)
    for i, (z, L) in enumerate(((0.235, 0.05), (0.2, 0.04))):
        lay(k, f"elbow{i}", (0.062, f.fore_y + 0.042, z), (0.8, 0.6, 0), (0.1, 0.5, -1), L, 0.013, COAT, "leg{s}", flick=0.3, mirror=True)


def add_scrolls(k, voxel, smooth):
    line = n8.Lines(k, voxel, smooth)
    for i, (bone, w, pts) in enumerate((("leg{s}", 0.0062, [(-0.128, 0.352), (-0.112, 0.335), (-0.103, 0.31), (-0.112, 0.284), (-0.124, 0.258), (-0.12, 0.228), (-0.104, 0.206)]),
                                        ("leg{s}", 0.0058, [(-0.106, 0.302), (-0.088, 0.318), (-0.067, 0.312), (-0.058, 0.292), (-0.066, 0.273), (-0.083, 0.27), (-0.091, 0.284), (-0.081, 0.293)]),
                                        ("body", 0.0055, [(-0.03, 0.318), (0.0, 0.332), (0.035, 0.328), (0.07, 0.32), (0.098, 0.328)]),
                                        ("hind{s}", 0.0062, [(0.096, 0.328), (0.122, 0.342), (0.152, 0.338), (0.17, 0.316), (0.166, 0.29), (0.146, 0.278), (0.128, 0.288), (0.13, 0.306), (0.145, 0.308)]),
                                        ("hind{s}", 0.0058, [(0.174, 0.298), (0.182, 0.27), (0.172, 0.242), (0.176, 0.214), (0.194, 0.204), (0.204, 0.218)]))):
        line(f"scroll{i}", pts, w, "#6B5A89", bone, thick=0.0062, n=36)


def cup(line, wide, face, depth, thick, a=0.0, z=1.0, narrow=1.0, lift=0.0, nv=9, n=27):
    """An ear's blade along line: wide its half width along it (stations, evenly), its edges come forward by depth of that,
    from a to z of its length, narrow of its width, lift nearer the face. Gives the shape and each point's place (t, s)."""
    P = spline(line, n=61); T, A, B = frames(P, face=face)
    W = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(wide)), wide)
    t = np.linspace(a, z, n); s = np.linspace(-1, 1, nv); q = t * 60; j = np.arange(61)
    at = lambda M: np.stack([np.interp(q, j, M[:, c]) for c in range(3)], -1)
    C, S, N, w = at(P), at(A), at(B), np.interp(q, j, W)
    end = np.sqrt(np.clip(np.minimum((t - a) / 0.05, (z - t) / 0.06) if narrow < 1 else np.ones(n), 0.02, 1))
    G = C[:, None] + S[:, None] * (s[None, :, None] * (w * narrow * end)[:, None, None]) + N[:, None] * ((w[:, None] * depth * (s[None] * narrow) ** 2) + lift)[..., None]
    shape = outward(sheet(lambda u, v: G, n, nv, thick))
    return shape, np.tile(np.repeat(t, nv), 2), np.tile(np.tile(s, n), 2)


def add_ears(b):
    at = F.at
    E = [at(0.05, 0.004, 0.044), at(0.084, 0.008, 0.104), at(0.132, 0.016, 0.158), at(0.176, 0.024, 0.214), at(0.196, 0.026, 0.278)]
    W = np.array([0.03, 0.043, 0.0475, 0.046, 0.038, 0.027, 0.0155, 0.007, 0.0006]) * F.size
    face = (0.42, -1, 0.05)
    shp, t, s = cup(E, W, face, 0.5, 0.0085)
    C = ramp(t, [(0, COAT), (0.66, COAT), (0.7, DUSK2), (0.76, DUSK), (1, NIGHT)])
    b.add("ear", shp, None, "ear{s}", tint=C, fuse=False, mirror=True)
    shp, t, s = cup(E, W, face, 0.5, 0.004, a=0.08, z=0.9, narrow=0.78, lift=0.0062)
    C = ramp(t, [(0, DUSK2), (0.3, DUSK), (0.6, "#665587"), (1, NIGHT)]) * (1 - 0.16 * (s < -0.3))[:, None]
    b.add("earin", shp, None, "ear{s}", tint=C, fuse=False, mirror=True)
    b.add("earroot", ell(at(0.052, 0.008, 0.048), (0.034, 0.024, 0.026), rot=(0, 30, 0)), COAT, "ear{s}", mirror=True)
    b.add("eartip", lick([E[3] * 0.7 + E[4] * 0.3, E[3] * 0.35 + E[4] * 0.65, E[4], E[4] + (E[4] - E[3]) * 0.22], [0.004, 0.0075, 0.0052, 0.0008], face, 0.8), NIGHT, "ear{s}", fuse=False, mirror=True)
    # cream fur standing at the inner side of each cup
    P = spline(E, n=61); T, A, B = frames(P, face=face)
    side = 1 if A[10][2] > 0 else -1                             # toward the ear's upper, inner edge
    for i, (j, o, L, lean) in enumerate(((6, 0.66, 0.06, 0.05), (9, 0.36, 0.072, -0.12), (10, 0.04, 0.066, -0.4), (9, -0.28, 0.052, -0.75))):
        w = float(np.interp(j / 60, np.linspace(0, 1, 9), W))
        p = P[j] + A[j] * side * o * w + B[j] * (0.0105 + 0.5 * w * o * o)
        d = unit(*(T[j] + A[j] * side * lean * -0.6 + B[j] * 0.1))
        b.add(f"eartuft{i}", lick([p - d * L * 0.25, p + d * L * 0.25, p + d * L * 0.62, p + d * L], [0.0095, 0.0122, 0.0078, 0.001], B[j], 0.34), CREAM if i % 2 == 0 else "#E9D9CB", "ear{s}", fuse=False, mirror=True)


def add_face(k):
    f, s, at = F, F.size, F.at
    # the cheeks' locks: swept back and out, each sinking and curling up at its point
    def sweep(name, p, d, L, r, curl, colour):
        p, d = np.array(p, float), unit(*d); up = np.array([0, 0, 1.0]); up = unit(*(up - d * (up @ d)))
        Q = [p - d * L * 0.12, p + d * L * 0.22 + up * L * 0.05, p + d * L * 0.52 + up * L * 0.0, p + d * L * 0.8 + up * L * curl * 0.22, p + d * L + up * L * curl]
        k.add(name, lick(Q, [r * 0.72, r, r * 0.92, r * 0.52, 0.0012], (0.55, -0.8, 0.35), 0.5), colour, "head", fuse=False, mirror=True)
    sweep("cheeklock0", at(0.074, -0.012, -0.02), (0.86, 0.55, -0.42), 0.185, 0.0285, 0.2, COAT)
    sweep("cheeklock1", at(0.078, -0.002, 0.002), (0.92, 0.62, -0.08), 0.12, 0.021, 0.12, COAT)
    sweep("cheeklock2", at(0.064, -0.012, -0.044), (0.62, 0.45, -0.72), 0.115, 0.021, 0.12, "#CDB0D2")
    k.add("nose", ell(at(0, -0.1425, -0.021), (0.0135 * s, 0.009 * s, 0.009 * s), sub=3), NOSE, "head", fuse=False, surface="skin")
    k.decal(at(0.014, -0.143, -0.046), unit(0.45, -1, -0.35), (0.016 * s, 0.0036 * s), NOSE, up=(0.2, 0, 1), eps=0.003, rings=5, segs=30, mirror=True)
    # the gem, and the halo that stands round it: a ring of light with a flare at each side
    c, n = on_ell(f.H, f.HR, (0, -0.8, 0.55))
    up = unit(*(np.array([0, 0, 1.0]) - n * n[2])); x = np.cross(up, n)
    k.add("gem", outward(ell(c + n * 0.003, (0.0185, 0.0145, 0.0195), rot=(-34, 0, 0), sub=3)), GEM, "head", fuse=False, surface="shell")
    k.add("gemglint", outward(ell(c + n * 0.0165 + up * 0.007 - x * 0.0055, (0.0052, 0.0034, 0.0045), sub=2)), "#FFD9E4", "head", fuse=False, surface="shell")
    ring = []
    for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        q = c + x * math.cos(a) * 0.036 + up * math.sin(a) * 0.036
        ring.append(on_ell(f.H, f.HR, q - f.H, lift=0.0035)[0])
    k.add("halo", loop(ring, 0.0042, seg=8, per=2), LIGHT, "head", fuse=False, glow=LIGHT)
    for sg in (1, -1):
        L = [on_ell(f.H, f.HR, c + x * sg * u + up * v - f.H, lift=0.0032)[0] for u, v in ((0.037, -0.026), (0.047, -0.012), (0.05, 0.004), (0.046, 0.022))]
        k.add(f"flare{sg}", outward(tube(L, [0.0012, 0.0036, 0.004, 0.001], seg=7, per=4)), LIGHT, "head", fuse=False, glow=LIGHT)


# ---- the three tails: cords that part from one root, in planes that run back and out to its right --------------------------
Z = np.array([0, 0, 1.0])
O = np.array([0.0, 0.18, 0.0])
TAILS = (  # (out along b, height, aside) and which way b runs, from +Y toward +X, in degrees
    (33, [(0.0, 0.345), (0.06, 0.325), (0.135, 0.245), (0.222, 0.205), (0.298, 0.25), (0.305, 0.345), (0.248, 0.44), (0.232, 0.535), (0.282, 0.603), (0.345, 0.602)], (0.12, 0.8, -0.62), 0.135),
    (45, [(0.0, 0.325), (0.055, 0.285), (0.13, 0.195), (0.235, 0.148), (0.33, 0.178), (0.375, 0.262)], (0.35, 0.5, 1), 0.165),
    (24, [(0.0, 0.3), (0.045, 0.235), (0.1, 0.13), (0.185, 0.068), (0.272, 0.064)], (1, 0, 0.32), 0.15),
)


def add_tails(b):
    b.add("tailroot", ell((0.004, 0.196, 0.332), (0.036, 0.042, 0.036)), COAT, "tail")
    for i, (yaw, pts, end, size) in enumerate(TAILS):
        q = math.radians(yaw); B = np.array([math.sin(q), math.cos(q), 0]); N = np.cross(B, Z)
        P = [O + B * o + Z * z for o, z in pts]
        n = len(P)
        R = np.interp(np.linspace(0, 1, n), [0, 0.2, 0.7, 1], [0.0245, 0.019, 0.0155, 0.0125])
        b.add(f"cord{i}", outward(tube(P, R, seg=14, per=6)), COAT, "tail", fuse=False)
        # the flame at its end: a long dark leaf that takes the cord's own way and flicks over, barbs along both its sides
        L = spline(P, n=81); d = unit(*(L[-1] - L[-4])); tip = P[-1]
        way = unit(*(B * (end[0] if i else 0.72) + Z * (end[2])))
        side = np.cross(N, way); side = side if (side @ d) > 0 else -side
        line = spline([tip - d * 0.05, tip, tip + (d * 0.6 + way * 0.4) * size * 0.4, tip + (d * 0.25 + way * 0.75) * size * 0.78, tip + (d * 0.0 + way) * size * 1.02 + side * size * 0.1, tip + way * size * 1.14 + side * size * 0.3], n=25)
        t = np.linspace(0, 1, 25)
        w = 0.0315 * np.interp(t, [0, 0.12, 0.28, 0.45, 0.62, 0.8, 0.92, 1], [0.35, 0.6, 0.95, 1, 0.8, 0.42, 0.18, 0.02])
        shp, a, c, s = vane(line, w, w, N, 0.024)
        C = ramp(a, [(0, DUSK), (0.35, NIGHT), (1, DEEP)]) * (1 - 0.14 * (c > 0.5))[:, None]
        b.add(f"flame{i}", shp, None, "tail", tint=C, fuse=False)
        for f in (1, -1):                                                     # gold at its heart, on both its faces
            h = line[6:17] + N * f * 0.0118
            m = 0.0105 * np.sin(np.pi * np.linspace(0.06, 1, 11) ** 0.8) + 0.0004
            shp, *_ = vane(h, m, m, N * f, 0.007)
            b.add(f"heart{i}{f}", shp, GOLD, "tail", fuse=False)
        for j, (at, sg, l, r) in enumerate(((2, 1, 0.08, 0.0145), (3, -1, 0.092, 0.015), (7, 1, 0.09, 0.0145), (9, -1, 0.078, 0.013))):
            T = unit(*(line[at + 1] - line[at - 1])); o = np.cross(N, T) * sg
            p = line[at] + o * w[at] * 0.45
            e = unit(*(T + o * 0.3))
            b.add(f"barb{i}{j}", lick([p - e * l * 0.2, p + e * l * 0.3, p + e * l * 0.66 + o * l * 0.05, p + e * l + o * l * 0.26], [r * 0.7, r, r * 0.7, 0.001], N, 0.62), (NIGHT, DUSK, DEEP)[(j // 2 + i) % 3], "tail", fuse=False)


def look(u, v):
    """Espeon's eye: violet, deepest under the lid, and for a pupil an upright lens of white light."""
    c = ramp(np.clip((v + 0.9) / 1.7, 0, 1), [(0, "#B491EC"), (0.45, "#8E5FD2"), (0.8, "#5F3A9A"), (1, "#4C2C82")])
    c[np.hypot((u + 0.06) / 0.23, (v + 0.02) / 0.6) < 1] = (1, 1, 1)
    return c


ALMOND = [(-1.0, -0.42), (-0.62, 0.26), (-0.1, 0.68), (0.45, 0.82), (1.1, 0.84), (0.95, 0.12), (0.55, -0.5), (0.0, -0.82), (-0.6, -0.8)]


ALMOND = [tuple(p[:2]) for p in spline([(*p, 0) for p in ALMOND], closed=True, n=40)]                # its corners eased


def zenitheon(src, out):
    kit = Kit(src, coat="fur")
    b = Bird(kit)
    b.decal = kit.decal
    n8.add_trunk(b, F, COAT)
    b.add("withers", ell((0, -0.055, 0.372), (0.058, 0.09, 0.055), rot=(-24, 0, 0)), COAT, "body")
    b.add("loin", ell((0, 0.06, 0.34), (0.056, 0.11, 0.05)), COAT, "body")
    b.add("saddle", ell((0, 0.105, 0.35), (0.054, 0.1, 0.048)), COAT, "body")
    n8.add_paws(b, F, COAT, NIGHT, claws=False)
    n8.add_head(b, F, COAT)
    add_coat(b)
    add_ears(b)
    add_face(b)
    add_tails(b)
    voxel, smooth = 0.0064, 4
    add_scrolls(kit, voxel, smooth)
    b.build(voxel=voxel, smooth=smooth, band=0.006, wband=0.04)
    n8.family_eyes(kit, F, look, COAT, INK, half=(0.0385, 0.0315), d=(0.6, -0.79, 0.1), outline=ALMOND, rimwide=1.2)
    kit.export(out)


if __name__ == "__main__":
    zenitheon(*args())
