# Checagem do pacote PathoShift-CRC antes de qualquer treino.
# Uso: python src/checar_dados.py [pasta_raiz_das_imagens]
# Os caminhos dos manifestos sao relativos a raiz do pacote de imagens.

import csv
import os
import random
import sys
from collections import Counter

random.seed(42)

PASTA_MANIFESTOS = os.path.join("data", "PathoShift-CRC-kit", "manifests")
RAIZ_IMAGENS = sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "PathoShift-CRC-kit")
SAIDA = os.path.join("resultados", "checagem_dados.txt")
CLASSES = ["ADI", "BACK", "DEB", "LYM", "MUC", "MUS", "NORM", "STR", "TUM"]

linhas_saida = []


def mostrar(texto=""):
    print(texto)
    linhas_saida.append(texto)


def ler_csv(nome):
    with open(os.path.join(PASTA_MANIFESTOS, nome), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


treino = ler_csv("train.csv")
validacao = ler_csv("validation.csv")
robustez = ler_csv("robustness.csv")
rotulos = ler_csv("labels.csv")

# 1. numero de linhas
mostrar("== Numero de linhas")
mostrar(f"train.csv: {len(treino)} (esperado 9000)")
mostrar(f"validation.csv: {len(validacao)} (esperado 2250)")
mostrar(f"robustness.csv: {len(robustez)} (esperado 2250)")
mostrar(f"labels.csv: {len(rotulos)} (esperado 11250)")

ids_treino = [l["image_id"] for l in treino]
ids_val = [l["image_id"] for l in validacao]
mostrar(f"image_id repetido dentro do treino: {len(ids_treino) - len(set(ids_treino))}")
mostrar(f"image_id repetido dentro da validacao: {len(ids_val) - len(set(ids_val))}")
mostrar()

# 2. caminhos de imagem
mostrar(f"== Caminhos de imagem (raiz: {RAIZ_IMAGENS})")
for nome, manifesto in [("train.csv", treino), ("validation.csv", validacao)]:
    faltando = [l["image_path"] for l in manifesto
                if not os.path.isfile(os.path.join(RAIZ_IMAGENS, l["image_path"]))]
    mostrar(f"{nome}: {len(manifesto) - len(faltando)} existem, {len(faltando)} faltando")
    for caminho in faltando[:3]:
        mostrar(f"  exemplo faltando: {caminho}")
mostrar()

# 3. contagem por classe usando so o labels.csv
mostrar("== Contagem por classe (fonte: labels.csv)")
rotulo_de = {l["image_id"]: l["label"] for l in rotulos}
split_de = {l["image_id"]: l["split"] for l in rotulos}
sem_rotulo = [i for i in ids_treino + ids_val if i not in rotulo_de]
mostrar(f"image_id dos manifestos sem rotulo no labels.csv: {len(sem_rotulo)}")
cont_treino = Counter(rotulo_de[i] for i in ids_treino if i in rotulo_de)
cont_val = Counter(rotulo_de[i] for i in ids_val if i in rotulo_de)
mostrar(f"{'classe':<8}{'treino':>8}{'validacao':>11}")
for c in CLASSES:
    mostrar(f"{c:<8}{cont_treino[c]:>8}{cont_val[c]:>11}")
outras = set(cont_treino) | set(cont_val)
outras = outras - set(CLASSES)
mostrar(f"rotulos fora das 9 classes: {sorted(outras) if outras else 'nenhum'}")

# confere se o split do labels.csv bate com o manifesto onde o id aparece
split_errado = sum(1 for i in ids_treino if split_de.get(i) != "train")
split_errado += sum(1 for i in ids_val if split_de.get(i) != "validation")
mostrar(f"ids com split diferente do manifesto: {split_errado}")

# os manifestos tambem trazem uma coluna label; confere se bate com o labels.csv
diverge = sum(1 for l in treino + validacao if rotulo_de.get(l["image_id"]) != l["label"])
mostrar(f"linhas em que a coluna label do manifesto difere do labels.csv: {diverge}")
mostrar()

# 4. vazamento entre treino e validacao
mostrar("== Sobreposicao treino x validacao")
comum_ids = set(ids_treino) & set(ids_val)
comum_caminhos = set(l["image_path"] for l in treino) & set(l["image_path"] for l in validacao)
mostrar(f"image_id em comum: {len(comum_ids)}")
mostrar(f"image_path em comum: {len(comum_caminhos)}")
mostrar()

# 5. robustez
mostrar("== robustness.csv")
caminho_val = {l["image_id"]: l["image_path"] for l in validacao}
fonte_fora = [l for l in robustez if l["source_image_id"] not in caminho_val]
caminho_diferente = [l for l in robustez if l["source_image_id"] in caminho_val
                     and l["source_image_path"] != caminho_val[l["source_image_id"]]]
fontes = [l["source_image_id"] for l in robustez]
mostrar(f"source_image_id que nao esta em validation.csv: {len(fonte_fora)}")
mostrar(f"source_image_path diferente do image_path da validacao: {len(caminho_diferente)}")
mostrar(f"imagens de validacao sem linha de robustez: {len(set(caminho_val) - set(fontes))}")
mostrar(f"source_image_id repetido: {len(fontes) - len(set(fontes))}")
ids_rob = [l["image_id"] for l in robustez]
mostrar(f"image_id repetido em robustness.csv: {len(ids_rob) - len(set(ids_rob))}")
mostrar("linhas por perturbacao:")
for tipo, n in sorted(Counter(l["perturbation"] for l in robustez).items()):
    mostrar(f"  {tipo}: {n}")
mostrar("parametros usados por perturbacao:")
for tipo, params in sorted(Counter((l["perturbation"], l["parameters"]) for l in robustez).items()):
    mostrar(f"  {tipo[0]} | {tipo[1]}: {params}")
mostrar()

# 6. amostra de 20 imagens
mostrar("== Amostra de 20 imagens (seed 42)")
amostra = random.sample(treino + validacao, 20)
try:
    from PIL import Image
    import numpy as np
    tem_pil = True
except ImportError:
    tem_pil = False
    mostrar("Pillow e numpy nao estao instalados, nao da para abrir as imagens")

if tem_pil:
    for l in amostra:
        caminho = os.path.join(RAIZ_IMAGENS, l["image_path"])
        if not os.path.isfile(caminho):
            mostrar(f"{l['image_id']}: arquivo nao encontrado")
            continue
        img = Image.open(caminho)
        arr = np.array(img)
        mostrar(f"{l['image_id']}: tamanho={img.size} modo={img.mode} "
                f"shape={arr.shape} dtype={arr.dtype} min={arr.min()} max={arr.max()}")

os.makedirs("resultados", exist_ok=True)
with open(SAIDA, "w", encoding="utf-8") as f:
    f.write("\n".join(linhas_saida) + "\n")
print(f"\nsaida salva em {SAIDA}")
