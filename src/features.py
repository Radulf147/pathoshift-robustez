# Familia A: 64 features por imagem (notas/arquitetura.md, secao 6), o calculo em lote com
# cache e o classificador.
# Uso: python src/features.py [modelo] [robustez], por exemplo python src/features.py A-M2a
# (sem o modelo, A-M1)
#   calcula as features do treino, da validacao limpa e das 27.000 linhas da validacao
#   estressada, com o pre-processamento do modelo, grava em cache/features/ e mede o tempo.
#   Sempre calcula tudo de novo.
#   No M3 e no M4 (aumentacao, notas/decisoes.md, D12), calcula so o treino, com os defeitos
#   de um sorteio unico com seed 42. A validacao limpa e a estressada nao mudam com a
#   aumentacao e vem do cache do modelo com o mesmo pre-processamento (A-M1 ou A-M2ab).
#   No M5 (D14), calcula so as 9.000 copias com defeito, de outro sorteio unico com seed 42,
#   e junta com as 9.000 limpas do cache do A-M2ab: 18.000 linhas.
#   Com robustez, so depois do congelamento (notas/decisoes.md, D16): calcula so as 2.250
#   linhas do robustness.csv, com o pre-processamento do modelo. O M3, o M4 e o M5 usam o
#   cache do modelo sem aumentacao com o mesmo pre-processamento.
# Os outros scripts so leem o cache. Nenhuma imagem e gravada em disco.

import sys
import time

import cv2
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from config import (CHANCE_DEFEITO, MAX_ITER, MODELOS_A, PASTA_DERIVADOS, PASTA_RESULTADOS,
                    RAIZ, SEED)
from dados import abrir_imagem, ler_manifesto, ler_robustez
from preprocessamento import preparar_imagem, sortear_defeito

PASTA_CACHE = RAIZ / "cache" / "features"
FAIXAS = 16
ANEIS = 5

NOMES = ([f"hist_{c}_{i}" for c in "RGB" for i in range(FAIXAS)]
         + [f"media_{c}" for c in "RGB"] + [f"desvio_{c}" for c in "RGB"]
         + ["sobel_media", "sobel_desvio", "sobel_p90", "laplaciano_var"]
         + [f"dft_anel_{i}" for i in range(1, ANEIS + 1)]
         + ["fracao_otsu"])


def cinza(imagem):
    # 0,299 R + 0,587 G + 0,114 B, a conversao padrao do OpenCV
    return cv2.cvtColor(imagem, cv2.COLOR_RGB2GRAY)


