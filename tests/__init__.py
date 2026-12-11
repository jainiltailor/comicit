"""Tests for ComicIt. Run them all with: python -m unittest"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "comicit"
SCRIPTS = SKILL / "scripts"
EXAMPLES = ROOT / "examples"

sys.path.insert(0, str(SCRIPTS))
