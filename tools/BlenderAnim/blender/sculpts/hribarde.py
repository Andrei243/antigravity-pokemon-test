# Hribarde, the old forest mushroom (Carpathia No. 10030), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hribarde.py -- <the export's Hribarde.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10030-Hribarde.jpg) and its brief (CP-dex-1-plateau.md, 30): an
# ancient bolete. A chestnut cap as wide as the whole is tall, thick at its rim, cracked, tipped back so that its yellow pores
# show over the face; ferns, small mushrooms and moss grow on it. Under it an old man of a stem, pale and stout, on eight
# roots splayed like feet, with moss on its flanks: a tired brown face in the shade, heavy lids, bags under the eyes, drooping
# brows, a moustache parted over a small dark mouth and a beard of white threads that falls to a point over the belly; more
# threads hang from under the cap all round, their ends astray.
#
# The figure is turned some 14 degrees toward +X, so that its face looks out at the game's front camera. The cap, the face
# and the hair lean together (nod), so that the cap never comes down over the eyes. Its moss, fronds and lines are
# minisaur.py's. hribardetale.py is this script in night colours (pal) with a curtain of moss.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

y = sibling("minisaur")
m, mix, ramp, loft, tint, tress, met, FRONT, E = y.m, y.mix, y.ramp, y.loft, y.tint, y.tress, y.met, y.FRONT, y.E

PAL = dict(y.HIDE, cap="#84451F", capd="#5E2C12", capl="#A5612F", crack="#3E1C0C", pore="#CFC768", pored="#8F8A3E", stem="#D9CCB2", stemd="#A8947A", steml="#EAE0CA", root="#C2AE8E",
           face="#94795F", faced="#6B5443", facel="#AE937A", beard="#DDD7C8", beardd="#A9A192", hair="#B9B1A2", haird="#857C6E", brow="#C4BCAE", browd="#8B8273", ball="#EFE9D6", pupil="#33241C", ink="#2A1F1A",
           mouth="#2E1C18", smcap="#8A4A26", smcapd="#5E2E16", smstem="#D8C4A4", glow=None)
U, G, PX0, TURN = 0.00135, 925, 515, 14.0
_t = math.radians(TURN); ROT = np.array([[math.cos(_t), -math.sin(_t), 0], [math.sin(_t), math.cos(_t), 0], [0, 0, 1.0]])
STEM = ((860, 196), (815, 226), (760, 236), (700, 232), (640, 222), (570, 205), (500, 187), (430, 172), (370, 160), (330, 150))       # (py, half width)


def fig(x, d, z):
    """A place in the figure's own measures: x to its left (the viewer's right), d toward the way it looks, z up."""
    return ROT @ np.array([x, -d, z], float)


def girth(z):
    zs = [(G - py) * U for py, _ in STEM]; return float(np.interp(z, zs, [r * U for _, r in STEM]))


def on(a, z, off=0.0):
    """On the stem: a degrees round from the face (+ toward the viewer's right), z up, off clear of it."""
    a = math.radians(a); r = girth(z); return fig(math.sin(a) * (r + off), math.cos(a) * (r * 0.93 + off), z)


def nod(P):
    """How much of a point goes with the head's bone: the face, the hair and the cap alike, the beard's end hardly."""
    return 0.48 * smoothstep(0.27, 0.58, np.asarray(P)[:, 2])


def lean(P):
    q = nod(P); return {"head": q, "body": 1 - q}


# ==== the cap ====================================================================================================================
CR = 0.6
CC = fig(0.012, 0.02, 0.722)
_up = unit(-0.236, 0.232, 1.0); _x = unit(*np.cross(-(ROT @ (0, -1.0, 0)), _up)) * 1.0; _x = _x if _x @ (ROT @ (1.0, 0, 0)) > 0 else -_x
CAPM = np.stack([_x, np.cross(_up, _x), _up], 1)                                   # the cap's own ways: across, back, up
PROF = ((0.0, -0.075), (0.3, -0.085), (0.55, -0.088), (0.76, -0.074), (0.89, -0.046), (0.945, -0.034), (0.975, -0.036), (1.0, -0.012), (1.0, 0.03), (0.972, 0.082), (0.9, 0.154), (0.79, 0.218), (0.64, 0.276), (0.46, 0.32), (0.26, 0.346), (0.0, 0.355))
PORE = 5                                                                                             # rows of the profile that are pores
NOTCH = ((-128, 0.05), (-38, 0.042), (24, 0.05), (62, 0.03), (150, 0.05))                            # where the rim is split: (degrees round, half width)


