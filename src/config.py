# Caminhos e constantes usados pelos outros scripts.

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_KIT = RAIZ / "data" / "PathoShift-CRC-kit"
PASTA_MANIFESTOS = PASTA_KIT / "manifests"
PASTA_MODELOS = RAIZ / "modelos"
PASTA_RESULTADOS = RAIZ / "resultados"
PASTA_DERIVADOS = RAIZ / "data" / "derivados"

CLASSES = ["ADI", "BACK", "DEB", "LYM", "MUC", "MUS", "NORM", "STR", "TUM"]
SEED = 42

# validacao estressada: 4 defeitos em 3 intensidades (notas/decisoes.md, D2),
# com os parametros no formato do manifesto
CONDICOES = {
    "brightness_contrast": {"fraca": "brightness=0.05;contrast=1.05",
                            "media": "brightness=0.10;contrast=1.15",
                            "forte": "brightness=0.20;contrast=1.30"},
    "jpeg": {"fraca": "quality=70", "media": "quality=50", "forte": "quality=20"},
    "gaussian_blur": {"fraca": "sigma=0.6", "media": "sigma=1.0", "forte": "sigma=1.8"},
    "gaussian_noise": {"fraca": "stddev=5", "media": "stddev=10", "forte": "stddev=18"},
}

# receita da familia B (notas/arquitetura.md, secao 7)
EPOCAS = 20
LOTE = 64
DECAIMENTO = 1e-4
WORKERS = 2  # os aumentos dependem deste numero, entao ele fica igual em todos os treinos

# escolhidas na etapa 1.3 e congeladas (notas/decisoes.md, D7 e D8)
ARQUITETURA = "efficientnet_b0"
TAXA = 1e-4

# pre-processamento do M2 (notas/decisoes.md, D10). Fixos, sem ajuste depois de ver resultado
SIGMA_A = 0.8  # tecnica A: filtro gaussiano
PERCENTIS_B = [1, 99]  # tecnica B: alongamento linear entre esses percentis

# familia A: regressao logistica multinomial (notas/decisoes.md, D1)
VALORES_C = [0.1, 1, 10]  # candidatos, escolhidos na validacao limpa
MAX_ITER = 5000  # alto o bastante para o lbfgs convergir. O treino confere
C_LOGISTICA = 10  # escolhido na etapa 1.2 (notas/decisoes.md, D9)

# o que muda em cada modelo da familia A
MODELOS_A = {
    "A-M1": {"preproc": None, "aumentacao": False},
    "A-M2a": {"preproc": "a", "aumentacao": False},
    "A-M2b": {"preproc": "b", "aumentacao": False},
    "A-M2ab": {"preproc": "ab", "aumentacao": False},
}

# o que muda em cada modelo da familia B. M3 a M5 entram aqui quando a aumentacao existir
MODELOS_B = {
    "B-M1": {"preproc": None, "aumentacao": False},
    "B-M2a": {"preproc": "a", "aumentacao": False},
    "B-M2b": {"preproc": "b", "aumentacao": False},
    "B-M2ab": {"preproc": "ab", "aumentacao": False},
}
