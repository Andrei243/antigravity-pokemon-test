# Chinchillux (No. 2573 of our own, grown from Cinccino) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chinchillux.py -- <the export's Chinchillux.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2573-Chinchillux.jpg): Cinccino grown round and grand: a soft grey
# body with a cream front, white paws and a cream muzzle; great cupped ears, each with a rose plume streaming from its
# tip; Cinccino's scarf grown into a stole of white and cream fur, rolled round the neck, crossed at the breast, thrown
# over both shoulders and trailing on the ground behind it to end in wisps; and a tail that rises grey and turns into a
# pale plume that shines. Everything is measured in the model's own height.
# `swath` (a long soft band of fur with its own colours across it), `edge` (locks along its two sides) and `plume` (a
# brush of locks along a curve) are used by other scripts of its lot through sibling("chinchillux").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
so = sibling("somnarna")
tips = sibling("remedino").tips

GREY, SHADE, LIGHT, CREAM, CREAM2, PAW = "#C2BCB6", "#A29B99", "#D2CDC5", "#F6ECD2", "#E6D6B4", "#F8F6F2"
WHITE, FOLD, UNDER, ROSE, LINING, INK = "#F8F5EF", "#EBD6B2", "#DACABF", "#F4C0CB", "#D9AFAB", "#33262A"
H, HR = np.array([0, -0.03, 0.668]), np.array([0.158, 0.152, 0.138])


# --- long soft things ------------------------------------------------------------------------------------------------
def swath(P, W, thick, faces, n=44, seg=18, fold=0.25):
    """
    A band of fur along the curve through P: W half its width at each point, thick half its thickness, faces the way its
    outer side looks at each point (interpolated); a soft groove runs down its middle. Returns the shape and, for each of
    its points, where along it (0..1), where across (-1..1) and how far on its outer side (-1..1); and its line, sides and
    outer directions for locks to be set on.
    """
    L = spline(P, n=n); t = np.linspace(0, 1, n); q = np.linspace(0, 1, len(faces))
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    B = np.stack([np.interp(t, q, np.array(faces, float)[:, i]) for i in range(3)], 1); B -= T * (B * T).sum(1)[:, None]; B /= np.linalg.norm(B, axis=1, keepdims=True)
    A = np.cross(B, T); w = np.interp(t, np.linspace(0, 1, len(W)), W); h = np.interp(t, np.linspace(0, 1, len(np.atleast_1d(thick))), np.atleast_1d(thick)) * np.minimum(1, w / max(w.max() * 0.4, 1e-6))
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(a), np.sin(a)
    r = s * (1 - fold * np.exp(-(c / 0.3) ** 2))
    V = (L[:, None] + A[:, None] * (w[:, None] * c[None])[..., None] + B[:, None] * (h[:, None] * r[None])[..., None]).reshape(-1, 3)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    return outward((V, F)), np.repeat(t, seg), np.tile(c, n), np.tile(s, n), (L, T, A, B, w)


def edge(b, name, line, at, length, colour, bone, lean=0.45, w=0.022, sides=(1, -1), lift=0.12):
    """Locks along the two sides of a swath, lying down it and standing out by lean at their points."""
    L, T, A, B, W = line; m = len(L) - 1
    for i, t in enumerate(at):
        for g in sides:
            j = int(round(t * m)); l = length * (1 + 0.2 * math.sin(i * 2.4 + g)); p = L[j] + A[j] * W[j] * 0.8 * g; d = unit(*(T[j] + A[j] * g * lean + B[j] * lift))
            V, F = lick([p - d * l * 0.3, p + d * l * 0.2, p + d * l * 0.62, p + d * l + A[j] * g * l * 0.14], [w * 0.8, w, w * 0.62, 0.0015], B[j], 0.6)
            b.add(f"{name}{i}{'a' if g > 0 else 'b'}", (V, F), colour, bone, fuse=False)


