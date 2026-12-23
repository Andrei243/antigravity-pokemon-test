# Kokonui (No. 2785 of our own, grown from Tapu Koko) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kokonui.py -- <the export's Kokonui.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2785-Kokonui.jpg): Tapu Koko grown out of its shell into a tall dark
# dancer on bird's legs: the shell is two shields now, each a gold-rimmed totem's face with lit eyes, brows, a zigzag
# mouth and cowries; the crest a tall fire of feathers, lit; a gold band and burning eyes across its own small mask; and
# round its shoulders a ring from which the islands' feathers stand, four to a side in four colours, each with its glyph.
# The drawing is turned round here, so that the game's front camera meets the open face of the +X shield. It hovers as
# the export does. The joints: body (0, 0, 0.363), head (0, -0.023, 0.432), arms (+-0.04, -0.023, 0.409); no bone moves the
# legs. Its head is a third larger than drawn, its limbs half as thick again.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, loop, srgb, inside, smoothstep, unit, spline, outward, axes, sibling, args

gl, so, gu = sibling("glacirune"), sibling("somnarna"), sibling("gulpereel")
Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
eyes_of, trace = sibling("excavabbit").eyes_of, sibling("colossurk").trace

BODY, CHEST, INK, HAIR = "#2B2E36", "#4A4957", "#17161D", "#4C4558"
GOLD, GOLD_LT, GOLD_DK, ORANGE, PANEL, LINING = "#E2A02C", "#F8D048", "#A8681E", "#D67A2C", "#33323C", "#24252E"
TEAL, TEAL_LT, LIGHT, LIGHT_B, BLUE, PINK, COWRY, COWRY_DK = "#2FD8D2", "#D6FFF4", "#FFF2A0", "#CFEBFF", "#4AA8E8", "#C04AA0", "#E0CDB0", "#AC927A"
G_TEAL, G_YEL, G_BLU = (0.05, 0.75, 0.7), (0.95, 0.8, 0.25), (0.4, 0.7, 0.95)


