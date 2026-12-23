# Vulpita (Carpathia No. 10089) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/vulpita.py -- <the export's Vulpita.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10089-Vulpita.jpg) and its brief (CP-dex-2b-mountains-more.md, 89): a
# red fox cub that sits as if caught at something, one black paw held up before its breast: a slender neck and an S of
# a back down to round haunches, one hind foot ahead of the other; a broad face that tapers to a small dark nose, narrow
# amber eyes in a dark mask, a smirk; white cheeks in a few long points; ears as long as the head is high, black at
# their ends and lined dark; stockings of black with a torn edge; a brush of a tail as big as the rest of it, red over
# maroon, then black, then white, each running into the next in long points.
#
# fox() draws both foxes from one body: vulpoi.py takes it through sibling("vulpita") with the elder's own paw, bib, eye,
# claws and the ember in its tail, and makes it as large as its skeleton at the end.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, eye_look, polygon, outward, sibling, args

ly = sibling("lynkit")
lu, f_, mu, ie, sp = ly.lu, ly.f_, ly.mu, ly.ie, sibling("speleurs")
Fur, Frame, loft, lick, mix, tint, lock = ly.Fur, ly.Frame, ly.loft, ly.lick, ly.mix, ly.tint, ly.lock

CUB = dict(red="#8C2529", maroon="#631B20", deep="#3F1219", black="#26222A", black2="#3A343D", white="#F1EFF1", white2="#C9BABD", lining="#6A373A", hair="#372C32", mask="#3C1318", nose="#2A1A1E", claw=None, sole="#26222A")
AMBER, AMBER2, PUPIL, INK = "#F0A63C", "#B0601C", "#1A0E08", "#170F12"

# Skeleton: body (0, 0, 0.2), head (0, -0.02, 0.32), ears (+-0.045, -0.02, 0.45), forelegs (+-0.05, -0.05, 0.22), hind legs
# (+-0.08, 0.06, 0.1), tail (0, 0.07, 0.12).
VOXEL, SMOOTH, YAW = 0.0047, 3, -15
U, MID, FLOOR = 0.000717, 465, 936                                                  # a pixel's size, the pixel over the middle, the one on the ground


def at(px, py, x=0.0):
    """The place on the fox, facing front, that the picture shows at px, py and that lies x out from its middle."""
    y = ((px - MID) * U - 0.689 * x) / 0.725
    return np.array([x, y, ((FLOOR - py) * U - 0.1 * y + 0.12 * x) / 0.986])


