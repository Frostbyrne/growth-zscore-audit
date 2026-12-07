"""Shared helper for the pygrowup repros: prints library vs WHO (reference/who2006.py) values."""
import logging
logging.disable(logging.WARNING)   # pygrowup logs 'too long for recumbent' etc.


def show(label, lib, who, note=""):
    print(f"{label:58s} library={str(lib):>8s}  WHO={who:+.3f}  {note}")
