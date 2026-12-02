# Figura da etapa 0.2: tres imagens da validacao, cada uma original e com os quatro defeitos
# nos parametros da robustez oficial. A figura nao calcula nenhuma metrica.
# Uso: python src/figura_perturbacoes.py

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import PASTA_MANIFESTOS, PASTA_RESULTADOS, SEED
from dados import abrir_imagem, ler_manifesto
from perturbacoes import aplicar

# tres tecidos bem diferentes: gordura (clara), estroma (fibras rosadas) e tumor (nucleos escuros)
CLASSES_FIGURA = ["ADI", "STR", "TUM"]

# parametros da robustez oficial, que sao publicos no manifesto e iguais em todas as linhas
# de cada tipo (resultados/checagem_dados.txt). So entram nesta figura, nunca numa escolha
DEFEITOS = [
    ("brightness_contrast", "brightness=0.15;contrast=1.20", "Brilho e contraste\nb = 0,15; c = 1,20"),
    ("jpeg", "quality=35", "JPEG\nqualidade 35"),
    ("gaussian_blur", "sigma=1.2", "Desfoque gaussiano\nσ = 1,2"),
    ("gaussian_noise", "stddev=12", "Ruído gaussiano\ndesvio 12"),
]


def escolher_imagens():
    # uma imagem por classe, sorteada com a seed fixa para nao escolher a dedo
    # a classe vem do labels.csv
    validacao = ler_manifesto("validation.csv")
    rotulos = pd.read_csv(PASTA_MANIFESTOS / "labels.csv", usecols=["image_id", "label"])
    validacao = validacao.merge(rotulos, on="image_id")
    gerador = np.random.default_rng(SEED)
    escolhidas = []
    for classe in CLASSES_FIGURA:
        caminhos = validacao.loc[validacao["label"] == classe, "image_path"].tolist()
        escolhidas.append((classe, caminhos[gerador.integers(len(caminhos))]))
    return escolhidas


def main():
    imagens = escolher_imagens()
    colunas = 1 + len(DEFEITOS)
    fig, eixos = plt.subplots(len(imagens), colunas, figsize=(2.6 * colunas, 2.75 * len(imagens)))
    for linha, (classe, caminho) in enumerate(imagens):
        original = abrir_imagem(caminho)
        paineis = [(original, "Original")]
        for tipo, parametros, titulo in DEFEITOS:
            paineis.append((aplicar(original, tipo, parametros, SEED), titulo))
        for coluna, (img, titulo) in enumerate(paineis):
            eixo = eixos[linha, coluna]
            eixo.imshow(img, interpolation="nearest")
            eixo.set_xticks([])
            eixo.set_yticks([])
            if linha == 0:
                eixo.set_title(titulo, fontsize=10)
        eixos[linha, 0].set_ylabel(classe, fontsize=11)
    fig.tight_layout()
    pasta = PASTA_RESULTADOS / "figuras"
    pasta.mkdir(exist_ok=True)
    fig.savefig(pasta / "exemplos_perturbacoes.png", dpi=110)
    print("figura salva em resultados/figuras/exemplos_perturbacoes.png")
    for classe, caminho in imagens:
        print(classe, caminho.split("/")[-1])


if __name__ == "__main__":
    main()
