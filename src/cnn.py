# Familia B: Dataset, criacao da CNN, treino e predicao.

import random
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import f1_score
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models

from config import CHANCE_DEFEITO, CLASSES, DECAIMENTO, EPOCAS, LOTE, WORKERS
from dados import abrir_imagem
from preprocessamento import preparar_imagem, sortear_defeito

# media e desvio do ImageNet, um valor por canal
MEDIA = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
DESVIO = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)


def fixar_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def escolher_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def aumentar(x):
    # so espelhamentos e giros de 90 graus, sem mexer na cor
    if torch.rand(1) < 0.5:
        x = torch.flip(x, [2])
    if torch.rand(1) < 0.5:
        x = torch.flip(x, [1])
    giros = int(torch.randint(4, (1,)))
    return torch.rot90(x, giros, [1, 2])


class PatchDataset(Dataset):
    # rotulos vem de ler_rotulos (labels.csv). Na predicao nao precisa deles
    # defeitos, quando vem, tem um (tipo, parametros, seed) por imagem
    # preproc e o pre-processamento do modelo (None, "a", "b" ou "ab"), igual para todas
    # aumentacao sorteia um defeito novo cada vez que a imagem e lida:
    #   "metade" (M3 e M4, D12): defeito com chance de 50%
    #   "copia" (M5, D14): o dataset tem o dobro do tamanho. A primeira metade sao as imagens
    #   limpas, e a segunda, uma copia de cada, sempre com defeito
    def __init__(self, caminhos, rotulos=None, treino=False, defeitos=None, preproc=None,
                 aumentacao=None):
        if aumentacao and (not treino or defeitos is not None):
            raise ValueError("a aumentacao so vale no treino, sem lista de defeitos")
        self.caminhos = list(caminhos)
        self.rotulos = rotulos
        self.treino = treino
        self.defeitos = defeitos
        self.preproc = preproc
        self.aumentacao = aumentacao

    def __len__(self):
        if self.aumentacao == "copia":
            return 2 * len(self.caminhos)
        return len(self.caminhos)

    def __getitem__(self, i):
        # no M5, os indices da segunda metade sao as copias das mesmas imagens
        copia = self.aumentacao == "copia" and i >= len(self.caminhos)
        if copia:
            i -= len(self.caminhos)
        defeito = None if self.defeitos is None else self.defeitos[i]
        if self.aumentacao == "metade" or copia:
            # a seed do sorteio vem do gerador do torch, que o DataLoader fixa em cada worker
            # a partir da seed do treino, como nos espelhamentos e giros. Assim o sorteio muda
            # a cada epoca e se repete igual com a mesma seed
            gerador = np.random.default_rng(int(torch.randint(2**31 - 1, (1,))))
            defeito = sortear_defeito(gerador, 1 if copia else CHANCE_DEFEITO)
        # o defeito e o pre-processamento entram na imagem uint8, antes da normalizacao
        # do ImageNet
        imagem = preparar_imagem(abrir_imagem(self.caminhos[i]), defeito, self.preproc)
        x = torch.from_numpy(imagem).permute(2, 0, 1)
        if self.treino:
            x = aumentar(x)
        x = (x.float() / 255 - MEDIA) / DESVIO
        rotulo = -1 if self.rotulos is None else self.rotulos[i]
        return x, rotulo


def criar_loader(dataset, lote, device, seed, embaralhar=False, workers=0):
    # o gerador controla a ordem dos lotes e os aumentos feitos nos workers
    # os workers ficam abertos entre as epocas, porque abrir de novo demora no Windows
    gerador = torch.Generator().manual_seed(seed)
    return DataLoader(dataset, batch_size=lote, shuffle=embaralhar, num_workers=workers,
                      pin_memory=device.type == "cuda", generator=gerador,
                      persistent_workers=workers > 0)


def criar_modelo(arquitetura, imagenet=True):
    # pesos do ImageNet e camada final nova, com 9 saidas
    modelo = models.get_model(arquitetura, weights="DEFAULT" if imagenet else None)
    if arquitetura == "resnet50":
        modelo.fc = nn.Linear(modelo.fc.in_features, len(CLASSES))
    else:
        # na EfficientNet e na ConvNeXt a camada final e a ultima do classifier
        modelo.classifier[-1] = nn.Linear(modelo.classifier[-1].in_features, len(CLASSES))
    return modelo


