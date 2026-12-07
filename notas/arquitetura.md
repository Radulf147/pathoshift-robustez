# Arquitetura do sistema

Este arquivo descreve como o sistema funciona. As etapas e as decisões pendentes estão em notas/planejamento.md. Pontos ainda não decididos aparecem marcados com "(a confirmar, EAn)", e EAn é o número do item na seção "Em aberto" do planejamento.

Referências que usamos:

- Enunciado final do kit, em data/PathoShift-CRC-kit/enunciado-processamento-imagens.md. Ele prevalece sobre docs/.
- Slides da disciplina (Prof. Bruno José Dembogurski, DCC-IM), guardados em referencias/: Fundamentos, Filtros no Espaço, Filtros na Frequência, Restauração, Segmentação, Morfologia e Classificação de Imagens. Citamos pela página do PDF, que nem sempre coincide com o número impresso no slide.
- README do kit, código do avaliador e saída da checagem dos manifestos (resultados/checagem_dados.txt).
- Os artigos listados nas referências do planejamento.

## 1. Visão geral

O sistema recebe uma imagem H&E de 224×224 pixels de tecido colorretal e devolve uma das nove classes (ADI, BACK, DEB, LYM, MUC, MUS, NORM, STR e TUM) com a probabilidade da classe prevista. Temos duas famílias de classificadores. Na família A, clássica, cada imagem vira um vetor de features de cor, borda, frequência e limiar, e um classificador clássico decide a classe. Ela é o baseline simples que o enunciado exige. Na família B, convolucional, uma CNN pré-treinada no ImageNet e ajustada no train.csv recebe a imagem inteira. Ela é o modelo principal do estudo. A pergunta que o sistema responde é quanto o F1-macro cai quando as imagens sofrem as quatro perturbações do trabalho (brilho e contraste, JPEG, desfoque e ruído) e se um pré-processamento nosso, ou o treino com aumentação, reduz essa queda sem piorar as imagens limpas.

## 2. Conjuntos de dados

Os manifestos já vêm divididos pela disciplina. Não reorganizamos as imagens e não usamos nenhum outro tile do dataset de origem. As imagens são TIFF RGB de 224×224 da pasta NCT-CRC-HE-100K-NONORM, a versão sem normalização de cor do dataset original.

| Conjunto | De onde vêm as imagens | Quem define os defeitos | Para que serve | Quantas vezes usamos |
|---|---|---|---|---|
| Treino | train.csv: 9.000 imagens, 1.000 por classe. Rótulos do labels.csv | Ninguém. Só nos modelos com aumentação (M3, M4 e M5) sorteamos defeitos | Treinar os modelos | Sempre que treinamos |
| Validação limpa | validation.csv: 2.250 imagens, 250 por classe | Ninguém | Escolher features, classificador, arquitetura, hiperparâmetros e técnicas. Medir em imagens boas | Quantas vezes quisermos |
| Validação estressada | As mesmas 2.250 imagens da validação, cada uma em 12 condições (4 defeitos × 3 intensidades): 27.000 casos, listados em data/derivados/val_estressada.csv | Nós: intensidades e seeds próprias | Medir o efeito dos defeitos e comparar modelos sem tocar na robustez | Quantas vezes quisermos |
| Robustez oficial | As mesmas 2.250 imagens da validação. O robustness.csv aplica um defeito por imagem: 563 de brilho e contraste, 563 de JPEG, 562 de desfoque e 562 de ruído | O professor: tipo, parâmetros e seed de cada linha. Quem aplica é o nosso código | Resultado principal do trabalho | Uma vez por modelo e seed, depois do congelamento |

A checagem dos manifestos confirmou que nenhum image_id ou caminho aparece no treino e na validação ao mesmo tempo. A robustez reaproveita as imagens de base da validação, que usamos para decidir. Por isso ela não é um conjunto independente, e isso entra nas limitações.

## 3. Fluxo de uma imagem

Toda imagem passa pela mesma função de entrada, preparar_imagem(img, defeito, preproc), em src/preprocessamento.py, nas duas famílias. Assim nenhum conjunto pula uma etapa por esquecimento. Nada do que essa função produz é salvo em disco.

