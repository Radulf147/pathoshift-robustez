# Preve a validacao limpa, a estressada ou a robustez com um modelo da familia A ou da B.
# Uso: python src/prever.py <modelo> <seed> [estressada ou robustez], por exemplo
#   python src/prever.py B-M1 42
#   sem o terceiro argumento: preve o validation.csv e confere o CSV no avaliador oficial
#   com estressada: preve as 27.000 linhas de data/derivados/val_estressada.csv e calcula as
#   metricas em Python, uma linha por condicao. Precisa da validacao limpa ja prevista
#   com robustez: so depois do congelamento (notas/decisoes.md, D16). Preve o robustness.csv,
#   confere o CSV no avaliador oficial e calcula a queda no total e por tipo de defeito.
#   Precisa da validacao limpa ja prevista
# Familia A: usa as features do cache (python src/features.py), em CPU.
# Familia B: usa a GPU se houver. Os CSVs de entrega saem depois, em CPU com 4 threads.

import sys

import joblib
import pandas as pd
import torch

from avaliar import metricas_csv, rodar_avaliador, tabela_estressada, tabela_robustez
from cnn import PatchDataset, carregar_modelo, criar_loader, escolher_device, prever
from config import (ARQUITETURA, CLASSES, LOTE, MODELOS_A, MODELOS_B, PASTA_DERIVADOS,
                    PASTA_MODELOS, PASTA_RESULTADOS, SEED, WORKERS)
from dados import ler_manifesto, ler_robustez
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
    X = carregar_features(conjunto, MODELOS_A[modelo]["preproc"])
    return probabilidades(classificador, X)


def probabilidades_b(modelo, seed, caminhos, defeitos=None, workers=None):
    device = escolher_device()
    if device.type == "cpu":
        torch.set_num_threads(4)
    print(f"rede no {device.type}", flush=True)
    rede = carregar_modelo(ARQUITETURA, PASTA_MODELOS / f"{modelo}_seed{seed}.pt", device)
    # os defeitos dependem so da linha, entao os workers nao mudam o resultado
    if workers is None:
        workers = 0 if defeitos is None else WORKERS
    dataset = PatchDataset(caminhos, defeitos=defeitos, preproc=MODELOS_B[modelo]["preproc"])
    lotes = criar_loader(dataset, LOTE, device, SEED, workers=workers)
    return prever(rede, lotes, device)


def caminhos_e_defeitos(lista):
    # caminho da imagem de origem (pelo validation.csv) e defeito de cada linha da validacao
    # estressada ou da robustez
    validacao = ler_manifesto("validation.csv")
    caminho_de = dict(zip(validacao["image_id"], validacao["image_path"]))
    caminhos = [caminho_de[i] for i in lista["source_image_id"]]
    defeitos = list(zip(lista["tipo"], lista["parametros"], lista["seed"]))
    return caminhos, defeitos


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
        probs = probabilidades_b(modelo, seed, *caminhos_e_defeitos(lista))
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


def prever_robustez(modelo, seed, pasta):
    # um defeito por imagem, com o tipo, os parametros e a seed da linha do robustness.csv
    robustez = ler_robustez()
    if modelo in MODELOS_A:
        probs = probabilidades_a(modelo, seed, "robustez")
    else:
        probs = probabilidades_b(modelo, seed, *caminhos_e_defeitos(robustez))
    arquivo = pasta / "predictions_robustness.csv"
    predicoes = salvar_csv(robustez[["image_id"]], probs, arquivo)
    m = rodar_avaliador("robustness.csv", arquivo, pasta / "metricas_robustness.json")
    print(f"CSV aceito pelo avaliador, F1-macro {m['f1_macro']:.4f}")
    # a queda compara com a validacao limpa da mesma seed
    limpa = pd.read_csv(pasta / "predictions_validation.csv")
    previsto_limpo = dict(zip(limpa["image_id"], limpa["predicted_label"]))
    tabela = tabela_robustez(robustez, predicoes["predicted_label"], previsto_limpo)
    # o rotulo do avaliador vem da coluna label do manifesto, e o nosso, do labels.csv
    if abs(tabela["f1_macro"].iloc[0] - m["f1_macro"]) > 1e-9:
        sys.exit("o F1-macro em Python nao bate com o do avaliador oficial na robustez")
    tabela.to_csv(pasta / "metricas_robustness.csv", index=False, encoding="utf-8")
    for _, linha in tabela.iterrows():
        print(f"{linha['tipo']:20s} {linha['imagens']:5d} imagens, F1-macro {linha['f1_macro']:.4f}, "
              f"limpo nas mesmas imagens {linha['f1_limpo']:.4f}, queda {linha['queda'] * 100:.2f} pontos")


def main():
    modelos = {**MODELOS_A, **MODELOS_B}
    argumentos = sys.argv[1:]
    conjunto = argumentos[2] if len(argumentos) == 3 else "validacao"
    if (len(argumentos) not in (2, 3) or conjunto not in ("validacao", "estressada", "robustez")
            or argumentos[0] not in modelos or not argumentos[1].isdigit()):
        sys.exit(f"uso: python src/prever.py <modelo> <seed> [estressada ou robustez], "
                 f"com o modelo entre {list(modelos)}")
    modelo, seed = argumentos[0], int(argumentos[1])
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    # as metricas sao o ultimo arquivo gravado. Se elas existem, a predicao terminou
    nome = {"validacao": "metricas_validation.json", "estressada": "metricas_val_estressada.csv",
            "robustez": "metricas_robustness.csv"}[conjunto]
    if (pasta / nome).exists():
        sys.exit(f"{nome} ja existe em {modelo}/{pasta.name}. Guarde o antigo com outro nome")

    pasta.mkdir(parents=True, exist_ok=True)
    print(f"{modelo}, seed {seed}")
    if conjunto == "estressada":
        prever_estressada(modelo, seed, pasta)
    elif conjunto == "robustez":
        prever_robustez(modelo, seed, pasta)
    else:
        prever_validacao(modelo, seed, pasta)


if __name__ == "__main__":
    main()
