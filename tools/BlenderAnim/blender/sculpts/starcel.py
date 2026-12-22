# Starcel, the heron chick (Carpathia No. 10121), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py), with the feathers of the birds' frame (acvilet.py) and the standing birds' Picture and Fold (cocosel.py):
#   blender --background --factory-startup --python sculpts/starcel.py -- <the export's Starcel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10121-Starcel.jpg) and its brief (CP-dex-3, "121. Starcel: a heron
# chick"): a scrawny, cross young heron, hunched: the head hung low before it on a neck folded into an S, white eyes glaring
# from under heavy blue brows, a long yellow dagger of a bill pointing at the ground; a crest of loose feathers blown back in
# every direction; a ragged beard of pale down on its breast, a blue mantle that breaks into spikes over its back; folded
# wings in rows, grey over blue-black quills; and long thin yellow legs with great knobbed joints and feet too big for it.
#
# The frame of the long-legged birds is here (starcarno.py, barzlet.py, barzanor.py, nailar.py take it through
# sibling("starcel")): I (a picture that faces left, turned round), wisps (loose feathers drawn as curves on the picture),
# stand (a jointed leg on its foot, placed where the picture has it), hung (a lifted foot, its toes curled), and ease (a
# neck shared out between two bones along its length, so that it bends and does not break).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, gl, Fur, look, plume, mix = C.av, C.m, C.gl, C.Fur, C.look, C.plume, C.mix
Picture, Fold, shank = C.Picture, C.Fold, C.shank
ROUND, LEAF, FINGER, UP = C.ROUND, C.LEAF, C.FINGER, C.UP
WISP = ((0, 0.42), (0.15, 0.8), (0.36, 1), (0.6, 0.82), (0.8, 0.5), (0.93, 0.2), (1, 0.02))
TEAR = ((0, 0.06), (0.14, 0.5), (0.4, 1), (0.64, 0.86), (0.84, 0.48), (0.94, 0.2), (1, 0.02))


# ==== the frame of the long-legged birds ========================================================================================
def I(*q):
    """Places of a picture whose bird faces left, turned round to face right as Picture has it."""
    return [(1024 - a, b) for a, b in q]


def wisps(p, name, bone, rows, cols, thick=9, tilt=0.0, n=6, shape=WISP, face=(1.0, 0, 0.06), **kw):
    """Loose feathers drawn on the picture: rows of (places, half its breadth, how far out from the midline its root and its
    end are); colours in turn, or cols[i] by a fourth value."""
    for i, (L, h, xs, *c) in enumerate(rows):
        t = np.linspace(0, 1, len(L)); x = np.interp(t, np.linspace(0, 1, len(xs)), xs)
        plume(p.d, f"{name}{i}", bone, [p.at(a, b, q) for (a, b), q in zip(L, x)], h * p.u, cols[c[0] if c else i % len(cols)], face, shape, thick * p.u, tilt=tilt * (1 if i % 2 else -1), n=n, **kw)


def stand(p, name, side, x, hip, knee, foot, r, colour, claws, L=90, toe=11, claw=32, plates=5, plate=None, scutes=2, turn=0, spread=(-36, 0, 36, 176), lean=1.0):
    """A long leg on its foot: hip, knee and foot are seen at those places of the picture, x pixels out from the midline
    there; r above the joint, at the joint, along the shank, at the foot."""
    s = 1 if side == "R" else -1; x = np.ones(3) * x
    a, b, c = p.at(*hip, x[0] * s), p.at(*knee, x[1] * s), p.at(foot, p.g - toe * 1.3, x[2] * s)
    shank(p, name, side, a, b, c, r, colour, claws, plates, plate, L, toe, claw, toes=spread, turn=turn, scutes=scutes, scute=plate)
    return a, b, c


