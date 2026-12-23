# Hyaenarch (No. 2262 of our own, grown from Mightyena) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hyaenarch.py -- <the export's Hyaenarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2262-Hyaenarch.jpg) and its three views: Mightyena grown into the head
# of the pack: a spotted hyena, high and massive at the shoulder and falling away to the rump, its head carried low before
# it. Mightyena's black mane has become a crest that rises from a point between the eyes, stands over the shoulders and
# runs down the whole back into a heavy hanging tail, black with plum in it. The coat is slate, barred and blotched in
# black, paler on the breast, dark at the feet; the ears are round and torn at their edges, the muzzle broad and dark
# under a big nose, the eyes Mightyena's red, and a pale scar runs down over one of them.
# Joints: body (0, 0, 0.34), head (0, -0.14, 0.4), ear (0.045, -0.18, 0.5), leg (0.065, -0.12, 0.27), hind (0.065, 0.14, 0.27),
# tail (0, 0.18, 0.35).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, polygon, on_ell, spline, outward, sibling, args

Bird = sibling("glacirune").Bird                    # a loose piece with a colour a point
kir = sibling("kirinine")
surface_of, inlay = kir.surface_of, kir.inlay
spike = sibling("poochyena").spike
lock = sibling("lancerow").lock
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

COAT, PALE, DARK, BAR = "#5D616D", "#807E88", "#383740", "#26252D"
MANE, PLUM, MUZZLE, NOSE, CLAW = "#231E29", "#49334F", "#45434C", "#1D1B22", "#A3A1A4"
EARIN, SCAR, RED, INK = "#554650", "#D9A6A6", "#E23A40", "#121016"

HC, HR = np.array([0, -0.288, 0.39]), np.array([0.102, 0.096, 0.086])               # the head


def add_body(k):
    k.add("chest", ell((0, -0.09, 0.338), (0.13, 0.12, 0.132)), COAT, "body")
    k.add("withers", ell((0, -0.075, 0.415), (0.106, 0.118, 0.09)), COAT, "body")
    k.add("middle", ell((0, 0.03, 0.318), (0.099, 0.16, 0.112), rot=(-10, 0, 0)), COAT, "body")
    k.add("rump", ell((0, 0.125, 0.284), (0.096, 0.09, 0.1)), COAT, "body")
    k.add("neck", tube([(0, -0.09, 0.4), (0, -0.17, 0.4), (0, -0.25, 0.388)], [0.106, 0.1, 0.082], seg=20), COAT, "head")
    # the forelegs: a great shoulder, a thick arm set forward, a broad paw
    k.add("shoulder", ell((0.102, -0.088, 0.34), (0.08, 0.098, 0.116), rot=(8, 0, 0)), COAT, "leg{s}", mirror=True)
    k.add("leg", tube([(0.103, -0.08, 0.27), (0.109, -0.092, 0.19), (0.11, -0.128, 0.11), (0.11, -0.15, 0.045)], [0.06, 0.05, 0.042, 0.043]), COAT, "leg{s}", mirror=True)
    # the hind legs, shorter: a full thigh, the hock thrown back
    k.add("thigh", ell((0.078, 0.125, 0.262), (0.062, 0.09, 0.112), rot=(-12, 0, 0)), COAT, "hind{s}", mirror=True)
    k.add("hind", tube([(0.085, 0.12, 0.21), (0.09, 0.165, 0.145), (0.092, 0.178, 0.105), (0.093, 0.155, 0.042)], [0.056, 0.043, 0.038, 0.038]), COAT, "hind{s}", mirror=True)
    for nm, bone, x, y in (("paw", "leg{s}", 0.111, -0.178), ("hpaw", "hind{s}", 0.094, 0.13)):
        k.add(nm, ell((x, y, 0.03), (0.047, 0.056, 0.031)), COAT, bone, mirror=True)
        for i, dx in enumerate((-0.036, -0.0125, 0.0125, 0.036)):
            t = np.array([x + dx, y - 0.046 + 9 * dx * dx, 0.023])
            k.add(f"{nm}toe{i}", ell(t, (0.0155, 0.027, 0.023)), COAT, bone, mirror=True)
            k.add(f"{nm}claw{i}", spike(t + (0, -0.018, 0.004), (0, -1, -0.5), 0.028, 0.0085, 0.0085), CLAW, bone, fuse=False, mirror=True, surface="shell")
    # dark at the feet, pale on the breast and the belly
    legs = ["leg", "paw", "hind", "hpaw", "thigh", "shoulder"]
    k.paint(lambda P: 1 - smoothstep(0.06, 0.17, P[:, 2]), DARK, on=legs)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.062 - 0.1 * np.clip(0.3 - P[:, 2], 0, 0.1), 0.02) * inside(P[:, 2] - 0.375, 0.03) * inside(P[:, 1] + 0.12, 0.03), PALE, on=["chest", "neck", "withers"])
    k.paint(lambda P: inside(P[:, 2] - 0.243, 0.022) * (P[:, 1] > -0.16) * (P[:, 1] < 0.15), PALE, on=["middle", "chest"])


