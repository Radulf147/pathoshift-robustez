# As quatro perturbacoes do trabalho (notas/arquitetura.md, secao 5).
# Todas recebem e devolvem uma imagem RGB uint8 do mesmo tamanho.
# Os parametros vem no formato do manifesto, por exemplo "brightness=0.15;contrast=1.20".

import io

import cv2
import numpy as np
from PIL import Image


def ler_parametros(texto):
    # "brightness=0.15;contrast=1.20" vira {"brightness": 0.15, "contrast": 1.2}
    parametros = {}
    for parte in texto.split(";"):
        nome, valor = parte.split("=")
        parametros[nome.strip()] = float(valor)
    return parametros


def brilho_contraste(imagem, brilho, contraste):
    # operacao pontual linear s = f(r) (Fundamentos, p. 40 a 42), na escala de 0 a 1
    # escolha nossa: o contraste estica em torno de 0,5, o meio da escala, e nao da media da imagem
    x = imagem / 255.0
    y = np.clip((x - 0.5) * contraste + 0.5 + brilho, 0, 1)
    return np.rint(y * 255).astype(np.uint8)


def jpeg(imagem, qualidade):
    # compressao nao esta nos slides
    # escolha nossa: o encoder JPEG do Pillow, com o subsampling padrao, codificando e
    # decodificando na memoria, sem gravar nada em disco
    buffer = io.BytesIO()
    Image.fromarray(imagem).save(buffer, format="JPEG", quality=qualidade)
    buffer.seek(0)
    with Image.open(buffer) as img:
        return np.array(img.convert("RGB"))


def desfoque(imagem, sigma):
    # filtro gaussiano (Filtros no Espaco, p. 29 a 33), aplicado em cada um dos tres canais
    # escolha nossa: o OpenCV, que calcula o tamanho da mascara a partir de sigma e usa a
    # borda padrao dele (reflexao sem repetir o pixel da borda)
    return cv2.GaussianBlur(imagem, (0, 0), sigma)


def ruido(imagem, desvio, seed):
    # degradacao so por ruido, g = f + n, com n gaussiano de media 0 (Restauracao, p. 5 e 6)
    # escolha nossa: os slides tratam tons de cinza, aqui o ruido e sorteado independente
    # para cada pixel e cada canal, com np.random.default_rng(seed)
    gerador = np.random.default_rng(seed)
    y = imagem.astype(np.float64) + gerador.normal(0, desvio, imagem.shape)
    return np.rint(np.clip(y, 0, 255)).astype(np.uint8)


def aplicar(imagem, tipo, parametros, seed):
    # funcao de entrada. A seed so e usada pelo ruido
    if imagem.dtype != np.uint8 or imagem.ndim != 3 or imagem.shape[2] != 3:
        raise ValueError("a imagem tem que ser RGB uint8")
    p = ler_parametros(parametros)
    if tipo == "brightness_contrast":
        return brilho_contraste(imagem, p["brightness"], p["contrast"])
    if tipo == "jpeg":
        return jpeg(imagem, int(p["quality"]))
    if tipo == "gaussian_blur":
        return desfoque(imagem, p["sigma"])
    if tipo == "gaussian_noise":
        return ruido(imagem, p["stddev"], seed)
    raise ValueError(f"perturbacao desconhecida: {tipo}")
