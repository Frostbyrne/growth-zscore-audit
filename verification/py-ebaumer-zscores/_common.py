"""Loads e-baumer/zscores @ c3462a5 (git clone https://github.com/e-baumer/zscores; here the
adapter's pinned checkout adapters/py-ebaumer-zscores/src)."""
import os, sys
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'adapters', 'py-ebaumer-zscores', 'src')
sys.path.insert(0, SRC)
from zscore_finder import ZScores  # noqa: E402
zs = ZScores(os.path.join(SRC, 'data'))   # README: ZScores('/path/to/zscore/tables')


def show(label, fn, who, note=""):
    try:
        v = fn()
    except Exception as e:  # noqa: BLE001
        v = type(e).__name__
    print(f"{label:58s} library={str(v):>8s}  WHO={who}  {note}")
