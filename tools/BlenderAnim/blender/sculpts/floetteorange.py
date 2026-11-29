# Floette-Orange (Orange Flower) through the family's table in floetteyellow.py (plan 48; the base, floette.py, is not touched).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("floetteyellow").flower_form(*args(), "Orange")
