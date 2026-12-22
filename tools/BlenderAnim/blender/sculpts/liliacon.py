# Liliacon (Carpathia No. 10140), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/liliacon.py -- <the export's Liliacon.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10140-Liliacon.jpg) and its brief: Liliacel grown, a great dark bat
# crouched on the ground on its folded wings. Two enormous ears that stand like horns of a loudspeaker, lit within and
# ridged in rings, the Sound type's part and seen first; a round head with a tall leaf of a nose, small black eyes under
# a frown, the mouth open on its teeth; a shaggy ruff over a deep chest; long bony arms, bent high at the elbow and
# planted wide on clawed hands, and from each wrist the wing's long fingers thrown up behind to hooked tips, with a skin
# arched between them, brown without and violet within, that closes on the flank; short hind legs, a bushy tail's end.
#
# It stands on its hands, so the arms hold with the body and only the wing's skin and fingers take a share of their bones'
# beat, the more the further out (beat). Its Tale Form is built from it (liliacontale.py): the colours of the lining and the
# skins are the names below, and liliacon(..., tone={a name's colour: another}) changes them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, slab, sibling, args

L_ = sibling("liliacel")
hz, lu, m = L_.hz, L_.lu, L_.m
Frame, Fur, loft, mix, build, tint, Turn, dish = L_.Frame, L_.Fur, L_.loft, L_.mix, L_.build, L_.tint, L_.Turn, L_.dish

FUR, FURLIGHT, FURDARK = "#57443C", "#6B564B", "#3C302C"
MEMBRANE, MEMBRANELIT, RIB = "#4C403F", "#65544F", "#6B564C"
VIOLET, VIOLETDARK, VIOLETLIGHT, EARCORE, EARGLOW = "#6A3D80", "#5A3796", "#9C88EC", "#B067DC", "#7656CC"
NOSE, NOSELIT, MOUTH, TOOTH, LINE = "#725B5B", "#8A7070", "#93566A", "#F4EEE4", "#241A1A"
CLAW, EYEINK, GLINT = "#4C4649", "#120D0F", "#FFFFFF"

YAW, VOXEL = -9, 0.008
T = Turn(YAW)
HEAD, SIZE = (-0.004, -0.225, 0.452), 0.094


def rows(R, s, dy=0.0):
    """A limb's rows on side s, its lower end moved dy along the body."""
    n = len(R); return [(T(r[0][0] * s, r[0][1] + dy * smoothstep(0, 1, i / (n - 1)), r[0][2]), *r[1:4]) for i, r in enumerate(R)]


