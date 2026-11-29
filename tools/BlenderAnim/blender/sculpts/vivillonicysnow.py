# Vivillon's wing patterns (plan 48, the variant forms): the Icy Snow Pattern, and the family's function and table
# for the other eighteen, each of which is a script of a few lines that calls vivillon(src, out, "<Pattern>").
#   blender --background --factory-startup --python sculpts/vivillonicysnow.py -- <Vivillon-Icy-Snow.glb> <out.glb>
#
# Built by the kit's variant() over vivillon.py (the Meadow Pattern), which is run whole as it stands (it has no
# build function): the body, head, face, feelers and the five eye states are the base's to the byte; the base's wing
# plates (every part named upper* and lower*) are left out and each pattern's are laid in their place by the base's
# own wing outline and fan (sibling("vivillon").fan, .plate, .UPPER, .LOWER), stacked as the base stacks them: the
# dark rim the whole outline, the edge band over it to 0.94 of the outline, the ground over that to the edge's inner
# share, then the marks, each a slab a little thicker than the one before so it shows on both faces.
#
# A pattern is a row of PATTERNS, its colours read off the form's 3D picture (form_Vivillon-<Pattern>_3d.png) beside
# the art:
#   g   the ground (both wings; lg the lower wing's where it differs)
#   e   the edge band, from ew (share of the outline, 0.78 unless said) to 0.94 (le the lower wing's); none: the ground
#   f   the frame, the dark rim at the very edge
#   m   the marks: (wing, colour, along0, along1, across0, across1), wing "u" upper, "l" lower, "b" both; along is the
#       share of the wing's outline from its root (0) to its edge (1), across the share of the wing's span from its
#       outer, level side (0) to its side by the body (1: straight up for the upper wing, straight down for the lower).
#       A seventh element "abs" reads along as a radius in units from the wing's root (the Poke Ball's rings).
#   Fine marks the game's 150 pixels can't show are left out; the ground and the largest marks are kept.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

DARK = "#2A282C"

