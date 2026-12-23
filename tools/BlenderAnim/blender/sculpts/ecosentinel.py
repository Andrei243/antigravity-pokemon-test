# Ecosentinel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ecosentinel.py -- <the export's Ecosentinel.glb> <out.glb>
#
# Zygarde grown (zygarde.py), from our own drawing and its three views: the serpent has risen on four heavy legs, a dragon
# hound of brown-black and dark green whose whole hide is a lattice of cells, many of them lit green from within. Zygarde's
# hood is a ring of five great hexagonal plates that stand round its head like a crown, which is what is new about it, each
# plate netted with cells on both its faces; in its breast burns a red core. High shoulders, a back that falls to the hips
# under a row of plates, armoured forearms, and a long tail that rises in an S, its plane turned toward +X.
# The skeleton: body (0, 0.025, 0.375), tail (0, 0.212, 0.4), head (0, -0.3, 0.55), legR/legL (+-0.068, -0.15, 0.325),
# hindR/hindL (+-0.068, 0.175, 0.325). side() turns the side view's pixels into the model's places.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, hull, slab, boxy, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
build_worn = sibling("scimitail").build_worn

BROWN, BROWNLT, BROWNDK, INK = "#403B33", "#544E42", "#312D27", "#1C1A17"
GREEN, GREENLT, GREENDK = "#43583F", "#587653", "#2F3D2F"
PLATE, PLATELT, PLATEDK, RIM = "#4F8C42", "#68AE54", "#3B4A3B", "#2C2A25"
LIT, LITLT, LITEDGE = "#5FF03A", "#B9FF9C", "#23301F"
RED, REDLT, REDDK = "#F23A3A", "#FF9A8C", "#9C1420"
CLAWC, CLAWLT, EYE = "#5E6853", "#98A389", "#7CFF7A"
VOXEL, Q = 0.0068, 0.0015


def side(x, y, out=0.0):
    """A place of the sheet's side view (its pixels), out to +X."""
    return np.array([out, (x - 695) * Q, (628 - y) * Q])


# ==== the body and its lattice =====================================================================================================
TURN = math.radians(41)                      # the tail's plane, turned from straight back toward +X
TAILPX = [(770, 415), (812, 470), (868, 528), (930, 520), (964, 452), (936, 392), (886, 352), (858, 304), (888, 268), (950, 286)]
TAILR = [0.07, 0.069, 0.064, 0.058, 0.053, 0.048, 0.042, 0.035, 0.025, 0.007]


def tail_line():
    P = np.array([side(*p) for p in TAILPX]); d = P[:, 1] - P[0, 1]
    return np.stack([d * math.sin(TURN) * 1.06, P[0, 1] + d * math.cos(TURN) * 1.06, P[:, 2]], 1)


TAIL = tail_line()
SHOULDER = np.array([0.128, -0.128, 0.378])
ARM = [np.array(p) for p in ((0.13, -0.125, 0.33), (0.153, -0.092, 0.235), (0.158, -0.135, 0.14), (0.158, -0.162, 0.07))]
SHIN = [np.array(p) for p in ((0.105, 0.09, 0.235), (0.118, 0.125, 0.165), (0.12, 0.172, 0.112), (0.121, 0.158, 0.06))]