def add_body(k, T, c, elder):
    R = c["maroon"]
    T.add("trunk", loft([(p, w, a, b) for p, w, a, b in (((0, -0.03, 0.325), 0.039, 0.038, 0.04), ((0, -0.038, 0.292), 0.041, 0.04, 0.042), ((0, -0.044, 0.25), 0.054, 0.05, 0.052), ((0, -0.03, 0.2), 0.061, 0.062, 0.062),
                                                          ((0, 0.004, 0.148), 0.063, 0.066, 0.07), ((0, 0.036, 0.098), 0.07, 0.068, 0.076), ((0, 0.05, 0.06), 0.07, 0.066, 0.072), ((0, 0.054, 0.036), 0.055, 0.05, 0.056))], (0, 1, 0), seg=26), R, "body")
    T.add("neck", tube([(0, -0.032, 0.31), (0, -0.036, 0.36)], [0.04, 0.05]), c["red"], "head")
    # the foreleg it stands on
    T.limb("foreR", 1, [((0.034, -0.045, 0.245), 0.03, 0.036, 0.04), ((0.042, -0.05, 0.2), 0.031, 0.034, 0.037), ((0.044, -0.056, 0.152), 0.0255, 0.027, 0.029), ((0.044, -0.068, 0.1), 0.0215, 0.022, 0.024),
                        ((0.044, -0.078, 0.055), 0.021, 0.0215, 0.022), ((0.044, -0.084, 0.03), 0.0225, 0.022, 0.021)], R, "legR")
    T.paw("fR", (0.045, -0.098, 0), 0.064, 0.078, 0.042, c["black"], c["black2"], "legR", yaw=2, claws=c["claw"])
    # the other held up: the cub's bent back before its breast, the elder's reaching out with the paw let fall
    if elder:
        A = [(-0.034, -0.046, 0.236), (-0.052, -0.07, 0.196), at(338, 700, -0.054), at(283, 722, -0.052), at(262, 760, -0.052), at(262, 798, -0.052)]
        k.add("foreL", tube(T.pts(A), [0.031, 0.031, 0.0265, 0.022, 0.021, 0.024], seg=18), R, "legL")
        fist(k, T, "fL", at(266, 806, -0.052), (0.05, -0.12, -1), (0, -1, 0.1), 0.025, c, "legL")
    else:
        A = ARM[False][:-1]
        k.add("foreL", tube(T.pts(A), [0.031, 0.031, 0.0285, 0.026, 0.0235, 0.024], seg=18), R, "legL")
        fist(k, T, "fL", at(343, 584, -0.004), (1, -0.3, 0.05), (0.1, -0.3, -1), 0.03, c, "legL")
    # the haunches: great ovals, the shank folded under, long feet flat, the far one ahead
    for s, side, dy, dx in ((1, "R", 0.0, 0.0), (-1, "L", -0.072, 0.012)):
        X = lambda x: x + dx
        T.add(f"haunch{side}", ell((X(0.062) * s, 0.052 + dy * 0.45, 0.095), (0.041, 0.064, 0.064), rot=(18, 0, 5 * s)), R, f"hind{side}")
        T.limb(f"hind{side}", s, [((X(0.066), 0.012 + dy * 0.7, 0.085), 0.03, 0.03, 0.045), ((X(0.07), 0.03 + dy * 0.8, 0.055), 0.028, 0.03, 0.05), ((X(0.072), 0.052 + dy, 0.034), 0.024, 0.03, 0.034)], R, f"hind{side}")
        T.limb(f"heel{side}", s, [((X(0.072), 0.078 + dy, 0.03), 0.021, 0.024, 0.02), ((X(0.072), 0.074 + dy, 0.02), 0.021, 0.024, 0.018)], c["black"], f"hind{side}")
        T.add(f"instep{side}", loft([((X(0.072) * s, 0.082 + dy, 0.02), 0.019, 0.02, 0.018), ((X(0.074) * s, 0.04 + dy, 0.021), 0.022, 0.021, 0.02), ((X(0.076) * s, 0.0 + dy, 0.02), 0.026, 0.02, 0.019)], (0, 0, 1)), c["black"], f"hind{side}")
        T.paw(f"h{side}", (X(0.077) * s, -0.006 + dy, 0), 0.062, 0.076, 0.04, c["black"], c["black2"], f"hind{side}", yaw=(6 if s > 0 else -10), claws=c["claw"])
    # points on the outline: the breast's side, the elbow, the haunches, the rump
    for i, (p, d, L, w, b) in enumerate((((0.05, -0.012, 0.15), (0.1, 0.5, -1), 0.034, 0.022, "legR"), ((0.066, 0.1, 0.09), (0, 0.6, -1), 0.036, 0.03, "hindR"))):
        T.tuft(f"point{i}", p, d, L, w, R, b, n=(0, 1, 0.3), f=0.6)
    if not elder:
        T.tuft("elbowL", at(300, 700, -0.074), (-0.2, 0.1, -1), 0.034, 0.02, R, "legL", n=(-1, 0, 0), f=0.7)


def fist(k, T, tag, c, f, p, r, pal, bone):
    """A fox's paw off the ground about c: f the way it runs on from the wrist, p the way its four toes bend."""
    c, f = np.array(c, float), unit(*f); p = np.array(p, float); p = unit(*(p - f * (p @ f))); w = np.cross(f, p)
    k.add(f"palm{tag}", T.put(ell(c, (r * 0.95,) * 3)), pal["black"], bone)
    for i, x in enumerate((-0.62, -0.21, 0.21, 0.62)):
        q = 1 - 0.12 * abs(x)
        P = [c + w * r * x + f * r * 0.35, c + w * r * x * 1.02 + f * r * 0.95 * q + p * r * 0.1, c + w * r * x + f * r * 1.15 * q + p * r * 0.62]
        k.add(f"toe{tag}{i}", tube(T.pts(P), [r * 0.36, r * 0.37, r * 0.33], seg=12, per=5), pal["black"], bone)
        if pal["claw"]:
            e = P[-1] + p * r * 0.25; k.add(f"claw{tag}{i}", T.put(lick([e - p * r * 0.2, e + p * r * 0.22, e + p * r * 0.62 - f * r * 0.12], [r * 0.16, r * 0.15, 0.0008], w, 0.85)), pal["claw"], bone, fuse=False, surface="shell")
    for i, x in enumerate((-0.42, 0.0, 0.42)):
        P = [c + w * r * x + f * r * 0.9 - p * r * 0.24, c + w * r * x + f * r * 1.36 + p * r * 0.1, c + w * r * x + f * r * 1.36 + p * r * 0.6]
        k.add(f"line{tag}{i}", tube(T.pts(P), [r * 0.04, r * 0.07, r * 0.05], seg=6, per=4), pal["black2"], bone, fuse=False)


