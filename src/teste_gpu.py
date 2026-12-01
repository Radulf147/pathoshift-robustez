# Teste do ambiente da GPU (etapa 0.5). Nao escolhe nada e nao e resultado de modelo.
# Uso: python src/teste_gpu.py [a] [b] [c]   (sem argumento, roda as tres partes)
# a: uma epoca da EfficientNet-B0 na GPU
# b: memoria da ResNet-50 e da ConvNeXt-Tiny na GPU
# c: tempo de predicao da validacao em CPU e CSV conferido no avaliador

import subprocess
import sys
import time

import pandas as pd
import torch

from cnn import (PatchDataset, carregar_modelo, criar_loader, criar_modelo,
                 escolher_device, fixar_seed, prever, treinar_epoca)
from config import (CLASSES, PASTA_KIT, PASTA_MANIFESTOS, PASTA_MODELOS,
                    PASTA_RESULTADOS, SEED)
from dados import ler_manifesto, ler_rotulos

LOTE = 64
WORKERS = 4
PASSOS = 20
TAXA = 1e-4  # so para o teste, a taxa de verdade sai na etapa 1.3
GIB = 2 ** 30
PESOS = PASTA_MODELOS / "teste_effb0.pt"
PASTA_TESTE = PASTA_RESULTADOS / "teste_effb0"  # fora do git


def preparar_treino(arquitetura, device):
    modelo = criar_modelo(arquitetura).to(device)
    otimizador = torch.optim.AdamW(modelo.parameters(), lr=TAXA, weight_decay=1e-4)
    scaler = torch.amp.GradScaler(device.type)
    return modelo, otimizador, scaler


def parte_a(device):
    print("== a) uma epoca da EfficientNet-B0")
    fixar_seed(SEED)
    treino = ler_manifesto("train.csv")
    dataset = PatchDataset(treino["image_path"], ler_rotulos(treino["image_id"]), treino=True)
    loader = criar_loader(dataset, LOTE, device, SEED, embaralhar=True, workers=WORKERS)
    modelo, otimizador, scaler = preparar_treino("efficientnet_b0", device)

    torch.cuda.reset_peak_memory_stats()
    inicio = time.perf_counter()
    perda = treinar_epoca(modelo, loader, otimizador, scaler, device)
    segundos = time.perf_counter() - inicio
    alocado = torch.cuda.max_memory_allocated() / GIB
    reservado = torch.cuda.max_memory_reserved() / GIB
    print(f"{len(dataset)} imagens, lote {LOTE}, {WORKERS} workers: {segundos:.1f} s")
    print(f"pico de memoria: {alocado:.2f} GiB alocados, {reservado:.2f} GiB reservados")
    print(f"perda media: {perda:.4f} (so para ver se o treino rodou sem erro numerico)")

    torch.save(modelo.state_dict(), PESOS)
    print(f"pesos salvos em {PESOS.name}")


def medir_memoria(arquitetura, lote, device):
    # le os lotes antes, para o tempo por passo medir so a GPU
    fixar_seed(SEED)
    treino = ler_manifesto("train.csv").head(PASSOS * lote)
    dataset = PatchDataset(treino["image_path"], ler_rotulos(treino["image_id"]), treino=True)
    lotes = list(criar_loader(dataset, lote, device, SEED, embaralhar=True, workers=WORKERS))

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    livre = torch.cuda.mem_get_info()[0] / GIB
    modelo, otimizador, scaler = preparar_treino(arquitetura, device)
    inicio = time.perf_counter()
    treinar_epoca(modelo, lotes, otimizador, scaler, device)
    ms_imagem = (time.perf_counter() - inicio) * 1000 / len(dataset)
    alocado = torch.cuda.max_memory_allocated() / GIB
    reservado = torch.cuda.max_memory_reserved() / GIB
    print(f"{arquitetura}, lote {lote}, {len(lotes)} passos: {alocado:.2f} GiB alocados, "
          f"{reservado:.2f} GiB reservados, {livre:.2f} GiB livres antes, "
          f"{ms_imagem:.1f} ms por imagem")


def parte_b(device):
    # no Windows, so da erro de memoria com o sysmem fallback desligado no app da NVIDIA
    print("== b) memoria em 20 passos de treino")
    for arquitetura in ["resnet50", "convnext_tiny"]:
        for lote in [64, 32]:
            try:
                medir_memoria(arquitetura, lote, device)
                break
            except torch.cuda.OutOfMemoryError:
                print(f"{arquitetura}, lote {lote}: faltou memoria")


def salvar_csv(ids, probs, arquivo):
    # to_csv com utf-8 nao grava BOM, que o avaliador recusa
    tabela = pd.DataFrame({
        "image_id": ids,
        "predicted_label": [CLASSES[k] for k in probs.argmax(axis=1)],
        "confidence": probs.max(axis=1),
    })
    tabela.to_csv(arquivo, index=False, encoding="utf-8")


def rodar_avaliador(arquivo):
    # so interessa se o CSV foi aceito, por isso as metricas nao sao mostradas
    r = subprocess.run(["node", PASTA_KIT / "evaluate_pathoshift_crc.mjs",
                        "--manifest", PASTA_MANIFESTOS / "validation.csv",
                        "--predictions", arquivo,
                        "--output", PASTA_TESTE / "metricas_validation.json"],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode == 0:
        print("avaliador: CSV aceito (codigo 0)")
    else:
        print(f"avaliador: CSV recusado (codigo {r.returncode}) {r.stderr}")


def parte_c():
    print("== c) predicao da validacao em CPU com 4 threads")
    fixar_seed(SEED)
    torch.set_num_threads(4)
    device = torch.device("cpu")
    validacao = ler_manifesto("validation.csv")
    dataset = PatchDataset(validacao["image_path"])
    # sem workers, para a leitura nao usar nucleos alem dos 4
    loader = criar_loader(dataset, LOTE, device, SEED)

    # le tudo uma vez antes, para as tres redes usarem o mesmo cache de disco
    inicio = time.perf_counter()
    for _ in loader:
        pass
    print(f"so leitura e normalizacao de {len(dataset)} imagens: "
          f"{time.perf_counter() - inicio:.1f} s")

    for arquitetura in ["efficientnet_b0", "resnet50", "convnext_tiny"]:
        if arquitetura == "efficientnet_b0":
            modelo = carregar_modelo(arquitetura, PESOS, device)
        else:
            modelo = criar_modelo(arquitetura).to(device)
        inicio = time.perf_counter()
        probs = prever(modelo, loader, device)
        print(f"{arquitetura}: {time.perf_counter() - inicio:.1f} s, com a leitura")

        if arquitetura == "efficientnet_b0":
            PASTA_TESTE.mkdir(parents=True, exist_ok=True)
            arquivo = PASTA_TESTE / "predictions_validation.csv"
            salvar_csv(validacao["image_id"], probs, arquivo)
            rodar_avaliador(arquivo)


def main():
    partes = sys.argv[1:] or ["a", "b", "c"]
    device = escolher_device()
    print(f"torch {torch.__version__}, device: {device}")
    if device.type == "cuda":
        print(torch.cuda.get_device_name(0))
    elif "a" in partes or "b" in partes:
        print("as partes a e b precisam da GPU")
        return

    if "a" in partes:
        parte_a(device)
    if "b" in partes:
        parte_b(device)
    if "c" in partes:
        parte_c()


if __name__ == "__main__":
    main()