def add_body(b):
    b.add("chest", ell((0, -0.125, 0.345), (0.118, 0.108, 0.118)), BROWN, "body")
    b.add("breast", ell((0, -0.165, 0.315), (0.092, 0.078, 0.085)), BROWN, "body")
    b.add("barrel", tube([(0, -0.1, 0.36), (0, 0.0, 0.325), (0, 0.09, 0.3), (0, 0.13, 0.3)], [0.108, 0.1, 0.092, 0.085], seg=24), BROWN, "body")
    b.add("neck", tube([(0, -0.12, 0.42), (0, -0.165, 0.485), (0, -0.2, 0.55)], [0.092, 0.073, 0.062], seg=20), BROWN, "body")
    b.add("shoulder", ell(SHOULDER, (0.068, 0.076, 0.084)), BROWN, "leg{s}", mirror=True)
    b.add("arm", tube(ARM, [0.062, 0.054, 0.046, 0.041]), BROWN, "leg{s}", mirror=True)
    b.add("paw", ell((0.159, -0.186, 0.036), (0.057, 0.062, 0.035)), BROWN, "leg{s}", mirror=True)
    b.add("thigh", ell((0.093, 0.125, 0.3), (0.058, 0.086, 0.108), rot=(12, 0, 0)), BROWN, "hind{s}", mirror=True)
    b.add("shin", tube(SHIN, [0.056, 0.041, 0.033, 0.031]), BROWN, "hind{s}", mirror=True)
    b.add("hindpaw", ell((0.122, 0.128, 0.03), (0.044, 0.056, 0.029)), BROWN, "hind{s}", mirror=True)
    b.add("rump", ell((0, 0.135, 0.31), (0.082, 0.075, 0.075)), BROWN, "body")
    b.add("tail", tube(TAIL, TAILR, seg=20, per=5), BROWN, "tail")
    # the head
    b.add("skull", ell(H + (0, 0.012, 0.004), (0.067, 0.074, 0.056), deform=boxy(2.4)), BROWN, "head")
    b.add("snout", tube([H + (0, -0.04, -0.004), H + (0, -0.088, -0.016), H + (0, -0.118, -0.024)], [0.047, 0.039, 0.033], seg=18), BROWN, "head")
    b.add("jaw", tube([H + (0, 0.0, -0.044), H + (0, -0.06, -0.055), H + (0, -0.108, -0.06)], [0.042, 0.036, 0.027], seg=18), GREEN, "head")
    b.add("nose", ell(H + (0, -0.136, -0.012), (0.027, 0.018, 0.017), deform=boxy(3)), BROWNDK, "head")


H = np.array([0.0, -0.246, 0.566])


def lattice(k, P, N):
    """The hide's cells: a seed to each, spread over the skin; which are green goes by where the seed lies, so that the two
    colours meet along the cells' own edges."""
    rs = np.random.RandomState(11); order = rs.permutation(len(P)); S, kd = [], None; cell = {}; T = spline(TAIL, per=8)
    gap = lambda p: 0.034 if p[1] < -0.18 and p[2] > 0.5 else (0.034 if p[2] < 0.1 else 0.042)
    for i in order.tolist():
        p = P[i]; g = gap(p); key = tuple(np.floor(p / 0.043).astype(int)); near = [q for a in (-1, 0, 1) for c in (-1, 0, 1) for e in (-1, 0, 1) for q in cell.get((key[0] + a, key[1] + c, key[2] + e), [])]
        if all(np.linalg.norm(p - q) > g for q in near):
            cell.setdefault(key, []).append(p); S.append((p, N[i]))
    seeds = np.array([p for p, _ in S]); nor = np.array([n for _, n in S]); kd = KDTree(len(seeds))
    for i, p in enumerate(seeds.tolist()):
        kd.insert(p, i)
    kd.balance()
    x, y, z = seeds.T; back = np.min(np.linalg.norm(seeds[:, None] - T[None], axis=2), axis=1) < 0.085; under = nor[:, 2] < -0.35
    green = ((np.abs(x) < 0.052) & (nor[:, 1] < -0.3) & (z > 0.37) & (z < 0.53)) | ((under) & (np.abs(x) < 0.1) & (z > 0.17)) | (back & under) | ((np.abs(x) < 0.05) & (nor[:, 2] > 0.4) & (z > 0.25) & (z < 0.5)) | ((z < 0.2) & (y < -0.1) & (nor[:, 1] < 0.2) & (z > 0.06)) | (rs.rand(len(seeds)) < 0.13)
    green &= ~((y < -0.19) & (z > 0.53))
    light = rs.rand(len(seeds)); memo = {}
    def look(Pt):
        key = (len(Pt), float(Pt[0, 0]))
        if key not in memo:
            I = np.zeros(len(Pt), int); E = np.zeros(len(Pt))
            for i, p in enumerate(Pt.tolist()):
                a, c = kd.find_n(p, 2); I[i] = a[1]; E[i] = (c[2] ** 2 - a[2] ** 2) / (2 * max(np.linalg.norm(seeds[c[1]] - seeds[a[1]]), 1e-6))
            memo[key] = (I, E)
        return memo[key]
    k.paint(lambda Pt: green[look(Pt)[0]] * 1.0, GREEN)
    k.paint(lambda Pt: (light[look(Pt)[0]] > 0.62) * 0.55 * ~green[look(Pt)[0]], BROWNLT); k.paint(lambda Pt: (light[look(Pt)[0]] < 0.3) * 0.55 * ~green[look(Pt)[0]], BROWNDK)
    k.paint(lambda Pt: (light[look(Pt)[0]] > 0.62) * 0.7 * green[look(Pt)[0]], GREENLT); k.paint(lambda Pt: (light[look(Pt)[0]] < 0.3) * 0.7 * green[look(Pt)[0]], GREENDK)
    k.paint(lambda Pt: inside(look(Pt)[1] - 0.0024, 0.0034) * 0.85, INK)


