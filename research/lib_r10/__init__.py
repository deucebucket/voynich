"""lib_r10: the shared rule-10 rerun harness.  Full guide: lib_r10/README.md.

    import sys, pathlib
    sys.path.insert(0, str(REPO_ROOT))
    from lib_r10 import transcriptions, carvings, controls, strata, nulls, power, gates, results, fixhash
    from lib_r10.frame import Frame

Modules
    transcriptions  every IVTFF transliteration (zl it rf gc cd fg) + lib10 in the lib10 token format;
                    coverage_report() aligns each against lib10 corpus 10b
    carvings        glyph (standard) / glyph10 / s1 s2 s3 (round 8) / stolfi (round 114) / raw, one parameter
    controls        the five standard controls under identical processing in one call (load_set);
                    stored data10-compatible corpora in data_r10/ (python3 -m lib_r10.build_controls)
    frame           numpy view of a token list for fast nulls
    nulls           shuffle / label-permutation nulls keeping every draw (null_values), >= 200 / >= 1,000
    strata          any statistic per hand / Currier / section x transcription x carving x spaces, Holm
    power           planted-effect power curves (>= 30 seeds) and sample size for 90% power
    gates           every named control on its own, every run recorded, no k-of-n, no best-run
    results         the results schema + validating writer (tools/ledger compatible)
    fixhash         process-independent hashing (replaces salted hash(); issue #684)
"""
from . import paths  # noqa: F401

__version__ = "1.0.0"
