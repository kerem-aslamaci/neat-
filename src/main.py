import sys
from pathlib import Path

# Hem ana dizini hem de src klasörünü Python'a otomatik tanıtır
ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent
for path in (str(ROOT_DIR), str(SRC_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from game import Game

if __name__ == "__main__":
    Game().run()