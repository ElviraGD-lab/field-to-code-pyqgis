# The core of LineReach lives in the tool folder: linereach/linereach_core.py.
# This file only reads that file and runs it here, so the scripts in this folder keep working.
from pathlib import Path
exec((Path(__file__).resolve().parents[2] / "linereach" / "linereach_core.py").read_text(encoding="utf-8"))