# ==== the tail ===================================================================================================================
TAIL = [(600, 838, 46), (636, 770, 74), (656, 690, 100), (706, 608, 124), (786, 572, 126), (856, 632, 134), (872, 726, 130), (828, 808, 108), (762, 852, 64), (680, 884, 5)]
SIDE = unit(0.66, 0.75, 0)                                                                   # the way it is spread, broad to both cameras


def spread(px, py):
    """The place in the brush's own plane, which stands along SIDE, that the picture shows at px, py."""
    o = np.array([0.018, 0.092, 0]); t = ((px - MID) * U - o[0] * 0.853 - o[1] * 0.522) / (SIDE[0] * 0.853 + SIDE[1] * 0.522); q = o + SIDE * t
    return np.array([q[0], q[1], ((FLOOR - py) * U + 0.0877 * q[0] - 0.1433 * q[1]) / 0.986 + 0.02 * smoothstep(700, 860, py)])


def seen(P):
    """Which px, py of the picture show each place, laid flat onto the brush's plane: spread() turned round."""
    o = np.array([0.018, 0.092, 0]); t = (P - o) @ SIDE; Q = o + SIDE * t[:, None]; px = (Q[:, 0] * 0.853 + Q[:, 1] * 0.522) / U + MID; py = np.full(len(P), 800.0)
    for _ in range(4):
        py = FLOOR - (0.986 * (P[:, 2] - 0.02 * smoothstep(700, 860, py)) - 0.0877 * Q[:, 0] + 0.1433 * Q[:, 1]) / U
    return px, py


def brush(k, c, name="tail", ember=None, end=()):
    """
    The brush in one crisp piece. Round it a runs from its outer side (0) to its inner (pi); along it t. Red outside, maroon
    within, then black, then white, each edge a row of long points; its own points stand off the outline as loose locks.
    """
    row = TAIL[:6] + list(end) if end else TAIL; P, R = [spread(x, y) for x, y, _ in row], [r * U for _, _, r in row]; ax = unit(*np.cross(SIDE, (0, 0, 1.0))); V, t, _ = mu.tress(P, R, ax, 0.74, seg=150, per=11)
    X = np.asarray(V[0]); S = spline(P, n=141); TT = np.gradient(S, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True); OUT = np.cross(TT, ax); OUT *= np.where((OUT @ (0, 0, 1.0))[60] < 0, -1, 1)
    j = np.argmin(np.linalg.norm(X[:, None] - S[None], axis=2), axis=1); d = X - S[j]; a = np.arctan2(d @ ax, (d * OUT[j]).sum(1)); b = np.abs(a) / math.pi     # b: 0 outside, 1 within
    # a row of points: long and uneven, steeper on one flank
    def points(n, ph, deep):
        q = a / (2 * math.pi) * n + ph; f = q - np.floor(q); h = np.where(f < 0.62, f / 0.62, (1 - f) / 0.38); return deep * h * (0.75 + 0.25 * np.sin(np.floor(q) * 2.4 + ph))
    C = np.tile(srgb(c["red"]), (len(X), 1))
    C = mix(C, c["maroon"], smoothstep(0.02, -0.02, 0.5 + 0.1 * np.sin(t * 17) - b)); C = mix(C, c["deep"], smoothstep(0.02, -0.02, 0.76 + 0.05 * np.sin(t * 23) - b) * (t < 0.66)); C = mix(C, c["deep"], smoothstep(0.14, 0.08, t))
    soft = 0.012
    if ember is None:
        C = mix(C, c["black2"], smoothstep(-soft, soft, t - 0.6 + points(7, 0.3, 0.14))); C = mix(C, c["white"], smoothstep(-soft, soft, t - 0.755 + points(8, 0.1, 0.15)))
        C = mix(C, c["white2"], smoothstep(0.02, -0.02, 0.72 + 0.06 * np.sin(t * 40) - b) * (t > 0.8))
    else:
        C = ember(C, t, b, points, soft, mix)
    tint(k, name, V, C, "tail")
    tones = lambda q, w: (c["red"] if w > -0.2 else c["deep"]) if q < 0.6 else c["black2"] if q < 0.74 else c["white"]
    for i, (q, w, L, r) in enumerate(((0.2, 1, 0.12, 0.045), (0.36, 1, 0.13, 0.05), (0.5, 1, 0.13, 0.05), (0.63, 1, 0.12, 0.045))):
        m = int(q * 140); rr = np.interp(q * (len(R) - 1), range(len(R)), R); n = OUT[m] * w
        if ember is not None and q > 0.74:
            continue
        e = S[min(m + int(L / 0.0062), 140)] + OUT[min(m + int(L / 0.0062), 140)] * w * (np.interp(min(q + L / 0.87, 1) * (len(R) - 1), range(len(R)), R) + 0.012)       # its end stands just off the outline further on
        s0 = S[m] + n * rr * 0.62; mid = (s0 + e) / 2 + n * L * 0.1                                   # only its last half comes out of the skin
        k.add(f"{name}point{i}", lick([s0 - n * r * 0.6, s0, mid, e - (e - mid) * 0.32 + n * 0.003, e], [r * 0.7, r * 1.15, r * 1.05, r * 0.52, 0.001], n, 0.4), tones(q, w), "tail", fuse=False)
    return V