def plume(b, name, P, R, bone, tone, rows, length, w, glow=None, core=(0, 1), lean=0.32, droop=0.0):
    """A brush: a core along the curve through P, R its radius at each point, and locks laid along it in rings, the later
    over the earlier. rows: (where along, how many round, its turn); tone(t, k, up): the colours at places t along the
    whole, k along a lock and up its height round the core."""
    L = spline(P, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(R)), R)
    if core:
        i0, i1 = (int(q * 79) for q in core); V, F = tube(L[i0:i1 + 1:3], r[i0:i1 + 1:3], seg=30, per=2); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); s = np.cross(T[j], (0.2, 1, 0.1)); s /= np.linalg.norm(s, axis=1, keepdims=True)
        a = np.arctan2(((V - L[j]) * np.cross(T[j], s)).sum(1), ((V - L[j]) * s).sum(1)); q = 0.5 + 0.5 * np.sin(5 * a + 7 * j / 79 + 0.8 * np.sin(3 * a)) * np.sin(2 * a + 1)      # long strands, drawn in its own tones
        V = V + (V - L[j]) * (0.05 * (q - 0.5))[:, None]
        b.add(name + "core", outward((V, F)), None, bone, tint=np.clip(tone(j / 79, 0.3 + 0.7 * q, (V - L[j])[:, 2] / np.maximum(r[j], 1e-6)), 0, 1), fuse=False, glow=glow)
    n = 0
    for t, count, turn in rows:
        j = min(int(t * 79), 78); c, g = L[j], T[j]; a0 = np.cross(g, (0.2, 1, 0.1)); a0 /= np.linalg.norm(a0); a1 = np.cross(g, a0)
        for i in range(count):
            q = turn + 2 * math.pi * i / count; o = a0 * math.cos(q) + a1 * math.sin(q); l = length * (1 + 0.16 * math.sin(n * 2.1)) * (0.6 + 0.4 * r[j] / r.max()); ww = w * (0.55 + 0.45 * r[j] / r.max())
            Q = [c + o * r[j] * 0.5]
            for f, e in ((0.3, 0.92), (0.62, 0.98), (0.85, 1.04)):                     # it follows the curve, and only its point leaves it
                k = min(j + int(f * l / np.linalg.norm(L[1] - L[0])), 79); over = max(0.0, f * l - np.linalg.norm(L[79] - L[j])) if k == 79 else 0
                Q.append(L[k] + T[k] * over + o * r[k] * e)
            Q.append(Q[-1] + unit(*(Q[-1] - Q[-2])) * l * 0.2 + o * l * lean * 0.25 - np.array([0, 0, droop * l]))
            V, F = lick(Q, [ww * 0.6, ww, ww * 0.95, ww * 0.6, 0.0015], o, 0.5); k = np.clip(((V - Q[0]) @ unit(*(Q[-1] - Q[0]))) / np.linalg.norm(np.array(Q[-1]) - Q[0]), 0, 1)
            z = o[2] * np.ones(len(V)); b.add(f"{name}{n}", (V, F), None, bone, tint=np.clip(tone(np.clip(t + k * 0.18, 0, 1), k, z) * (0.965 + 0.05 * (n % 3 - 0.5)), 0, 1), fuse=False, glow=glow); n += 1


# --- the creature ----------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("head", ell(H, HR), GREY, "head")
    b.add("cheek", ell((0.062, -0.085, 0.612), (0.098, 0.09, 0.08)), GREY, "head", mirror=True)
    b.add("muzzle", ell((0, -0.152, 0.612), (0.068, 0.056, 0.05)), GREY, "head")
    b.add("trunk", ell((0, 0.01, 0.285), (0.196, 0.186, 0.235), deform=lambda V: V * np.stack([1 - 0.16 * V[:, 2], 1 - 0.14 * V[:, 2], np.ones(len(V))], 1)), GREY, "body")
    b.add("neck", ell((0, -0.005, 0.5), (0.125, 0.12, 0.09)), GREY, "body")
    b.add("thigh", ell((0.112, -0.02, 0.165), (0.092, 0.125, 0.125)), GREY, "leg{s}", mirror=True)
    b.add("foot", ell((0.105, -0.115, 0.034), (0.052, 0.088, 0.034)), PAW, "leg{s}", mirror=True)
    for i, x in enumerate((-0.03, 0.0, 0.03)):
        b.add(f"toe{i}", ell((0.105 + x, -0.185 + 9 * x * x, 0.026), (0.0185, 0.028, 0.0255), sub=3), PAW, "leg{s}", mirror=True)
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.06, P[:, 2]), SHADE, on=["trunk", "thigh"])
    b.paint(lambda P: 0.45 * smoothstep(0.72, 0.82, P[:, 2]), LIGHT, on=["head"])
    # the cream front, its sides in tufts; the cream muzzle; the pale brow over each eye
    def front(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] - 0.01)); z = P[:, 2]
        w = np.interp(z, [0.05, 0.075, 0.12, 0.22, 0.34, 0.45], [0.0, 0.42, 0.62, 0.7, 0.62, 0.5]) + 0.045 * np.abs(((z / 0.045) % 1) - 0.5)
        return inside(np.abs(a) - w, 0.02) * (P[:, 1] < 0.02) * inside(z - 0.47, 0.01)
    b.paint(front, CREAM, on=["trunk", "thigh"])
    b.paint(lambda P: 0.5 * front(P) * smoothstep(0.2, 0.08, P[:, 2]), CREAM2, on=["trunk", "thigh"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.094, (P[:, 2] - 0.592) / 0.052) - 1, 0.07) * (P[:, 1] < -0.1), CREAM, on=["head", "cheek", "muzzle"])


