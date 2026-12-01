# Etapa 1.3: treina o B-M1 com 3 redes e 2 taxas e junta os numeros num resumo.
# Nao escolhe nada. A regra de escolha e aplicada depois, a mao, com o resumo.
# Uso: python src/escolher_arquitetura.py
# Se parar no meio, rode de novo: combinacao com o .pt salvo e pulada.
# Para medir o tempo em CPU de novo, guarde o tempo_cpu.csv com outro nome e rode outra vez.

import os
import subprocess
import sys
import time

import pandas as pd
import torch

from cnn import PatchDataset, carregar_modelo, criar_loader, escolher_device, prever, treinar
from config import (CLASSES, DECAIMENTO, EPOCAS, LOTE, PASTA_MODELOS, PASTA_RESULTADOS,
                    SEED, WORKERS)
from dados import ler_manifesto, ler_rotulos

REDES = ["efficientnet_b0", "resnet50", "convnext_tiny"]
TAXAS = ["1e-4", "3e-4"]  # texto, porque tambem entram no nome dos arquivos
MEDIDAS = 3
THREADS = 4
PASTA = PASTA_RESULTADOS / "B-M1_escolha"
TEMPOS = PASTA / "tempo_cpu.csv"


def arquivo_modelo(rede, taxa):
    return PASTA_MODELOS / f"B-M1_{rede}_lr{taxa}_seed{SEED}.pt"


def arquivo_curva(rede, taxa):
    return PASTA / f"{rede}_lr{taxa}.csv"


def treinar_combinacoes(device):
    tabela = ler_manifesto("train.csv")
    treino = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]), treino=True)
    tabela = ler_manifesto("validation.csv")
    validacao = PatchDataset(tabela["image_path"], ler_rotulos(tabela["image_id"]))

    for rede in REDES:
        for taxa in TAXAS:
            pesos = arquivo_modelo(rede, taxa)
            if pesos.exists():
                print(f"== {rede}, taxa {taxa}: ja treinada, pulando", flush=True)
                continue
            print(f"== {rede}, taxa {taxa}", flush=True)
            modelo, curva = treinar(rede, float(taxa), SEED, treino, validacao, device)

            # a curva vai antes do .pt, porque o .pt marca a combinacao como pronta
            curva.to_csv(arquivo_curva(rede, taxa), index=False)
            # grava com outro nome e renomeia, para um .pt cortado no meio nao valer como pronto
            temporario = pesos.with_suffix(".tmp")
            torch.save(modelo.state_dict(), temporario)
            temporario.replace(pesos)


def medir_cpu():
    # roda em outro processo, com a GPU escondida
    if torch.cuda.is_available():
        sys.exit("a GPU precisa estar escondida (CUDA_VISIBLE_DEVICES=-1)")
    torch.set_num_threads(THREADS)
    device = torch.device("cpu")
    validacao = PatchDataset(ler_manifesto("validation.csv")["image_path"])
    # sem workers, para a leitura nao usar nucleos alem dos 4
    lotes = criar_loader(validacao, LOTE, device, SEED)

    linhas = []
    # as redes se alternam, para um momento lento do notebook nao pesar em uma so
    for medida in range(1, MEDIDAS + 1):
        for rede in REDES:
            # o tempo depende da rede e nao da taxa, entao basta um dos dois modelos
            modelo = carregar_modelo(rede, arquivo_modelo(rede, TAXAS[0]), device)
            inicio = time.perf_counter()
            prever(modelo, lotes, device)
            segundos = time.perf_counter() - inicio
            linhas.append({"rede": rede, "medida": medida, "segundos": segundos})
            print(f"{rede}, medida {medida}: {segundos:.1f} s", flush=True)
    pd.DataFrame(linhas).to_csv(TEMPOS, index=False)