# ==== the head ===================================================================================================================
def head_frame(k, T, elder):
    return Frame(k, T(0, -0.05, 0.398), 0.103, yaw=9, pitch=-2, roll=-5 if elder else 0)


def add_head(k, F, c):
    F.add("skull", ell((0, 0.02, 0.1), (1.02, 0.92, 0.8)), c["red"])
    F.add("cheek", ell((0.5, -0.06, -0.32), (0.47, 0.52, 0.38)), c["white"], both=True)
    F.add("muzzle", loft([((0, -0.4, -0.22), 0.66, 0.44, 0.44), ((0, -0.8, -0.4), 0.42, 0.3, 0.31), ((0, -1.1, -0.52), 0.27, 0.2, 0.2), ((0, -1.28, -0.56), 0.19, 0.15, 0.15)], (0, 0, 1), sq=2.1), c["red"])
    F.add("chin", ell((0, -0.78, -0.72), (0.27, 0.32, 0.15)), c["white"])
    F.add("nose", outward(ell((0, -1.4, -0.48), (0.15, 0.115, 0.115), sub=3, deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), c["nose"], fuse=False, surface="skin")
    F.add("noselit", outward(ell((0.03, -1.49, -0.41), (0.05, 0.03, 0.025), sub=2)), "#8A6A6A", fuse=False, surface="skin")
    for s, side in ((1, "R"), (-1, "L")):
        # an ear in one crisp piece: red behind, its end and edges black, lined dark, its end torn into three points
        m = np.array([s, 1, 1.0]); E = [np.array(p) * m for p in ((0.5, 0.14, 0.42), (0.86, 0.16, 1.02), (1.24, 0.2, 1.68), (1.56, 0.24, 2.42))]
        on = ie.ear(k, f"ear{side}", [F.at(p) for p in E], 1.32 * F.g, F.way((0.2 * s, -1, 0.05)), f"ear{side}", (c["red"], c["lining"], c["mask"], c["black"]), tip=0.66, down=0.3, line=0.74, cup=0.34, thick=0.12, prof=EARW, ragged=0.09, lined=(0.04, 0.8), nu=60, nv=33)
        up = lambda u: unit(*(on(min(u + 0.05, 1), 0) - on(u - 0.05, 0))); fw = F.way((0.2 * s, -1, 0.05)); sd = F.way((s, 0, 0))
        for i, (u, v, d, L) in enumerate(((0.7, 0.36, 0.36, 0.5), (0.76, -0.36, -0.16, 0.4))):
            q = on(u, v); q2 = on(u, -v); q = q if ((q - q2) @ sd) * v > 0 else q2
            k.add(f"eartip{side}{i}", lock(q, up(u) + sd * d, L * F.g, 0.125 * F.g, fw, flick=0.0, f=0.36, sink=0.6, shape=(0.9, 1.0, 0.8, 0.42)), c["black"], f"ear{side}", fuse=False)
        for i, (u, v, d, L) in enumerate(((0.16, 0.5, 0.75, 0.62), (0.28, 0.5, 0.5, 0.66), (0.4, 0.48, 0.25, 0.6))):                         # dark hair from the inner edge
            q = on(u, -v, 0.03 * F.g); q2 = on(u, v, 0.03 * F.g); q = q if abs((q - F.at((0, 0, 0))) @ sd) < abs((q2 - F.at((0, 0, 0))) @ sd) else q2
            k.add(f"earhair{side}{i}", lock(q, up(u) + sd * d * 0.6, L * F.g, 0.15 * F.g, fw, flick=0.02, f=0.45, sink=0.3), (c["hair"], c["black2"])[i % 2], f"ear{side}", fuse=False)
    for i, (p, d, L, w) in enumerate((((0.82, 0.16, 0.34), (1, 0.25, 0.16), 0.5, 0.17), ((0.86, 0.14, 0.14), (1, 0.3, -0.25), 0.48, 0.17))):
        F.add(f"earroot{i}", lock(p, d, L, w, (0.2, -1, 0.3), flick=0.1, f=0.5), c["maroon"], both=True, fuse=False)
    # the crown's points, blown back
    for i, (x, z, d, L) in enumerate(((-0.06, 0.84, (-0.12, 0.2, 1), 0.5), (0.12, 0.82, (0.35, 0.3, 0.9), 0.42), (-0.22, 0.8, (-0.6, 0.2, 0.75), 0.36))):
        F.add(f"crown{i}", lock((x, -0.02, z), d, L, 0.14, (0, -1, 0.2), flick=0.1, f=0.55), c["red"], fuse=False)
    # the cheeks: few long points, white, a shade behind them
    for i, (p, d, L, w, t) in enumerate((((0.62, 0.0, -0.04), (1, 0.25, 0.22), 0.96, 0.27, "white"), ((0.74, -0.03, -0.24), (1, 0.22, -0.2), 0.72, 0.25, "white"), ((0.62, -0.06, -0.42), (1, 0.2, -0.42), 1.12, 0.31, "white"), ((0.56, -0.14, -0.66), (0.72, 0.18, -0.95), 0.66, 0.25, "white"),
                                         ((0.7, 0.16, -0.12), (1, 0.4, 0.04), 0.94, 0.25, "white2"), ((0.62, 0.1, -0.55), (0.9, 0.35, -0.75), 0.98, 0.27, "white2"))):
        m = np.array(d) / np.linalg.norm(d); p = np.array(p); up = np.array([0, 0, 1.0]) * (0.12 if i < 2 or i == 4 else 0.07) * L              # broad at the root, each bending up to its point
        F.add(f"cheeklock{i}", lick([p - m * L * 0.3, p + m * L * 0.12 - up * 0.3, p + m * L * 0.42 - up * 0.5, p + m * L * 0.74 - up * 0.1, p + m * L + up], [w * 0.8, w, w * 0.84, w * 0.45, 0.008], (0.35, -1, 0.15), 0.42), c[t], both=True, fuse=False)


EARW = ((0, 0.6), (0.1, 0.8), (0.26, 1.0), (0.42, 0.96), (0.58, 0.76), (0.72, 0.53), (0.84, 0.32), (0.94, 0.13), (1.0, 0.02))


def skin(F, T, c, elder):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0])
        hd = inside(np.linalg.norm(q * (0.9, 0.72, 0.95), axis=1) - 1.12, 0.05); body = 1 - hd
        # red over the back and shoulders, maroon below, deep under the breast and between the legs
        C = mix(C, c["red"], smoothstep(-0.01, 0.01, z - 0.215 + 0.9 * (0.02 - y) * (y < 0.02) - 0.012 * tri(x * 30)) * smoothstep(-0.05, -0.03, y) * body * 0.0 + 0.0)
        C = mix(C, c["red"], 0.8 * smoothstep(0.0, 0.03, y - 0.02 + 0.3 * (0.2 - z)) * smoothstep(0.03, 0.06, z) * body)
        # the bib
        w = np.interp(z, [0.14, 0.17, 0.2, 0.25, 0.3, 0.34], [-0.01, 0.012, 0.024, 0.036, 0.034, 0.045]) * (1.12 if elder else 1.0) + 0.006 * tri(z * 30)
        C = mix(C, c["white"] if elder else mix(srgb(c["white"])[None], c["white2"], np.array([0.35]))[0], smoothstep(0.003, -0.003, x - w) * smoothstep(-0.035, -0.045, y + 0.25 * (0.2 - z).clip(0)) * smoothstep(-0.106, -0.1, y) * (z > 0.13) * body)
        # stockings with torn edges
        ang = np.arctan2(p[:, 0], y); j = 0.016 * tri(ang * 2.3 + 0.3)
        C = mix(C, c["black"], smoothstep(0.003, -0.003, z - 0.142 - j) * (y < -0.045 + 0.1 * z) * (p[:, 0] > 0.012) * (p[:, 0] < 0.09) * smoothstep(0.02, 0.026, z + 0.0) * (y < -0.02))
        fr = (p[:, 0] < -0.034) | (y < -0.099)                                            # the lifted one
        d = np.stack([np.linalg.norm(p - e, axis=1) for e in spline(ARM[elder], n=25)], 1); m = d.argmin(1) / 24; near = (d.min(1) < 0.044) | (y < -0.099) * (z > 0.2)
        C = mix(C, c["black"], near * fr * smoothstep(-0.02, 0.02, m - (0.42 if elder else 0.52) - 0.09 * tri(np.arctan2(p[:, 0] + 0.06, y + 0.09) * 2.4)) * (z > 0.06) * body)
        h = 0.066 + 0.02 * tri(y * 26 + 0.2)
        C = mix(C, c["black"], smoothstep(0.003, -0.003, z - h) * (x > 0.036) * (y > -0.09) * body * (p[:, 0] < 0.2) * ((p[:, 0] < 0) | (y > -0.045)))
        # the head: a dark mask through the eyes that runs out to a point, white lips and cheeks under it, two spots over the eyes
        u = a; band = np.interp(u, [0, 0.2, 0.5, 0.85, 1.1], [-0.3, -0.12, 0.02, 0.0, 0.1]); half = np.interp(u, [0, 0.12, 0.3, 0.6, 0.9, 1.06, 1.12], [0.0, 0.1, 0.23, 0.26, 0.16, 0.05, 0.0])
        C = mix(C, c["mask"], smoothstep(0.03, -0.03, np.abs(q[:, 2] - band) - half) * (q[:, 1] < 0.1) * hd)
        top = np.interp(u, [0, 0.1, 0.22, 0.42, 0.6, 0.8, 1.0], [-0.62, -0.5, -0.42, -0.3, -0.26, -0.2, -0.08])
        C = mix(C, c["white"], smoothstep(0.025, -0.025, q[:, 2] - top) * smoothstep(0.24, 0.16, q[:, 1]) * hd)
        spot = np.hypot(((u - 0.3) + 0.5 * (q[:, 2] - 0.48)) / 0.11, (q[:, 2] - 0.48) / 0.17)
        return mix(C, c["deep"], smoothstep(1.12, 0.92, spot) * (q[:, 1] < -0.2) * hd)
    return colour