def features_cor(imagem):
    # histograma de 16 faixas por canal, em fracao de pixels (Fundamentos, p. 32 a 36),
    # mais media e desvio de cada canal
    pixels = imagem.reshape(-1, 3)
    hist = [np.bincount(pixels[:, c] // (256 // FAIXAS), minlength=FAIXAS) / len(pixels)
            for c in range(3)]
    return np.concatenate(hist + [pixels.mean(axis=0), pixels.std(axis=0)])


def variancia_laplaciano(g):
    # mascara 3x3 do laplaciano (Filtros no Espaco, p. 56 e 57). A variancia da resposta
    # e baixa quando a imagem tem poucas bordas, por exemplo fora de foco (escolha nossa)
    return cv2.Laplacian(g, cv2.CV_64F).var()


def features_bordas(g):
    # magnitude do gradiente de Sobel (Filtros no Espaco, p. 47 e 48) e laplaciano
    gx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    magnitude = np.sqrt(gx ** 2 + gy ** 2)
    return np.array([magnitude.mean(), magnitude.std(), np.percentile(magnitude, 90),
                     variancia_laplaciano(g)])


def features_frequencia(g):
    # fracao da energia do espectro da DFT em 5 aneis (Filtros na Frequencia, p. 15 a 18 e 24)
    # escolhas nossas: tiramos a media antes, para o termo DC (o brilho medio) nao dominar,
    # e os aneis tem a mesma largura ate a frequencia maxima de cada eixo. O ultimo anel
    # tambem leva os cantos do espectro, que ficam alem dela
    espectro = np.fft.fftshift(np.fft.fft2(g - g.mean()))
    energia = np.abs(espectro) ** 2
    linhas, colunas = g.shape
    v, u = np.ogrid[:linhas, :colunas]
    raio = np.sqrt(((v - linhas // 2) / (linhas / 2)) ** 2 + ((u - colunas // 2) / (colunas / 2)) ** 2)
    anel = np.minimum((raio * ANEIS).astype(int), ANEIS - 1)
    soma = np.bincount(anel.ravel(), weights=energia.ravel(), minlength=ANEIS)
    total = soma.sum()
    return soma / total if total > 0 else soma


def fracao_otsu(g):
    # fracao de pixels acima do limiar de Otsu (Segmentacao, p. 13 a 15)
    limiar, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return np.array([np.mean(g > limiar)])


def extrair_features(imagem):
    # imagem RGB uint8. Devolve os 64 numeros na ordem de NOMES
    g = cinza(imagem)
    return np.concatenate([features_cor(imagem), features_bordas(g),
                           features_frequencia(g.astype(np.float64)), fracao_otsu(g)])


def calcular_limpo(caminhos, preproc=None):
    # uma linha de features por imagem, na ordem dos caminhos
    return np.array([extrair_features(preparar_imagem(abrir_imagem(c), None, preproc))
                     for c in caminhos])


def calcular_aumentado(caminhos, defeitos, preproc=None):
    # treino do M3 e do M4 e copias do M5: o defeito sorteado de cada imagem (ou nenhum) entra antes do
    # pre-processamento, no preparar_imagem
    return np.array([extrair_features(preparar_imagem(abrir_imagem(c), d, preproc))
                     for c, d in zip(caminhos, defeitos)])


def calcular_estressado(lista, preproc=None):
    # lista: a validacao estressada ou a robustez, com source_image_id, tipo, parametros e seed
    # o defeito entra antes, no preparar_imagem. As 2.250 imagens ficam na memoria
    # (cerca de 340 MB), para nao ler cada arquivo 12 vezes
    validacao = ler_manifesto("validation.csv")
    imagens = {i: abrir_imagem(c) for i, c in zip(validacao["image_id"], validacao["image_path"])}
    linhas = []
    for i, tipo, parametros, seed in zip(lista["source_image_id"], lista["tipo"],
                                         lista["parametros"], lista["seed"]):
        imagem = preparar_imagem(imagens[i], (tipo, parametros, seed), preproc)
        linhas.append(extrair_features(imagem))
    return np.array(linhas)


def arquivo_cache(conjunto, preproc, aumentacao=None):
    # sem pre-processamento, treino.npy; com o pre-processamento a, treino_a.npy
    # o treino com aumentacao ganha _aum (M3 e M4) ou _copia (M5) no fim, por exemplo
    # treino_ab_aum.npy
    sufixo = "" if preproc is None else f"_{preproc}"
    if aumentacao == "metade":
        sufixo += "_aum"
    elif aumentacao == "copia":
        sufixo += "_copia"
    return PASTA_CACHE / f"{conjunto}{sufixo}.npy"


def carregar_features(conjunto, preproc=None, aumentacao=None):
    # conjunto: treino, validacao, val_estressada ou robustez. As linhas seguem a ordem do
    # manifesto ou da lista da validacao estressada. A aumentacao so existe no treino
    # no M5, o treino tem as 9.000 limpas e depois as 9.000 copias, na ordem do train.csv
    arquivo = arquivo_cache(conjunto, preproc, aumentacao if conjunto == "treino" else None)
    if not arquivo.exists():
        raise FileNotFoundError(f"{arquivo.name} nao esta no cache. Rode python src/features.py")
    return np.load(arquivo)


def criar_classificador(c, seed=SEED):
    # padronizacao com a media e o desvio do treino e regressao logistica (D1). Com o lbfgs
    # e mais de duas classes, o scikit-learn ja usa a versao multinomial
    return make_pipeline(StandardScaler(),
                         LogisticRegression(C=c, solver="lbfgs", max_iter=MAX_ITER,
                                            random_state=seed))


def treinar_classificador(c, X, y, seed=SEED):
    # o OpenBLAS com todas as threads deixou o treino ate 60 vezes mais lento neste notebook
    # (CPU com nucleos de dois tipos), e o numero de threads muda a ordem das somas e o
    # modelo final. Com 1 thread o treino leva poucos segundos e nao depende do numero de
    # nucleos da maquina
    with threadpool_limits(limits=1):
        inicio = time.perf_counter()
        classificador = criar_classificador(c, seed).fit(X, y)
        segundos = time.perf_counter() - inicio
    # se o lbfgs usou todas as iteracoes, ele nao convergiu
    n = int(classificador[-1].n_iter_.max())
    if n >= MAX_ITER:
        raise RuntimeError(f"a regressao logistica nao convergiu em {MAX_ITER} iteracoes")
    return classificador, segundos, n


def probabilidades(classificador, X):
    # tambem com 1 thread, pelo mesmo motivo do treino
    with threadpool_limits(limits=1):
        return classificador.predict_proba(X)


def main():
    argumentos = sys.argv[1:]
    modelo = argumentos[0] if argumentos else "A-M1"
    robustez = argumentos[1:] == ["robustez"]
    if len(argumentos) > 2 or (len(argumentos) == 2 and not robustez) or modelo not in MODELOS_A:
        sys.exit(f"uso: python src/features.py [modelo] [robustez], com o modelo entre {list(MODELOS_A)}")
    preproc = MODELOS_A[modelo]["preproc"]
    aumentacao = MODELOS_A[modelo]["aumentacao"]
    PASTA_CACHE.mkdir(parents=True, exist_ok=True)
    pasta = PASTA_RESULTADOS / modelo
    pasta.mkdir(parents=True, exist_ok=True)
    print(f"== {modelo}, pre-processamento {preproc}, aumentacao {aumentacao}", flush=True)

    nomes = ["treino", "validacao", "val_estressada"]
    if robustez:
        nomes = ["robustez"]
    elif aumentacao:
        # a validacao limpa e a estressada sao as do modelo sem aumentacao com o mesmo
        # pre-processamento, que ja tem que estar no cache. No M5, o treino limpo tambem
        precisa = ["validacao", "val_estressada"]
        if aumentacao == "copia":
            precisa.append("treino")
        for nome in precisa:
            if not arquivo_cache(nome, preproc).exists():
                sys.exit(f"falta {arquivo_cache(nome, preproc).name} no cache. Rode antes o "
                         f"modelo sem aumentacao com o pre-processamento {preproc}")
        nomes = ["treino"]

    tempos = []
    for nome in nomes:
        inicio = time.perf_counter()
        if nome == "treino" and aumentacao:
            # um sorteio so, com seed 42, na ordem do train.csv. O A-M3 e o A-M4 recebem os
            # mesmos defeitos. No M5 toda copia recebe defeito (D14). A lista fica gravada
            # para conferir
            treino = ler_manifesto("train.csv")
            gerador = np.random.default_rng(SEED)
            chance = 1 if aumentacao == "copia" else CHANCE_DEFEITO
            defeitos = [sortear_defeito(gerador, chance) for _ in range(len(treino))]
            pd.DataFrame({"image_id": treino["image_id"],
                          "tipo": [d[0] if d else "nenhum" for d in defeitos],
                          "parametros": [d[1] if d else "" for d in defeitos],
                          "seed": [d[2] if d else "" for d in defeitos]}).to_csv(
                pasta / "aumentacao_treino.csv", index=False)
            X = calcular_aumentado(treino["image_path"], defeitos, preproc)
            if aumentacao == "copia":
                # primeiro as 9.000 limpas, do cache do modelo sem aumentacao, depois as copias
                X = np.concatenate([carregar_features("treino", preproc), X])
        elif nome == "treino":
            X = calcular_limpo(ler_manifesto("train.csv")["image_path"], preproc)
        elif nome == "validacao":
            X = calcular_limpo(ler_manifesto("validation.csv")["image_path"], preproc)
        elif nome == "robustez":
            # um defeito por imagem, com o tipo, os parametros e a seed da linha do manifesto
            X = calcular_estressado(ler_robustez(), preproc)
        else:
            X = calcular_estressado(pd.read_csv(PASTA_DERIVADOS / "val_estressada.csv"), preproc)
        segundos = time.perf_counter() - inicio
        np.save(arquivo_cache(nome, preproc, aumentacao if nome == "treino" else None), X)
        tempos.append({"conjunto": nome, "imagens": len(X), "segundos": segundos,
                       "ms_por_imagem": 1000 * segundos / len(X)})
        print(f"{nome}: {X.shape[0]} imagens x {X.shape[1]} features em {segundos:.1f} s", flush=True)
    # o tempo conta a leitura das imagens, os defeitos, o pre-processamento e as features,
    # num so processo
    # a robustez grava o tempo em outro arquivo, para nao apagar o tempo do treino e da validacao
    nome_tempo = "tempo_features_robustez.csv" if robustez else "tempo_features.csv"
    pd.DataFrame(tempos).to_csv(pasta / nome_tempo, index=False)


if __name__ == "__main__":
    main()
