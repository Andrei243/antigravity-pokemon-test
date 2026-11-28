# Calusel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calusel.py -- <the export's Calusel.glb> <out.glb>
#
# From the picture (docs/art/reference/gemini/carpathia/10190-Calusel.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 190): a small springy hare dressed as a calus dancer. The masses largest first: a big round head of tan fur, wider
# than the shirt, with spiky cheek tufts, a cream muzzle, a pink nose, a smirk over two buck teeth and big brown eyes
# under brows that cut their tops; two long broad ears (as long as the head is tall and more), pink inside with a dark
# swirl and dark-brown tips, the +X one standing and the -X one flung out; a white shirt to the hips, embroidered in
# dark red at the collar's V, the cuffs and the hem, a red sash knotted on the +X side with its ends flying; tan legs
# with long cream-soled feet, a little cord of green and red at each ankle hung with gold bells; a short stick in the +X
# paw; a cream tail behind.
# The picture is a leap with a raised arm: here the rest pose, feet down, the arms forward and a little down, the
# stick held at chest height leaning out to +X, clear of the face. Folk embroidery simplified to bands and a zigzag.
# Written to be grown from: calusar.py imports it with sibling("calusel") (the palette, the head, ears, eyes, bells,
# ribbons and bands).
# Skeleton: body (0, 0, 0.384), arms (+-0.081, 0, 0.434), head (0, 0, 0.484), ears (+-0.031, 0, 0.601), legs
# (+-0.043, 0, 0.285), tail (0, 0.068, 0.285). The export stands 0.79 tall to the ears' tips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, unit, inside, eye_look, polygon, lumpy, tri, args, lathe, sheet,
                       ring_band, outward, hull)

# --- the line's colours (sampled from the two pictures) -----------------------------------------------------------------
FUR = "#D9A86A"
CREAM = "#F4E2C0"
LINING = "#D99E8C"
SWIRL = "#7A4A2E"
TIP = "#5A3A24"
NOSE = "#D98A86"
SHIRT = "#F4F3F0"
STITCH = "#8A1E30"          # the embroidery's dark red
STITCH2 = "#C8344A"
SASH = "#D8262E"
GOLD = "#D8A838"
GOLDD = "#8A6418"
CORD = "#3E8A3A"
STICK = "#7A4A2A"
TEETH, LIP = srgb("#FBF8F0"), srgb("#4A2A1E")
IRIS, PUPIL, GLINT = srgb("#9A6030"), srgb("#22140A"), np.array([1.0, 1.0, 1.0])
SCLERA = srgb("#FBF8F2")
INK = srgb("#3A2414")

# --- Calusel's frame ---------------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.01, 0.552])
HR = np.array([0.094, 0.084, 0.086])
MC = np.array([0.0, -0.078, 0.522])
MR = np.array([0.046, 0.034, 0.033])
EYE_D = (0.44, -0.86, 0.16)
EYE_HALF = (0.033, 0.038)
EAR_UP = [(0.032, 0.0, 0.615), (0.04, 0.004, 0.66), (0.052, 0.01, 0.72), (0.062, 0.014, 0.786)]
EAR_OUT = [(-0.034, 0.0, 0.615), (-0.058, 0.004, 0.658), (-0.105, 0.012, 0.712), (-0.152, 0.02, 0.752)]
EAR_R = [0.03, 0.053, 0.05, 0.028]


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) along the direction d from its centre, and its normal there."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def along(P, pts):
    """For points P: the share along a polyline (0 at its root, 1 at its end), the offset from its nearest point."""
    pts = np.array(pts, float)
    seg = np.diff(pts, axis=0)
    L = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0], np.cumsum(L)])
    best_d = np.full(len(P), np.inf); best_t = np.zeros(len(P)); best_o = np.zeros_like(P)
    for i in range(len(seg)):
        s = np.clip(((P - pts[i]) @ seg[i]) / (L[i] ** 2), 0, 1)
        q = pts[i] + s[:, None] * seg[i]
        o = P - q
        d = np.linalg.norm(o, axis=1)
        m = d < best_d
        best_d[m] = d[m]; best_t[m] = (cum[i] + s[m] * L[i]) / cum[-1]; best_o[m] = o[m]
    return best_t, best_o, best_d, cum[-1]