ARM = {False: [(-0.034, -0.046, 0.236), (-0.058, -0.06, 0.196), at(326, 704, -0.07), at(300, 676, -0.068), at(300, 626, -0.052), at(314, 594, -0.028), at(350, 582, -0.002)],
       True: [(-0.034, -0.046, 0.236), (-0.052, -0.07, 0.196), at(338, 700, -0.054), at(283, 722, -0.052), at(262, 760, -0.052), at(262, 830, -0.052)]}


def add_bib(k, T, c, elder, fur):
    front = lambda z, y, w: T.pts([(-w, y + 0.026, z + 0.008), (-w * 0.6, y + 0.007, z), (0, y, z - 0.004), (w * 0.6, y + 0.007, z), (w, y + 0.026, z + 0.008)])
    fan = [T.way(-0.4, 0.1, -1), T.way(0, 0.05, -1), T.way(0.4, 0.1, -1)]; kw = dict(flick=0.14, thick=0.003, wild=0.3, ridge=0.24, sway=0.16, lift=0.004)
    g = 1.25 if elder else 1.0
    fur.tier("bibb", front(0.226, -0.094, 0.03 * g), fan, 3, 0.062 * g, 0.018, c["white2"], "body", **kw)
    fur.tier("bib", front(0.272, -0.086, 0.036 * g), fan, 4, 0.062 * g, 0.018, c["white"], "body", **kw)


