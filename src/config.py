# Caminhos e constantes usados pelos outros scripts.

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_KIT = RAIZ / "data" / "PathoShift-CRC-kit"
PASTA_MANIFESTOS = PASTA_KIT / "manifests"
PASTA_MODELOS = RAIZ / "modelos"
PASTA_RESULTADOS = RAIZ / "resultados"

CLASSES = ["ADI", "BACK", "DEB", "LYM", "MUC", "MUS", "NORM", "STR", "TUM"]
SEED = 42

# receita da familia B (notas/arquitetura.md, secao 7)
EPOCAS = 20
LOTE = 64
DECAIMENTO = 1e-4
WORKERS = 2  # os aumentos dependem deste numero, entao ele fica igual em todos os treinos
