"""python3 -m ledger_tool build | upload   (run from the kit root)."""
import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