def hexagon(r, turn=30.0, squash=1.0):
    return [(r * math.cos(math.radians(60 * i + turn)), r * squash * math.sin(math.radians(60 * i + turn))) for i in range(6)]


def melt(shapes):
    V, F, o = [], [], 0
    for v, f in shapes:
        V.append(v); F += [[i + o for i in g] for g in f]; o += len(v)
    return np.vstack(V), F


# ==== the lights in the lattice ====================================================================================================
def lights(b, tree):
    """The lit cells, each in a dark setting: one piece of light to a bone, one of settings."""
    lit, dark = {}, {}
    def cell(at, u, v, r, bone, turn=30.0, squash=1.0, big=1.0):
        P = [(u + a, v + c) for a, c in hexagon(r, turn, squash)]; O = [(u + a, v + c) for a, c in hexagon(r * 1.3, turn, squash)]
        dark.setdefault(bone, []).append(cutout(at, O, 0.0035, 0.009, 0.02)); lit.setdefault(bone, []).append(cutout(at, P, 0.0072 * big, 0.008, 0.02))
    def patch(o, n, places, bone, s, bend, turn=30.0):
        """A group of cells seen along -n about o, each laid square to the skin where it lies, the whole wrapped round a curve of radius bend."""
        o, n = np.array(o, float) * (s, 1, 1), unit(n[0] * s, n[1], n[2]); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
        for u, v, r in places:
            a, c = u / bend, v / bend; m = unit(*(n * math.cos(a) * math.cos(c) + x * s * math.sin(a) + y * math.sin(c))); h = tree.ray_cast(Vector(o + m * 0.2), Vector(-m), 0.26)
            if h[0] is None:
                continue
            w = unit(*(np.array(h[1]) * 0.5 + m)); e = unit(*np.cross((0, 0, 1.0), w)); g = np.cross(w, e); p = np.array(h[0])
            cell(caster(tree, lambda a, c, p=p, w=w, e=e, g=g: (p + e * a + g * c + w * 0.06, -w)), 0.0, 0.0, r, bone, turn)
    for s, q in ((1, "R"), (-1, "L")):
        # the shoulder: seven cells, the largest lights of all
        R = 0.0205; patch(SHOULDER - (0.02, 0, 0), (0.93, -0.36, 0.16), [(0, 0, R)] + [(R * 2.45 * math.cos(math.radians(60 * i)), R * 2.45 * math.sin(math.radians(60 * i)), R) for i in range(6)], "leg" + q, s, 0.095)
        # up the side of the neck, along the flank and on the hip
        patch((0.0, -0.14, 0.47), (0.95, -0.25, 0.25), ((0.01, 0.052, 0.0155), (-0.006, 0.018, 0.017), (-0.018, -0.018, 0.0165)), "body", s, 0.08)
        patch((0.0, 0.0, 0.32), (1, 0.0, 0.42), ((-0.012, 0.0, 0.0165), (0.026, -0.006, 0.017), (0.06, 0.006, 0.0155)), "body", s, 0.13)
        patch((0.06, 0.12, 0.3), (1, -0.1, 0.05), ((-0.022, 0.056, 0.017), (0.018, 0.05, 0.0165), (0.002, 0.01, 0.0185), (0.014, -0.034, 0.017), (-0.026, -0.022, 0.014)), "hind" + q, s, 0.1)
    # along both sides of the tail, following its bends
    L = spline(TAIL, n=60); T, _, _ = frames(L); R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(TAILR)), TAILR); out_ = unit(math.cos(TURN), -math.sin(TURN), 0)
    for s in (1, -1):
        for i in range(26):
            j = int((14 if s > 0 else 9) + i * 2.05)
            if j > 53:
                break
            c, d = L[j], unit(*T[j]); e = unit(*(out_ * s - d * (d @ out_ * s))); u = np.cross(d, e) * (1 if i % 2 else -1); n = unit(*(e + u * 0.27 + np.cross(d, e) * 0.12)); r = 0.0165 * min(1.0, R[j] / 0.05) ** 0.7
            at = caster(tree, lambda a, v, c=c, n=n, d=d, r0=R[j]: (c + d * a + np.cross(n, d) * v + n * (r0 + 0.05), -n)); cell(at, 0.0, 0.0, r, "tail")
    for bone in lit:
        b.add("setting" + bone, melt(dark[bone]), LITEDGE, bone, fuse=False); V, F = melt(lit[bone]); b.add("light" + bone, (V, F), LIT, bone, fuse=False, glow=LIT)


