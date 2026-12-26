# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Role inventories.  R1 = 7 collapsed roles, R2 = the V8.6 roles that are not bound to
the charge lexicon (the 27 minus EMOTIONAL, which is defined by VOCABULARY charges).
The maps here are written to results23/role_collapse_R1.json by 231_role_maps.py and
were committed before any control was run."""

R1 = ["FUNCTION", "ENTITY", "ACTION", "MODIFIER", "SELF", "OTHER", "OPERATOR"]
FUNCTION, ENTITY, ACTION, MODIFIER, SELF, OTHER, OPERATOR = range(7)

# The 27 V8.6 roles in engine/word_classifier.py ROLES order.
V86_ROLES = [
    "INVERSION", "SURPRISE", "SUBMISSION", "POWER", "PULL_TOWARD", "PULL_AWAY",
    "PULL_RESOLVED", "SELF_REF", "OTHER_REF", "RELATION_REF", "TRANSFER", "ACQUIRE",
    "EMOTIONAL", "AMPLIFIER", "NEGATOR", "COMPRESSOR", "REGISTER_CASUAL", "TEMPORAL",
    "HEDGE", "CONNECTOR", "CHOPPER", "POSSESSION", "METHOD", "FINALITY", "PEACE",
    "FILLER", "NEUTRAL",
]
LEXICON_BOUND = ["EMOTIONAL"]   # assigned only through VOCABULARY charges (|dV|, |dG| >= 15)
R2 = [r for r in V86_ROLES if r not in LEXICON_BOUND]

# 27 -> 7.  Persons keep their own slot; relation/owned/means nouns are entities; the
# verb families are actions; state, time and quality words are modifiers; every word
# that "shapes the field" (docs/vadug-calculation.md, OPERATORS tier) is an operator;
# glue, filler and register noise are function.
COLLAPSE_27_TO_7 = {
    "SELF_REF": "SELF", "OTHER_REF": "OTHER",
    "RELATION_REF": "ENTITY", "POSSESSION": "ENTITY", "METHOD": "ENTITY",
    "TRANSFER": "ACTION", "ACQUIRE": "ACTION", "POWER": "ACTION", "SUBMISSION": "ACTION",
    "PULL_TOWARD": "ACTION", "PULL_AWAY": "ACTION", "PULL_RESOLVED": "ACTION",
    "INVERSION": "ACTION",
    "EMOTIONAL": "MODIFIER", "TEMPORAL": "MODIFIER", "FINALITY": "MODIFIER",
    "PEACE": "MODIFIER", "SURPRISE": "MODIFIER",
    "AMPLIFIER": "OPERATOR", "NEGATOR": "OPERATOR", "COMPRESSOR": "OPERATOR",
    "HEDGE": "OPERATOR", "CONNECTOR": "OPERATOR", "CHOPPER": "OPERATOR",
    "NEUTRAL": "FUNCTION", "FILLER": "FUNCTION", "REGISTER_CASUAL": "FUNCTION",
}

# Gold labels of the UD treebanks -> 7 (used for the reference structure and for scoring
# recovered roles against gold POS).  PRON is split by the Person feature (round 11 slot).
UPOS_TO_7 = {
    "NOUN": "ENTITY", "PROPN": "ENTITY",
    "VERB": "ACTION", "AUX": "ACTION",
    "ADJ": "MODIFIER", "ADV": "MODIFIER", "NUM": "MODIFIER",
    "CCONJ": "OPERATOR", "SCONJ": "OPERATOR",
    "DET": "FUNCTION", "ADP": "FUNCTION", "PART": "FUNCTION",
    "PRON": "SELF if Person=1, OTHER if Person=2/3, else FUNCTION",
    "INTJ": "FUNCTION", "X": "FUNCTION", "SYM": "FUNCTION",
}

# Role-sequence structures: the V8.6 structures whose documented definition is a pure
# role sequence (docs/vadug-calculation.md Layer 3, engine/structures.py), collapsed with
# COLLAPSE_27_TO_7.  A template matches when its roles occur in this order and adjacent
# after FUNCTION units are removed (V8.6: neutrals are "transparent conduits").
STRUCTURES = {
    "METHOD_ACQUISITION": ["ACTION", "ENTITY"],            # ACQUIRE + METHOD
    "FAREWELL": ["ACTION", "ENTITY", "ENTITY"],            # TRANSFER + POSSESSION + RELATION_REF
    "DIVESTITURE": ["SELF", "ACTION", "ENTITY"],           # SELF_REF + TRANSFER + POSSESSION
    "EXHAUSTION": ["SELF", "OPERATOR", "ACTION", "MODIFIER"],  # SELF_REF + NEGATOR + verb + TEMPORAL
    "NO_EXIT": ["OPERATOR", "ENTITY"],                     # NEGATOR + exit concept
    "SELF_NULLIFY": ["SELF", "MODIFIER"],                  # SELF_REF + null word
    "SELF_REMOVAL": ["MODIFIER", "OPERATOR", "SELF"],      # COMPARISON + CONDITIONAL + SELF_REF
    "CHOPPER_SPLIT": "OPERATOR not at a sentence edge, with a content role on both sides",
}
CORE = ["ENTITY", "ACTION"]   # frame completeness: >=1 ENTITY-like, >=1 ACTION-like


def r2_to_r1():
    """Index map R2 role id -> R1 role id."""
    return [R1.index(COLLAPSE_27_TO_7[r]) for r in R2]


def gold7(upos, slot11):
    """Gold 7-role id from UPOS and the round-11 slot (0 SELF, 1 OTHER, ... -1 MISC)."""
    if upos == "PRON":
        return SELF if slot11 == 0 else OTHER if slot11 == 1 else FUNCTION
    name = UPOS_TO_7.get(upos, "FUNCTION")
    return R1.index(name)
