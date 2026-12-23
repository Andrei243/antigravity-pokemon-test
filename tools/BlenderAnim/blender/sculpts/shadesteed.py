# Shadesteed (No. 2897 of our own, grown from Spectrier) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shadesteed.py -- <the export's Shadesteed.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2897-Shadesteed.jpg) and the side view of its three-view sheet:
# Spectrier grown long in the leg and proud in the neck: black from nose to hock, its mane and tail gone to a pale blue
# fire that streams behind it, its hooves dissolving into smoke, and on its brow a black crown of antlers. Its eyes and
# nostrils are lights with nothing in them.
# Shared with its lot through sibling("shadesteed"): `blaze` (a tongue of cold fire, pale at its heart and deeper at its
# rim) and `antler` (a tined beam in one solid a tine).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
gl, M, Limb, ramp, Bird, cutout, so, ex, tone = ho.gl, ho.M, ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone

BLACK, LIT, DARK = "#262C37", "#3A4452", "#171B22"
FIRE = ((0, "#C9EEFC"), (0.4, "#93C6F2"), (0.75, "#68A0E2"), (1, "#4A80CC"))
SMOKE = ((0, "#93BEDC"), (0.35, "#6E93B2"), (0.7, "#4A6076"), (1, "#2C3746"))
GLOW = (0.12, 0.3, 0.6)
HORN = ("#1E242D", "#4C5866", "#10131A")
FRONT = (0.5, -0.82, 0.2)


# --- shared with the lot ---------------------------------------------------------------------------------------------
def blaze(b, name, pts, radii, bone, stops=FIRE, f=0.55, face=FRONT, n=22, seg=12, glow=GLOW, rim=0.5, streaks=3, seed=0.0):
    """A tongue of cold fire: a waved, flattened strand, paler along its heart and in the streaks that run up it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); R = np.maximum(np.interp(t, np.linspace(0, 1, len(radii)), radii), 0.0012); V, F = tube(L, R, seg=seg, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*face); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, c); S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-6)
    d = V - L[j]; u = (d * S[j]).sum(1) / R[j]; V = V - np.outer((d @ c) * (1 - f), c)
    g = np.clip(t[j] * 0.62 + rim * np.abs(u) ** 2.2 - 0.12 + 0.1 * np.sin(u * streaks * 2.2 + 7 * t[j] + seed), 0, 1)
    b.add(name, outward((V, F)), None, bone, tint=ramp(g, list(stops)), fuse=False, glow=glow, surface="skin")


def antler(b, name, pts, radii, tones, bone, mirror=False, seg=8, n=12, ref=(0, -1, 0.3), flat=0.8):
    """A beam or a tine: a smooth tapering horn that catches the light along its upper edge."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); V, F = tube(L, np.maximum(np.interp(t, np.linspace(0, 1, len(radii)), radii), 0.0014), seg=seg, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*ref)
    V = V - np.outer(((V - L[j]) @ c) * (1 - flat), c); V, F = outward((V, F)); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface="shell")


