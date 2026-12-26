# Gothic bastarda letters, Prague 1401-1404 (set `bastarda_ljs174`)

Round 101. Data only: single letters cut from one dated manuscript page. `meaning` is the letter name only, read from the word on the folio. Nothing here is compared with the Voynich manuscript.

## Source

Penn Libraries (Kislak Center), Oversize LJS 174, *Tabule illustrissimi principis regis alfonsii ... etc.* (Alphonsine Tables with canons), paper, written in Prague 1401-1404. Folio 76v, OPenn image `0331_0163` (master TIFF 4200x5104): <https://openn.library.upenn.edu/Data/0001/ljs174/data/master/0331_0163.tif>. The OPenn TEI record says "Written in Prague from 1401 to 1404 (f. 23r, 76v)" and lists surface 76v as master/0331_0163.tif. Date confidence is medium: a catalogue range, not a day. `pre1450` is yes for all items.

Licence: Penn Libraries state the images and content are free of known copyright restrictions and in the public domain (Public Domain Mark 1.0). The tracings are CC0.

## What was done

- Text column crop: master x 1403-2665, y 524-3672 (about 37 lines, x-height about 40 px).
- Ink mask: divide by a dilated and blurred background estimate, then Otsu (threshold 151 on the normalised grey).
- One hand-placed polygon per letter instance (`polygons.json`, column pixel coordinates), placed on 3-10x gridded views. Connected components give whole words in this joined hand and rectangular cuts give fragments, so each letter is ink AND polygon, specks under 12 px dropped.
- Outline: 4x smoothed upscale, potrace (potracer, pure Python) to SVG. SVG re-fill against the smoothed mask: IoU 0.948 minimum, 0.96 median.
- `scripts101/1019_bastarda_ljs174.py` rebuilds everything from the TIFF (kept out of git) and `polygons.json`.
- `contact.png`: each instance as the colour crop beside its ink mask. Every crop was checked against the scan by eye on this sheet. Five first-pass instances were dropped after that check (a long-s head cut off, two merged round-s blobs, a ragged a, an i with a stray top fragment).

## Coverage

38 instances, 20 forms: a b c d (round) e f g h i l m n o p q r (normal) s (round, final) t u v.

Not traced, no clean instance found in this pass: j, k, w, x, y, z, long s, r rotunda (2-shaped r), plain d. The "z"-like sign in 'aqua z' reads as an abbreviation sign (et or -rum), not a letter, so it is not included. The bastarda hand joins most letters and u/n/i are the same minims, so reading confidence is per item (`flags`: `reading_confidence_medium`). Instances with `stray_ink_fragment_bottom_right` or `small_stray_speck` still carry a neighbour fragment.

One of the five clean instances suggested in the brief did not match: the box for the v of 'venit' (x 658-690, y 438-482) holds the stem and hook of a p, so that v was taken from 'venimus' instead (line y about 900).
