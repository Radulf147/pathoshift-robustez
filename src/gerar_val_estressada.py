# Etapa 1.4: escreve a lista da validacao estressada em data/derivados/val_estressada.csv.
# As 2.250 imagens da validacao em 12 condicoes (4 defeitos x 3 intensidades, notas/decisoes.md, D2).
# A lista nao tem rotulo: quem avalia busca o rotulo no labels.csv pelo source_image_id.
# Uso: python src/gerar_val_estressada.py. Gera sempre a mesma lista.

import numpy as np
import pandas as pd

from config import CONDICOES, PASTA_DERIVADOS, SEED
from dados import ler_manifesto


def main():
    ids = ler_manifesto("validation.csv")["image_id"]
    partes = []
    for tipo, niveis in CONDICOES.items():
        for nivel, parametros in niveis.items():
            partes.append(pd.DataFrame({"source_image_id": ids, "tipo": tipo, "nivel": nivel,
                                        "parametros": parametros}))
    tabela = pd.concat(partes, ignore_index=True)

    # uma seed por linha, todas do mesmo gerador. So o ruido usa a seed
    gerador = np.random.default_rng(SEED)
    tabela["seed"] = gerador.integers(0, 2**31, size=len(tabela))

    PASTA_DERIVADOS.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(PASTA_DERIVADOS / "val_estressada.csv", index=False, encoding="utf-8")
    print(f"{len(tabela)} linhas salvas em data/derivados/val_estressada.csv")
    print(tabela.groupby(["tipo", "nivel"], sort=False).size().to_string())


if __name__ == "__main__":
    main()
