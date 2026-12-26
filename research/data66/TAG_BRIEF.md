# Figure tile tagging brief (round 66)

You will look at small images ("tiles"), each showing one drawn human figure from a medieval manuscript, cut out on a grey border. Each tile file is named `<CODE>.jpg` (4 random letters). Record what the figure wears on her head, holds, and wears otherwise. Tag only what is drawn in the tile; neighbouring figures cut into the edge of the tile are not the figure (the figure is the one centred in the tile). Do not open any other file of the repository than the tiles and this brief.

Vocabulary (use exactly these values):

| attribute | values |
|---|---|
| headwear | `none` (bare head, hair only), `scarf` (cloth, veil, headscarf, hood, wrapped cloth), `crown` (crown, tall crown, wreath, beaded or plain hair band), `cap`, `unclear` (head not visible / cannot tell) |
| held | list of held objects, each one of `cross`, `ring`, `cup` (cup, jar, vessel), `star`, `plant` (sprig, wheat, leaf), `rod` (rod, club, tube, staff), `instrument`, `other`; `[]` if the hands are visible and hold nothing; `["unclear"]` if the hands cannot be seen |
| worn_other | list of other worn items: `necklace`, `ring`, `belt`, `garment` (a garment covering the torso), `other`; `[]` if none |

A pipe or stream that merely touches the figure is not held unless a hand clearly grips it (then `rod`). Hair alone is `none`.

Output: a JSON object `{"<CODE>": {"headwear": ..., "held": [...], "worn_other": [...], "note": optional}, ...}` written to the output path given in your task. Look at every tile at full size (zoom with PIL crops into your scratch dir if needed).
