# Spot-check scripts (review 37-68)

Small reruns used for the "reported vs reproduced" column of `review/REVIEW_37_68.md`.
Run from the repo root, one thread, niced, for example:

    OMP_NUM_THREADS=1 nice -n 10 python3 review/checks/B/chk51.py

They import the published round functions and print to stdout. None writes into `resultsN/`.
Some need the files that are not in git (`data10/corpora10b.json`, `results22/work/`, `data15/`, `library/`).
`review/fixes/` holds the reference implementations of the corrected nulls and rescoring rules.
