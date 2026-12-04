# Testes simples do pre-processamento do M2 (notas/decisoes.md, D10) e do sorteio da
# aumentacao (D12 e D14).
# Uso: python src/testar_preprocessamento.py. Para no primeiro teste que falhar.

from collections import Counter

import numpy as np

from config import CONDICOES, FAIXAS_AUMENTACAO, SEED
from dados import abrir_imagem, ler_manifesto
from perturbacoes import aplicar, ler_parametros
from preprocessamento import preparar_imagem, sortear_defeito, tecnica_a, tecnica_b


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

    testar_sorteio(imagens)
    print("todos os testes passaram")


def testar_sorteio(imagens):
    # a mesma seed da sempre os mesmos defeitos
    a = [sortear_defeito(np.random.default_rng(SEED)) for _ in range(3)]
    gerador_1, gerador_2 = np.random.default_rng(SEED), np.random.default_rng(SEED)
    assert [sortear_defeito(gerador_1) for _ in range(1000)] == \
        [sortear_defeito(gerador_2) for _ in range(1000)]
    assert a[0] == a[1] == a[2]
    print("ok: o sorteio se repete com a mesma seed")

    # em 100.000 sorteios: metade com defeito, os quatro tipos com a mesma chance e as
    # intensidades dentro das faixas
    gerador = np.random.default_rng(SEED)
    sorteios = [sortear_defeito(gerador) for _ in range(100_000)]
    com_defeito = [d for d in sorteios if d is not None]
    fracao = len(com_defeito) / len(sorteios)
    tipos = Counter(d[0] for d in com_defeito)
    print(f"   com defeito: {fracao:.3f}; por tipo: "
          + ", ".join(f"{t} {tipos[t] / len(com_defeito):.3f}" for t in CONDICOES))
    assert abs(fracao - 0.5) < 0.01
    assert set(tipos) == set(CONDICOES)
    assert all(abs(n / len(com_defeito) - 0.25) < 0.01 for n in tipos.values())
    valores = {nome: [] for nome in FAIXAS_AUMENTACAO}
    for _, parametros, _ in com_defeito:
        for nome, valor in ler_parametros(parametros).items():
            valores[nome].append(valor)
    for nome, (baixo, alto) in FAIXAS_AUMENTACAO.items():
        assert baixo <= min(valores[nome]) and max(valores[nome]) <= alto, nome
    # a qualidade do JPEG e inteira e chega nas duas pontas
    assert all(q == int(q) for q in valores["quality"])
    assert min(valores["quality"]) == 15 and max(valores["quality"]) == 90
    print("ok: metade com defeito, quatro tipos com a mesma chance e intensidades nas faixas")

    # com chance 1 (copias do M5, D14), todas recebem defeito, com os tipos na mesma chance
    gerador = np.random.default_rng(SEED)
    copias = [sortear_defeito(gerador, 1) for _ in range(10_000)]
    assert all(d is not None for d in copias)
    tipos = Counter(d[0] for d in copias)
    print("   copias por tipo: " + ", ".join(f"{t} {tipos[t] / len(copias):.3f}" for t in CONDICOES))
    assert set(tipos) == set(CONDICOES)
    assert all(abs(n / len(copias) - 0.25) < 0.02 for n in tipos.values())
    print("ok: com chance 1, todas as copias recebem defeito")

    # o defeito sorteado passa pelo preparar_imagem com e sem pre-processamento
    gerador = np.random.default_rng(SEED)
    vistos = set()
    while len(vistos) < 4:
        defeito = sortear_defeito(gerador)
        if defeito is None:
            continue
        vistos.add(defeito[0])
        for preproc in [None, "a", "ab"]:
            x = preparar_imagem(imagens[0], defeito, preproc)
            assert x.dtype == np.uint8 and x.shape == imagens[0].shape
            assert np.array_equal(x, preparar_imagem(imagens[0], defeito, preproc))
    print("ok: os quatro tipos sorteados passam pelo preparar_imagem")


if __name__ == "__main__":
    main()