# ---- the dancer -----------------------------------------------------------------------------------------------------------
def add_body(b):
    S = [((0, y, z), (1, 0, 0), (0, -1, 0), w, d) for z, y, w, d in ((0.322, 0.004, 0.046, 0.037), (0.342, 0.002, 0.049, 0.036), (0.368, -0.002, 0.038, 0.031), (0.392, -0.006, 0.043, 0.034), (0.42, -0.008, 0.057, 0.04), (0.442, -0.004, 0.062, 0.038), (0.456, 0.0, 0.046, 0.03))]
    b.add("trunk", gu.loft(S, seg=26, per=4, n=2.3), BODY, "body"); b.add("neck", tube([(0, -0.002, 0.452), (0, -0.012, 0.49)], [0.026, 0.024]), BODY, "body")
    b.add("breast", ell((0.026, -0.03, 0.424), (0.028, 0.016, 0.019), rot=(10, 0, 0)), CHEST, "body", mirror=True); b.add("shoulder", ell((0.059, -0.002, 0.441), (0.022, 0.024, 0.02)), CHEST, "body", mirror=True)
    b.add("thigh", tube([(0.03, 0.002, 0.322), (0.05, -0.012, 0.272), (0.0625, -0.024, 0.224)], [0.037, 0.034, 0.025]), BODY, "body", mirror=True)
    b.add("shin", tube([(0.0625, -0.024, 0.22), (0.0665, 0.0, 0.178), (0.068, 0.016, 0.138), (0.07, 0.006, 0.108)], [0.0235, 0.022, 0.0155, 0.015]), BODY, "body", mirror=True)
    for i, (a, L) in enumerate(((-28, 0.05), (8, 0.056), (42, 0.05), (188, 0.034))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([0.07, 0.003, 0.103])
        b.add(f"toe{i}", tube([o, o + d * L * 0.5 + (0, 0, 0.003), o + d * L * 0.85 + (0, 0, -0.005)], [0.0135, 0.0108, 0.0088]), BODY, "body", mirror=True)
        t = o + d * L * 0.88 + (0, 0, -0.005); V, F = outward(tube([t, t + d * 0.013 + (0, 0, -0.001), t + d * 0.024 + (0, 0, -0.013)], [0.0078, 0.0058, 0.0009], seg=9, per=3)); b.add(f"claw{i}", (V, F), INK, "body", fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.95 * smoothstep(0.365, 0.4, P[:, 2]) * inside(P[:, 2] - 0.448, 0.004) * inside(P[:, 1] - 0.012, 0.02), CHEST, on=["trunk"])


HC, HR = np.array([0.0, -0.032, 0.524]), np.array([0.047, 0.047, 0.053])


def add_head(b):
    def skull(V):
        V = V.copy(); z = V[:, 2]; V[:, 0] *= 1 - 0.24 * np.clip(-z, 0, 1) ** 1.5; V[:, 1] *= 1 - 0.1 * np.clip(-z, 0, 1); return V
    b.add("skull", ell(HC, HR, deform=skull), PANEL, "head"); b.add("nose", tube([(0, -0.077, 0.538), (0, -0.084, 0.519), (0, -0.0815, 0.505)], [0.0075, 0.0105, 0.009]), PANEL, "head"); b.add("jaw", ell((0, -0.057, 0.487), (0.024, 0.021, 0.017)), PANEL, "head")
    for s in (1, -1):                                                        # dark feathers laid back from the temples
        for i, (y, z, d, L) in enumerate(((-0.042, 0.552, (0.62, 0.35, 0.8), 0.052), (-0.03, 0.535, (0.85, 0.45, 0.42), 0.054), (-0.02, 0.515, (0.86, 0.5, 0.02), 0.046))):
            d = unit(d[0] * s, d[1], d[2]); o = np.array([0.036 * s, y, z]); e = np.cross(d, unit(0.3 * s, -0.9, 0.2)); P = [o - d * 0.01, o + d * L * 0.5 + e * 0.004, o + d * L]
            sh, t, u, f = vane(spline(P, n=9), np.array([0.6, 0.85, 1, 1, 0.92, 0.78, 0.58, 0.32, 0.03]) * 0.0135, np.array([0.6, 0.85, 1, 1, 0.92, 0.78, 0.58, 0.32, 0.03]) * 0.0135, unit(0.35 * s, -0.9, 0.2), 0.0125); b.add(f"temple{s}{i}", sh, None, "head", tint=ramp(t, [(0, INK), (0.5, HAIR), (1, "#6A6078")]), fuse=False, surface="leaf")


def on_mask(tree):
    """u: metres round the head from its front toward +X, v: height."""
    def ray(u, v):
        a = u / 0.046; d = np.array([math.sin(a), -math.cos(a), 0]); return np.array([0, HC[1] + 0.004, v]) + d * 0.25, -d
    return caster(tree, ray)


def add_mask(b, tree):
    at = on_mask(tree); m = lambda O: [(-u, v) for u, v in O]
    put = lambda nm, O, col, lift, glow=None, both=True: [b.add(f"{nm}{i}", cutout(at, o, lift, 0.007, 0.008), col, "head", fuse=False, glow=glow, surface="metal") for i, o in enumerate((O, m(O)) if both else (O,))]
    # the gold band over the brow, its red field, and the ridge down the nose
    put("band", [(0.0, 0.5445), (0.022, 0.549), (0.048, 0.5535), (0.062, 0.553), (0.061, 0.576), (0.044, 0.5755), (0.02, 0.572), (0.0, 0.5665)], GOLD, 0.0042); put("bandred", [(0.0075, 0.551), (0.024, 0.5545), (0.054, 0.558), (0.054, 0.5715), (0.022, 0.567), (0.0075, 0.5635)], "#A8482A", 0.0058)
    put("bandzig", trace([(0.01, 0.5535), (0.0175, 0.563), (0.025, 0.556), (0.0325, 0.5665), (0.04, 0.5585), (0.0475, 0.5695), (0.053, 0.5605)], 0.0018), GOLD_LT, 0.007)
    put("ridge", [(-0.0062, 0.548), (0.0062, 0.548), (0.0088, 0.52), (0.0055, 0.508), (-0.0055, 0.508), (-0.0088, 0.52)], GOLD_LT, 0.0046, both=False)
    put("lid", so.stroke([(0.0095, 0.516), (0.02, 0.509), (0.036, 0.5115), (0.05, 0.524), (0.06, 0.5405)], 0.0062), GOLD, 0.0042); put("cheekmark", [(0.022, 0.4985), (0.042, 0.502), (0.046, 0.488), (0.033, 0.48), (0.025, 0.487)], ORANGE, 0.0034); put("cheekin", [(0.028, 0.4955), (0.039, 0.4975), (0.0405, 0.4895), (0.0335, 0.4855)], HAIR, 0.0048)
    # the beak, small and round in a pink ring
    c = np.array([0, -0.0785, 0.487]); V, F = outward(tube([c + (0, 0.012, 0.004), c + (0, -0.004, 0.0), c + (0, -0.017, -0.008), c + (0, -0.02, -0.018)], [0.0125, 0.0118, 0.0075, 0.0012], seg=12, per=4)); b.add("beak", (V, F), "#F08A2C", "head", fuse=False, surface="shell")
    n = unit(0, -1, -0.12); a, e = axes(n); b.add("beakring", loop([c + (0, -0.001, 0.001) + (a * math.cos(q) + e * math.sin(q)) * 0.0135 for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 0.0036, seg=8, per=1), "#C47A9A", "head", fuse=False, surface="skin")
    # the diadem: a cowry and three gilt leaves with light in them
    cowry(b, "headshell", np.array([0, -0.081, 0.565]), unit(0, -1, 0.25), (0, 0, 1.0), 0.0165, "head")
    for i, (x, L, w, dx) in enumerate(((0.0, 0.056, 0.0145, 0.0), (0.022, 0.047, 0.0125, 0.28), (-0.022, 0.047, 0.0125, -0.28), (0.041, 0.035, 0.0105, 0.6), (-0.041, 0.035, 0.0105, -0.6))):
        o = np.array([x, -0.068 + abs(x) * 0.55, 0.57]); d = unit(dx, 0.12, 1); n = unit(dx * 1.1, -1, 0.1); s = unit(*np.cross(d, n)); f = lambda u, v, l, o=o, d=d, n=n, s=s: o + np.outer(np.ravel(v), d) + np.outer(np.ravel(u), s) + np.outer(np.ravel(l), n)
        O = [(0, -0.01), (w * 0.75, -0.004), (w, L * 0.32), (w * 0.62, L * 0.68), (0, L), (-w * 0.62, L * 0.68), (-w, L * 0.32), (-w * 0.75, -0.004)]; b.add(f"leaf{i}", cutout(f, O, 0.004, 0.008, 0.012), ORANGE, "head", fuse=False, surface="metal")
        if i < 3:
            b.add(f"leaflit{i}", cutout(f, [(u * 0.5, L * 0.12 + v * 0.68) for u, v in O[1:]], 0.0055, 0.0112, 0.012), TEAL, "head", fuse=False, glow=G_TEAL, surface="skin")


def cowry(b, name, p, n, up, r, bone):
    """A shell with its ribs: a fan of ridges closing to a hinge below."""
    n = unit(*n); up = np.array(up, float); up = unit(*(up - n * (up @ n))); s = np.cross(up, n); V, F, C = [], [], []; m, k = 19, 6
    for j in range(k):
        t = j / (k - 1)
        for i in range(m):
            a = math.radians(-74 + 148 * i / (m - 1)); rib = 0.5 - 0.5 * math.cos(i * 2 * math.pi / 3); q = r * (0.14 + 0.98 * t) * (1 + 0.07 * rib * t); h = r * 0.42 * math.sin(math.pi * (0.12 + 0.78 * t)) * (0.75 + 0.25 * rib) * math.cos(a * 0.9) ** 0.5
            V.append(p + s * q * math.sin(a) + up * (q * math.cos(a) - r * 0.55) + n * h); C.append(srgb(COWRY) * (0.72 + 0.34 * rib))
    o = len(V); V += [v - n * (((v - p) @ n) + r * 0.2) for v in V]; C += [srgb(COWRY_DK)] * o; g = lambda i, j: j * m + i
    F = [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)] for j in range(k - 1) for i in range(m - 1)] + [[o + g(i, j), o + g(i, j + 1), o + g(i + 1, j + 1), o + g(i + 1, j)] for j in range(k - 1) for i in range(m - 1)]
    edge = [g(i, 0) for i in range(m)] + [g(m - 1, j) for j in range(1, k)] + [g(i, k - 1) for i in range(m - 2, -1, -1)] + [g(0, j) for j in range(k - 2, 0, -1)]
    F += [[x, o + x, o + y, y][::-1] for x, y in zip(edge, edge[1:] + edge[:1])]; F = [f[::-1] for f in F]; from_ = np.array(V); sh = (from_, F)
    from sculptkit import winding
    if winding(*sh) == "faces against each other":
        q = len(edge); sh = (from_, F[:-q] + [f[::-1] for f in F[-q:]])
    b.add(name, outward(sh), None, bone, tint=np.array(C), fuse=False, surface="shell")


