# Bootstrap pareado (notas/planejamento.md, secao 5).
# Sorteia com reposicao 2.250 imagens da validacao, 1.000 vezes, e mede os dois modelos nas
# mesmas imagens sorteadas. Na validacao estressada, as mesmas imagens valem para as 12
# condicoes, e a diferenca e entre as medias das 12.
# Na familia B o intervalo usa a seed 42. As seeds 43 e 44 entram so para ver a direcao.
# Uso: python src/bootstrap.py <grupo>
#   M2: variantes do M2 contra o M1, M2ab contra M2a e B-M1 contra A-M1 (bootstrap_M2.md)
#   M3: M3 e M4 contra o M1, contra a variante do M2 do D13 e entre si (bootstrap_M3_M4.md)
#   M5: M5 contra o M4 e contra o M1, B-M3 contra A-M1 e B-M5 contra B-M3 (bootstrap_M5.md)

import json
import sys

import numpy as np
import pandas as pd

from avaliar import SEEDS_B, linha_tabela
from config import CLASSES, CONDICOES, MODELOS_A, MODELOS_B, PASTA_RESULTADOS, SEED, VARIANTE_M4
from dados import ler_manifesto, ler_rotulos

REAMOSTRAGENS = 1000

# cada grupo tem secoes (titulo, lista de (primeiro modelo, segundo modelo, validacao)).
# A diferenca e o primeiro menos o segundo
VA, VB = VARIANTE_M4["A"], VARIANTE_M4["B"]
COMPARACOES_M2 = [
    ("1. Variantes do M2 contra o M1 da família", [
        ("A-M2a", "A-M1", "limpa"), ("A-M2a", "A-M1", "estressada"),
        ("A-M2b", "A-M1", "limpa"), ("A-M2b", "A-M1", "estressada"),
        ("A-M2ab", "A-M1", "limpa"), ("A-M2ab", "A-M1", "estressada"),
        ("B-M2a", "B-M1", "limpa"), ("B-M2a", "B-M1", "estressada"),
        ("B-M2b", "B-M1", "limpa"), ("B-M2b", "B-M1", "estressada"),
        ("B-M2ab", "B-M1", "limpa"), ("B-M2ab", "B-M1", "estressada")]),
    ("2. M2ab contra M2a", [
        ("A-M2ab", "A-M2a", "estressada"), ("B-M2ab", "B-M2a", "estressada")]),
    ("3. Família B contra família A", [
        ("B-M1", "A-M1", "limpa"), ("B-M1", "A-M1", "estressada")]),
]
COMPARACOES_M3 = [
    ("1. M3 contra o M1", [
        ("A-M3", "A-M1", "limpa"), ("A-M3", "A-M1", "estressada"),
        ("B-M3", "B-M1", "limpa"), ("B-M3", "B-M1", "estressada")]),
    ("2. M3 contra a variante do M2 do D13", [
        ("A-M3", VA, "limpa"), ("A-M3", VA, "estressada"),
        ("B-M3", VB, "limpa"), ("B-M3", VB, "estressada")]),
    ("3. M4 contra o M3", [
        ("A-M4", "A-M3", "limpa"), ("A-M4", "A-M3", "estressada"),
        ("B-M4", "B-M3", "limpa"), ("B-M4", "B-M3", "estressada")]),
    ("4. M4 contra a variante do M2 do D13", [
        ("A-M4", VA, "limpa"), ("A-M4", VA, "estressada"),
        ("B-M4", VB, "limpa"), ("B-M4", VB, "estressada")]),
]
COMPARACOES_M5 = [
    ("1. M5 contra o M4", [
        ("A-M5", "A-M4", "limpa"), ("A-M5", "A-M4", "estressada"),
        ("B-M5", "B-M4", "limpa"), ("B-M5", "B-M4", "estressada")]),
    ("2. M5 contra o M1", [
        ("A-M5", "A-M1", "limpa"), ("A-M5", "A-M1", "estressada"),
        ("B-M5", "B-M1", "limpa"), ("B-M5", "B-M1", "estressada")]),
    ("3. B-M3 contra A-M1", [
        ("B-M3", "A-M1", "limpa"), ("B-M3", "A-M1", "estressada")]),
    # o passo 3 da regra do D11 compara os dois maiores F1 estressados entre os elegiveis
    ("4. B-M5 contra B-M3, os dois maiores F1 estressados (passo 3 da regra do D11)", [
        ("B-M5", "B-M3", "limpa"), ("B-M5", "B-M3", "estressada")]),
]
GRUPOS = {
    "M2": ("Bootstrap pareado das variantes do M2", COMPARACOES_M2, "bootstrap_M2.md"),
    "M3": ("Bootstrap pareado do M3 e do M4", COMPARACOES_M3, "bootstrap_M3_M4.md"),
    "M5": ("Bootstrap pareado do M5", COMPARACOES_M5, "bootstrap_M5.md"),
}


