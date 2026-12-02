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

# escolhidas na etapa 1.3 e congeladas (notas/decisoes.md, D7 e D8)
ARQUITETURA = "efficientnet_b0"
TAXA = 1e-4

# o que muda em cada modelo da familia B. M2 a M5 entram aqui quando
# o pre-processamento e as perturbacoes existirem
MODELOS_B = {
    "B-M1": {"preproc": None, "aumentacao": False},
}