# ---- the crest --------------------------------------------------------------------------------------------------------------
def add_crest(b):
    """A fire of feathers: an orange fan behind, a yellow one before it on both faces, a pale heart at its root."""
    f = unit(0.36, -0.93, 0.12); s = unit(*np.cross((0, 0, 1.0), f)); up = np.cross(f, s); o = np.array([0.0, -0.008, 0.56]); n = 0
    for tag, rows, w, th, st in (("back", ((-74, 0.105), (-57, 0.14), (-40, 0.168), (-24, 0.196), (-9, 0.214), (6, 0.2), (21, 0.192), (36, 0.17), (52, 0.146), (68, 0.112)), 0.027, 0.0125, [(0, "#FFC93A"), (0.42, "#FBA62A"), (0.8, "#F07E1C"), (1, "#E8661A")]),
                                ("mid", ((-60, 0.092), (-43, 0.118), (-26, 0.14), (-10, 0.156), (6, 0.15), (22, 0.136), (39, 0.114), (56, 0.09)), 0.0225, 0.021, [(0, "#FFF6A8"), (0.4, "#FFDF52"), (0.85, "#FFC02E"), (1, "#FBA62A")]),
                                ("heart", ((-42, 0.062), (-20, 0.082), (2, 0.09), (24, 0.08), (44, 0.06)), 0.018, 0.029, [(0, "#FFFFE2"), (0.6, "#FFF7A4"), (1, "#FFE35C")])):
        for a, L in rows:
            q = math.radians(-a); d = s * math.sin(q) + up * math.cos(q); e = np.cross(f, d); back = np.array([0, 0.2, 0]) * L; p = o + d * 0.012; g = 0.12 * math.sin(n * 1.9 + 0.6)
            P = spline([p, p + d * L * 0.4 + e * L * g * 0.5 + back * 0.15, p + d * L * 0.75 + e * L * g * 0.35 + back * 0.55, p + d * L - e * L * g * 0.5 + back], n=13); h = w * np.array([0.4, 0.62, 0.8, 0.93, 1, 1, 0.94, 0.84, 0.7, 0.53, 0.34, 0.16, 0.01])
            sh, t, u, _ = vane(P, h, h, f, th); b.add(f"fire{tag}{n}", sh, None, "head", tint=ramp(np.clip(t + 0.1 * np.abs(u) - 0.05, 0, 1), st), fuse=False, glow=(0.95, 0.6, 0.12), surface="skin"); n += 1


