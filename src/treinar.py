# Treina um modelo da familia A ou da familia B.
# Uso: python src/treinar.py <modelo> <seed>, por exemplo python src/treinar.py B-M1 43
#   familia A: regressao logistica com o C escolhido (notas/decisoes.md, D1 e D9), sobre as
#   features do cache (python src/features.py). Salva modelos/<modelo>_seed<n>.joblib
#   familia B: receita congelada (D3, D7 e D8), na GPU. Salva modelos/<modelo>_seed<n>.pt
# O tempo de treino (familia A) ou a curva (familia B) vai para resultados/<modelo>/seed<n>/.

import sys

import joblib
import pandas as pd

from cnn import PatchDataset, escolher_device, salvar_pesos, treinar
from config import (ARQUITETURA, C_LOGISTICA, MODELOS_A, MODELOS_B, PASTA_MODELOS,
                    PASTA_RESULTADOS, TAXA)
from dados import ler_manifesto, ler_rotulos
from features import carregar_features, treinar_classificador


def treinar_familia_a(modelo, seed, pasta):
    # features do cache feitas com o pre-processamento do modelo. No M3, no M4 e no M5, o
    # treino usa as features das imagens com os defeitos sorteados (python src/features.py <modelo>)
    arquivo = PASTA_MODELOS / f"{modelo}_seed{seed}.joblib"
    if arquivo.exists():
        sys.exit(f"{arquivo.name} ja existe. Para treinar de novo, guarde o arquivo antigo com outro nome")
    aumentacao = MODELOS_A[modelo]["aumentacao"]
    X = carregar_features("treino", MODELOS_A[modelo]["preproc"], aumentacao)
    y = ler_rotulos(ler_manifesto("train.csv")["image_id"])
    if aumentacao == "copia":
        # no M5 as linhas sao as 9.000 limpas e depois as 9.000 copias, na mesma ordem
        y = y + y
    if len(X) != len(y):
        sys.exit(f"o cache tem {len(X)} linhas e o treino tem {len(y)} rotulos")

    print(f"== {modelo}, seed {seed}: regressao logistica, C = {C_LOGISTICA:g}", flush=True)
    classificador, segundos, n = treinar_classificador(C_LOGISTICA, X, y, seed)

    pasta.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{"C": C_LOGISTICA, "iteracoes": n, "segundos_treino": segundos}]).to_csv(
        pasta / "treino.csv", index=False)
    PASTA_MODELOS.mkdir(exist_ok=True)
    joblib.dump(classificador, arquivo)
    print(f"treino em {segundos:.1f} s ({n} iteracoes), modelo em modelos/{arquivo.name}")


def montar_dados_b(modelo):
    # o pre-processamento vale no treino e na validacao da curva
    # a aumentacao do M3, do M4 e do M5 so vale no treino. A validacao da curva fica limpa
    preproc = MODELOS_B[modelo]["preproc"]
    tabela = ler_manifesto("train.csv")
    treino = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]), treino=True,
                          preproc=preproc, aumentacao=MODELOS_B[modelo]["aumentacao"])
    tabela = ler_manifesto("validation.csv")
    validacao = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]),
                             preproc=preproc)
    return treino, validacao


def treinar_familia_b(modelo, seed, pasta):
    pesos = PASTA_MODELOS / f"{modelo}_seed{seed}.pt"
    if pesos.exists():
        sys.exit(f"{pesos.name} ja existe. Para treinar de novo, guarde o arquivo antigo com outro nome")
    device = escolher_device()
    if device.type != "cuda":
        sys.exit("o treino da familia B usa a GPU, e nenhuma foi encontrada")

    treino, validacao = montar_dados_b(modelo)
    print(f"== {modelo}, seed {seed}: {ARQUITETURA}, taxa {TAXA:g}", flush=True)
    rede, curva = treinar(ARQUITETURA, TAXA, seed, treino, validacao, device)

    # a curva vai antes dos pesos, porque o .pt marca o treino como pronto
    pasta.mkdir(parents=True, exist_ok=True)
    curva.to_csv(pasta / "curva.csv", index=False)
    salvar_pesos(rede, pesos)
    print(f"treino em {curva['segundos'].sum() / 60:.1f} min, pesos em modelos/{pesos.name}")


def main():
    modelos = list(MODELOS_A) + list(MODELOS_B)
    if len(sys.argv) != 3 or sys.argv[1] not in modelos or not sys.argv[2].isdigit():
        sys.exit(f"uso: python src/treinar.py <modelo> <seed>, com o modelo entre {modelos}")
    modelo, seed = sys.argv[1], int(sys.argv[2])
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    if modelo in MODELOS_A:
        treinar_familia_a(modelo, seed, pasta)
    else:
        treinar_familia_b(modelo, seed, pasta)


if __name__ == "__main__":
    main()
