# Voltglider (No. 2417 of our own, grown from Pachirisu) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/voltglider.py -- <the export's Voltglider.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2417-Voltglider.jpg) and its three views: Pachirisu grown long and
# light, a flying squirrel. Between wrist and ankle a blue gliding membrane, a bolt of lightning down each edge; tall blue
# ears whose tufts are sparks; a ruff on its breast; dark claws; blue all down its back; and a tail as tall as it is,
# curled over like a wave, whose one blue stripe is two (its female's are shorter: stripes).
# Pachirisu's white, its cheeks and the blue point on its brow are kept.
# Joints: body (0, 0, 0.264), tail (0, 0.07, 0.192), arm (0.07, -0.02, 0.324), head (0, 0, 0.384), ear (0.07, 0, 0.6), leg (0.06, 0, 0.144).
# The export stands 1.05 tall by a tail that rose straight up; the drawing's ears and tail end level, at 0.8 on these joints.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, sheet, srgb, unit, on_ell, spline, smoothstep, tri, outward, inside, boxy, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
lick, lay = sibling("kirinine").lick, sibling("pyreon").lay
mark = sibling("gastromire").mark

WHITE, WHITE2, BLUE, BLUE2, BLUE3 = "#F1F6FA", "#D3DCEA", "#4F8BC6", "#3A6CA4", "#76A9D8"
YELLOW, PALE, NAVY, INK = "#F7E94A", "#FFF9B8", "#343A5C", "#1A2140"

H, HR = np.array([0, -0.05, 0.496]), np.array([0.12, 0.116, 0.104])
TAIL = [(0, 0.065, 0.2), (0.015, 0.155, 0.166), (0.045, 0.25, 0.225), (0.082, 0.288, 0.345), (0.118, 0.256, 0.47), (0.148, 0.254, 0.585), (0.172, 0.322, 0.66), (0.19, 0.402, 0.615), (0.198, 0.42, 0.51)]
TR = [0.05, 0.074, 0.088, 0.095, 0.104, 0.11, 0.106, 0.09, 0.05]
LINE = spline(TAIL, n=121); RAD = np.interp(np.linspace(0, 1, 121), np.linspace(0, 1, 9), TR)
LT = np.gradient(LINE, axis=0); LT /= np.linalg.norm(LT, axis=1, keepdims=True)
LN = np.cross(np.array([1.0, 0, 0]), LT); LN /= np.linalg.norm(LN, axis=1, keepdims=True)              # the way the stripes face: up at the root, ahead, over the curl
LS = np.cross(LT, LN)


def on_tail(t, a, lift=0.0):
    """A place on the tail: t along it, a degrees round from the stripes' side (to its right above nought), and its normal."""
    i = int(round(t * 120)); q = math.radians(a); n = LN[i] * math.cos(q) - LS[i] * math.sin(q)
    return LINE[i] + n * (RAD[i] + lift), n, LT[i]


def add_body(b):
    k = b.k
    k.add("belly", ell((0, 0.0, 0.205), (0.094, 0.086, 0.115)), WHITE, "body")
    k.add("chest", ell((0, -0.005, 0.315), (0.086, 0.078, 0.1)), WHITE, "body")
    k.add("head", ell(H, HR, deform=boxy(2.2)), WHITE, "head")
    k.add("snout", ell((0, -0.146, 0.471), (0.047, 0.034, 0.033)), WHITE, "head")
    # legs bent and set wide, long feet
    k.add("thigh", ell((0.072, 0.004, 0.138), (0.056, 0.072, 0.078), rot=(0, 14, 0)), WHITE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.09, 0.0, 0.11), (0.098, 0.012, 0.062), (0.1, 0.0, 0.032)], [0.045, 0.032, 0.03]), WHITE, "leg{s}", mirror=True)
    k.add("foot", ell((0.106, -0.034, 0.0225), (0.034, 0.064, 0.0225), rot=(0, 0, 14)), WHITE, "leg{s}", mirror=True)
    # arms flung out for the glide, a little forward and down
    k.add("arm", tube([(0.055, -0.01, 0.348), (0.125, -0.03, 0.352), (0.195, -0.052, 0.34), (0.245, -0.066, 0.33)], [0.046, 0.034, 0.027, 0.026]), WHITE, "arm{s}", mirror=True)
    k.add("paw", ell((0.262, -0.072, 0.328), (0.032, 0.026, 0.03)), WHITE, "arm{s}", mirror=True)
    k.add("ear", blade([(0.066, -0.02, 0.56), (0.092, -0.012, 0.622), (0.115, -0.002, 0.69), (0.133, 0.004, 0.742)], [0.042, 0.047, 0.036, 0.013], (-0.35, 1, 0), 0.5), BLUE, "ear{s}", mirror=True)
    k.add("tail", tube(TAIL, TR, seg=26), WHITE, "tail")