# ---- the ring of feathers ---------------------------------------------------------------------------------------------------
RC, RN = np.array([0.0, -0.006, 0.458]), unit(0, -0.34, 0.94)
RX, RY = np.array([1.0, 0, 0]), np.cross(RN, np.array([1.0, 0, 0]))


def on_ring(a, r=0.083):
    q = math.radians(a); return RC + r * (RX * math.sin(q) * 1.02 - RY * math.cos(q) * 0.86)


GLYPHS = {"eye": [[(-0.009, -0.009), (0.009, -0.009), (0.009, 0.009), (-0.009, 0.009), (-0.009, -0.0055)], [(-0.0025, -0.0025), (0.0035, -0.0025), (0.0035, 0.0035)]], "bars": [[(-0.009, -0.006), (0.009, -0.006)], [(-0.009, 0.0005), (0.009, 0.0005)], [(-0.009, 0.007), (0.004, 0.007)]], "hook": [[(-0.009, 0.007), (0.007, 0.007), (0.007, -0.007), (-0.003, -0.007), (-0.003, 0.0)]]}


def quill(b, name, p, d, face, L, w, tones, glyph, light, bone="body", droop=0.12):
    """A great feather with nicks in its vane, a pale stem and its island's glyph lit on both its faces."""
    d = unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); at = lambda u, v, l: np.array(p) + np.outer(np.ravel(u), d) + np.outer(np.ravel(v), s) + np.outer(np.ravel(l) - droop * np.ravel(u) ** 2 / L - 2.2 * np.ravel(v) ** 2, n)
    U = [(0.0, 0.12), (0.1, 0.3), (0.24, 0.72), (0.4, 0.95), (0.52, 1.0), (0.57, 0.62), (0.6, 0.98), (0.74, 0.86), (0.79, 0.52), (0.82, 0.74), (0.92, 0.42)]; D = [(0.96, 0.24), (0.84, 0.66), (0.7, 0.88), (0.65, 0.5), (0.6, 0.94), (0.44, 1.0), (0.36, 0.62), (0.32, 0.86), (0.18, 0.56), (0.06, 0.22)]
    O = [(u * L, v * w / 2) for u, v in U] + [(L, 0.0)] + [(u * L, -v * w / 2) for u, v in D]; V, F = cutout(at, O, 0.0045, 0.009, 0.02); t = np.clip(((V - p) @ d) / L, 0, 1); v = np.abs((V - p) @ s) / (w / 2); b.add(name, (V, F), None, bone, tint=ramp(t, tones) * (1.08 - 0.26 * v)[:, None], fuse=False, surface="leaf")
    b.add(name + "stem", cutout(at, [(0.006, 0.0034), (0.5 * L, 0.0024), (0.93 * L, 0.0008), (0.93 * L, -0.0008), (0.5 * L, -0.0024), (0.006, -0.0034)], 0.0066, 0.0132, 0.02), "#D89A70", bone, fuse=False, surface="leaf")
    for i, (c, kind) in enumerate(((0.72, glyph[0]), (0.46, glyph[1]))):
        for j, G in enumerate(GLYPHS[kind]):
            z = 0.92 if not i else 0.8; b.add(f"{name}glyph{i}{j}", cutout(at, trace([(c * L + u * z, q * z) for u, q in G], 0.00165), 0.0062, 0.0124, 0.03), light, bone, fuse=False, glow=light, surface="skin")