def add_face(b, tree):
    f = so.Face(tree, (0, -0.2, 0.62), (0, -1, 0.1))
    b.add("nose", cutout(f.at, so.oval(0.018, 0.0125, (0, 0.012), p=2.4), 0.007, 0.012, 0.02), "#EBA3B1", "head", fuse=False, surface="skin")
    b.add("noseshade", cutout(f.at, so.oval(0.04, 0.034, (0, 0.024)), 0.0025, 0.008, 0.02), "#EFCFCB", "head", fuse=False)
    for i, L in enumerate(([(0, 0.0), (0, -0.016)], [(0, -0.016), (0.013, -0.026), (0.03, -0.024), (0.042, -0.013)], [(0, -0.016), (-0.013, -0.026), (-0.03, -0.024), (-0.042, -0.013)])):
        Q = spline([(*p, 0) for p in L], n=10); b.add(f"smile{i}", outward(tube(f.at(Q[:, 0], Q[:, 1], np.full(10, 0.001)), np.interp(np.linspace(0, 1, 10), [0, 0.5, 1], [0.0042, 0.0048, 0.0032]), seg=6, per=1)), "#6A4B4E", "head", fuse=False, surface="skin")
    for s, sd in ((1, "R"), (-1, "L")):                                              # a pale crescent of fur over each eye
        g = so.Face(tree, EYE, EYEN, s); O = [(math.cos(a) * 0.052, math.sin(a) * 0.056 + 0.006) for a in np.radians(np.linspace(20, 165, 17))] + [(math.cos(a) * 0.036, math.sin(a) * 0.03) for a in np.radians(np.linspace(165, 20, 13))]
        b.add("brow" + sd, cutout(g.at, O, 0.0022, 0.008, 0.02), CREAM, "head", fuse=False)
    for s in (1, -1):
        L = []
        for a, z, l in ((62, 0.6, 0.05), (74, 0.57, 0.05), (84, 0.62, 0.045), (95, 0.585, 0.045)):
            p = np.array([math.sin(math.radians(a)) * 0.3 * s, -0.05 - math.cos(math.radians(a)) * 0.3, z]); q = tree.find_nearest(Vector(p)); L.append((np.array(q[0]), np.array(q[1]), (0.5 * s, 0.25, -0.75), l))
        tips(b, f"whisk{s}", L, GREY, "head", w=0.024, off=0.6)
    tips(b, "crown", [(np.array(tree.find_nearest(Vector((x, -0.05, 0.86)))[0]), (0, 0, 1), (x * 4, 0.9, 0.3), 0.045) for x in (-0.035, 0.0, 0.032)], LIGHT, "head", w=0.022, off=0.5)


