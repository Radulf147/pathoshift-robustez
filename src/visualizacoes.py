# Funcoes das visualizacoes da apresentacao (notas/decisoes.md, D17), usadas pelo notebook 03.
# So leem pesos ja treinados: nada aqui treina modelo ou muda resultado.
# As imagens passam pelo mesmo PatchDataset da predicao, entao a rede ve exatamente o que viu
# no prever.py: o defeito, o pre-processamento do modelo e a normalizacao do ImageNet.

import copy

import numpy as np
import torch
import torch.nn.functional as F

from cnn import PatchDataset, carregar_modelo, criar_loader
from config import ARQUITETURA, LOTE, MODELOS_B, PASTA_MODELOS, SEED


def carregar_rede(modelo, seed, device, arquivo=None):
    # pesos do estudo em modelos/<modelo>_seed<n>.pt, ou outro arquivo (treino de demonstracao)
    if arquivo is None:
        arquivo = PASTA_MODELOS / f"{modelo}_seed{seed}.pt"
    rede = carregar_modelo(ARQUITETURA, arquivo, device)
    rede.eval()
    return rede


def embeddings(rede, caminhos, device, defeitos=None, preproc=None):
    # penultima camada (1.280 valores, depois do pooling) e probabilidades das 9 classes.
    # Sem workers, para rodar dentro do notebook no Windows
    dataset = PatchDataset(caminhos, defeitos=defeitos, preproc=preproc)
    lotes = criar_loader(dataset, LOTE, device, SEED)
    partes, probs = [], []
    with torch.inference_mode():
        for x, _ in lotes:
            mapa = rede.features(x.to(device))
            vetor = torch.flatten(rede.avgpool(mapa), 1)
            partes.append(vetor.cpu())
            probs.append(torch.softmax(rede.classifier(vetor), dim=1).cpu())
    return torch.cat(partes).numpy(), torch.cat(probs).numpy()


def tensor_da_imagem(caminho, device, defeito=None, preproc=None):
    # uma imagem como a rede ve, com o lote de tamanho 1
    x, _ = PatchDataset([caminho], defeitos=[defeito], preproc=preproc)[0]
    return x.unsqueeze(0).to(device)


def gradcam(rede, x, classe):
    # Grad-CAM na ultima camada convolucional da EfficientNet-B0 (features[-1], 1.280 canais
    # de 7 por 7). O peso de cada canal e a media do gradiente da classe nesse canal, e o mapa
    # e a soma dos canais com esses pesos, so a parte positiva, ampliada para 224 por 224
    guardado = {}

    def guardar_gradiente(gradiente):
        guardado["gradiente"] = gradiente

    def gancho(modulo, entrada, saida):
        guardado["ativacao"] = saida
        saida.register_hook(guardar_gradiente)

    alca = rede.features[-1].register_forward_hook(gancho)
    rede.zero_grad()
    saida = rede(x)
    saida[0, classe].backward()
    alca.remove()

    ativacao = guardado["ativacao"][0].detach()
    pesos = guardado["gradiente"][0].mean(dim=(1, 2))
    mapa = torch.relu((pesos[:, None, None] * ativacao).sum(dim=0))
    mapa = F.interpolate(mapa[None, None], size=x.shape[-2:], mode="bilinear", align_corners=False)[0, 0]
    if mapa.max() > 0:
        mapa = mapa / mapa.max()
    probs = torch.softmax(saida.detach(), dim=1)[0]
    return mapa.cpu().numpy(), probs.cpu().numpy()


def embaralhar_pesos(rede, caminhos_calibracao, device, preproc=None, seed=SEED, recalibrar=True):
    # teste de sanidade do Grad-CAM: uma copia da rede com os valores de cada tensor de pesos
    # trocados de lugar ao acaso. Cada camada guarda os mesmos valores, mas a rede perde o
    # que aprendeu.
    copia = copy.deepcopy(rede)
    gerador = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for parametro in copia.parameters():
            ordem = torch.randperm(parametro.numel(), generator=gerador).to(parametro.device)
            parametro.copy_(parametro.flatten()[ordem].view_as(parametro))
    if not recalibrar:
        # so para mostrar no notebook o que acontece sem o recalculo
        return copia

    # As medias e variancias guardadas no BatchNorm so valem para os pesos aprendidos. Com os
    # pesos embaralhados, as ativacoes crescem camada a camada ate perto de 1e13 e o mapa some.
    # Por isso elas sao recalculadas com algumas imagens do treino, com o pre-processamento do
    # modelo, sem rotulo e sem gradiente. So o BatchNorm fica em modo de treino, o resto
    # (dropout) continua desligado
    camadas_bn = [m for m in copia.modules() if isinstance(m, torch.nn.BatchNorm2d)]
    for camada in camadas_bn:
        camada.reset_running_stats()
        camada.momentum = None  # media simples de todos os lotes
        camada.train()
    lotes = criar_loader(PatchDataset(caminhos_calibracao, preproc=preproc), LOTE, device, seed)
    with torch.no_grad():
        for x, _ in lotes:
            copia(x.to(device))
    copia.eval()
    return copia


def ativacoes(rede, x, estagios):
    # saida de alguns blocos de rede.features (um mapa por canal) e probabilidades finais
    guardado = {}
    alcas = []
    for i in estagios:
        def gancho(modulo, entrada, saida, i=i):
            guardado[i] = saida[0].detach().cpu().numpy()
        alcas.append(rede.features[i].register_forward_hook(gancho))
    with torch.inference_mode():
        probs = torch.softmax(rede(x), dim=1)[0].cpu().numpy()
    for alca in alcas:
        alca.remove()
    return guardado, probs


def preproc_de(modelo):
    return MODELOS_B[modelo]["preproc"]


def normalizar(mapa):
    # leva um mapa para 0 a 1, para mostrar como imagem
    baixo, alto = float(np.min(mapa)), float(np.max(mapa))
    if alto <= baixo:
        return np.zeros_like(mapa)
    return (mapa - baixo) / (alto - baixo)