def sortear(n_imagens):
    # quantas vezes cada imagem saiu em cada reamostragem: uma linha por reamostragem
    rng = np.random.default_rng(SEED)
    pesos = np.zeros((REAMOSTRAGENS, n_imagens))
    for r in range(REAMOSTRAGENS):
        sorteadas = rng.integers(0, n_imagens, size=n_imagens)
        pesos[r] = np.bincount(sorteadas, minlength=n_imagens)
    return pesos


def f1_macro(rotulos, previstos, pesos):
    # F1-macro de cada linha de pesos. Cada imagem entra na matriz de confusao tantas
    # vezes quantas foi sorteada
    k = len(CLASSES)
    pares = np.zeros((len(rotulos), k * k))
    pares[np.arange(len(rotulos)), rotulos * k + previstos] = 1
    matrizes = (pesos @ pares).reshape(-1, k, k)
    acertos = np.diagonal(matrizes, axis1=1, axis2=2)
    # F1 = 2 TP / (2 TP + FP + FN), e 2 TP + FP + FN e o total real mais o total previsto
    soma = matrizes.sum(axis=2) + matrizes.sum(axis=1)
    f1 = np.divide(2 * acertos, soma, out=np.zeros_like(soma), where=soma > 0)
    return f1.mean(axis=1)


def ler_previstos(modelo, seed, ids):
    # previstos na validacao limpa e em cada uma das 12 condicoes, todos na ordem de ids
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    limpa = pd.read_csv(pasta / "predictions_validation.csv").set_index("image_id")
    previstos = {"limpa": limpa.loc[ids, "predicted_label"]}
    estressada = pd.read_csv(pasta / "predictions_val_estressada.csv")
    for tipo, niveis in CONDICOES.items():
        for nivel in niveis:
            parte = estressada[(estressada["tipo"] == tipo) & (estressada["nivel"] == nivel)]
            previstos[(tipo, nivel)] = parte.set_index("source_image_id").loc[ids, "predicted_label"]
    return {c: np.array([CLASSES.index(p) for p in v]) for c, v in previstos.items()}


def medir(modelo, seed, ids, rotulos, pesos):
    # F1-macro limpo e media das 12 condicoes, sem reamostrar e em cada reamostragem
    previstos = ler_previstos(modelo, seed, ids)
    todas = np.ones((1, len(ids)))
    condicoes = [c for c in previstos if c != "limpa"]
    medidas = {
        "limpa": (f1_macro(rotulos, previstos["limpa"], todas)[0],
                  f1_macro(rotulos, previstos["limpa"], pesos)),
        "estressada": (np.mean([f1_macro(rotulos, previstos[c], todas)[0] for c in condicoes]),
                       np.mean([f1_macro(rotulos, previstos[c], pesos) for c in condicoes], axis=0)),
    }
    # sem reamostrar, tem que dar o mesmo F1 ja gravado pelo prever.py
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    with open(pasta / "metricas_validation.json", encoding="utf-8") as f:
        gravado_limpo = json.load(f)["f1_macro"]
    gravado_estressado = pd.read_csv(pasta / "metricas_val_estressada.csv")["f1_macro"].mean()
    if (abs(medidas["limpa"][0] - gravado_limpo) > 1e-9
            or abs(medidas["estressada"][0] - gravado_estressado) > 1e-9):
        sys.exit(f"o F1 de {modelo} seed {seed} nao bate com o gravado")
    return medidas


def seed_do_modelo(modelo, seed):
    # a familia A so tem a seed 42
    return SEED if modelo in MODELOS_A else seed


