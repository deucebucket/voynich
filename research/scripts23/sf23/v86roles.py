"""The V8.6 word-role classifier with the charge lexicon removed.  The vendored
engine/word_classifier.py is loaded with an EMPTY `engine.vocabulary.VOCABULARY`, so no
word charge exists anywhere in this process and the EMOTIONAL role can never fire."""
import importlib.util, sys, types
from .paths import VENDOR
from .roles import R2

_mod = None


def _load():
    global _mod
    if _mod is None:
        eng = types.ModuleType("engine")
        voc = types.ModuleType("engine.vocabulary")
        voc.VOCABULARY = {}
        saved = {k: sys.modules.get(k) for k in ("engine", "engine.vocabulary")}
        sys.modules["engine"], sys.modules["engine.vocabulary"] = eng, voc
        try:
            spec = importlib.util.spec_from_file_location("v86_word_classifier", VENDOR / "engine" / "word_classifier.py")
            _mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(_mod)
        finally:
            for k, v in saved.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
    return _mod


def classify(words):
    """R2 role id for every word of one sentence."""
    m = _load()
    return [R2.index(r.role) for r in m.classify_sentence(list(words))]
