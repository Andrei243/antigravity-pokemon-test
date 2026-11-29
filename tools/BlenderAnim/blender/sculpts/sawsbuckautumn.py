# Sawsbuck's Autumn Form: the family's tables are in sawsbucksummer.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

sibling("sawsbucksummer").seasons(*args(), "Autumn")