# the bars and blotches, seen from the side (y back, z up): places along each, and half its width
MARKS = [("leg{s}", ((-0.13, 0.425), (-0.105, 0.375), (-0.115, 0.32)), 0.0135), ("leg{s}", ((-0.085, 0.43), (-0.062, 0.375), (-0.07, 0.3)), 0.0145), ("leg{s}", ((-0.042, 0.4), (-0.03, 0.35), (-0.045, 0.285)), 0.012),
         ("leg{s}", ((-0.142, 0.292), (-0.108, 0.256), (-0.07, 0.24)), 0.0135), ("leg{s}", ((-0.122, 0.24), (-0.1, 0.208), (-0.062, 0.2)), 0.0125), ("leg{s}", ((-0.134, 0.186), (-0.116, 0.156), (-0.085, 0.15)), 0.011),
         ("head", ((-0.175, 0.462), (-0.165, 0.42), (-0.17, 0.365)), 0.0075),
         ("body", ((0.032, 0.392), (0.026, 0.368), (0.03, 0.338)), 0.0095), ("body", ((0.064, 0.376), (0.057, 0.35), (0.063, 0.318)), 0.0115), ("body", ((0.03, 0.308), (0.025, 0.286), (0.032, 0.262)), 0.0085), ("body", ((0.062, 0.29), (0.057, 0.27), (0.064, 0.247)), 0.0095),
         ("hind{s}", ((0.09, 0.352), (0.105, 0.32), (0.092, 0.282)), 0.0135), ("hind{s}", ((0.14, 0.34), (0.152, 0.3), (0.138, 0.262)), 0.0135), ("hind{s}", ((0.185, 0.305), (0.18, 0.268), (0.155, 0.235)), 0.0115),
         ("hind{s}", ((0.075, 0.25), (0.105, 0.225), (0.14, 0.212)), 0.0115), ("hind{s}", ((0.105, 0.186), (0.135, 0.172), (0.17, 0.176)), 0.0095)]


def add_marks(k, tree):
    for i, (bone, pts, w) in enumerate(MARKS):
        L = spline([(*p, 0) for p in pts], n=15)[:, :2]
        q = np.linspace(0.005, 1, 15)
        inlay(k, tree, f"mark{i}", L, np.maximum(w * np.sin(np.pi * q ** 0.85) ** 0.85 * (1.08 + 0.13 * np.sin(11 * q + 1.7 * i)), 0.0012), BAR, bone, thick=0.006)
    # the lips' line, from under the nose back to a corner that turns down
    L = spline([(-0.424, 0.324, 0), (-0.4, 0.321, 0), (-0.37, 0.332, 0), (-0.342, 0.339, 0), (-0.327, 0.33, 0)], n=17)[:, :2]
    inlay(k, tree, "lip", L, np.interp(np.linspace(0, 1, 17), [0, 0.8, 1], [0.0032, 0.0036, 0.0015]), INK, "head", thick=0.005)


