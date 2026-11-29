# Pumpkaboo's Large Size: the family's function and its table are in pumpkaboosmall.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("pumpkaboosmall").pumpkaboosize(*args(), "Large")
