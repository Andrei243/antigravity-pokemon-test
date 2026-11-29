# Deerling's Autumn Form: the family's table is in deerlingsummer.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

sibling("deerlingsummer").seasons(*args(), "Autumn")