# --- the horse -------------------------------------------------------------------------------------------------------
TRUNK = Limb(M, [(0.275, 0.62, 0.05, 0, 0.05), (0.24, 0.612, 0.1, 0, 0.09), (0.16, 0.597, 0.13, 0, 0.114), (0.03, 0.572, 0.125, 0, 0.112), (-0.09, 0.562, 0.141, 0, 0.117), (-0.19, 0.572, 0.153, 0, 0.117), (-0.26, 0.585, 0.128, 0, 0.099), (-0.3, 0.592, 0.075, 0, 0.062)], ref=(0, 0, 1))
NECK = Limb(M, [(-0.2, 0.655, 0.125, 0, 0.09), (-0.243, 0.745, 0.092, 0, 0.066), (-0.276, 0.835, 0.066, 0, 0.053), (-0.302, 0.92, 0.056, 0, 0.05)])
FORE = Limb(M, [(-0.205, 0.57, 0.08, 0.07, 0.054), (-0.215, 0.464, 0.055, 0.074, 0.047), (-0.219, 0.372, 0.039, 0.075, 0.037), (-0.22, 0.3, 0.037, 0.075, 0.035), (-0.214, 0.24, 0.0265, 0.076, 0.0265), (-0.214, 0.15, 0.0255, 0.077, 0.0255), (-0.222, 0.07, 0.03, 0.078, 0.031), (-0.23, 0.045, 0.031, 0.078, 0.032)])
HIND = Limb(M, [(0.175, 0.585, 0.105, 0.066, 0.06), (0.17, 0.465, 0.078, 0.074, 0.055), (0.208, 0.378, 0.052, 0.076, 0.041), (0.243, 0.325, 0.041, 0.077, 0.035), (0.254, 0.27, 0.0285, 0.077, 0.0275), (0.25, 0.16, 0.0265, 0.078, 0.0265), (0.236, 0.07, 0.03, 0.079, 0.031), (0.228, 0.045, 0.031, 0.079, 0.032)])
SKULL = Limb(M, [(-0.292, 0.945, 0.045, 0, 0.045), (-0.33, 0.938, 0.066, 0, 0.057), (-0.378, 0.912, 0.063, 0, 0.053), (-0.424, 0.876, 0.046, 0, 0.041), (-0.468, 0.842, 0.04, 0, 0.037), (-0.492, 0.823, 0.03, 0, 0.029)], ref=(0, -0.6, 0.8))


def add_body(b):
    b.add("trunk", TRUNK.shape(28), BLACK, "body"); b.add("neck", NECK.shape(24), BLACK, "head"); b.add("skull", SKULL.shape(24), BLACK, "head")
    b.add("breast", ell((0.036, -0.235, 0.57), (0.058, 0.066, 0.11)), BLACK, "body", mirror=True)
    b.add("jaw", ell((0.024, -0.335, 0.885), (0.028, 0.045, 0.042)), BLACK, "head", mirror=True); b.add("lip", ell((0, -0.468, 0.808), (0.026, 0.03, 0.019), rot=(30, 0, 0)), BLACK, "head")
    b.add("fore", FORE.shape(20), BLACK, "leg{s}", mirror=True); b.add("hind", HIND.shape(20), BLACK, "hind{s}", mirror=True)
    # the light along the back, the breast and the haunch; the shade beneath
    b.paint(lambda P: 0.75 * smoothstep(0.6, 0.72, P[:, 2]) * (P[:, 1] > -0.18), LIT, on=["trunk", "hind"])
    b.paint(lambda P: 0.7 * np.exp(-((P[:, 1] - 0.17) / 0.05) ** 2 - ((P[:, 2] - 0.56) / 0.075) ** 2), LIT, on=["trunk", "hind"])
    b.paint(lambda P: 0.7 * np.exp(-((P[:, 1] + 0.2) / 0.04) ** 2 - ((P[:, 2] - 0.57) / 0.08) ** 2), LIT, on=["trunk", "fore"])
    b.paint(lambda P: 0.7 * smoothstep(0.52, 0.44, P[:, 2]) * (P[:, 2] > 0.38), DARK, on=["trunk"])
    b.paint(lambda P: 0.6 * smoothstep(0.055, 0.03, np.abs(P[:, 0])) * (P[:, 2] < 0.5), DARK, on=["fore", "hind"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.05, P[:, 2] - 0.9 - 0.5 * (P[:, 1] + 0.38)), LIT, on=["skull"])
    # below the knee the black goes to smoke, and at the hoof to light
    b.paint(lambda P: smoothstep(0.25, 0.1, P[:, 2]), "#5F82A2", on=["fore", "hind"]); b.paint(lambda P: smoothstep(0.12, 0.05, P[:, 2]), "#93BEDC", on=["fore", "hind"])


