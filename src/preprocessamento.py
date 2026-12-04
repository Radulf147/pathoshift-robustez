# Preparacao de toda imagem, nas duas familias (notas/arquitetura.md, secao 3).
# Primeiro o defeito, depois o pre-processamento do modelo. Nada disso e salvo em disco.
# As tecnicas A e B e a ordem entre elas estao em notas/decisoes.md, D10.
# O sorteio da aumentacao (M3 e M4) esta em D12, e o das copias do M5 em D14.

import cv2
import numpy as np

from config import CHANCE_DEFEITO, CONDICOES, FAIXAS_AUMENTACAO, PERCENTIS_B, SIGMA_A
from perturbacoes import aplicar


def sortear_defeito(gerador, chance=CHANCE_DEFEITO):
    # aumentacao do M3, do M4 e do M5. gerador e um np.random.default_rng
    # chance e a probabilidade de a imagem receber defeito: 50% no M3 e no M4 (D12) e 1 nas
    # copias do M5 (D14)
    # devolve None (imagem sem defeito) ou (tipo, parametros, seed) no formato da validacao
    # estressada, para o preparar_imagem aplicar
    if gerador.random() >= chance:
        return None
    # os quatro tipos com a mesma chance, e a intensidade uniforme na faixa do tipo
    tipo = list(CONDICOES)[gerador.integers(4)]
    f = FAIXAS_AUMENTACAO
    if tipo == "brightness_contrast":
        parametros = (f"brightness={gerador.uniform(*f['brightness'])};"
                      f"contrast={gerador.uniform(*f['contrast'])}")
    elif tipo == "jpeg":
        parametros = f"quality={gerador.integers(f['quality'][0], f['quality'][1] + 1)}"
    elif tipo == "gaussian_blur":
        parametros = f"sigma={gerador.uniform(*f['sigma'])}"
    else:
        parametros = f"stddev={gerador.uniform(*f['stddev'])}"
    # so o ruido usa a seed, mas ela e sorteada sempre
    seed = int(gerador.integers(2**31 - 1))
    return tipo, parametros, seed


def tecnica_a(imagem):
    # filtro gaussiano contra o ruido (Restauracao, p. 5 e 6; Filtros no Espaco, p. 26 a 33)
    # o OpenCV calcula o tamanho da mascara a partir de sigma, como no defeito de desfoque
    return cv2.GaussianBlur(imagem, (0, 0), SIGMA_A)


def tecnica_b(imagem):
    # alongamento linear entre os percentis 1 e 99 da imagem (Fundamentos, p. 40 a 42)
    # os limites saem dos tres canais juntos e valem igual nos tres, para nao mudar a
    # proporcao entre as cores
    baixo, alto = np.percentile(imagem, PERCENTIS_B)
    if alto <= baixo:
        # imagem de uma cor so: nao ha o que alongar
        return imagem.copy()
    # a transformacao s = T(r) e calculada uma vez para os 256 niveis e aplicada como tabela,
    # o que da o mesmo resultado que fazer a conta pixel a pixel e e bem mais rapido
    niveis = np.arange(256, dtype=np.float64)
    tabela = np.rint(np.clip((niveis - baixo) * 255 / (alto - baixo), 0, 255)).astype(np.uint8)
    return tabela[imagem]


def preparar_imagem(imagem, defeito=None, preproc=None):
    # defeito e (tipo, parametros, seed) ou None. preproc e None, "a", "b" ou "ab"
    # Recebe e devolve RGB uint8
    if defeito is not None:
        imagem = aplicar(imagem, *defeito)
    if preproc not in (None, "a", "b", "ab"):
        raise ValueError(f"pre-processamento desconhecido: {preproc}")
    # no ab o filtro vem antes, para o alongamento nao ampliar o ruido
    if preproc in ("a", "ab"):
        imagem = tecnica_a(imagem)
    if preproc in ("b", "ab"):
        imagem = tecnica_b(imagem)
    return imagem
