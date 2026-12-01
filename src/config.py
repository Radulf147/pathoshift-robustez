# Caminhos e constantes usados pelos outros scripts.

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_KIT = RAIZ / "data" / "PathoShift-CRC-kit"
PASTA_MANIFESTOS = PASTA_KIT / "manifests"
PASTA_MODELOS = RAIZ / "modelos"
PASTA_RESULTADOS = RAIZ / "resultados"

CLASSES = ["ADI", "BACK", "DEB", "LYM", "MUC", "MUS", "NORM", "STR", "TUM"]
SEED = 42