# ==== the armour ===================================================================================================================
def scute(b, name, p, n, d, L, w, thick, bone, tone=GREEN, mirror=False):
    """A six-sided plate lying on the hide along d, its hinder end standing up."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (d @ n))); s = np.cross(n, d); O = [(-0.5, 0.3), (-0.5, -0.3), (0.0, -0.5), (0.5, -0.28), (0.5, 0.28), (0.0, 0.5)]; P = []
    for a, c in O:
        up = thick * (0.35 + 0.65 * (a + 0.5)); P += [p + d * L * a + s * w * c * 2 - n * 0.014, p + d * L * a + s * w * c * 2 + n * up * 0.72, p + d * L * a * 0.76 + s * w * c * 1.5 + n * (up + 0.002)]
    V, F = hull(P, merge=5); k = np.zeros(len(V))
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); k[f] = m @ n / max(np.linalg.norm(m), 1e-12)
    c = srgb(tone); b.add(name, (V, F), None, bone, tint=np.clip(c * (0.62 + 0.5 * np.clip(k, 0, 1))[:, None], 0, 1), fuse=False, mirror=mirror, surface="shell")


def add_armour(b, tree):
    def on(o, d):
        h = tree.ray_cast(Vector(o), Vector(unit(*d))); return np.array(h[0]), np.array(h[1])
    # down the back from the neck, three abreast where it is broad, and on along the tail
    for i, y in enumerate(np.linspace(-0.135, 0.125, 7)):
        p, n = on((0, y, 0.8), (0, 0, -1)); scute(b, f"back{i}", p, n, (0, 1, -0.45), 0.062, 0.042, 0.019, "body", (GREEN, GREENLT)[i % 2])
        for s in (1, -1):
            p, n = on((0.062 * s, y + 0.02, 0.8), (0, 0, -1)); scute(b, f"backside{i}{s}", p, n, (0.12 * s, 1, -0.45), 0.052, 0.031, 0.014, "body", (GREENDK, GREEN)[i % 2])
    L = spline(TAIL, n=60); T, _, _ = frames(L); R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(TAILR)), TAILR); w = unit(math.cos(TURN), -math.sin(TURN), 0)
    for i in range(12):
        j = 3 + int(i * 3.4); d = unit(*T[j]); up = unit(*np.cross(w, d)); up = up if (i < 1 and up[2] > 0) or i >= 1 and up @ prev > 0 else -up; prev = up
        scute(b, f"tailback{i}", L[j] + up * R[j] * 0.93, up, d, 0.054 * R[j] / 0.07 + 0.016, 0.034 * R[j] / 0.07 + 0.008, 0.014, "tail", (GREEN, GREENLT)[i % 2])
    # the breast: great brown cells round the core
    front = caster(tree, lambda u, v: (np.array([u, -0.7, v]), np.array([0, 1.0, 0])))
    for i, (O, c) in enumerate((([(0.02, 0.335), (0.034, 0.366), (0.082, 0.37), (0.1, 0.34), (0.082, 0.308), (0.034, 0.3)], BROWNLT), ([(0.028, 0.292), (0.08, 0.3), (0.094, 0.27), (0.06, 0.238), (0.026, 0.246)], BROWN))):
        for s in (1, -1):
            Z = [(x * s, z) for x, z in O]; m = np.mean(Z, axis=0)
            b.add(f"cellrim{i}{s}", cutout(front, Z, 0.003, 0.009, 0.016), INK, "body", fuse=False); b.add(f"cell{i}{s}", cutout(front, [tuple(m + (np.array(q) - m) * 0.88) for q in Z], 0.0075, 0.01, 0.016), c, "body", fuse=False, surface="shell")
    # the scutes of the throat: chevrons, one over the next
    for i, z in enumerate((0.392, 0.42, 0.448, 0.476, 0.503)):
        w = 0.047 - 0.0045 * i; O = [(-w, z + 0.02), (0, z + 0.004), (w, z + 0.02), (w * 0.92, z - 0.004), (0, z - 0.024), (-w * 0.92, z - 0.004)]
        b.add(f"throat{i}", cutout(front, O, 0.0045 + 0.0006 * i, 0.009, 0.014), (GREENLT, GREEN)[i % 2], "body", fuse=False, surface="shell")
    # the core: a red stone, long and six-sided, cut to a ridge, in a black setting
    p, n = on((0, -0.7, 0.298), (0, 1, 0)); n = unit(0, -1, 0.02); x, y = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]); O = [(0, 0.05), (0.024, 0.026), (0.024, -0.024), (0, -0.052), (-0.024, -0.024), (-0.024, 0.026)]
    b.add("coreset", cutout(front, [(u * 1.42, 0.298 + v * 1.24) for u, v in O], 0.0085, 0.014, 0.014), INK, "body", fuse=False)
    P = [p + x * u * 1.06 + y * v * 1.04 + n * 0.004 for u, v in O] + [p + x * u * 0.55 + y * v * 0.6 + n * 0.024 for u, v in O]; V, F = hull(P, merge=2); g = np.zeros((len(V), 3))
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); m = m / max(np.linalg.norm(m), 1e-12); g[f] = ramp([m @ unit(0.45, -0.6, 0.62)], [(-0.2, REDDK), (0.35, RED), (0.62, RED), (0.95, REDLT)])[0]
    b.add("core", (V, F), None, "body", tint=g, fuse=False, glow=RED)
    # the forearms: a sleeve of green plates with one lit cell, a spur standing over the elbow
    for s, q in ((1, "R"), (-1, "L")):
        A, B = (ARM[1] + (0, -0.004, 0.02)) * (s, 1, 1), ARM[3] * (s, 1, 1); d = unit(*(B - A)); e = unit(0.62 * s, -0.78, 0); e = unit(*(e - d * (e @ d))); f = np.cross(d, e) * -s; Lg = np.linalg.norm(B - A)
        def ray(u, v, A=A, d=d, e=e, f=f):
            m = A + d * v; a = u / 0.045; n = e * math.cos(a) + f * math.sin(a); return m + n * 0.09, -n
        at = caster(tree, ray)
        for i, (O, c, l) in enumerate((([(-0.03, 0.03), (-0.036, 0.075), (0.0, 0.1), (0.036, 0.075), (0.03, 0.03), (0.0, 0.012)], GREEN, 0.014), ([(-0.04, 0.026), (-0.07, 0.03), (-0.074, 0.066), (-0.043, 0.074)], GREENDK, 0.0105), ([(0.036, 0.022), (0.066, 0.01), (0.076, 0.06), (0.042, 0.074)], GREENDK, 0.0105),
                                       ([(-0.033, 0.106), (0.0, 0.126), (0.033, 0.106), (0.036, 0.15), (0.0, 0.17), (-0.036, 0.15)], GREENDK, 0.0115), ([(-0.036, 0.0), (0.0, -0.034), (0.036, 0.0), (0.03, 0.02), (0.0, 0.006), (-0.03, 0.02)], GREENLT, 0.0115), ([(0.042, 0.08), (0.078, 0.066), (0.078, 0.122), (0.044, 0.146)], GREEN, 0.0105), ([(-0.042, 0.08), (-0.074, 0.074), (-0.074, 0.124), (-0.044, 0.146)], GREEN, 0.0105))):
            b.add(f"sleeve{q}{i}", cutout(at, [(u, v * Lg / 0.185) for u, v in O], l, 0.017, 0.013), c, "leg" + q, fuse=False, surface="shell")
        b.add(f"sleeveset{q}", cutout(at, [(u, 0.056 * Lg / 0.185 + v) for u, v in hexagon(0.021, 30, 1.25)], 0.0155, 0.008, 0.013), LITEDGE, "leg" + q, fuse=False)
        b.add(f"sleevelight{q}", cutout(at, [(u, 0.056 * Lg / 0.185 + v) for u, v in hexagon(0.0165, 30, 1.25)], 0.018, 0.008, 0.013), LIT, "leg" + q, fuse=False, glow=LIT)
        p = A + unit(0.75 * s, 0.35, 0) * 0.046; u = unit(0.18 * s, 0.35, 1); w = unit(*np.cross(u, (s, 0, 0.2))); n = np.cross(u, w)
        b.add(f"spur{q}", hull([p + w * 0.03 - u * 0.03, p - w * 0.03 - u * 0.03, p + w * 0.027 + u * 0.03, p - w * 0.024 + u * 0.03, p + n * 0.014, p - n * 0.014, p + n * 0.013 - u * 0.03, p - n * 0.013 - u * 0.03, p + u * 0.088 + w * 0.006], merge=3), GREENLT, "leg" + q, fuse=False, surface="shell")
    # claws
    for s, q in ((1, "R"), (-1, "L")):
        for nm, o, r, tilt, bone, g in (("fore", (0.159 * s, -0.186, 0.0), (0.057, 0.062), (-50, -18, 14, 48), "leg", 1.0), ("hind", (0.122 * s, 0.128, 0.0), (0.044, 0.056), (-42, -4, 36), "hind", 0.84)):
            for i, a in enumerate(tilt):
                a = math.radians(a); d = np.array([math.sin(a) * s, -math.cos(a), 0]); p = np.array(o) + d * np.array([r[0], r[1], 0]) * 0.84
                b.add(f"toe{nm}{q}{i}", outward(ell(p + (0, 0, 0.024 * g), (0.0205 * g, 0.026 * g, 0.021 * g), sub=2)), BROWNLT, bone + q, fuse=False)
                c = p + d * 0.02 * g + (0, 0, 0.022 * g); e = np.array([-d[1], d[0], 0])
                V, F = hull([c + e * 0.0125 * g, c - e * 0.0125 * g, c + (0, 0, 0.0125 * g), c - (0, 0, 0.014 * g), c + d * 0.026 * g + (0, 0, 0.004), c + d * 0.05 * g - (0, 0, 0.021 * g)], merge=2)
                b.add(f"claw{nm}{q}{i}", (V, F), None, bone + q, tint=ramp((V - c) @ d / (0.05 * g), [(0, CLAWC), (1, CLAWLT)]), fuse=False, surface="shell")


# ==== the crown ====================================================================================================================
CROWN = np.array([0.0, -0.158, 0.572])
LONG = [(-0.026, 0.0), (0.026, 0.0), (0.05, 0.05), (0.0635, 0.118), (0.0, 0.186), (-0.0635, 0.118), (-0.05, 0.05)]


def clipped(P, frame):
    """The part of a convex outline inside another, both walked counter-clockwise."""
    P = [np.array(q, float) for q in P]
    for a, c in zip(frame, frame[1:] + frame[:1]):
        a, c = np.array(a, float), np.array(c, float); n = np.array([-(c - a)[1], (c - a)[0]]); R = []
        for p, q in zip(P, P[1:] + P[:1]):
            u, v = (p - a) @ n, (q - a) @ n
            if u >= 0:
                R.append(p)
            if u * v < 0:
                R.append(p + (q - p) * u / (u - v))
        P = R
        if len(P) < 3:
            return []
    return P


def add_crown(b):
    """Five plates round the head, one straight up, their gaps open; each a dark rim round a net of cells, the inner ones
    green, thicker than the plate so that they show on both its faces."""
    lean = math.radians(12); up = np.array([0, math.sin(lean), math.cos(lean)]); f0 = np.cross(np.array([1.0, 0, 0]), up)
    for i, (a, g, start, cup) in enumerate(((0, 1.03, 0.066, 0.0), (47, 1.0, 0.077, 16), (-47, 1.0, 0.077, 16), (95, 0.93, 0.082, 24), (-95, 0.93, 0.082, 24))):
        A = math.radians(a); d = up * math.cos(A) + np.array([1.0, 0, 0]) * math.sin(A); c = math.radians(cup); d = unit(*(d * math.cos(c) + f0 * math.sin(c) * 0.7)); ex = unit(*np.cross(d, f0)); n = np.cross(ex, d); o = CROWN + d * start
        O = [(x * g, y * g) for x, y in LONG]; m = np.mean(O, axis=0); inner = [tuple(m + (np.array(q) - m) * 0.87) for q in O]; r = 0.0235
        b.add(f"plate{i}", slab(O, o, ex, d, 0.021), RIM, "head", fuse=False, surface="shell"); b.add(f"platebed{i}", slab(inner, o, ex, d, 0.0245), INK, "head", fuse=False, surface="shell")
        Vs, Fs, Cs, at = [], [], [], 0; rs = np.random.RandomState(20 + i)
        for row in range(-1, 7):
            for col in range(-3, 4):
                x, y = (col + (row % 2) * 0.5) * r * math.sqrt(3), 0.026 + row * r * 1.5
                P = clipped([(x + u, y + v) for u, v in hexagon(r * 0.915, 30)], inner)
                if len(P) < 3:
                    continue
                e = np.array(P); area = 0.5 * abs((e[:, 0] * np.roll(e[:, 1], -1) - np.roll(e[:, 0], -1) * e[:, 1]).sum())
                if area < 0.00016:
                    continue
                lit = math.hypot(x / 1.05, (y - 0.066 * g) / 1.35); V, F = slab(P, o, ex, d, 0.0285); c = PLATELT if lit < 0.024 else PLATE if lit < 0.05 else PLATEDK
                Vs.append(V); Fs += [[q + at for q in t] for t in F]; at += len(V); Cs.append(np.tile(np.clip(srgb(c) * rs.uniform(0.86, 1.14), 0, 1), (len(V), 1)))
        b.add(f"platecells{i}", (np.vstack(Vs), Fs), None, "head", tint=np.vstack(Cs), fuse=False, surface="shell")
    # the ring they are rooted in: a collar of green blocks behind the skull
    for i, a in enumerate((-112, -72, -36, 0, 36, 72, 112)):
        A = math.radians(a); d = up * math.cos(A) + np.array([1.0, 0, 0]) * math.sin(A); e = np.cross(f0, d); c = CROWN + d * 0.062 - f0 * 0.002; P = [c + d * u + e * v * (1 + u * 6) + f0 * w for u in (-0.03, 0.026) for v in (-0.021, 0.021) for w in (-0.022, 0.024)] + [c + f0 * 0.031, c - f0 * 0.03, c + d * 0.032]
        V, F = hull(P, merge=4); k = np.zeros(len(V))
        for t in F:
            m = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); k[t] = m @ unit(0.2, -0.4, 0.9) / max(np.linalg.norm(m), 1e-12)
        b.add(f"ring{i}", (V, F), None, "head", tint=np.clip(srgb("#47703F") * (0.78 + 0.34 * k)[:, None], 0, 1), fuse=False, surface="shell")


# ==== the face =====================================================================================================================
def add_face(b, tree):
    for s in (1, -1):
        S = lambda P: [H + np.array(p) * (s, 1, 1) for p in P]
        def stone(name, P, c, merge=4):
            V, F = hull(S(P), merge=merge); k = np.zeros(len(V))
            for t in F:
                m = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); k[t] = m @ unit(0.2, -0.45, 0.87) / max(np.linalg.norm(m), 1e-12)
            b.add(f"{name}{s}", (V, F), None, "head", tint=np.clip(srgb(c) * (0.72 + 0.42 * np.clip(k, -0.3, 1))[:, None], 0, 1), fuse=False, surface="shell")
        # brow, horns that are half ears, cheek and jaw plates
        stone("brow", ((0.008, -0.112, 0.012), (0.01, -0.092, 0.036), (0.034, -0.076, 0.047), (0.066, -0.04, 0.056), (0.08, -0.012, 0.05), (0.072, -0.03, 0.036), (0.05, -0.078, 0.027), (0.024, -0.108, 0.01), (0.03, -0.03, 0.062)), BROWNLT)
        stone("horn", ((0.034, 0.0, 0.034), (0.068, 0.0, 0.026), (0.062, 0.034, 0.028), (0.032, 0.03, 0.036), (0.05, -0.014, 0.05), (0.064, 0.018, 0.08), (0.078, 0.012, 0.122)), BROWN)
        stone("cheek", ((0.062, -0.052, 0.002), (0.074, -0.02, 0.008), (0.078, 0.02, -0.004), (0.07, 0.024, -0.036), (0.066, -0.03, -0.036), (0.05, -0.06, -0.018), (0.05, 0.0, -0.01)), GREENLT)
        stone("jawplate", ((0.045, -0.056, -0.05), (0.06, -0.02, -0.044), (0.058, 0.02, -0.056), (0.034, 0.012, -0.084), (0.034, -0.052, -0.08), (0.02, -0.01, -0.06)), GREEN)
        stone("fang", ((0.016, -0.128, -0.055), (0.032, -0.124, -0.055), (0.028, -0.11, -0.055), (0.018, -0.112, -0.055), (0.026, -0.128, -0.108)), CLAWLT)
        stone("fang2", ((0.036, -0.088, -0.066), (0.047, -0.08, -0.064), (0.04, -0.07, -0.066), (0.043, -0.084, -0.1)), CLAWLT)
        # the mouth: a dark jagged seam from the nose to the cheek
        at = cast_on(tree, unit(s, -0.22, 0.0), o=H + (0.03 * s, 0, 0)); X = np.linspace(0.13, 0.036, 9); z = -0.041 + 0.0038 * np.array([0, 1, -1, 1, -1, 1, -1, 1, 1.6]); O = [(-s * x, v + 0.0042) for x, v in zip(X, z)] + [(-s * x, v - 0.0042) for x, v in list(zip(X, z))[::-1]]
        b.add(f"mouth{s}", cutout(at, O, 0.0026, 0.007, 0.01), INK, "head", fuse=False)
        b.add(f"nostril{s}", cutout(cast_on(tree, unit(0.55 * s, -0.83, 0.1), o=H + (0.015 * s, -0.146, -0.01)), [(-0.006, -0.003), (0.005, -0.0045), (0.007, 0.003), (-0.003, 0.004)], 0.0024, 0.006, 0.008), INK, "head", fuse=False)
    for i, (y, z, L, w) in enumerate(((-0.06, 0.042, 0.052, 0.022), (-0.02, 0.056, 0.05, 0.026), (0.02, 0.054, 0.05, 0.027))):
        scute(b, f"crownplate{i}", H + (0, y, z), (0, -0.45 + 0.35 * i, 1), (0, 1, 0.3 - 0.25 * i), L, w, 0.012, "head", (GREEN, BROWNLT, GREEN)[i])


EYES = {s: (H + np.array([0.05 * s, -0.076, 0.012]), unit(0.74 * s, -0.66, 0.08)) for s in (1, -1)}


def lay(b, tree, state):
    for s in (1, -1):
        p, n = EYES[s]; at = cast_on(tree, n, o=p); put = lambda name, O, c, lift, g=None: b.add(f"{name}{s}", cutout(at, [(u * s, v) for u, v in O], lift, 0.004, 0.0056), c, "head", fuse=False, glow=g)
        O = [(u * 1.13, v * 1.13) for u, v in ((-0.0235, -0.0095), (-0.012, -0.0145), (0.008, -0.0135), (0.021, -0.003), (0.0235, 0.01), (0.01, 0.0095), (-0.008, 0.002))]
        if state in ("Open", "Fierce"):
            if state == "Fierce":
                O = [(u, min(v, -0.0035 + 0.42 * u)) for u, v in O]
            put("rim", [(u * 1.26, v * 1.42) for u, v in O], "#141511", 0.003); put("eye", O, EYE, 0.0058, EYE)
            put("spark", [(0.002 + 0.0058 * math.cos(a), -0.0035 + 0.0058 * math.sin(a) * (1 if state == "Open" else 0.6) - (0.002 if state == "Fierce" else 0)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "#F0FFEC", 0.0078, "#F0FFEC")
        else:
            put("lid", [(u * 1.24, v * 1.38) for u, v in O], BROWNDK, 0.003)
            L = {"Shut": [[(-0.023, -0.003), (0.0, -0.0105), (0.024, 0.003)]], "Smile": [[(-0.023, -0.0115), (0.001, 0.0045), (0.024, -0.002)]], "Squeeze": [[(0.023, 0.011), (0.004, 0.0), (-0.021, -0.006)], [(0.023, -0.012), (0.004, -0.0105), (-0.021, -0.0095)]]}[state]
            for j, q in enumerate(L):
                P = spline([(*c, 0.0) for c in q], n=11)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = 0.0038 * np.sin(np.linspace(0.3, math.pi - 0.3, 11))[:, None] ** 0.6
                put(f"line{j}", np.vstack([P + N * w, (P - N * w)[::-1]]), EYE, 0.0056, EYE)


def ecosentinel(src, out):
    from mathutils.bvhtree import BVHTree
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); P, F = k._fuse(VOXEL, 4); tree = BVHTree.FromPolygons(P.tolist(), F); N = np.zeros_like(P)
    for f in F:
        N[f] += np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    lattice(k, P, N); lights(b, tree); add_armour(b, tree); add_crown(b); add_face(b, tree)
    build_worn(b, ("light", "setting", "tailback", "back", "cell", "throat", "core"), voxel=VOXEL, smooth=4, band=0.006, wband=0.05)
    states(b, lambda s: lay(b, tree, s))
    k.export(out)


if __name__ == "__main__":
    ecosentinel(*args())
