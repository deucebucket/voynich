# Confirming rare glyph instances (owner how-to)

Once the queue is published to the workshop (`python3 scripts_fontqa/fq22_publish_queue.py --publish`), open the font
voting screen (Rate glyphs) and pick the task **Font: confirm rare glyph instances**. Each card shows the glyph as the
font currently draws it (provisional) and one place on a page where it may occur, with a red box. Tap **thumbs up
(CONFIRM)** when the box holds that glyph, **thumbs down (REJECT)** when it does not (wrong glyph, damage, a stroke of a
neighbour), or write a note starting with **other:** and name what it really is (OTHER). Cards marked "needs location"
list the lines where the transcription has the glyph but no box was found; look on those lines and add a box if you
see it. Nothing changes in the font while you vote. When a glyph has 6 confirmed instances,
`python3 scripts_fontqa/fq23_retrace_confirmed.py --votes --rebuild` retraces it from exactly those instances and drops
its "provisional" mark. The same verdicts can also be typed into the `verdict` column of
`results_fontqa/v5/verify_queue/queue.csv` (CONFIRM / REJECT / OTHER); the script reads both.
