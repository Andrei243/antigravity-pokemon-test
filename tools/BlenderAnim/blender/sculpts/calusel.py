# Calusel, the little dancer (Carpathia No. 10190), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calusel.py -- <the export's Calusel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10190-Calusel.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 190): a small golden hare in the middle of a calus step: up on the toes of one foot, the other leg kicked out so that
# its sole shows, one arm flung wide with its fingers spread and the other raised with a short stick; a loose white shirt
# embroidered in dark red at the collar, the shoulders, the cuffs and the hem, a red sash knotted at the side with its
# ends flying; cords of green and red with brass bells under the knees; great leaf-shaped ears streaming to one side,
# scrolls on them, rosy within; a wide sly face, big brown eyes under dark brows, two buck teeth, spiked cheeks.
#
# The dancers' costume is here; calusar.py takes it through sibling("calusel"): cloth (a garment swept along a line, with
# folds and a colour for every point), stitch (an embroidered band), bell, scroll_on (a scroll laid on an ear), streamer,
# palm (an open paw), dancer_head and dancer_eye. The body is on the hares' frame (iepurel.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, tri, unit, spline, ribbon, cord, outward, sibling, args

ie = sibling("iepurel")
lu, mix, loft, lick, foot, leg, tint, Turn = ie.lu, ie.mix, ie.loft, ie.lick, ie.foot, ie.leg, ie.tint, ie.Turn

FUR, FURD, CREAM, CREAMD = "#E0A95F", "#C08643", "#F2DFB6", "#D9BE8E"
LINING, LININGD, TIP, SWIRL = "#DB9A78", "#B87456", "#4A3A2E", "#6A4A32"
NOSE, INK, LINE, BROW = "#C07E66", "#2B1A12", "#8A5A34", "#8A5A30"
SHIRT, SHIRTD, STITCH, WHITE = "#EDEFF2", "#B9B7C8", "#8E1E36", "#F3EDE6"
SASH, SASHD, GOLD, GOLDD = "#DE2A24", "#A31820", "#D9AE3E", "#4A3310"
GREEN, RED, WOOD, WOODD, WOODL = "#2F7A3C", "#C22A26", "#7E4C30", "#5A3320", "#B98A5A"
IRIS, IRISD, PUPIL = "#9A5E30", "#5E3418", "#1C100A"


