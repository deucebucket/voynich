# Network reading brief (round 66, by eye)

Task: for each assigned manuscript page image, record the drawn water network (pools, tubs, pipes, spouts, structures pipes come from) and every drawn human figure, as a JSON file. Record geometry and connections only. Do not describe colours, clothing, headwear or anything a figure holds; do not interpret anything.

Images (read-only): `library/manuscripts/voynich/source/*-<page>.jpg` (e.g. `0141-f78r.jpg`). Gridded views (read-only) are in `var/round66/grid/`: `<page>_full.jpg` (whole image, grid lines every 0.05, labels are NORMALISED coordinates: x = fraction of image width, y = fraction of image height) and `<page>_q<r><c>.jpg` (six overlapping zoomed tiles, grid every 0.02, same normalised labels). You may make your own extra crops with Python/PIL, written ONLY under the scratch directory given in your task. Check your work by drawing your boxes/points/edges back on the image and viewing it.

The image often shows a strip of the FACING page at the left or right edge (other drawings, binding). Record only the assigned page's own leaf.

All coordinates: normalised floats with 3 decimals, x then y, in the full image.

## Nodes

- `pool`: an outlined body of water or tub holding one or more figures (or painted water with an outline). Give `box` [x0,y0,x1,y1] and `outline`: a polygon of at least 6 [x,y] points around its rim.
- `vessel`: a barrel, bucket or small tub holding one figure. `box`.
- `source`: a canopy, cloud, dome or other structure from which a pipe or stream issues. `box`.
- `offpage`: a pipe or stream end that runs into the page edge or the gutter. `point`.
- `outlet`: an open pipe end or spout (not inside a pool) from which a stream, drops or nothing issue. `point`.
- `junction`: a point where a pipe branches. `point`.

Each node: `{"id": "N1", "type": ..., "box" or "point": ..., "note": optional}`. Pools and vessels also need `outline` (pools) as above.

## Edges

A pipe, tube or drawn stream that joins two nodes (a long pipe with several spouts along it: put a `junction` or `outlet` node at each spout and chain the edges). Also a stream falling from an outlet into a pool or vessel. If a pipe ends at a pool's rim, it joins that pool.

Each edge: `{"a": "N1", "b": "N2", "pa": [x,y], "pb": [x,y], "kind": "pipe"|"stream", "rule": ..., "from": "N1" or null, "note": optional}` where `pa`/`pb` are the attachment points at node a / node b.

Direction rule, apply in this order and record which one decided (`rule`):
1. `cue`: a stream, drops or lines are drawn issuing from an opening; flow runs from the opening toward where they go.
2. `source`: the edge is attached to a `source` node; flow runs away from it.
3. `gravity`: otherwise, flow runs from the attachment point that is higher on the page (smaller y) to the lower one, if the y difference is at least 0.020.
4. `none`: otherwise (nearly level, no cue); `from` = null.
`from` is the node the flow leaves.

## Figures

Every drawn human figure on the page (in pools, in vessels, under spouts, standing or lying outside water, small or large). For each:
`{"id": "F1", "box": [x0,y0,x1,y1] (the whole figure, NOT her tub), "head": [x,y], "body": [x,y], "node": "N3" or "none", "note": optional}`.
`node` = the pool or vessel she stands, sits or lies in; else the outlet whose stream reaches her; else `none`.

## Output

Write `data66/<OUTPUT_PREFIX>_<page>.json`:
`{"page": "f78r", "image": "0141-f78r.jpg", "by": "<your agent label>", "nodes": [...], "edges": [...], "figures": [...], "notes": "..."}`.
Do not edit any other file in the repository. No network access. CPU only. Do not call any local model server.