EYE = [(p[0], p[1]) for p in spline([(-1.12, -0.62, 0), (-0.5, 0.02, 0), (0.2, 0.42, 0), (1.12, 0.62, 0), (0.92, 0.0, 0), (0.45, -0.58, 0), (-0.1, -0.8, 0), (-0.7, -0.82, 0)], per=4, closed=True)]


def sly(lid=0.3, slope=0.34, shut=None):
    """A narrow eye, u outward: amber, bright below, a slit of a pupil, the lid's dark line running up and out."""
    def look(u, v):
        e = lid + slope * u
        c = mix(np.tile(srgb(AMBER), (len(u), 1)), AMBER2, smoothstep(-0.25, 0.3, v - slope * u))
        c[np.hypot((u + 0.02) / 0.19, (v + 0.2) / 0.62) < 1] = srgb(PUPIL)
        c[np.hypot((u + 0.26) / 0.13, (v + 0.14) / 0.15) < 1] = (0.97, 0.95, 0.88)
        c[v > e] = srgb(INK)
        if shut:
            c[v > e + 0.24] = srgb(shut)
        return c
    return look


def fox(src, out, c, elder=False, size=1.0, ember=None):
    k = Kit(src, coat="fur"); T = ly.Side(k, YAW)
    add_body(k, T, c, elder)
    F = head_frame(k, T, elder)
    add_head(k, F, c)
    every = k.parts; k.parts = [p for p in every if not p["name"].endswith("L") and "fL" not in p["name"]]; bare = Fur(k, VOXEL, SMOOTH, 7); k.parts = every
    fur = Fur(k, VOXEL, SMOOTH, 7)
    add_bib(k, T, c, elder, bare)
    V = brush(k, c, ember=ember[0] if ember else None, end=ember[2] if ember else ())
    if ember:
        ember[1](k, V)
    # the smirk: level under the nose, then up into the near cheek
    sp.crease_line(fur, "smirk", [F.at((x, -1.2, z)) for x, z in ((-0.26, -0.7), (-0.12, -0.76), (0.0, -0.72), (0.14, -0.77), (0.32, -0.71), (0.5, -0.58), (0.56, -0.5))], [0.001, 0.0026, 0.0029, 0.0032, 0.0032, 0.003, 0.0014], INK, way=F.way((0.25, -1, -0.1)))
    # the lifted paw keeps to the breast when the body leans
    build(k, skin(F, T, c, elder), VOXEL * (1.07 if elder else 1))
    lid = c["mask"]; pale = "#8E5A58"
    P, N, H = (0.5, -0.72, -0.03), (0.42, -0.9, 0.06), (0.36, 0.25)
    eyes(k, F, P, N, H, lid, pale, elder)
    if size != 1.0:
        sp.at_size(k, size)
    k.export(out)


