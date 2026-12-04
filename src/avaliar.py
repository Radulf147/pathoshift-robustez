# Avaliacao: chama o avaliador oficial e calcula as metricas em Python, que servem
# para a validacao estressada. O rotulo vem sempre do labels.csv.
# Uso:
#   python src/avaliar.py conferir <modelo> <seed>   compara Python e avaliador na validacao limpa
#   python src/avaliar.py resumo <modelo>            junta a validacao estressada das seeds
#   python src/avaliar.py comparar <familia> [grupo] tabela de uma familia (A ou B). Grupo M2
#     (o padrao): o M1 e as variantes do M2. Grupo M3: o M1, a variante do M2 do D13, o M3 e o M4.
#     Grupo M5: o M1, o M4 e o M5
#   python src/avaliar.py robustez                   tabela da robustez oficial de todos os
#     modelos (notas/decisoes.md, D16), em resultados/robustez_oficial.md

import json
import subprocess
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

from config import (CLASSES, CONDICOES, MODELOS_A, MODELOS_B, PASTA_KIT, PASTA_MANIFESTOS,
                    PASTA_RESULTADOS, SEED, VARIANTE_M4)
from dados import ler_rotulos

SEEDS_B = [42, 43, 44]  # a familia A so tem a seed 42


def rodar_avaliador(manifesto, predicoes, saida):
    # o avaliador grava as metricas em saida e recusa o CSV com codigo diferente de 0
    r = subprocess.run(["node", PASTA_KIT / "evaluate_pathoshift_crc.mjs",
                        "--manifest", PASTA_MANIFESTOS / manifesto,
                        "--predictions", predicoes, "--output", saida],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"o avaliador recusou {predicoes} (codigo {r.returncode}): {r.stderr}")
    with open(saida, encoding="utf-8") as f:
        return json.load(f)


def metricas(rotulos, previstos):
    # rotulos e previstos sao numeros de 0 a 8
    # matriz: linha e a classe real, coluna e a prevista, como no avaliador
    classes = list(range(len(CLASSES)))
    f1 = f1_score(rotulos, previstos, labels=classes, average=None, zero_division=0)
    return {"acuracia": np.mean(np.array(rotulos) == np.array(previstos)),
            "f1_macro": f1.mean(), "f1": f1,
            "matriz": confusion_matrix(rotulos, previstos, labels=classes)}


def metricas_csv(arquivo, coluna_id="image_id"):
    # metricas de um CSV de predicoes, com o rotulo buscado no labels.csv pelo id
    tabela = pd.read_csv(arquivo)
    previstos = [CLASSES.index(c) for c in tabela["predicted_label"]]
    return metricas(ler_rotulos(tabela[coluna_id]), previstos)


def tabela_estressada(predicoes, f1_limpo):
    # uma linha por condicao, na ordem do config. A queda e o F1-macro limpo menos o da condicao
    linhas = []
    for tipo, niveis in CONDICOES.items():
        for nivel, parametros in niveis.items():
            parte = predicoes[(predicoes["tipo"] == tipo) & (predicoes["nivel"] == nivel)]
            m = metricas(ler_rotulos(parte["source_image_id"]),
                         [CLASSES.index(c) for c in parte["predicted_label"]])
            linha = {"tipo": tipo, "nivel": nivel, "parametros": parametros, "imagens": len(parte),
                     "f1_macro": m["f1_macro"], "queda": f1_limpo - m["f1_macro"]}
            for classe, valor in zip(CLASSES, m["f1"]):
                linha[f"f1_{classe}"] = valor
            linhas.append(linha)
    return pd.DataFrame(linhas)


