# Leitura dos manifestos, dos rotulos e das imagens.

import numpy as np
import pandas as pd
from PIL import Image

from config import CLASSES, PASTA_KIT, PASTA_MANIFESTOS


def ler_manifesto(nome):
    # le so o id e o caminho, a coluna label do manifesto fica de fora
    return pd.read_csv(PASTA_MANIFESTOS / nome, usecols=["image_id", "image_path"])


def ler_robustez():
    # robustness.csv so com o id, a imagem de origem e o defeito. A coluna label fica de fora,
    # como nos outros manifestos, e o rotulo vem do labels.csv pelo source_image_id.
    # As colunas do defeito ganham os nomes da validacao estressada (tipo, parametros e seed)
    tabela = pd.read_csv(PASTA_MANIFESTOS / "robustness.csv",
                         usecols=["image_id", "source_image_id", "perturbation", "parameters", "seed"])
    return tabela.rename(columns={"perturbation": "tipo", "parameters": "parametros"})


def ler_rotulos(ids):
    # numero da classe (0 a 8) de cada id, sempre pelo labels.csv
    tabela = pd.read_csv(PASTA_MANIFESTOS / "labels.csv", usecols=["image_id", "label"])
    rotulo_de = dict(zip(tabela["image_id"], tabela["label"]))
    return [CLASSES.index(rotulo_de[i]) for i in ids]


def abrir_imagem(caminho):
    # o caminho do manifesto so serve para abrir o arquivo. Devolve RGB uint8
    with Image.open(PASTA_KIT / caminho) as img:
        return np.array(img.convert("RGB"))
