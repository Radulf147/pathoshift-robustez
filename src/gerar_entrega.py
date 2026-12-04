# Gera os entregaveis do modelo final (notas/decisoes.md, D15) em resultados/final/:
# predictions_validation.csv e predictions_robustness.csv no formato do contrato, em CPU com
# 4 threads, e confere os dois no avaliador oficial. Mede o tempo de cada manifesto e compara
# com as predicoes do mesmo modelo e seed feitas na GPU.
# Uso, com a GPU escondida (no PowerShell):
#   $env:CUDA_VISIBLE_DEVICES = "-1"; .venv\Scripts\python.exe src\gerar_entrega.py B-M3 42
# So para a familia B. Na familia A as features vem do cache, e o tempo nao contaria o calculo
# delas.

import sys
import time

import cv2
import numpy as np
import pandas as pd
import torch

from avaliar import rodar_avaliador
from config import MODELOS_B, PASTA_RESULTADOS
from dados import ler_manifesto, ler_robustez
from prever import caminhos_e_defeitos, probabilidades_b, salvar_csv


def gerar(modelo, seed, pasta, pasta_gpu):
    # pasta: onde gravar os entregaveis. pasta_gpu: onde estao as predicoes feitas na GPU
    linhas = []
    for nome in ["validation", "robustness"]:
        # o tempo conta a leitura do manifesto e das imagens, os defeitos, o pre-processamento,
        # a rede e a gravacao do CSV. Sem workers: tudo no mesmo processo, com as 4 threads
        inicio = time.perf_counter()
        if nome == "validation":
            tabela = ler_manifesto("validation.csv")
            probs = probabilidades_b(modelo, seed, tabela["image_path"], workers=0)
        else:
            tabela = ler_robustez()
            probs = probabilidades_b(modelo, seed, *caminhos_e_defeitos(tabela), workers=0)
        cpu = salvar_csv(tabela[["image_id"]], probs, pasta / f"predictions_{nome}.csv")
        segundos = time.perf_counter() - inicio

        m = rodar_avaliador(f"{nome}.csv", pasta / f"predictions_{nome}.csv",
                            pasta / f"metricas_{nome}.json")
        gpu = pd.read_csv(pasta_gpu / f"predictions_{nome}.csv")
        if list(gpu["image_id"]) != list(cpu["image_id"]):
            sys.exit(f"as predicoes da GPU e da CPU nao estao na mesma ordem ({nome})")
        mudam = int((gpu["predicted_label"] != cpu["predicted_label"]).sum())
        diferenca = float(np.abs(gpu["confidence"] - cpu["confidence"]).max())
        print(f"{nome}: {len(cpu)} imagens em {segundos:.1f} s, CSV aceito pelo avaliador, "
              f"F1-macro {m['f1_macro']:.4f}. Contra a GPU: {mudam} mudam de classe, maior "
              f"diferenca na confianca {diferenca:.2e}", flush=True)
        linhas.append({"modelo": modelo, "seed": seed, "manifesto": f"{nome}.csv",
                       "imagens": len(cpu), "segundos": segundos, "threads": torch.get_num_threads(),
                       "f1_macro": m["f1_macro"], "mudam_de_classe_contra_gpu": mudam,
                       "maior_diferenca_confianca": diferenca})
    pd.DataFrame(linhas).to_csv(pasta / "entrega.csv", index=False, encoding="utf-8")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in MODELOS_B or not sys.argv[2].isdigit():
        sys.exit(f"uso: python src/gerar_entrega.py <modelo> <seed>, com o modelo entre {list(MODELOS_B)}")
    if torch.cuda.is_available():
        sys.exit("a GPU esta visivel. Esconda com CUDA_VISIBLE_DEVICES=-1")
    # o OpenCV (defeitos e filtro) tambem fica com 4 threads
    cv2.setNumThreads(4)
    modelo, seed = sys.argv[1], int(sys.argv[2])
    pasta = PASTA_RESULTADOS / "final"
    if (pasta / "entrega.csv").exists():
        sys.exit("os entregaveis ja existem em resultados/final/. Guarde os antigos com outro nome")
    pasta.mkdir(parents=True, exist_ok=True)
    print(f"{modelo}, seed {seed}, em CPU")
    gerar(modelo, seed, pasta, PASTA_RESULTADOS / modelo / f"seed{seed}")


if __name__ == "__main__":
    main()