def tabela_robustez(robustez, previstos, previsto_limpo):
    # robustez: o manifesto (ler_robustez), e previstos as classes previstas na mesma ordem
    # previsto_limpo: a classe prevista na validacao limpa de cada image_id, na mesma seed
    # uma linha para o total e uma por tipo de defeito. A queda compara as mesmas imagens: o
    # F1-macro delas na validacao limpa menos o F1-macro delas com o defeito. No total sao as
    # 2.250, e o F1 limpo e o da validacao inteira
    rotulos = np.array(ler_rotulos(robustez["source_image_id"]))
    rob = np.array([CLASSES.index(c) for c in previstos])
    limpo = np.array([CLASSES.index(previsto_limpo[i]) for i in robustez["source_image_id"]])
    linhas = []
    for tipo in ["total"] + list(CONDICOES):
        if tipo == "total":
            parte = np.ones(len(robustez), dtype=bool)
        else:
            parte = (robustez["tipo"] == tipo).to_numpy()
        m = metricas(rotulos[parte], rob[parte])
        f1_limpo = metricas(rotulos[parte], limpo[parte])["f1_macro"]
        linha = {"tipo": tipo, "parametros": "; ".join(sorted(robustez.loc[parte, "parametros"].unique()))
                 if tipo != "total" else "", "imagens": int(parte.sum()),
                 "f1_macro": m["f1_macro"], "f1_limpo": f1_limpo, "queda": f1_limpo - m["f1_macro"]}
        for classe, valor in zip(CLASSES, m["f1"]):
            linha[f"f1_{classe}"] = valor
        linhas.append(linha)
    return pd.DataFrame(linhas)


def conferir(modelo, seed):
    # mesmas predicoes da validacao limpa, avaliadas em Python e pelo avaliador oficial
    pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
    m = metricas_csv(pasta / "predictions_validation.csv")
    with open(pasta / "metricas_validation.json", encoding="utf-8") as f:
        oficial = json.load(f)
    f1_oficial = np.array([oficial["by_class"][c]["f1"] for c in CLASSES])
    matriz_oficial = np.array([[oficial["confusion_matrix"][real][prev] for prev in CLASSES]
                               for real in CLASSES])
    print(f"F1-macro: Python {m['f1_macro']:.10f}, avaliador {oficial['f1_macro']:.10f}")
    print(f"acuracia: Python {m['acuracia']:.10f}, avaliador {oficial['accuracy']:.10f}")
    print(f"maior diferenca no F1 por classe: {np.abs(m['f1'] - f1_oficial).max():.2e}")
    print(f"matrizes de confusao iguais: {np.array_equal(m['matriz'], matriz_oficial)}")
    iguais = (abs(m["f1_macro"] - oficial["f1_macro"]) < 1e-9
              and abs(m["acuracia"] - oficial["accuracy"]) < 1e-9
              and np.abs(m["f1"] - f1_oficial).max() < 1e-9
              and np.array_equal(m["matriz"], matriz_oficial))
    if not iguais:
        sys.exit("as metricas em Python nao batem com o avaliador oficial")
    print("as metricas em Python batem com o avaliador oficial")


def numero(valor, casas):
    return f"{valor:.{casas}f}".replace(".", ",")


def linha_tabela(celulas):
    return "| " + " | ".join(celulas) + " |"


