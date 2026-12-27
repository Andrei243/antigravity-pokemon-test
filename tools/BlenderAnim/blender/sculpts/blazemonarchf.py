# The female Blazemonarch (No. 2668 of our own): the lioness, blazemonarch.py's own beast without his mane.
#   blender --background --factory-startup --python sculpts/blazemonarchf.py -- <the export's Blazemonarch+f.glb> <out.glb>
# Her neck, her breast and the back of her head are bare and tan; the crown stands at three fifths of his height, and from it
# one long mane of flame falls over the nape and along the back to the rump. Her face, her golden forelegs and her tail are his.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args


if __name__ == "__main__":
    sibling("blazemonarch").blazemonarch(*args(), mane=0.0, crown=0.6)
