# Flabébé-Orange (Orange Flower) through the family's table in flabébéyellow.py (plan 48; the base, flabébé.py, is not touched).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("flabébéyellow").flower_form(*args(), "Orange")