| Etapa | O que faz | Treino | Validação limpa | Validação estressada | Robustez |
|---|---|---|---|---|---|
| 1. Leitura | Abre o TIFF pelo caminho do manifesto e converte para array RGB uint8 | Sim | Sim | Sim | Sim |
| 2. Defeito | Aplica uma perturbação de src/perturbacoes.py | Só M3, M4 e M5, com defeito sorteado | Não | Sim, a condição da nossa lista | Sim, a linha do robustness.csv |
| 3. Pré-processamento | Aplica a técnica do modelo | M2, M4 e M5 | M2, M4 e M5 | M2, M4 e M5 | M2, M4 e M5 |
| 4. Representação | Família A: vetor de features e padronização (StandardScaler ajustado só com o treino). Família B: normalização do ImageNet e as camadas da CNN | Ajusta | Aplica | Aplica | Aplica |
| 5. Classificador | Família A: o classificador clássico. Família B: a camada final da CNN | Treina | Prevê | Prevê | Prevê |
| 6. Predição | Classe = maior probabilidade. Confidence = essa probabilidade | Não | Sim | Sim | Sim |
| 7. CSV | image_id,predicted_label,confidence em UTF-8 sem BOM e sem índice | Não | predictions_validation.csv | predictions_val_estressada.csv, um por seed com as 12 condições, só para uso interno | predictions_robustness.csv |
| 8. Avaliação | Avaliador oficial em Node ou métricas em Python | Não | Avaliador oficial | Python (sklearn), conferido com o avaliador | Avaliador oficial |

O defeito vem antes do pré-processamento, porque simula o que acontece no laboratório ou no scanner. O pré-processamento faz parte do nosso sistema e recebe a imagem já degradada.

Na família B, a GPU só é usada no treino. As predições entregues são geradas em CPU, a partir dos pesos salvos, como exige a seção 11.4 do enunciado.

Os rótulos de treino vêm só do labels.csv. Na validação estressada, o rótulo de cada caso também vem do labels.csv, pelo source_image_id. Na validação e na robustez, quem lê o rótulo é o avaliador oficial, que usa a coluna label do próprio manifesto. Os ids robust_* só existem no robustness.csv, então o rótulo da robustez só aparece na avaliação e na análise de erros, depois do congelamento.

Comando do avaliador, a partir da raiz do projeto:

```
node data/PathoShift-CRC-kit/evaluate_pathoshift_crc.mjs --manifest data/PathoShift-CRC-kit/manifests/validation.csv --predictions resultados/A-M1/seed42/predictions_validation.csv --output resultados/A-M1/seed42/metricas_validation.json
```

O avaliador grava e imprime um JSON com samples, accuracy, f1_macro, by_class (precision, recall, f1 e support) e confusion_matrix (classe real por fora, prevista por dentro). Ele recusa o CSV, com código de saída 2, se faltar coluna, se houver image_id repetido ou desconhecido, se o número de linhas não bater com o manifesto, se a confidence estiver fora de [0, 1] ou se a classe prevista não existir no manifesto. Um CSV salvo com BOM (utf-8-sig ou Excel) falha.

## 4. Famílias e modelos

| Família | Representação | Classificador | Papel |
|---|---|---|---|
| A, clássica | Cerca de 64 features tiradas dos slides (seção 6) | Regressão logística multinomial (decidido, EA1) | Baseline simples exigido pelo enunciado |
| B, convolucional | CNN pré-treinada no ImageNet: EfficientNet-B0, ResNet-50 ou ConvNeXt-Tiny (seção 7) | A camada final da própria CNN | Modelo principal do estudo |

Cada família tem as mesmas variantes. Dentro de uma família ficam iguais a representação, o classificador e seus hiperparâmetros (ou a receita de treino, na família B), as seeds, os conjuntos de medida e as métricas.

| Modelo | Treino | Pré-processamento | Prioridade |
|---|---|---|---|
| M1 baseline | 9.000 imagens limpas | Nenhum. Só o "pré-processamento mínimo comum" do kit: conversão para float na família A e normalização do ImageNet na família B | 1, obrigatório |
| M2 pré-processamento | 9.000 imagens limpas | Técnica A (filtro gaussiano com σ = 0,8), técnica B (alongamento linear entre os percentis 1 e 99) ou as duas, nessa ordem (decidido, D10). A ablação gera três variantes: M2a, M2b e M2ab | 1, obrigatório |
| M3 aumentação | 9.000 imagens. Cada uma tem 50% de chance de receber um defeito sorteado (notas/decisoes.md, D12) | Nenhum | 2 |
| M4 pré-processamento e aumentação | A aumentação do M3 | A variante do M2 escolhida no D13: A-M2ab na família A e B-M2a na família B | 2 |
| M5 pré-processamento, aumentação e dobro de dados | 18.000 imagens: as 9.000 limpas e uma cópia de cada, sempre com defeito sorteado como no D12 (notas/decisoes.md, D14) | A mesma do M4 | 3 |

