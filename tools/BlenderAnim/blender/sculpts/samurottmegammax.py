# Mega Dynamax Samurott (Samurott-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it two seamitars of cyan light drawn at its forelegs, lightning over its plates, the emblem in its helm.
#   blender --background --factory-startup --python sculpts/samurottmegammax.py -- <the export's Samurott-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.crystal(14, 14, 34, 40, 62, 26, 4.6, "#39CFDE", "#BDF8FC", bone="legR", waist=0.5, sides=4); m.crystal(-28, 20, 22, -44, 52, 18, 3.8, "#39CFDE", "#BDF8FC", bone="legL", waist=0.5, sides=4); m.crystal(14, 14, 34, 9, 4, 36, 2.4, "#D8A83A", bone="legR", sides=5); m.crystal(-28, 20, 22, -24, 10, 22, 2.2, "#D8A83A", bone="legL", sides=5)
    m.line([(-8, 42), (-2, 38), (-6, 34), (2, 30)], 0.5, CYAN); m.line([(20, 44), (26, 38), (22, 34), (30, 28)], 0.5, CYAN); m.emblem(-20, 70, 3.2, "#F2C84A", "#F2FFFF", "#2AA8C0"); m.clouds(x=0, rx=40, rd=28); m.wisp(-48, 62, 6, 0.8, 1); m.wisp(48, 74, -6, 0.8, -1)


if __name__ == "__main__":
    grow("samurottmega", lay)
