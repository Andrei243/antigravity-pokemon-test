# Maiastra sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/maiastra.py -- <the export's Maiastra.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10245-Maiastra.jpg) and its brief (CP-dex-6, "245. Maiastra:
# the wonder bird"): the Pasarea Maiastra of the tales, a tall golden bird whose song heals. An upright smooth body of
# polished bronze-gold, an egg leaning forward with the seams of its plates in darker bronze down the chest; a long
# neck curving up to a small head with its beak raised and open in song (the instrument a player sees first: the
# voice), an amber eye, and a crest of flame swept back off the crown; wings half raised in a V and swept back, gold
# feathers with flame-orange ends over a bronze arm; a long tail of broad flame-gold plumes sweeping down and back
# almost to the ground, curling at their ends; long bronze-brown legs with a joint at the middle, three toes forward
# and one back, dark claws.
#
# The skeleton: body (0, 0, 0.6), head (0, -0.06, 0.7), wings (+-0.08, 0.02, 0.66), tail (0, 0.08, 0.5), legs (+-0.05,
# 0.02, 0.5). The picture's lifted leg is the rest pose's two feet down; its golden rings of song and the sparks round
# the tail are drawn effects and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, sheet, outward, srgb, inside, smoothstep, unit, eye_look, sibling, args

a = sibling("articuno")          # the wing's axes and the round-ended feather outline

BRONZE, GOLD, GOLDLT, BRONZEDK = "#C89A4E", "#E6BE5C", "#F6DC8A", "#8A6230"
FLAME, FLAME2, HEART = "#F08A2A", "#D8601C", "#FFD84A"
LEG, CLAW, BEAK, MOUTH = "#7A5530", "#3E2A1A", "#A87838", "#9A3A24"
IRIS, PUPIL, RIM = "#F0A030", "#2A1408", "#4A2A10"

H = np.array([0.0, -0.105, 0.965]); HR = np.array([0.052, 0.062, 0.05])
HS = 1.3                                    # the head grown about its middle: a small head on a long neck is lost in the game
BODY = np.array([0.0, 0.0, 0.6]); BODYR = np.array([0.112, 0.13, 0.165])


def body(k):
    k.add("body", ell(BODY, BODYR, rot=(22, 0, 0)), BRONZE, "body", surface="metal")
    k.add("breast", ell(BODY + (0, -0.06, 0.04), (0.095, 0.08, 0.12), rot=(22, 0, 0)), GOLD, "body", surface="metal")
    k.add("neck", tube([(0, -0.05, 0.7), (0, -0.04, 0.79), (0, -0.07, 0.87), H + (0, 0.025, -0.03)],
                       [0.062, 0.046, 0.04, 0.038]), BRONZE, "head", surface="metal")
    k.add("rump", ell((0, 0.1, 0.52), (0.07, 0.07, 0.06)), BRONZE, "tail", surface="metal")
    # the front of the breast and neck in pale gold; seams of the plates down the chest in dark bronze
    def front(Q):
        y, z = Q[:, 1], Q[:, 2]
        return inside(y + 0.04 + 0.12 * (z - 0.6), 0.008) * (z > 0.47) * (z < 0.92) * inside(np.abs(Q[:, 0]) - 0.07, 0.01)
    k.paint(front, GOLDLT, on=["breast", "neck", "body"])
    def seams(Q):
        x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        # two plates of a breastplate, their edges curving in toward the belly, and a seam down each flank
        t = (z - 0.48) / 0.36
        curve = 0.075 * np.sin(np.clip(t, 0, 1) * np.pi) ** 0.8
        v = inside(np.abs(np.abs(x) - curve) - 0.0035, 0.002) * (z > 0.5) * (z < 0.82)
        return v * (y < -0.02)
    k.paint(seams, BRONZEDK, on=["breast", "body"])


def head(k):
    n0 = len(k.parts)
    head_parts(k)
    for p in k.parts[n0:]:
        p["V"] = H + (p["V"] - H) * HS


def head_parts(k):
    k.add("skull", ell(H, HR, rot=(-15, 0, 0)), GOLD, "head", surface="metal")
    k.add("cheekR", ell(H + (0.03, -0.02, -0.015), (0.03, 0.035, 0.03)), GOLD, "head", surface="metal")
    k.add("cheekL", ell(H + (-0.03, -0.02, -0.015), (0.03, 0.035, 0.03)), GOLD, "head", surface="metal")
    # the beak raised and open in song
    B = H + (0, -0.052, 0.002)
    up = unit(0, -0.82, 0.57)
    k.add("beak", outward(tube([B, B + up * 0.05, B + up * 0.095 + (0, 0, -0.01)], [0.026, 0.016, 0.004], seg=20)),
          BEAK, "head", fuse=False, surface="shell")
    lo = unit(0, -0.95, 0.05)
    J = B + (0, 0.004, -0.02)
    k.add("jaw", outward(tube([J, J + lo * 0.045, J + lo * 0.08], [0.02, 0.013, 0.004], seg=20)), BEAK, "head",
          fuse=False, surface="shell")
    k.add("tongue", ell(B + (0, -0.03, -0.012), (0.014, 0.032, 0.01), rot=(-20, 0, 0)), MOUTH, "head", fuse=False)
    # a crest of flame swept back off the crown: tongues, each with a yellow heart
    for j, (dx, d, L, w) in enumerate([(0.0, (0, 0.55, 1), 0.14, 0.04), (0.022, (0.45, 0.6, 0.85), 0.11, 0.034),
                                       (-0.022, (-0.45, 0.6, 0.85), 0.11, 0.034), (0.0, (0, 0.95, 0.45), 0.12, 0.034),
                                       (0.03, (0.6, 0.85, 0.3), 0.08, 0.028)]):
        flame(k, f"crest{j}", H + (dx, -0.01, 0.035), unit(*d), L, w, "head")


