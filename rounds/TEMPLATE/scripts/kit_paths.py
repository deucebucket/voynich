"""Locate the round directory and the research tree, both in the repository and in reproduce.py's shadow copy."""
from pathlib import Path

ROUND = Path(__file__).resolve().parent.parent          # rounds/c<NNN>/
# reproduce.py runs the round in a shadow copy that has research/ linked inside it
RESEARCH = ROUND / "research" if (ROUND / "research").exists() else ROUND.parent.parent / "research"
RESULTS = ROUND / "results"
DATA = ROUND / "data"
RESULTS.mkdir(exist_ok=True)