def add_paint(b, stripes=1.0):
    k = b.k
    jag = lambda a, s: 0.007 * tri(a * s)
    # the blue: a point on the brow, over the skull and all down the back
    def head(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        brow = np.interp(x, [0, 0.03, 0.055, 0.09, 0.13], [0.53, 0.572, 0.585, 0.575, 0.55])
        return np.maximum(inside(brow - z, 0.003), inside(0.012 + jag(z, 21) - y, 0.003))
    k.paint(head, BLUE, on=["head"])
    k.paint(lambda P: inside(0.022 + jag(P[:, 2], 19) + 0.25 * np.maximum(0.17 - P[:, 2], 0) - P[:, 1], 0.003) * inside(0.115 + jag(P[:, 0], 17) - P[:, 2], 0.003), BLUE, on=["belly", "chest", "thigh"])
    k.paint(lambda P: inside(np.interp(np.abs(P[:, 0]), [0.05, 0.12, 0.2, 0.25], [0.004, -0.024, -0.047, -0.058]) + jag(P[:, 0], 18) - P[:, 1], 0.003) * inside(np.abs(P[:, 0]) - 0.244, 0.003), BLUE, on=["arm", "chest"])
    k.paint(lambda P: 0.55 * np.clip((0.1 - P[:, 2]) / 0.08, 0, 1), WHITE2, on=["belly", "thigh"])
    # the tail's two stripes, from its root over the curl, and its blue end
    def tail(P):
        j = np.concatenate([((P[i:i + 4000, None] - LINE[None]) ** 2).sum(2).argmin(1) for i in range(0, len(P), 4000)]); t = j / 120.0
        q = P - LINE[j]; r = np.linalg.norm(q, axis=1); a = np.degrees(np.arctan2(-(q * LS[j]).sum(1), (q * LN[j]).sum(1)))
        far = r < RAD[j] + 0.03
        wide = 12.5 + 5.0 * smoothstep(0.35, 0.75, t); mid = 27 + 5 * smoothstep(0.2, 0.7, t)
        s = np.maximum(inside(np.abs(a - mid) - wide, 1.6), inside(np.abs(a + mid) - wide, 1.6)) * (t > 0.03) * (t < stripes)
        end = inside(0.9 + 0.035 * tri(a / 60.0) + 0.05 * (np.abs(a) > 110) - t, 0.006)
        return np.maximum(s, end) * far
    k.paint(tail, BLUE, on=["tail"])
    k.paint(lambda P: 0.5 * np.clip((0.13 - P[:, 2]) / 0.05, 0, 1), WHITE2, on=["tail"])


def add_fur(b):
    k = b.k
    # the breast's ruff: rows of locks lying down over one another
    n = 0
    for z, y, row, L in ((0.388, -0.068, (-0.062, -0.032, 0.0, 0.032, 0.062), 0.062), (0.352, -0.075, (-0.046, -0.016, 0.016, 0.046), 0.066), (0.322, -0.077, (-0.022, 0.0, 0.022), 0.07)):
        for x in row:
            lay(k, f"ruff{n}", (x, y + 6.0 * x * x, z), (x * 4, -1, 0.1), (x * 1.6, -0.12, -1), L * 1.1, 0.0215, WHITE if n % 2 else "#E6EDF6", "body", flick=0.16, f=0.55); n += 1
    # tufts behind the cheeks
    for s in (1, -1):
        for i, (dy, z, L, dz) in enumerate(((-0.02, 0.52, 0.045, 0.25), (-0.012, 0.49, 0.055, -0.1), (-0.016, 0.458, 0.052, -0.45), (-0.03, 0.43, 0.04, -0.8))):
            lay(k, f"tuft{i}{s}", (0.112 * s, dy, z), (s, 0.25, 0), (0.5 * s, 0.9, dz), L, 0.0145, WHITE, "head", flick=0.18)
    # the tail's outline: locks along its inner and lower side, lying toward its end
    rows = [(0.14, 176), (0.2, 128), (0.2, -132), (0.25, 178), (0.31, 122), (0.31, -122), (0.36, 176), (0.42, 112), (0.42, -118), (0.47, 180), (0.53, 92), (0.54, -100), (0.64, 82), (0.65, -86), (0.75, 74), (0.76, -78), (0.58, 0), (0.7, 5), (0.8, -4)]
    for i, (t, a) in enumerate(rows):
        p, m, d = on_tail(t, a, -0.004)
        lay(k, f"tailfur{i}", p, m, d, 0.1 + 0.014 * math.sin(i * 1.9), 0.032 if abs(a) > 20 else 0.022, WHITE, "tail", flick=0.24, f=0.45, sunk=0.75)
    # and its end, a brush of blue points, white between the stripes
    for i in range(12):
        a = -165 + 30 * i; p, m, d = on_tail(0.9 + 0.022 * (i % 2), a, -0.006)
        lay(k, f"brush{i}", p, m, d + m * 0.1, 0.105 + 0.02 * (i % 2), 0.031, (BLUE, BLUE2, BLUE)[i % 3] if i != 6 else WHITE, "tail", flick=0.1, f=0.5)
    e, d = LINE[-1], LT[-1]
    for i, (x, y) in enumerate(((0, 0), (0.02, 0.012), (-0.018, 0.016))):
        q = e + LS[-1] * x + LN[-1] * y; k.add(f"tip{i}", lick([q - d * 0.02, q + d * 0.045, q + d * 0.085, q + d * 0.13 + LN[-1] * 0.012], [0.03, 0.036, 0.022, 0.002], LN[-1], 0.6), BLUE2 if i == 0 else BLUE, "tail", fuse=False)


# ==== the membrane =================================================================================================================
def web_at(u, v, lift):
    """The membrane: u from the arm (0) down to the ankle (1), v from the flank (0) to the free edge (1); lift ahead of it."""
    u, v, lift = (np.asarray(q, float) for q in (u, v, lift))
    inner = np.stack([np.interp(u, [0, 0.35, 0.7, 1], [0.055, 0.07, 0.085, 0.098]), np.interp(u, [0, 0.5, 1], [0.012, 0.018, 0.022]), np.interp(u, [0, 1], [0.352, 0.07])], -1)
    outer = np.stack([np.interp(u, [0, 1], [0.258, 0.142]) - 0.012 * np.sin(math.pi * u), np.interp(u, [0, 1], [-0.058, 0.004]), np.interp(u, [0, 1], [0.32, 0.062])], -1)
    P = inner + (outer - inner) * v[..., None]
    P[..., 1] += 0.03 * np.sin(math.pi * v) * np.sin(math.pi * np.clip(u * 0.9 + 0.1, 0, 1))                    # it bellies back in the wind
    return P + np.stack([np.zeros_like(u), -np.ones_like(u), np.zeros_like(u)], -1) * lift[..., None]


BOLT = [(0.04, 0.95), (0.25, 0.965), (0.5, 0.985), (0.47, 0.8), (0.62, 0.87), (0.97, 0.95), (0.64, 0.67), (0.56, 0.52), (0.36, 0.62), (0.39, 0.78), (0.22, 0.85)]


def add_web(b):
    k = b.k; nu, nv = 15, 11
    U, V_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    P = web_at(U, V_, np.zeros_like(U)); V, F = outward(sheet(lambda u, v: P, nu, nv, 0.012))
    m = nu * nv; first = V[:m, 1].mean() < V[m:, 1].mean(); t = V_.ravel()
    front, back = ramp(t, [(0, BLUE2), (0.55, "#4479B2"), (1, "#4F8AC4")]), ramp(t, [(0, BLUE), (1, BLUE3)])
    b.add("web", (V, F), None, "body", tint=np.vstack([front, back] if first else [back, front]), fuse=False, mirror=True, surface="skin")
    for tag, l in (("a", 0.0105), ("b", -0.0065)):                                                  # one on each face
        k.add(f"webbolt{tag}", cutout(web_at, BOLT, l, sunk=0.004, fine=0.09), YELLOW, "body", fuse=False, mirror=True, glow=(0.9, 0.8, 0.1))
    core = [(0.12, 0.93), (0.445, 0.945), (0.435, 0.735), (0.6, 0.815), (0.82, 0.87), (0.615, 0.7), (0.55, 0.59), (0.395, 0.665), (0.415, 0.8), (0.26, 0.88)]
    k.add("webbolthot", cutout(web_at, core, 0.0135, sunk=0.004, fine=0.09), PALE, "body", fuse=False, mirror=True, glow=(1.0, 0.95, 0.5))


def share_web(b, ob, parts):
    """The membrane shared between the arm, the leg and the flank by where each of its points lies, so that it stretches as the arm swings."""
    at = len(b.k.surfaces[b.k.name][0]); g = ob.vertex_groups
    U, V_ = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 31), indexing="ij"); G = web_at(U, V_, np.zeros_like(U)).reshape(-1, 3); uu, vv = U.ravel(), V_.ravel()
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith("web"):
            s = p["name"][-1]; Q = p["V"] * ((1, 1, 1) if s == "R" else (-1, 1, 1)); j = ((Q[:, None] - G[None]) ** 2).sum(2).argmin(1); u, v = uu[j], vv[j]
            arm = (1 - u) ** 1.4 * np.clip(v / (0.05 + 1.1 * u), 0, 1); leg = np.clip((u - 0.55) / 0.45, 0, 1) ** 1.5 * np.clip(v + 0.3, 0, 1); leg = np.minimum(leg, 1 - arm)
            g["body"].remove(list(range(at, at + n)))
            for i in range(n):
                for name, w in ((f"arm{s}", arm[i]), (f"leg{s}", leg[i]), ("body", 1 - arm[i] - leg[i])):
                    if w > 0.01:
                        g[name].add([at + i], float(w), "REPLACE")
        at += n