def flame(k, name, base, d, L, w, bone, curl=0.35):
    """A tongue of flame: a solid kite, curving to its point, and a smaller yellow heart standing in it."""
    side = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(side) < 1e-3:
        side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    nrm = np.cross(side, d)
    tip = base + d * L + nrm * L * curl * 0.4
    pts = [base + side * w * 0.5, base - side * w * 0.5, base + nrm * w * 0.3, base - nrm * w * 0.3,
           base + d * L * 0.45 + side * w * 0.55, base + d * L * 0.45 - side * w * 0.55,
           base + d * L * 0.45 + nrm * w * 0.32 + nrm * L * curl * 0.1, base + d * L * 0.45 - nrm * w * 0.32, tip]
    k.add(name, hull(pts), FLAME, bone, fuse=False, surface="fur")
    hb = base + d * L * 0.12
    hp = [hb + side * w * 0.28, hb - side * w * 0.28, hb + nrm * w * 0.36, hb - nrm * w * 0.36,
          hb + d * L * 0.5 + nrm * w * 0.36]
    k.add(name + "h", hull(hp), HEART, bone, fuse=False, surface="fur")


# --- the wings ------------------------------------------------------------------------------------------------------
ELEV, SWEEP = 52, 38
WROOT = np.array([0.085, 0.03, 0.67])
SPAN = 0.22
ARM = [(-0.02, -0.03), (SPAN * 0.5, -0.035), (SPAN, -0.02), (SPAN + 0.03, 0.01), (SPAN * 0.75, 0.06), (0.1, 0.08),
       (-0.02, 0.05)]
FEATHERS = [(0.02, 10, 0.17, 0.06), (0.06, 20, 0.2, 0.062), (0.1, 32, 0.22, 0.062), (0.14, 46, 0.24, 0.06),
            (0.18, 60, 0.24, 0.058), (0.21, 76, 0.22, 0.054), (0.23, 92, 0.18, 0.05)]


def wings(k):
    ex, ez = a.wing_axes(ELEV, SWEEP, (0.2, 0.7, -0.7))
    n = np.cross(ex, ez)
    k.add("wingarm", slab(ARM, WROOT, ex, ez, 0.034), BRONZE, "wing{s}", fuse=False, mirror=True, surface="metal")
    k.add("shoulder", ell(WROOT + ex * 0.02 + (0, 0, -0.01), (0.05, 0.06, 0.06)), BRONZE, "wing{s}", mirror=True,
          surface="metal")
    for j, (a0, ang, L, w) in enumerate(FEATHERS):
        lift = 0.005 if j % 2 else -0.005
        org = WROOT + n * lift
        k.add(f"feather{j}", slab(a.feather_outline(a0, 0.02, ang, L, w), org, ex, ez, 0.022),
              GOLD if j % 2 else GOLDLT, "wing{s}", fuse=False, mirror=True)
        t = math.radians(ang)
        dd = np.array([math.sin(t), math.cos(t)])
        p1 = np.array([a0, 0.02]) + dd * L * 0.62
        k.add(f"feathertip{j}", slab(a.feather_outline(p1[0], p1[1], ang, L * 0.38, w * 1.05), org, ex, ez, 0.03),
              FLAME if j % 2 else FLAME2, "wing{s}", fuse=False, mirror=True)