def resumo(modelo):
    # media das seeds em cada condicao e media das 12 condicoes
    # com uma seed so (familia A), as colunas de desvio ficam de fora
    pasta = PASTA_RESULTADOS / modelo
    seeds = [SEED] if modelo in MODELOS_A else SEEDS_B
    varias = len(seeds) > 1
    tabelas = []
    limpos = []
    for seed in seeds:
        t = pd.read_csv(pasta / f"seed{seed}" / "metricas_val_estressada.csv")
        t["seed"] = seed
        tabelas.append(t)
        limpos.append(metricas_csv(pasta / f"seed{seed}" / "predictions_validation.csv"))
    todas = pd.concat(tabelas)
    colunas_f1 = [f"f1_{c}" for c in CLASSES]
    media = todas.groupby(["tipo", "nivel"], sort=False)[["f1_macro", "queda"] + colunas_f1].mean()
    desvio = todas.groupby(["tipo", "nivel"], sort=False)["f1_macro"].std(ddof=1)
    por_seed = todas.groupby("seed")[["f1_macro", "queda"]].mean()
    f1_limpo = np.mean([m["f1_macro"] for m in limpos])
    f1_classe_limpo = np.mean([m["f1"] for m in limpos], axis=0)

    nomes = {"brightness_contrast": "Brilho e contraste", "jpeg": "JPEG",
             "gaussian_blur": "Desfoque", "gaussian_noise": "Ruído"}
    niveis = ["fraca", "media", "forte"]

    texto = [
        f"# {modelo}: validação estressada",
        "",
        "Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições "
        "(notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são "
        + (f"a média das seeds {', '.join(map(str, seeds[:-1]))} e {seeds[-1]}" if varias
           else f"da seed {seeds[0]}")
        + ". A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos "
        "(1 ponto vale 0,01).",
        "",
        f"F1-macro na validação limpa{', média das 3 seeds' if varias else ''}: "
        f"{numero(f1_limpo, 4)}.",
        "",
        "## Queda média por tipo e intensidade (pontos)",
        "",
        linha_tabela(["Defeito", "Fraca", "Média", "Forte", "Média das 3"]),
        "|---|---|---|---|---|",
    ]
    for tipo in CONDICOES:
        quedas = [media.loc[(tipo, n), "queda"] * 100 for n in niveis]
        texto.append(linha_tabela([nomes[tipo]] + [numero(q, 2) for q in quedas]
                                  + [numero(np.mean(quedas), 2)]))
    texto.append(linha_tabela(["Média dos 4"] + [
        numero(media.xs(n, level="nivel")["queda"].mean() * 100, 2) for n in niveis]
        + [numero(media["queda"].mean() * 100, 2)]))

    texto += ["", "## F1-macro por condição", ""]
    if varias:
        texto += ["O desvio é o desvio padrão amostral entre as 3 seeds.", ""]
    texto += [linha_tabela(["Defeito", "Intensidade", "Parâmetros", "F1-macro"]
                           + (["Desvio"] if varias else []) + ["Queda (pontos)"]),
              "|---" * (6 if varias else 5) + "|"]
    for (tipo, nivel), linha in media.iterrows():
        texto.append(linha_tabela([nomes[tipo], nivel, CONDICOES[tipo][nivel].replace(";", "; "),
                                   numero(linha["f1_macro"], 4)]
                                  + ([numero(desvio[(tipo, nivel)], 4)] if varias else [])
                                  + [numero(linha["queda"] * 100, 2)]))
    texto.append(linha_tabela(["Média das 12", "", "", numero(media["f1_macro"].mean(), 4)]
                              + ([numero(por_seed["f1_macro"].std(ddof=1), 4)] if varias else [])
                              + [numero(media["queda"].mean() * 100, 2)]))
    texto.append("")
    if varias:
        texto += ["Na última linha, o desvio é o desvio entre as seeds da média das 12 condições "
                  "de cada seed.", ""]

    texto += [
        "## Média das 12 condições em cada seed",
        "",
        linha_tabela(["Seed", "F1-macro limpo", "F1-macro estressado médio", "Queda (pontos)"]),
        "|---|---|---|---|",
    ]
    for seed, m in zip(seeds, limpos):
        texto.append(linha_tabela([str(seed), numero(m["f1_macro"], 4),
                                   numero(por_seed.loc[seed, "f1_macro"], 4),
                                   numero(por_seed.loc[seed, "queda"] * 100, 2)]))

    texto += [
        "",
        "## F1 por classe" + (", média das 3 seeds" if varias else ""),
        "",
        linha_tabela(["Condição"] + CLASSES),
        "|---" * (1 + len(CLASSES)) + "|",
        linha_tabela(["Limpa"] + [numero(v, 4) for v in f1_classe_limpo]),
    ]
    for (tipo, nivel), linha in media.iterrows():
        texto.append(linha_tabela([f"{nomes[tipo]}, {nivel}"]
                                  + [numero(linha[c], 4) for c in colunas_f1]))
    texto.append("")

    (pasta / "resumo_val_estressada.md").write_text("\n".join(texto), encoding="utf-8",
                                                     newline="\n")
    print(f"resumo salvo em resultados/{modelo}/resumo_val_estressada.md")


