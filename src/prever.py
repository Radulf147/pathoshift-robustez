# Preve a validacao limpa ou a estressada com um modelo da familia A ou da familia B.
# Uso: python src/prever.py <modelo> <seed> [estressada], por exemplo python src/prever.py B-M1 42
#   sem o terceiro argumento: preve o validation.csv e confere o CSV no avaliador oficial
#   com estressada: preve as 27.000 linhas de data/derivados/val_estressada.csv e calcula as
#   metricas em Python, uma linha por condicao. Precisa da validacao limpa ja prevista
# Familia A: usa as features do cache (python src/features.py), em CPU.
# Familia B: usa a GPU se houver. Os CSVs de entrega saem depois, em CPU com 4 threads.

import sys

import joblib
import pandas as pd
import torch

from avaliar import metricas_csv, rodar_avaliador, tabela_estressada
from cnn import PatchDataset, carregar_modelo, criar_loader, escolher_device, prever
from config import (ARQUITETURA, CLASSES, LOTE, MODELOS_A, MODELOS_B, PASTA_DERIVADOS,
                    PASTA_MODELOS, PASTA_RESULTADOS, SEED, WORKERS)
from dados import ler_manifesto
from features import carregar_features, probabilidades


def salvar_csv(tabela, probs, arquivo):
    # to_csv com utf-8 nao grava BOM, que o avaliador recusa
    tabela = tabela.copy()
    tabela["predicted_label"] = [CLASSES[k] for k in probs.argmax(axis=1)]
    tabela["confidence"] = probs.max(axis=1)
    tabela.to_csv(arquivo, index=False, encoding="utf-8")
    return tabela


def probabilidades_a(modelo, seed, conjunto):
    # as linhas do cache seguem a ordem do manifesto ou da lista da validacao estressada
    # as colunas do predict_proba seguem as classes 0 a 8, a ordem de CLASSES
    classificador = joblib.load(PASTA_MODELOS / f"{modelo}_seed{seed}.joblib")
    return probabilidades(classificador, carregar_features(conjunto))


def probabilidades_b(modelo, seed, caminhos, defeitos=None):
    device = escolher_device()
    if device.type == "cpu":
        torch.set_num_threads(4)
    print(f"rede no {device.type}", flush=True)
    rede = carregar_modelo(ARQUITETURA, PASTA_MODELOS / f"{modelo}_seed{seed}.pt", device)
    # os defeitos dependem so da linha, entao os workers nao mudam o resultado
    workers = 0 if defeitos is None else WORKERS
    lotes = criar_loader(PatchDataset(caminhos, defeitos=defeitos), LOTE, device, SEED,
                         workers=workers)
    return prever(rede, lotes, device)


def prever_validacao(modelo, seed, pasta):
    validacao = ler_manifesto("validation.csv")
    if modelo in MODELOS_A:
        probs = probabilidades_a(modelo, seed, "validacao")
    else:
        probs = probabilidades_b(modelo, seed, validacao["image_path"])
    arquivo = pasta / "predictions_validation.csv"
    salvar_csv(validacao[["image_id"]], probs, arquivo)
    m = rodar_avaliador("validation.csv", arquivo, pasta / "metricas_validation.json")
    print(f"CSV aceito pelo avaliador, F1-macro {m['f1_macro']:.4f}")
    print("F1 por classe:", ", ".join(f"{c} {m['by_class'][c]['f1']:.4f}" for c in CLASSES))


def prever_estressada(modelo, seed, pasta):
    # a queda e medida contra a validacao limpa da mesma seed
    f1_limpo = metricas_csv(pasta / "predictions_validation.csv")["f1_macro"]
    lista = pd.read_csv(PASTA_DERIVADOS / "val_estressada.csv")
    if modelo in MODELOS_A:
        probs = probabilidades_a(modelo, seed, "val_estressada")
    else:
        validacao = ler_manifesto("validation.csv")
        caminho_de = dict(zip(validacao["image_id"], validacao["image_path"]))
        caminhos = [caminho_de[i] for i in lista["source_image_id"]]
        defeitos = list(zip(lista["tipo"], lista["parametros"], lista["seed"]))
        probs = probabilidades_b(modelo, seed, caminhos, defeitos)
    predicoes = salvar_csv(lista[["source_image_id", "tipo", "nivel"]], probs,
                           pasta / "predictions_val_estressada.csv")
    tabela = tabela_estressada(predicoes, f1_limpo)
    tabela.to_csv(pasta / "metricas_val_estressada.csv", index=False, encoding="utf-8")
    print(f"F1-macro limpo {f1_limpo:.4f}")
    for _, linha in tabela.iterrows():
        print(f"{linha['tipo']:20s} {linha['nivel']:6s} F1-macro {linha['f1_macro']:.4f}, "
              f"queda {linha['queda'] * 100:.2f} pontos")
    print(f"media das 12 condicoes: F1-macro {tabela['f1_macro'].mean():.4f}, "
          f"queda {tabela['queda'].mean() * 100:.2f} pontos")


def main():
    modelos = {**MODELOS_A, **MODELOS_B}
    argumentos = sys.argv[1:]
    estressada = argumentos[2:] == ["estressada"]
    if (len(argumentos) not in (2, 3) or (len(argumentos) == 3 and not estressada)
            or argumentos[0] not in modelos or not argumentos[1].isdigit()):
        sys.exit(f"uso: python src/prever.py <modelo> <seed> [estressada], "
                 f"com o modelo entre {list(modelos)}")
    modelo, seed = argumentos[0], int(argumentos[1])
    # o pre-processamento do M2 tambem vale na predicao e entra aqui quando existir
    if modelos[modelo]["preproc"] is not None:
        sys.exit(f"{modelo} ainda nao esta implementado")
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    nome = "predictions_val_estressada.csv" if estressada else "predictions_validation.csv"
    if (pasta / nome).exists():
        sys.exit(f"{nome} ja existe em {pasta.name}. Guarde o antigo com outro nome")

    pasta.mkdir(parents=True, exist_ok=True)
    print(f"{modelo}, seed {seed}")
    if estressada:
        prever_estressada(modelo, seed, pasta)
    else:
        prever_validacao(modelo, seed, pasta)


if __name__ == "__main__":
    main()
