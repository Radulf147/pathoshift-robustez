# Familia B: Dataset, criacao da CNN, treino e predicao.

import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models

from config import CLASSES
from dados import abrir_imagem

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
    def __init__(self, caminhos, rotulos=None, treino=False):
        self.caminhos = list(caminhos)
        self.rotulos = rotulos
        self.treino = treino

    def __len__(self):
        return len(self.caminhos)

    def __getitem__(self, i):
        x = torch.from_numpy(abrir_imagem(self.caminhos[i])).permute(2, 0, 1)
        if self.treino:
            x = aumentar(x)
        x = (x.float() / 255 - MEDIA) / DESVIO
        rotulo = -1 if self.rotulos is None else self.rotulos[i]
        return x, rotulo


def criar_loader(dataset, lote, device, seed, embaralhar=False, workers=0):
    # o gerador controla a ordem dos lotes e os aumentos feitos nos workers
    gerador = torch.Generator().manual_seed(seed)
    return DataLoader(dataset, batch_size=lote, shuffle=embaralhar, num_workers=workers,
                      pin_memory=device.type == "cuda", generator=gerador)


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
