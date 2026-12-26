# Label paragraph-opener gallows by eye (round 93, step 2, v2 sheets)

Repo: .. Read-only except your own output file. No git. CPU only, `nice -n 10` for any python. Never call ports 7800/7804.

You label shapes only. Do not guess meanings. Do not try to find out which page a crop comes from.

## Input
Sheets `results93/work/sheets2/<PREFIX>nnn.png` (your prompt names your sheet range). Each sheet has 2 crops. Each crop: an ID (Cnnn or Bnnn), the EVA transcription of the line, then a **magnified opener panel** (the opener and its surroundings, about 3x) with its own ruler, then the full strip, a **red triangle** under the start of the line (the opener, the first glyph of the paragraph), and below it a **ruler**: one tick per x-height (height of a small letter like o), numbered every 2, starting at the red triangle.

Reference pictures (read them first):
- `results93/work/ref/roofs_p_f.png`: openers with a long **roof** (top stroke running right over the following letters, often ending in a curl or loop): f7v, f9v, f20v, f23v; f6r has an 8-like twisted head; f13v is a flag-like p with no roof.
- `results93/work/ref/owner_plain_t.jpg`: an ordinary two-legged t (left triangular loop, right loop).
- `results93/work/ref/owner_composite.png`: a **composite**: a small half t on the left (one leg + small triangular loop at top left) joined by a LOW bar to a big gallows whose stem has a left triangular loop, and whose upper bar runs right into a big loop/bowl curving down and back.

Gallows letters (EVA): k = 2 legs, 1 loop; t = 2 legs, 2 loops; f = 1 leg, 1 loop; p = 1 leg, 2 loops. Bench gallows (cth ckh cph cfh) stand on a c-h bench. Split bench pieces: a tall stem rising from a bench, with a long bar to a second piece.

## Working rules (v2; a first pass that skipped these was discarded)

- **Look at every crop individually**, in the magnified panel, and fill **every** label from what you see. Never fill a label by a default rule, by copying a value across crops, or from the transcription. The transcription is shown only to help you count glyphs and words under a roof; F must come from the shape (count legs and loops in the magnified panel).
- Look specifically for: a small one-legged piece left of the opener tied by a low bar (half t), a bowl hanging on the right, a left loop/hook/bar on the head, plumes, and the shape of each head loop (round vs pointed).
- Read RL from the strip ruler (the roof may run beyond the magnified panel).
- Put any helper scripts ONLY in `results93/work/tmp_<NAME>/` (your own folder). Do not write anywhere else except your output file.

## Labels (one object per crop ID)

The **staff** = the tallest stem of the opener (the one carrying the roof; for two-legged gallows with no taller stem, the left stem). Judge only the opener (at the red triangle), except OG.

| key | meaning | allowed values |
|---|---|---|
| F | form of the opener | "k","t","p","f","bench","split","composite","other_gallows","not_gallows","unreadable" |
| LG | legs reaching the baseline | 1, 2, 3 (3 = 3 or more), null if not gallows |
| LP | closed loops in the head | 0, 1, 2, 3 (3 = 3 or more) |
| LE | element on the LEFT of the head | "none","bar","hook","loop","curl" |
| R | roof: top stroke running right past the gallows' own loops by at least 1 x-height | true/false |
| RL | roof length in ruler ticks (x-heights) from the red triangle to the roof's right end; 0 if no roof | number (one decimal is fine) |
| RS_g | glyphs (letters) lying under the roof after the opener; 0 if no roof | integer |
| RS_w | words (fully or partly) under the roof, counting the opener's own word; 0 if no roof | integer |
| RE | roof end | "plain","curl","hook_down","up","none" (none = no roof) |
| RG | roof end sits above a gallows in a following word | "yes","no","na" (na = no roof) |
| AT | extra element attached to or beside the opener | "none","full_t" (two legs + loop), "half_t" (one leg + loop), "other" |
| AP | where the extra element is | "na","attached_on_roof","attached_roof_end","attached_beside_stem","attached_low_bar","adjacent_not_touching" |
| BR | bars across/between stems below the head (not the roof) | 0, 1, 2 (2 = 2 or more) |
| BW | bowl: a large loop hanging below the roof/bar on the right, curving down and back | true/false |
| PL | plume or separate tick above the gallows | true/false |
| H8 | 8-like twisted head | true/false |
| QTR | top-right quadrant of the staff | "none","top_bar","round_loop","pointed_loop","bar_curl_end","diagonal" |
| QTL | top-left quadrant | "none","bar","round_loop","pointed_loop","hook","curl","diagonal" |
| QBR | bottom-right quadrant (below the head, right of the staff) | "none","low_bar","bowl","other" |
| QBL | bottom-left quadrant | "none","low_bar","half_t_bar","other" |
| OG | other gallows in the strip (not the opener) that carry a roof or flourish | integer |
| Q | quality | "ok","faint","damaged","wrong_place" |
| note | anything odd, short | string |

Rules: top_bar = a straight roof with no turn at its end; bar_curl_end = roof whose end curls or turns down. round_loop vs pointed_loop: a loop with a sharp corner/triangle shape is pointed. Ordinary letter strokes of the gallows (its own two loops) are NOT a roof. If the red triangle is clearly not at a paragraph start (e.g. the middle of a line, or blank parchment), set Q = "wrong_place" and fill the rest with your best reading of whatever opener is nearest, or nulls. For F = "not_gallows", still fill R/RL/AT/PL if the first letter has a flourish.

## Output
Write `results93/work/labels/<NAME>.json` (name in your prompt): a JSON object {crop_id: {labels...}} with every crop ID on your sheets. Write the file incrementally (after every few sheets) so nothing is lost. Final message: number of crops labelled, counts of F values, how many wrong_place.
