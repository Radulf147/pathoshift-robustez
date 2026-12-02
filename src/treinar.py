# Treina um modelo da familia B com a receita congelada (notas/decisoes.md, D3, D7 e D8).
# Uso: python src/treinar.py <modelo> <seed>, por exemplo python src/treinar.py B-M1 43
# Salva os pesos em modelos/<modelo>_seed<n>.pt e a curva em resultados/<modelo>/seed<n>/.

import sys

from cnn import PatchDataset, escolher_device, salvar_pesos, treinar
from config import ARQUITETURA, MODELOS_B, PASTA_MODELOS, PASTA_RESULTADOS, TAXA
from dados import ler_manifesto, ler_rotulos


def montar_dados(modelo):
    # por enquanto so o B-M1, com imagens limpas. O pre-processamento (M2) e os
    # defeitos sorteados no treino (M3 a M5) entram aqui quando existirem
    if MODELOS_B[modelo]["preproc"] is not None or MODELOS_B[modelo]["aumentacao"]:
        sys.exit(f"{modelo} ainda nao esta implementado")
    tabela = ler_manifesto("train.csv")
    treino = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]), treino=True)
    tabela = ler_manifesto("validation.csv")
    validacao = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]))
    return treino, validacao


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in MODELOS_B or not sys.argv[2].isdigit():
        sys.exit(f"uso: python src/treinar.py <modelo> <seed>, com o modelo entre {list(MODELOS_B)}")
    modelo, seed = sys.argv[1], int(sys.argv[2])
    pesos = PASTA_MODELOS / f"{modelo}_seed{seed}.pt"
    if pesos.exists():
        sys.exit(f"{pesos.name} ja existe. Para treinar de novo, guarde o arquivo antigo com outro nome")
    device = escolher_device()
    if device.type != "cuda":
        sys.exit("o treino da familia B usa a GPU, e nenhuma foi encontrada")

    treino, validacao = montar_dados(modelo)
    print(f"== {modelo}, seed {seed}: {ARQUITETURA}, taxa {TAXA:g}", flush=True)
    rede, curva = treinar(ARQUITETURA, TAXA, seed, treino, validacao, device)

    # a curva vai antes dos pesos, porque o .pt marca o treino como pronto
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    pasta.mkdir(parents=True, exist_ok=True)
    curva.to_csv(pasta / "curva.csv", index=False)
    salvar_pesos(rede, pesos)
    print(f"treino em {curva['segundos'].sum() / 60:.1f} min, pesos em modelos/{pesos.name}")


if __name__ == "__main__":
    main()