def cap_at(a, i):
    """The cap's skin: a round it (nought to the viewer's right, 90 behind), i along the profile."""
    q = np.array(PROF); r = np.interp(i, np.arange(len(q)), q[:, 0]); z = np.interp(i, np.arange(len(q)), q[:, 1])
    f = 1 + 0.022 * np.sin(2 * a + 0.6) + 0.013 * np.sin(5 * a + 2) + 0.007 * np.sin(11 * a)
    split = np.zeros_like(a)
    for at, w in NOTCH:
        d = np.abs(np.angle(np.exp(1j * (a - math.radians(at))))); split = np.maximum(split, np.clip(1 - d / (w * 1.25), 0, 1) * smoothstep(0.78, 0.98, r) * (i > PORE + 0.5))
    f = f - 0.05 * split; z = z + 0.012 * np.sin(3 * a + 1) * r ** 2 + 0.008 * np.sin(4 * a + 5 * r)
    x, w = CR * r * f * np.cos(a), CR * r * f * np.sin(a)
    return (np.stack([x, w * 0.97, z], -1) @ CAPM.T) + CC, split


def add_cap(k, pal):
    ni = np.concatenate([np.linspace(0, 5, 11, endpoint=False), np.linspace(5, 9, 13, endpoint=False), np.linspace(9, len(PROF) - 1, 22)])
    na = 126; A = np.linspace(0, 2 * math.pi, na, endpoint=False); V, S, I = [], [], []
    for i in ni[1:-1]:
        p, s = cap_at(A, np.full(na, i)); V.append(p); S.append(s); I.append(np.full(na, i))
    n = len(V); V = np.vstack(V + [cap_at(np.zeros(1), np.zeros(1))[0], cap_at(np.zeros(1), np.full(1, len(PROF) - 1.0))[0]]); S = np.concatenate(S + [[0, 0]]); I = np.concatenate(I + [[0, len(PROF) - 1]])
    F = [[r * na + j, r * na + (j + 1) % na, (r + 1) * na + (j + 1) % na, (r + 1) * na + j] for r in range(n - 1) for j in range(na)]
    F += [[n * na, (j + 1) % na, j] for j in range(na)] + [[n * na + 1, (n - 1) * na + j, (n - 1) * na + (j + 1) % na] for j in range(na)]
    V, F = outward((V, F)); Q = (V - CC) @ CAPM; a = np.arctan2(Q[:, 1], Q[:, 0]); r = np.hypot(Q[:, 0], Q[:, 1]) / CR
    blot = np.sin(Q[:, 0] * 17 + 2 * np.sin(Q[:, 1] * 11)) * np.sin(Q[:, 1] * 15 + 1.7 * np.sin(Q[:, 0] * 9))
    C = np.tile(srgb(pal["cap"]), (len(V), 1))
    C = mix(C, pal["capl"], smoothstep(0.62, 0.1, np.hypot(Q[:, 0] - 0.05, Q[:, 1] + 0.06) / CR) * 0.55)
    C = mix(C, pal["capl"], smoothstep(0.3, 0.9, blot) * 0.4); C = mix(C, pal["capd"], smoothstep(0.35, 0.9, -blot) * 0.38)
    C = mix(C, pal["capd"], smoothstep(0.9, 1.0, r) * 0.6); C = mix(C, pal["crack"], smoothstep(0.35, 0.8, S))
    pore = smoothstep(PORE + 0.35, PORE - 0.05, I); pt = np.sin(a * 40 + 7 * r) * np.sin(r * 70 + 3 * np.sin(a * 9))
    D = np.tile(srgb(pal["pore"]), (len(V), 1)); D = mix(D, pal["pored"], np.maximum(smoothstep(0.62, 0.36, r), smoothstep(0.5, 1.0, pt) * 0.3))
    tint(k, "cap", (V, F), mix(C, D, pore), "head", share=lean, surface="body")
    return y.tree_of((V, F))