def add_ears(b):
    """Tall cupped ears, rose within, a tuft of cream low in the cup, and the plume that streams from each tip."""
    base, tip = np.array([0.098, -0.005, 0.755]), np.array([0.182, 0.012, 0.93]); d = unit(*(tip - base)); L = np.linalg.norm(tip - base)
    n = unit(0.42, -0.9, 0.05); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    def at(u, v, h=0.0):
        """u across, v along (0..1), both arrays: the ear's cupped middle surface."""
        u, v = np.asarray(u, float), np.asarray(v, float); w = 0.064 * np.interp(v, [0, 0.2, 0.5, 0.75, 0.92, 1.0], [0.62, 0.86, 1.0, 0.93, 0.6, 0.1])
        c = base + d * (v * L * 1.08)[..., None]; cup = 0.032 * u * u * np.interp(v, [0, 0.5, 1], [1.1, 1, 0.3]) - 0.02
        return c + x * (u * w)[..., None] + n * (cup + h)[..., None]
    nu, nv = 15, 15; U, V_ = np.meshgrid(np.sin(np.linspace(-1, 1, nu) * math.pi / 2), np.linspace(-0.12, 1, nv), indexing="ij")
    k = 0.017 * np.sqrt(np.clip(1 - U ** 4, 0, 1)) * np.interp(V_, [0, 0.9, 1], [1, 0.9, 0.15]) + 0.0035
    fr, bk = at(U, V_, k * 0.5), at(U, V_, -k * 1.4); m = nu * nv; F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            q = [i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1]; F += [q, [m + r for r in q[::-1]]]
    rim = [i * nv for i in range(nu)] + [(nu - 1) * nv + j for j in range(1, nv)] + [i * nv + nv - 1 for i in range(nu - 2, -1, -1)] + [j for j in range(nv - 2, 0, -1)]
    F += [[rim[i], m + rim[i], m + rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)]] for i in range(len(rim))]
    e = smoothstep(0.86, 0.74, np.abs(U)) * smoothstep(0.93, 0.84, V_); C = srgb(GREY) * (1 - e[..., None]) + ramp(V_.ravel(), [(0, "#C08E8C"), (0.5, LINING), (1, "#E2BDB6")]).reshape(nu, nv, 3) * e[..., None]
    b.add("ear", outward((np.vstack([fr.reshape(-1, 3), bk.reshape(-1, 3)]), F)), None, "ear{s}", tint=np.vstack([C.reshape(-1, 3), np.tile(srgb(GREY), (m, 1))]), fuse=False, mirror=True)
    b.add("earroot", ell(base + d * 0.004, (0.045, 0.036, 0.045)), GREY, "ear{s}", mirror=True)
    for i, (u, v, l) in enumerate(((0.62, 0.02, 0.07), (0.3, -0.03, 0.1), (-0.12, -0.05, 0.062))):
        p = at(np.array([u]), np.array([v]), np.array([0.012]))[0]; g = unit(*(d + x * (-0.28 + 0.35 * u)))
        b.add(f"eartuft{i}", lick([p - g * 0.015, p + g * l * 0.35 + n * 0.012, p + g * l * 0.7 + n * 0.012, p + g * l + n * 0.004], [0.013, 0.0155, 0.01, 0.0015], n), "#F7EDDA", "ear{s}", fuse=False, mirror=True)
    # the plume: it wraps the ear's tip and streams out and back, its ends curled up
    q = tip - d * 0.012
    for i, (o, P, w, c) in enumerate(((0.0, [(-0.012, 0, -0.01), (0.012, 0.01, 0.04), (0.062, 0.024, 0.05), (0.115, 0.04, 0.034), (0.158, 0.052, 0.05), (0.166, 0.054, 0.084)], 0.03, 0), (0.0, [(0.01, -0.012, -0.012), (0.045, -0.004, 0.02), (0.09, 0.014, 0.016), (0.13, 0.026, 0.002), (0.155, 0.032, 0.014)], 0.024, 1),
                                      (0.0, [(-0.018, 0.012, -0.02), (-0.018, 0.018, 0.03), (0.0, 0.026, 0.062), (0.04, 0.04, 0.076), (0.075, 0.05, 0.068)], 0.022, 2), (0.0, [(-0.024, 0.002, -0.03), (-0.036, 0.004, 0.012), (-0.034, 0.01, 0.045), (-0.018, 0.014, 0.062)], 0.017, 1), (0, [(0.016, 0.02, -0.02), (0.055, 0.04, -0.006), (0.1, 0.056, -0.02), (0.125, 0.064, -0.008)], 0.018, 2))):
        V, F = lick([q + np.array(p) for p in P], [w * g for g in np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.6, 0.85, 1], [0.8, 1, 0.85, 0.45, 0.06])], (0.35, -0.85, 0.4), 0.55)
        S = spline([q + np.array(p) for p in P], n=40); j = ((V[:, None] - S[None]) ** 2).sum(2).argmin(1) / 39
        b.add(f"rose{i}", (V, F), None, "ear{s}", tint=ramp(j, [(0, "#E9A9B8"), (0.35, ROSE), (0.75, "#F9DDE1"), (1, "#FBF0EF")]) * (1.0, 0.95, 0.9)[c], fuse=False, mirror=True)