Na família A, a aumentação é estática: os sorteios saem uma vez de np.random.default_rng(42), e as features são calculadas uma vez. O A-M3 e o A-M4 recebem os mesmos defeitos, gravados em resultados/<modelo>/aumentacao_treino.csv. No A-M5, as cópias vêm de outro sorteio com a mesma seed, em que todas recebem defeito, e as 9.000 linhas limpas vêm do cache do A-M2ab. Na família B, o defeito é sorteado de novo a cada época, que é o jeito natural de treinar uma CNN. No B-M5, o Dataset tem 18.000 posições: as 9.000 primeiras são as imagens limpas, e as outras 9.000 são cópias das mesmas imagens com defeito sorteado de novo a cada leitura. A seed de cada sorteio vem do gerador do torch em cada worker, o mesmo dos espelhamentos e giros, que o DataLoader fixa a partir da seed do treino. Nas duas famílias, quem sorteia é sortear_defeito, em src/preprocessamento.py, e o defeito sorteado entra no preparar_imagem antes do pré-processamento do modelo.

O que cada comparação responde:

| Comparação | O que muda | Pergunta |
|---|---|---|
| M2 contra M1, na mesma família | Pré-processamento | O pré-processamento reduz a queda com defeitos sem piorar as imagens limpas? |
| M2a, M2b e M2ab contra M1 | Cada parte da técnica | Qual parte ajuda, e se as duas se somam (ablação) |
| M3 contra M1 | Defeitos no treino | Treinar com defeitos ensina o modelo a lidar com eles? |
| M3 contra M2 | Consertar a imagem ou acostumar o modelo ao defeito | Qual estratégia reduz mais a queda? É a mesma linha do exemplo do enunciado "Aumentação de cor é mais robusta que normalização de cor?" |
| M4 contra M2 e M3 | As duas estratégias juntas | Elas se somam ou uma atrapalha a outra? |
| M5 contra M4 | Quantidade de imagens (de 9.000 para 18.000) e proporção exata de 50% com defeito | Mais exemplos ajudam, mesmo sem tecido novo? |
| B-M1 contra A-M1 | A família | Quanto a CNN ganha do classificador simples, nas imagens limpas e com defeito? |
| Ganho do M2 na família A contra ganho do M2 na família B | A família | O pré-processamento ajuda mais o classificador clássico ou a CNN? |

## 5. Perturbações

O kit não define como aplicar as perturbações, então a implementação é nossa. Seguimos as definições vistas em aula sempre que existem. Todas as funções recebem e devolvem imagens RGB uint8 de 224×224. Os parâmetros vêm do robustness.csv (robustez), da nossa lista (validação estressada) ou do sorteio (aumentação).

| Perturbação | Como aplicamos | Escala | Seed | Referência |
|---|---|---|---|---|
| brightness_contrast | `y = (x - 0.5) * c + 0.5 + b`, com corte em [0, 1] | Float de 0 a 1 | Não usa | Fundamentos p. 40 a 42: operação pontual s = f(r) na forma linear (alargamento de contraste). Fundamentos p. 33 e 34: o histograma indica brilho médio e contraste |
| jpeg | Codifica e decodifica em memória com o Pillow, quality q, subsampling padrão | 0 a 255 | Não usa | Não está nos slides. Compressão não faz parte do conteúdo programático. Usamos o encoder padrão do Python |
| gaussian_blur | `cv2.GaussianBlur(img, (0, 0), sigma)` nos três canais, com a borda padrão do OpenCV. O OpenCV calcula o tamanho da máscara a partir de sigma | 0 a 255 | Não usa | Filtros no Espaço p. 29 a 33: filtro gaussiano e máscaras aproximadas 3×3 e 5×5 para σ = 1 |
| gaussian_noise | `y = x + n`, com n normal de média 0 e desvio σ, independente por pixel e por canal. Arredondamos, cortamos em [0, 255] e voltamos para uint8 | 0 a 255 | `np.random.default_rng(seed)` | Restauração p. 5: degradação só por ruído, g(x,y) = f(x,y) + n(x,y). Restauração p. 6: ruído gaussiano com média µ e desvio σ em tons de cinza |

Escolhas nossas que os slides não fixam: o centro do contraste em 0,5, o ruído independente por canal (os slides tratam tons de cinza), o encoder do JPEG, o tamanho da máscara gaussiana calculado pelo OpenCV e o uso da seed com default_rng. Declaramos todas no relatório (a confirmar, EA10).

