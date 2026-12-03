"""Compatibility entry point; the project check lives in scripts/."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[1]/"scripts/check.py"),run_name="__main__")
