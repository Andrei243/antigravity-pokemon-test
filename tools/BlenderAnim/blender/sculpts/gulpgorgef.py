# The female Gulpgorge: the male's script (gulpgorge.py) with whiskers under half as long, which curl up where his go on to hang to
# his folds. Nothing else differs.
#   blender --background --factory-startup --python sculpts/gulpgorgef.py -- <the export's Gulpgorge+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("gulpgorge").gulpgorge(*args(), whiskers=0.45)