def hung(p, name, side, x, hip, knee, foot, r, toes, toe, colour, claws, claw=26, plates=5, plate=None):
    """A lifted leg: hip, knee and foot as in stand (the foot in the air), its toes curves on the picture, each with how far
    out it runs; a hooked claw at the end of each."""
    s, u, b = (1 if side == "R" else -1), p.u, f"leg{side}"; x = np.ones(3) * x
    a, k_, f = p.at(*hip, x[0] * s), p.at(*knee, x[1] * s), p.at(*foot, x[2] * s)
    n1, n2 = k_ + unit(*(a - k_)) * r[1] * 1.3 * u, k_ + unit(*(f - k_)) * r[1] * 1.3 * u                          # two straight bones and a round knob where they meet
    p.d.add(f"{name}thigh{side}", outward(tube([a, (a + n1) / 2, n1, k_], [q * u for q in (r[0], r[0] * 0.97, r[0], r[1] * 0.9)], seg=14, per=4)), colour, b, fuse=False, surface="scales")
    p.d.add(f"{name}{side}", outward(tube([k_, n2, k_ + (f - k_) * 0.5, f], [q * u for q in (r[1] * 0.9, r[2] * 1.06, r[2], r[3] * 1.12)], seg=14, per=5)), colour, b, fuse=False, surface="scales")
    p.d.add(f"{name}knob{side}", ell(k_, np.ones(3) * r[1] * u), colour, b, fuse=False, surface="scales")
    e = unit(*(f - k_)); g = unit(*np.cross(e, (1.0, 0, 0))); g = g if g[1] < 0 else -g
    for i in range(plates):
        t = 0.2 + 0.66 * i / max(plates - 1, 1); c = k_ + (f - k_) * t; w = r[2] * u
        p.d.add(f"{name}plate{side}{i}", outward(tube([c + np.array([math.sin(q), 0, 0]) * w * 1.03 + g * math.cos(q) * w * 1.03 for q in np.radians((-78, -40, 0, 40, 78))], [w * q for q in (0.12, 0.2, 0.22, 0.2, 0.12)], seg=6, per=2)), plate or colour, b, fuse=False, surface="scales")
    for i, (L, dx) in enumerate(toes):
        P = [f + (p.at(*q, x[2] * s + dx * t) - f) * 1.0 for q, t in zip(L, np.linspace(0.15, 1, len(L)))]
        p.d.add(f"{name}toe{side}{i}", outward(tube([f] + P, [toe * u * q for q in np.linspace(1.15, 0.84, len(P) + 1)], seg=10, per=4)), colour, b, fuse=False, surface="scales")
        d = unit(*(P[-1] - P[-2])); h = unit(*(d * 0.55 + np.array([0, 0.55, -0.3])))
        p.d.add(f"{name}claw{side}{i}", outward(tube([P[-1] - d * toe * u * 0.2, P[-1] + d * claw * u * 0.45, P[-1] + (d * 0.75 + h * 0.3) * claw * u], [toe * u * 0.74, toe * u * 0.5, 0.0012], seg=8, per=4)), claws, b, fuse=False, surface="shell")


def ease(k, share, bone="head", to="body"):
    """After the build: every point that hangs on `bone` keeps share(P) of its hold (0 to 1) and gives `to` the rest."""
    import bpy
    for o in bpy.data.objects:
        if o.type != "MESH" or not len(o.data.vertices) or bone not in o.vertex_groups or to not in o.vertex_groups:
            continue
        a, b = o.vertex_groups[bone], o.vertex_groups[to]; V = np.array([v.co[:] for v in o.data.vertices]); q = np.clip(share(V), 0, 1); gain = {}
        for v in o.data.vertices:
            for g in v.groups:
                if g.group == a.index and g.weight > 0 and q[v.index] < 0.999:
                    gain[v.index] = g.weight * (1 - q[v.index]); g.weight *= q[v.index]
        for i, w in gain.items():
            b.add([i], float(w), "ADD")