CRACKS = (((-0.78, -0.48), (-0.62, -0.42), (-0.6, -0.26), (-0.44, -0.24), (-0.38, -0.08), (-0.22, -0.06)), ((-0.6, -0.26), (-0.72, -0.14), (-0.7, 0.02)), ((-0.44, -0.24), (-0.36, -0.4), (-0.42, -0.54)),
          ((0.37, -0.84), (0.32, -0.68), (0.42, -0.54), (0.32, -0.4), (0.4, -0.24), (0.3, -0.12), (0.34, 0.04)), ((0.42, -0.54), (0.58, -0.5), (0.66, -0.36), (0.82, -0.36)), ((0.4, -0.24), (0.54, -0.18), (0.6, -0.02), (0.74, 0.02)), ((0.32, -0.4), (0.18, -0.42), (0.1, -0.54)),
          ((-0.12, -0.78), (-0.02, -0.66), (-0.12, -0.54), (-0.02, -0.4)), ((-0.8, 0.42), (-0.62, 0.38), (-0.56, 0.2), (-0.4, 0.22), (-0.3, 0.36), (-0.14, 0.32)), ((-0.56, 0.2), (-0.66, 0.08)), ((-0.3, 0.36), (-0.34, 0.54), (-0.22, 0.66), (-0.24, 0.8)),
          ((0.2, 0.86), (0.16, 0.74), (0.28, 0.62), (0.18, 0.46), (0.28, 0.32)), ((0.28, 0.62), (0.46, 0.6), (0.52, 0.46), (0.7, 0.44)), ((0.52, 0.46), (0.48, 0.3)))


def cap_skin(tree, x, w):
    """Straight down onto the cap in its own frame, x across and w back in shares of its radius."""
    return met(tree, CC + CAPM @ np.array([x * CR, w * CR, 0.8]), -CAPM[:, 2])


def add_cracks(k, tree, pal):
    S = []
    for i, line in enumerate(CRACKS):
        L = []
        for (x0, w0), (x1, w1) in zip(line, line[1:]):
            L += [(x0 + (x1 - x0) * t + 0.022 * math.sin(9 * t + i) * (0 < t), w0 + (w1 - w0) * t + 0.02 * math.sin(7 * t + 2 * i) * (0 < t)) for t in (0, 0.25, 0.5, 0.75)]
        L.append(line[-1]); P = [cap_skin(tree, *q) for q in L]; P = [p + n * 0.0016 for p, n in P if p is not None]
        q = np.linspace(0, 1, len(P)); big = 0.0125 if len(line) > 4 else 0.0095
        S.append(tress(P, big * np.minimum(1 - 0.8 * q, 0.35 + 5 * q) + 0.0015, CAPM[:, 2], 0.25, seg=6, per=1)[0])
    k.add("cracks", m.join(S), pal["crack"], "head", fuse=False, surface="body", **({"glow": pal["glow"]} if pal["glow"] else {})); k.parts[-1]["share"] = lean


def boletus(k, name, p, d, size, pal, tall=1.0):
    """A small mushroom growing at p along d."""
    d = unit(*d); top = p + d * size * 1.05 * tall; bend = unit(*(d + np.array([0, 0, 0.7])))
    B = y.Bunch(); B.stalk([p - d * size * 0.15, p + d * size * 0.45 * tall, top], [size * 0.21, size * 0.17, size * 0.16], pal["smstem"], seg=9, per=3)
    V, F = lathe(top - bend * size * 0.12, bend, [(0, 0.12 * size), (size * 0.36, 0.05 * size), (size * 0.56, 0.0), (size * 0.62, 0.05 * size), (size * 0.57, 0.24 * size), (size * 0.38, 0.44 * size), (size * 0.17, 0.53 * size), (0, 0.55 * size)], seg=16)
    h = ((V - top) @ bend) / size + 0.12; r = np.linalg.norm(V - top - np.outer((V - top) @ bend, bend), axis=1) / size
    C = ramp(h, [(0.0, pal["smcapd"]), (0.2, pal["smcap"]), (0.5, pal["capl"] if not pal["glow"] else pal["smcap"])]); C = mix(C, pal["smstem"], (r < 0.5) * (h < 0.13)); B.add((V, F), C)
    B.put(k, name, "head", share=lean, surface="body", glow=pal["glow"])


def seen(tree, px, py, back=False):
    """The cap where the picture shows it at (px, py), looked at from the game's front camera (or, at the back, from the other)."""
    f = y.FRONT if not back else unit(-0.52, 0.85, 0.17); e = E if not back else -E; u = np.cross(f, e) if np.cross(f, e)[2] > 0 else np.cross(e, f)
    for i in range(24):                                                       # over its edge: down until the cap is met
        o = e * (px - PX0) * U + np.array([0, 0, 0.69]) + u * ((G - py - 7 * i) * U - 0.69); p, n = met(tree, o + f * 1.5, -f)
        if p is not None: break
    return p, n


