"""Generic glyph extraction -> clustering -> font + machine-readable transcription.

Stages (one module each):
    imageprep   image -> darkness map (pen strokes on a flattened background)
    lines       text-line detection and deskew (projection profile), or lines supplied by the caller
    segment     line -> words (gaps) -> glyph candidates (components + valley cuts with confidence)
    describe    48x48 normalised glyph image + HOG / pixel / geometry features
    cluster     glyph classes (k-means micro-clusters + Ward, or HDBSCAN), stability of k, prototypes
    resegment   second pass: valley cuts accepted only where the pieces are known shapes
    font        prototype -> contours -> TrueType font with Private Use Area codepoints
    transcribe  per page / line / word transcription as class IDs and PUA text, with confidences
    align       agreement of the automatic transcription with a reference transcription
    sheets      contact sheets of class members
    pipeline    the stages chained; cli.py is the command line

Nothing in this package knows which manuscript it is run on.  CPU only.
"""