Parâmetros por conjunto:

| Tipo | Robustez oficial | Validação estressada fraca | Média | Forte | Aumentação, faixa sorteada |
|---|---|---|---|---|---|
| Brilho e contraste | b = 0,15 e c = 1,20 | b = 0,05 e c = 1,05 | b = 0,10 e c = 1,15 | b = 0,20 e c = 1,30 | b entre -0,20 e 0,20; c entre 0,80 e 1,40 |
| JPEG | quality 35 | 70 | 50 | 20 | quality inteira entre 15 e 90 |
| Desfoque | σ = 1,2 | σ = 0,6 | σ = 1,0 | σ = 1,8 | σ entre 0,3 e 2,0 |
| Ruído | σ = 12 | σ = 5 | σ = 10 | σ = 18 | σ entre 2 e 20 |

As intensidades da validação estressada (decidido, EA2) cercam os valores do robustness.csv sem repeti-los. Os valores do professor são públicos no manifesto, mas nenhuma escolha usa resultado da robustez. A aumentação (D12) sorteia valores contínuos e nunca usa os valores exatos da robustez como alvo.

A figura resultados/figuras/exemplos_perturbacoes.png mostra três imagens de classes diferentes, cada uma original e com os quatro defeitos nos parâmetros da robustez.

## 6. Família A: features e classificador

Cerca de 64 features por imagem, todas ligadas ao conteúdo da disciplina:

| Grupo | Features | O que captam | Base nos slides |
|---|---|---|---|
| Cor | Histograma de 16 faixas por canal R, G e B, mais média e desvio de cada canal (54 números) | Proporção de roxo, rosa e branco | Fundamentos p. 32 a 36 |
| Bordas | Média, desvio e percentil 90 da magnitude do gradiente de Sobel, e variância do laplaciano (4 números) | Quantidade de contornos, como núcleos e fibras | Filtros no Espaço p. 47, 48, 56 e 57 |
| Frequência | Fração da energia do espectro da DFT em 5 anéis de frequência (5 números) | Se a textura é lisa ou granulada | Filtros na Frequência p. 15 a 18 e 24 |
| Limiar | Fração de pixels acima do limiar de Otsu (1 número) | Quanto da imagem é claro, como fundo ou gordura | Segmentação p. 13 a 15 |

As features são padronizadas com média e desvio do treino. O classificador é a regressão logística multinomial (decidido, EA1). A única escolha feita na validação limpa é a força da regularização C, entre 0,1, 1 e 10, com max_iter alto o bastante para convergir. Ficou C = 10 (decidido, D9).

Escolhas nossas que os slides não fixam: as bordas, a DFT e o Otsu usam a imagem em tons de cinza do OpenCV (0,299 R + 0,587 G + 0,114 B); a DFT é calculada depois de tirar a média da imagem, para o termo DC não dominar a energia; os 5 anéis têm a mesma largura até a frequência máxima de cada eixo, e o último também leva os cantos do espectro; a variância do laplaciano como medida de foco. O treino e a predição da regressão logística usam 1 thread do BLAS, porque com todas as threads o treino ficou até 60 vezes mais lento no notebook do Raul e o número de threads mudava um pouco o modelo (D9).

| Considerado | Decisão |
|---|---|
| Regressão logística multinomial | Escolhida. Simples, explicável, rápida e já devolve probabilidades |
| SVM com kernel RBF | Fora. A probabilidade sai de uma calibração interna e o modelo é mais difícil de explicar |
| Boosting: HistGradientBoosting (scikit-learn) ou XGBoost | Fora. Decide por limiares, o que pode deixar a previsão instável sob defeito. O XGBoost seria mais uma dependência |

## 7. Família B: rede convolucional

Candidatas, todas com pesos do ImageNet no torchvision:

| Arquitetura | Parâmetros | GFLOPS por imagem | Observação |
|---|---|---|---|
| EfficientNet-B0 | 5,3M | 0,39 | Leve. Num estudo sobre o conjunto de origem, ajustada, superou modelos de fundação de patologia (Ignatov e Malivenko, 2024) |
| ResNet-50 | 25,6M | 4,09 | Referência clássica |
| ConvNeXt-Tiny | 28,6M | 4,46 | Arquitetura convolucional mais recente |

