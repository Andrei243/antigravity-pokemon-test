# Meduzaur (Carpathia No. 10159, Water / Poison) sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meduzaur.py -- <the export's Meduzaur.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10159-Meduzaur.jpg) and its brief (CP-dex-3b, "159"): Meduzel grown
# heavy: a tall bell that draws in at its top to a crown of eight points, a rib running down it from each; between the ribs a
# mark like a sun in rings; its lower part gathered in broad lobes; its own body within, veined with light, the eyes grown
# narrow; under the bell a ruffled skirt of deep violet, four frilled arms of the same, and a dozen long threads, pale broad
# ones and thin violet ones that curl at their ends. It is blue and violet all over, no part of it white.
#
# The bell, what is laid on it and the arms are meduzel.py's (Glass, trail).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

j = sibling("meduzel"); s = j.s
Glass, trail, body_within, eyes, UPZ, EYE, K, R = j.Glass, j.trail, j.body_within, j.eyes, j.UPZ, j.EYE, j.K, j.R
ramp, mix, tint, tress, build = j.ramp, j.mix, j.tint, j.tress, j.build

C = dict(glass="#AABBE8", top="#C3D0F2", teal="#93D3E8", lilac="#A094E0", low="#9AA6E0", rib="#CBD9F6", line="#6E78BC", crease="#8088CC", under="#6F6BB4", crown="#8E98D6", mark="#A184CC", marklit="#D3DDF6", markin="#BFD6F2", dome="#C9C8F0", domelilac="#A99BE0", stalk="#96AEE2", vein="#C8F2FA",
         ruff="#8E70C8", rufflit="#B797E4", ruffdk="#5E4598", pale="#B3C8EC", palelit="#C3D8F0", thread="#A48CDC", threadlit="#C0A6EC", edge="#7F88C8", light="#FBFEFF")
W = s.Swim(508, 400, 1060, 0, off=(0.0, 0.0, 0.632))
gauss = lambda a, m, w: np.exp(-((((a - m + 180) % 360 - 180) / w) ** 2))
ribs = lambda a, w: sum(gauss(a, 45 * i, w) for i in range(8))


def bulge(a, t):
    """The crown's points at the top, a rib down from each, and the lobes below."""
    rib = ribs(a, 5.5 + 4 * smoothstep(0.35, 0.0, t)); fade = smoothstep(0.62, 0.42, t) * smoothstep(0.1, 0.16, t); up = np.cos(np.radians(a * 8)); lobe = np.abs(np.cos(np.radians(a * 5.5 + 15))) ** 0.6
    lip = smoothstep(0.14, 0.2, t) * smoothstep(0.36, 0.24, t); lip = np.where(t < 0.2, smoothstep(0.1, 0.19, t), lip)
    return 0.014 * rib * fade + 0.014 * lip * up + 0.013 * (lobe - 0.7) * smoothstep(0.66, 0.92, t), 0.0175 * lip * up - 0.018 * lobe * smoothstep(0.86, 1, t)


def frill(k, name, path, wide, bone, turn=0.0, waves=5.0, seed=0.0, share=0.75):
    """A mouth arm: a band of violet down places of the picture, its two edges gathered in ruffles, drawn out at its end."""
    L = spline([W.deep(*p) for p in path], n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n0 = unit(*(EYE * math.cos(turn) + R * math.sin(turn))); S_ = np.cross(T, n0); S_ /= np.linalg.norm(S_, axis=1)[:, None]; N = np.cross(S_, T); g = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(wide)), wide) / W.px
    nu, nv = 70, 11; run = lambda A, u: np.stack([np.interp(u * 60, np.arange(61), A[:, i]) for i in range(3)], -1)
    def at(u, v):
        x = 2 * v - 1; w = np.interp(u * 60, np.arange(61), g); r = np.abs(x) ** 2; ph = 2 * math.pi * waves * u + seed + 1.3 * np.sign(x)
        return run(L, u) + run(S_, u) * (w * x * (1 + 0.2 * r * np.sin(ph * 1.0 + 0.7)))[..., None] + run(N, u) * (w * (0.42 * r * np.sin(ph) + 0.16 * (1 - r)))[..., None]
    Sh = outward(sheet(at, nu, nv, 0.011)); u, v = np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu); x = np.abs(2 * v - 1); ph = 2 * math.pi * waves * u + seed + 1.3 * np.sign(2 * v - 1)
    c = ramp(x, [(0, C["ruffdk"]), (0.16, C["ruff"]), (0.6, C["ruff"]), (1, C["rufflit"])]); c = mix(c, C["ruffdk"], 0.6 * smoothstep(0.3, 0.9, -np.sin(ph)) * smoothstep(0.35, 0.8, x)); tint(k, name, Sh, np.vstack([c, c]), bone, share=lambda P, h=share: {bone: h + 0 * P[:, 0], "body": 1 - h + 0 * P[:, 0]}, surface="skin")