def liliacon(src, out, tone=None, coarse=1.0):
    k = Kit(src, coat="fur"); X, back, up = tuple(T.way(1, 0, 0)), T.way(0, 1, 0), (0, 0, 1); col = lambda h: srgb((tone or {}).get(h, h))
    # the trunk: deep at the chest, sloping down to the rump
    k.add("trunk", loft([(T(0, y, z), w, lo, hi) for y, z, w, lo, hi in ((-0.17, 0.35, 0.08, 0.09, 0.085), (-0.11, 0.345, 0.112, 0.125, 0.105), (-0.02, 0.315, 0.12, 0.13, 0.112), (0.08, 0.265, 0.112, 0.118, 0.108), (0.16, 0.225, 0.086, 0.085, 0.09), (0.215, 0.205, 0.05, 0.05, 0.056))], up, side=X, seg=28), FUR, "body")
    k.add("breast", T.put(ell((0, -0.165, 0.33), (0.098, 0.08, 0.1))), FUR, "body")
    k.add("neck", T.put(ell((0, -0.15, 0.4), (0.1, 0.1, 0.09))), FUR, "body"); k.add("nape", T.put(ell((0, -0.19, 0.42), (0.086, 0.08, 0.08))), FUR, "head")
    TAIL = [T(0.01, 0.2, 0.205), T(0.05, 0.26, 0.17), T(0.1, 0.305, 0.158), T(0.142, 0.33, 0.172), T(0.172, 0.35, 0.202)]
    k.add("tail", tube(TAIL, [0.03, 0.025, 0.03, 0.024, 0.006], seg=16), FUR, "tail")
    for s, b in ((1, "R"), (-1, "L")):
        # the arm: thick and furry above, bone and skin below, the elbow high behind
        ST = (-0.0, -0.012)[s < 0]
        k.add(f"shoulder{b}", T.put(ell((0.095 * s, -0.045, 0.385), (0.05, 0.075, 0.068), rot=(-20, 0, 10 * s))), FUR, "body")
        k.add(f"upper{b}", loft(rows([((0.1, -0.05, 0.39), 0.044, 0.05, 0.052), ((0.158, 0.02, 0.365), 0.037, 0.04, 0.042), ((0.205, 0.068, 0.325), 0.03, 0.031, 0.034)], s), back, side=X, seg=18), FUR, "body")
        wx = (0.0, 0.016)[s < 0]
        k.add(f"fore{b}", loft(rows([((0.2, 0.072, 0.335), 0.031, 0.034, 0.034), ((0.21, 0.02, 0.25), 0.027, 0.028, 0.03), ((0.216 + wx * 0.6, -0.055, 0.155), 0.021, 0.022, 0.022), ((0.22 + wx, -0.12, 0.075), 0.02, 0.021, 0.02), ((0.224 + wx, -0.152, 0.03), 0.025, 0.026, 0.022)], s, ST), back, side=X, seg=18), FUR, "body")
        W = np.array((0.224 + wx, -0.15 + ST, 0.034))
        c = T(W[0] * s, W[1], 0); f = T.way(0.62 * s, -1, 0)
        hz.hand(k, f"hand{b}", c + f * 0.02, f, 0.032, 0.066, 0.0155, 0.05, FURDARK, CLAW, "body", splay=[a * s for a in (-34, -4, 28)], clawl=0.62)
        # the hind leg, crouched
        dy = (0.045, -0.035)[s < 0]; ox = (0.012, 0.0)[s < 0]
        k.add(f"thigh{b}", T.put(ell(((0.084 + ox) * s, 0.09 + dy, 0.185), (0.052, 0.082, 0.086), rot=(28, 0, 6 * s))), FUR, f"leg{b}")
        k.add(f"shank{b}", loft([(T((x + ox) * s, y + dy, z), *r) for (x, y, z), *r in (((0.1, 0.055, 0.16), 0.038, 0.044, 0.046), ((0.112, 0.045, 0.105), 0.028, 0.03, 0.033), ((0.114, 0.075, 0.062), 0.02, 0.021, 0.022), ((0.114, 0.066, 0.028), 0.022, 0.024, 0.02))], back, side=X, seg=16), FUR, f"leg{b}")
        c = T((0.114 + ox) * s, 0.05 + dy, 0); hz.hand(k, f"foot{b}", c, T.way(0.3 * s, -1, 0), 0.029, 0.05, 0.0135, 0.04, FURDARK, CLAW, f"leg{b}", splay=[a * s for a in (-42, -14, 14, 42)], clawl=0.6)

    # the head: its own measures, the skull about 1 in radius, looking along -y
    F = Frame(k, T(*HEAD), SIZE, yaw=YAW - 6)
    F.add("skull", ell((0, 0.02, 0.08), (0.98, 0.98, 0.9)), FUR); F.add("cheek", ell((0.5, -0.3, -0.3), (0.45, 0.5, 0.42)), FUR, both=True)
    F.add("snout", ell((0, -0.86, -0.14), (0.5, 0.48, 0.32)), FUR); F.add("lipup", ell((0.24, -1.1, -0.24), (0.28, 0.24, 0.17)), FURLIGHT, both=True)
    F.add("jaw", ell((0, -0.78, -0.74), (0.42, 0.5, 0.17), rot=(14, 0, 0)), FURLIGHT)
    F.add("gape", ell((0, -0.96, -0.5), (0.47, 0.6, 0.19), rot=(6, 0, 0)), MOUTH, carve=True)
    F.add("brow", ell((0.5, -0.7, 0.5), (0.3, 0.2, 0.12), rot=(0, -24, -22)), FUR, both=True)
    fur = Fur(k, VOXEL, 3, 11)

    # the nose: two round nostrils under a tall leaf
    F.add("nosepad", ell((0, -1.27, 0.0), (0.25, 0.14, 0.17)), NOSE, fuse=False)
    for s in (1, -1):
        F.add(f"nosewing{s}", ell((0.17 * s, -1.27, -0.02), (0.135, 0.15, 0.14)), NOSELIT, fuse=False); F.add(f"nostril{s}", ell((0.11 * s, -1.405, -0.03), (0.048, 0.03, 0.062), rot=(0, 30 * s, 0)), LINE, fuse=False)
    F.add("noseleaf", outward(loft([((0, -1.2, 0.02), 0.2, 0.13, 0.12), ((0, -1.17, 0.24), 0.265, 0.15, 0.12), ((0, -1.07, 0.5), 0.2, 0.11, 0.12), ((0, -0.98, 0.72), 0.085, 0.06, 0.1), ((0, -0.95, 0.88), 0.012, 0.012, 0.03)], (0, 1, 0))), NOSE, fuse=False)
    F.add("nosekeel", outward(tube([(0, -1.31, 0.08), (0, -1.32, 0.26), (0, -1.18, 0.5), (0, -1.04, 0.74)], [0.03, 0.05, 0.036, 0.006], seg=10, per=5)), NOSELIT, fuse=False)
    # the open mouth: its lining, a tongue and the teeth
    F.add("throat", ell((0, -0.62, -0.48), (0.4, 0.46, 0.17)), "#4A2430", fuse=False); F.add("tongue", ell((0, -0.88, -0.62), (0.24, 0.36, 0.07), rot=(12, 0, 0)), MOUTH, fuse=False)
    for i, (x, y, z, h, w, d) in enumerate(((0.3, -1.17, -0.37, 0.19, 0.058, -1), (0.13, -1.26, -0.37, 0.08, 0.042, -1), (0.42, -0.98, -0.37, 0.09, 0.044, -1), (0.24, -1.14, -0.64, 0.15, 0.05, 1), (0.36, -0.96, -0.61, 0.08, 0.04, 1))):
        F.add(f"tooth{i}", outward(tube([(x, y, z - d * 0.06), (x, y - 0.01, z + d * h * 0.55), (x, y + 0.01, z + d * h)], [w, w * 0.7, 0.004], seg=8, per=3)), TOOTH, fuse=False, both=True, surface="shell")

    # the ears: tall horns lit from within, ringed with ridges
    hang = lambda b: (lambda P: (lambda e: {"head": 1 - e, b: e})(np.full(len(P), 0.3)))
    light, heart, ridge = col(VIOLETLIGHT), col(EARCORE), col(VIOLETDARK)
    def look(u, v):
        r = u + 0.2 * v * v; c = mix(np.tile(light, (len(u), 1)), heart, smoothstep(0.55, 0.12, r))                                      # each ring shades off under the ridge before it
        e = np.array([0.2, 0.32, 0.455, 0.6, 0.745, 0.96]); i = np.minimum(np.searchsorted(e, r), 5); lo = np.concatenate([[0], e])[i]
        return mix(c, ridge, 0.42 * (1 - smoothstep(0.0, 0.7, (r - lo) / (e[i] - lo))) * (r > 0.2))
    HORN = (0.5, 0.86, 1.04, 1.04, 0.94, 0.78, 0.58, 0.4)
    for s, b in ((1, "earR"), (-1, "earL")):
        r = F.at((0.56 * s, 0.1, 0.52)); d = T.way(0.36 * s, -0.02, 1)
        lay = dish(k, f"ear{s}", "head", r, d, 0.262, 0.067, T.way(0.2 * s, -1, 0.04), HORN, (FUR, RIB), look, (tone or {}).get(EARGLOW, EARGLOW), share=hang(b), cup=0.62, rim=0.83, foot=0.03, top=0.975, thick=0.1, blunt=0.82, bend=0.06, nu=27, nv=19)
        for j, (top, ru, rv) in enumerate(((0.2, 0.13, 0.42), (0.32, 0.19, 0.66), (0.455, 0.23, 0.84), (0.6, 0.24, 0.9), (0.745, 0.22, 0.9))):
            a = np.radians(np.linspace(-88, 88, 27)); P = lay(top - ru + ru * np.cos(a), rv * np.sin(a), 0.0008)
            V, Q = outward(tube(P, np.sin(np.linspace(0.2, math.pi - 0.2, 27)) ** 0.5 * 0.0033, seg=7, per=1)); tint(k, f"ridge{s}{j}", (V, Q), np.tile(ridge, (len(V), 1)), "head", share=hang(b))

    # the wings
    WR = np.array((0.226, -0.14, 0.05))
    F1 = [WR, (0.226, 0.01, 0.125), (0.236, 0.15, 0.235), (0.234, 0.205, 0.39), (0.205, 0.2, 0.485)]
    F2 = [WR, (0.226, 0.03, 0.085), (0.24, 0.195, 0.175), (0.268, 0.27, 0.34), (0.244, 0.262, 0.47)]
    F3 = [WR, (0.19, 0.03, 0.08), (0.158, 0.15, 0.128), (0.12, 0.245, 0.2)]
    ARM = [WR + (0, 0.02, 0.01), (0.214, 0.02, 0.22), (0.2, 0.08, 0.322), (0.135, 0.02, 0.4), (0.062, 0.06, 0.4)]
    FL = [[WR, (0.17, 0.0, 0.12), (0.1, 0.12, 0.215)], [WR, (0.18, -0.04, 0.17), (0.105, 0.0, 0.29)], [WR + (0, 0.01, 0.02), (0.2, -0.02, 0.23), (0.115, -0.05, 0.37)]]
    for s, b in ((1, "wingR"), (-1, "wingL")):
        wx = (0.0, 0.016)[s < 0]; to = lambda Q: [T((q[0] + wx * smoothstep(0.25, 0.02, q[2])) * s, q[1] + (-0.012 if s < 0 else 0) * smoothstep(0.25, 0.05, q[2]), q[2]) for q in np.array([np.array(x, float) for x in Q])]
        beat = lambda P, b=b, s=s: (lambda e: {"body": 1 - e, b: e})(0.42 * smoothstep(-0.02, 0.24, T.back(P)[:, 1]) * smoothstep(0.1, 0.4, P[:, 2]) * smoothstep(0.09, 0.2, s * T.back(P)[:, 0]))
        shp, u, g, f = hz.web([to(r) for r in [ARM, F1, F2, F3] + FL], billow=[0.012, 0.014, 0.012, 0.0, 0.0, 0.0], hem=[0.2, 0.24, 0.2, 0.1, 0.0, 0.0], per=9, nu=22, thick=0.0055, start=0.02)
        V = shp[0]; n = len(V) // 2; d = V[:n] - V[n:]; inn = np.sign(((T(0, 0.06, 0.28) - V[:n]) * d).sum(1).mean()); violet = np.where((f * inn > 0) | (g > 3.0), 1.0, 0.0)
        w = np.abs(np.sin(np.pi * g)); o = np.tile(col(MEMBRANE), (len(V), 1)); o = mix(o, col(MEMBRANELIT), 0.7 * smoothstep(0.45, 1, w) * smoothstep(0.3, 0.75, u)); o = mix(o, col(MEMBRANE) * 0.6, 0.7 * smoothstep(0.5, 0, w) * smoothstep(0.1, 0.4, u))
        i = np.tile(col(VIOLET), (len(V), 1)); i = mix(i, col(VIOLET) * 0.55, 0.8 * smoothstep(0.5, 0, w)); i = mix(i, col(VIOLET) * 1.35, 0.5 * smoothstep(0.6, 1, w) * smoothstep(0.3, 0.8, u))
        tint(k, f"web{b}", shp, np.where(violet[:, None] > 0.5, i, o), "body", share=beat, surface="leather")
        for j, (R, r0) in enumerate(((F1, 0.0115), (F2, 0.0115), (F3, 0.009), (FL[0], 0.0075))):
            P = spline(to(R), n=33); t = np.linspace(0, 1, 33); r = r0 * np.interp(t, [0, 0.1, 0.5, 0.56, 0.62, 1], [1.25, 1.0, 0.85, 1.05, 0.85, 0.62])
            V, Q = outward(tube(P, r, seg=11, per=1)); tint(k, f"finger{b}{j}", (V, Q), np.tile(srgb(RIB), (len(V), 1)), "body", share=beat)
            if j < 2:
                e = P[-1]; d = unit(*(P[-1] - P[-3])); q = T.way(-0.6 * s, -1, 0); V, Q = outward(tube([e - d * 0.006, e + d * 0.02 + q * 0.004, e + d * 0.034 + q * 0.018, e + d * 0.036 + q * 0.036], [0.0092, 0.0082, 0.0054, 0.0006], seg=9, per=4))
                tint(k, f"hook{b}{j}", (V, Q), np.tile(srgb(CLAW), (len(V), 1)), "body", share=beat, surface="shell")

    # fur: the ruff in falls round the throat and down the breast, hackles over the shoulders and the back, tufts
    ring = lambda z, a, r, cy=-0.13: [T(r * math.sin(t), cy - r * math.cos(t), z - 0.02 * math.cos(t)) for t in np.radians(np.linspace(-a, a, 9))]
    ways = lambda a, o=0.35: [T.way(math.sin(t) * o, -math.cos(t) * o, -1) for t in np.radians(np.linspace(-a, a, 5))]
    for i, (z, a, r, n, L, c) in enumerate(((0.285, 80, 0.115, 9, 0.062, FURDARK), (0.325, 95, 0.12, 10, 0.066, FUR), (0.365, 112, 0.118, 11, 0.068, FURLIGHT), (0.4, 125, 0.112, 12, 0.066, FUR))):
        fur.tier(f"ruff{i}", ring(z, a, r), ways(a), n, L, 0.03, c, "body", lift=0.004, ridge=0.2, flick=0.22, wild=0.4, sway=0.22, thick=0.003)
    for i, (y, z, a, n, L, c) in enumerate(((0.15, 0.24, 62, 7, 0.05, FURDARK), (0.09, 0.275, 66, 8, 0.055, FUR), (0.03, 0.315, 68, 9, 0.06, FURDARK), (-0.03, 0.345, 72, 9, 0.066, FUR), (-0.085, 0.37, 74, 9, 0.072, FURDARK))):
        fur.tier(f"back{i}", [T(0.125 * math.sin(t), y - 0.02 * math.cos(t), z + 0.115 * math.cos(t)) for t in np.radians(np.linspace(-a, a, 9))], [T.way(-0.3, 1, -0.45), T.way(0, 1, 0.1), T.way(0.3, 1, -0.45)], n, [L * 0.35, L * 0.9, L * 1.1, L * 0.9, L * 0.35], [0.008, 0.03, 0.03, 0.03, 0.008], c, "body", lift=0.003, ridge=0.2, flick=0.34, wild=0.4, sway=0.25, thick=0.003)
    for i, (z, a, n, L, c) in enumerate(((-0.1, 62, 6, 0.55, FUR), (-0.5, 74, 7, 0.55, FURLIGHT))):                      # the cheeks' fringe
        for s in (1, -1):
            fur.tier(f"cheek{i}{s}", [F.at((0.98 * s, y_, zz)) for y_, zz in ((0.1, 0.35), (-0.15, 0.0 + z * 0.5), (-0.45, z - 0.25))], [F.way((0.45 * s, 0.7, -0.6))], n, L * SIZE, 0.2 * SIZE, c, "head", lift=0.002, ridge=0.18, flick=0.25, wild=0.4, sway=0.2, thick=0.002)
        k_ = i
    fur.tier("crown", [F.at((x, -0.25, 0.95)) for x in (-0.55, 0, 0.55)], [F.way((-0.2, 0.75, 0.6)), F.way((0, 0.75, 0.7)), F.way((0.2, 0.75, 0.6))], 6, 0.42 * SIZE, 0.15 * SIZE, FUR, "head", lift=0.002, flick=0.3, wild=0.5, thick=0.002)
    fur.tier("crown2", [F.at((x, 0.1, 0.98)) for x in (-0.55, 0, 0.55)], [F.way((-0.2, 0.8, 0.5)), F.way((0, 0.8, 0.6)), F.way((0.2, 0.8, 0.5))], 6, 0.45 * SIZE, 0.15 * SIZE, FURDARK, "head", lift=0.002, flick=0.3, wild=0.5, thick=0.002)
    for s in (1, -1):                                        # the tufts before the ears
        q = np.array([s, 1, 1])
        for j, (ln, d, n, L, c) in enumerate((([(0.36, -0.34, 0.74), (0.6, -0.4, 0.58), (0.86, -0.3, 0.34)], (0.12, -0.12, 1), 3, 0.62, FURLIGHT), ([(0.3, -0.46, 0.66), (0.55, -0.52, 0.52), (0.8, -0.45, 0.32)], (0.05, -0.05, 1), 3, 0.42, FUR))):
            fur.tier(f"tuft{s}{j}", [F.at(np.array(p) * q) for p in ln], F.way(np.array(d) * q), n, L * SIZE, 0.12 * SIZE, c, "head", lift=0.002, ridge=0.16, flick=-0.1, wild=0.35, thick=0.003)
        b = "RL"[s < 0]; dy, ox = ((0.045, 0.012), (-0.035, 0.0))[s < 0]
        fur.tier(f"hock{b}", [T((0.114 + ox + 0.036 * math.sin(t)) * s, 0.052 + dy - 0.036 * math.cos(t), 0.1) for t in np.radians(np.linspace(-150, 150, 9))], (0, 0, -1), 9, 0.034, 0.012, FURDARK, f"leg{b}", lift=0.002, flick=0.3, wild=0.4, thick=0.0025)
        fur.tier(f"thigh{b}f", [T((0.13 + ox) * s, 0.03 + dy, 0.2), T((0.142 + ox) * s, 0.1 + dy, 0.21), T((0.12 + ox) * s, 0.17 + dy, 0.2)], [T.way(0.1 * s, 0.4, -1)], 6, 0.045, 0.02, FURDARK, f"leg{b}", lift=0.002, flick=0.2, wild=0.4, thick=0.0025)
        for j, (p, d, L) in enumerate((((0.215, 0.09, 0.33), (0.35, 0.8, 0.1), 0.05), ((0.205, 0.095, 0.35), (0.1, 0.9, 0.5), 0.045), ((0.212, 0.08, 0.29), (0.3, 0.8, -0.5), 0.042))):          # the elbow's tuft
            fur.lay(f"elbow{b}{j}", T(p[0] * s, p[1], p[2]), T.way(d[0] * s, d[1], d[2]), L, 0.011, (FUR, FURDARK)[j % 2], "body", flick=0.0, free=0.7)
    lu.brush_fur(fur, "tailf", TAIL, [0.03, 0.025, 0.03, 0.024, 0.006], ((0.1, -170, 170, 6, 0.06, FURDARK), (0.4, -170, 170, 6, 0.07, FUR)), end=(5, 0.075, 0.015, (FUR, FURLIGHT, FUR)), spread=0.12, flick=0.1)

    # the frown and the lips' lines
    for s in (1, -1):
        for nm, L, r in (("frown", ((0.22, 0.27), (0.38, 0.36), (0.6, 0.47), (0.82, 0.56)), 0.036), ("cheekline", ((0.52, -0.3), (0.66, -0.36), (0.78, -0.3)), 0.03), ("bag", ((0.42, 0.0), (0.6, -0.08), (0.78, 0.0)), 0.022)):
            P = []
            for x, z in spline([(a, b, 0) for a, b in L], n=13)[:, :2]:
                h = fur.tree.ray_cast(hz.Vector(F.at((x * s, -2.4, z))), hz.Vector(F.way((0, 1, 0))))
                if h[0] is not None:
                    P.append(np.array(h[0]) + np.array(h[1]) * 0.004 * F.g)
            k.add(f"{nm}{s}", tube(P, np.sin(np.linspace(0.2, math.pi - 0.2, len(P))) ** 0.6 * r * F.g, seg=6, per=1), LINE if nm != "bag" else FURDARK, "head", fuse=False)

    def skin(P, C):
        q = F.back(P); t = T.back(P); hd = inside(np.linalg.norm(q, axis=1) - 1.35, 0.1); A = C.copy()
        A = mix(A, FURLIGHT, 0.55 * hd * smoothstep(-0.55, -0.9, q[:, 1]) * inside(np.abs(q[:, 0]) - 0.4, 0.3) * smoothstep(-0.1, 0.3, q[:, 2]))
        for s in (1, -1):
            A = mix(A, FURDARK, 0.85 * inside(np.linalg.norm((q - (0.62 * s, -0.76, 0.19)) / (0.3, 0.5, 0.24), axis=1) - 1, 0.35))
        body = 1 - np.maximum(hd, smoothstep(0.17, 0.2, np.abs(t[:, 0])))
        A = mix(A, FURDARK, 0.75 * body * smoothstep(0.3, 0.2, t[:, 2] + 0.3 * t[:, 1]) * smoothstep(0.1, 0.05, np.abs(t[:, 0])))
        return mix(A, RIB, smoothstep(0.17, 0.2, np.abs(t[:, 0])) * smoothstep(0.31, 0.24, t[:, 2]) * 0.4)
    build(k, skin, voxel=VOXEL * coarse, smooth=3, band=0.006, wband=0.028)
    K_, W = srgb(EYEINK), srgb(GLINT)
    def look_(u, v):
        c = np.tile(K_, (len(u), 1)); c = mix(c, "#3C2C34", smoothstep(0.62, 0.95, np.hypot(u, v - 0.1)) * (v < 0) * 0.9)
        c[np.hypot((u + 0.3) / 0.32, (v - 0.34) / 0.32) < 1] = W
        return c
    lu.eyes(k, F, (0.64, -0.74, 0.2), (0.66, -0.74, 0.12), (0.18, 0.175), sibling("iepurel").ROUND, look_, FUR, EYEINK, rim="#1E1516", rimwide=1.24, line=0.2, lift=0.0044, shut=1.1)
    k.export(out)


if __name__ == "__main__":
    liliacon(*args())
