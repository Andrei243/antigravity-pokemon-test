# Orbweavix (No. 2168 of our own, grown from Ariados) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orbweavix.py -- <the export's Orbweavix.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2168-Orbweavix.jpg): Ariados become a great weaver: an abdomen as
# large as all the rest of it held high behind, striped in purple, red and black under a spiral web drawn in yellow that
# runs out to violet; a small angry red head with a long white horn curving up from its brow, yellow eyes, dark fangs
# and pincers dipped in gold; six long jointed legs banded in red, black and pale yellow; and strung between its hind
# legs, bound to them in turns of thread, the round white web it carries.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, polygon, ring_band, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

RED, RED2, DARK, YELLOW = "#B93B32", "#8E2C2A", "#2B1A24", "#E9E09A"
PURPLE, FLAME, LINE_Y, LINE_V = "#8B4394", "#B4392F", "#F4C65E", "#A65BC0"
HORN, FANG, GOLD, EYE, THREAD, INK = "#EFE6EA", "#4A2440", "#E8C468", "#FFE24A", "#F3F5FA", "#1E1018"

H, HR = np.array([0, -0.215, 0.305]), np.array([0.088, 0.085, 0.076])            # the head
AB, ABR = np.array([0, 0.185, 0.435]), np.array([0.208, 0.215, 0.205])          # the abdomen
HUB = unit(0.0, -0.52, 0.85)                                                       # where its web begins, over the front
HX = np.array([1.0, 0, 0]); HY = np.cross(HUB, HX)


def banded(b, name, bone, pts, radii, bands, seg=12, per=8, mirror=True):
    """A round limb whose colour changes at crisp lines: bands is [(share of the length, colour)...] in order."""
    P = spline(pts, per=per); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]
    t = list(s)
    for e, _ in bands[:-1]:
        t += [e - 0.0012, e + 0.0012]
    t = np.sort(np.array(t))
    Q = np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1)
    R = np.interp(t, *zip(*radii))
    V, F = tube(Q, R, seg=seg, per=1)
    at = np.concatenate([[0, 0], t, [1, 1]]); at = np.concatenate([np.repeat(at, seg), [0, 1]])
    C = np.zeros((len(V), 3))
    lo = -1.0
    for e, c in bands:
        C[(at > lo) & (at <= e)] = srgb(c); lo = e
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")


# ---- the abdomen and the web drawn on it ----------------------------------------------------------------------------------
def on_ab(th, ph, lift=0.0):
    """A point of the abdomen th from the web's hub, ph round it."""
    th, ph = np.broadcast_arrays(np.asarray(th, float), np.asarray(ph, float))
    d = HUB * np.cos(th)[..., None] + (HX * np.cos(ph)[..., None] + HY * np.sin(ph)[..., None]) * np.sin(th)[..., None]
    n = d / ABR; n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return AB + d * ABR + n * lift


def skin(V):
    """The colours of the abdomen: stripes round the hub, purple about it and red farther off, on black."""
    d = (V - AB) / ABR; d = d / np.linalg.norm(d, axis=1, keepdims=True)
    th = np.arccos(np.clip(d @ HUB, -1, 1)); ph = np.arctan2(d @ HY, d @ HX)
    w = 0.34 * np.sin(3 * ph + 0.7) + 0.24 * np.sin(5 * ph - 1.1) + 0.12 * np.sin(11 * ph + 3 * th)
    f = np.sin(2 * math.pi * (th / 0.42) + 2.6 * w)
    m = smoothstep(-0.28, 0.12, f + 0.35 * np.sin(4 * ph + 2.2 * th))
    violet = smoothstep(1.25, 0.8, th + 0.22 * np.sin(4 * ph + 1.0))
    col = srgb(FLAME) + (srgb(PURPLE) - srgb(FLAME)) * violet[:, None]
    C = srgb(DARK) + (col - srgb(DARK)) * m[:, None]
    under = smoothstep(-0.52, -0.66, d[:, 2])
    return C + (srgb("#5C2028") - C) * under[:, None]


