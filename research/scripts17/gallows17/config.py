"""Paths and constants.  Importing this module caps native thread pools at 1 per process."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""          # never touch the GPU
import pathlib
import sys
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE / "scripts16"))      # ghost16: prep, line detection
sys.path.insert(0, str(BASE / "scripts10"))      # lib10: transcription tokens
RESULTS = BASE / "results17"
CACHE = RESULTS / "cache"
EXAMPLES = RESULTS / "examples"
LINES_FILE = BASE / "data" / "eva_lines.jsonl"

N_WORKERS = 4            # hard cap from the task
SEED = 20261118

# ---- line detection / mapping (half resolution, ghost16) -----------------------------------
MAP_RHO = 0.5            # non-default detector settings: blob-count vs word-count Spearman needed
MAP_MIN_LINES = 6        # ... and at least this many lines on the page

# ---- full-resolution line crops (all lengths in units of the line pitch p) -------------------
CLOSE_K = 27             # px grey closing that removes pen strokes -> background
T_INK_MIN, T_INK_MAX, T_INK_REL = 0.07, 0.16, 0.40   # ink threshold = clip(REL * p99.5 darkness)
T_WEAK = 0.8             # hysteresis: weak ink = this share of the threshold, kept if attached to strong ink
BODY_HALF = 0.24         # x-height band: centre +- BODY_HALF * p
ASC_TOP = 1.30           # the stroke is searched from centre - ASC_TOP*p ...
ASC_BOT = 0.30           # ... to centre - ASC_BOT*p
WORD_GAP = 0.19          # empty columns >= WORD_GAP * p in the x-height band split words
WORD_GAPS_ALT = (0.22, 0.16, 0.25, 0.13)   # tried in this order when the default fails the prefix check
PREFIX_K = 3             # tier 'count': blob count = word count AND the first 3 word widths fit their glyph counts
PREFIX_K_LOOSE = 4       # tier 'prefix': counts differ, but the first 4 word widths fit (sensitivity only)
PREFIX_FIT = 1.3         # 'fit' = within this factor of the width the glyph count predicts (was 1.5 until the mapping control; see criteria_amendment_1.json)
GLYPH_GAP_PX = 1         # empty columns >= this split glyph-ish pieces inside a word
MIN_SPECK = 12           # px area; smaller ink components are ignored
H_KERNEL = 0.24          # length (in p) of the near-horizontal opening kernel
H_ANGLES = (-12, -8, -4, 0, 4, 8, 12)   # degrees
CHAIN_KERNEL = 0.10      # near-horizontal pieces at least this long (in p) can continue a broken stroke
CHAIN_GAP = 0.16         # a stroke may continue across a break of at most this (in p)
CHAIN_DY = 0.12          # ... if the vertical offset is at most this (in p)
BRIDGE_PX = 9            # broken (faint) stems are bridged over this many px when tracing an ascender
ABOVE_BUSY = 0.10        # writing over this share of the columns above = the line above is in the way
ASC_CLIP = 0.72          # ... then the trace zone starts this far above the line centre (in p), below that writing
MAX_NOISE = 0.12         # strokes in a zone with more other ink than this are set aside (paint, stains, drawings)
PREV_MAX_W = 1.2         # text components of the line above are narrower than this (in p)
FLOAT_MIN_W = 0.60       # a stemless (floating) top structure must be at least this wide (in p)
HOOK_DROP = 0.18         # end form: ink dropping this far below the stroke at its end = downturned hook (in p)
HOOK_RISE = 0.15         # ... rising this far above = upturned (in p)
PX_PER_UNIT = 0.35       # typical width of one nominal glyph unit (in p), for lines without a validated mapping
MIN_ASC = 0.30           # an ascender must rise at least this far above the zone bottom (in p)

# ---- pre-registered test constants (also written to results17/criteria.json) ----------------
TOL_PX = 6               # hit tolerance, px at full Yale resolution, each side of the first glyph
N_PERM = 10000           # permutations for both nulls (the issue asks for >= 1000)
ALPHA = 0.01

GALLOWS = ("cth", "ckh", "cph", "cfh", "p", "t", "k", "f")   # longest first

# ---- crossing classifier (px at full resolution) ---------------------------------------------
CROSS_TOUCH_PX = 2       # glyph ink within this many px below the stroke = touched
CROSS_ABOVE_PX = 4       # glyph ink reaching at least this far above the stroke, in contact = crossed
CROSS_MIN_COLS = 2       # ... on at least this many columns
CROSS_COVER = 0.30       # the stroke must lie over at least this share of the glyph's width

# ---- analysis constants fixed before any hit was scored ---------------------------------------
EXTENDED_MIN = 1.0       # a stroke is "extended" if its length (leg to right end) is >= this many line heights
MIN_N_SUBSET = 15        # the extended subset decides the verdict only if it has at least this many strokes
ENDINGS = ("aiin", "ain", "dy", "ol", "or", "ar", "y")   # frequent endings named in the issue; longest match first