# ==== Starcel ===================================================================================================================
GREY, GREYLT, GREYDK, BLUE, BLUELT, BLUEDK, DARK = "#8B949B", "#B0BABF", "#717A82", "#5C7888", "#7C929F", "#475E6E", "#435360"
PALE, PALEHI, ICE = "#C2D5DE", "#E2EEF3", "#ACCBE4"
BEAK, BEAKLT, BEAKDK, SHIN, SHINDK, CLAWC, WHITE, INK = "#EEC460", "#F6D67E", "#C39A44", "#DCC06A", "#B8984A", "#A5853C", "#EDF0EA", "#15191C"
U = 0.00087                                                             # the picture's pixels on the model


def trunk(p):
    p.ball("body", 1024 - 612, 432, (84, 158, 108), GREY, "body", rot=(-34, 0, 0))
    p.ball("breast", 1024 - 506, 470, (70, 84, 78), GREY, "body", rot=(-20, 0, 0))
    p.ball("rump", 1024 - 690, 536, (46, 70, 44), BLUEDK, "tail", rot=(-46, 0, 0))
    N = I((524, 476), (450, 474), (404, 420), (396, 356), (424, 300)); R = [68, 54, 44, 42, 48]
    p.d.add("neck", tube([p.at(*q) for q in N], [r * p.u for r in R]), GREY, "head")
    p.d.add("neckroot", tube([p.at(*q) for q in N[:2]], [71 * p.u, 57 * p.u]), GREY, "body")
    for s, b, L in ((1, "R", I((622, 520), (622, 580), (634, 622))), (-1, "L", I((566, 530), (556, 584), (558, 622)))):
        p.d.add(f"thigh{b}", tube([p.at(*q, x * s) for q, x in zip(L, (46, 48, 48))], [r * p.u for r in (56, 42, 24)]), GREY, f"leg{b}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 428, 236)), 22, 29, p.u * 1.06)
    k.add("skull", H.put(ell((0, 6, 0), (66, 78, 66))), GREY, "head")
    k.add("muzzle", H.put(ell((0, -60, -16), (38, 34, 34))), GREY, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((34 * s, -26, -26), (38, 46, 34))), GREYLT, "head")
        k.add(f"brow{b}", H.put(tube([(10 * s, -80, 10), (34 * s, -62, 28), (56 * s, -30, 42), (62 * s, 8, 44)], [11, 16, 15, 7])), BLUE, "head")
    av.beak(H, k, "beaklow", [(0, -62, -36), (0, -150, -39), (0, -236, -36), (0, -292, -30)], [27, 19, 10, 1.5], [(0, BEAKDK), (0.4, "#D2AA50"), (1, "#DDB65A")], wide=0.92)
    av.beak(H, k, "beak", [(0, -64, -10), (0, -120, -8), (0, -210, -20), (0, -304, -32)], [36, 31, 18, 1.5], [(0, "#E2B550"), (0.25, BEAKLT), (0.75, BEAK), (1, "#DDB050")], wide=0.84)
    for s in (1, -1):
        k.add(f"gape{s}", outward(H.put(tube([(17 * s, -190, -27), (26 * s, -120, -24), (36 * s, -68, -22), (52 * s, -34, -14)], [2.4, 4.4, 7.5, 3], seg=10, per=4))), "#E6BB56", "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((25 * s, -112, 2), (3.4, 15, 4.4), rot=(6, 0, 0), sub=2)), "#8E6C2C", "head", fuse=False, surface="shell")
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); ox = 1024 - px; q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q, axis=1) < 104
        body = (~hd) & (ox > 470)
        D = mix(D, BLUE, body * smoothstep(ox * 0.62 + 30, ox * 0.62 - 20, py))                                      # the mantle over the back
        D = mix(D, GREYDK, body * smoothstep(500, 600, py) * 0.7)
        D = mix(D, GREYLT, hd * smoothstep(10, -14, q[:, 2]))
        D = mix(D, BLUE, hd * smoothstep(18, 40, q[:, 2]) * smoothstep(20, 44, np.abs(q[:, 0])))
        D = mix(D, BLUEDK, hd * 0.85 * np.exp(-(((np.abs(q[:, 0]) - 44) / 20) ** 2 + ((q[:, 1] + 48) / 22) ** 2 + ((q[:, 2] - 4) / 16) ** 2)))       # the shadow its brows throw
        return mix(D, GREYDK, (~hd) * (ox < 500) * smoothstep(0, 1, (ox - (404 + np.abs(py - 400) * 0.25)) / 40) * 0.8)
    return f