# the crest's upper edge without its points, from the brow to the tail, and how far down and to the side its mass goes
TOP = [(-0.36, 0.45), (-0.33, 0.502), (-0.265, 0.548), (-0.17, 0.565), (-0.075, 0.545), (0.02, 0.484), (0.1, 0.416), (0.17, 0.362)]
DEEP, HALF = (0.02, 0.055, 0.085, 0.1, 0.095, 0.075, 0.052, 0.035), (0.022, 0.058, 0.082, 0.088, 0.078, 0.062, 0.047, 0.036)


def strand(b, name, p, d, L, w, up, bone, plum=False, bend=1.0, flick=0.12, thick=0.5, tone=1.0):
    """One lock of the black fur, some forty points: it sinks, swells and lifts to a point; plum along its middle where told. up is out of the fur it lies in."""
    p, d = np.array(p, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up)
    V, F, m = [p - d * w * 0.3], [], 6
    for t, h, g in ((0.0, -0.05, 0.4), (0.2, -0.03 * bend, 0.95), (0.42, -0.01 * bend, 1.0), (0.64, 0.035 * bend, 0.8), (0.84, 0.05 * bend + flick * 0.4, 0.42)):
        c = p + d * L * t + up * L * h
        V += [c + x * w / 2 * g * math.cos(q) + up * w / 2 * g * thick * math.sin(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    V.append(p + d * L + up * L * (0.05 * bend + flick)); V = np.array(V)
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for i in range(4) for j in range(m)]
    F += [[1 + 4 * m + j, 1 + 4 * m + (j + 1) % m, len(V) - 1] for j in range(m)]
    h = np.clip(1 - np.abs((V - p) @ d / L - 0.42) / 0.42, 0, 1)[:, None] * plum
    b.add(name, outward((V, F)), None, bone, tint=srgb(MANE) * tone * (1 - h) + srgb(PLUM) * h, fuse=False)


def add_mane(b):
    line = spline([(0, *p) for p in TOP], n=81)
    q = np.array([np.abs(line - (0, *p)).sum(1).argmin() for p in TOP])
    deep, half = np.interp(np.arange(81), q, DEEP), np.interp(np.arange(81), q, HALF)
    D = np.gradient(line, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    N = np.stack([np.zeros(81), -D[:, 2], D[:, 1]], 1)                      # out of the back
    # the mass: an upright wedge along the spine, in two halves, one that nods with the head
    ang = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    for nm, i0, i1, bone in (("crestfore", 0, 38, "head"), ("cresthind", 30, 81, "body")):
        V = [line[i] - N[i] * deep[i] + np.array([1.0, 0, 0]) * half[i] * math.sin(a) * (1 - 0.3 * math.cos(a)) + N[i] * deep[i] * math.cos(a) for i in range(i0, i1) for a in ang]
        m = i1 - i0
        F = [[i * 16 + j, i * 16 + (j + 1) % 16, i * 16 + 16 + (j + 1) % 16, i * 16 + 16 + j] for i in range(m - 1) for j in range(16)] + [list(range(16))[::-1], [(m - 1) * 16 + j for j in range(16)]]
        b.add(nm, outward((np.array(V), F)), MANE, bone, fuse=False)
    n = 0
    bone = lambda i: "head" if i < 34 else "body"
    X = np.array([1.0, 0, 0])
    # rows from the ridge down both sides, each lock lying back along the crest, only its point clear of the next
    for r, (turn, step, L0, w, rise) in enumerate(((0.0, 4, 0.135, 0.05, 0.8), (0.42, 6, 0.15, 0.054, 0.5), (0.85, 6, 0.155, 0.054, 0.28), (1.35, 6, 0.15, 0.052, -0.16), (1.85, 7, 0.125, 0.048, -0.7))):
        for j, i in enumerate(range((2, 4, 3, 7, 16)[r], 80, step)):
            for s in ((1, -1) if r else ((-1) ** j,)):
                a = turn * s + (0.16 * s if r == 0 else 0.09 * math.sin(2.7 * j + r))
                o = X * math.sin(a) + N[i] * math.cos(a)                     # out of the mass, here
                c = line[i] - N[i] * deep[i] + X * half[i] * math.sin(a) * (1 - 0.3 * math.cos(a)) + N[i] * deep[i] * math.cos(a)
                lift = rise * np.interp(i, [0, 10, 35, 80], [1.0, 0.8, 0.44, 0.1])
                L = L0 * np.interp(i, [0, 8, 22, 50, 80], [0.5, 0.85, 1.12, 1.3, 0.95]) * (1 + 0.17 * math.sin(2.4 * j + 1.9 * r + s))
                d = D[i] + N[i] * (lift + 0.12 * math.sin(4.1 * j + 2 * r)) + X * s * (0.1 + 0.07 * math.sin(3.3 * j)) * (r > 0)
                strand(b, f"tuft{n}", c - o * 0.012 - unit(*d) * L * 0.12, d, L, w, o if r else X * s * 0.3 + N[i], bone(i), plum=(2 * j + r + (s > 0)) % 5 == 1, bend=0.8 + 0.5 * math.sin(j), flick=0.09 + 0.05 * math.sin(3.1 * j + r), tone=1.0 + 0.22 * (j % 2))
                n += 1
    # the point it begins in, between the eyes
    for i, (x, L) in enumerate(((0.0, 0.092), (0.026, 0.066), (-0.026, 0.066))):
        strand(b, f"peak{i}", (x, -0.318, 0.489 - 0.1 * abs(x)), (x * -2.0, -0.8, -0.52), L, 0.05, (0, -0.52, 0.8), "head", plum=i > 0, flick=-0.05, thick=0.6)


def add_tail(b):
    P = [(0, 0.16, 0.34), (0.024, 0.198, 0.322), (0.05, 0.226, 0.262), (0.062, 0.238, 0.19), (0.064, 0.238, 0.118)]
    R0 = [0.042, 0.054, 0.066, 0.062, 0.032]
    b.add("tail", tube(P, R0, seg=18), MANE, "tail")
    L = spline(P, n=41)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 5), R0)
    n = 0
    for r, (i, count, ln) in enumerate(((4, 6, 0.14), (11, 7, 0.15), (18, 7, 0.155), (25, 8, 0.15), (32, 7, 0.13), (37, 4, 0.11))):
        x = unit(*np.cross(T[i], (1, 0, 0.01))); y = np.cross(T[i], x)
        for j in range(count):
            a = 2 * math.pi * (j + 0.5 * (r % 2)) / count + 0.3
            o = x * math.cos(a) + y * math.sin(a)
            strand(b, f"brush{n}", L[i] + o * R[i] * 0.86 - T[i] * 0.025, T[i] + o * (0.05 if i > 24 or i < 5 else 0.09) - np.array([0, 0.12 * max(o[1], 0), 0.1 * (i < 14)]), ln * (1 + 0.15 * math.sin(2.1 * j + r)), 0.056, o, "tail", plum=(j + 2 * r) % 4 == 0, flick=0.03, tone=1 + 0.2 * (j % 2)); n += 1