def add_garden(k, tree, pal):
    B = y.Bunch(); M = y.Moss(3)
    def clump(px, py, fronds, back=False, moss=((0, 0, 0.036), (-34, 14, 0.03), (32, -4, 0.032), (58, -16, 0.024), (-60, 28, 0.022), (8, 18, 0.026))):
        for dx, dy, r in moss:
            p, n = seen(tree, px + dx, py + dy, back)
            if p is not None: M.put(p, n, r)
        p, n = seen(tree, px, py, back); e = -E if back else E
        for q, L, w, sag in fronds:
            q = math.radians(q); d = e * math.sin(q) + np.array([0, 0, math.cos(q)]); s = e * math.copysign(1, math.sin(q)) * sag
            y.frond(B, [p - d * 0.01, p + d * L * 0.4, p + d * L * 0.75 + s * L * 0.08 - (0, 0, sag * L * 0.06), p + d * L + s * L * 0.2 - (0, 0, sag * L * 0.2)], w, pal["fern"], pal["fernd"], face=y.FRONT if not back else -y.FRONT, pairs=6, stem=0.14, r=0.007, fat=0.42)
    clump(252, 236, ((6, 0.23, 0.07, 0.4), (-56, 0.17, 0.055, 0.8), (42, 0.18, 0.055, 0.6)))
    clump(832, 246, ((4, 0.17, 0.056, 0.4), (56, 0.14, 0.05, 0.8), (-40, 0.13, 0.046, 0.5)), moss=((0, 0, 0.032), (-30, -14, 0.028), (24, 16, 0.028), (-52, -26, 0.02)))
    clump(270, 270, ((-8, 0.2, 0.062, 0.4), (-58, 0.16, 0.05, 0.8), (38, 0.15, 0.05, 0.6)), back=True)
    for px, py, r in ((190, 330, 0.018), (375, 290, 0.02), (405, 272, 0.014), (660, 170, 0.024), (690, 172, 0.018), (725, 205, 0.02), (300, 312, 0.014)):
        p, n = seen(tree, px, py)
        if p is not None: M.put(p, n, r)
    for px, py, r in ((640, 330, 0.036), (680, 345, 0.028), (610, 350, 0.026), (420, 380, 0.024), (520, 170, 0.026), (548, 172, 0.02)):
        p, n = seen(tree, px, py, True)
        if p is not None: M.put(p, n, r)
    M.lay(k, "capmoss", pal, bone="head", voxel=0.0088, share=lean); B.put(k, "ferns", "head", share=lean)
    tall = 1.0 if not pal["glow"] else 1.9
    for i, (px, py, lean_, up, size, back) in enumerate(((152, 345, -0.9, 0.5, 0.075, 0), (168, 322, -0.35, 0.9, 0.05, 0), (326, 300, -0.55, 0.9, 0.074, 0), (372, 262, -0.1, 1, 0.062, 0), (392, 278, 0.3, 0.9, 0.034, 0), (728, 200, 0.42, 1.0, 0.098, 0), (672, 172, -0.2, 1.0, 0.056, 0), (706, 192, -0.25, 1.0, 0.05, 0), (872, 302, 0.75, 0.7, 0.062, 0), (770, 212, 0.5, 0.8, 0.04, 0),
                                                         (650, 318, 0.25, 1.0, 0.085, 1), (700, 340, 0.6, 0.8, 0.058, 1), (520, 178, -0.1, 1.0, 0.06, 1), (860, 330, 0.8, 0.7, 0.06, 1), (440, 390, -0.3, 0.9, 0.055, 1))):
        p, n = seen(tree, px, py, bool(back))
        if p is not None: boletus(k, f"shroom{i}", p, (-E if back else E) * lean_ + np.array([0, 0, up]) + n * 0.3, size, pal, tall)


# ==== the stem and its roots =======================================================================================================
ROOTS = ((-84, 0.5, 0.075, "legL"), (-44, 0.45, 0.083, "legL"), (2, 0.415, 0.08, "root"), (45, 0.45, 0.083, "legR"), (84, 0.5, 0.075, "legR"), (128, 0.45, 0.075, "legR"), (178, 0.44, 0.08, "root"), (-130, 0.45, 0.075, "legL"))


def root_line(a, L, r):
    w = 7 * math.sin(a * 1.7); c = lambda b, d, z: fig(math.sin(math.radians(b)) * d, math.cos(math.radians(b)) * d, z)
    return [c(a, 0.13, 0.2), c(a, 0.225, 0.155), c(a + w * 0.5, 0.305, 0.095), c(a + w, L * 0.86, 0.05), c(a + w * 1.2, L, 0.02)], [r * 1.05, r * 1.0, r * 0.82, r * 0.55, r * 0.27]


