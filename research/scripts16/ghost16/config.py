"""Paths and constants.  Importing this module caps native thread pools at 1 per process."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""          # never touch the GPU
import pathlib
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
RESULTS = BASE / "results16"
CACHE = RESULTS / "cache"
PREP_CACHE = CACHE / "prep"
LINES_FILE = BASE / "data" / "eva_lines.jsonl"
WORDS_FILE = BASE / "data" / "eva_words.jsonl"

N_WORKERS = 4            # hard cap from the task
SCALE = 0.5              # working resolution relative to the Yale full-size JPEG
T_INK = 0.15             # fine darkness above this = strong ink (own side or partner side)
INK_DILATE = 4           # px (working res) own-ink exclusion halo (v1 used 2; see REPORT16)
CLOSE_K = 13             # px grey-closing kernel that removes pen strokes -> fine background
COARSE_SIGMA = 60        # px Gaussian for the parchment level (coarse background)
PARTNER_BLUR = 1.5       # px blur of the partner darkness (diffusion through the skin)
SEARCH_WIN = (0.02, 0.08)  # registration search half-window as a share of (height, width); v1 used (0.08, 0.15)
N_DECOYS = 12            # wrong-leaf pairs per page used as the page-level null
SEED = 20261118
RETOUCHED = ["f1r", "f3v", "f26v", "f57v", "f67r2", "f71r", "f72v1", "f72v3", "f73r"]
# folios that are (part of) foldouts in the Yale image sequence: composite images, no simple mirror geometry
FOLDOUT_FOLIOS = {67, 68, 69, 70, 71, 72, 85, 86, 88, 89, 90, 94, 95, 100, 101, 102}
LINE_REL_HEIGHT = 0.40   # line peak must reach this share of the 90th-percentile projection value
LINE_MIN_RUN = 130        # px minimum width of a smeared glyph run that counts as text
