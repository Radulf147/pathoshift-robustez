# Familia A: 64 features por imagem (notas/arquitetura.md, secao 6), o calculo em lote com
# cache e o classificador.
# Uso: python src/features.py [modelo], por exemplo python src/features.py A-M2a (sem o
# modelo, A-M1)
#   calcula as features do treino, da validacao limpa e das 27.000 linhas da validacao
#   estressada, com o pre-processamento do modelo, grava em cache/features/ e mede o tempo.
#   Sempre calcula tudo de novo.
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

from config import MAX_ITER, MODELOS_A, PASTA_DERIVADOS, PASTA_RESULTADOS, RAIZ, SEED
from dados import abrir_imagem, ler_manifesto
from preprocessamento import preparar_imagem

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


def calcular_estressado(lista, preproc=None):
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


def arquivo_cache(conjunto, preproc):
    # sem pre-processamento, treino.npy; com o pre-processamento a, treino_a.npy
    sufixo = "" if preproc is None else f"_{preproc}"
    return PASTA_CACHE / f"{conjunto}{sufixo}.npy"


def carregar_features(conjunto, preproc=None):
    # conjunto: treino, validacao ou val_estressada. As linhas seguem a ordem do manifesto
    # ou da lista da validacao estressada
    arquivo = arquivo_cache(conjunto, preproc)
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
    modelo = sys.argv[1] if len(sys.argv) > 1 else "A-M1"
    if len(sys.argv) > 2 or modelo not in MODELOS_A:
        sys.exit(f"uso: python src/features.py [modelo], com o modelo entre {list(MODELOS_A)}")
    if MODELOS_A[modelo]["aumentacao"]:
        sys.exit(f"{modelo} ainda nao esta implementado")
    preproc = MODELOS_A[modelo]["preproc"]
    PASTA_CACHE.mkdir(parents=True, exist_ok=True)
    print(f"== {modelo}, pre-processamento {preproc}", flush=True)

    tempos = []
    for nome in ["treino", "validacao", "val_estressada"]:
        inicio = time.perf_counter()
        if nome == "treino":
            X = calcular_limpo(ler_manifesto("train.csv")["image_path"], preproc)
        elif nome == "validacao":
            X = calcular_limpo(ler_manifesto("validation.csv")["image_path"], preproc)
        else:
            X = calcular_estressado(pd.read_csv(PASTA_DERIVADOS / "val_estressada.csv"), preproc)
        segundos = time.perf_counter() - inicio
        np.save(arquivo_cache(nome, preproc), X)
        tempos.append({"conjunto": nome, "imagens": len(X), "segundos": segundos,
                       "ms_por_imagem": 1000 * segundos / len(X)})
        print(f"{nome}: {X.shape[0]} imagens x {X.shape[1]} features em {segundos:.1f} s", flush=True)
    # o tempo conta a leitura das imagens, os defeitos, o pre-processamento e as features,
    # num so processo
    pasta = PASTA_RESULTADOS / modelo
    pasta.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(tempos).to_csv(pasta / "tempo_features.csv", index=False)


if __name__ == "__main__":
    main()
