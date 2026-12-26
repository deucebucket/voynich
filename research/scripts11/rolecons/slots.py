"""Coarse role slots from UPOS + features.  MISC (INTJ/X/SYM/unknown) is kept in the
text but never scored."""

SLOTS = ["SELF", "OTHER", "ENTITY", "ACTION", "MODIFIER", "FUNCTION"]
K = len(SLOTS)
SELF, OTHER, ENTITY, ACTION, MODIFIER, FUNCTION = range(K)
MISC = -1

CONTENT_UPOS = {"VERB", "AUX", "NOUN", "PROPN", "ADJ", "ADV", "NUM"}
_MAP = {
    "NOUN": ENTITY, "PROPN": ENTITY,
    "VERB": ACTION, "AUX": ACTION,
    "ADJ": MODIFIER, "ADV": MODIFIER, "NUM": MODIFIER,
    "ADP": FUNCTION, "CCONJ": FUNCTION, "SCONJ": FUNCTION, "DET": FUNCTION, "PART": FUNCTION,
}


def person_of(feats):
    for kv in feats.split("|"):
        if kv.startswith("Person="):
            v = kv[7:]
            return v.split(",")[0]
    return None


def slot_of(upos, feats):
    if upos == "PRON":
        p = person_of(feats)
        if p == "1":
            return SELF
        if p in ("2", "3"):
            return OTHER
        return FUNCTION
    return _MAP.get(upos, MISC)