def add_feet(b):
    for tag, y, x, bone in (("fore", -0.234, 0.078, "leg"), ("hind", 0.224, 0.079, "hind")):
        for s, sd in ((1, "R"), (-1, "L")):
            G = []; th = np.linspace(0, 2 * math.pi, 18, endpoint=False)
            for z, k, f in ((0.066, 0.78, 0), (0.035, 0.92, 0.5), (0.006, 1.08, 1.0), (0, 1.04, 1.02)):
                G.append(np.array([(x * s + 0.036 * k * math.sin(a), y - 0.026 * f - 0.043 * k * math.cos(a) * (1.12 if math.cos(a) > 0 else 0.9), z) for a in th]))
            V, F = ex.solid(np.array(G)); b.add(f"{tag}hoof{sd}", (V, F), None, bone + sd, tint=ramp(V[:, 2] / 0.066 + 0.15 * np.sin(6 * np.arctan2(V[:, 0] - x * s, V[:, 1] - y)), [(0, "#B4D8EE"), (0.5, "#97C2E0"), (1, "#86AFCD")]), fuse=False, surface="skin")
            # wisps that leave the heel and curl up behind, none of them alike
            for i, (z, L, up, r, w) in enumerate(((0.037, 0.2, 0.004, 0.024, 1.7), (0.1, 0.2, 0.05, 0.0245, -1.8))):
                q = 1 + 0.18 * math.sin(2.3 * i + (0 if s > 0 else 1.9) + (tag == "hind")); L, up = L * q, up * q; p = np.array([x * s, y + 0.012, z]); sw = 0.013 * w; o = 0.03 * s if s > 0 else 0.012 * s
                P = [p, p + (o * 0.25, L * 0.24, up * 0.2 + sw), p + (o * 0.6, L * 0.48, up * 0.45 - sw * 0.8), p + (o, L * 0.72, up * 0.72 + sw * 0.5), p + (o * 1.2, L * 0.88, up * 0.95 + sw * 0.4 + 0.012), p + (o * 1.3, L * 1.02, up * 1.1 + 0.022)]
                blaze(b, f"{tag}wisp{sd}{i}", P, (r * 0.9, r * 1.05, r * 0.95, r * 0.8, r * 0.55, r * 0.1), bone + sd, stops=SMOKE, f=0.6, face=(0.95, -0.2, 0.2), n=20, seg=8, glow=None, rim=0.12, streaks=0)


def add_crown(b):
    A = lambda nm, P, R, m=True: antler(b, nm, P, R, HORN, "head", mirror=m)
    A("beam", [(0.012, -0.352, 0.985), (0.06, -0.345, 1.002), (0.118, -0.305, 1.02), (0.168, -0.262, 1.06), (0.196, -0.24, 1.125), (0.197, -0.235, 1.205)], (0.024, 0.0265, 0.0245, 0.021, 0.0145, 0.001))
    A("tine0", [(0.05, -0.348, 0.995), (0.066, -0.362, 1.05), (0.082, -0.352, 1.105), (0.078, -0.335, 1.175)], (0.022, 0.0195, 0.0135, 0.001))
    A("tine1", [(0.105, -0.312, 1.015), (0.122, -0.318, 1.06), (0.126, -0.302, 1.135)], (0.0205, 0.016, 0.001))
    A("tine2", [(0.022, -0.365, 0.985), (0.034, -0.392, 1.025), (0.034, -0.39, 1.095)], (0.0185, 0.016, 0.001))
    A("tine3", [(0.15, -0.28, 1.04), (0.185, -0.29, 1.065), (0.203, -0.285, 1.105)], (0.014, 0.0105, 0.001))
    # the plate the crown stands on: points down over the brow
    V, F = outward(ell((0, -0.345, 0.982), (0.046, 0.034, 0.018), rot=(24, 0, 0), sub=3)); b.add("crownbase", (V, F), None, "head", tint=tone(V, F, HORN), fuse=False, surface="shell")
    A("point", [(0, -0.35, 0.992), (0, -0.388, 0.972), (0, -0.415, 0.94)], (0.018, 0.0145, 0.001), False); A("mid", [(0, -0.36, 0.985), (0, -0.375, 1.02), (0, -0.37, 1.055)], (0.014, 0.0105, 0.001), False)
    b.add("ear", outward(ell((0.047, -0.288, 0.985), (0.015, 0.011, 0.04), rot=(-22, 38, 0), deform=lambda V: V * np.stack([np.where(V[:, 2] > 0, 1 - 0.8 * np.clip(V[:, 2], 0, 1) ** 1.3, 1)] * 2 + [np.ones(len(V))], 1), sub=2)), BLACK, "head", fuse=False, mirror=True)


