# Minior's Violet Core: the core's sculpt and its colours (CORES) are in miniorred.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("miniorred").core(*args(), "Violet")