def torn_ear(c, n, up, r, nicks, seg=56):
    """A round dished ear with nicks torn in its edge: rings from its back over the rim into the bowl. Its shape, and how far in each point is (0 the back, 1 the bowl)."""
    n = unit(*n); up = np.array(up, float); up = unit(*(up - n * (up @ n))); x = np.cross(up, n)
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    o = 1 + 0.1 * np.sin(th)
    for a, deep, wide in nicks:
        o = o - deep * np.exp(-(((th - a + math.pi) % (2 * math.pi) - math.pi) / wide) ** 4)
    V, C = [c - n * r * 0.5], [0.0]
    for g, d, q in ((0.55, -0.42, 0), (0.9, -0.16, 0), (1.0, 0.0, 0), (0.93, 0.08, 0), (0.78, 0.03, 1), (0.45, -0.12, 1)):
        k = 1 + (o - 1) * min(1, g ** 3 * 1.2)
        V += [c + (x * math.cos(t) * 0.94 + up * math.sin(t) * 1.06) * r * g * e + n * r * d for t, e in zip(th, k)]; C += [q] * seg
    V.append(c - n * r * 0.16); C.append(1.0)
    F = [[0, 1 + (j + 1) % seg, 1 + j] for j in range(seg)]
    for i in range(5):
        F += [[1 + i * seg + j, 1 + i * seg + (j + 1) % seg, 1 + (i + 1) * seg + (j + 1) % seg, 1 + (i + 1) * seg + j] for j in range(seg)]
    F += [[1 + 5 * seg + j, 1 + 5 * seg + (j + 1) % seg, len(V) - 1] for j in range(seg)]
    return outward((np.array(V), F)), np.array(C)


