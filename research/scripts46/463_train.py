#!/usr/bin/env python3
"""Train one recognizer with kraken (ketos train), CPU only, resumable.

    python3 scripts46/463_train.py voy|ctl|null0|null1|null2 [--threads N]

Every run uses the same network, input height, augmentation and stopping rule (preregistered
in PREREG46_VOYNICH_OCR.md).  Checkpoints go to var/round46/models/<run>/; a rerun resumes from
the newest checkpoint.  When training ends the best model is copied to
var/round46/models/<run>/best.safetensors and the log to results46/train_<run>.log.
"""
import os
import re
import shutil
import subprocess
import sys
import common46 as C

SPEC = ("[1,96,0,1 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,9,64 Do0.1,2 Mp2,1 "
        "Cr3,9,64 Do0.1,2 S1(1x0)1,3 Lbx200 Do0.1,2 Lbx200 Do0.1,2 Lbx200 Do]")
MAX_EPOCHS, MIN_EPOCHS, LAG = 60, 15, 10
BATCH, LR = 8, 0.001


def lists(run):
    sp = C.VAR / "splits"
    if run == "voy":
        return sp / "voy_train.lst", sp / "voy_val.lst"
    if run == "ctl":
        return sp / "ctl_train.lst", sp / "ctl_val.lst"
    if run.startswith("null"):
        return sp / f"{run}_train.lst", sp / f"{run}_val.lst"
    raise SystemExit(run)


def main():
    run = sys.argv[1]
    threads = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 4
    epochs = int(sys.argv[sys.argv.index("--epochs") + 1]) if "--epochs" in sys.argv else MAX_EPOCHS
    out = C.VAR / "models" / run
    out.mkdir(parents=True, exist_ok=True)
    tr, va = lists(run)
    ketos = str(C.KRAKEN_VENV / "bin" / "ketos")
    cmd = [ketos, "-d", "cpu", "--threads", str(threads), "--workers", "2", "-s", str(C.SEED),
           "train", "-f", "path", "-t", str(tr), "-e", str(va), "-o", str(out), "-s", SPEC,
           "--augment", "-B", str(BATCH), "-r", str(LR), "-q", "early", "--lag", str(LAG),
           "--min-epochs", str(MIN_EPOCHS), "-N", str(epochs), "--no-normalize-whitespace"]
    ck = sorted(out.glob("checkpoint_*.ckpt"), key=os.path.getmtime)
    if ck:
        cmd += ["--resume", str(ck[-1])]
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS=str(threads))
    log = C.VAR / "models" / f"{run}.log"
    with open(log, "a") as fh:
        fh.write("\n$ " + " ".join(cmd) + "\n")
        fh.flush()
        rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env)
    best = [p for p in out.glob("*.safetensors")]
    print(run, "rc", rc, "weights", [p.name for p in best])


if __name__ == "__main__":
    main()