def add_ring(b):
    P = [on_ring(a) for a in np.linspace(0, 360, 40, endpoint=False)]; V, F = loop(P, 0.0098, seg=12, per=2); b.add("ring", (V, F), "#4A3C56", "body", fuse=False, surface="metal")
    up = lambda a, h: on_ring(a, 0.083) + RN * 0.0082 + (on_ring(a, 1) - on_ring(a, 0)) * h
    for i in range(12):                                                      # the gold that winds along it, broken where a feather stands
        A = np.linspace(12 + i * 30, 34 + i * 30, 9); L = np.array([up(a, 0.0042 * math.sin((a - 12) * 0.42)) for a in A]); b.add(f"wind{i}", outward(tube(L, [0.0014] + [0.0024] * 7 + [0.0014], seg=6, per=2)), GOLD_LT, "body", fuse=False, surface="metal")
    cowry(b, "ringshell", on_ring(0, 0.083) + (0, -0.0105, 0.0), unit(0, -1, 0.2), (0, 0, 1), 0.0205, "body")
    Y, R, K, U, B, I = [(0, "#B8842A"), (0.45, "#E8B63E"), (1, "#FBE27A")], [(0, "#7E1C30"), (0.5, "#C22E42"), (1, "#E85868")], [(0, "#A03A62"), (0.5, "#DC5E88"), (1, "#F69AB0")], [(0, "#5A2A80"), (0.5, "#8E46B4"), (1, "#C07EE2")], [(0, "#2660A0"), (0.5, "#3E98DC"), (1, "#86D4F6")], [(0, "#302E78"), (0.5, "#4C52B8"), (1, "#7C98EC")]
    lt, bl = "#FFF3B8", "#C4F2FF"
    for i, (a, d, L, w, tones, g, col) in enumerate(((104, (0.8, 0.12, 0.72), 0.138, 0.04, Y, ("eye", "hook"), lt), (86, (1.0, -0.02, 0.24), 0.142, 0.04, K, ("eye", "bars"), lt), (62, (0.92, -0.32, -0.16), 0.104, 0.036, R, ("eye", "bars"), lt), (34, (0.46, -0.46, -0.78), 0.094, 0.034, U, ("eye", "bars"), bl),
                                                     (-104, (-0.76, 0.12, 0.76), 0.138, 0.04, I, ("eye", "hook"), bl), (-86, (-1.0, -0.02, 0.22), 0.13, 0.038, R, ("eye", "bars"), lt), (-62, (-0.9, -0.32, -0.3), 0.112, 0.036, I, ("eye", "bars"), bl), (-34, (-0.44, -0.46, -0.8), 0.094, 0.033, B, ("eye", "bars"), bl))):
        s = 1 if a > 0 else -1; quill(b, f"quill{i}", on_ring(a, 0.08), d, (0.22 * s + 0.12, -0.92, 0.3), L, w, tones, g, col)


