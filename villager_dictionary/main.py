#!/usr/bin/env python
"""Villager Dictionary 실행 진입점.

    python main.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from villager_dictionary.ui.app import run

if __name__ == "__main__":
    run()