def fur(t, u, s, tone=1.0, plain=1.0):
    """The stole's colours: white at its two edges, cream down the fold, a rosy shade on its inner side."""
    m = 0.8 * plain * np.exp(-((u + 0.12) / 0.42) ** 2)[:, None]; c = srgb(WHITE) * (1 - m) + srgb(FOLD) * m
    k = smoothstep(0.05, -0.45, s)[:, None]; c = c * (1 - k) + srgb(UNDER) * k
    line = np.exp(-((u - 0.42) / 0.07) ** 2)[:, None] * 0.3 * plain * (s > 0)[:, None]
    return np.clip((c * (1 - line) + srgb("#DCC3A6") * line) * tone, 0, 1)


def add_stole(b):
    def lay(name, P, W, th, faces, bone="body", tone=1.0, n=44, **kw):
        shp, t, u, s, line = swath(P, W, th, faces, n=n, **kw); b.add(name, shp, None, bone, tint=fur(t, u, s, tone, (0.3 + 0.7 * smoothstep(0.3, 0.6, t))[:, None] if name[0] in "mr" else 0.35 if name == "hem" else 1.0), fuse=False); return line
    # the mantle under it: over the shoulders and in a point down the back
    for g in (1, -1):
        l = lay(f"mantle{g}", [(-0.02 * g, 0.185, 0.43), (0.11 * g, 0.165, 0.43), (0.19 * g, 0.075, 0.43), (0.205 * g, -0.03, 0.42), (0.155 * g, -0.13, 0.405), (0.06 * g, -0.185, 0.385), (0, -0.196, 0.36)], [0.085, 0.085, 0.072, 0.062, 0.06, 0.05, 0.03], 0.042,
                [(0, 1, 0.3), (0.5 * g, 0.8, 0.35), (g, 0.3, 0.35), (g, -0.2, 0.35), (0.7 * g, -0.7, 0.3), (0.3 * g, -1, 0.2), (0, -1, 0.1)], tone=0.965)
        edge(b, f"mantlefur{g}", l, (0.06, 0.16, 0.27, 0.38, 0.5, 0.62), 0.06, "#EDE3D6", "body", lean=0.9, w=0.024, sides=(-g if g > 0 else 1,) if g > 0 else (1,))
        # the great roll round the neck, high behind, meeting in a V low on the breast; the right side lies over the left
        o = 0.012 if g > 0 else 0.0
        l = lay(f"roll{g}", [(-0.02 * g, 0.148, 0.56), (0.1 * g, 0.125, 0.557), (0.176 * g, 0.03, 0.54), (0.176 * g, -0.075, 0.518), (0.118 * g, -0.162 - o, 0.482), (0.045 * g, -0.208 - o, 0.43), (-0.012 * g, -0.222 - o, 0.36)], [0.074, 0.074, 0.07, 0.07, 0.07, 0.064, 0.014], [0.056, 0.058, 0.056, 0.052, 0.046, 0.036, 0.016],
                [(0, 1, 0.45), (0.6 * g, 0.75, 0.45), (g, 0.2, 0.45), (g, -0.35, 0.4), (0.7 * g, -0.8, 0.35), (0.35 * g, -1, 0.2), (0.1 * g, -1, 0.1)])
        edge(b, f"rollfur{g}", l, (0.08, 0.2, 0.32, 0.45, 0.58, 0.7), 0.055, WHITE, "body", lean=0.75, w=0.021)
    b.add("bib", ell((0, -0.105, 0.485), (0.1, 0.085, 0.05)), "#EADCCB", "body", fuse=False)              # the fur between them, up to the chin
    for i, (x, l) in enumerate(((-0.026, 0.115), (0.03, 0.1), (0.0, 0.15))):
        p = np.array([x, -0.165, 0.525]); b.add(f"bibfur{i}", lick([p + (0, 0.02, 0.01), p + (0, -0.012, -l * 0.35), p + (-x * 0.4, -0.022, -l * 0.7), p + (-x * 0.9, -0.024, -l)], [0.034, 0.036, 0.026, 0.0015], (0, 1, 0), 0.5), ("#F1E7DA", "#F1E7DA", "#F6EFE5")[i], "body", fuse=False)
    lay("hem", [(0, 0.172, 0.5), (0, 0.205, 0.44), (0, 0.212, 0.385), (0, 0.2, 0.32)], [0.17, 0.16, 0.105, 0.004], [0.03, 0.03, 0.022, 0.004], [(0, 1, 0.1)] * 2, tone=0.975, n=16, seg=26, fold=0.0)      # and its point down the back
    # the two ends, thrown over the shoulders: down past the arms, along the ground and back, breaking into wisps
    for g, P, W, faces in ((1, [(0.045, -0.2, 0.415), (0.135, -0.178, 0.432), (0.208, -0.11, 0.375), (0.24, -0.035, 0.24), (0.262, 0.05, 0.115), (0.312, 0.15, 0.058), (0.375, 0.235, 0.052), (0.43, 0.3, 0.062)], [0.03, 0.058, 0.068, 0.076, 0.078, 0.066, 0.064, 0.05], [(0.3, -1, 0.4), (0.6, -0.8, 0.5), (1, -0.5, 0.3), (1, -0.35, 0.1), (1, -0.3, 0.45), (0.6, -0.4, 0.9), (0.45, -0.5, 1), (0.4, -0.5, 1)]),
                           (-1, [(-0.045, -0.2, 0.415), (-0.14, -0.172, 0.43), (-0.222, -0.105, 0.36), (-0.275, -0.055, 0.225), (-0.285, 0.0, 0.11), (-0.262, 0.075, 0.056), (-0.255, 0.16, 0.05), (-0.275, 0.23, 0.06)], [0.03, 0.056, 0.064, 0.07, 0.07, 0.06, 0.056, 0.046], [(-0.3, -1, 0.4), (-0.6, -0.8, 0.5), (-1, -0.5, 0.3), (-1, -0.35, 0.1), (-1, -0.3, 0.4), (-0.7, -0.4, 0.8), (-0.5, -0.4, 1), (-0.5, -0.4, 1)])):
        l = lay(f"end{g}", P, W, [0.03, 0.036, 0.034, 0.03, 0.032, 0.04, 0.044, 0.034], faces, n=54)
        edge(b, f"endfur{g}", l, (0.3, 0.42, 0.54, 0.66, 0.78, 0.88), 0.066, WHITE, "body", lean=0.5, w=0.021)
        L, T, A, B, w = l; e, d, x, z = L[-1], T[-1], A[-1], np.array([0, 0, 1.0])
        for i, (o, r, a, u, W_) in enumerate(((0.1, 0.185, 0.1, 0.04, 0.05), (0.8, 0.1, 0.62, 0.02, 0.03), (-0.85, 0.075, -0.6, 0.03, 0.026), (-0.45, 0.15, -0.22, 0.062, 0.03))):
            p = e - d * 0.05 + x * o * w[-1]; h = unit(*(d + x * a)); h[2] = max(h[2], 0.0)
            V, F = lick([p, p + h * r * 0.35 + z * 0.012, p + h * r * 0.7 + z * 0.006, p + h * r * 0.95 + z * u * 0.45, p + h * r * 0.94 + z * u], [W_ * 0.9, W_, W_ * 0.72, W_ * 0.38, 0.0015], z + np.array([0.3 * g, -0.6, 0]), 0.6)
            k = np.clip((V - p) @ h / r, 0, 1); b.add(f"wisp{g}{i}", (V, F), None, "body", tint=ramp(k, [(0, WHITE), (0.5, "#F3EAE0"), (0.75, "#E6D9DC"), (1, "#F6F0F2")]) * (1, 0.955)[i % 2], fuse=False)
        c = e - d * 0.005 + B[-1] * 0.03                                                    # and one curl drawn in the fur of the end
        q = np.linspace(0, 1, 20); a = 2.6 * math.pi * q; r = 0.026 * (0.15 + 0.85 * q)
        b.add(f"curl{g}", outward(tube([c + d * rr * math.cos(aa) + x * rr * math.sin(aa) - B[-1] * 0.004 * qq for rr, aa, qq in zip(r, a, q)], np.interp(q, [0, 0.5, 1], [0.0035, 0.005, 0.002]), seg=6, per=1)), "#CDB8BC", "body", fuse=False)