def add_stem(k, pal):
    V, F = loft([(fig(0, 0, (G - py) * U), r * U, r * U * 0.93, r * U * 0.93) for py, r in STEM], ROT @ (0, 1.0, 0), per=4, seg=36, side=ROT @ (1.0, 0, 0)); V[:, 2] = np.maximum(V[:, 2], 0.045)
    k.add("stem", (V, F), pal["stem"], "body")
    # what the hair and the beard lie on, so that no dark gaps show between their locks
    k.add("mane", loft([(fig(0, -0.02, z), girth(z) + o, girth(z) * 0.93 + o, girth(z) * 0.93 + o) for z, o in ((0.72, 0.012), (0.64, 0.02), (0.56, 0.022), (0.5, 0.012), (0.47, -0.012))], ROT @ (0, 1.0, 0), per=4, seg=36, side=ROT @ (1.0, 0, 0)), pal["haird"], "head")
    k.add("bib", loft([(fig(0, girth(z) * 0.93 * c - 0.02, z), w, 0.075, 0.03) for z, w, c in ((0.55, 0.15, 0.93), (0.48, 0.168, 0.95), (0.4, 0.14, 1.0), (0.32, 0.095, 1.0), (0.25, 0.055, 1.0), (0.205, 0.022, 0.96))], ROT @ (0, -1.0, 0), per=4, seg=24, side=ROT @ (1.0, 0, 0)), pal["beardd"], "head")
    for i, (a, L, r, bone) in enumerate(ROOTS):
        P, R = root_line(a, L, r); V, F = tube(P, R, seg=16, per=6); V[:, 2] = np.maximum(V[:, 2], 0.0); k.add(f"toe{i}", (V, F), pal["root"], bone)
        b = a + 11 * (-1) ** i; c = lambda d, z: fig(math.sin(math.radians(b)) * d, math.cos(math.radians(b)) * d, z)          # a smaller branch beside it
        V, F = tube([c(0.24, 0.1), c(0.33, 0.06), c(L * 0.9, 0.018)], [r * 0.6, r * 0.48, r * 0.24], seg=12, per=5); V[:, 2] = np.maximum(V[:, 2], 0.0); k.add(f"toeb{i}", (V, F), pal["root"], bone)
    # the face stands a little out of the stem, its cheeks and its brow
    k.add("face", ell(fig(0, 0.115, 0.6), (0.172, 0.115, 0.135), rot=(0, 0, TURN)), pal["face"], "head")
    for s in (1, -1):
        k.add(f"cheek{s}", ell(fig(0.088 * s, 0.19, 0.572), (0.062, 0.05, 0.05), rot=(0, 0, TURN)), pal["face"], "head")
    k.add("bridge", ell(fig(0, 0.215, 0.6), (0.026, 0.032, 0.062), rot=(0, 0, TURN)), pal["face"], "head")


def stem_skin(pal):
    lines = [np.array(spline(root_line(a, L, r)[0], n=40)) for a, L, r, _ in ROOTS]
    def f(P, C):
        z = P[:, 2]; Q = P @ ROT
        a = np.degrees(np.arctan2(Q[:, 0], -Q[:, 1])); r = np.hypot(Q[:, 0], Q[:, 1])
        C = mix(C, pal["steml"], smoothstep(0.35, 0.9, (P @ unit(0.3, -0.7, 0.5)) / 0.4) * 0.6 * smoothstep(0.5, 0.42, z))
        C = mix(C, pal["stemd"], smoothstep(0.46, 0.6, z) * 0.6 * (C[:, 0] > srgb(pal["face"])[0] * 1.6))                               # the cap's shade
        for l in lines:
            d = np.linalg.norm(P[:, None] - l[None], axis=2); i = d.argmin(1); t = i / 39
            for c in (0.5, 0.66, 0.82): C = mix(C, pal["stemd"], np.exp(-((t - c) / 0.022) ** 2) * (d.min(1) < 0.1) * (z < 0.2) * 0.7)
        C = mix(C, pal["stemd"], smoothstep(0.05, 0.0, z) * 0.55)
        streak = np.sin(a * 0.75 + 2.2 * np.sin(z * 13)) * np.sin(z * 21 + a * 0.05); C = mix(C, pal["stemd"], smoothstep(0.72, 0.97, streak) * smoothstep(0.1, 0.2, z) * smoothstep(0.5, 0.4, z) * 0.35)
        # the face: dark round the eyes, bags under them, a furrow over the nose
        x, zz, fr = Q[:, 0], z, (-Q[:, 1] > 0.1)
        e = np.hypot((np.abs(x) - 0.088) / 0.074, (zz - 0.602) / 0.062); C = mix(C, pal["faced"], smoothstep(1.05, 0.75, e) * 0.75 * fr)
        for h in (0.688, 0.708): C = mix(C, pal["faced"], np.exp(-((zz - h + 0.25 * np.abs(x)) / 0.0042) ** 2) * (np.abs(x) < 0.06) * fr * 0.8)
        C = mix(C, pal["facel"], smoothstep(0.03, 0.01, np.abs(x)) * smoothstep(0.56, 0.58, zz) * smoothstep(0.66, 0.63, zz) * fr * 0.7)
        return C
    return f