def comparar(familia, grupo="M2"):
    # uma linha por modelo: F1 limpo, F1 medio estressado e queda media por tipo de defeito
    # na familia B, media das 3 seeds com o desvio entre elas
    seeds = [SEED] if familia == "A" else SEEDS_B
    if grupo == "M2":
        modelos = [f"{familia}-M1", f"{familia}-M2a", f"{familia}-M2b", f"{familia}-M2ab"]
        titulo = f"# Família {familia}: M1 e variantes do M2"
        fonte = "Pré-processamento do M2 em notas/decisoes.md, D10."
        arquivo = PASTA_RESULTADOS / f"comparacao_M2_{familia}.md"
    elif grupo == "M3":
        variante = VARIANTE_M4[familia]
        modelos = [f"{familia}-M1", variante, f"{familia}-M3", f"{familia}-M4"]
        titulo = f"# Família {familia}: M1, {variante}, M3 e M4"
        fonte = ("Aumentação do M3 e do M4 em notas/decisoes.md, D12. O M4 usa o "
                 f"pré-processamento do {variante} (D13).")
        arquivo = PASTA_RESULTADOS / f"comparacao_M3_M4_{familia}.md"
    else:
        modelos = [f"{familia}-M1", f"{familia}-M4", f"{familia}-M5"]
        titulo = f"# Família {familia}: M1, M4 e M5"
        fonte = ("O M5 é o M4 com as 9.000 imagens de treino limpas mais uma cópia de cada com "
                 "defeito sorteado, 18.000 no total (notas/decisoes.md, D14).")
        arquivo = PASTA_RESULTADOS / f"comparacao_M5_{familia}.md"
    nomes = {"brightness_contrast": "Brilho e contraste", "jpeg": "JPEG",
             "gaussian_blur": "Desfoque", "gaussian_noise": "Ruído"}
    cabecalho = (["Modelo", "F1 limpo", "F1 estressado médio", "Queda média"]
                 + [f"Queda {nomes[t].lower() if t != 'jpeg' else 'JPEG'}" for t in CONDICOES])
    texto = [
        titulo,
        "",
        "Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 "
        "condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total "
        "e por tipo de defeito (média das 3 intensidades). " + fonte,
        "",
    ]
    if len(seeds) > 1:
        texto += [f"Média das seeds {', '.join(map(str, seeds[:-1]))} e {seeds[-1]}, com o "
                  "desvio padrão amostral entre elas entre parênteses.", ""]
    else:
        texto += [f"Seed {seeds[0]}.", ""]
    texto += [linha_tabela(cabecalho), "|---" * len(cabecalho) + "|"]

    for modelo in modelos:
        pastas = [PASTA_RESULTADOS / modelo / f"seed{s}" for s in seeds]
        if not all((p / "metricas_val_estressada.csv").exists() for p in pastas):
            texto.append(linha_tabela([modelo, "ainda não medido"] + [""] * (len(cabecalho) - 2)))
            continue
        valores = []
        for p in pastas:
            t = pd.read_csv(p / "metricas_val_estressada.csv")
            linha = [metricas_csv(p / "predictions_validation.csv")["f1_macro"],
                     t["f1_macro"].mean(), t["queda"].mean() * 100]
            linha += [t.loc[t["tipo"] == tipo, "queda"].mean() * 100 for tipo in CONDICOES]
            valores.append(linha)
        valores = np.array(valores)
        celulas = []
        for k in range(valores.shape[1]):
            casas = 4 if k < 2 else 2
            celula = numero(valores[:, k].mean(), casas)
            if len(seeds) > 1:
                celula += f" ({numero(valores[:, k].std(ddof=1), casas)})"
            celulas.append(celula)
        texto.append(linha_tabela([modelo] + celulas))
    texto.append("")
    arquivo.write_text("\n".join(texto), encoding="utf-8", newline="\n")
    print("\n".join(texto))
    print(f"comparacao salva em resultados/{arquivo.name}")


