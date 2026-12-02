# Preve o validation.csv com um modelo da familia B e confere o CSV no avaliador oficial.
# Uso: python src/prever.py <modelo> <seed>, por exemplo python src/prever.py B-M1 42
# Usa a GPU se houver. Os CSVs de entrega saem depois, em CPU com 4 threads.

import sys

import pandas as pd
import torch

from avaliar import rodar_avaliador
from cnn import PatchDataset, carregar_modelo, criar_loader, escolher_device, prever
from config import (ARQUITETURA, CLASSES, LOTE, MODELOS_B, PASTA_MODELOS, PASTA_RESULTADOS,
                    SEED)
from dados import ler_manifesto


def salvar_csv(ids, probs, arquivo):
    # to_csv com utf-8 nao grava BOM, que o avaliador recusa
    tabela = pd.DataFrame({
        "image_id": ids,
        "predicted_label": [CLASSES[k] for k in probs.argmax(axis=1)],
        "confidence": probs.max(axis=1),
    })
    tabela.to_csv(arquivo, index=False, encoding="utf-8")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in MODELOS_B or not sys.argv[2].isdigit():
        sys.exit(f"uso: python src/prever.py <modelo> <seed>, com o modelo entre {list(MODELOS_B)}")
    modelo, seed = sys.argv[1], int(sys.argv[2])
    # o pre-processamento do M2 tambem vale na predicao e entra aqui quando existir
    if MODELOS_B[modelo]["preproc"] is not None:
        sys.exit(f"{modelo} ainda nao esta implementado")
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    arquivo = pasta / "predictions_validation.csv"
    if arquivo.exists():
        sys.exit(f"{arquivo.name} ja existe em {pasta.name}. Guarde o antigo com outro nome")

    device = escolher_device()
    if device.type == "cpu":
        torch.set_num_threads(4)
    rede = carregar_modelo(ARQUITETURA, PASTA_MODELOS / f"{modelo}_seed{seed}.pt", device)
    validacao = ler_manifesto("validation.csv")
    lotes = criar_loader(PatchDataset(validacao["image_path"]), LOTE, device, SEED)
    probs = prever(rede, lotes, device)

    pasta.mkdir(parents=True, exist_ok=True)
    salvar_csv(validacao["image_id"], probs, arquivo)
    metricas = rodar_avaliador("validation.csv", arquivo, pasta / "metricas_validation.json")
    print(f"{modelo}, seed {seed}, no {device.type}: CSV aceito pelo avaliador, "
          f"F1-macro {metricas['f1_macro']:.4f}")
    print("F1 por classe:", ", ".join(f"{c} {metricas['by_class'][c]['f1']:.4f}" for c in CLASSES))


if __name__ == "__main__":
    main()
