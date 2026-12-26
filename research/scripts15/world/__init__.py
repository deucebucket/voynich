"""Round 15 (issue #76): worldwide language battery.

Modules
    paths       repo paths, lib10 import, worker cap
    sources     catalogue of download sources with licence and period notes
    fetch       polite downloader (generic User-Agent, skips files already present)
    readers     CoNLL-U, PROIEL XML, bible-corpus XML and plain-text readers
    romanize    one documented romanization scheme per language (plus alternates)
    build       raw files -> data15/corpora15.json (flat word lists of unit lists)
    transforms  abbreviation, verbose cipher, sorting, markers, abjad
    features    the battery (lib10 metrics, lib10.null_dist, 30 seeds)
    criteria    metric weights and pass/fail rules, written before the battery runs
    rank        standardized distance, positive control, bootstrap
"""