def robustez():
    # uma linha por modelo: F1 limpo, F1 na robustez, queda total, queda media na validacao
    # estressada (para comparar) e queda por tipo de defeito. Na familia B, media das 3 seeds
    # com o desvio entre elas
    nomes = {"brightness_contrast": "brilho e contraste", "jpeg": "JPEG",
             "gaussian_blur": "desfoque", "gaussian_noise": "ruído"}
    cabecalho = (["Modelo", "F1 limpo", "F1 na robustez", "Queda na robustez",
                  "Queda média na validação estressada"]
                 + [f"Queda {nomes[t]}" for t in CONDICOES])
    texto = [
        "# Robustez oficial",
        "",
        "Arquivo gerado por src/avaliar.py. Robustez rodada depois do commit de congelamento "
        "(tag congelamento), uma vez por modelo e seed, só para relatar (notas/decisoes.md, D15 e "
        "D16). Cada uma das 2.250 imagens da validação recebe um defeito, com o tipo, os parâmetros "
        "e a seed da sua linha do robustness.csv: brilho e contraste (b = 0,15 e c = 1,20), JPEG "
        "(qualidade 35), desfoque (sigma 1,2) e ruído (desvio 12), cerca de 560 imagens de cada.",
        "",
        "F1 limpo é o F1-macro na validação limpa, e F1 na robustez, o F1-macro nas 2.250 linhas do "
        "robustness.csv, conferido no avaliador oficial. As quedas estão em pontos (1 ponto vale "
        "0,01). A queda na robustez é o F1 limpo menos o F1 na robustez, nas mesmas 2.250 imagens. "
        "A queda de cada tipo compara as mesmas imagens: o F1-macro delas na validação limpa menos "
        "o F1-macro delas com o defeito. Ao lado, a queda média nas 12 condições da validação "
        "estressada, a medida usada na escolha.",
        "",
        "Família A: seed 42. Família B: média das seeds 42, 43 e 44, com o desvio padrão amostral "
        "entre elas entre parênteses. Modelo final: B-M3 (D15).",
        "",
        linha_tabela(cabecalho),
        "|---" * len(cabecalho) + "|",
    ]
    for modelo in list(MODELOS_A) + list(MODELOS_B):
        seeds = [SEED] if modelo in MODELOS_A else SEEDS_B
        pastas = [PASTA_RESULTADOS / modelo / f"seed{s}" for s in seeds]
        if not all((p / "metricas_robustness.csv").exists() for p in pastas):
            texto.append(linha_tabela([modelo, "ainda não medido"] + [""] * (len(cabecalho) - 2)))
            continue
        valores = []
        for p in pastas:
            r = pd.read_csv(p / "metricas_robustness.csv").set_index("tipo")
            e = pd.read_csv(p / "metricas_val_estressada.csv")
            linha = [r.loc["total", "f1_limpo"], r.loc["total", "f1_macro"],
                     r.loc["total", "queda"] * 100, e["queda"].mean() * 100]
            linha += [r.loc[t, "queda"] * 100 for t in CONDICOES]
            valores.append(linha)
        valores = np.array(valores)
        celulas = []
        for k in range(valores.shape[1]):
            casas = 4 if k < 2 else 2
            celula = numero(valores[:, k].mean(), casas)
            if len(seeds) > 1:
                celula += f" ({numero(valores[:, k].std(ddof=1), casas)})"
            celulas.append(celula)
        texto.append(linha_tabela([modelo] + celulas))
    texto.append("")
    arquivo = PASTA_RESULTADOS / "robustez_oficial.md"
    arquivo.write_text("\n".join(texto), encoding="utf-8", newline="\n")
    print("\n".join(texto))
    print(f"tabela salva em resultados/{arquivo.name}")


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "robustez":
        robustez()
    elif len(sys.argv) == 4 and sys.argv[1] == "conferir" and sys.argv[3].isdigit():
        conferir(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == "resumo":
        resumo(sys.argv[2])
    elif (len(sys.argv) in (3, 4) and sys.argv[1] == "comparar" and sys.argv[2] in ("A", "B")
          and sys.argv[3:] in ([], ["M2"], ["M3"], ["M5"])):
        comparar(sys.argv[2], *sys.argv[3:])
    else:
        sys.exit("uso: python src/avaliar.py conferir <modelo> <seed>, "
                 "python src/avaliar.py resumo <modelo> ou "
                 "python src/avaliar.py comparar <A ou B> [M2, M3 ou M5] ou "
                 "python src/avaliar.py robustez")


if __name__ == "__main__":
    main()