def add_fire(b):
    n = 0
    # the mane: great tongues from poll to withers, one behind another, that rise, swell and break into points behind; the sheet of them turns toward +X
    turn = lambda p, o: np.array([o + 0.42 * max(p[0] + 0.27, 0), p[0], p[1]])
    for i, (P, R, o) in enumerate((
            ([(-0.3, 0.955), (-0.27, 1.03), (-0.2, 1.085), (-0.12, 1.075), (-0.05, 1.125)], (0.045, 0.06, 0.055, 0.034, 0.001), 0.0),
            ([(-0.29, 0.94), (-0.22, 0.99), (-0.12, 1.02), (-0.02, 1.0), (0.05, 1.055), (0.11, 1.065)], (0.05, 0.07, 0.066, 0.046, 0.026, 0.001), 0.012),
            ([(-0.275, 0.9), (-0.19, 0.935), (-0.09, 0.945), (0.01, 0.93), (0.08, 0.965), (0.125, 1.01)], (0.05, 0.07, 0.066, 0.045, 0.024, 0.001), -0.012),
            ([(-0.26, 0.85), (-0.18, 0.865), (-0.09, 0.87), (-0.01, 0.85), (0.06, 0.875), (0.1, 0.925)], (0.05, 0.066, 0.058, 0.04, 0.022, 0.001), 0.014),
            ([(-0.235, 0.79), (-0.17, 0.8), (-0.1, 0.795), (-0.03, 0.775), (0.03, 0.8), (0.055, 0.85)], (0.045, 0.056, 0.048, 0.034, 0.018, 0.001), -0.01),
            ([(-0.2, 0.735), (-0.14, 0.745), (-0.08, 0.73), (-0.03, 0.735), (0.01, 0.775)], (0.034, 0.042, 0.034, 0.02, 0.001), 0.008))):
        blaze(b, f"mane{n}", [turn(p, o) for p in P], R, "head", f=0.62, n=24, seg=14, seed=i * 1.4, face=(0.75, -0.6, 0.25)); n += 1
    # the points: from between the great tongues, up and back
    for i, (P, r, o) in enumerate((([(-0.24, 1.06), (-0.19, 1.13), (-0.13, 1.135), (-0.1, 1.17)], 0.026, 0.03), ([(-0.13, 1.03), (-0.05, 1.07), (0.0, 1.115), (0.055, 1.12)], 0.027, -0.03), ([(-0.05, 0.97), (0.04, 0.96), (0.1, 0.935), (0.15, 0.965)], 0.026, 0.03),
                                    ([(-0.04, 0.88), (0.03, 0.835), (0.085, 0.84), (0.115, 0.88)], 0.023, -0.02), ([(-0.09, 0.79), (-0.03, 0.735), (0.03, 0.735), (0.06, 0.775)], 0.02, 0.02), ([(-0.28, 1.0), (-0.255, 1.08), (-0.22, 1.105), (-0.215, 1.15)], 0.024, -0.035))):
        blaze(b, f"point{n}", [turn(p, o) for p in P], (r, r * 1.05, r * 0.62, 0.001), "head", f=0.65, n=16, seg=9, seed=i * 2.2, face=(0.75, -0.6, 0.25)); n += 1
    # licks of it that lie on the sides of the neck, their points turned forward
    for i, (y, z) in enumerate(((-0.265, 0.875), (-0.243, 0.815), (-0.213, 0.76))):
        for s in (1, -1):
            blaze(b, f"side{i}{s}", [(0.02 * s, y + 0.055, z + 0.02), (0.05 * s, y + 0.03, z + 0.01), (0.062 * s, y - 0.003, z - 0.016), (0.056 * s, y - 0.012, z - 0.052)], (0.024, 0.026, 0.017, 0.001), "head", f=0.6, n=12, seg=9, face=(s, -0.1, 0.3), seed=i)
    # the tail: one great S and what breaks from it
    C = [(0, 0.225, 0.685), (0.015, 0.285, 0.735), (0.045, 0.355, 0.715), (0.066, 0.372, 0.61), (0.075, 0.352, 0.5), (0.1, 0.375, 0.405), (0.145, 0.45, 0.4), (0.18, 0.51, 0.48), (0.2, 0.55, 0.575)]
    blaze(b, "tail", C, (0.034, 0.052, 0.062, 0.066, 0.066, 0.062, 0.047, 0.027, 0.001), "tail", f=0.68, n=36, seg=16, face=(0.72, -0.65, 0.2), streaks=3)
    for i, (P, r) in enumerate((([(0.005, 0.25, 0.7), (0.0, 0.27, 0.775), (0.012, 0.3, 0.8), (0.018, 0.305, 0.845)], 0.025), ([(0.03, 0.33, 0.735), (0.045, 0.38, 0.775), (0.06, 0.43, 0.75), (0.075, 0.465, 0.765)], 0.027), ([(0.06, 0.37, 0.67), (0.085, 0.43, 0.65), (0.1, 0.455, 0.585), (0.125, 0.5, 0.575)], 0.027),
                                 ([(0.06, 0.35, 0.53), (0.045, 0.315, 0.46), (0.055, 0.315, 0.39), (0.075, 0.34, 0.345)], 0.024), ([(0.095, 0.37, 0.41), (0.12, 0.42, 0.345), (0.155, 0.48, 0.345), (0.175, 0.52, 0.385)], 0.027), ([(0.135, 0.43, 0.42), (0.14, 0.45, 0.5), (0.155, 0.475, 0.53), (0.155, 0.475, 0.585)], 0.023), ([(0.15, 0.46, 0.4), (0.185, 0.53, 0.415), (0.205, 0.565, 0.47)], 0.022))):
        blaze(b, f"tail{i}", P, (r, r * 1.05, r * 0.6, 0.001) if len(P) == 4 else (r, r * 0.8, 0.001), "tail", f=0.65, n=15, seg=9, face=(0.72, -0.65, 0.2), seed=i * 1.9)


