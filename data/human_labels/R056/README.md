# R056: pinned annotations on the figure pages (workshop pins)

**What was labelled.** 34 pins placed by the owner on page images in the workshop (f76v 14, f77r 13, f77v 4, f66r 2, 71v-and-72r 1). Each pin is a position, a kind (`tag`, `finding`, `note`) and optional short tags (for example `spout`, `water`, `woman`, `headscarf`). These are descriptive human observations of drawn objects; no reading or meaning is implied.

**Why.** Round 56 built a by-eye catalogue of drawn objects and linked every object that carries a pin (the `<owner>_annotation` field of the catalogue entries). Later rounds (for example Rounds 66 and 67) reuse the pins as a secondary item count.

**Procedure as documented.** The pins come from the workshop annotations table, opened read-only (`research/data56/objects/catalogue_eye.json`, `sources.workshop_annotations`). One annotator (the owner), one pass, not blind (the pins are open-ended observations made while viewing the pages). No agreement statistic exists. The `author` field of every pin names the owner; that is how human authorship is determined. The by-eye object catalogue itself (1,058 entries) was made by the round's agent, not by the owner, and is NOT exported here.

**Source.** `research/data56/objects/<owner>_annotations.json` (34 pins; the repo file name is the owner's first name followed by `_annotations.json`).

**File.** `workshop_pins_R056.csv`: `pin_id`, `page`, `x_frac`, `y_frac` (position as fraction of page width and height, rounded to 4 places), `kind`, `tags` (semicolon separated), `tag_category_if_kind_tag` (for the single `kind = tag` pin, its category `anatomical`; the owner's own label word is not published).

**Transformation.** Dropped: `author` (replaced by the role owner), and `body` (free text); the single `kind = tag` pin is published with the category `anatomical`. Rows sorted as in the source.
