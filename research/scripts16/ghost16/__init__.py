"""Round 16 (issue #79): ghost text -- show-through / offset detection on the page images.

Modules
    config    paths, constants, thread caps
    pages     page inventory, recto/verso and facing pairs, transcription loader
    prep      image -> normalised darkness maps and masks (cached)
    register  mirrored-partner registration (mask init, FFT cross-correlation, block affine)
    ghost     pair statistics, per-line ghost density, ink-overlap (tracing) statistic
    lines     text-line detection by horizontal projection, mapping to transcription order
    stats     shuffle nulls
CPU only.  Every entry script caps itself at 4 worker processes with 1 thread each.
"""