# ---- what is painted on it --------------------------------------------------------------------------------------------------
def add_marks(b, tree):
    fr = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0]))); bk = caster(tree, lambda u, v: (np.array([u, 0.4, v]), np.array([0, -1.0, 0])))
    def put(nm, at, O, col, glow=None, lift=0.0028, bone="body", fine=0.009):
        b.add(nm, cutout(at, O, lift, 0.006, fine), col, bone, fuse=False, glow=glow, surface="skin")
    for s in (1, -1):
        k = "RL"[s < 0]; S = lambda P: [(u * s, v) for u, v in P]
        put("vee" + k, fr, trace(S([(0.031, 0.441), (0.026, 0.43), (0.012, 0.418), (0.0, 0.391)]), 0.0026), ORANGE); put("rib" + k, fr, so.stroke(S([(0.017, 0.4015), (0.033, 0.4035), (0.047, 0.412)]), 0.0056), TEAL, G_TEAL)
        t = np.linspace(0, 1, 9); put("whorl" + k, fr, so.stroke(S([(0.024 + 0.0075 * (1 - 0.75 * x) * math.cos(5.4 * x + 2.2), 0.383 - 0.0085 * (1 - 0.75 * x) * math.sin(5.4 * x + 2.2)) for x in t]), 0.0036), ORANGE)
        # the hips' gilt guards, standing off the body, and the thigh's stripes
        P = np.array([(0.012 * s, -0.036, 0.334), (0.03 * s, -0.036, 0.341), (0.049 * s, -0.02, 0.353), (0.056 * s, 0.006, 0.36), (0.045 * s, 0.03, 0.352), (0.02 * s, 0.043, 0.34)]); b.add("guard" + k, outward(tube(P, [0.004, 0.0078, 0.0095, 0.0095, 0.0078, 0.004], seg=10, per=5)), ORANGE, "body", fuse=False, surface="metal")
        th = caster(tree, lambda u, v, s=s: (np.array([s * (0.048 + (0.32 - v) * 0.13), -0.008 - (0.32 - v) * 0.14, v]) + 0.09 * unit(s * math.cos(u), -math.sin(u), 0), -unit(s * math.cos(u), -math.sin(u), 0)))
        put("stripe" + k, th, [(1.86, 0.317), (1.62, 0.317), (1.3, 0.288), (1.28, 0.258), (1.52, 0.232), (1.42, 0.256), (1.46, 0.286)], PINK, fine=0.12)
        R = 0.0155; ring = [(0.62 + R / 0.036 * math.cos(q), 0.29 + R * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; put("disc" + k, th, ring, GOLD, fine=0.12); put("discin" + k, th, [(0.62 + (u - 0.62) * 0.7, 0.29 + (v - 0.29) * 0.7) for u, v in ring], BODY, lift=0.0042, fine=0.12); put("disceye" + k, th, [(0.62 + (u - 0.62) * 0.36, 0.29 + (v - 0.29) * 0.36) for u, v in ring], ORANGE, lift=0.0056, fine=0.12)
        for i, (u, v, L) in enumerate(((0.95, 0.266, 0.02), (0.62, 0.262, 0.026), (0.28, 0.266, 0.02))):
            put(f"fang{k}{i}", th, [(u - 0.1, v), (u + 0.1, v), (u, v - L)], TEAL, G_TEAL, fine=0.12)
        # the back: two curls of light and a gilt girdle
        c = [(0.028 + 0.013 * (1 - 0.8 * x) * math.cos(6.4 * x + 0.9), 0.424 + 0.015 * (1 - 0.8 * x) * math.sin(6.4 * x + 0.9)) for x in np.linspace(0, 1, 12)]; put("backcurl" + k, bk, so.stroke(S(c), 0.0052), TEAL, G_TEAL); put("backgilt" + k, bk, trace(S([(0.012, 0.44), (0.01, 0.405), (0.017, 0.388), (0.009, 0.372)]), 0.0026), ORANGE)
        put("throat" + k, fr, trace(S([(0.0175, 0.474), (0.0075, 0.457), (0.0, 0.4495)]), 0.002), TEAL, G_TEAL)


# ---- the arms and the two shields ---------------------------------------------------------------------------------------------
TURN = math.radians(56)
HALF = [(0.0, 1.0), (0.2, 0.96), (0.4, 0.82), (0.55, 0.6), (0.61, 0.34), (0.6, 0.1), (0.52, -0.1), (0.475, -0.26), (0.48, -0.42), (0.42, -0.6), (0.24, -0.82), (0.0, -1.0)]


def shield(b, s, bone):
    H = 0.158; o = np.array([s * math.cos(TURN), -math.sin(TURN), 0.06]); o = unit(*o); x = unit(*np.cross((0, 0, 1.0), o)); z = np.cross(o, x); c = np.array([0.186 * s, -0.076, 0.288]); k = "RL"[s < 0]; x = x * s   # u runs away from the body on both
    at = lambda u, v, l: c + np.outer(np.ravel(u) * H, x) + np.outer(np.ravel(v) * H, z) + np.outer(np.ravel(l) - 0.052 * np.ravel(u) ** 2 - 0.012 * np.ravel(v) ** 2, o)
    M = lambda P: P + [(-u, v) for u, v in P[-2:0:-1]]; full = M(HALF); inset = lambda g, h=None: [(u * g, v * (h or g)) for u, v in full]
    def put(nm, O, col, lift, glow=None, sunk=0.006, fine=0.2, surface="metal", both=False):
        for i, q in enumerate((O, [(-u, v) for u, v in O]) if both else (O,)):
            b.add(f"{nm}{k}{i}", cutout(at, q, lift, sunk, fine), col, bone, fuse=False, glow=glow, surface=surface)
    put("plate", full, GOLD_DK, 0.004, sunk=0.012); put("panel", inset(0.86, 0.9), PANEL, 0.0068); put("lining", inset(0.88, 0.92), LINING, -0.0065, sunk=0.004)
    L = np.array(full); V, F = loop([at(u * 0.955, v * 0.968, 0.001)[0] for u, v in L], 0.0098, seg=9, per=3); hi = np.clip(0.5 + ((V - c) @ z) / (H * 2.2) + ((V - c) @ o) * 14, 0, 1); b.add("rim" + k, (V, F), None, bone, tint=ramp(hi, [(0, GOLD_DK), (0.45, GOLD), (1, GOLD_LT)]), fuse=False, surface="metal")
    # the face: a lit wedge over the brow, horned brows running into the nose, the eyes, cheeks, a mouth of light, the chin
    put("ray", [(-0.05, 0.36), (0.05, 0.36), (0.17, 0.84), (0.0, 0.9), (-0.17, 0.84)], GOLD, 0.0084); put("raylit", [(-0.018, 0.42), (0.018, 0.42), (0.085, 0.76), (0.0, 0.83), (-0.085, 0.76)], LIGHT, 0.0102, G_YEL)
    put("gate", trace([(0.17, 0.42), (0.23, 0.68), (0.4, 0.58), (0.33, 0.36)], 0.03), LIGHT_B, 0.0086, G_BLU, both=True)
    put("brow", [(0.0, 0.16), (0.09, 0.12), (0.2, 0.2), (0.38, 0.3), (0.55, 0.33), (0.54, 0.22), (0.38, 0.18), (0.22, 0.07), (0.13, -0.08), (0.11, -0.2), (0.0, -0.2)], GOLD, 0.0105, sunk=0.009, both=True); put("browlit", so.stroke([(0.13, 0.1), (0.24, 0.185), (0.38, 0.245), (0.5, 0.275)], 0.05), GOLD_LT, 0.0122, both=True)
    put("nose", [(0.0, 0.12), (0.075, 0.02), (0.085, -0.14), (0.15, -0.24), (0.0, -0.34), (-0.15, -0.24), (-0.085, -0.14), (-0.075, 0.02)], ORANGE, 0.0165, sunk=0.014); put("noselit", [(0.0, 0.04), (0.035, -0.04), (0.055, -0.2), (0.0, -0.27), (-0.055, -0.2), (-0.035, -0.04)], GOLD_LT, 0.0185, sunk=0.005)
    E = [(0.15, -0.105), (0.2, 0.0), (0.3, 0.09), (0.46, 0.13), (0.42, 0.0), (0.32, -0.08)]; m = np.mean(E, 0); put("eye", E, TEAL, 0.0092, G_TEAL, both=True); put("eyein", [tuple(m + (np.array(q) - m) * 0.55) for q in E], LIGHT, 0.0108, G_YEL, both=True)
    put("cheek", trace([(0.44, 0.0), (0.36, -0.14), (0.22, -0.2), (0.35, -0.36)], 0.021), LIGHT, 0.0088, G_YEL, both=True)
    put("mouth", trace([(-0.33, -0.55), (-0.27, -0.4), (-0.13, -0.42), (0.0, -0.36), (0.13, -0.42), (0.27, -0.4), (0.33, -0.55)], 0.026), LIGHT_B, 0.0088, G_BLU); put("fang", trace([(0.17, -0.52), (0.2, -0.64), (0.31, -0.66)], 0.024), LIGHT_B, 0.0088, G_BLU, both=True)
    put("chin", [(-0.09, -0.52), (0.0, -0.49), (0.09, -0.52), (0.1, -0.62), (0.21, -0.75), (0.0, -0.92), (-0.21, -0.75), (-0.1, -0.62)], GOLD, 0.0096, sunk=0.008); put("chinlit", [(0, -0.61), (0.09, -0.73), (0, -0.84), (-0.09, -0.73)], LIGHT, 0.0114, G_YEL)
    for i, (u, v, r, lift) in enumerate(((0.0, 0.27, 0.0235, 0.0085), (0.575, 0.2, 0.0185, 0.0075), (-0.575, 0.2, 0.0185, 0.0075))):
        cowry(b, f"cowry{k}{i}", at(u, v, lift)[0], o, z + x * u * 0.5, r, bone)
    # its grip behind
    b.add("grip" + k, outward(tube([at(0, 0.24, -0.01)[0], at(0, 0.14, -0.034)[0], at(0, -0.02, -0.034)[0], at(0, -0.12, -0.01)[0]], [0.0062] * 4, seg=8, per=4)), GOLD_DK, bone, fuse=False, surface="metal"); return at


def add_arms(b):
    for s, side in ((1, "R"), (-1, "L")):
        bone = "arm" + side; at = shield(b, s, bone); h = at(0, 0.06, -0.036)[0]; m = np.array([s, 1, 1.0])
        b.add("upper" + side, tube(np.array([(0.058, 0.0, 0.442), (0.086, 0.012, 0.405), (0.108, 0.016, 0.366)]) * m, [0.0205, 0.0195, 0.0165]), CHEST, bone); e = np.array([0.108 * s, 0.016, 0.366]); b.add("fore" + side, tube([e, (e + h) / 2 + (0.003 * s, 0.004, -0.004), h + (h - e) * -0.12], [0.0165, 0.0175, 0.0125]), BODY, bone)
        b.add("fist" + side, ell(h, (0.0175, 0.0165, 0.0175)), BODY, bone); d = unit(*(at(0, 0, 0)[0] - at(0, 0, -1)[0]))
        for i in range(4):
            q = h + (0, 0, 0.0125 - 0.0085 * i) + d * 0.012; b.add(f"knuckle{side}{i}", ell(q, (0.0085, 0.0085, 0.0052), sub=3), BODY, bone)
    tree = b.skin(0.005, 3)
    for s, side in ((1, "R"), (-1, "L")):                                    # a band of light and one of gold round each forearm
        f = so.Face(tree, (0.134, -0.012, 0.334), (0.35, -0.62, 0.7), s); b.add("armlit" + side, cutout(f.at, trace([(-0.011, 0.009), (0.0, -0.004), (0.011, 0.005)], 0.0026), 0.0026, 0.006, 0.01), BLUE, "arm" + side, fuse=False, glow=G_BLU, surface="skin")


# ---- the eyes -----------------------------------------------------------------------------------------------------------------
ALMOND = [(-1.0, -0.62), (-0.5, 0.0), (0.05, 0.46), (0.6, 0.78), (1.0, 0.92), (0.96, 0.3), (0.6, -0.4), (0.0, -0.82), (-0.6, -0.92)]


def kokonui(src, out):
    k = Kit(src, coat="skin"); b = Bird(k); add_body(b); add_head(b); tree = b.skin(0.0045, 3)
    add_mask(b, tree); add_marks(b, tree); add_crest(b); add_ring(b); b.build(voxel=0.0045, smooth=3, band=0.004, wband=0.02)
    add_arms(b); k.weigh = None; ob = b.build(voxel=0.005, smooth=3, band=0.004, name="arms")
    body = ob.vertex_groups["body"]                                          # the clips throw the arms to the sky: with the shields they follow in part
    for side in "RL":
        g = ob.vertex_groups["arm" + side]; I = [v.index for v in ob.data.vertices if (v.co.x > 0) == (side == "R")]; g.add(I, 0.5, "REPLACE"); body.add(I, 0.5, "REPLACE")
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); p, n = np.array(on_mask(T)(np.array([0.0295]), np.array([0.5285]), np.array([0.0]))[0]), unit(0.5, -0.86, 0.02)
    eyes_of(b, T, p, n, (0.0185, 0.0142), ALMOND, [(None, TEAL, G_TEAL), ([(u * 0.6 + 0.06, v * 0.52) for u, v in ALMOND], TEAL_LT, (0.8, 1.0, 0.95))], INK, brow=(-0.05, 0.62), line=0.42, fine=0.006, rim=1.22, shut=TEAL)
    k.export(out)


if __name__ == "__main__":
    kokonui(*args())