# ==== hair =========================================================================================================================
def strandy(shape, s, c, light, dark, lines=(-0.62, -0.1, 0.5), root=0.0, tip=0.0):
    """A lock's colours: fine dark lines down it, darker at its root and its edges."""
    V, F = shape; K = np.tile(srgb(light), (len(V), 1)); g = np.zeros(len(V))
    for l in lines: g = np.maximum(g, np.exp(-((c - l) / 0.13) ** 2) * 0.6)
    K = mix(K, dark, np.maximum(g, smoothstep(0.86, 1.0, np.abs(c)) * 0.8)); return mix(K, dark, smoothstep(0.3, 0.0, s) * root)


class Hair:
    def __init__(self, pal): self.S, self.C, self.pal = [], [], pal
    def lock(self, pts, radii, axis, light, dark, f=0.5, seg=10, per=4, **kw):
        s = tress(pts, radii, axis, f, seg=seg, per=per); self.S.append(s[0]); self.C.append(strandy(*s, light, dark, **kw))
    def put(self, k, name): tint(k, name, m.join(self.S), np.vstack(self.C), "head", share=lean, surface="body")


def add_hair(k, pal):
    H = Hair(pal); rs = np.random.RandomState(7)
    # all round from under the cap, a fall of broad locks with their ends astray
    for i, a in enumerate(np.linspace(52, 308, 19)):
        j = rs.uniform(-1, 1); low = 0.4 + 0.045 * math.sin(i * 2.1) + (-0.01 if 120 < a < 240 else -0.03 * (1 - abs(180 - a) / 126)); o = 0.018 + 0.012 * (i % 2); q = 6 * j
        s = 1 if a < 180 else -1
        H.lock([on(a, 0.72, -0.02), on(a + q * 0.3, 0.62, o), on(a + q * 0.8, 0.53, o + 0.012), on(a + q * 1.4 + 3, low + 0.03, o + 0.006), on(a + q * 1.8 + 6 * j, low - 0.03, o + 0.02)], [0.034, 0.042, 0.038, 0.024, 0.002], unit(*(on(a, 0.55, 0.1) - on(a, 0.55, 0))),
               pal["hair"] if i % 2 else pal["beard"], pal["haird"], f=0.42, root=0.5, seg=10, per=4)
    for i, (a, low, out) in enumerate(((60, 0.4, 0.09), (82, 0.45, 0.13), (108, 0.42, 0.1), (150, 0.44, 0.08), (205, 0.43, 0.08), (248, 0.42, 0.1), (270, 0.45, 0.14), (292, 0.39, 0.1))):
        w = 9 * (-1) ** i
        H.lock([on(a, 0.66, 0.02), on(a + w * 0.3, 0.57, 0.04), on(a - w * 0.2, low + 0.08, 0.045), on(a + w * 0.6, low + 0.01, out * 0.75), on(a + w * 1.3, low - 0.03, out)], [0.014, 0.0145, 0.0135, 0.012, 0.005], None, pal["beard"], pal["hair"], f=1.0, lines=(), seg=7, per=4)
    H.put(k, "hair")
    B = Hair(pal)
    # the beard: a dark layer, then lighter falls over it, drawn together to a point
    for i, (a0, a1, z1, w) in enumerate(((-52, -40, 0.38, 0.036), (52, 40, 0.38, 0.036), (-42, -27, 0.31, 0.038), (42, 27, 0.31, 0.038), (-28, -15, 0.25, 0.04), (28, 15, 0.25, 0.04), (-10, -5, 0.2, 0.04), (10, 5, 0.215, 0.04))):
        B.lock([on(a0, 0.565, 0.0), on(a0 * 1.02, 0.5, 0.036), on(a0 * 0.86 + a1 * 0.14, 0.43, 0.05), on((a0 + a1) / 2, (0.43 + z1) / 2, 0.04), on(a1, z1, 0.03)], [w * 0.7, w, w, w * 0.66, 0.002], unit(*(on(a0, 0.45, 0.1) - on(a0, 0.45))), pal["beardd"], pal["haird"], f=0.45, root=0.3)
    for i, (a0, a1, z1, w) in enumerate(((-56, -50, 0.43, 0.026), (56, 49, 0.42, 0.026), (-46, -37, 0.35, 0.029), (46, 35, 0.345, 0.029), (-35, -22, 0.285, 0.031), (35, 21, 0.28, 0.031), (-22, -9, 0.225, 0.031), (22, 10, 0.22, 0.031), (-8, -3, 0.165, 0.03), (8, 4, 0.185, 0.03))):
        g = 3 * (-1) ** i
        B.lock([on(a0 * 0.96, 0.555, 0.02), on(a0, 0.49, 0.062), on(a0 * 0.85 + a1 * 0.15 + g, 0.415, 0.074), on((a0 + a1) / 2 - g, (0.415 + z1) / 2, 0.058), on(a1 + g * 0.6, z1 + 0.02, 0.04), on(a1, z1 - 0.012, 0.045)], [w * 0.75, w, w * 0.96, w * 0.66, w * 0.3, 0.002], unit(*(on(a0, 0.45, 0.1) - on(a0, 0.45))), pal["beard"], pal["beardd"], f=0.5, root=0.25)
    for i, (a0, a1, z1) in enumerate(((-52, -47, 0.35), (52, 48, 0.34), (-17, -20, 0.2), (24, 24, 0.23))):
        B.lock([on(a0, 0.45, 0.06), on((a0 + a1) / 2 + 3, (0.45 + z1) / 2, 0.062), on(a1 - 2, z1 + 0.02, 0.045), on(a1 + 5 * (-1) ** i, z1 - 0.01, 0.05)], [0.012, 0.0135, 0.0125, 0.005], None, pal["beard"], pal["beard"], f=1.0, lines=(), seg=7, per=4)
    B.put(k, "beard")
    # the moustache and the brows
    T = Hair(pal)
    for s in (1, -1):
        for w, x1, z1, lift in ((0.024, 0.15, 0.40, 0.0), (0.026, 0.115, 0.375, 0.012), (0.022, 0.078, 0.43, 0.018)):
            T.lock([fig(s * 0.002, 0.262 + lift * 0.4, 0.557), fig(s * 0.035, 0.285 + lift, 0.545), fig(s * (0.035 + x1) * 0.52, 0.29 + lift, 0.505), fig(s * x1 * 0.9, 0.3 + lift - x1 * 0.25, 0.455), fig(s * x1, 0.315 + lift - x1 * 0.25, z1)], [w * 0.6, w, w * 0.92, w * 0.6, 0.002], fig(s * 0.35, 1, 0.1), pal["beard"], pal["beardd"], f=0.55, lines=(-0.45, 0.25), root=0.0)
        for w, p in ((0.021, ((0.026, 0.242, 0.668), (0.05, 0.252, 0.684), (0.088, 0.246, 0.676), (0.126, 0.222, 0.645), (0.146, 0.2, 0.606))), (0.02, ((0.024, 0.248, 0.66), (0.048, 0.262, 0.668), (0.085, 0.256, 0.657), (0.118, 0.232, 0.628), (0.138, 0.215, 0.592)))):
            T.lock([fig(s * a, b, c) for a, b, c in p], [w * 0.7, w, w, w * 0.72, 0.002], fig(s * 0.4, 1, 0.15), pal["brow"], pal["browd"], f=0.55, lines=(-0.3, 0.35))
    T.put(k, "whiskers")