def numero(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


def linha_tabela(celulas):
    return "| " + " | ".join(celulas) + " |"


def escrever_resumo():
    tempos = pd.read_csv(TEMPOS)
    mediana = tempos.groupby("rede")["segundos"].median()

    geral = [linha_tabela(["Rede", "Taxa", f"F1-macro na época {EPOCAS}",
                           "Ganho nas últimas 3 épocas (pontos)",
                           "Tempo médio de época na GPU (s)", "Mediana em CPU (s)"]),
             "|---|---|---|---|---|---|"]
    classes = [linha_tabela(["Rede", "Taxa"] + CLASSES), "|---" * (2 + len(CLASSES)) + "|"]
    for rede in REDES:
        for taxa in TAXAS:
            curva = pd.read_csv(arquivo_curva(rede, taxa))
            if len(curva) != EPOCAS:
                sys.exit(f"{arquivo_curva(rede, taxa).name} tem {len(curva)} epocas, e nao {EPOCAS}")
            f1 = curva["f1_macro"]
            # 1 ponto = 0,01. A conta e a ultima epoca menos a de 3 epocas antes
            ganho = (f1.iloc[-1] - f1.iloc[-4]) * 100
            geral.append(linha_tabela([rede, taxa, numero(f1.iloc[-1], 4), numero(ganho, 2),
                                       numero(curva["segundos"].mean(), 1),
                                       numero(mediana[rede], 1)]))
            ultima = curva.iloc[-1]
            classes.append(linha_tabela([rede, taxa] + [numero(ultima[f"f1_{c}"], 4)
                                                        for c in CLASSES]))

    cpu = [linha_tabela(["Rede"] + [f"Medida {i} (s)" for i in range(1, MEDIDAS + 1)]
                        + ["Mediana (s)"]),
           "|---" * (MEDIDAS + 2) + "|"]
    for rede in REDES:
        medidas = tempos[tempos["rede"] == rede].sort_values("medida")["segundos"]
        cpu.append(linha_tabela([rede] + [numero(s, 1) for s in medidas]
                                + [numero(mediana[rede], 1)]))

    texto = [
        "# B-M1: resumo das 6 combinações",
        "",
        "Arquivo gerado por src/escolher_arquitetura.py. Ele só junta os números e não "
        "aplica a regra de escolha.",
        "",
        f"Receita: seed {SEED}, {EPOCAS} épocas, lote {LOTE}, AdamW com decaimento "
        f"{numero(DECAIMENTO, 4)}, taxa em cosseno, precisão mista, {WORKERS} workers no "
        "treino e sem parada antecipada. O modelo é o da última época.",
        "",
        "## Resultado na validação limpa",
        "",
        *geral,
        "",
        f"O ganho é o F1-macro da época {EPOCAS} menos o da época {EPOCAS - 3}, e 1 ponto "
        "vale 0,01. O tempo de época soma o treino e a predição da validação.",
        "",
        f"## F1 por classe na época {EPOCAS}",
        "",
        *classes,
        "",
        "## Tempo em CPU",
        "",
        f"Tempo para prever o validation.csv inteiro com {THREADS} threads e a GPU escondida, "
        f"contando a leitura das imagens, mas não a abertura do modelo. Usei os pesos da taxa "
        f"{TAXAS[0]}, porque o tempo depende da rede e não da taxa.",
        "",
        *cpu,
        "",
    ]
    (PASTA / "resumo.md").write_text("\n".join(texto), encoding="utf-8")
    print("resumo salvo em resultados/B-M1_escolha/resumo.md")


def main():
    if sys.argv[1:] == ["cpu"]:
        medir_cpu()
        return

    device = escolher_device()
    if device.type != "cuda":
        sys.exit("este script treina na GPU, e nenhuma foi encontrada")
    PASTA.mkdir(parents=True, exist_ok=True)
    treinar_combinacoes(device)

    if TEMPOS.exists():
        print("== tempo em CPU ja medido, pulando")
    else:
        print("== tempo em CPU com 4 threads e a GPU escondida", flush=True)
        # a variavel precisa existir antes de o CUDA iniciar, por isso o processo novo
        subprocess.run([sys.executable, __file__, "cpu"], check=True,
                       env={**os.environ, "CUDA_VISIBLE_DEVICES": "-1"})
    escrever_resumo()


if __name__ == "__main__":
    main()