Escolha da arquitetura e da taxa de aprendizado (decidido, EA4): treinamos o B-M1 com as três arquiteturas e as taxas 1e-4 e 3e-4, todos com a seed 42 e 20 épocas, o que dá seis treinos. Guardamos o F1-macro na validação limpa a cada época, só para ver se a curva estabilizou. Fica a combinação de maior F1-macro na última época, entre as arquiteturas que preveem o manifesto de validação inteiro em até 5 minutos em CPU com 4 threads, contando a leitura das imagens. A margem até os 10 minutos do enunciado cobre máquinas mais lentas que a nossa. Se a diferença de F1-macro entre a melhor combinação e a melhor combinação com a EfficientNet-B0 for menor que 0,5 ponto, fica a EfficientNet-B0, que é a mais leve e deixa o resto dos treinos cabendo no prazo. Se o F1 da combinação escolhida ainda subir mais de 0,5 ponto nas últimas 3 épocas, todos os treinos passam a 30 épocas e a escolhida é treinada de novo. Depois disso a receita fica congelada para todas as variantes e seeds. A validação estressada não entra nessa escolha.

Receita de treino, igual para todas as variantes (decidido, EA4):

- Entrada de 224×224 normalizada com a média e o desvio do ImageNet.
- Aumentos geométricos em todos os modelos: espelhamento horizontal, espelhamento vertical e giros de 90°, porque tecido não tem orientação. Variação de cor, desfoque, ruído e JPEG só entram nos modelos com aumentação.
- AdamW com a taxa de aprendizado escolhida (1e-4 ou 3e-4) e decaimento de peso 1e-4, taxa em cosseno ao longo de 20 épocas, lote de 64 e precisão mista. No teste da etapa 0.5, o lote 64 coube nas três redes (pico reservado de 3,1 GiB na EfficientNet-B0, 3,4 GiB na ResNet-50 e 4,3 GiB na ConvNeXt-Tiny, com erro a partir de 5,25 GiB).
- Sem parada antecipada: usamos o modelo da última época.
- Seeds 42, 43 e 44, que controlam a inicialização da camada final, a ordem dos lotes e os aumentos.

Hardware: treino na GPU RTX 3050 de 6 GB do notebook do Raul. Inferência dos entregáveis e medição de tempo em CPU com 4 threads.

## 8. Componentes de código

```
pathoshift-crc/
├── data/            fora do git: kit, manifestos, imagens e data/derivados/
├── src/
│   ├── config.py
│   ├── dados.py
│   ├── perturbacoes.py
│   ├── preprocessamento.py
│   ├── features.py
│   ├── cnn.py
│   ├── gerar_val_estressada.py
│   ├── treinar.py
│   ├── prever.py
│   ├── avaliar.py
│   └── checar_dados.py
├── notebooks/
│   ├── 01_analise_inicial.ipynb
│   ├── 02_resultados.ipynb
│   └── 03_visualizacoes.ipynb
├── notas/           arquitetura.md, planejamento.md e figuras/
├── modelos/         fora do git, com modelos/demo/ do treino de demonstração (D17)
├── cache/           fora do git
├── resultados/
├── relatorio/
├── README.md
├── requirements.txt
└── requirements-extras.txt   só para as visualizações da apresentação (D17)
```