def add_details(b, tree):
    k = b.k
    # hands and feet: dark claws, a blue pad in each palm
    for i, (dx, dz) in enumerate(((0.004, 0.027), (0.02, 0.014), (0.024, -0.004), (0.014, -0.02))):
        o = np.array([0.264 + dx * 0.9, -0.076, 0.33 + dz * 0.95]); d = unit(dx * 1.1 + 0.012, -0.012, dz)
        k.add(f"claw{i}", lick([o - d * 0.006, o + d * 0.015, o + d * 0.034 + (0, -0.004, -0.006)], [0.0125, 0.0115, 0.0015], (0, 1, 0), 0.9), NAVY, "arm{s}", fuse=False, mirror=True, surface="shell")
    mark(b, tree, "pad", (0.262, -0.1, 0.326), (0.0, -1, 0), 0.015, "arm{s}", BLUE2, mirror=True)
    for i, a in enumerate((-10, 14, 38)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([0.104, -0.036, 0.022]) + d * 0.052
        k.add(f"toe{i}", lick([o - d * 0.008, o + d * 0.014 + (0, 0, 0.004), o + d * 0.036 + (0, 0, -0.014)], [0.0145, 0.0135, 0.002], (0, 0, 1), 0.95), NAVY, "leg{s}", fuse=False, mirror=True, surface="shell")
    # ears: pale within, and a crown of sparks at the tip
    k.add("earin", blade([(0.0735, -0.043, 0.578), (0.095, -0.036, 0.625), (0.111, -0.023, 0.67), (0.12, -0.014, 0.7)], [0.019, 0.026, 0.017, 0.004], (-0.35, 1, 0), 0.35), WHITE2, "ear{s}", fuse=False, mirror=True)
    for i, (dx, L, z) in enumerate(((0.3, 0.092, 0.0), (-0.12, 0.07, -0.01), (0.75, 0.062, -0.012), (-0.5, 0.045, -0.024))):
        o = np.array([0.133, 0.004, 0.728 + z]); d = unit(dx, 0.05, 1)
        k.add(f"spark{i}", lick([o - d * 0.012, o + d * L * 0.35, o + d * L * 0.7, o + d * L], [0.0135, 0.0165, 0.0095, 0.001], (-0.35, 1, 0), 0.75), YELLOW, "ear{s}", fuse=False, mirror=True, glow=(0.9, 0.8, 0.1))
    # cheeks: Pachirisu's yellow, ringed with blue
    p, n = on_ell(H, HR, (0.86, -0.6, -0.26))
    for name, r, c, l in (("cheekring", 0.036, BLUE, 0.0018), ("cheek", 0.0255, YELLOW, 0.0034)):
        mark(b, tree, name, p, (0.82, -0.62, -0.12), r, "head", c, mirror=True, lift=l)
    # the face: a dab of blue over each eye, a small nose, a smile
    p, n = on_ell(H, HR, (0.37, -0.9, 0.62)); mark(b, tree, "dab", p, n, 0.0115, "head", BLUE, mirror=True, squash=1.35)
    k.add("nose", ell((0, -0.178, 0.483), (0.0125, 0.008, 0.009), sub=3), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        P = []
        for x, z in ((0.0, 0.4625), (0.012, 0.4565), (0.025, 0.4565), (0.037, 0.4635)):
            h = tree.ray_cast(Vector((x * s, -0.6, z)), Vector((0, 1, 0))); P.append(np.array(h[0]) + (0, -0.001, 0))
        k.add(f"smile{s}", tube(P, [0.0032, 0.0036, 0.0036, 0.0022], seg=6, per=3), INK, "head", fuse=False)


def add_eyes(b):
    k = b.k; places = []; p, n = on_ell(H, HR, (0.5, -0.88, 0.1))
    for s in (1, -1):
        q = p * (s, 1, 1); m = unit(n[0] * s * 0.95, n[1], n[2] * 0.4); places.append((steady(k, q, m, reach=0.0026), m))
    navy, blue, white = srgb("#141A38"), srgb("#36589C"), np.array([1.0, 1.0, 1.0])
    def look(u, v):
        c = np.tile(navy, (len(u), 1))
        c[(u / 0.66) ** 2 + ((v + 0.5) / 0.36) ** 2 < 1] = blue
        c[((u + 0.2) / 0.36) ** 2 + ((v - 0.4) / 0.32) ** 2 < 1] = white
        c[((u - 0.34) / 0.17) ** 2 + ((v + 0.36) / 0.17) ** 2 < 1] = white
        return c
    oval = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def one(state):
        shape = [(u, min(v, 0.25 + 0.5 * u)) for u, v in oval] if state == "Fierce" else oval
        lay_eyes(k, "Open" if state == "Fierce" else state, places, (0.0245, 0.0295), shape, look, WHITE, INK, rimwide=0.96, line=0.2)
    k.eye_states(one)


def voltglider(src, out, stripes=1.0):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_paint(b, stripes); tree = b.skin(0.0066, smooth=4)
    add_fur(b); add_details(b, tree); add_web(b)
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0066, smooth=4, band=0.005, wband=0.045)
    share_web(b, ob, parts)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    voltglider(*args())