def add_head(b):
    k = b.k
    k.add("head", ell(HC, HR), COAT, "head")
    k.add("cheek", ell(HC + (0.052, 0.002, -0.026), (0.057, 0.066, 0.06)), COAT, "head", mirror=True)
    k.add("snout", ell(HC + (0, -0.088, -0.032), (0.06, 0.076, 0.048), rot=(8, 0, 0)), COAT, "head")
    k.add("jaw", ell(HC + (0, -0.076, -0.072), (0.054, 0.07, 0.03)), MUZZLE, "head")
    k.add("bridge", tube([HC + (0, -0.066, 0.034), HC + (0, -0.132, -0.006)], [0.042, 0.032]), COAT, "head")
    # the muzzle dark, up to the eyes' inner corners
    k.paint(lambda P: inside(P[:, 1] - (HC[1] - 0.076 - 0.35 * np.clip(P[:, 2] - HC[2] + 0.02, 0, 1) + 0.25 * np.clip(HC[2] - 0.03 - P[:, 2], 0, 1)), 0.009), MUZZLE, on=["head", "snout", "jaw", "bridge", "cheek"])
    k.add("nose", ell(HC + (0, -0.16, -0.013), (0.0295, 0.02, 0.022), sub=3, deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, "head", fuse=False, surface="shell")
    k.add("noselight", ell(HC + (0.004, -0.173, 0.0), (0.0125, 0.004, 0.0042), sub=2), "#5C5963", "head", fuse=False, surface="shell")
    k.decal(HC + (0, -0.163, -0.046), (0, -1, -0.12), (0.0034, 0.013), INK, eps=0.003, rings=5, segs=24)
    # the ears, round and torn
    (V, F), c = torn_ear(HC + (0.09, 0.028, 0.076), (0.5, -0.86, 0.12), (0.34, 0.1, 1), 0.049, ((0.35, 0.2, 0.13), (-0.2, 0.26, 0.17), (2.0, 0.14, 0.12)))
    b.add("ear", (V, F), None, "ear{s}", tint=np.where(c[:, None] > 0.5, srgb(EARIN), srgb("#4B4A55")), fuse=False, mirror=True)
    k.add("earroot", ell(HC + (0.066, 0.026, 0.044), (0.034, 0.03, 0.032)), COAT, "head", mirror=True)
    for i, (d, L) in enumerate((((0.5, -0.1, 1), 0.045), ((0.15, -0.1, 1), 0.04))):
        k.add(f"earfur{i}", lock(HC + (0.054 + 0.012 * i, -0.012, 0.052), d, L, 0.022, 0.012, up=(0.3, -1, 0.2), flick=0.05), "#7C7F8A", "ear{s}", fuse=False, mirror=True)
    # fur at the cheeks' edge and under the chin
    for i, (x, y, z, d, L) in enumerate(((0.105, 0.01, 0.012, (0.62, 1, 0.0), 0.066), (0.108, 0.006, -0.026, (0.62, 0.9, -0.45), 0.07), (0.09, -0.006, -0.062, (0.5, 0.6, -0.9), 0.066))):
        k.add(f"cheekfur{i}", lock(HC + (x - 0.012, y, z), d, L, 0.042, 0.02, up=(1, -0.2, 0.1), flick=0.12), (COAT, "#6A6D79", COAT)[i], "head", fuse=False, mirror=True)
    # the scar, down over the +X brow and out again under the eye
    S = [(-0.1, 1.0), (0.42, 0.5), (0.02, 0.3), (0.62, -0.35), (0.55, -1.0), (-0.5, -1.0), (-0.42, -0.25), (-0.85, 0.05), (-0.4, 0.45)]
    p, nr = on_ell(HC, HR, unit(0.5, -0.8, 0.56))
    k.decal(p, nr, (0.0088, 0.026), SCAR, up=(0.32, 0, 1), eps=0.0035, outline=polygon(S), rings=8, segs=64)
    k.decal(HC + (0.058, -0.08, -0.034), unit(0.62, -0.78, -0.02), (0.0078, 0.018), SCAR, up=(0.32, 0, 1), eps=0.0035, outline=polygon([(-0.6, 1), (0.75, 1), (0.5, 0.1), (0.1, -1.0), (-0.75, -0.1)]), rings=8, segs=64)


def add_fringes(k):
    # the breast's pale fur, and plumes of the crest's own black behind the elbows; short tufts at wrist and hock
    for i, (x, y, z, L) in enumerate(((0.0, -0.198, 0.315, 0.085), (0.036, -0.19, 0.31, 0.075), (-0.036, -0.19, 0.31, 0.08), (0.018, -0.17, 0.262, 0.07), (-0.02, -0.17, 0.262, 0.065), (0.058, -0.168, 0.3, 0.07), (-0.058, -0.168, 0.3, 0.07))):
        k.add(f"bib{i}", lock((x, y + 0.012, z), (x * 2, 0.32, -1), L, 0.05, 0.026, up=(x * 4, -1, 0), flick=0.14), (PALE, "#737280")[i % 2], "body", fuse=False)
    for i, (dy, z, L, d) in enumerate(((0.0, 0.265, 0.1, (0.12, 0.62, -1)), (0.004, 0.232, 0.088, (0.1, 0.7, -1)), (-0.012, 0.202, 0.07, (0.1, 0.8, -0.9)))):
        k.add(f"elbow{i}", lock((0.108, -0.052 + dy, z), d, L, 0.05, 0.03, up=(0.3, 1, 0.3), flick=0.1), (MANE, "#33283A", MANE)[i], "leg{s}", fuse=False, mirror=True)
    for i, (at, bone, L) in enumerate((((0.092, 0.2, 0.165), "hind{s}", 0.062), ((0.094, 0.206, 0.135), "hind{s}", 0.056), ((0.112, -0.086, 0.125), "leg{s}", 0.055))):
        k.add(f"heel{i}", lock(at, (0.05, 0.62, -1), L, 0.036, 0.024, up=(0, 1, 0.3), flick=0.22), "#454550", bone, fuse=False, mirror=True)


EYE = [(-1.0, -0.42), (-0.5, 0.02), (0.0, 0.36), (0.5, 0.66), (0.95, 0.86), (1.0, 0.3), (0.72, -0.4), (0.25, -0.8), (-0.3, -0.88), (-0.75, -0.72)]


def look(u, v):
    r = np.hypot((u - 0.02) / 0.95, (v + 0.05) / 0.95)
    C = srgb("#F2564E") * np.clip(1 - r, 0, 1)[:, None] + srgb(RED) * np.clip(r, 0, 1)[:, None]
    C[v > 0.26 + 0.5 * u] = srgb("#A81F2C")
    C[np.hypot((u - 0.02) / 0.24, (v + 0.08) / 0.34) < 1] = srgb("#2A0A10")
    C[np.hypot((u + 0.26) / 0.13, (v - 0.02) / 0.15) < 1] = (1, 0.86, 0.84)
    return C


def hyaenarch(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(k)
    add_head(b)
    add_tail(b)
    tree = surface_of(k, 0.0062, 4)
    add_marks(k, tree)
    add_mane(b)
    add_fringes(k)
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.045)

    n = unit(0.5, -0.86, 0.06)
    p = HC + (0.053, -0.08, 0.004)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.027, 0.0195), EYE, look, COAT if state != "Fierce" else INK, INK, rimwide=1.32, shut=0.96, line=0.22, rings=40, segs=128))
    k.export(out)


if __name__ == "__main__":
    hyaenarch(*args())