# ==== the eyes =======================================================================================================================
def old_eye(pal):
    W, K, L, D = srgb(pal["ball"]), srgb(pal["pupil"]), srgb(pal["face"]), srgb(pal["ink"])
    def look(u, v):
        c = np.tile(W, (len(u), 1)); r = np.hypot(u, v)
        c[np.hypot((u - 0.0) / 0.36, (v - 0.02) / 0.46) < 1] = K
        c[np.hypot((u + 0.13) / 0.11, (v + 0.12) / 0.13) < 1] = srgb("#FFFFFF")
        c[r > 0.9] = srgb(pal["faced"]) * 0.55
        lid = 0.02 - 0.18 * u - 0.1 * u * u; c[v > lid] = L * 1.12; c[np.abs(v - lid) < 0.13] = D; c[(v > lid + 0.13) & (r > 0.9)] = srgb(pal["faced"])
        return c
    return look


def add_eyes(k, pal):
    from sculptkit import eye_look
    look, half = old_eye(pal), (0.052, 0.044); lid, ink = srgb(pal["face"]) * 1.1, srgb(pal["ink"]); at = []
    for s in (1, -1):
        n = unit(*(ROT @ (0.3 * s, -1, 0.02))); at.append((s, n, y.steady(k, fig(0.088 * s, 0.22, 0.605), n, (0, 0, 1), reach=0.0026)))
    def fierce(u, v):
        c = look(u, v); edge = 0.02 + 0.42 * u; c[v > edge] = lid; c[np.abs(v - edge) < 0.16] = ink; return c
    def lay(state):
        f = fierce if state == "Fierce" else eye_look(state, look, lid, ink, line=0.15)
        for s, n, p in at:
            k.decal(p, n, half, lambda u, v, s=s: f(u * s, v), eps=0.0045, rings=22, segs=74)
    k.eye_states(lay)