def carregar_modelo(arquitetura, arquivo, device):
    # monta a rede sem baixar nada e le os pesos treinados
    modelo = criar_modelo(arquitetura, imagenet=False)
    modelo.load_state_dict(torch.load(arquivo, map_location=device))
    return modelo.to(device)


def treinar_epoca(modelo, lotes, otimizador, scaler, device):
    # uma passada pelos lotes, com precisao mista so na GPU. Devolve a perda media
    modelo.train()
    criterio = nn.CrossEntropyLoss()
    soma = torch.zeros(1, device=device)
    total = 0
    for x, y in lotes:
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)
        otimizador.zero_grad()
        with torch.autocast(device.type, enabled=device.type == "cuda"):
            perda = criterio(modelo(x), y)
        scaler.scale(perda).backward()
        scaler.step(otimizador)
        scaler.update()
        soma += perda.detach() * len(y)
        total += len(y)
    return soma.item() / total


def prever(modelo, lotes, device):
    # probabilidade das 9 classes de cada imagem, na ordem dos lotes
    modelo.eval()
    partes = []
    with torch.inference_mode():
        for x, _ in lotes:
            saida = modelo(x.to(device))
            partes.append(torch.softmax(saida, dim=1).cpu())
    return torch.cat(partes).numpy()


def treinar(arquitetura, taxa, seed, treino, validacao, device, epocas=EPOCAS,
            depois_da_epoca=None):
    # receita completa. Devolve o modelo da ultima epoca e a curva, com uma linha por epoca
    # a seed controla a camada final nova, a ordem dos lotes e os aumentos
    # depois_da_epoca so e usado no treino de demonstracao (D17): e chamado com (epoca, modelo)
    # antes do treino, com epoca 0, e no fim de cada epoca. Gravar os pesos nao sorteia nada,
    # entao o treino fica igual
    fixar_seed(seed)
    lotes_treino = criar_loader(treino, LOTE, device, seed, embaralhar=True, workers=WORKERS)
    # a validacao e pequena e le sem workers, para sobrar RAM
    lotes_val = criar_loader(validacao, LOTE, device, seed)
    modelo = criar_modelo(arquitetura).to(device)
    otimizador = torch.optim.AdamW(modelo.parameters(), lr=taxa, weight_decay=DECAIMENTO)
    # a taxa muda uma vez por epoca e desce em cosseno ate o fim do treino
    agenda = torch.optim.lr_scheduler.CosineAnnealingLR(otimizador, T_max=epocas)
    scaler = torch.amp.GradScaler(device.type, enabled=device.type == "cuda")
    if depois_da_epoca is not None:
        depois_da_epoca(0, modelo)

    curva = []
    for epoca in range(1, epocas + 1):
        inicio = time.perf_counter()
        taxa_da_epoca = otimizador.param_groups[0]["lr"]
        perda = treinar_epoca(modelo, lotes_treino, otimizador, scaler, device)
        agenda.step()

        # o F1 da validacao so serve para ver a curva, nao escolhe a epoca
        previstos = prever(modelo, lotes_val, device).argmax(axis=1)
        f1 = f1_score(validacao.rotulos, previstos, labels=list(range(len(CLASSES))),
                      average=None, zero_division=0)
        segundos = time.perf_counter() - inicio

        linha = {"epoca": epoca, "taxa": taxa_da_epoca, "perda_treino": perda,
                 "f1_macro": f1.mean(), "segundos": segundos}
        for classe, valor in zip(CLASSES, f1):
            linha[f"f1_{classe}"] = valor
        curva.append(linha)
        print(f"epoca {epoca}/{epocas}: perda {perda:.4f}, F1-macro {f1.mean():.4f}, "
              f"{segundos:.1f} s", flush=True)
        if depois_da_epoca is not None:
            depois_da_epoca(epoca, modelo)
    return modelo, pd.DataFrame(curva)


def salvar_pesos(modelo, arquivo):
    # grava com outro nome e renomeia, para um arquivo cortado no meio nao valer como pronto
    temporario = arquivo.with_suffix(".tmp")
    torch.save(modelo.state_dict(), temporario)
    temporario.replace(arquivo)