PATTERNS = {
    # white wings with grey squares; a band of pale grey round the lower wing's root
    "Icy-Snow": dict(g="#F4F4F6", f=DARK, m=[
        ("u", "#BEBEC4", 0.42, 0.54, 0.12, 0.22), ("u", "#BEBEC4", 0.62, 0.74, 0.36, 0.46),
        ("u", "#BEBEC4", 0.5, 0.62, 0.66, 0.76), ("u", "#BEBEC4", 0.8, 0.9, 0.2, 0.3),
        ("u", "#BEBEC4", 0.8, 0.9, 0.56, 0.64), ("l", "#D2D2D8", 0.28, 0.5, 0.0, 1.0),
        ("l", "#BEBEC4", 0.62, 0.74, 0.3, 0.42)]),
    # royal blue with white squares; the lower wing blue at its root, a bright blue band, white beyond
    "Polar": dict(g="#1840A8", f=DARK, le="#F2F4F8", ew=0.66, m=[
        ("u", "#F4F6FA", 0.42, 0.54, 0.12, 0.22), ("u", "#F4F6FA", 0.62, 0.74, 0.36, 0.46),
        ("u", "#F4F6FA", 0.5, 0.62, 0.66, 0.76), ("u", "#F4F6FA", 0.8, 0.9, 0.2, 0.3),
        ("u", "#F4F6FA", 0.8, 0.9, 0.56, 0.64), ("u", "#F4F6FA", 0.3, 0.4, 0.45, 0.55),
        ("l", "#2A90E6", 0.5, 0.66, 0.0, 1.0)]),
    # pale ice blue with white squares; the lower wing a deeper blue, a white band and pale blue at its edge
    "Tundra": dict(g="#C6E4F6", lg="#6EB6EA", f=DARK, le="#C6E4F6", ew=0.8, m=[
        ("u", "#F6FAFC", 0.42, 0.54, 0.12, 0.22), ("u", "#F6FAFC", 0.62, 0.74, 0.36, 0.46),
        ("u", "#F6FAFC", 0.5, 0.62, 0.66, 0.76), ("u", "#F6FAFC", 0.8, 0.9, 0.2, 0.3),
        ("u", "#F6FAFC", 0.8, 0.9, 0.56, 0.64), ("l", "#F6FAFC", 0.64, 0.8, 0.0, 1.0)]),
    # yellow, an orange edge; red and black blocks by the upper tip; the lower wing's edge orange with a yellow line
    "Continental": dict(g="#F6D838", f=DARK, e="#E2861C", ew=0.8, le="#E2861C", m=[
        ("l", "#E2861C", 0.56, 0.8, 0.0, 1.0), ("l", "#F6C830", 0.68, 0.74, 0.0, 1.0),
        ("u", "#C82A1E", 0.56, 0.68, 0.5, 0.62), ("u", "#2A1C1A", 0.64, 0.74, 0.6, 0.7),
        ("u", "#C82A1E", 0.7, 0.8, 0.7, 0.8), ("u", "#E2861C", 0.6, 0.7, 0.72, 0.82)]),
    # teal green, a deep green edge; light green and red blocks by the upper tip; light green arcs on the lower wing
    "Garden": dict(g="#1FAA86", f=DARK, e="#13744E", ew=0.86, m=[
        ("u", "#A8DC62", 0.6, 0.74, 0.5, 0.62), ("u", "#C42A3A", 0.62, 0.72, 0.62, 0.72),
        ("u", "#A8DC62", 0.72, 0.84, 0.66, 0.78), ("u", "#C42A3A", 0.48, 0.58, 0.58, 0.66),
        ("l", "#A8DC62", 0.68, 0.8, 0.12, 0.42), ("l", "#A8DC62", 0.68, 0.8, 0.56, 0.88)]),
    # deep purple, a lilac edge (broad on the lower wing); orange and red blocks by the upper tip
    "Elegant": dict(g="#4E4498", f=DARK, e="#E8B8EA", ew=0.84, le="#E8B8EA", m=[
        ("l", "#E8B8EA", 0.64, 0.84, 0.0, 1.0), ("l", "#C890D4", 0.7, 0.76, 0.0, 1.0),
        ("u", "#E8302C", 0.56, 0.7, 0.56, 0.7), ("u", "#F2A24E", 0.66, 0.78, 0.66, 0.78),
        ("u", "#E8302C", 0.72, 0.82, 0.48, 0.58), ("u", "#E8B8EA", 0.7, 0.84, 0.8, 0.9)]),
    # red, a white edge with a blue line inside it; a yellow block by the upper tip
    "Modern": dict(g="#E42E30", f=DARK, e="#F2F2F4", ew=0.84, m=[
        ("b", "#2E6CD6", 0.76, 0.84, 0.0, 1.0), ("u", "#F8D838", 0.6, 0.74, 0.62, 0.76),
        ("u", "#2E6CD6", 0.62, 0.72, 0.52, 0.6)]),
    # bright blue, white blocks round the root, a deep blue edge on the lower wing
    "Marine": dict(g="#1EA0E2", f=DARK, e="#3080D0", ew=0.88, le="#0E4E8A", m=[
        ("l", "#0E4E8A", 0.68, 0.88, 0.0, 1.0), ("l", "#1868B8", 0.56, 0.68, 0.0, 1.0),
        ("u", "#F4F8FC", 0.16, 0.42, 0.2, 0.46), ("u", "#F4F8FC", 0.16, 0.36, 0.58, 0.82),
        ("u", "#F4F8FC", 0.42, 0.52, 0.32, 0.44), ("l", "#F4F8FC", 0.18, 0.34, 0.1, 0.4)]),
    # burnt orange brown, a red edge with cream blocks in it; green and cream blocks by the upper tip
    "Archipelago": dict(g="#C46A24", f=DARK, e="#E01E2C", ew=0.84, m=[
        ("b", "#F0C8A0", 0.84, 0.92, 0.2, 0.3), ("b", "#F0C8A0", 0.84, 0.92, 0.55, 0.65),
        ("u", "#20A04A", 0.62, 0.74, 0.56, 0.68), ("u", "#F0C8A0", 0.7, 0.8, 0.68, 0.78),
        ("u", "#20A04A", 0.72, 0.82, 0.78, 0.88), ("l", "#F0C8A0", 0.7, 0.8, 0.3, 0.42)]),
    # orange with red spots; the lower wing ringed green, yellow and brown
    "High-Plains": dict(g="#F2A050", f=DARK, le="#A26018", ew=0.82, m=[
        ("l", "#12A050", 0.34, 0.52, 0.0, 1.0), ("l", "#F4C800", 0.6, 0.74, 0.0, 1.0),
        ("u", "#C81E30", 0.42, 0.52, 0.2, 0.28), ("u", "#C81E30", 0.62, 0.72, 0.5, 0.58),
        ("u", "#C81E30", 0.74, 0.84, 0.26, 0.34), ("u", "#8A5420", 0.52, 0.62, 0.72, 0.8)]),
    # sand beige with brown squares; the lower wing banded tan and brown toward its edge
    "Sandstorm": dict(g="#E8CC9C", f=DARK, le="#6C5440", ew=0.8, m=[
        ("l", "#B4936E", 0.56, 0.72, 0.0, 1.0),
        ("u", "#8C7050", 0.42, 0.52, 0.16, 0.24), ("u", "#8C7050", 0.62, 0.72, 0.4, 0.48),
        ("u", "#8C7050", 0.5, 0.6, 0.7, 0.78), ("u", "#8C7050", 0.8, 0.9, 0.26, 0.34)]),
    # gold with brown squares; the lower wing blue, cyan round its root, navy at its edge
    "River": dict(g="#D8A048", lg="#1E78C8", f=DARK, le="#0E4C80", ew=0.84, m=[
        ("l", "#5AC2EA", 0.26, 0.42, 0.0, 1.0),
        ("u", "#8A6430", 0.42, 0.52, 0.16, 0.24), ("u", "#8A6430", 0.62, 0.72, 0.4, 0.48),
        ("u", "#8A6430", 0.5, 0.6, 0.7, 0.78), ("u", "#8A6430", 0.8, 0.9, 0.26, 0.34)]),
    # grey; the upper wing's top white above a black stepped band, a blue line below it; black at its outer side
    "Monsoon": dict(g="#B6BCC4", f=DARK, m=[
        ("u", "#1E1E22", 0.48, 0.94, 0.3, 1.0), ("u", "#F2F2F4", 0.6, 0.9, 0.44, 0.98),
        ("u", "#1E1E22", 0.4, 0.94, 0.0, 0.12), ("u", "#52AAEA", 0.4, 0.48, 0.3, 0.9),
        ("u", "#52AAEA", 0.4, 0.94, 0.12, 0.18), ("l", "#52AAEA", 0.6, 0.72, 0.3, 0.42),
        ("l", "#3C5AA8", 0.6, 0.9, 0.0, 0.08)]),
    # teal with yellow rays out from the root; a blue edge
    "Savanna": dict(g="#4CB8C2", f=DARK, e="#1450B0", ew=0.86, m=[
        ("b", "#F6E23E", 0.32, 0.84, 0.06, 0.15), ("b", "#F6E23E", 0.32, 0.84, 0.32, 0.41),
        ("b", "#F6E23E", 0.32, 0.84, 0.58, 0.67), ("b", "#F6E23E", 0.32, 0.84, 0.84, 0.93)]),
    # yellow with great blocks of red: round the root and out in each wing; an orange edge
    "Sun": dict(g="#F8E242", f=DARK, e="#F0A040", ew=0.88, m=[
        ("b", "#E83E52", 0.0, 0.26, 0.0, 1.0), ("u", "#E83E52", 0.54, 0.84, 0.12, 0.62),
        ("u", "#E83E52", 0.62, 0.84, 0.62, 0.86), ("l", "#E83E52", 0.5, 0.78, 0.2, 0.64)]),
    # yellow with orange rays and a red root on the upper wing; the lower wing pale blue with orange blocks, a pale
    # blue band along the upper wing's lower side
    "Ocean": dict(g="#F8E452", lg="#5EB8EA", f=DARK, e="#F09030", ew=0.86, le="#1E88CC", m=[
        ("u", "#F09030", 0.3, 0.86, 0.22, 0.32), ("u", "#F09030", 0.3, 0.86, 0.5, 0.6),
        ("u", "#F09030", 0.3, 0.86, 0.76, 0.84), ("u", "#E43018", 0.0, 0.3, 0.0, 1.0),
        ("u", "#A8D8F4", 0.0, 0.86, 0.0, 0.1), ("u", "#E43018", 0.8, 0.94, 0.6, 0.9),
        ("l", "#F09030", 0.5, 0.64, 0.2, 0.34), ("l", "#F09030", 0.66, 0.8, 0.56, 0.7),
        ("l", "#F4D040", 0.36, 0.48, 0.44, 0.56)]),
    # grey green with mint squares; the lower wing banded brown, tan and dark brown toward its edge
    "Jungle": dict(g="#5E8270", f=DARK, le="#583418", ew=0.82, m=[
        ("l", "#A2602C", 0.4, 0.56, 0.0, 1.0), ("l", "#E8A870", 0.64, 0.76, 0.0, 1.0),
        ("u", "#82DAC8", 0.42, 0.54, 0.14, 0.22), ("u", "#82DAC8", 0.62, 0.74, 0.38, 0.46),
        ("u", "#82DAC8", 0.5, 0.62, 0.68, 0.76), ("u", "#82DAC8", 0.78, 0.88, 0.22, 0.3),
        ("u", "#82DAC8", 0.78, 0.88, 0.56, 0.64)]),
    # pale pink with a green edge; checks of pink, lilac and yellow by the upper tip; the lower wing light green
    "Fancy": dict(g="#F6E4EC", f=DARK, e="#3EAE40", ew=0.88, le="#3EAE40", m=[
        ("l", "#ACE07E", 0.5, 0.88, 0.0, 1.0), ("l", "#3EAE40", 0.6, 0.7, 0.3, 0.42),
        ("u", "#F07090", 0.6, 0.72, 0.5, 0.6), ("u", "#B8A2E2", 0.7, 0.8, 0.6, 0.7),
        ("u", "#F4DE6E", 0.62, 0.72, 0.72, 0.82), ("u", "#3EAE40", 0.74, 0.86, 0.36, 0.48),
        ("u", "#F07090", 0.78, 0.88, 0.76, 0.86), ("u", "#ACE07E", 0.5, 0.62, 0.36, 0.46)]),
    # the upper wings red, dark red blocks by the tip; the lower wings white, a dark grey band along their top; round
    # the root the ball's emblem, a white ring inside a dark one
    "Poke-Ball": dict(g="#DC4C4E", lg="#F4F4F6", f=DARK, m=[
        ("u", "#9C1A28", 0.62, 0.76, 0.5, 0.66), ("u", "#9C1A28", 0.74, 0.86, 0.7, 0.84),
        ("l", "#56565E", 0.0, 0.9, 0.0, 0.16),
        ("b", "#3C3C44", 0.0, 0.105, 0.0, 1.0, "abs"), ("b", "#F4F4F6", 0.0, 0.08, 0.0, 1.0, "abs"),
        ("b", "#3C3C44", 0.0, 0.05, 0.0, 1.0, "abs")]),
}

