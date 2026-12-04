# Testes simples do pre-processamento do M2 (notas/decisoes.md, D10).
# Uso: python src/testar_preprocessamento.py. Para no primeiro teste que falhar.

import numpy as np

from config import SEED
from dados import abrir_imagem, ler_manifesto
from perturbacoes import aplicar
from preprocessamento import preparar_imagem, tecnica_a, tecnica_b


def imagens_de_teste():
    # 5 imagens da validacao, duas de uma cor so (tudo 0 e tudo 255)
    # e uma imagem aleatoria que nao e quadrada
    caminhos = ler_manifesto("validation.csv")["image_path"][:5]
    imagens = [abrir_imagem(c) for c in caminhos]
    imagens.append(np.zeros((224, 224, 3), np.uint8))
    imagens.append(np.full((224, 224, 3), 255, np.uint8))
    imagens.append(np.random.default_rng(SEED).integers(0, 256, (100, 150, 3), dtype=np.uint8))
    return imagens


def main():
    imagens = imagens_de_teste()
    defeitos = [None, ("gaussian_noise", "stddev=18", 7), ("brightness_contrast",
                                                             "brightness=0.20;contrast=1.30", 0)]

    # saida uint8 do mesmo tamanho e a mesma imagem dando sempre o mesmo resultado
    for preproc in [None, "a", "b", "ab"]:
        for defeito in defeitos:
            for img in imagens:
                copia = img.copy()
                x = preparar_imagem(img, defeito, preproc)
                y = preparar_imagem(img, defeito, preproc)
                assert x.dtype == np.uint8 and x.shape == img.shape, (preproc, defeito)
                assert np.array_equal(x, y), (preproc, defeito)
                # a imagem de entrada nao pode ser alterada
                assert np.array_equal(img, copia), (preproc, defeito)
    print("ok: saida uint8 do mesmo tamanho e mesmo resultado nas duas aplicacoes")

    # a ordem: defeito, depois filtro, depois alongamento
    img = imagens[0]
    defeito = ("gaussian_noise", "stddev=10", 3)
    esperado = tecnica_b(tecnica_a(aplicar(img, *defeito)))
    assert np.array_equal(preparar_imagem(img, defeito, "ab"), esperado)
    print("ok: ordem defeito, filtro e alongamento")

    # sem pre-processamento, a imagem volta igual
    assert np.array_equal(preparar_imagem(img), img)
    # imagem de uma cor so: o alongamento nao muda nada
    for k in (5, 6):
        assert np.array_equal(tecnica_b(imagens[k]), imagens[k])
    # depois do alongamento, a imagem real ocupa a escala quase toda
    alongada = tecnica_b(img)
    assert np.percentile(alongada, 1) <= 3 and np.percentile(alongada, 99) >= 252
    print("ok: casos de borda do alongamento")
    print("todos os testes passaram")


if __name__ == "__main__":
    main()
