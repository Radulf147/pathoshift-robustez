# Testes simples das perturbacoes (etapa 0.2).
# Uso: python src/testar_perturbacoes.py. Para no primeiro teste que falhar.

import numpy as np

from config import CONDICOES, SEED
from dados import abrir_imagem, ler_manifesto
from perturbacoes import aplicar


def imagens_de_teste():
    # 5 imagens da validacao, duas imagens nos extremos (tudo 0 e tudo 255)
    # e uma imagem aleatoria que nao e quadrada
    caminhos = ler_manifesto("validation.csv")["image_path"][:5]
    imagens = [abrir_imagem(c) for c in caminhos]
    imagens.append(np.zeros((224, 224, 3), np.uint8))
    imagens.append(np.full((224, 224, 3), 255, np.uint8))
    imagens.append(np.random.default_rng(SEED).integers(0, 256, (100, 150, 3), dtype=np.uint8))
    return imagens


def main():
    imagens = imagens_de_teste()
    condicoes = [(tipo, p) for tipo, niveis in CONDICOES.items() for p in niveis.values()]

    # saida uint8 do mesmo tamanho e mesma seed dando a mesma imagem, nas 12 condicoes
    for tipo, parametros in condicoes:
        for img in imagens:
            a = aplicar(img, tipo, parametros, 123)
            b = aplicar(img, tipo, parametros, 123)
            assert a.dtype == np.uint8 and a.shape == img.shape, (tipo, parametros)
            assert np.array_equal(a, b), (tipo, parametros)
        # nas imagens reais, o defeito tem que mudar alguma coisa
        assert not np.array_equal(aplicar(imagens[0], tipo, parametros, 123), imagens[0])
    print("ok: saida uint8 do mesmo tamanho e mesma seed dando a mesma imagem nas 12 condicoes")

    # no ruido, seeds diferentes dao ruidos diferentes
    a = aplicar(imagens[0], "gaussian_noise", "stddev=10", 1)
    b = aplicar(imagens[0], "gaussian_noise", "stddev=10", 2)
    assert not np.array_equal(a, b)
    print("ok: seeds diferentes dao ruidos diferentes")

    # b=0 e c=1 devolvem a original, e stddev=0 tambem
    for img in imagens:
        assert np.array_equal(aplicar(img, "brightness_contrast", "brightness=0;contrast=1", 0), img)
        assert np.array_equal(aplicar(img, "gaussian_noise", "stddev=0", 123), img)
    print("ok: b=0 e c=1 devolvem a original")
    print("ok: stddev=0 devolve a original")

    # parametros com 2 casas, como no manifesto, dao o mesmo que sem elas
    a = aplicar(imagens[0], "brightness_contrast", "brightness=0.15;contrast=1.20", 0)
    b = aplicar(imagens[0], "brightness_contrast", "brightness=0.15;contrast=1.2", 0)
    assert np.array_equal(a, b)
    print("ok: leitura dos parametros")
    print("todos os testes passaram")


if __name__ == "__main__":
    main()