def board(ob):
    """The game board's check: what the model shows turned 31.5 degrees, against the square it is framed in."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    span = max(np.ptp(V[:, 0] * math.cos(a) + g * V[:, 1] * math.sin(a)) for g in (1, -1))
    print("KIT: board: corners %.3f = %.2f of the square, true span %.3f = %.2f, square %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, span, span / sq, sq))


def ear(k, name, pts, radii, bone, flat=0.42):
    """A long hare's ear: a broad blade flat to the front (fused), its pink lining with a dark swirl, its dark tip."""
    k.add(name, blade(pts, radii, (0, 1, 0), flat), FUR, bone)
    rmax = max(radii)
    def front(P):
        t, o, d, L = along(P, pts)
        return t, o, d, L, inside(o[:, 1] + 0.35 * rmax * flat, 0.0025) * inside(d - rmax * 1.3, 0.002)
    def lining(P):
        t, o, d, L, f = front(P)
        mid = inside(np.hypot(o[:, 0], o[:, 2]) - rmax * 0.66, 0.003)
        return f * mid * inside(0.12 - t, 0.02) * inside(t - 0.78, 0.02)
    def swirl(P):
        t, o, d, L, f = front(P)
        a = (t - 0.42) * L
        b = np.hypot(o[:, 0], o[:, 2]) * np.sign(o[:, 0] + 1e-9)
        r = np.hypot(a, b * 1.1)
        return f * np.clip(inside(np.abs(r - rmax * 0.38) - rmax * 0.085, 0.002) * inside(-a - b - rmax * 0.3, 0.003) + inside(np.hypot(a - rmax * 0.1, b) - rmax * 0.12, 0.002), 0, 1)
    def tip(P):
        t, o, d, L = along(P, pts)
        return inside(0.8 - t, 0.012) * inside(d - rmax * 1.5, 0.002)
    k.paint(lining, LINING)
    k.paint(swirl, SWIRL)
    k.paint(tip, TIP)


def tuft(k, name, c, d, length, r, colour, bone, mirror=False):
    """A short soft point of fur standing out of a surface (fused)."""
    c = np.array(c, float); d = unit(*d)
    k.add(name, tube([c - d * r * 0.4, c + d * length * 0.55, c + d * length], [r, r * 0.6, r * 0.2]), colour, bone,
          mirror=mirror)


def bell(k, name, c, down, r, bone):
    """A little gold bell: a lathe with a flared lip, a dark mouth under it and a clapper's ball, a loop on top."""
    c = np.array(c, float); down = unit(*down)
    prof = [(0, -1.05), (0.28, -1.02), (0.45, -0.85), (0.55, -0.4), (0.72, 0.0), (1.0, 0.42), (1.08, 0.6), (0.9, 0.62),
            (0, 0.5)]
    k.add(name, lathe(c, down, [(a * r, b * r) for a, b in prof], seg=20), GOLD, bone, fuse=False, surface="metal")
    k.add(name + "mouth", lathe(c, down, [(0, 0.5 * r), (0.86 * r, 0.6 * r), (0.6 * r, 0.64 * r), (0, 0.62 * r)], seg=20),
          GOLDD, bone, fuse=False, surface="metal")
    k.add(name + "ball", outward(ell(c + down * 0.66 * r, (0.3 * r, 0.3 * r, 0.3 * r), sub=1)), GOLDD, bone,
          fuse=False, surface="metal")