# ==== the dancers' costume ====================================================================================================
def cloth(k, name, pts, wide, deep, colour, bone, front=(0, -1, 0), folds=None, nu=64, nv=96, within="#8F8CA6", share=None, tuck=0.012, dense=()):
    """
    A garment swept along pts: wide and deep are its half width and half depth at stations along it, front the way the
    middle of its face looks. folds(u, t): how much each point stands out (a factor), colour(u, t): a colour a point, for u
    0 to 1 along it and t in turns round it, 0 at the front, 0.25 at its own +side. dense: the stretches of u that are
    embroidered, which get more points. Its ends are closed a little within.
    """
    U = np.linspace(0, 1, nu)
    for a, b in dense:
        U = np.concatenate([U[(U < a - 0.004) | (U > b + 0.004)], np.linspace(a, b, 11)])
    U = np.sort(U); nu = len(U); Q = spline(pts, n=201); P = np.stack([np.interp(U, np.linspace(0, 1, 201), Q[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.array(front, float)
    B = f[None] - T * (T @ f)[:, None]; B /= np.linalg.norm(B, axis=1, keepdims=True); A = np.cross(B, T); A *= np.where(A[:, :1] < 0, -1, 1) if abs(A[nu // 2, 0]) > 0.3 else 1
    st = lambda v: np.maximum(np.interp(U, np.linspace(0, 1, 201), spline([(a, 0, i * 0.02) for i, a in enumerate(v)], n=201)[:, 0]), 0.002) if len(v) > 2 else v[0] + (v[-1] - v[0]) * U
    W, D = st(wide), st(deep); t = np.linspace(-0.5, 0.5, nv, endpoint=False); uu, tt = np.meshgrid(U, t, indexing="ij")
    g = folds(uu, tt) if folds else np.ones_like(uu); th = tt * 2 * math.pi
    V = P[:, None] + A[:, None] * (W[:, None] * np.sin(th) * g)[..., None] + B[:, None] * (D[:, None] * np.cos(th) * g)[..., None]
    C = colour(uu.ravel(), tt.ravel()); X = [V.reshape(-1, 3)]; K = [C]; dark = srgb(within)
    for e, s in ((0, 1), (nu - 1, -1)):                                                        # the two hems, turned in
        X += [P[e] + (V[e] - P[e]) * 0.93 + T[e] * tuck * 0.2 * s, P[e] + (V[e] - P[e]) * 0.86 + T[e] * tuck * s, (P[e] + T[e] * tuck * s)[None]]; K += [np.tile(dark, (nv, 1)), np.tile(dark, (nv, 1)), dark[None]]
    F = [[i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j] for i in range(nu - 1) for j in range(nv)]; at = nu * nv
    for e, s in ((0, 1), (nu - 1, -1)):
        r0, r1, r2, m = e * nv, at, at + nv, at + 2 * nv
        for a, b in ((r0, r1), (r1, r2)):
            F += [[a + j, b + j, b + (j + 1) % nv, a + (j + 1) % nv][::s] for j in range(nv)]
        F += [[r2 + j, m, r2 + (j + 1) % nv][::s] for j in range(nv)]; at += 2 * nv + 1
    tint(k, name, outward((np.vstack(X), F)), np.vstack(K), bone, share=share, surface="cloth")


def stitch(C, a, t, n, ground=STITCH, thread=WHITE, on=None):
    """An embroidered band over colours C: a runs 0 to 1 across it (outside that, nothing), t in turns round, n diamonds."""
    m = (a >= 0) & (a <= 1) if on is None else (a >= 0) & (a <= 1) & on
    C[m] = srgb(ground); d = np.abs((t * n) % 1 - 0.5) * 2 + np.abs(a - 0.5) * 2 / 0.86
    C[m & (d < 0.93) & (d > 0.24)] = srgb(thread)
    return C


def bell(k, name, c, down, r, bone):
    """A small brass bell: a ball with a dark slit across its lower half and a loop."""
    c, d = np.array(c, float), unit(*down); s = unit(*np.cross(d, (0.3, 0.9, 0.2))); e = np.cross(d, s)
    k.add(name, outward(ell(c, (r, r, r), sub=2)), GOLD, bone, fuse=False, surface="metal")
    k.add(name + "slit", tube([c + (s * math.sin(a) + d * math.cos(a)) * r * 0.99 for a in np.linspace(-1.15, 1.15, 7)], [r * 0.06, r * 0.13, r * 0.13, r * 0.13, r * 0.13, r * 0.13, r * 0.06], seg=5, per=1), GOLDD, bone, fuse=False)
    k.add(name + "loop", tube([c - d * r * 0.9 - s * r * 0.2, c - d * r * 1.32, c - d * r * 0.9 + s * r * 0.2], [r * 0.12] * 3, seg=5, per=3), GOLD, bone, fuse=False, surface="metal")


def scroll_on(k, name, at, width, colour, bone, behind=False, r=0.052, flip=1):
    """Two scrolls run together up an ear, on its hollow or its back: at is the ear's own places."""
    big = [(0.62 + math.cos(a) * q * 0.115, math.sin(a) * q * 0.4 * flip) for a, q in ((a, 0.16 + 0.84 * a / 7.6) for a in np.linspace(0.6, 7.6, 24))]
    stem = [(0.5, 0.36 * flip), (0.43, 0.24 * flip), (0.36, -0.02 * flip), (0.3, -0.2 * flip), (0.24, -0.16 * flip), (0.225, 0.06 * flip), (0.27, 0.12 * flip)]
    for i, (L, q) in enumerate(((big, 1.0), ([big[-1]] + stem, 0.9))):
        P = [at(u, v, width * 0.012, behind) for u, v in L]
        k.add(f"{name}{i}", tube(P, [width * r * 0.7 * q] + [width * r * q] * (len(P) - 2) + [width * r * 0.7 * q], seg=7, per=2 if i == 0 else 5), colour, bone, fuse=False)


def streamer(k, name, pts, w, colour, bone, end=None, face=None, twist=None, thick=0.006, share=None):
    """A flat ribbon along pts, its end cut to a swallow's tail in end's colour or its own."""
    k.add(name, ribbon(pts, w, thick=thick, face=face, twist=twist), colour, bone, fuse=False, surface="cloth")
    if share:
        k.parts[-1]["share"] = share


def palm(k, tag, c, f, up, r, colour, line, bone, spread=1.0):
    """An open paw at c, its three blunt fingers spread along f and its thumb up."""
    c, f = np.array(c, float), unit(*f); up = np.array(up, float); up = unit(*(up - f * (up @ f))); s = np.cross(f, up)
    k.add(f"palm{tag}", ell(c, (r * 0.78,) * 3, deform=lambda V: V @ np.stack([f, up * 0.95, s * 0.62])), colour, bone)
    for i, a in enumerate((34, 0, -34)):
        a = math.radians(a * spread); d = f * math.cos(a) + up * math.sin(a)
        k.add(f"finger{tag}{i}", tube([c + d * r * 0.4, c + d * r * 1.1, c + d * r * 1.55 + s * r * 0.12], [r * 0.34, r * 0.34, r * 0.3], seg=12), colour, bone)
    d = unit(*(up * 0.9 + f * 0.25 - s * 0.2)); k.add(f"thumb{tag}", tube([c + d * r * 0.3 - f * r * 0.2, c + d * r * 0.85 - f * r * 0.1, c + d * r * 1.2 + f * r * 0.08], [r * 0.3, r * 0.29, r * 0.25], seg=12), colour, bone)


def dancer_head(F, long=1.0):
    """The dancers' face: the hares' skull with a wide pale jaw."""
    ie.head(F, FUR, CREAM, NOSE, long=long, jowl=1.12, chin=1.3)


def jaw_paint(F, P, C, hd, low=0.0):
    """The pale lower half of the face, from the lips back over the cheeks."""
    q = F.back(P); a = np.abs(q[:, 0])
    m = smoothstep(0.035, -0.035, q[:, 2] - low - np.interp(a, [0, 0.22, 0.45, 0.7, 0.95], [-0.36, -0.3, -0.34, -0.42, -0.3])) * smoothstep(0.1, 0.02, q[:, 1])
    return mix(C, CREAM, m * hd)


def whisker_spikes(k, F, spikes, tag="spike"):
    """Broad points of fur standing out from the cheeks: (root, way out, tip, half width, colour) on the +X side."""
    for i, (a, b, c, w, col) in enumerate(spikes):
        F.add(f"{tag}{i}", lick([a, b, c], [w, w * 0.8, 0.012], (0.45, -0.85, 0.2), 0.5), col, both=True, fuse=False)


def teeth(F, tree, x=0.13, top=-0.58, low=-0.84):
    """Two buck teeth under the lip."""
    for s in (1, -1):
        P = [ie.cast(tree, F, s * a * x, top, 0.0) + (F.at((0, 0, z)) - F.at((0, 0, top))) for a in (0.05, 0.95) for z in (top, low)]; d = F.way((0, -1, 0)) * 0.05 * F.g
        F.k.add(f"tooth{s}", hull([p + d * (1 if i % 2 == 0 else 0.7) for i, p in enumerate(P)] + [p - d * 2 for p in P], merge=0), "#FBF8F0", F.bone, fuse=False, surface="shell")


def dancer_eye(iris=IRIS, irisd=IRISD, pupil=PUPIL, white="#FBF9F4"):
    """A big bright eye: brown, dark above, one glint."""
    W, I, D, U = (srgb(c) for c in (white, iris, irisd, pupil))
    def look(u, v):
        c = np.tile(W, (len(u), 1)); e = np.hypot((u + 0.12) / 0.6, (v + 0.02) / 0.8)
        q = e < 1; c[q] = mix(np.tile(I, (int(q.sum()), 1)), D, smoothstep(-0.1, 0.6, v[q])); c[(e < 1) & (e > 0.86)] = D
        c[e < 0.56] = U
        c[np.hypot((u + 0.3) / 0.2, (v - 0.3) / 0.22) < 1] = (0.98, 0.98, 0.98)
        c[np.hypot((u - 0.12) / 0.09, (v + 0.36) / 0.1) < 1] = (0.9, 0.86, 0.8)
        c[v > np.interp(u, [-1, -0.7, -0.12, 0.45, 0.88, 1.04], [-0.3, 0.18, 0.56, 0.74, 0.5, 0.0])] = U              # the lash, drawn along the lid
        return c
    return look


EYE = [(p[0], p[1]) for p in spline([(-1.02, -0.16, 0), (-0.7, 0.36, 0), (-0.12, 0.74, 0), (0.45, 0.92, 0), (0.88, 0.68, 0), (1.04, 0.1, 0), (0.86, -0.5, 0), (0.35, -0.88, 0), (-0.3, -0.92, 0), (-0.84, -0.66, 0)], per=4, closed=True)]


# ==== Calusel ================================================================================================================
# Skeleton: body (0, 0, 0.384), arms (+-0.081, 0, 0.434), head (0, 0, 0.484), ears (+-0.031, 0, 0.601), legs
# (+-0.043, 0, 0.285), tail (0, 0.068, 0.285).
VOXEL, SMOOTH = 0.0058, 4
FIST, STICKWAY = np.array([-0.2, -0.062, 0.585]), unit(0.5, 0.16, 0.86)
HAND = np.array([0.252, 0.0, 0.402])
RAISED = 0.25                                                                          # how much of the raised arm's swing is the arm's own
TAIL = [(0.02, 0.066, 0.3), (0.05, 0.112, 0.296), (0.086, 0.14, 0.322), (0.092, 0.14, 0.362), (0.084, 0.124, 0.395)]
TAILR = [0.022, 0.031, 0.034, 0.027, 0.01]


def raised(V):
    return {"armL": np.full(len(V), RAISED), "body": np.full(len(V), 1 - RAISED)}


def add_body(k):
    k.add("hips", ell((0, 0.006, 0.272), (0.088, 0.07, 0.052)), FUR, "body")
    k.add("chest", ell((0, 0.0, 0.42), (0.06, 0.05, 0.07)), FUR, "body")
    k.add("neck", loft([((0, -0.002, 0.455), 0.034, 0.032, 0.03), ((0.0, -0.01, 0.49), 0.034, 0.032, 0.03), ((0.0, -0.014, 0.53), 0.04, 0.038, 0.04)], (0, 1, 0)), FUR, "head")
    # the far leg carries it, up on its toes; the near one is kicked out, its shin folded back and its sole to the front
    leg(k, "legL", [((-0.045, 0.0, 0.275), 0.054, 0.058, 0.06), ((-0.066, -0.014, 0.23), 0.06, 0.066, 0.066), ((-0.07, -0.022, 0.18), 0.048, 0.052, 0.054), ((-0.06, 0.004, 0.14), 0.031, 0.031, 0.036), ((-0.05, 0.022, 0.105), 0.026, 0.027, 0.029), ((-0.052, 0.014, 0.075), 0.028, 0.03, 0.027)], FUR, "legL")
    foot(k, "L", (-0.044, 0.042), (-0.078, -0.112), 0.082, 0.05, CREAM, LINE, "legL", toes=3, lift=0.055)
    leg(k, "legR", [((0.04, 0.004, 0.268), 0.046, 0.05, 0.054), ((0.076, -0.016, 0.229), 0.055, 0.058, 0.062), ((0.11, -0.036, 0.196), 0.049, 0.05, 0.054), ((0.106, -0.01, 0.168), 0.034, 0.034, 0.036), ((0.09, 0.024, 0.146), 0.028, 0.028, 0.03)], FUR, "legR")
    way = unit(0.86, 0.3, 0.42); T = Turn.on((0.07, 0.03, 0.128), way, (-0.62, 0.95, 0.1))                          # the foot runs out to the side, its back turned away
    foot(k, "R", (0, 0), (0, -0.17), 0.084, 0.05, CREAM, LINE, "legR", toes=3, T=T)
    for i, (x, y, a, b) in enumerate(((0.0, -0.072, 0.021, 0.027), (-0.025, -0.122, 0.0105, 0.014), (0.0, -0.133, 0.0115, 0.015), (0.025, -0.122, 0.0105, 0.014))):
        k.decal(T(x, y, 0.0), T.way(0, 0, -1), (a, b), "#C08A70", up=T.way(0, -1, 0), eps=0.003, rings=5, segs=28)
    lu.brush(k, "tail", TAIL, TAILR, FUR)
    palm(k, "R", HAND, (0.93, 0.06, 0.0), (0, 0, 1), 0.034, CREAM, LINE, "armR")
    k.add("wristR", tube([(0.17, 0.0, 0.418), HAND], [0.022, 0.021]), FUR, "armR")
    k.add("wristL", tube([(-0.172, -0.045, 0.515), FIST - (-0.006, -0.004, 0.02)], [0.022, 0.021]), FUR, "armL")
    k.shaft = ie.fist(k, "L", FIST, (-0.18, -0.12, 0.95), (0.3, -0.95, -0.05), 0.041, CREAM, LINE, "armL", thumb=1, grip=0.35)


def head_frame(k):
    return ie.Frame(k, (0.004, -0.026, 0.572), 0.1, yaw=-16, pitch=2, roll=-5)


def add_ears(k, F):
    tones = (FUR, LINING, LININGD, TIP)
    # both stream to +X: the near one shows its hollow, the far one its back
    r = F.at((0.5, 0.14, 0.56)); W = 0.118
    a = ie.ear(k, "earR", [r, r + (0.06, 0.01, 0.036), r + (0.15, 0.03, 0.078), r + (0.258, 0.056, 0.1)], W, (0.42, -0.85, 0.3), "earR", tones, tip=0.84, down=0.34, lined=(0.1, 0.92), line=0.74, prof=LEAF)
    scroll_on(k, "scrollR", a, W, SWIRL, "earR"); scroll_on(k, "scrollRb", a, W, SWIRL, "earR", behind=True, flip=-1)
    l = F.at((-0.26, 0.2, 0.74))
    b = ie.ear(k, "earL", [l, l + (0.004, 0.01, 0.052), l + (0.036, 0.022, 0.118), l + (0.098, 0.04, 0.176)], W, (-0.5, 0.85, 0.1), "earL", tones, tip=0.85, down=0.26, lined=(0.1, 0.92), line=0.74, prof=LEAF)
    scroll_on(k, "scrollL", b, W, SWIRL, "earL", behind=True); scroll_on(k, "scrollLb", b, W, SWIRL, "earL", flip=-1)


LEAF = ((0, 0.36), (0.1, 0.55), (0.26, 0.86), (0.44, 1.0), (0.62, 0.94), (0.78, 0.7), (0.9, 0.38), (0.96, 0.2), (1.0, 0.04))


def shirt_colours(u, t):
    """White, shaded low; the collar, the placket at the breast and the hem worked in dark red."""
    C = np.tile(srgb(SHIRT), (len(u), 1)); C = mix(C, SHIRTD, smoothstep(0.3, 0.62, u) * smoothstep(0.7, 0.62, u) * 0.4)
    C = stitch(C, u / 0.1, t, 12)
    C = stitch(C, (u - 0.865) / 0.125, t, 15); C[u > 0.985] = srgb(STITCH)
    p = (np.abs(t) < 0.076) & (u < 0.36); C[p] = srgb(STITCH)
    C[p & (np.abs(np.abs(t) - 0.05) < 0.009) & (u < 0.32) & (u > 0.1)] = srgb(WHITE)
    C[(np.abs(t) < 0.034 * smoothstep(0.26, 0.04, u)) & (u < 0.25)] = srgb(CREAMD)
    return C


def shirt_folds(u, t):
    a = 2 * math.pi * t
    low = smoothstep(0.62, 1.0, u); blouse = smoothstep(0.2, 0.5, u) * smoothstep(0.64, 0.56, u)
    return 1 + low * 0.07 * (np.cos(7 * a + 0.6) + 0.4 * np.cos(12 * a + 2)) + low * 0.2 * np.exp(-((t - 0.13) / 0.1) ** 2) + low * 0.08 * np.exp(-((t + 0.14) / 0.1) ** 2) + low * 0.17 * np.exp(-((t + 0.35) / 0.1) ** 2) + blouse * 0.035 * np.cos(9 * a + 1.2 + 3 * u)


SEWN = ((0.18, 0.32), (0.8, 0.97))


def sleeve_colours(cuff=0.2, n=8, shoulder=(0.18, 0.32)):
    def f(u, t):
        C = np.tile(srgb(SHIRT), (len(u), 1)); C = mix(C, SHIRTD, 0.35 * smoothstep(0.55, 0.8, u))
        C = stitch(C, (u - (1 - cuff)) / (cuff - 0.03), t, n); C[u > 0.97] = srgb(STITCH)
        return stitch(C, (u - shoulder[0]) / (shoulder[1] - shoulder[0]), t, n)
    return f


def sleeve_folds(u, t):
    a = 2 * math.pi * t; m = smoothstep(0.2, 0.45, u) * smoothstep(0.84, 0.74, u)
    return 1 + m * (0.05 * np.cos(5 * a + 9 * u) + 0.035 * np.cos(26 * u + 2 * a))


def skirt(high, low, part=0.55, middle=0.02):
    """How a shirt's tail goes along with the thighs under it: nothing at high, part of their way at low, each side with its own."""
    def f(V):
        m = smoothstep(high, low, V[:, 2]) * part; r = smoothstep(-middle, middle, V[:, 0])
        return {"body": 1 - m, "legR": m * r, "legL": m * (1 - r)}
    return f


def add_costume(k):
    Z = (0.488, 0.466, 0.44, 0.405, 0.37, 0.347, 0.325, 0.292, 0.258)
    cloth(k, "shirt", [(0, y, z) for y, z in zip((0.004, 0.004, 0.002, 0, 0, 0, 0, 0, 0), Z)], (0.047, 0.049, 0.078, 0.086, 0.092, 0.074, 0.088, 0.108, 0.124), (0.046, 0.048, 0.057, 0.067, 0.073, 0.06, 0.072, 0.088, 0.1), shirt_colours, "body", folds=shirt_folds, nu=60, nv=120, dense=((0, 0.1), (0.865, 0.99)), share=skirt(0.325, 0.262))
    cloth(k, "sleeveR", [(0.036, 0, 0.446), (0.096, 0.0, 0.438), (0.15, 0.0, 0.424), (0.205, 0.0, 0.41)], (0.034, 0.042, 0.043, 0.047, 0.036, 0.034), (0.034, 0.042, 0.043, 0.047, 0.036, 0.034), sleeve_colours(), "armR", folds=sleeve_folds, nu=36, nv=64, dense=SEWN)
    cloth(k, "sleeveL", [(-0.03, 0.004, 0.436), (-0.092, -0.01, 0.446), (-0.144, -0.03, 0.478), (-0.184, -0.05, 0.54)], (0.034, 0.042, 0.043, 0.047, 0.036, 0.034), (0.034, 0.042, 0.043, 0.047, 0.036, 0.034), sleeve_colours(), "armL", front=(0.3, -0.9, 0.3), folds=sleeve_folds, nu=36, nv=64, share=raised, dense=SEWN)
    # the sash: a band of three folds, its knot at the side and its two ends flying
    def wrap(u, t):
        return np.tile(srgb(SASH), (len(u), 1)) * (1 - 0.35 * smoothstep(0.7, 1.0, np.abs(np.sin(u * math.pi * 3 + 1.2 * np.sin(2 * math.pi * t))))[:, None])
    cloth(k, "sash", [(0, 0, 0.366), (0, 0, 0.35), (0, 0, 0.332)], (0.087, 0.085, 0.089), (0.073, 0.071, 0.075), wrap, "body", folds=lambda u, t: 1 + 0.03 * np.abs(np.sin(u * math.pi * 3 + 1.2 * np.sin(2 * math.pi * t))), nu=22, nv=72, within=SASHD, tuck=0.004)
    n = np.array([-0.052, -0.066, 0.349]); FACE = (0.52, -0.85, 0.25)
    k.add("knot", outward(ell(n, (0.018, 0.015, 0.021), rot=(0, 20, -30), sub=3)), SASHD, "body", fuse=False, surface="cloth")
    streamer(k, "end0", [n, n + (-0.036, -0.02, 0.016), n + (-0.084, -0.03, 0.03), n + (-0.122, -0.052, 0.012)], [0.02, 0.032, 0.036, 0.04], SASH, "body", face=FACE, twist=(0, 10, -16, 24))
    streamer(k, "end1", [n, n + (-0.03, -0.022, -0.012), n + (-0.072, -0.04, -0.018), n + (-0.1, -0.05, -0.056)], [0.02, 0.03, 0.034, 0.038], "#C82220", "body", face=FACE, twist=(0, -12, 14, -10))
    # the stick through the raised fist, its bark dark and its cut ends pale, a stub of a twig on it
    c, _ = k.shaft; d = STICKWAY; at = lambda s, x=0.0, y=0.0: c + d * s + unit(*np.cross(d, (0, 1, 0))) * x + np.array([0, -1, 0]) * y
    V = tube([at(-0.095), at(-0.03, 0.001), at(0.05, -0.001), at(0.14)], [0.0155, 0.0145, 0.0145, 0.0165], seg=14, per=6)
    X, _ = V; g = 0.5 + 0.5 * np.sin(X[:, 0] * 420 + 3 * np.sin(X[:, 2] * 60)); C = mix(np.tile(srgb(WOOD), (len(X), 1)), WOODD, smoothstep(0.55, 0.9, g)); s = (X - c) @ d; C[(s > 0.143) | (s < -0.098)] = srgb(WOODL)
    tint(k, "stick", V, C, "armL", share=raised, surface="leaf")
    k.add("twig", tube([at(0.075, 0.004), at(0.092, 0.024), at(0.112, 0.03)], [0.0085, 0.0078, 0.0066], seg=9), WOODD, "armL", fuse=False, surface="leaf"); k.parts[-1]["share"] = raised
    # cords and bells under the knees
    for side, c, ax, r in (("L", (-0.055, 0.014, 0.12), unit(0.2, 0.42, -0.88), 0.031), ("R", (0.098, 0.006, 0.158), unit(-0.36, 0.72, -0.5), 0.034)):
        c = np.array(c); a = unit(*np.cross(ax, (0.52, -0.85, 0.17))); b = np.cross(ax, a); ring = lambda q, e=1.0, o=0.0: c + (a * math.cos(q) + b * math.sin(q)) * r * e + ax * o
        for i, (S, col) in enumerate(zip(cord([ring(q, 1.12) for q in np.linspace(0, 2 * math.pi, 15)], 0.0085, turns=8, seg=6, per=4), (GREEN, RED))):
            k.add(f"cord{side}{i}", S, col, f"leg{side}", fuse=False, surface="cloth")
        F = np.array([0.52, -0.85, 0.17]); q0 = math.atan2(F @ b, F @ a)
        for i, e in enumerate((-1.25, -0.45, 0.4, 1.2)):
            p = ring(q0 + e, 1.5, 0.014 * (i % 2)) + np.array([0, 0, -0.012]); bell(k, f"bell{side}{i}", p, unit(*(np.array([0, 0, -1.0]) + (p - c) * 6)), 0.0165, f"leg{side}")


def skin(F):
    def colour(P, C):
        x, y, z = P.T; q = F.back(P); hd = smoothstep(1.4, 1.3, np.linalg.norm(q * (1, 0.72, 0.9), axis=1)) * (z > 0.47)
        C = jaw_paint(F, P, C, hd)
        # the thighs pale within and before
        C = mix(C, CREAM, smoothstep(0.2, -0.2, (np.abs(x) - np.interp(z, [0.14, 0.18, 0.25], [0.05, 0.066, 0.08])) * 30 + (y + 0.03) * 14 + 0.25 * tri(z * 40)) * (z < 0.275) * smoothstep(0.14, 0.15, z) * (y < 0.0))
        return mix(C, CREAM, smoothstep(0.121, 0.128, y) * (z > 0.27) * (z < 0.42))
    return colour


def add_fur(k, F):
    fur = ie.Fur(k, VOXEL, SMOOTH, 19); g = F.g
    soft = dict(flick=0.16, wild=0.3, sway=0.16, ridge=0.26, thick=0.0035, lift=0.005)
    for s, side, X in ((1, "R", ((0.142, -0.01, 0.236), (0.15, -0.028, 0.212), (0.146, 0.0, 0.2))), (-1, "L", ((-0.124, 0.0, 0.215), (-0.114, 0.022, 0.196), (-0.118, -0.02, 0.19)))):
        for i, p in enumerate(X):
            fur.lay(f"thigh{side}{i}", p, (0.35 * s, 0.25, -1), 0.048, 0.013, FUR, f"leg{side}", flick=0.2, free=0.55, sink=0.75, lift=0.0)
    for s, side in ((1, "R"), (-1, "L")):
        fur.tier(f"ruff{side}", [F.at(np.array(p) * (s, 1, 1)) for p in ((0.74, 0.2, 0.3), (0.84, 0.24, -0.1), (0.72, 0.22, -0.56), (0.35, 0.1, -0.86))], F.way((0.5 * s, 1, -0.4)), 5, 0.42 * g, 0.14 * g, FUR, "head", **soft)
    # spikes at the cheeks, and the forelock blown up off the brow
    whisker_spikes(k, F, (((0.66, -0.2, -0.04), (0.96, -0.02, 0.06), (1.3, 0.14, 0.2), 0.16, FUR), ((0.68, -0.22, -0.26), (1.02, -0.02, -0.28), (1.4, 0.16, -0.22), 0.18, FUR), ((0.6, -0.24, -0.5), (0.92, -0.06, -0.62), (1.22, 0.1, -0.7), 0.18, CREAM)))
    for i, (P, w) in enumerate((([(0.0, -0.5, 0.68), (0.04, -0.62, 0.94), (0.2, -0.6, 1.2), (0.46, -0.52, 1.34)], 0.17), ([(-0.18, -0.42, 0.74), (-0.24, -0.56, 0.98), (-0.2, -0.6, 1.2), (-0.06, -0.62, 1.4)], 0.16), ([(0.2, -0.42, 0.72), (0.36, -0.5, 0.88), (0.58, -0.46, 0.98), (0.82, -0.36, 0.98)], 0.15), ([(-0.3, -0.4, 0.68), (-0.46, -0.6, 0.84), (-0.62, -0.68, 0.94), (-0.8, -0.66, 0.92)], 0.13))):
        F.add(f"lock{i}", lick(P, [w * 0.9, w, w * 0.62, 0.01], (0.3, -0.9, 0.3), 0.5), FUR, fuse=False)
    lu.brush_fur(fur, "brush", TAIL, TAILR, ((0.14, 0, 360, 7, 0.038, FUR), (0.36, 80, 280, 5, 0.04, CREAM), (0.36, -80, 80, 4, 0.04, FUR), (0.58, 70, 290, 5, 0.038, CREAM), (0.58, -70, 70, 3, 0.038, FUR)), end=(6, 0.048, 0.012, (CREAM, FUR)), flick=0.2)
    return fur


def raise_arm(P, W, bi):
    """The raised arm goes with the body for the most part: swung as the clips swing it, it would carry the stick through the head."""
    a, b = bi["armL"], bi["body"]; W = W.copy(); W[:, b] += W[:, a] * (1 - RAISED); W[:, a] *= RAISED
    return W


def calusel(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    dancer_head(F)
    fur = add_fur(k, F)
    ie.toelines(k, fur.tree)
    ie.mouth(F, fur.tree, INK, r=0.03, line=((0.0, -0.56), (0.14, -0.67), (0.28, -0.64), (0.4, -0.55), (0.48, -0.44)))
    teeth(F, fur.tree)
    for s in (1, -1):
        F.add(f"brow{s}", lick([np.array(p) * (s, 1, 1) for p in ((0.13, -0.96, 0.26), (0.3, -0.92, 0.39), (0.52, -0.8, 0.5), (0.7, -0.56, 0.5))], [0.05, 0.085, 0.075, 0.01], (0.3 * s, -0.85, 0.4), 0.5), BROW, fuse=False)
    add_ears(k, F)
    add_costume(k)
    for p in k.parts:
        if p["bone"] == "armL" and not p["fuse"] and not p.get("share"):
            p["share"] = raised
    k.weigh = raise_arm
    ie.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.022)
    lu.eyes(k, F, (0.5, -0.76, 0.06), (0.62, -0.78, 0.06), (0.33, 0.33), EYE, dancer_eye(), FUR, INK, line=0.15, lift=0.0044)
    k.export(out)


if __name__ == "__main__":
    calusel(*args())