def add_abdomen(b):
    V, F = ell(AB, ABR, sub=6)
    b.add("abdomen", outward((V, F)), None, "body", tint=skin(V), fuse=False, surface="shell")
    # its plated underside and the spinneret at its end
    for i, (y, w) in enumerate(((0.1, 0.12), (0.19, 0.13), (0.28, 0.11))):
        q = np.clip(1 - ((y - AB[1]) / ABR[1]) ** 2, 0, 1) ** 0.5
        L = [AB + np.array([math.sin(a) * ABR[0] * q, y - AB[1], -math.cos(a) * ABR[2] * q]) for a in np.linspace(-0.75, 0.75, 7)]
        b.add(f"fold{i}", outward(tube(L, [0.002, 0.009, 0.011, 0.011, 0.011, 0.009, 0.002], seg=8, per=3)), "#73282E", "body", fuse=False, surface="shell")
    b.add("spinneret", outward(tube([AB + (0, 0.17, -0.1), AB + (0, 0.205, -0.15), AB + (0, 0.215, -0.185)], [0.05, 0.034, 0.006], seg=14, per=5)), DARK, "body", fuse=False, surface="shell")
    # the web: its spokes, and one thread that winds out over them, sagging from spoke to spoke
    m = 12
    def tone(th):
        return ramp(np.clip(th, 0, 2.4), [(0, "#FFD66A"), (0.75, LINE_Y), (1.05, "#C98A8E"), (1.3, LINE_V), (2.4, "#7F48A0")])
    def thread(name, th, ph, r):
        P = on_ab(th, ph, 0.001)
        V, F = tube(P, r, seg=6, per=1)
        t = np.concatenate([[th[0]] * 2, th, [th[-1]] * 2]); t = np.concatenate([np.repeat(t, 6), [th[0], th[-1]]])
        b.add(name, outward((V, F)), None, "body", tint=tone(t), fuse=False)
    for i in range(m):
        end = 2.05 if i % 2 == 0 else 1.75
        th = np.linspace(0.03, end, 26)
        thread(f"spoke{i}", th, np.full(26, 2 * math.pi * i / m) + 0.05 * np.sin(th * 2.2 + i), np.interp(th, [0, 1.2, end], [0.0058, 0.0062, 0.0025]))
    turns, k = 7, 5
    j = np.arange(turns * m * k + 1); u = j / (m * k)
    th = 0.1 + 0.115 * u + 0.0175 * u * u
    th = th * (1 - 0.11 * np.sin(math.pi * (j % k) / k))
    thread("spiral", th, 2 * math.pi * u, np.interp(th, [0, 0.4, 1.6, 2.0], [0.0035, 0.0046, 0.0052, 0.004]))
    b.add("hub", outward(ell(on_ab(0.0, 0.0, 0.0), (0.019, 0.019, 0.019), sub=3)), "#FFD66A", "body", fuse=False)