def add_face(b, tree):
    for s in (1, -1):
        f = so.Face(tree, (0.026, -0.483, 0.848), (0.7, -0.7, 0.15), s); a = 0.0085
        b.add(f"nostril{s}", cutout(f.at, [(x * a, y * a) for x, y in ((-0.6, -1.2), (-0.9, 0.0), (-0.2, 1.5), (0.4, 0.7), (0.9, 0.2), (0.2, -0.6))], 0.002, 0.006, 0.01), "#A9DBF8", "head", fuse=False, surface="skin", glow=GLOW)


def shadesteed(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0078)
    add_face(b, tree); add_feet(b); add_crown(b); add_fire(b)
    def weigh(P, W, bi):                                                      # the neck follows the head more and more on its way up
        a, c = np.array([0, -0.19, 0.64]), np.array([0, -0.3, 0.92]); h = W[:, bi["head"]] * (1 - smoothstep(0.1, 0.6, (P - a) @ (c - a) / ((c - a) @ (c - a)))); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh
    b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.045)
    almond = [(-1.0, -0.5), (-0.45, 0.25), (0.1, 0.72), (0.5, 0.6), (1.0, 0.25), (0.55, -0.45), (0.0, -0.85), (-0.55, -0.8)]
    look = lambda u, v: ramp(np.hypot(u, v), [(0, "#F2FCFF"), (0.55, "#D2F1FE"), (1, "#8FCBF4")])
    ex.eyes_of(b, tree, (0.053, -0.372, 0.924), (0.86, -0.5, 0.12), (0.0405, 0.03), almond, [(None, look, GLOW)], "#3F78AE", brow=(0.05, 0.5), line=0.32, rim=1.3, shut="#A9DBF8")
    k.export(out)


if __name__ == "__main__":
    shadesteed(*args())