TAIL = [(0.015, 0.1, 0.2), (0.09, 0.25, 0.175), (0.19, 0.325, 0.25), (0.235, 0.36, 0.39), (0.25, 0.375, 0.54), (0.275, 0.385, 0.68), (0.335, 0.39, 0.785), (0.415, 0.385, 0.79), (0.462, 0.375, 0.705)]
TAILR = [0.045, 0.07, 0.086, 0.09, 0.096, 0.104, 0.098, 0.076, 0.03]


def add_tail(b):
    def tone(t, k, up):
        c = ramp(t, [(0, "#A49D9B"), (0.24, "#B5AEA9"), (0.42, "#D5CFC5"), (0.56, "#EDE8D6"), (0.74, "#FFFAD0"), (1, "#FFFDE4")])
        return np.clip(c * (0.93 + 0.09 * np.clip(up, -1, 1) - 0.09 * (1 - np.clip(k * 1.6, 0, 1)) + 0.03 * k)[:, None], 0, 1)
    lo = [(0.06 + 0.1 * i, 5 + i // 2, 0.75 * i) for i in range(5)]; hi = [(0.56 + 0.075 * i, 5, 0.7 * i + 0.2) for i in range(6)]
    plume(b, "tail", TAIL, TAILR, "tail", tone, lo, 0.27, 0.036, lean=0.55, core=(0, 0.54))
    plume(b, "shine", TAIL, TAILR, "tail", tone, hi, 0.26, 0.036, core=(0.52, 1), lean=0.4, glow=(0.5, 0.46, 0.3))


def add_arms(b):
    b.add("arm", tube([(0.135, -0.065, 0.4), (0.168, -0.125, 0.345), (0.125, -0.192, 0.305), (0.078, -0.215, 0.292)], [0.05, 0.056, 0.046, 0.034]), GREY, "arm{s}", mirror=True)
    b.add("paw", ell((0.066, -0.222, 0.272), (0.03, 0.027, 0.036)), PAW, "arm{s}", mirror=True)
    for i, x in enumerate((-0.016, 0.0, 0.016)):
        b.add(f"finger{i}", tube([(0.066 + x, -0.234, 0.262), (0.066 + x, -0.24, 0.243)], [0.0125, 0.0115], seg=10), PAW, "arm{s}", mirror=True)
    b.paint(lambda P: 0.45 * smoothstep(0.34, 0.27, P[:, 2]), SHADE, on=["arm"])


EYE, EYEN = np.array([0.098, -0.142, 0.672]), (0.56, -0.82, 0.1)


def chinchillux(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.462)
    add_body(b); whole = b.skin(0.0115)
    add_face(b, whole); add_ears(b); add_stole(b); add_tail(b)


    b.build(voxel=0.0115, smooth=5, band=0.008, wband=0.04)
    add_arms(b); b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.03, name="arms")
    a, h = 0.035, 0.037; lid = so.stroke([(-a * 1.15, 0.3 * h), (-a * 0.55, 0.95 * h), (0.1 * a, 1.1 * h), (a * 0.8, 0.85 * h), (a * 1.35, 0.42 * h)], 0.0125); iris = lambda u, v: ramp((v + h) / (2 * h), [(0, "#8A6E68"), (0.35, "#5C4746"), (0.7, "#3E3034"), (1, "#30252B")])
    E = [so.Face(whole, EYE, EYEN, s) for s in (1, -1)]
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            so.eye(b, f, "eye" + sd, state, [(so.oval(a * 1.1, h * 1.1), INK, None, 0.0045), (so.oval(a * 0.94, h * 0.95), iris, None, 0.007), (so.oval(a * 0.34, h * 0.32, (-0.3 * a * g, 0.4 * h), n=16), "#FFFFFF", None, 0.0095), (so.oval(a * 0.15, h * 0.14, (0.34 * a * g, -0.35 * h), n=10), "#EFDDD8", None, 0.0095)],
                   (a, h), INK, brow=(0.3, 0.45), line=0.25, fine=0.025)
            if state == "Open":
                b.add("lidline" + sd, cutout(f.at, lid, 0.0085, 0.006, 0.02), INK, "head", fuse=False, surface="skin")
            if state in ("Open", "Fierce"):                                             # three lashes at the outer corner
                for j, (u, v, x, y) in enumerate(((0.8, 0.62, 0.42, 0.3), (0.98, 0.32, 0.5, 0.12), (0.55, 0.88, 0.26, 0.36))):
                    if state == "Open" or j == 1:
                        b.add(f"lash{sd}{j}", cutout(f.at, [(a * u, h * (v + 0.16)), (a * (u + x), h * (v + y)), (a * (u + 0.05), h * (v - 0.16))], 0.0055, 0.006, 0.02), INK, "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    chinchillux(*args())