def pontos(valor):
    # com 2 casas, um valor pequeno que nao e zero apareceria como 0,00; ai usamos 3 casas
    casas = 3 if 0 < abs(valor * 100) < 0.005 else 2
    return f"{valor * 100:+.{casas}f}".replace(".", ",")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in GRUPOS:
        sys.exit(f"uso: python src/bootstrap.py <grupo>, com o grupo entre {list(GRUPOS)}")
    titulo_grupo, comparacoes, nome_arquivo = GRUPOS[sys.argv[1]]
    validacao = ler_manifesto("validation.csv")
    ids = list(validacao["image_id"])
    rotulos = np.array(ler_rotulos(ids))
    pesos = sortear(len(ids))
    # comparacoes da familia B contra a A, para explicar as seeds no texto
    mistas = [(primeiro, segundo) for _, lista in comparacoes for primeiro, segundo, _ in lista
              if primeiro in MODELOS_B and segundo in MODELOS_A]

    # mede uma vez cada modelo e seed que aparece nas comparacoes
    medidas = {}
    for _, lista in comparacoes:
        for primeiro, segundo, _ in lista:
            for modelo in (primeiro, segundo):
                for seed in SEEDS_B:
                    chave = (modelo, seed_do_modelo(modelo, seed))
                    if chave not in medidas:
                        medidas[chave] = medir(*chave, ids, rotulos, pesos)

    linhas = [
        f"# {titulo_grupo}",
        "",
        "Arquivo gerado por src/bootstrap.py, com o bootstrap pareado de notas/planejamento.md, "
        "seção 5. São 1.000 reamostragens com np.random.default_rng(42), cada uma com 2.250 imagens "
        "da validação sorteadas com reposição. Os dois modelos são medidos nas mesmas imagens "
        "sorteadas. Na validação estressada, as mesmas imagens valem para as 12 condições, e a "
        "diferença é entre as médias das 12. A diferença é o primeiro modelo menos o segundo, em "
        "pontos de F1-macro (1 ponto vale 0,01). O intervalo de 95% vai do percentil 2,5 ao 97,5 "
        "das 1.000 diferenças.",
        "",
        "Na família B, a diferença e o intervalo usam a seed 42, e a coluna das seeds mostra a "
        "diferença sem reamostrar em cada seed. A diferença é consistente se o intervalo não contém "
        "zero e as três seeds apontam na mesma direção do intervalo. Na família A só há a seed 42, "
        "e basta o intervalo não conter zero."
        + "".join(f" No {b} contra o {a}, cada seed do {b} é comparada com o {a} da seed 42."
                  for b, a in dict.fromkeys(mistas)),
    ]
    for titulo, lista in comparacoes:
        linhas += ["", f"## {titulo}", "",
                   linha_tabela(["Comparação", "Validação", "Diferença (seed 42)",
                                 "Intervalo de 95%", "Diferença nas seeds 42, 43 e 44",
                                 "Mesma direção nas 3 seeds", "Consistente"]),
                   linha_tabela(["---"] * 7)]
        for primeiro, segundo, conjunto in lista:
            observada = (medidas[(primeiro, SEED)][conjunto][0]
                         - medidas[(segundo, SEED)][conjunto][0])
            diferencas = (medidas[(primeiro, SEED)][conjunto][1]
                          - medidas[(segundo, SEED)][conjunto][1])
            baixo, alto = np.percentile(diferencas, [2.5, 97.5])
            sinal = 1 if baixo > 0 else -1 if alto < 0 else 0
            if primeiro in MODELOS_A and segundo in MODELOS_A:
                texto_seeds, direcao = "não se aplica", "não se aplica"
                consistente = sinal != 0
            else:
                por_seed = [medidas[(primeiro, seed_do_modelo(primeiro, s))][conjunto][0]
                            - medidas[(segundo, seed_do_modelo(segundo, s))][conjunto][0]
                            for s in SEEDS_B]
                texto_seeds = "; ".join(pontos(d) for d in por_seed)
                mesma = all(d > 0 for d in por_seed) or all(d < 0 for d in por_seed)
                direcao = "sim" if mesma else "não"
                consistente = sinal != 0 and mesma and np.sign(por_seed[0]) == sinal
            linhas.append(linha_tabela([f"{primeiro} menos {segundo}", conjunto, pontos(observada),
                                        f"[{pontos(baixo)}; {pontos(alto)}]", texto_seeds,
                                        direcao, "sim" if consistente else "não"]))

    texto = "\n".join(linhas) + "\n"
    with open(PASTA_RESULTADOS / nome_arquivo, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
