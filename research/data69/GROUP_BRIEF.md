# Group reading brief (round 69, by eye, blind)

Task: for each assigned manuscript page, put the numbered figures into groups. Record only which figures belong together; do not describe or interpret anything.

Images (read-only): `var/round69/blind/<page>_figs.jpg` (whole page; every drawn human figure has a magenta box with a number) and `<page>_figs_half0.jpg` / `<page>_figs_half1.jpg` (top and bottom halves, larger). You may make extra crops with Python/PIL, written ONLY under the scratch directory given in your task. The image may show a strip of the facing page at an edge; ignore it (it carries no numbered boxes).

Rule: figures that share one pool, tub, vessel, basin or other drawn enclosure form one group. A figure inside an enclosure by herself is a group of one. A figure in no enclosure at all (standing on the page, under a spout but not in a tub) is her own group, marked `out`. Every numbered figure goes in exactly one group.

Output: write `data69/groups_blind_<page>.json`:
`{"page": "f80r", "by": "<your label>", "groups": [{"figures": [3, 7, 9], "out": false, "note": optional}, ...], "notes": "..."}`.
Do not edit any other file in the repository. No network access. CPU only. Do not call any local model server.