# ---- thorax and head --------------------------------------------------------------------------------------------------------
def add_front(b):
    b.add("thorax", ell((0, -0.065, 0.315), (0.1, 0.115, 0.082)), RED, "body")
    b.add("waist", tube([(0, 0.0, 0.32), (0, 0.06, 0.345)], [0.07, 0.075]), DARK, "body")
    b.add("head", ell(H, HR), RED, "head")
    b.add("face", ell(H + (0, -0.03, -0.03), (0.07, 0.062, 0.05)), DARK, "head")
    for i, (y, x) in enumerate(((-0.13, 0.075), (-0.055, 0.092), (0.02, 0.08))):                       # where the legs join
        b.add(f"coxa{i}", ell((x, y, 0.285), (0.034, 0.034, 0.034)), RED2, ("leg{s}", "mid{s}", "hind{s}")[i], mirror=True)
    # flames of purple and black over the thorax, a few yellow veins
    def back(P):
        a = np.arctan2(P[:, 0], P[:, 2] - 0.27)
        return smoothstep(0.05, 0.4, np.sin(P[:, 1] * 95 + 3.2 * np.abs(a)) + 0.15) * (P[:, 2] > 0.33) * (P[:, 1] > -0.15)
    b.paint(back, DARK, on=["thorax", "waist"])
    b.paint(lambda P: 0.9 * smoothstep(0.35, 0.8, np.cos(P[:, 1] * 95 + 3.2 * np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.27)))) * (P[:, 2] > 0.35) * (P[:, 1] > -0.14), PURPLE, on=["thorax"])
    b.paint(lambda P: 0.85 * smoothstep(0.012, 0.03, H[2] - 0.01 - P[:, 2] + 0.1 * (P[:, 1] - H[1])), DARK, on=["head"])
    for s in (1, -1):
        for i, L in enumerate((((0.006, -0.135), (0.028, -0.1), (0.05, -0.045), (0.058, 0.01)), ((0.006, -0.115), (0.012, -0.06), (0.018, 0.0)))):
            P = [np.array([x * s, y, 0.315 + 0.082 * math.sqrt(max(1 - (x / 0.1) ** 2 - ((y + 0.065) / 0.115) ** 2, 0.02)) + 0.0005]) for x, y in L]
            b.add(f"vein{i}{s}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.4, 1], [0.0055, 0.0055, 0.002]), seg=6, per=5)), LINE_Y, "body", fuse=False)
    # the horn: long, from the brow forward and up in a curve; two nubs behind it
    L = [H + p for p in ((0, -0.03, 0.045), (0, -0.09, 0.056), (0, -0.165, 0.07), (0, -0.235, 0.104), (0, -0.285, 0.16))]
    V, F = tube(L, [0.038, 0.0335, 0.026, 0.0155, 0.0015], seg=18, per=7)
    C = ramp(np.clip((H[1] - 0.05 - V[:, 1]) / 0.12, 0, 1), [(0, "#D9BFC8"), (0.6, HORN), (1, "#FBF7F8")])
    b.add("horn", outward((V, F)), None, "head", tint=C, fuse=False, surface="shell")
    b.add("nub", outward(tube([H + (0.042, -0.018, 0.058), H + (0.049, -0.024, 0.084), H + (0.054, -0.032, 0.103)], [0.0155, 0.011, 0.0015], seg=10)), HORN, "head", fuse=False, mirror=True, surface="shell")
    # two fat fangs under the face and a pincer at each side of them
    def dipped(name, pts, radii, c0, mirror=True):
        V, F = tube(pts, radii, seg=12, per=6); S = spline(pts, per=10); j = ((V[:, None] - S[None]) ** 2).sum(2).argmin(1) / (len(S) - 1)
        b.add(name, outward((V, F)), None, "head", tint=ramp(j, [(0, c0), (0.45, c0), (0.72, "#B98A5A"), (1, "#F0D684")]), fuse=False, mirror=mirror, surface="shell")
    dipped("fang", [H + p for p in ((0.027, -0.07, -0.04), (0.03, -0.1, -0.075), (0.028, -0.108, -0.115), (0.016, -0.1, -0.15))], [0.027, 0.0265, 0.0175, 0.002], "#6A3A66")
    dipped("palp", [H + p for p in ((0.06, -0.04, -0.045), (0.09, -0.075, -0.07), (0.094, -0.105, -0.115), (0.07, -0.118, -0.15))], [0.0195, 0.0185, 0.0145, 0.002], RED)


# ---- the legs, and the web carried by the hindmost --------------------------------------------------------------------------
LEGS = {"leg{s}": ((0.075, -0.13, 0.285), (0.19, -0.215, 0.425), (0.225, -0.335, 0.2), (0.24, -0.38, 0.004)),
        "mid{s}": ((0.09, -0.05, 0.285), (0.262, -0.045, 0.455), (0.35, -0.05, 0.215), (0.375, -0.05, 0.004)),
        "hind{s}": ((0.08, 0.02, 0.29), (0.255, 0.15, 0.45), (0.27, 0.31, 0.215), (0.27, 0.362, 0.004))}


def add_legs(b):
    for bone, (hip, knee, ank, tip) in LEGS.items():
        hip, knee, ank, tip = (np.array(p) for p in (hip, knee, ank, tip)); n = bone[:3]
        up = np.array([0, 0, 1.0])
        banded(b, f"femur{n}", bone, [hip, (hip + knee) / 2 + up * 0.012, knee + up * 0.002], ((0, 0.021), (0.5, 0.0235), (1, 0.024)), [(0.3, DARK), (0.52, YELLOW), (0.72, DARK), (1, RED)])
        banded(b, f"tibia{n}", bone, [knee, (knee + ank) / 2 + (0.007, 0, 0.004), ank], ((0, 0.024), (0.12, 0.0245), (0.9, 0.019), (1, 0.0205)), [(0.2, RED), (0.42, DARK), (0.7, YELLOW), (0.95, DARK), (1, RED2)])
        foot = ank + (tip - ank) * 0.83
        banded(b, f"tarsus{n}", bone, [ank, (ank + foot) / 2, foot], ((0, 0.0165), (0.1, 0.0175), (0.9, 0.0145), (1, 0.0155)), [(0.5, RED), (1, DARK)])
        d = unit(*(tip - foot))
        b.add(f"claw{n}", outward(tube([foot - d * 0.004, foot + (tip - foot) * 0.5 + (0, 0.004, 0), tip + d * -0.002], [0.0145, 0.0115, 0.002], seg=10, per=4)), DARK, bone, fuse=False, mirror=True, surface="shell")


def add_web(b):
    """The web between the hind legs, in one plane that both cameras see broad, bound to the legs in turns of thread."""
    _, knee, ank, tip = (np.array(p) for p in LEGS["hind{s}"])
    on = lambda t, s: ((knee + (ank - knee) * t) if t <= 1 else (ank + (tip - ank) * (t - 1))) * (s, 1, 1)
    c = np.array([0.0, 0.335, 0.135])
    ends = [on(1.72, 1), on(1.3, 1), on(0.86, 1), np.array([0.12, 0.3, 0.325]), np.array([0.0, 0.31, 0.275]), np.array([-0.12, 0.3, 0.325]), on(0.86, -1), on(1.3, -1), on(1.72, -1),
            np.array([-0.105, 0.36, 0.024]), np.array([0.105, 0.36, 0.024])]
    P, L = [], []
    def strand(a, z, r):
        P.append(outward(tube([a, (a + z) / 2, z], [r, r, r], seg=6, per=1)))
    for e in ends:
        strand(c, np.array(e), 0.0076)
    for e in ((8, 9), (9, 10), (10, 0)):                                               # the lower rim, from foot to foot
        strand(np.array(ends[e[0]]), np.array(ends[e[1]]), 0.0076)
    lim = [np.linalg.norm(np.array(e) - c) for e in ends]
    for q in (0.32, 0.6, 0.87):
        R = [c + (np.array(e) - c) * min(q, q * 0.235 / l * (0.9 if l > 0.235 else 1.0)) for e, l in zip(ends, lim)]
        for i in range(len(R)):
            a, z = R[i], R[(i + 1) % len(R)]; m = (a + z) / 2 + (c - (a + z) / 2) * 0.1
            P.append(outward(tube([a, m, z], [0.0066] * 3, seg=6, per=2)))
    V, F, o = [], [], 0
    for v, f in P:
        V.append(v); F += [[i + o for i in g] for g in f]; o += len(v)
    b.add("web", (np.vstack(V), F), THREAD, "body", fuse=False, glow=THREAD)
    b.add("webheart", outward(ell(c, (0.013, 0.008, 0.013), sub=2)), THREAD, "body", fuse=False, glow=THREAD)
    for s, nm in ((1, "R"), (-1, "L")):
        for i, t in enumerate((0.86, 1.3, 1.72)):
            d = (ank - knee) if t < 1 else (tip - ank); d = unit(*(d * (s, 1, 1)))
            for j in (-1, 1):
                b.add(f"wrap{i}{j}{nm}", ring_band(on(t, s) + d * 0.0055 * j, d, 0.0225 if t < 1 else 0.0195, 0.0065, thick=0.005, nu=25), THREAD, f"hind{nm}", fuse=False)


ALMOND = [(-1.0, -0.72), (-0.5, -0.02), (0.05, 0.42), (0.6, 0.78), (1.0, 0.86), (0.98, 0.1), (0.62, -0.55), (0.05, -0.92), (-0.55, -0.98)]


def look(u, v):
    r = np.hypot(u, v + 0.05)
    c = ramp(np.clip(r, 0, 1), [(0, "#FFFBC8"), (0.4, "#FFEE74"), (0.75, EYE), (1, "#F59A2A")])
    c[np.hypot((u + 0.1) / 0.17, (v + 0.12) / 0.62) < 1] = srgb(INK)
    return c


def orbweavix(src, out):
    k = Kit(src, coat="shell")
    b = Bird(k)
    add_abdomen(b)
    add_front(b)
    add_legs(b)
    add_web(b)
    for i, (d, r) in enumerate((((0.9, -0.2, 0.52), 0.0105), ((0.6, -0.55, 0.66), 0.0085))):                       # the lesser eyes
        p, n = on_ell(H, HR, d)
        k.decal(p, n, (r * 1.45, r * 1.45), INK, eps=0.003, rings=4, segs=24, mirror=True)
        k.decal(p, n, (r, r), EYE, eps=0.0045, rings=4, segs=24, mirror=True)
    b.build(voxel=0.0068, smooth=4, band=0.008, wband=0.04)
    n = unit(0.66, -0.74, 0.08)
    p, _ = on_ell(H + (0, 0, 0.004), HR, n)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.037, 0.0285), ALMOND, look, "#8E2C2A", INK if state in ("Open", "Fierce") else "#F2C860", rimwide=1.3, shut=1.0, line=0.19, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    orbweavix(*args())
