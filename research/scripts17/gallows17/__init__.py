"""Round 17 (issue #96): extended top strokes of paragraph-initial gallows.

Modules
    config      paths, constants, the pre-registered tolerance, thread caps
    transcript  paragraph starts and first-line words from scripts10/lib10 (voynich_running)
    pagegeom    line detection (reused from scripts16/ghost16), line-to-transcription mapping,
                full-resolution deskewed darkness maps (cached)
    words       gap-based word blobs and glyph-ish pieces on one line
    stroke      the gallows top stroke: trace, length, angle, right endpoint
    measure     one line -> one record (shared by the real data and the positive control)
    synth       synthetic overlines painted into real line crops
    stats       hit scoring, landing classes, the two nulls
    model       style vs content length models, grouped cross-validation
    overlay     example crops with overlays
CPU only.  Every entry script caps itself at 4 worker processes with 1 thread each.
No word is given a meaning anywhere; words are used only as counted, measured ink.
"""
