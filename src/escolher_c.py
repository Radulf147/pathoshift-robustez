# Etapa 1.2: treina a regressao logistica do A-M1 com cada C candidato e junta o F1-macro
# na validacao limpa num resumo. Nao escolhe nada: a regra (maior F1-macro, notas/decisoes.md,
# D1) e aplicada a mao, e a escolha fica registrada em D9.
# Uso: python src/escolher_c.py. Precisa das features no cache (python src/features.py).

import pandas as pd

from avaliar import metricas
from config import CLASSES, MAX_ITER, PASTA_RESULTADOS, VALORES_C
from dados import ler_manifesto, ler_rotulos
from features import carregar_features, probabilidades, treinar_classificador

PASTA = PASTA_RESULTADOS / "A-M1_escolha"


def numero(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


def main():
    X_treino = carregar_features("treino")
    y_treino = ler_rotulos(ler_manifesto("train.csv")["image_id"])
    X_val = carregar_features("validacao")
    y_val = ler_rotulos(ler_manifesto("validation.csv")["image_id"])

    linhas = []
    for c in VALORES_C:
        classificador, segundos, n = treinar_classificador(c, X_treino, y_treino)
        m = metricas(y_val, probabilidades(classificador, X_val).argmax(axis=1))
        linha = {"C": c, "f1_macro": m["f1_macro"], "acuracia": m["acuracia"],
                 "iteracoes": n, "segundos_treino": segundos}
        for classe, valor in zip(CLASSES, m["f1"]):
            linha[f"f1_{classe}"] = valor
        linhas.append(linha)
        print(f"C = {c:g}: F1-macro {m['f1_macro']:.4f}, {linha['iteracoes']} iteracoes, "
              f"{segundos:.1f} s", flush=True)

    PASTA.mkdir(parents=True, exist_ok=True)
    tabela = pd.DataFrame(linhas)
    tabela.to_csv(PASTA / "f1_por_c.csv", index=False)

    texto = [
        "# A-M1: resumo dos três valores de C",
        "",
        "Arquivo gerado por src/escolher_c.py. Ele só junta os números e não aplica a regra de "
        "escolha.",
        "",
        "Regressão logística multinomial (solver lbfgs, random_state 42, max_iter "
        f"{MAX_ITER}) sobre as 64 features padronizadas com a média e o desvio do treino. "
        "Treino com as 9.000 imagens do train.csv e F1 na validação limpa. O treino e a "
        "predição usam 1 thread do BLAS (src/features.py, treinar_classificador).",
        "",
        "| C | F1-macro | Acurácia | Iterações | Treino (s) |",
        "|---|---|---|---|---|",
    ]
    for _, l in tabela.iterrows():
        texto.append(f"| {numero(l['C'], 1)} | {numero(l['f1_macro'], 4)} | "
                     f"{numero(l['acuracia'], 4)} | {int(l['iteracoes'])} | "
                     f"{numero(l['segundos_treino'], 1)} |")
    texto += ["", "## F1 por classe", "",
              "| C | " + " | ".join(CLASSES) + " |", "|---" * (1 + len(CLASSES)) + "|"]
    for _, l in tabela.iterrows():
        texto.append(f"| {numero(l['C'], 1)} | "
                     + " | ".join(numero(l[f'f1_{c}'], 4) for c in CLASSES) + " |")
    texto.append("")
    (PASTA / "resumo.md").write_text("\n".join(texto), encoding="utf-8", newline="\n")
    print("resumo salvo em resultados/A-M1_escolha/resumo.md")


if __name__ == "__main__":
    main()
