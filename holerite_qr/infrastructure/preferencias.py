import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from holerite_qr.infrastructure.paths import PASTA_DADOS

ARQUIVO: Path = PASTA_DADOS / "config.json"


@dataclass
class Preferencias:
    cidade: str = "FEIRA DE SANTANA"   # campo 60 do BR Code


def carregar() -> Preferencias:
    if not ARQUIVO.exists():
        return Preferencias()
    try:
        dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return Preferencias()
    if not isinstance(dados, dict):
        return Preferencias()
    campos = Preferencias.__dataclass_fields__
    return Preferencias(**{k: v for k, v in dados.items() if k in campos and isinstance(v, str)})


def salvar(p: Preferencias) -> None:
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    temporario = ARQUIVO.with_suffix(".json.tmp")
    temporario.write_text(json.dumps(asdict(p), ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporario, ARQUIVO)