def hribarde(src, out, pal=None):
    pal = dict(PAL, **(pal or {})); k = Kit(src, coat="body")
    add_stem(k, pal); T = y.skin_of(k, 0.011, 3)
    cap = add_cap(k, pal); add_cracks(k, cap, pal); add_garden(k, cap, pal); add_hair(k, pal)
    # the mouth, a small dark gap under the moustache
    V, F = ell(fig(0, 0.262, 0.512), (0.026, 0.03, 0.02), rot=(0, 0, TURN), sub=2); k.add("mouth", (V, F), pal["mouth"], "head", fuse=False); k.parts[-1]["share"] = lean
    M = y.Moss(9); rs = np.random.RandomState(2)
    for a, z, w, h in ((-72, 0.27, 24, 0.085), (-84, 0.17, 16, 0.05), (74, 0.24, 20, 0.08), (88, 0.15, 14, 0.04), (165, 0.24, 30, 0.07), (-150, 0.3, 14, 0.04), (38, 0.29, 7, 0.02), (-44, 0.335, 8, 0.024), (-34, 0.2, 9, 0.02)):
        for i in range(int(4 + w * h * 22)):
            q, t = rs.uniform(0, 1) ** 0.5, rs.uniform(0, 6.28); b, zz = a + w * q * math.cos(t), z + h * q * math.sin(t); d = fig(math.sin(math.radians(b)), math.cos(math.radians(b)), 0)
            p, n = met(T, np.array([0, 0, zz]), d)
            if p is not None: M.put(p, n, rs.uniform(0.018, 0.03), sink=0.42)
    for a, d, r in ((-84, 0.33, 0.034), (-82, 0.4, 0.026), (84, 0.34, 0.034), (86, 0.41, 0.026), (-46, 0.36, 0.024), (47, 0.35, 0.026), (128, 0.36, 0.028), (-130, 0.35, 0.03), (178, 0.35, 0.028)):
        p, n = met(T, fig(math.sin(math.radians(a)) * d, math.cos(math.radians(a)) * d, 0.5), (0, 0, -1.0))
        if p is not None: M.put(p, n, r, sink=0.4); M.put(p + fig(0.02, 0.01, 0), n, r * 0.7, sink=0.45)
    def roots(P):
        x = (P @ ROT)[:, 0]; l = smoothstep(0.24, 0.12, P[:, 2]); return {"body": 1 - l, "legL": l * smoothstep(0.05, -0.05, x), "legR": l * smoothstep(-0.05, 0.05, x)}
    M.lay(k, "stemmoss", pal, voxel=0.0104, share=roots)
    def weigh(P, W, bi):
        q = nod(P); W = W / W.sum(1, keepdims=True); up = W[:, bi["body"]] + W[:, bi["head"]]; W[:, bi["head"]] = up * q; W[:, bi["body"]] = up * (1 - q); return W
    k.weigh = weigh
    m.build(k, skin=stem_skin(pal), voxel=0.0114, smooth=3, band=0.01, wband=0.06)
    add_eyes(k, pal); k.export(out)


if __name__ == "__main__":
    hribarde(*args())
