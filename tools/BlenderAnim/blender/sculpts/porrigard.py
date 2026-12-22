# Porrigard (No. 2083 of our own, grown from Farfetch'd) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/porrigard.py -- <the export's Porrigard.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2083-Porrigard.jpg): Farfetch'd grown tall and lean and taken holy
# orders: a small stern head on a long neck, its flat yellow bill set level, bushy grey brows drawn down over its eyes, a
# crest swept off the back of its crown; a cape of white feathers with a standing collar, short over the arm that holds
# the staff and long over the other wing, open on a buff breast; and the leek, grown into a staff taller than its bearer,
# a pale stalk greening up to a great sheaf of leaves. The staff stays in the wing Farfetch'd holds its leek in.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, slab, srgb, inside, smoothstep, tri, unit, polygon, eye_look, on_ell, outward, sibling, args

lick = sibling("kirinine").lick

HEAD, MASK, TAN, BUFF, PALE, DARK = "#B3A37C", "#8C7C5C", "#B08E64", "#DCC695", "#EADBB4", "#86704F"
WHITE, FOLD, SHADOW = "#F4F1EA", "#DDD7CE", "#C4BCB2"
BILL, LOWBILL, SEAM, LEG, FOOT, CLAW = "#EFB94E", "#D3932F", "#8A5A20", "#D2943A", "#E3AC4C", "#8C6A3A"
BROW, BROW2, INK, IRIS = "#9A9A98", "#7C7C7E", "#2A201A", "#4A3A2C"
STALK, STALK2, GREEN, GREEN2, LEAF, LEAF2, LEAF3 = "#F0EEDC", "#DDE6BE", "#BDD48E", "#8DB266", "#5B8A48", "#456F3C", "#7DA65C"

H, HR = np.array([0, -0.045, 0.745]), np.array([0.08, 0.086, 0.08])                    # the head
FIST = np.array([-0.232, -0.17, 0.45])                                                     # the hand on the staff
FOOT_OF, TOP_OF = np.array([-0.19, -0.168, 0.037]), np.array([-0.282, -0.178, 0.7])     # the staff, from its bulb to where its leaves part


ROOT, BIG = H + (0, 0.02, -0.075), 1.13                                                 # the head's growth about the top of the neck


def grown(p):
    """A place on the head as it is laid out, on the grown head."""
    return ROOT + (np.asarray(p, float) - ROOT) * BIG


def feather(k, name, b, d, L, w, nrm, colour, bone, f=0.36, flick=0.05, shape=(0.55, 0.95, 1.0, 0.82, 0.05)):
    """A broad feather from b along d, flat to nrm, its end rounded to a point that lifts a little."""
    b, d, n = np.array(b, float), unit(*d), unit(*nrm)
    P = [b + d * L * t + n * L * h for t, h in ((0, 0), (0.3, 0.0), (0.62, 0.0), (0.88, flick * 0.4), (1.0, flick))]
    k.add(name, lick(P, [w * g for g in shape], n, f), colour, bone, fuse=False)


