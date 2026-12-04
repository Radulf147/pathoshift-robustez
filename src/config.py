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

# aumentacao do M3 e do M4 (notas/decisoes.md, D12): metade das imagens de treino recebe um
# defeito, com o tipo sorteado entre os quatro e a intensidade uniforme nestas faixas
CHANCE_DEFEITO = 0.5
FAIXAS_AUMENTACAO = {
    "brightness": [-0.20, 0.20],
    "contrast": [0.80, 1.40],
    "quality": [15, 90],  # inteiro, com as duas pontas
    "sigma": [0.3, 2.0],
    "stddev": [2, 20],
}

# variante do M2 usada no M4 de cada familia (notas/decisoes.md, D13)
VARIANTE_M4 = {"A": "A-M2ab", "B": "B-M2a"}

# familia A: regressao logistica multinomial (notas/decisoes.md, D1)
VALORES_C = [0.1, 1, 10]  # candidatos, escolhidos na validacao limpa
MAX_ITER = 5000  # alto o bastante para o lbfgs convergir. O treino confere
C_LOGISTICA = 10  # escolhido na etapa 1.2 (notas/decisoes.md, D9)

# o que muda em cada modelo. A aumentacao pode ser None (sem), "metade" (M3 e M4, D12:
# cada imagem tem 50% de chance de defeito) ou "copia" (M5, D14: as 9.000 imagens limpas
# mais uma copia de cada com defeito)
MODELOS_A = {
    "A-M1": {"preproc": None, "aumentacao": None},
    "A-M2a": {"preproc": "a", "aumentacao": None},
    "A-M2b": {"preproc": "b", "aumentacao": None},
    "A-M2ab": {"preproc": "ab", "aumentacao": None},
    "A-M3": {"preproc": None, "aumentacao": "metade"},
    "A-M4": {"preproc": "ab", "aumentacao": "metade"},  # o pre-processamento do A-M2ab (D13)
    "A-M5": {"preproc": "ab", "aumentacao": "copia"},  # o M4 com o dobro de imagens (D14)
}

MODELOS_B = {
    "B-M1": {"preproc": None, "aumentacao": None},
    "B-M2a": {"preproc": "a", "aumentacao": None},
    "B-M2b": {"preproc": "b", "aumentacao": None},
    "B-M2ab": {"preproc": "ab", "aumentacao": None},
    "B-M3": {"preproc": None, "aumentacao": "metade"},
    "B-M4": {"preproc": "a", "aumentacao": "metade"},  # o pre-processamento do B-M2a (D13)
    "B-M5": {"preproc": "a", "aumentacao": "copia"},  # o M4 com o dobro de imagens (D14)
}
