import os
import sys
from pathlib import Path

BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))

def pasta_dados() -> Path:
    base = Path(os.environ.get("APPDATA", Path.home())) / "HoleriteQR"
    base.mkdir(parents=True, exist_ok=True)
    return base


def recurso(relativo: str) -> Path:
    return BASE / relativo


PASTA_DADOS = pasta_dados()
DB = PASTA_DADOS / "holerites.db"
