"""Variant axes and the compatibility rules."""
import itertools

AXES = {
    "U": ["U1", "U2", "U3", "U4"],
    "S": ["S1", "S2", "S3", "S4"],
    "R": ["R1", "R2"],
    "P": ["P1", "P2"],
    "H": ["H1", "H2", "H3", "H4"],
}
# Controls have no section, dialect or hand: H2-H4 are judged on the block split HB.
CONTROL_SPLIT = {"H1": "H1", "H2": "HB", "H3": "HB", "H4": "HB"}
_AXIS = {c: a for a, cs in AXES.items() for c in cs}


def pair_state(a, b):
    if a == b:
        return "same"
    if {a, b} == {"P1", "P2"}:
        return "shareable"
    if _AXIS[a] == _AXIS[b]:
        return "exclusive"
    if "S4" in (a, b) and ({a, b} & {"U1", "U4"}):
        return "exclusive"
    return "compatible"


def compatible(v):
    return all(pair_state(a, b) == "compatible" for a, b in itertools.combinations(v, 2))


def why_excluded(v):
    return "S4 (one word as the sentence) needs units smaller than a word, so it runs only with U2 or U3"


def voynich_variants():
    return [v for v in itertools.product(*AXES.values()) if compatible(v)]


def method_variants():
    """(U, S, R, P) cells judged on the controls."""
    return sorted({v[:4] for v in voynich_variants()})