def build(k, colour, grain=VOXEL):
    def held(P, W, bi):
        m = smoothstep(-0.02, -0.06, P[:, 0]) * smoothstep(0.16, 0.2, P[:, 2] + 0.0) * 0.45; w = W[:, bi["legL"]] * m; W[:, bi["legL"]] -= w; W[:, bi["body"]] += w
        return W
    k.weigh = held
    ly.build(k, colour, voxel=grain, smooth=SMOOTH, band=0.0035, wband=0.026)


def eyes(k, F, place, normal, half, lid, pale, wink):
    """The five states: slits in the mask, their shut lines pale enough to read on it. wink: the near one half closed."""
    S = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); n, u = F.way(np.array(normal) * m), F.way(np.array((-0.1, 0, 1)) * m); S.append((s, ly.steady(k, F.at(np.array(place) * m), n, u, 0.0024), n, u))
    def lay(state):
        shown = state in ("Open", "Fierce")
        for s, p, n, u in S:
            low = wink and s > 0; look = sly(-0.3, 0.3, lid) if low else sly(); f = eye_look(state, look, srgb(lid), srgb(INK if shown else pale), line=0.17)
            o = polygon([(s * a, b) for a, b in EYE][::s]); H = (half[0] * F.g, half[1] * F.g)
            if shown:
                k.decal(p, n, (H[0] * 1.16, H[1] * 1.22), INK, up=u, eps=0.0024, rings=8, segs=56, outline=o)
            k.decal(p, n, H if shown else (H[0] * 1.08, H[1] * 1.15), lambda a, b, s=s, f=f: f(a * s, b), up=u, eps=0.0042, rings=20, segs=56, outline=o if shown else None)
    k.eye_states(lay)


def vulpita(src, out):
    fox(src, out, CUB)


if __name__ == "__main__":
    vulpita(*args())