def skirt(k, G):
    """The ruffled skirt under the rim: two falls gathered in deep waves, darker in their folds."""
    for i, (r0, r1, y0, y1, n, amp, tone) in enumerate(((214, 262, 470, 556, 19, 15, 0.0), (190, 226, 486, 592, 15, 14, -0.12))):
        nu, nv = 1 + n * 14, 9; o = W.o * (1, 1, 0); z = lambda y: W.o[2] + (W.cy - y) / W.px / j.C10
        def at(u, v):
            a = 2 * math.pi * u; w = np.sin(n * a + 0.9 * np.sin(2 * a)); q = smoothstep(0.05, 1.0, v); r = (r0 + (r1 - r0) * v ** 0.8 + amp * w * q) / W.px; y = y0 + (y1 - y0) * v + 9 * np.sin(n * a * 0.5 + i) * v + 7 * np.cos(n * a + 0.9 * np.sin(2 * a)) * q
            return o + (K * np.cos(a)[..., None] + R * np.sin(a)[..., None]) * r[..., None] + UPZ * z(y)[..., None]
        Sh = outward(sheet(at, nu, nv, 0.011)); u, v = np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu); a = 2 * math.pi * u; w = np.sin(n * a + 0.9 * np.sin(2 * a))
        c = ramp(0.5 + 0.5 * w + tone, [(0, C["ruffdk"]), (0.42, C["ruff"]), (0.8, C["ruff"]), (1, C["rufflit"])]); c = mix(c, C["rufflit"], 0.8 * smoothstep(0.8, 0.97, v)); c = mix(c, C["ruffdk"], 0.6 * smoothstep(0.35, 0.0, v)); tint(k, f"skirt{i}", Sh, np.vstack([c, c]), "body", surface="skin")


def narrow(u, v):
    """A narrow dark eye with a small light in it, violet below."""
    q = np.tile(srgb("#241A34"), (len(u), 1)); q[(v < -0.5) & (np.hypot(u, v) < 0.9)] = srgb("#5B4880"); q[np.hypot((u + 0.22) / 0.28, (v - 0.34) / 0.28) < 1] = srgb("#EDEBFB")
    return q


