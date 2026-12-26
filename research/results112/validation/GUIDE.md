# Round 112 validation: labelling guide (blind)

You are labelling glyph instances of the Voynich manuscript from the original pixels. Each item is about **one glyph slot**: the unit the transcription puts at that place in the line. Its EVA name is printed above the item. Benches (`ch`, `sh`, `cth`, `ckh`, `cph`, `cfh`) count as one unit.

## What each item shows

Each item has two panels.

1. **Left: the line context.** The thin red box marks the slot, which is the area a crop of this one glyph would take.
2. **Right: that red box, enlarged.**

You don't need to read anything, and nobody here claims a meaning. The question is only about ink and geometry: is what is inside the red box one clean glyph of this line?

## Flags (tick every one that applies)

| Flag | Tick it when ... |
|---|---|
| CLEAN | The box holds one whole glyph of this line, the named unit or a plausible form of it, with no ink from anything else. Small touching hairlines that clearly belong to the glyph are fine. |
| INTRUSION | The box contains ink from **another line**: a tail, descender, word or stroke of the line above written low, or of the line below written high. Name the direction in `note` ("above" / "below"). |
| MERGED | The glyph **touches or overlaps a neighbouring glyph** of the same line, so that you cannot say exactly where one ends and the other begins. A connection that leaves the boundary clear is not MERGED. |
| FRAGMENT | The box holds only **part** of the glyph, for example a gallows stem without its loop, or half a bench. The rest is outside the box, or missing. |
| DRAWING | The box overlaps **drawing ink or paint**: a plant stem, a figure, a ring, a coloured wash. |
| SPLIT | The slot and the ink disagree on how many glyphs there are. Either the box holds what the ink shows as **two** glyphs although one unit is named, or the named unit and its neighbour are, in the ink, **one** glyph. |
| DAMAGED | The ink is **faded, abraded, rubbed or lost** (a hole), so that the glyph's shape is not fully readable. |
| AMBIGUOUS | You cannot tell. For example, the box is on empty vellum, the box is clearly not on the named glyph, or the image is too unclear to decide. |

## Primary label

Also give one **primary** label, the main reason the item is or is not a clean instance. If several apply, use this order:

AMBIGUOUS > INTRUSION > DRAWING > SPLIT > DAMAGED > FRAGMENT > MERGED > CLEAN

CLEAN cannot be combined with any other flag.

## Output

Write one JSON object per item, one per line:

```
{"item": "V001", "flags": ["MERGED"], "primary": "MERGED", "note": ""}
```

Judge each item on its own. Do not try to guess which items were chosen for which reason.