def ribbon(pts, facing, width, thick, taper=0.55, curl=0.0):
    """A flat cloth ribbon along a path (a sash's end, a hat's ribbon): its face turned to facing, tapering, a twist."""
    pts = np.array(pts, float)
    dense = []
    for i in range(len(pts) - 1):
        for t in np.linspace(0, 1, 8, endpoint=False):
            dense.append(pts[i] + (pts[i + 1] - pts[i]) * t)
    dense.append(pts[-1]); dense = np.array(dense)
    seg = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    T = np.gradient(dense, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    fac = np.array(facing, float)
    def at(u, v):
        uu = u[:, 0]
        P = np.stack([np.interp(uu, cum, dense[:, j]) for j in range(3)], axis=1)
        Tt = np.stack([np.interp(uu, cum, T[:, j]) for j in range(3)], axis=1)
        side = np.cross(Tt, fac); side /= np.linalg.norm(side, axis=1, keepdims=True)
        n = np.cross(side, Tt)
        tw = curl * uu
        sd = side * np.cos(tw)[:, None] + n * np.sin(tw)[:, None]
        w = width * (1 - taper * uu)
        return P[:, None, :] + sd[:, None, :] * (w[:, None, None] * (v[:, :, None] - 0.5))
    return outward(sheet(at, 40, 3, thick))


def head(k, hc, hr, mc, mr, s=1.0):
    """The line's head: the round tan head, the cream muzzle, spiky cheek tufts and a crest of fur on the crown."""
    k.add("head", ell(hc, hr), FUR, "head")
    k.add("muzzle", ell(mc, mr), CREAM, "head")
    k.add("jowl", ell(hc + np.array([0.055, -0.03, -0.035]) * s, np.array([0.045, 0.04, 0.04]) * s), FUR, "head",
          mirror=True)
    for i, (d, ln) in enumerate((((0.95, 0.1, -0.2), 0.042), ((0.88, 0.25, -0.5), 0.038), ((0.92, -0.05, 0.15), 0.036),
                                 ((0.8, 0.35, 0.35), 0.03))):
        p, n = on_ell(hc, hr, d)
        tuft(k, f"cheek{i}", p - n * 0.008 * s, n + np.array([0, 0.35, -0.15]), ln * s, 0.02 * s, FUR, "head", mirror=True)
    for i, d in enumerate(((0.0, -0.3, 1.0), (0.25, -0.1, 1.0), (-0.2, 0.1, 1.0))):
        p, n = on_ell(hc, hr, d)
        tuft(k, f"crown{i}", p - n * 0.008 * s, n + np.array([0.0, -0.3, 0.2]), 0.034 * s, 0.017 * s, FUR, "head")


def face(k, mc, mr, s=1.0):
    """The pink nose and the smirk over two buck teeth: what every eye state keeps (laid before build)."""
    np_, nn = on_ell(mc, mr, (0, -0.75, 0.66))
    k.decal(np_, nn, (0.016 * s, 0.012 * s), NOSE, eps=0.0025 * s, outline=polygon([(-1, 0.75), (1, 0.75), (0, -1)]),
            rings=6, segs=30)
    CB = srgb(CREAM)
    def mouth(u, v):
        c = np.tile(CB, (len(u), 1))
        line = 0.36 - 0.42 * u * u + 0.2 * u
        c[(np.abs(v - line) < 0.2) & (np.abs(u) < 0.9)] = LIP
        c[(np.abs(u) < 0.36) & (v < line) & (v > -0.84)] = LIP
        teeth = (np.abs(u) < 0.24) & (v < line - 0.18) & (v > -0.7)
        c[teeth] = TEETH
        c[teeth & (np.abs(u) < 0.04)] = LIP
        return c
    mp, mn = on_ell(mc, mr, (0, -0.86, -0.5))
    k.decal(mp, mn, (0.036 * s, 0.024 * s), mouth, eps=0.0025 * s, rings=16, segs=56)


def eye_set(k, hc, hr, eye_d, half, lid, s=1.0, drop0=0.0):
    """The line's eyes: brown irises, a black pupil and a glint, their tops cut by a brow sloping to the nose."""
    PTS = [(-1, -0.1), (-0.7, -0.68), (0.0, -0.9), (0.72, -0.62), (1, 0.0), (0.82, 0.66), (0.2, 0.8), (-0.55, 0.52)]
    def look_cut(drop):
        def look(u, v):
            c = np.tile(SCLERA, (len(u), 1))
            c[((u + 0.08) / 0.66) ** 2 + ((v + 0.1) / 0.8) ** 2 < 1] = IRIS
            c[((u + 0.08) / 0.38) ** 2 + ((v + 0.12) / 0.48) ** 2 < 1] = PUPIL
            c[((u - 0.06) / 0.18) ** 2 + ((v - 0.12) / 0.18) ** 2 < 1] = GLINT
            c[((u + 0.3) / 0.09) ** 2 + ((v + 0.4) / 0.08) ** 2 < 1] = GLINT
            top = np.interp(u, [-1, -0.3, 0.4, 1], [0.3, 0.58, 0.8, 0.86]) - drop
            c[v > top - 0.13] = INK
            c[v > top] = lid
            return c
        return look
    open_look = look_cut(drop0)
    fierce = look_cut(drop0 + 0.24)
    m = np.array([-1, 1, 1.0])
    def lay(state):
        look = fierce if state == "Fierce" else eye_look(state, open_look, lid, INK, line=0.17)
        p, n = on_ell(hc, hr, eye_d)
        k.decal(p, n, half, look, eps=0.003 * s, outline=polygon(PTS), rings=20, segs=56)
        k.decal(p * m, n * m, half, lambda u, v, look=look: look(-u, v), eps=0.003 * s,
                outline=polygon([(-a, b) for a, b in PTS]), rings=20, segs=56)
    return lay


def calusel(src, out):
    k = Kit(src, coat="fur")
    # The shirt: a tunic to the hips, a little flared at the hem; the neck
    k.add("torso", ell((0, 0.0, 0.385), (0.092, 0.076, 0.1)), SHIRT, "body", surface="cloth")
    k.add("hem", ell((0, 0.0, 0.29), (0.106, 0.09, 0.05)), SHIRT, "body", surface="cloth")
    k.add("neck", ell((0, -0.005, 0.47), (0.05, 0.045, 0.04)), FUR, "head")
    # Puffed sleeves forward and a little down, tan paws at chest height, the +X one round the stick
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        sh, el, wr = np.array((0.081, 0, 0.44)) * m, np.array((0.118, -0.04, 0.38)) * m, np.array((0.1, -0.1, 0.372)) * m
        k.add(f"shoulder{side}", ell(sh + np.array([0.008 * s, 0, -0.005]), (0.04, 0.038, 0.038)), SHIRT, f"arm{side}",
              surface="cloth")
        k.add(f"sleeve{side}", tube([sh, el, wr], [0.034, 0.033, 0.03]), SHIRT, f"arm{side}", surface="cloth")
        k.add(f"paw{side}", ell(wr + np.array([-0.006 * s, -0.026, 0.0]), (0.026, 0.028, 0.025)), FUR, f"arm{side}")
        k.add(f"cuff{side}", ring_band(wr - (wr - el) * 0.06, wr - el, 0.03, 0.016, thick=0.006), STITCH, f"arm{side}",
              fuse=False, surface="cloth")
    # Legs: round tan thighs under the hem, short shins, long cream-soled hare feet
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{side}", ell(np.array((0.054, 0.008, 0.2)) * m, (0.066, 0.07, 0.09)), FUR, f"leg{side}")
        k.add(f"shin{side}", tube([np.array((0.052, 0.012, 0.18)) * m, np.array((0.054, 0.02, 0.1)) * m,
                                   np.array((0.054, 0.012, 0.045)) * m], [0.05, 0.04, 0.032]), FUR, f"leg{side}")
        k.add(f"foot{side}", ell(np.array((0.055, -0.034, 0.024)) * m, (0.038, 0.074, 0.025)), CREAM, f"leg{side}")
        # The cord at the ankle and its bells
        ank = np.array((0.054, 0.014, 0.078)) * m
        k.add(f"cord{side}", ring_band(ank, (0, 0, 1), 0.031, 0.012, thick=0.007), CORD, f"leg{side}", fuse=False,
              surface="cloth")
        for j, a in enumerate((-60, -10, 40)):
            ang = math.radians(a)
            dirv = np.array([math.sin(ang) * s, -math.cos(ang), 0])
            bell(k, f"bell{side}{j}", ank + dirv * 0.045 + np.array([0, 0, -0.012]), (dirv[0] * 0.3, dirv[1] * 0.3, -1),
                 0.019, f"leg{side}")
    # The tail: a cream puff behind
    k.add("tail", ell((0, 0.088, 0.3), (0.038, 0.036, 0.04), deform=lumpy(5, 3, 0.2)), CREAM, "tail")
    # The head
    head(k, HC, HR, MC, MR)
    ear(k, "earR", EAR_UP, EAR_R, "earR")
    ear(k, "earL", EAR_OUT, EAR_R, "earL")
    # The sash: a red band round the waist, knotted on the +X front, its two ends flying out to +X
    k.add("sash", ring_band((0, 0.0, 0.34), (0, 0, 1), lambda v: 0.098 + 0.0 * v, 0.032, thick=0.012), SASH, "body",
          fuse=False, surface="cloth")
    knot = np.array([0.068, -0.075, 0.34])
    k.add("knot", outward(ell(knot, (0.019, 0.014, 0.018), sub=2)), SASH, "body", fuse=False, surface="cloth")
    k.add("sashend0", ribbon([knot, knot + (0.04, 0.0, -0.035), knot + (0.085, 0.02, -0.06), knot + (0.12, 0.05, -0.065)],
                             (0, -1, 0.3), 0.034, 0.01), SASH, "body", fuse=False, surface="cloth")
    k.add("sashend1", ribbon([knot, knot + (0.045, 0.01, -0.01), knot + (0.09, 0.04, -0.012), knot + (0.12, 0.07, 0.0)],
                             (0, -1, 0.5), 0.03, 0.01, curl=0.8), SASH, "body", fuse=False, surface="cloth")
    # The stick in the +X paw, leaning out, clear of the face
    g = np.array([0.105, -0.13, 0.37]); d = unit(0.5, -0.25, 1.0)
    k.add("stick", outward(tube([g - d * 0.09, g + d * 0.05, g + d * 0.12], [0.014, 0.013, 0.012])), STICK, "armR",
          fuse=False, surface="leaf")
    k.add("knob", outward(ell(g + d * 0.03 + np.array([0.012, 0, 0]), (0.009, 0.009, 0.012), sub=1)), STICK, "armR",
          fuse=False, surface="leaf")

    # Embroidery: the hem's band and zigzag, the collar and its V
    def hem(P):
        z = P[:, 2]
        return inside(np.abs(z - 0.256) - 0.009, 0.002) * inside(P[:, 2] - 0.274, 0.003)
    def zig(P):
        th = np.arctan2(P[:, 1], P[:, 0])
        return inside(np.abs(P[:, 2] - (0.257 + 0.004 * tri(th * 14 / (2 * math.pi)))) - 0.0022, 0.0015)
    k.paint(hem, STITCH, on=["hem", "torso"])
    k.paint(zig, STITCH2, on=["hem", "torso"])
    def collar(P):
        z, x = P[:, 2], P[:, 0]
        ring = inside(np.abs(z - 0.462) - 0.006, 0.002)
        vee = inside(np.abs(np.abs(x) - (z - 0.405) * 0.42) - 0.0055, 0.002) * inside(0.405 - z, 0.003) * inside(z - 0.465, 0.003)
        return np.clip(ring + vee, 0, 1) * inside(P[:, 1] + 0.02, 0.006)
    k.paint(collar, STITCH, on=["torso"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.462) - 0.006, 0.002) * inside(-P[:, 1] - 0.0, 0.006), STITCH,
            on=["torso"])
    # The cream chest fur showing in the V, the muzzle's crisp edge kept
    face(k, MC, MR)
    k.build(voxel=0.0058, smooth=4, band=0.008, wband=0.045)
    board(k.ob)

    k.eye_states(eye_set(k, HC, HR, EYE_D, EYE_HALF, srgb(FUR)))
    k.export(out)


if __name__ == "__main__":
    calusel(*args())