| Arquivo | O que faz | Entrada | Saída |
|---|---|---|---|
| config.py | Caminhos, lista de classes, seeds, intensidades da validação estressada, faixas da aumentação, receita da CNN e configuração de cada modelo | Nada | Constantes |
| dados.py | Lê os manifestos e o labels.csv. ler_robustez lê do robustness.csv só o id, a imagem de origem e o defeito, sem a coluna label. Abre a imagem com o Pillow como RGB uint8 | Caminhos | Tabelas e arrays |
| perturbacoes.py | Os 4 defeitos e aplicar(imagem, tipo, parametros, seed), com os parâmetros no formato do manifesto | Imagem uint8 e parâmetros | Imagem uint8 |
| testar_perturbacoes.py | Testes simples das perturbações: determinismo, identidade e formato da saída | Algumas imagens da validação | Mensagens de ok |
| figura_perturbacoes.py | Três imagens da validação com os quatro defeitos nos parâmetros da robustez | validation.csv | resultados/figuras/exemplos_perturbacoes.png |
| preprocessamento.py | As técnicas A e B, preparar_imagem(img, defeito, preproc) e sortear_defeito(gerador, chance), o sorteio da aumentação, com chance de 50% no M3 e no M4 e de 1 nas cópias do M5. O alongamento é aplicado como tabela de 256 níveis, com o mesmo resultado da conta pixel a pixel | Imagem uint8 | Imagem uint8 |
| testar_preprocessamento.py | Testes simples do pré-processamento: formato da saída, determinismo, ordem das etapas e imagens de uma cor só. Testes do sorteio da aumentação: repetição com a mesma seed, proporções e faixas, e todas com defeito quando a chance é 1 | Algumas imagens da validação | Mensagens de ok |
| features.py | Família A: extrair_features(img), o cálculo em lote com cache e o classificador (padronização e regressão logística). No M3 e no M4, calcula só o treino com os defeitos sorteados. No M5, só as cópias com defeito, e junta com o treino limpo do cache. Com robustez, depois do congelamento, só as 2.250 linhas do robustness.csv, uma vez por pré-processamento | Imagem | Vetor de números |
| escolher_c.py | Treina a regressão logística do A-M1 com C = 0,1, 1 e 10 e junta o F1 na validação limpa. Não escolhe nada | Features do cache | resultados/A-M1_escolha/ |
| cnn.py | Família B: Dataset do PyTorch (com o sorteio da aumentação no M3 e no M4, e as cópias com defeito do M5), criação da CNN, laço de treino com precisão mista e predição | Imagens e configuração | Pesos e probabilidades |
| gerar_val_estressada.py | Escreve a lista da validação estressada | validation.csv e config.py | data/derivados/val_estressada.csv |
| treinar.py | Treina um modelo de qualquer família e mede o tempo de treino | Família, modelo e seed | Pesos em modelos/ e tempo |
| prever.py | Prevê a validação limpa, a estressada ou, depois do congelamento, a robustez, e escreve o CSV no formato do contrato. Na robustez, confere o CSV no avaliador oficial e calcula a queda no total e por tipo de defeito. Roda em CPU quando não há GPU | Modelo e manifesto | predictions_*.csv e metricas_robustness.csv |
| rodar_treinos.py | Roda em sequência o treino, a validação limpa e a estressada de vários modelos da família B nas 3 seeds, retomando de onde parou, e junta os resumos | Modelos | Os arquivos de treinar.py, prever.py e avaliar.py |
| rodar_robustez.py | Depois do congelamento, roda a robustez oficial uma vez em cada modelo e seed do D16 e monta a tabela | Nada | Os arquivos de features.py, prever.py e avaliar.py |
| gerar_entrega.py | Gera os entregáveis do modelo final em CPU com 4 threads e a GPU escondida, confere no avaliador, mede o tempo de cada manifesto e compara com as predições da GPU | Modelo e seed | resultados/final/ |
| avaliar.py | Chama o avaliador oficial. Calcula métricas em Python na validação estressada e confere as métricas em Python contra o avaliador na validação limpa. Monta a tabela do M1 contra as variantes do M2, a do M1, da variante do D13, do M3 e do M4, e a do M1, do M4 e do M5, em cada família. Monta a tabela da robustez oficial de todos os modelos | Predições | metricas_*.json, metricas_val_estressada.csv, resumo_val_estressada.md, comparacao_M2_<família>.md, comparacao_M3_M4_<família>.md, comparacao_M5_<família>.md e robustez_oficial.md |
| bootstrap.py | Bootstrap pareado do planejamento (seção 5): 1.000 reamostragens das 2.250 imagens da validação com seed 42, as mesmas para os dois modelos e para as 12 condições. Na família B, intervalo com a seed 42 e direção nas 3 seeds. Um grupo de comparações para o M2, outro para o M3 e o M4 e outro para o M5 | Predições já gravadas | resultados/bootstrap_M2.md, resultados/bootstrap_M3_M4.md e resultados/bootstrap_M5.md |
| checar_dados.py | Já existe. Confere manifestos, caminhos e uma amostra de imagens | Manifestos | resultados/checagem_dados.txt |
| 01_analise_inicial.ipynb | Classes, exemplos, cor e foco | Dados | Figuras, e resultados/numeros_notebook01.csv com a cor e o foco por classe citados no relatório |
| 02_resultados.ipynb | Lê os resultados e monta as tabelas e figuras do relatório, como recomenda o EA16: não treina nem prevê nada. Nas figuras de imagens, mostra cada imagem com o preparar_imagem, como o modelo viu | resultados/, manifestos e as imagens das figuras | 2 tabelas e 7 figuras em resultados/figuras/, e resultados/numeros_notebook02.csv com as contagens e as confianças citadas no relatório, com modelo, seed e condição |
| visualizacoes.py | Só para a apresentação (D17): penúltima camada (1.280 valores), Grad-CAM na última camada convolucional com ganchos do PyTorch, rede com os pesos embaralhados para o teste de sanidade e ativações de alguns blocos. Usa o mesmo PatchDataset da predição | Pesos já treinados e imagens | Arrays |
| treino_demo.py | Só para a apresentação (D17): treina de novo o B-M1 seed 42 com a mesma receita, grava os pesos antes do treino e no fim de cada época, e compara com o treino original. Não entra nos resultados | Nada | modelos/demo/ |
| 03_visualizacoes.ipynb | Só para a apresentação (D17): UMAP da penúltima camada, Grad-CAM, ativações e a animação do treino de demonstração. A seção 5 refaz a viagem e a animação do treino com textos para quem não é da área, no tamanho de um slide 16:9 e com letra de no mínimo 14 pontos | Pesos, manifestos e modelos/demo/ | resultados/figuras/apresentacao/ |
| conferir_relatorio.py | Confere se cada número de relatorio/relatorio.tex aparece em resultados/ (md, txt, json e csv) ou em notas/decisoes.md. O que não bate é procurado nas outras notas, no código e nas saídas dos notebooks, só para mostrar de onde veio. Com --contexto, compara cada célula das tabelas com a mesma linha e coluna da fonte e mostra, para cada decimal do texto, se o modelo citado na frase aparece na linha de onde o número veio | relatorio.tex, resultados/ e notas/ | Lista na tela |

