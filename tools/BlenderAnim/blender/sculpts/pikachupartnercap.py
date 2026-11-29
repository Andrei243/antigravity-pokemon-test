# Pikachu in the Partner Cap: Pikachu with the cap of its row of pikachuoriginalcap.py's CAPS (the family's tables).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("pikachuoriginalcap").cap(*args(), "Partner")