# the wings' spans in degrees (the base's outlines: UPPER from 5 to 86, LOWER from -5 to -77)
SPAN = {"upper": (5, 86), "lower": (-5, -77)}


def lay(k, which):
    vb = sibling("vivillon")
    row = PATTERNS[which]
    for tag, table in (("upper", vb.UPPER), ("lower", vb.LOWER)):
        lo_, hi_ = SPAN[tag]
        lo, hi = min(lo_, hi_), max(lo_, hi_)
        low = tag == "lower"
        ground = row.get("lg", row["g"]) if low else row["g"]
        edge = (row.get("le", row.get("e", ground)) if low else row.get("e", ground))
        ew = row.get("ew", 0.78)
        vb.plate(k, f"{tag}rim", vb.fan(table, 0, 1.0, lo, hi, 160), row["f"], 0.006)
        vb.plate(k, f"{tag}edge", vb.fan(table, 0, 0.94, lo + 0.6, hi - 0.6, 160), edge, 0.009)
        vb.plate(k, f"{tag}ground", vb.fan(table, 0, ew, lo + 1.2, hi - 1.2, 120), ground, 0.0115)
        i = 0
        for mark in row["m"]:
            wing, colour, r0, r1, t0, t1 = mark[:6]
            if wing != "b" and wing != tag[0]:
                continue
            a0, a1 = lo_ + (hi_ - lo_) * t0, lo_ + (hi_ - lo_) * t1
            a0, a1 = max(min(a0, a1), lo + 1.8), min(max(a0, a1), hi - 1.8)
            if len(mark) > 6:                       # radii in units from the root
                inner = 0 if r0 == 0 else (lambda a, r=r0: r)
                outer = lambda a, r=r1: r
            else:
                inner, outer = r0, r1
            n = max(6, int(abs(a1 - a0) / 1.5))
            vb.plate(k, f"{tag}mark{i}", vb.fan(table, inner, outer, a0, a1, n), colour, 0.0125 + 0.0004 * i)
            i += 1


def vivillon(src, out, which):
    """Vivillon in the pattern `which` (a key of PATTERNS): the base whole but for its wings, which are the
    pattern's."""
    sys.argv = [sys.argv[0], "--", src, out]
    variant("vivillon", None, src, out, skip=("upper*", "lower*"), own=lambda k: lay(k, which))


if __name__ == "__main__":
    vivillon(*args(), "Icy-Snow")