def feathers(p, F, H):
    w = dict(flick=0.2, wild=0.5, sway=0.14)
    back = lambda px, py, r, tilt=0.5: [p.d.out(p.at(1024 - px, py) + np.array([x * r, 0, -abs(x) ** 2 * r * tilt]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, wd, n, L, c) in enumerate(((730, 470, 44, 5, 60, BLUEDK), (694, 404, 62, 6, 66, BLUELT), (652, 356, 74, 7, 66, BLUE), (604, 326, 76, 7, 62, BLUELT), (560, 326, 64, 6, 54, BLUE), (524, 356, 50, 5, 44, GREYDK))):
        p.fall(F, f"mantle{r}", back(px, py, wd), (0, 1, -0.45), n, L, 32, c, "body", **w)
    # the breast's down, fall under fall, the last one long and ragged
    for r, (px, f0, b0, rx, a, n, L, c, b) in enumerate(((486, 524, 524, 72, 118, 9, [44, 74, 104, 74, 44], PALE, "body"), (462, 494, 486, 66, 112, 8, [44, 64, 78, 64, 44], PALEHI, "body"), (438, 462, 452, 58, 112, 8, [40, 56, 66, 56, 40], ICE, "body"),
                                                       (418, 428, 418, 52, 112, 7, 50, PALE, "head"), (402, 392, 384, 48, 112, 7, 46, ICE, "head"), (396, 356, 350, 46, 116, 7, 42, PALE, "head"), (404, 322, 318, 46, 116, 7, 38, GREYLT, "head"))):
        p.fall(F, f"bib{r}", p.ring(1024 - px, f0, b0, rx, rx, -a, a), (0, 0.1, -1), n, L, 28, c, b, **w)
    # the sides of the neck and of the breast, grey down in short falls
    for s in (1, -1):
        for r, (px, py, dx, dy, n, L, c, b) in enumerate(((540, 508, -30, 44, 5, 40, GREYDK, "body"), (528, 470, -34, 44, 5, 42, GREY, "body"), (520, 434, -38, 40, 5, 42, "#969FA6", "body"), (514, 402, -30, 34, 4, 38, GREY, "body"), (450, 430, -30, 20, 4, 36, GREYDK, "body"))):
            line = [p.d.out(p.at(1024 - (px + dx * t), py + dy * abs(t) * 0.4, 60 * s)) for t in np.linspace(-1, 1, 9)]
            p.fall(F, f"side{'RL'[s < 0]}{r}", line, (0.1 * s, 0.25, -1), n, L, 26, c, b, **w)
    for s, b, px in ((1, "R", 630), (-1, "L", 558)):
        for r, (py, R, n, L, c) in enumerate(((606, 27, 7, 34, GREYDK), (570, 40, 8, 40, GREY), (534, 50, 8, 40, "#9AA3A9"))):
            line = [p.d.out(p.at(1024 - px + r * 4, py, 48 * s) + np.array([s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0.05, -1), n, L, 20, c, f"leg{b}", lift=2 * p.u, ridge=0.16, **w)
    # the cheeks and the crown, down that lies back
    for s, b in ((1, "R"), (-1, "L")):
        F.tier(f"nape{b}", [H.at(s * 58 * math.sqrt(max(0.1, 1 - (z / 90) ** 2)), 42, z) for z in np.linspace(30, -62, 7)], H.way(0.2 * s, 1, -0.7), 5, 36 * p.u, 18 * p.u, GREY, "head", ridge=0.2, flick=0.25, wild=0.4)
        F.tier(f"cheekfall{b}", [H.at(s * 62 * math.sqrt(max(0.1, 1 - (z / 90) ** 2)), 14, z) for z in np.linspace(26, -66, 7)], H.way(0.3 * s, 1, -0.6), 6, 34 * p.u, 16 * p.u, GREYLT, "head", ridge=0.2, flick=0.25, wild=0.4)
    h = p.u
    av.hood(F, H, "crown", ((40, -120, 120, 9, 52 * h, 30 * h, 0.35, 0.3, GREYDK), (12, -110, 110, 9, 56 * h, 30 * h, 0.4, 0.1, BLUE), (-20, -84, 84, 8, 56 * h, 28 * h, 0.45, 0.0, "#75899A"), (-48, -46, 46, 5, 60 * h, 24 * h, 0.45, 0.0, PALE)), (66, 78, 66), flick=0.3, wild=0.5, sharp=0.95, sway=0.14, ridge=0.16)


def crest(p):
    c = lambda a, b, e, h: look([(0, a), (0.5, b), (1, e)], heart=[(0, b), (1, h)], shade=0.2)
    G = [c(GREYDK, GREY, GREYLT, PALE), c(BLUEDK, BLUE, "#5D7584", BLUELT), c(GREY, PALE, PALEHI, PALEHI)]
    wisps(p, "crest", "head", [
        (I((440, 178), (468, 130), (500, 104), (527, 52)), 13, (4, 8), 0), (I((470, 196), (530, 168), (580, 146), (626, 120)), 16, (30, 46), 1), (I((468, 214), (520, 196), (570, 214), (622, 202)), 13, (34, 54), 1),
        (I((452, 186), (500, 156), (520, 130), (548, 122)), 12, (-20, -36), 0), (I((420, 172), (428, 128), (436, 104), (440, 88)), 12, (-10, -14), 2), (I((404, 196), (378, 130), (384, 88), (420, 58)), 8, (14, 26), 0),
        (I((392, 200), (366, 160), (348, 130), (324, 118)), 11, (-16, -30), 0), (I((386, 206), (346, 168), (304, 150), (270, 184)), 9, (10, 22), 0), (I((486, 232), (530, 228), (560, 236), (586, 252)), 13, (10, 2), 1),
        (I((474, 204), (516, 178), (552, 180), (588, 178)), 12, (-34, -56), 1), (I((490, 254), (516, 262), (532, 276), (546, 298)), 12, (-30, -44), 0), (I((492, 250), (520, 252), (540, 262), (560, 284)), 12, (34, 48), 0),
        (I((380, 190), (400, 148), (404, 118), (416, 96)), 12, (28, 34), 2), (I((408, 184), (450, 152), (470, 142), (496, 140)), 12, (24, 30), 2)], G, tilt=8)


def spikes(p):
    """The loose tufts that break the line of its back."""
    c = lambda a, b, e: look([(0, a), (0.6, b), (1, e)], shade=0.18); G = [c(BLUEDK, BLUE, BLUELT), c(GREYDK, GREY, GREYLT)]
    wisps(p, "ruff", "body", [(I((560, 330), (584, 294), (604, 250)), 13, (14, 26), 1), (I((598, 316), (624, 288), (652, 272)), 13, (-14, -24), 0), (I((540, 336), (548, 300), (566, 272)), 12, (-22, -32), 0), (I((640, 336), (674, 320), (706, 308)), 14, (20, 30), 1),
        (I((680, 366), (712, 352), (738, 350)), 13, (-20, -30), 0), (I((690, 378), (732, 398), (768, 428)), 14, (34, 40), 1), (I((716, 430), (748, 448), (770, 480)), 13, (-14, -22), 0)], G, tilt=8, thick=12)


def wing(p):
    dk = dict(shade=0.2)
    Q = [look([(0, DARK), (0.5, c), (1, e)], heart=[(0, DARK), (1, BLUELT)], **dk) for c, e in ((BLUEDK, BLUE), (DARK, "#5C7382"))]
    S = [look([(0, "#646D75"), (0.6, c), (0.9, c), (1, e)], heart=[(0, GREYDK), (1, GREYLT)], **dk) for c, e in (("#929BA2", GREYLT), ("#818A92", "#9FA9AF"))]
    w = Fold(p, I((556, 368))[0], I((772, 588))[0], (80, 96, 100, 88, 62, 34), 84)
    w.pad("wingmass", I((640, 462))[0], (13, 116, 70), GREYDK, off=-8)
    w.row("quill", 8, I((600, 500), (690, 440)), I((622, 524), (668, 556), (712, 576), (752, 590), (780, 584), (778, 548), (766, 508), (752, 470)), 18, Q, 3, step=1.4, shape=FINGER, thick=8)
    w.row("second", 7, I((566, 464), (668, 410)), I((594, 516), (636, 540), (680, 548), (718, 542), (738, 516), (738, 484), (724, 452)), 23, S, 14, step=1.0)
    w.row("covert", 7, I((556, 424), (646, 382)), I((574, 474), (606, 496), (642, 502), (676, 494), (698, 470), (700, 440), (686, 412)), 22, S[::-1], 21, step=1.0)
    w.row("lesser", 6, I((552, 394), (620, 366)), I((560, 434), (584, 450), (614, 454), (642, 444), (658, 422), (654, 396)), 20, S, 27, step=0.7, thick=7, tilt=-3)
    w.pad("shoulder", I((590, 398))[0], (12, 50, 42), "#9AA2A8", off=23, turn=-6)


def tail(p):
    Q = [look([(0, DARK), (0.6, c), (1, e)], shade=0.2) for c, e in ((DARK, BLUEDK), ("#566874", BLUE))]
    wisps(p, "tail", "tail", [(I((676, 540), (690, 596), (706, 646)), 19, (20, 26)), (I((690, 540), (724, 606), (754, 664)), 21, (4, 6)), (I((700, 536), (738, 590), (766, 632)), 20, (-14, -20)), (I((706, 530), (744, 566), (774, 594)), 18, (-28, -38)), (I((668, 546), (676, 590), (690, 626)), 17, (-24, -30))], Q, shape=FINGER, tilt=5, thick=10)


CUT = [(-1.0, -0.42), (-0.5, -0.02), (0.0, 0.32), (0.5, 0.6), (0.94, 0.74), (1.04, 0.1), (0.86, -0.5), (0.46, -0.88), (0.0, -1.0), (-0.5, -0.92), (-0.88, -0.72)]


def starcel(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, 454, 955, 25)
    trunk(p); H = head(p)
    F = Fur(k, 0.0052, 4, seed=121)
    feathers(p, F, H); crest(p); spikes(p); wing(p); tail(p)
    r = (15.5, 22, 14, 16)
    stand(p, "shin", "R", 50, *I((634, 610), (650, 700)), 1024 - 664, r, SHIN, CLAWC, L=92, toe=13, claw=32, plate=SHINDK, turn=2)
    stand(p, "shin", "L", 50, *I((556, 610), (578, 692)), 1024 - 472, r, SHIN, CLAWC, L=92, toe=13, claw=32, plate=SHINDK, turn=-6)
    m.build(k, skin(p, H), voxel=0.0052, smooth=4, band=0.006, wband=0.03)
    E = av.eye_places(k, H, (45, -51, -3), (0.66, -0.74, 0.02))
    eye = av.round_eye([(0, WHITE), (0.6, WHITE), (1, "#AEB8BA")], INK, INK, at=(-0.12, -0.14), size=0.43, glint=((-0.34, 0.14, 0.13),))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (29 * p.u, 25 * p.u), CUT, eye, BLUE, INK, rimwide=1.24, shut=1.0, line=0.18, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    starcel(*args())