No Windows, o Dataset e o laço de treino ficam em arquivos .py, e os scripts têm `if __name__ == "__main__":`. Com `num_workers` maior que 0, o PyTorch não consegue usar classes definidas dentro de um notebook.

O que fica salvo em disco:

| O que | Onde | Vai para o git? | Observação |
|---|---|---|---|
| Modelos da família A | modelos/A-<modelo>_seed42.joblib | Não | Poucos KB. A seed fica no nome, como na família B, e os resultados ficam em resultados/A-<modelo>/seed42/ |
| Pesos da família B | modelos/B-<modelo>_seed<n>.pt | Não | Cerca de 20 MB (EfficientNet-B0) a 100 MB (ResNet-50). Os do modelo final vão no zip (a confirmar, EA11) |
| Features calculadas | cache/features/ | Não | Um arquivo .npy por conjunto, condição e pré-processamento. Recalculamos se o código mudar |
| Lista da validação estressada | data/derivados/val_estressada.csv | Não | O script gera sempre a mesma lista |
| Predições | resultados/<modelo>/predictions_*.csv | Sim | Na família B, um arquivo por seed |
| Métricas | resultados/<modelo>/metricas_*.json e .csv | Sim | |
| Log | resultados/log_experimentos.md | Sim | Uma linha por experimento: data, quem rodou, máquina, commit, família, modelo, seed, configuração e F1-macro |
| Figuras | resultados/figuras/*.png | Sim | |
| Entregáveis | resultados/final/predictions_validation.csv e predictions_robustness.csv, com as métricas do avaliador e o tempo em CPU (entrega.csv) | Sim | Os dois CSVs também vão na raiz do zip |

Nunca salvamos imagens perturbadas, pré-processadas ou aumentadas. A mesma imagem, com a mesma função, os mesmos parâmetros e a mesma seed, sempre gera o mesmo resultado, então basta gerar na memória. Guardar a validação estressada inteira ocuparia cerca de 4 GB (2.250 imagens × 147 KB × 12 condições), acima dos 3 GiB do ambiente mínimo do enunciado. O zip também não pode levar imagens, e cópias em disco ficam desatualizadas quando o código muda. A única exceção são as poucas imagens que entram nas figuras.

O que vai e o que não vai para o git, lembrando que o repositório é público:

| Vai para o git | Fica fora |
|---|---|
| src/, notebooks/, notas/, resultados/, relatorio/ (fontes .tex, figuras e o PDF compilado), README.md, requirements.txt, .gitignore | data/, docs/, referencias/, modelos/, cache/, .venv/, *.zip e arquivos auxiliares do LaTeX |

Nada do material do professor vai para o repositório: kit, manifestos, enunciado e slides ficam fora.

Ambiente: Python 3.12, Node 18 ou superior para o avaliador, e as versões fixadas no requirements.txt (entre elas numpy 2.5.5, pandas 3.1.1, pillow 13.0.0, opencv-python 5.1.0.95, scikit-image 0.26.0, scikit-learn 1.9.1, torch e torchvision). O treino da família B usa a versão do PyTorch com CUDA no notebook do Raul. As visualizações da apresentação (D17) usam também umap-learn e plotly, no requirements-extras.txt, fora da instalação mínima. Para reproduzir a inferência, basta a versão só de CPU, e o README traz as duas instruções. Os resultados finais saem do notebook do Raul, cujo hardware vai no README e no relatório (EA12).

## 9. Regras anti-vazamento

- Treinamos só com o train.csv.
- Os rótulos de treino vêm só do labels.csv. image_id, nome de arquivo e caminho nunca viram feature nem rótulo: o prefixo do id e a pasta do caminho trazem a classe.
- Toda escolha acontece na validação limpa e na estressada: features, classificador, arquitetura, hiperparâmetros, técnicas, intensidades e modelo final.
- A robustez roda depois do commit de congelamento, uma vez por modelo e seed, e nada muda por causa dela. Só corrigimos bug que não mexe no modelo, como formato do CSV ou erro de execução.
- O StandardScaler e qualquer referência do pré-processamento, como uma cor alvo, são calculados só com o treino.
- A aumentação sorteia em faixas e nunca usa os valores exatos do robustness.csv.
- Na família B, todas as variantes usam a mesma receita e o modelo da última época. Nenhuma escolhe a própria época pela validação.
- Os pesos do ImageNet são o único conhecimento externo, e o enunciado permite modelos pré-treinados executados localmente e declarados. Não usamos outro dado externo, rótulo adicional nem serviço remoto.
- Dentro de cada família, todos os modelos usam o mesmo classificador (ou a mesma receita), os mesmos hiperparâmetros e as mesmas seeds.

## 10. Diagrama do fluxo

Imagem gerada a partir deste código: notas/figuras/arquitetura.png.

```mermaid
flowchart TB
    TR["train.csv e labels.csv<br/>9.000 imagens"]
    VL["validation.csv<br/>2.250 imagens"]
    VE["val_estressada.csv (nossa)<br/>12 condições × 2.250"]
    RB["robustness.csv (professor)<br/>1 defeito por imagem"]

    subgraph TREINO["Treino de cada modelo"]
        direction LR
        L1["Ler imagem<br/>RGB uint8"] --> D1["Defeito sorteado<br/>só M3, M4 e M5"]
        D1 --> P1["Pré-processamento<br/>só M2, M4 e M5"]
        P1 --> R1["Representação<br/>A: features e padronização<br/>B: camadas da CNN"]
        R1 --> C1["Classificador<br/>A: clássico, seed 42<br/>B: camada final, 3 seeds"]
        C1 --> MOD[("modelos/")]
    end

    subgraph AVAL["Avaliação de cada modelo"]
        direction LR
        L2["Ler imagem<br/>RGB uint8"] --> D2["Defeito da lista<br/>só estressada<br/>e robustez"]
        D2 --> P2["Pré-processamento<br/>o mesmo do<br/>treino do modelo"]
        P2 --> R2["Mesma<br/>representação"]
        R2 --> PR["Classe e<br/>probabilidade"]
        PR --> CSV["CSV<br/>image_id,<br/>predicted_label,<br/>confidence"]
        CSV --> MET["Métricas<br/>F1-macro, F1 por<br/>classe, matriz"]
    end

    subgraph SELECAO["Escolha do modelo final"]
        direction LR
        ESC["Regra de escolha<br/>validação limpa<br/>e estressada"] --> CONG["Commit de<br/>congelamento"]
    end

    TR --> TREINO
    VL --> AVAL
    VE --> AVAL
    TREINO -- "modelo salvo" --> AVAL
    AVAL -- "números da validação" --> SELECAO
    SELECAO -. "libera, uma vez por modelo" .-> RB
    RB -. "avaliação final" .-> AVAL

    NOTA["Caixas tracejadas: etapas que dependem<br/>do modelo ou do conjunto. O M1 não tem<br/>defeito no treino nem pré-processamento.<br/>A: família clássica. B: família CNN."]
    RB ~~~ NOTA

    classDef opcional stroke-dasharray: 5 5
    class D1,P1,D2,P2 opcional
```

## 11. Além do enunciado

- Os modelos M3, M4 e M5 (aumentação e dobro de dados), nas duas famílias. O enunciado pede ao menos uma proposta de processamento de imagens, que é o M2. Os outros três são comparações extras.
- A comparação entre famílias. O enunciado só pede que a CNN seja comparada com o baseline simples.
- A validação estressada, o bootstrap e as três seeds da família B. O enunciado não pede nenhum deles. Usamos a validação estressada para escolher sem tocar na robustez, e o bootstrap e as seeds para saber se uma diferença entre modelos é maior que o acaso.