def great(src, out):
    c = C; k = Kit(src, coat="crystal")
    # from the floor of its crown over the points and down
    G = Glass(W, [(0, 0.5, 148), (0.08, 70, 144), (0.14, 108, 128), (0.2, 126, 106), (0.26, 136, 130), (0.34, 172, 166), (0.44, 219, 216), (0.55, 254, 280), (0.67, 271, 352), (0.78, 271, 408), (0.9, 248, 462), (1.0, 222, 486)], [(0.95, 0), (0.8, 480), (0.4, 460)], bulge=bulge, nt=64, na=264)
    def look(a, t, P):
        w = np.radians(a); q = ramp(t, [(0, c["crown"]), (0.13, c["crown"]), (0.19, c["rib"]), (0.27, c["top"]), (0.45, c["glass"]), (0.7, c["glass"]), (0.95, c["low"]), (1, c["lilac"])])
        q = mix(q, c["teal"], 0.9 * smoothstep(0.3, 0.95, 0.5 + 0.5 * np.cos(2 * w - 1.7)) * smoothstep(0.36, 0.5, t) * smoothstep(0.86, 0.68, t)); q = mix(q, c["lilac"], 0.95 * smoothstep(0.3, 0.95, 0.5 + 0.5 * np.cos(2 * w + 2.2)) * smoothstep(0.45, 0.62, t) * smoothstep(0.95, 0.8, t))
        f = smoothstep(0.6, 0.45, t) * smoothstep(0.2, 0.26, t); q = mix(q, c["crease"], 0.75 * f * (smoothstep(0.25, 0.6, ribs(a, 9)) - smoothstep(0.6, 0.8, ribs(a, 9)))); q = mix(q, c["rib"], 0.95 * f * smoothstep(0.55, 0.85, ribs(a, 7)))
        groove = smoothstep(0.22, 0.05, np.abs(np.cos(np.radians(a * 5.5 + 15)))); q = mix(q, c["line"], 0.85 * groove * smoothstep(0.72, 0.82, t)); hem = 0.76 + 0.03 * np.abs(np.cos(np.radians(a * 5.5 + 15))) ** 0.7; q = mix(q, c["crease"], 0.8 * np.exp(-((t - hem) / 0.008) ** 2))
        return mix(q, c["rib"], 0.7 * smoothstep(0.95, 0.975, t))
    G.lay(k, look, c["under"])
    # ---- the suns between its ribs
    spike = lambda h: 1 + 0.24 * np.maximum(np.cos(8 * h), 0) ** 3
    for i in range(8):
        a = 22.5 + 45 * i; one = lambda col: (lambda f, h: np.tile(srgb(c[col]), (len(f), 1)))
        G.stamp(k, f"sunray{i}", a, 0.455, (0.043, 0.043), one("mark"), rho=(0.02, 1), lift=0.0012, n=96, m=6, outline=spike, close=False); G.stamp(k, f"sunlit{i}", a, 0.455, (0.034, 0.034), one("marklit"), rho=(0.02, 1), lift=0.0019, n=40, m=5, close=False)
        G.stamp(k, f"sunring{i}", a, 0.455, (0.0265, 0.0265), one("mark"), rho=(0.02, 1), lift=0.0026, n=40, m=5, close=False); G.stamp(k, f"sunin{i}", a, 0.455, (0.0185, 0.0185), one("markin"), rho=(0.02, 1), lift=0.0033, n=36, m=4, close=False)
    # ---- the lights
    W.patch(k, G.tree, "glint", [(262, 344), (264, 316), (276, 296), (292, 292), (296, 306), (286, 330), (272, 350)], c["light"], "body", rings=4, n=36, lift=0.004, sides=(1,), surface="crystal"); W.patch(k, G.tree, "glintdot", [(262 + 11 * math.cos(q), 380 + 14 * math.sin(q)) for q in np.linspace(0, 6.28, 9)[:-1]], c["light"], "body", rings=3, n=24, lift=0.004, sides=(1,), surface="crystal")
    G.stamp(k, "glintback", 158, 0.62, (0.026, 0.042), lambda f, h: np.tile(srgb(c["light"]), (len(f), 1)), rho=(0.02, 1), lift=0.004, m=4, n=28)
    # ---- itself, within
    O = [(405, 386), (409, 350), (432, 322), (466, 306), (508, 300), (552, 308), (588, 332), (608, 362), (611, 390), (600, 408), (582, 424), (580, 456), (592, 486), (552, 498), (508, 496), (464, 498), (432, 486), (440, 456), (438, 424), (416, 406)]
    def within(V):
        p = W.shown(V); y = p[:, 1]; q = ramp(y, [(302, c["domelilac"]), (345, c["dome"]), (392, c["dome"]), (416, c["domelilac"]), (430, c["stalk"]), (500, c["stalk"])]); q = mix(q, c["vein"], 0.85 * smoothstep(0.5, 0.95, np.cos((p[:, 0] - 512) / 37 * math.pi * 2 + 1.0 * np.sin((y - 420) / 20) * np.sign(p[:, 0] - 512))) * smoothstep(420, 440, y)); side = np.abs(p[:, 0] - 511) + 6 * np.sin(y / 7); q = mix(q, c["low"], np.maximum(smoothstep(52, 70, side), smoothstep(462, 490, y)) * smoothstep(416, 432, y)); return mix(q, c["light"], inside(np.hypot((p[:, 0] - 456) / 22, (y - 330) / 11) - 1, 0.2))
    def rim(V): y = W.shown(V)[:, 1]; return mix(np.tile(srgb(c["line"]), (len(V), 1)), c["low"], smoothstep(410, 440, y))
    body_within(k, W, G.tree, O, within, rim, grow=4.5, lift=0.004)
    # ---- skirt, frilled arms, threads
    skirt(k, G)
    frill(k, "arm0", [(420, 500, 0.06), (404, 590, 0.07), (374, 660, 0.075), (388, 730, 0.08), (432, 778, 0.085), (460, 806, 0.085)], (24, 40, 38, 30, 16, 3), "tentacle7", seed=0.3)
    frill(k, "arm1", [(548, 500, 0.05), (566, 590, 0.055), (612, 650, 0.055), (670, 684, 0.055), (704, 728, 0.055), (708, 786, 0.05)], (24, 36, 36, 32, 20, 3), "tentacle1", seed=1.9)
    frill(k, "arm2", [(484, 500, -0.05), (480, 600, -0.055), (510, 670, -0.06), (552, 712, -0.065), (566, 756, -0.07)], (22, 34, 32, 22, 3), "tentacle4", seed=3.1)
    frill(k, "arm3", [(588, 500, -0.07), (600, 590, -0.08), (650, 640, -0.085), (668, 700, -0.09), (650, 760, -0.09)], (22, 34, 32, 22, 3), "tentacle3", seed=4.4)
    P, L = (c["pale"], c["pale"], c["palelit"], c["edge"]), (c["thread"], c["thread"], c["threadlit"], c["ruff"])
    for nm, bone, wd, tones, path in (
            ("t1", "tentacle6", (9, 12, 12, 15), P, [(322, 500, 0.0), (300, 556, 0.0), (246, 596, 0.0), (210, 654, 0.0), (216, 728, 0.0)]), ("t2", "tentacle5", (10, 14, 14, 12, 15), P, [(360, 500, -0.05), (330, 604, -0.05), (270, 684, -0.05), (246, 770, -0.045), (282, 834, -0.04), (326, 866, -0.04)]),
            ("t3", "tentacle7", (8, 10, 10, 9, 9, 9, 8), L, [(356, 500, 0.05), (316, 584, 0.055), (286, 660, 0.06), (316, 744, 0.065), (398, 798, 0.07), (462, 844, 0.075), (468, 896, 0.08), (428, 922, 0.08), (396, 894, 0.08), (412, 864, 0.08)]), ("t4", "tentacle7", (10, 14, 13, 14), P, [(440, 500, 0.03), (424, 600, 0.03), (442, 684, 0.03), (492, 736, 0.035), (512, 792, 0.035)]),
            ("t5", "tentacle0", (8, 10, 10, 10, 13), L, [(500, 500, 0.09), (490, 620, 0.095), (468, 710, 0.1), (488, 790, 0.1), (508, 852, 0.1), (482, 902, 0.1), (500, 962, 0.1)]), ("t6", "tentacle0", (11, 16, 16, 15, 15), P, [(490, 500, 0.075), (496, 600, 0.08), (560, 672, 0.09), (606, 744, 0.095), (598, 804, 0.095), (572, 850, 0.095)]),
            ("t7", "tentacle4", (8, 10, 10, 9, 9, 8), L, [(526, 500, -0.08), (538, 640, -0.08), (532, 740, -0.08), (510, 830, -0.07), (532, 902, -0.06), (578, 902, -0.055), (578, 870, -0.055), (556, 876, -0.055)]), ("t8", "tentacle1", (10, 15, 15, 14, 15), P, [(556, 500, 0.075), (558, 610, 0.08), (626, 654, 0.085), (706, 644, 0.085), (772, 636, 0.08), (806, 682, 0.075)]),
            ("t9", "tentacle2", (8, 11, 11, 15), L, [(620, 500, 0.02), (654, 588, 0.02), (720, 608, 0.02), (786, 580, 0.015), (842, 576, 0.01), (872, 624, 0.005)]), ("t10", "tentacle2", (10, 14, 14, 16), P, [(650, 500, 0.0), (700, 600, 0.0), (756, 680, 0.0), (756, 790, 0.0), (706, 902, 0.0)]),
            ("t11", "tentacle3", (8, 10, 10, 11), L, [(690, 500, -0.05), (758, 620, -0.05), (786, 712, -0.05), (728, 772, -0.05), (658, 802, -0.045), (640, 850, -0.04), (664, 886, -0.04)]), ("t12", "tentacle3", (8, 10, 10, 10), L, [(560, 500, -0.055), (548, 720, -0.05), (572, 796, -0.045), (612, 846, -0.04), (606, 908, -0.035), (574, 944, -0.03)])):
        trail(k, W, nm, path, wd, tones, bone, share=0.75, n=34)
    build(k)
    eyes(k, W, G, ((512, 384), (584, 378)), (0.0165, 0.0165), s.soft([(0.95, 0.42), (0.5, 0.9), (-0.1, 0.92), (-0.68, 0.6), (-1.0, 0.0), (-0.85, -0.6), (-0.3, -0.98), (0.35, -0.9), (0.85, -0.4)], 48), narrow, c["dome"], lift=0.007)
    k.export(out)


if __name__ == "__main__":
    great(*args())