# --- the tail -------------------------------------------------------------------------------------------------------
def spline(pts, per=10):
    pts = np.array(pts, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    C = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            C.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    C.append(pts[-1])
    return np.array(C)


def plume(path, w0, wmax, face, thick=0.02):
    """A broad plume: a flat ribbon along a curve, swelling and tapering to its curled end, its face toward `face`."""
    C = spline(path)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    L = len(C)
    f = np.array(face, float)
    S = np.cross(T, f); S /= np.linalg.norm(S, axis=1, keepdims=True)
    def at(u, v):
        i = np.clip((v * (L - 1)).round().astype(int), 0, L - 1)
        w = w0 + (wmax - w0) * np.sin(np.pi * np.clip(v * 1.15, 0, 1)) - 0.01 * v
        w = np.maximum(w, 0.008)
        return C[i] + S[i] * ((0.015 + 0.97 * u - 0.5) * w)[..., None]
    return outward(sheet(at, 5, L, thick))


def tail(k):
    root = np.array([0.0, 0.13, 0.52])
    for j, (dx, back, drop, L, col, tipcol) in enumerate([
            (0.0, 0.42, -0.42, 1.0, GOLD, FLAME), (0.09, 0.38, -0.38, 0.95, GOLDLT, FLAME2),
            (-0.08, 0.36, -0.36, 0.9, GOLD, FLAME), (0.17, 0.3, -0.3, 0.85, GOLD, FLAME2),
            (0.04, 0.3, -0.24, 0.75, GOLDLT, FLAME), (-0.03, 0.26, -0.44, 0.9, FLAME, FLAME2),
            (0.13, 0.4, -0.46, 1.0, FLAME, FLAME2)]):
        sx = 0.12 + dx                          # the plumes sweep toward +X
        p0 = root + (dx * 0.2, 0, 0)
        p1 = p0 + np.array([sx * 0.3, back * 0.45, drop * 0.25 + 0.04]) * L
        p2 = p0 + np.array([sx * 0.7, back * 0.85, drop * 0.7]) * L
        p3 = p0 + np.array([sx * 1.0, back * 1.0, drop * 1.0]) * L
        p4 = p3 + np.array([sx * 0.15, -0.06, 0.08]) * L          # the end curling up and back in
        for p in (p2, p3, p4):
            p[2] = max(p[2], 0.05)
        face = unit(-0.5 + dx, 0.2, 1.0)
        k.add(f"plume{j}", plume([p0, p1, p2, p3, p4], 0.035, 0.1, face), col, "tail", fuse=False, surface="fur")
        # (flame tongues at the plumes' ends read as spearheads: the plumes end in their own curl)


def legs(k):
    for s, nm, dy in ((1, "R", 0.03), (-1, "L", -0.03)):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{nm}", ell(np.array([0.062, 0.025 + dy, 0.44]) * m, (0.055, 0.065, 0.095)), BRONZE, f"leg{nm}",
              surface="metal")
        knee = np.array([0.064, 0.085 + dy, 0.28]) * m
        ankle = np.array([0.062, 0.0 + dy, 0.055]) * m
        k.add(f"shin{nm}", outward(tube([np.array([0.062, 0.04 + dy, 0.4]) * m, knee, ankle], [0.026, 0.021, 0.019])),
              LEG, f"leg{nm}", fuse=False, surface="scales")
        k.add(f"kneeknob{nm}", outward(ell(knee, (0.026, 0.026, 0.028), sub=3)), LEG, f"leg{nm}", fuse=False,
              surface="scales")
        for j, (dx, dyy) in enumerate(((-0.035, -0.07), (0.0, -0.085), (0.035, -0.07), (0.0, 0.05))):
            toe = np.array([ankle[0] + dx * s, ankle[1] + dyy, 0.014])
            k.add(f"toe{nm}{j}", outward(tube([ankle + (0, 0, -0.02), toe], [0.016, 0.012])), LEG, f"leg{nm}",
                  fuse=False, surface="scales")
            dd = unit(dx * s, dyy, 0)
            k.add(f"claw{nm}{j}", hull([toe + (0.008, 0, 0.006), toe - (0.008, 0, -0.006), toe + (0, 0, 0.012),
                                        toe + dd * 0.006, toe + dd * 0.028 + (0, 0, -0.01)]), CLAW, f"leg{nm}",
                  fuse=False, surface="shell")


def eye_open(u, v):
    c = np.tile(srgb(RIM), (len(u), 1))
    r = np.hypot(u, v)
    c[r < 0.82] = srgb(IRIS)
    c[((u + 0.08) / 0.3) ** 2 + (v / 0.42) ** 2 < 1] = srgb(PUPIL)
    c[((u - 0.25) / 0.2) ** 2 + ((v - 0.3) / 0.18) ** 2 < 1] = srgb("#FFF6DA")
    return c


def eyes(k, state):
    look = eye_look(state, eye_open, srgb(GOLD), srgb(RIM), line=0.18)
    de = unit(0.64, -0.68, 0.36)
    for s in (1, -1):
        d = de * np.array([s, 1, 1.0])
        t = 1.0 / math.sqrt(((d / HR) ** 2).sum())
        e = H + d * t * 0.97 * HS
        fn = look if s > 0 else (lambda u, v, g=look: g(-u, v))
        k.decal(e, d, (0.024 * HS, 0.021 * HS), fn, eps=0.004, rings=20, segs=56)


def maiastra(src, out_path):
    k = Kit(src, coat="fur")
    body(k)
    head(k)
    wings(k)
    tail(k)
    legs(k)
    k.build(voxel=0.006, smooth=4, band=0.008, wband=0.05)
    k.eye_states(lambda state: eyes(k, state))
    k.export(out_path)


if __name__ == "__main__":
    maiastra(*args())
