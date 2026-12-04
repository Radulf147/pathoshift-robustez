# Preparacao de toda imagem, nas duas familias (notas/arquitetura.md, secao 3).
# Primeiro o defeito, depois o pre-processamento do modelo. Nada disso e salvo em disco.
# As tecnicas A e B e a ordem entre elas estao em notas/decisoes.md, D10.

import cv2
import numpy as np

from config import PERCENTIS_B, SIGMA_A
from perturbacoes import aplicar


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