def add_body(k):
    k.add("trunk", tube([(0, -0.02, 0.585), (0, -0.028, 0.48), (0, -0.01, 0.36), (0, 0.02, 0.275), (0, 0.035, 0.24)], [0.078, 0.116, 0.134, 0.118, 0.085], seg=24), TAN, "body")
    k.add("neck", tube([(0, -0.012, 0.56), (0, -0.022, 0.64), (0, -0.035, 0.72)], [0.064, 0.05, 0.051]), HEAD, "head")
    k.add("thigh", tube([(0.06, 0.012, 0.275), (0.068, 0.006, 0.205)], [0.062, 0.043]), TAN, "leg{s}", mirror=True)
    # the breast buff, paler above, its lower edge a fringe of feathers' points
    def front(P):
        return np.arctan2(P[:, 0], -(P[:, 1] - 0.03))
    k.paint(lambda P: inside(np.abs(front(P)) - 1.05, 0.02) * inside(0.352 + 0.014 * tri(front(P) * 3.2) - P[:, 2], 0.004) * inside(P[:, 2] - 0.6, 0.01), BUFF, on=["trunk"])
    k.paint(lambda P: inside(np.abs(front(P)) - 0.62, 0.004) * inside(0.445 + 0.016 * tri(front(P) * 3.8 + 0.2) + 0.03 * np.abs(front(P)) - P[:, 2], 0.004) * inside(P[:, 2] - 0.6, 0.01), PALE, on=["trunk"])
    for i in range(7):                                                      # the thighs' fringe
        a = 2 * math.pi * i / 7
        for s, side in ((1, "R"), (-1, "L")):
            o = np.array([math.sin(a), -math.cos(a), 0])
            feather(k, f"fringe{side}{i}", np.array([0.068 * s, 0.006, 0.215]) + o * 0.031, o * 0.15 + (0, 0, -1), 0.052, 0.018, o, TAN, f"leg{side}", f=0.55)

    # legs and broad webbed feet
    for s, side in ((1, "R"), (-1, "L")):
        bone, x = f"leg{side}", 0.07 * s
        k.add(f"shin{side}", outward(tube([(x, 0.0, 0.205), (x * 1.13, 0.024, 0.115), (x * 1.3, 0.0, 0.035)], [0.021, 0.0185, 0.021], seg=12, per=4)), LEG, bone, fuse=False, surface="scales")
        k.add(f"heel{side}", outward(tube([(x * 1.3, 0.006, 0.022), (x * 1.28, 0.043, 0.014)], [0.016, 0.009], seg=10, per=3)), FOOT, bone, fuse=False, surface="scales")
        a0, tips = math.radians(17) * s, []
        root = np.array([x * 1.3, 0.0, 0.02])
        for i, a in enumerate((-31, 0, 31)):
            q = math.radians(a) + a0
            d = np.array([math.sin(q), -math.cos(q), 0]); L = 0.125 if a == 0 else 0.115
            t = root + d * L; t[2] = 0.013
            tips.append(t)
            k.add(f"toe{side}{i}", outward(tube([root + (0, 0, 0.006), root + d * L * 0.5 + (0, 0, 0.004), t], [0.0195, 0.0155, 0.0125], seg=10, per=4)), FOOT, bone, fuse=False, surface="scales")
            k.add(f"nail{side}{i}", outward(tube([t + d * 0.004, t + d * 0.022 + (0, 0, -0.005)], [0.0095, 0.002], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")
        rim = [root + (0, 0.012, 0), tips[0], (tips[0] + tips[1]) / 2 * 0.84 + root * 0.16, tips[1], (tips[1] + tips[2]) / 2 * 0.84 + root * 0.16, tips[2]]
        k.add(f"web{side}", slab([(p[0], p[1]) for p in rim], (0, 0, 0.011), (1, 0, 0), (0, 1, 0), 0.016), "#D99C3E", bone, fuse=False, surface="scales")

    # the tail: a fan of brown feathers, low behind and a little out to the right
    for i, (x, dz, L) in enumerate(((-0.055, -0.5, 0.17), (0.06, -0.5, 0.185), (-0.028, -0.42, 0.2), (0.034, -0.42, 0.21), (0.004, -0.34, 0.215))):
        feather(k, f"tail{i}", (x * 0.8, 0.105, 0.285), (x * 4.2 + 0.22, 1, dz), L, 0.037, (0, 0.45, 1), DARK if i % 2 else "#96805C", "tail", f=0.4)


def add_cape(k):
    AX = np.array([0, 0.008, 0])
    def around(a, z, out_=0.0):
        """A place on the cape: a degrees round from the front toward +X, at the height z."""
        r = np.interp(z, [0.2, 0.32, 0.42, 0.5, 0.56, 0.61], [0.182, 0.178, 0.165, 0.142, 0.105, 0.072]) + out_
        t = math.radians(a)
        return AX + np.array([r * math.sin(t) * 1.02, -r * math.cos(t) * 0.95, z]), unit(math.sin(t), -math.cos(t), 0.25)
    # the cloth under the feathers: over the shoulders and down the back
    k.add("cape", ell((0, 0.02, 0.5), (0.138, 0.118, 0.092)), WHITE, "body")
    k.add("yoke", ell((0, 0.0, 0.56), (0.092, 0.088, 0.045)), WHITE, "body")
    k.add("capeback", ell((0.012, 0.06, 0.42), (0.135, 0.092, 0.15)), WHITE, "body")
    # open before on the breast
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.02 - 0.5 * np.clip(0.575 - P[:, 2], 0, 1), 0.003) * (P[:, 1] < -0.03) * inside(P[:, 2] - 0.575, 0.003), PALE, on=["cape", "capeback", "yoke"])
    # rows of feathers, the longest first: over the right wing and behind they reach the tail, over the staff's arm they stop
    ROWS = [(0.4, 0.235, 0.041, ((62, WHITE), (80, FOLD), (98, WHITE), (116, FOLD), (134, WHITE))),
            (0.43, 0.165, 0.038, ((44, WHITE), (64, FOLD), (84, WHITE), (104, WHITE), (124, FOLD), (146, WHITE), (168, FOLD), (190, WHITE), (212, FOLD), (234, WHITE))),
            (0.5, 0.135, 0.036, ((36, WHITE), (54, WHITE), (73, FOLD), (92, WHITE), (112, WHITE), (132, FOLD), (152, WHITE), (173, WHITE), (194, FOLD), (215, WHITE), (236, WHITE), (257, FOLD))),
            (0.555, 0.105, 0.034, ((24, WHITE), (43, FOLD), (62, WHITE), (82, WHITE), (103, FOLD), (124, WHITE), (146, WHITE), (168, FOLD), (190, WHITE), (212, WHITE), (234, FOLD), (256, WHITE), (277, WHITE), (298, FOLD), (318, WHITE), (336, WHITE)))]
    for r, (z, L, w, places) in enumerate(ROWS):
        for i, (a, c) in enumerate(places):
            p, n = around(a, z, 0.004 + 0.004 * (i % 2) + 0.004 * r)
            q, _ = around(a + (4 if a < 180 else -4), z - L * 0.95, 0.012 + 0.004 * r)
            LL = L * (1 + 0.07 * ((i * 7) % 3 - 1))
            if r == 0:
                q = q + (0.01, 0.035, 0)                       # the long ones trail behind
            bone = "wingR" if 40 <= a <= 118 and r < 3 else "body"
            feather(k, f"plume{r}_{i}", p, q - p, LL, w, n, c, bone, flick=0.06)
    # the collar, stood up and turned out, open at the throat, and the cape's two edges falling away from there
    def stand(u, v):
        t = np.radians(28 + 304 * u)
        back = smoothstep(-1.0, 0.5, -np.cos(t))
        r = 0.07 + 0.026 * v ** 1.6
        return np.stack([r * np.sin(t), -0.01 - r * np.cos(t) * 1.02, 0.578 + (0.042 + 0.036 * back) * v], -1)
    k.add("collar", outward(sheet(stand, 49, 7, 0.017)), WHITE, "body", fuse=False)
    lip = [stand(np.array(u), np.array(1.0)) for u in np.linspace(0, 1, 17)]
    k.add("collarlip", outward(tube(lip, [0.008] + [0.0105] * 15 + [0.008], seg=8, per=3)), WHITE, "body", fuse=False)
    for s in (1, -1):
        L = [(0.004 * s, -0.093, 0.592), (0.04 * s, -0.112, 0.553), (0.082 * s, -0.122, 0.498), (0.113 * s, -0.112, 0.44)]
        k.add(f"edge{s}", lick(L, [0.018, 0.03, 0.03, 0.004], (0.45 * s, -1, 0.2), 0.45), WHITE, "body", fuse=False)


def add_arm(k):
    k.add("arm", tube([(-0.1, -0.03, 0.485), (-0.165, -0.085, 0.455), (-0.215, -0.14, 0.452)], [0.05, 0.043, 0.038]), TAN, "wingL")
    k.add("fist", ell(FIST + (0.008, 0.01, 0), (0.047, 0.047, 0.05)), HEAD, "wingL")
    # feathers let down from the forearm
    for i, (t, L) in enumerate(((0.1, 0.12), (0.36, 0.125), (0.62, 0.11), (0.88, 0.085))):
        p = np.array([-0.115, -0.035, 0.45]) * (1 - t) + np.array([-0.205, -0.115, 0.43]) * t
        feather(k, f"sleeve{i}", p + (0, 0, 0.005), (0.06, 0.12, -1), L, 0.04, (0.72, -0.69, 0), TAN if i % 2 == 0 else "#9C7C54", "wingL", f=0.32)


def add_staff(k):
    d = unit(*(TOP_OF - FOOT_OF)); L = np.linalg.norm(TOP_OF - FOOT_OF)
    at = lambda t: FOOT_OF + d * L * t
    r = lambda t: float(np.interp(t, [0, 0.05, 0.2, 0.7, 0.9, 1.0], [0.036, 0.0385, 0.0335, 0.031, 0.033, 0.036]))
    t = np.linspace(0, 1, 9)
    k.add("stalk", tube([at(q) for q in t], [r(q) for q in t], seg=20, per=3), STALK, "wingL", surface="leaf")
    for c, a, b in ((STALK2, 0.3, 0.55), (GREEN, 0.58, 0.8), (GREEN2, 0.8, 1.0)):                  # it greens toward its top
        k.paint(lambda P, a=a, b=b: smoothstep(a, b, (P - FOOT_OF) @ d / L), c, on=["stalk"])
    # the fingers closed round it, and a thumb over them
    side = unit(*np.cross(d, (0, -1.0, 0)))
    side = side if side[0] > 0 else -side
    face = unit(*np.cross(side, d)); face = face if face[1] < 0 else -face
    tf = (FIST - FOOT_OF) @ d / L
    for i, dz in enumerate((-0.034, -0.0, 0.034)):
        c = at(tf + dz / L)
        P = [c + side * 0.044 + face * 0.0, c + side * 0.034 + face * 0.034, c - side * 0.004 + face * 0.048, c - side * 0.038 + face * 0.026]
        k.add(f"finger{i}", outward(tube(P, [0.02, 0.0205, 0.02, 0.013], seg=10, per=4)), HEAD, "wingL", fuse=False)
    c = at(tf + 0.052 / L)
    k.add("thumb", outward(tube([c + side * 0.05 + face * 0.012 - d * 0.02, c + side * 0.028 + face * 0.046, c + side * 0.004 + face * 0.056 + d * 0.018], [0.019, 0.018, 0.009], seg=10, per=4)), HEAD, "wingL", fuse=False)
    # the sheaf: straps that rise together, part, and bend over at their ends
    rs = np.random.RandomState(2083)
    base = at(0.97)
    n = 17
    for i in range(n):
        a = 2.399963 * i + 0.6
        far = math.sqrt((i + 0.5) / n)
        o = side * math.cos(a) + face * math.sin(a) * 0.85
        rise, reach = 0.285 - 0.115 * far + rs.uniform(-0.012, 0.012), 0.02 + 0.125 * far
        drop = 0.0 if far < 0.35 else 0.075 * far + rs.uniform(-0.01, 0.02)
        P = [base - d * 0.05 + o * 0.012, base + d * rise * 0.42 + o * reach * 0.26, base + d * rise * 0.82 + o * reach * 0.62, base + d * rise + o * reach * (0.92 if drop else 0.8)]
        P.append(base + d * (rise - drop + (0.05 if not drop else 0)) + o * (reach * 1.22))
        w = 0.0215
        k.add(f"leaf{i}", lick(P, [w * 0.8, w * 0.95, w, w * 0.72, 0.002], o + d * 0.2, 0.5), (LEAF, LEAF2, LEAF3)[i % 3], "wingL", fuse=False, surface="leaf")


def add_head(k):
    k.add("head", ell(H, HR), HEAD, "head")
    k.add("cheek", ell(H + (0, -0.03, -0.028), (0.066, 0.06, 0.05)), HEAD, "head")
    # the bill: broad and flat, a ridge between the nostrils, its tip rounded, a narrow lower half
    def bill(V):
        V = V.copy(); t = -V[:, 1]
        V[:, 0] *= 0.72 + 0.36 * smoothstep(-0.2, 0.6, t)
        V[:, 2] = V[:, 2] * (1.35 - 0.75 * smoothstep(-0.7, 0.5, t)) + 0.35 * np.clip(-t, 0, 1) ** 1.5 + 0.22 * np.clip(t - 0.4, 0, 1)
        return V
    c = H + (0, -0.135, -0.034)
    k.add("bill", outward(ell(c, (0.054, 0.095, 0.0245), rot=(6, 0, 0), deform=bill, sub=3)), BILL, "head", fuse=False, surface="shell")
    k.add("lowbill", outward(ell(c + (0, 0.012, -0.0155), (0.047, 0.084, 0.0165), rot=(6, 0, 0), deform=bill, sub=3)), LOWBILL, "head", fuse=False, surface="shell")
    k.add("nostril", ell(c + (0.0155, 0.0, 0.0215), (0.0045, 0.0105, 0.004), rot=(14, 0, -8), sub=2), SEAM, "head", fuse=False, mirror=True, surface="shell")
    # the crest, swept up off the back of the crown
    for i, (x, y, z, d, L, r) in enumerate(((0.0, 0.02, 0.062, (0.05, 0.75, 1), 0.115, 0.025), (0.026, 0.035, 0.05, (0.32, 1, 0.72), 0.1, 0.022), (-0.026, 0.035, 0.05, (-0.32, 1, 0.72), 0.1, 0.022), (0.0, -0.012, 0.068, (0.0, 0.8, 0.9), 0.072, 0.021),
                                            (0.022, 0.06, 0.024, (0.22, 1, 0.25), 0.075, 0.021), (-0.022, 0.06, 0.024, (-0.22, 1, 0.25), 0.075, 0.021))):
        b, d = H + (x, y, z), unit(*d)
        up = np.array([0, 0, 1.0])
        k.add(f"crest{i}", lick([b - d * 0.012, b + d * L * 0.4, b + d * L * 0.78 + up * L * 0.05, b + d * L + up * L * 0.2], [r * 0.9, r, r * 0.62, 0.002], (1, 0, 0.1), 0.75), HEAD if i % 2 == 0 else "#9F8F6A", "head", fuse=False)
    # the brows: bushy, grey, drawn down hard to the bill, their outer ends flying up in tufts
    for i, (p, r, c) in enumerate(((((0.013, -0.083, 0.026), (0.036, -0.077, 0.038), (0.063, -0.05, 0.054), (0.092, -0.022, 0.078)), 0.0165, BROW), (((0.03, -0.083, 0.024), (0.053, -0.066, 0.036), (0.077, -0.036, 0.048), (0.1, -0.008, 0.055)), 0.0135, BROW2),
                                   (((0.03, -0.074, 0.044), (0.052, -0.055, 0.06), (0.07, -0.032, 0.082)), 0.0125, BROW))):
        k.add(f"brow{i}", lick([H + q for q in p], [r * g for g in ((0.6, 1.0, 0.95, 0.06) if len(p) == 4 else (0.8, 1.0, 0.08))], (0.5, -0.8, 0.2), 0.8), c, "head", fuse=False, mirror=True)


def porrigard(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_cape(k)
    add_arm(k)
    add_staff(k)
    add_head(k)
    for p in k.parts:
        if p["bone"] == "head" and p["name"] != "neck":
            p["V"] = grown(p["V"])
    m = grown(H + (0.04, 0, 0.02))
    k.paint(lambda P: inside(np.hypot((np.abs(P[:, 0]) - m[0]) / 0.056, (P[:, 2] - m[2]) / 0.034) - 1, 0.12) * (P[:, 1] < H[1] - 0.02), MASK, on=["head", "cheek"])
    # the neck's own colour within the collar, and white wherever the cape lies round its foot
    k.paint(lambda P: inside(0.572 - P[:, 2], 0.004), HEAD, on=["trunk", "neck"])
    k.paint(lambda P: inside(0.5 - P[:, 2], 0.01) * inside(P[:, 2] - 0.592, 0.003) * inside(0.012 + 0.5 * np.clip(0.575 - P[:, 2], 0, 1) - np.where(P[:, 1] < -0.02, np.abs(P[:, 0]), 1.0), 0.003), WHITE,
            on=["trunk", "neck", "yoke", "cape", "capeback"])
    k.build(voxel=0.0078, smooth=4, band=0.006, wband=0.045)

    # --- the eyes: white, a dark iris, cut by the brow, a line round them ---------------------------------------------------------
    CI, CW, CR, CB = srgb(INK), srgb("#FFFFFF"), srgb(IRIS), srgb("#120C0A")
    ALMOND = [(-1.0, -0.42), (-0.5, 0.2), (0.05, 0.55), (0.55, 0.78), (1.0, 0.7), (0.92, 0.0), (0.5, -0.66), (-0.1, -0.88), (-0.7, -0.82)]
    de = unit(0.6, -0.79, 0.1)
    E = grown(on_ell(H, HR, (0.58, -0.8, 0.12))[0])
    def eye(u, v):
        c = np.tile(CW, (len(u), 1))
        c[np.hypot((u + 0.08) / 0.46, (v + 0.02) / 0.62) < 1] = CR
        c[np.hypot((u + 0.08) / 0.27, (v + 0.02) / 0.38) < 1] = CB
        c[np.hypot((u + 0.24) / 0.14, (v - 0.2) / 0.16) < 1] = (1, 1, 1)
        return c
    def eyes(state):
        shown = state in ("Open", "Fierce")
        if shown:
            k.decal(E, de, (0.0395, 0.0375), CI, eps=0.0035, rings=8, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        k.decal(E, de, (0.0325, 0.03) if shown else (0.0385, 0.0365), eye_look(state, eye, srgb(MASK), CI, line=0.18), eps=0.0052, rings=20, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    porrigard(*args())
