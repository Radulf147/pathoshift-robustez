# Planejamento

Documento de trabalho do grupo. A arquitetura do sistema está em notas/arquitetura.md, e a explicação completa, para leitura, está em planejamento.docx. Os códigos EAn apontam para as decisões em aberto da seção 9.

Entrega no Moodle: segunda, 07/12/2026, até 23h59. Apresentação: terça, 08/12/2026. O cronograma do dia a dia fica fora deste arquivo.

## 1. Pergunta de investigação e hipóteses

Pergunta principal: quanto o F1-macro dos nossos classificadores cai sob as quatro perturbações do trabalho (brilho e contraste, JPEG, desfoque e ruído), e um pré-processamento escolhido por nós reduz essa queda sem piorar a validação limpa?

Perguntas complementares:

- Para reduzir a queda, funciona melhor pré-processar a imagem ou treinar com aumentação?
- O pré-processamento ajuda mais o classificador clássico ou a CNN?

Hipóteses:

- H1. Os dois baselines perdem F1-macro sob as quatro perturbações, e a perda depende do tipo de defeito. No classificador clássico, as features de cor devem sofrer mais com brilho e contraste, e as de borda e frequência com desfoque, ruído e JPEG. Na CNN, esperamos queda forte com ruído e desfoque. O conjunto de origem também tem atalhos conhecidos: a qualidade do JPEG e a cor variam por classe (Ignatov e Malivenko, 2024). Uma queda grande com JPEG ou com brilho e contraste pode indicar que o modelo usava essas pistas.
- H2. Um pré-processamento escolhido para o defeito que mais prejudica os baselines reduz a queda nesse defeito, com perda pequena ou nula na validação limpa.
- H3. Treinar com defeitos reduz a queda nos tipos de defeito vistos no treino. Na CNN, esperamos que a aumentação supere a normalização no defeito de cor, como encontraram Tellez et al. (2019).
- H4. O pré-processamento ajuda mais o classificador clássico do que a CNN, porque a CNN aprende parte da correção sozinha.

Hipóteses das técnicas A e B, preenchidas na etapa 1.6, depois do diagnóstico e antes de rodar:

| Técnica | Defeito alvo | Efeito esperado | Por quê (com o slide) |
|---|---|---|---|
| A | | | |
| B | | | |

Um resultado negativo bem medido também responde à pergunta, como diz o próprio enunciado.

## 2. Famílias de modelos

| Família | O que é | Papel | Onde treina |
|---|---|---|---|
| A, clássica | Features tiradas dos slides e regressão logística multinomial (decidido, EA1) | Baseline simples exigido pelo enunciado | CPU, em qualquer máquina |
| B, convolucional | CNN pré-treinada no ImageNet com fine-tuning, em PyTorch e torchvision. Candidatas: EfficientNet-B0, ResNet-50 e ConvNeXt-Tiny | Modelo principal do estudo | GPU do notebook do Raul (RTX 3050, 6 GB). Inferência final em CPU |

Usamos as duas porque o enunciado pede um "classificador simples" como baseline (seção 11.3) e permite redes neurais e modelos pré-treinados desde que executados localmente, declarados e comparados com esse baseline (seção 9). Cada família tem as próprias variantes, de M1 a M5 (A-M1 a A-M5 e B-M1 a B-M5). Dentro de uma família, só o pré-processamento ou a aumentação mudam.

Usamos PyTorch em vez de Keras porque, desde a versão 2.11, o TensorFlow não usa GPU no Windows nativo, só pelo WSL2. Com PyTorch, a GPU funciona direto no Windows.

A receita de treino da família B está na arquitetura, seção 7 (decidida, EA4).

Cada decisão tomada, com as opções, o critério, a evidência e o motivo, fica registrada em notas/decisoes.md. Toda decisão nova entra lá no mesmo dia.

## 3. Etapas

A prioridade diz o que é obrigatório. As etapas de prioridade 2 e 3 precisam terminar antes do congelamento (etapa 1.8). O que não estiver pronto até lá fica de fora do trabalho.

### Prioridade 0: base

Etapa 0.1. Imagens no lugar e checagem completa

- Objetivo: confirmar que as 11.250 imagens estão no lugar e no formato esperado.
- Antes: pacote de imagens baixado, .venv criada e Node instalado.
- Passos:
  1. Descompactar o pacote em data/ de forma que os image_path dos manifestos resolvam a partir da pasta NCT-CRC-HE-100K-NONORM.
  2. Ajustar o checar_dados.py para imprimir caminhos relativos e fazer a amostra de 20 imagens.
  3. Rodar e salvar a saída.
  4. Conferir `node --version`.
- Produz: resultados/checagem_dados.txt atualizado.
- Pronto quando: os 11.250 caminhos existem, a amostra mostra 224×224 RGB uint8 e o Node está na versão 18 ou superior.
- Atende: reprodutibilidade (rubrica, 2,5 pontos) e o começo da análise inicial.

Etapa 0.2. Perturbações

- Objetivo: implementar os quatro defeitos como estão na arquitetura, seção 5.
- Antes: 0.1.
- Passos:
  1. Escrever src/perturbacoes.py.
  2. Testar o determinismo: aplicar a mesma linha duas vezes e comparar os arrays.
  3. Gerar a figura com 3 imagens de validação de classes diferentes, cada uma original e com os quatro defeitos nos parâmetros do robustness.csv. A figura não calcula nenhuma métrica.
  4. Olhar a figura e anotar se cada defeito parece moderado.
- Produz: src/perturbacoes.py e resultados/figuras/exemplos_perturbacoes.png.
- Pronto quando: as duas aplicações dão arrays idênticos e a figura mostra defeitos visíveis que não destroem o tecido.
- Atende: teste de robustez. A figura também entra na análise inicial do relatório.

Etapa 0.3. Pergunta ao professor (opcional, EA9)

- Objetivo: saber se existe uma definição oficial das perturbações.
- Antes: nada.
- Passos: mandar a mensagem pelo fórum do Moodle ou por e-mail.
- Produz: a resposta, se vier.
- Pronto quando: a mensagem foi enviada. Não bloqueia nada. Se ele mandar outra definição, trocamos as funções e rodamos de novo o que depende delas.
- Atende: justificativa do protocolo de robustez.

Etapa 0.4. Arquivos de apoio

- Objetivo: deixar o projeto pronto para registrar decisões e experimentos.
- Antes: nada.
- Passos:
  1. Criar resultados/log_experimentos.md com o cabeçalho: data, quem rodou, máquina, commit, família, modelo, seed, configuração, F1-macro limpo, F1-macro estressado médio e observação.
  2. Commit de notas/ e do log.
- Produz: notas/ e resultados/log_experimentos.md no repositório.
- Pronto quando: os arquivos estão no GitHub.
- Atende: registro de seeds, versões e configurações (seção 3 do enunciado).

Etapa 0.5. Ambiente da GPU

- Objetivo: treinar a CNN na RTX 3050 do notebook do Raul sem quebrar a reprodução em CPU.
- Antes: 0.1.
- Passos:
  1. Atualizar o driver da NVIDIA.
  2. Na .venv, instalar torch e torchvision com CUDA, usando o comando do seletor em pytorch.org.
  3. Conferir `torch.cuda.is_available()` e o nome da GPU, e acompanhar a memória com `nvidia-smi`.
  4. No código, usar a GPU quando existir e a CPU quando não existir, e carregar pesos salvos com `map_location`.
  5. Colocar o Dataset e o laço de treino em arquivos .py dentro de src/. No Windows, `num_workers` maior que 0 trava ou falha com classes definidas dentro do notebook, e os scripts precisam de `if __name__ == "__main__":`.
  6. Treinar com o notebook ligado na tomada e no modo de desempenho do Windows.
  7. Fixar as versões de torch e torchvision no requirements.txt. O README traz duas instruções de instalação: só CPU, para reproduzir no ambiente mínimo, e com CUDA, para treinar.
- Produz: ambiente funcionando e um teste de uma época.
- Pronto quando: uma época da EfficientNet-B0 roda na GPU, e os pesos salvos dela preveem a validação na CPU.
- Atende: seção 11.4 (GPU opcional e nunca requisito para a inferência).

### Prioridade 1: obrigatório

Etapa 1.1. Análise inicial dos dados

- Objetivo: distribuição de classes, dimensões, exemplos representativos e inspeção de cor e qualidade, como pede o enunciado.
- Antes: 0.1.
- Passos:
  1. Tabela de classes por conjunto, tirada da checagem.
  2. Grade com 4 exemplos por classe.
  3. Média e desvio de R, G e B por classe, e histograma médio de cada canal por classe (Fundamentos p. 32 a 36).
  4. Medida de foco por imagem, a variância do laplaciano, por classe. O laplaciano está em Filtros no Espaço p. 56 e 57. Usar a variância dele como medida de foco é escolha nossa.
  5. Fração de pixels claros por imagem com o limiar de Otsu (Segmentação p. 13 a 15), por classe.
  6. Um comentário de 1 a 3 frases por figura.
- Produz: notebooks/01_analise_inicial.ipynb executado, exemplos_por_classe.png, cor_por_classe.png e foco_por_classe.png.
- Pronto quando: o notebook roda de ponta a ponta e toda figura tem comentário.
- Atende: "Análise inicial dos dados" e a seção de dados e partições do relatório.

Etapa 1.2. Família A: features e baseline simples (A-M1)

- Objetivo: o classificador simples exigido, reproduzível e com probabilidades.
- Antes: 0.1.
- Passos:
  1. Implementar dados.py e features.py.
  2. Calcular as features do treino e da validação limpa e guardar no cache.
  3. Escolher o C da regressão logística entre 0,1, 1 e 10 pelo F1-macro na validação limpa (EA1).
  4. Fixar o C para toda a família A.
  5. Treinar o A-M1, gerar o predictions_validation.csv dele e rodar o avaliador oficial.
  6. Registrar no log, com o tempo de treino.
- Produz: modelos/A-M1.joblib, resultados/A-M1/ e a linha no log.
- Pronto quando: o avaliador aceita o CSV (código de saída 0) e o F1-macro está no log.
- Atende: "Baseline reproduzível" e o contrato dos CSVs (seção 11.2 do enunciado).

Etapa 1.3. Família B: arquitetura e baseline convolucional (B-M1)

- Objetivo: escolher a CNN e treinar o baseline da família B.
- Antes: 0.5 e EA4 decidida.
- Passos:
  1. Implementar src/cnn.py (Dataset, criação do modelo, treino e predição) com a receita da arquitetura, seção 7.
  2. Treinar o B-M1 com EfficientNet-B0, ResNet-50 e ConvNeXt-Tiny e com as taxas 1e-4 e 3e-4, todos com a seed 42 e 20 épocas (seis treinos), guardando o F1-macro na validação limpa a cada época.
  3. Anotar o F1-macro de cada combinação na validação limpa, na última época.
  4. Medir, em CPU com 4 threads, o tempo para prever o manifesto de validação inteiro, contando a leitura das imagens. Eliminar quem passar de 5 minutos, para sobrar margem até os 10 do enunciado.
  5. Escolher a combinação de maior F1-macro entre as arquiteturas que passaram. Se a diferença de F1-macro entre a melhor combinação e a melhor combinação com a EfficientNet-B0 for menor que 0,5 ponto, fica a EfficientNet-B0, que é a mais leve e deixa o resto dos treinos cabendo no prazo. Se o F1 dela ainda subir mais de 0,5 ponto nas últimas 3 épocas, passar todos os treinos para 30 épocas e treinar a escolhida de novo.
  6. Congelar a receita e treinar a escolhida com as seeds 43 e 44.
  7. Registrar tudo no log, com o tempo de treino de cada uma.
- Produz: modelos/B-M1_seed42.pt, seed43 e seed44, resultados/B-M1/ e a escolha da arquitetura no log.
- Pronto quando: a arquitetura está escolhida e o B-M1 tem três seeds no log.
- Atende: comparação de redes neurais com o baseline do grupo (seções 9 e 11.3) e limite de inferência (seção 11.4).

Etapa 1.4. Validação estressada

- Objetivo: ter onde medir os defeitos sem tocar na robustez.
- Antes: 0.2 e EA2 decidida.
- Passos:
  1. gerar_val_estressada.py escreve as 27.000 linhas (12 condições × 2.250 imagens). As seeds do ruído saem de np.random.default_rng(42).
  2. Escrever em avaliar.py as métricas em Python: F1-macro, F1 por classe e matriz de confusão, com o rótulo vindo do labels.csv pelo source_image_id.
  3. Conferir essas métricas contra o avaliador oficial na validação limpa.
- Produz: data/derivados/val_estressada.csv (fora do git) e src/avaliar.py.
- Pronto quando: o F1-macro em Python bate com o do avaliador até a quarta casa decimal.
- Atende: o protocolo da seção 11.2, que proíbe escolher com a robustez.

Etapa 1.5. Diagnóstico dos baselines

- Objetivo: saber qual defeito mais derruba cada baseline e quais classes mais sofrem.
- Antes: 1.2, 1.3 e 1.4.
- Passos:
  1. Prever o A-M1 e as três seeds do B-M1 nas 12 condições.
  2. Tabela de F1-macro por condição e a queda em relação à validação limpa, por família.
  3. Gráfico de F1-macro por intensidade, com uma linha por tipo de defeito, um painel por família.
  4. Matriz de confusão da intensidade forte de cada tipo.
  5. F1 por classe em cada tipo de defeito.
  6. Implementar o bootstrap pareado (seção 5).
- Produz: metricas_val_estressada.csv de cada baseline, queda_por_defeito.png e as matrizes.
- Pronto quando: conseguimos ordenar os quatro defeitos pelo dano em cada família e listar as classes mais afetadas.
- Atende: robustez e análise de erros. É daqui que sai a hipótese.

Etapa 1.6. Escolha das técnicas A e B

- Objetivo: escolher o pré-processamento pelo diagnóstico e pelos slides, com a previsão escrita antes de rodar.
- Antes: 1.5.
- Passos:
  1. A mira o defeito com a maior queda média entre os dois baselines. B mira o segundo.
  2. Escolher na tabela de candidatas (EA3).
  3. Preencher a tabela de hipóteses da seção 1.
  4. Commit "hipóteses registradas" antes do primeiro treino do M2.
- Produz: hipóteses no planejamento, com o commit.
- Pronto quando: o commit das hipóteses vem antes de qualquer resultado do M2.
- Atende: "pergunta simples e mensurável" e "coerência entre hipótese, implementação e resultados" (rubrica, 2,5 pontos).

Etapa 1.7. Pré-processamento com ablação nas duas famílias (M2a, M2b e M2ab)

- Objetivo: medir o efeito de A, de B e das duas juntas.
- Antes: 1.6.
- Passos:
  1. Implementar A e B em preprocessamento.py. Qualquer valor de referência sai só do treino.
  2. Família A: retreinar as três variantes com o mesmo classificador e os mesmos hiperparâmetros do A-M1.
  3. Família B: treinar as três variantes com a mesma receita e a mesma arquitetura do B-M1, cada uma com as seeds 42, 43 e 44.
  4. Medir na validação limpa (avaliador) e nas 12 condições (Python).
  5. Bootstrap pareado contra o M1 da mesma família.
  6. Registrar no log.
- Produz: modelos e resultados das seis variantes e a tabela de ablação por família.
- Pronto quando: as variantes têm no log o F1-macro limpo, o F1-macro estressado médio e o intervalo de 95% contra o M1 da família.
- Atende: proposta de processamento, comparação controlada e ablação (rubrica, 2,5 e 2,0 pontos).

Etapa 1.8. Congelamento e robustez oficial

- Objetivo: escolher o modelo final pela regra da seção 4 e rodar a robustez uma vez.
- Antes: 1.7 e, se entrarem, 2.1, 2.2 e 3.1.
- Passos:
  1. Aplicar a regra de escolha com os números da validação.
  2. Escrever no log o modelo final, o motivo e a lista de modelos e seeds que vão para a robustez (EA6).
  3. Commit "congelamento" e anotar o hash.
  4. Medir o tempo de inferência do modelo final em CPU, com 4 threads, nos dois manifestos.
  5. Rodar a robustez uma vez para cada modelo e seed da lista.
  6. Gerar os entregáveis em resultados/final/ com o modelo final da seed 42, em CPU.
  7. Calcular a queda de F1-macro entre validação e robustez, no total e por tipo de defeito.
  8. Commit dos resultados.
- Produz: resultados/final/predictions_validation.csv, resultados/final/predictions_robustness.csv, as métricas e o tempo de inferência.
- Pronto quando: o avaliador aceita os dois CSVs finais e o commit de congelamento é anterior ao primeiro uso da robustez.
- Atende: seção 11.2 (resultado principal e queda de F1-macro) e seção 11.4 (inferência em até 10 minutos).

Etapa 1.9. Análise de erros

- Objetivo: exemplos visuais de acertos e falhas, com interpretação.
- Antes: 1.8.
- Passos:
  1. Grade de acertos e erros do modelo final por classe, com a confidence.
  2. Pares mais confundidos na validação limpa e na robustez. Esperamos MUS com STR, NORM com TUM e DEB com TUM ou MUC.
  3. Erros por tipo de defeito, nas duas famílias.
  4. Casos em que o pré-processamento corrigiu um erro do M1 e casos em que criou um erro novo.
  5. Erros com confidence alta.
- Produz: figuras erros_*.png e um texto curto por figura.
- Pronto quando: toda figura tem uma interpretação de 2 a 4 frases ligada a uma causa plausível.
- Atende: "Análise de erros" e o critério de robustez, erros e limitações (rubrica, 2,0 pontos).

Etapa 1.10. Relatório

- Objetivo: PDF de até 6 páginas no template SIBGRAPI, com todas as seções obrigatórias.
- Antes: 1.9.
- Passos:
  1. Ajustar o template: `\finaltrue`, `\usepackage[utf8]{inputenc}` e `\usepackage[brazil]{babel}`.
  2. Escrever seguindo o mapeamento da seção 7.
  3. Conferir o limite de páginas sem diminuir a fonte.
  4. Conferir cada número do texto contra os arquivos de resultados.
- Produz: relatorio/*.tex e o PDF.
- Pronto quando: tem no máximo 6 páginas sem contar referências e apêndice, todas as seções e nenhum número divergente.
- Atende: relatório (rubrica, 1,0 ponto) e o conteúdo dos outros critérios.

Etapa 1.11. Pacote e reprodução

- Objetivo: um zip entregável e reproduzível em CPU.
- Antes: 1.8 e 1.10.
- Passos:
  1. README com dependências (instalação só CPU e com CUDA), comandos na ordem, seeds, configuração final, hardware, tempo de treino e tempo de inferência.
  2. Testar o requirements.txt numa venv limpa, só com CPU.
  3. Clonar o repositório numa pasta nova e conferir que os pesos do modelo final, carregados em CPU, geram os mesmos CSVs finais.
  4. Executar o 02_resultados.ipynb de ponta a ponta.
  5. Montar o zip com código, README, requirements.txt, o PDF, os dois CSVs e os pesos do modelo final (EA11), sem imagens.
  6. Validar os dois CSVs com o avaliador uma última vez.
- Pronto quando: o zip passa nessa lista.
- Atende: seções 8 e 11.4 do enunciado e reprodutibilidade (rubrica, 2,5 pontos).

Etapa 1.12. Apresentação

- Objetivo: apresentação breve, com todos os integrantes. Cada um responde ao menos uma pergunta.
- Antes: 1.8 e 1.9.
- Passos: slides curtos (problema, pergunta, protocolo, resultados, erros e limitações), ensaio com tempo marcado e uma rodada de perguntas entre nós sobre as decisões deste arquivo e da arquitetura.
- Produz: os slides.
- Pronto quando: cada integrante explica sem consulta a pergunta, o protocolo e o resultado principal.
- Atende: defesa individual (rubrica, parte de 1,0 ponto).

### Prioridade 2: fortalece o trabalho

Etapa 2.1. Aumentação (A-M3 e B-M3)

- Objetivo: medir o efeito de treinar com defeitos.
- Antes: 1.2, 1.3, 1.4 e EA7 decidida.
- Passos:
  1. Família A: sortear uma vez, com np.random.default_rng(42), quais imagens recebem defeito (50%), o tipo e os parâmetros; calcular as features e treinar.
  2. Família B: sortear o defeito a cada época, com gerador semeado, e treinar com as três seeds.
  3. Medir como os outros modelos e fazer o bootstrap contra o M1 da família.
- Produz: modelos e resultados do A-M3 e do B-M3.
- Pronto quando: os dois estão no log, com intervalo contra o M1 da família.
- Atende: pergunta complementar e a seção "Além do enunciado".

Etapa 2.2. Pré-processamento e aumentação (A-M4 e B-M4)

- Objetivo: ver se pré-processamento e aumentação se somam.
- Antes: 1.7 e 2.1.
- Passos: a mesma aumentação do M3 com a variante do M2 de maior F1-macro médio na validação estressada, dentro de cada família (EA7). Treinar e medir como os outros.
- Produz: modelos e resultados do A-M4 e do B-M4.
- Pronto quando: os dois estão no log, com intervalo contra o M1 da família.
- Atende: pergunta complementar e a seção "Além do enunciado".

### Prioridade 3: só se sobrar tempo

Etapa 3.1. Dobro de dados (A-M5 e B-M5)

- Objetivo: ver se mais exemplos ajudam, mesmo sem tecido novo.
- Antes: 2.2.
- Passos: montar 18.000 imagens, cada uma das 9.000 limpa e mais uma cópia com defeito sorteado, com o mesmo pré-processamento do M4. Treinar e medir como os outros.
- Produz: modelos e resultados do A-M5 e do B-M5.
- Pronto quando: os dois estão no log, com intervalo contra o M4 da família.
- Atende: a seção "Além do enunciado".

Prazo de corte para as prioridades 2 e 3: antes do congelamento, em data combinada pelo grupo (EA8).

## 4. Regra de escolha e momento da robustez

A regra fica fixada antes de rodar qualquer variante:

1. Disputam a vaga todas as variantes das duas famílias prontas até o corte. São elegíveis as que têm F1-macro na validação limpa no máximo 1 ponto percentual (0,01) abaixo do A-M1, o baseline simples exigido. Na família B, usamos a média das três seeds.
2. Entre as elegíveis, o modelo final é o de maior F1-macro médio nas 12 condições da validação estressada (média das seeds na família B), desde que esse valor supere o do A-M1 (a confirmar, EA5).
3. Se o intervalo de 95% da diferença entre os dois melhores contém zero, fica o mais simples: menos componentes e, entre famílias, a clássica (a confirmar, EA5).
4. Se nenhuma elegível supera o A-M1, o modelo final é o A-M1. Isso é um resultado negativo válido e entra assim no relatório.

Os CSVs entregues saem do modelo final com a seed 42, gerados em CPU.

A robustez oficial roda só depois do commit de congelamento da etapa 1.8, uma vez por modelo e seed da lista registrada no log (proposta: todos os modelos e seeds prontos no congelamento, EA6). Depois disso nada muda. Só corrigimos bug que não mexe no modelo.

## 5. Experimentos

| ID | Família | O que muda em relação ao M1 da família | Treino | Seeds | Prioridade |
|---|---|---|---|---|---|
| A-M1 | A | Nada | 9.000 limpas | 42 | 1 |
| A-M2a, A-M2b, A-M2ab | A | Pré-processamento A, B ou os dois | 9.000 limpas | 42 | 1 |
| A-M3 | A | Aumentação estática | 9.000, cerca de 50% com defeito | 42 | 2 |
| A-M4 | A | Aumentação e a melhor variante do A-M2 | Os sorteios do A-M3 | 42 | 2 |
| A-M5 | A | O A-M4 com o dobro de imagens | 18.000 | 42 | 3 |
| B-M1 | B | Nada | 9.000 limpas | 42, 43 e 44 | 1 |
| B-M2a, B-M2b, B-M2ab | B | Pré-processamento A, B ou os dois | 9.000 limpas | 42, 43 e 44 | 1 |
| B-M3 | B | Aumentação sorteada a cada época | 9.000, cerca de 50% com defeito em cada época | 42, 43 e 44 | 2 |
| B-M4 | B | Aumentação e a melhor variante do B-M2 | Igual ao B-M3 | 42, 43 e 44 | 2 |
| B-M5 | B | O B-M4 com o dobro de imagens | 18.000 por época | 42, 43 e 44 | 3 |

Onde medimos: validação limpa, as 12 condições da validação estressada e a robustez. Métricas: F1-macro, F1 por classe, matriz de confusão, acurácia e a diferença para o M1 da família, com intervalo de 95%. A comparação entre famílias (B-M1 contra A-M1) mostra o ganho da CNN sobre o classificador simples.

Bootstrap pareado: sorteamos com reposição 2.250 índices de imagem, 1.000 vezes, com seed 42. Em cada sorteio calculamos o F1-macro dos dois modelos nas mesmas imagens e guardamos a diferença. O intervalo de 95% vai do percentil 2,5 ao 97,5 das diferenças. Para a média das 12 condições usamos os mesmos índices em todas as condições. Na família B, o bootstrap usa as predições da seed 42.

Variação entre treinos: na família B, a diferença entre seeds pode ser do tamanho da diferença entre variantes (Bouthillier et al., 2021). Reportamos média e desvio das três seeds, e só tratamos uma diferença da família B como consistente se o intervalo do bootstrap não contém zero e as três seeds apontam na mesma direção.

Também registramos o tempo de treino de cada modelo (GPU na família B, CPU na família A) e o tempo de inferência do modelo final em CPU com 4 threads.

## 6. Divisão de tarefas

| Integrante | Responsável por | Revisa | Pergunta que precisa saber responder na defesa |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

Sugestão de divisão (a confirmar, EA13): o Raul cuida da família B, porque o notebook dele tem a GPU; outro integrante cuida da família A e da validação estressada; o terceiro cuida da análise inicial, das figuras e da análise de erros. O relatório é de todos.

Combinados do grupo:

- Todos conhecem a arquitetura inteira, porque a defesa é individual.
- Cada etapa tem um responsável e um revisor.
- `git pull` antes de começar e commit com push ao fim de cada sessão, mesmo com trabalho pela metade.
- Ninguém edita o mesmo notebook ao mesmo tempo que outra pessoa.
- Cada experimento vai para o log com quem rodou e em qual máquina.
- Os resultados finais das duas famílias saem do notebook do Raul (EA12).

## 7. Mapeamento do relatório

| Seção do relatório | Conteúdo | De onde sai | Espaço |
|---|---|---|---|
| Objetivo e hipótese | Pergunta, hipóteses H1 a H4 e o problema da variação de coloração entre laboratórios. Sem finalidade clínica | Seção 1 deste arquivo e etapa 1.6 | 0,5 página |
| Dados e partições | PathoShift-CRC, 9 classes, 9.000 e 2.250 imagens, robustez sobre a validação, falta de id de paciente e os atalhos conhecidos do conjunto | resultados/checagem_dados.txt, notebook 01 e CITATION.md | 0,5 página |
| Pré-processamento | Técnicas A e B com os slides, e as perturbações com a nossa implementação | Arquitetura, seção 5, e etapas 1.6 e 1.7 | 0,75 página |
| Baseline e proposta | As duas famílias, features, classificador, CNN escolhida, receita de treino e os modelos M1 a M5. O que veio da etapa anterior | Arquitetura, seções 3, 4, 6 e 7; seção 2 deste arquivo; etapas 1.2 e 1.3 | 0,75 página |
| Protocolo | Conjuntos, validação estressada, regra de escolha, bootstrap, seeds, congelamento, hardware e tempo | Arquitetura, seções 2 e 9; seções 4 e 5 deste arquivo; o log | 0,75 página |
| Resultados | F1-macro na validação limpa, na estressada e na robustez, com intervalos e desvio entre seeds; queda; F1 por classe; matriz de confusão; comparação entre famílias | resultados/ e notebook 02 | 1,5 página |
| Análise de erros | Acertos e erros, pares confundidos, erros por defeito | Etapa 1.9 | 0,75 página |
| Limitações | A lista da seção 8 | Seção 8 deste arquivo | 0,25 página |
| AI-Assisted Engineering | Ferramentas de IA usadas, para quê e como verificamos os resultados | EA14 | 0,25 página |
| Referências | Dataset (CITATION.md), Gonzalez e Woods, slides e os artigos citados | | Fora do limite de 6 páginas |

## 8. Limitações previstas

- As perturbações são sintéticas e não equivalem a imagens de outro laboratório. Como dados externos são proibidos, não medimos uma mudança de domínio real.
- A implementação das perturbações é nossa, porque o kit não a define. Outra implementação daria números um pouco diferentes.
- Validação e robustez usam as mesmas imagens de base, e usamos a validação para decidir. A robustez não é um conjunto independente.
- Escolhemos as intensidades da validação estressada conhecendo os parâmetros públicos do robustness.csv, sem usar nenhum resultado dele.
- Pode haver sobreposição de paciente entre treino e validação. O dataset não identifica o paciente de cada tile, e tiles vizinhos da mesma lâmina são quase gêmeos. A validação tende a sair otimista.
- O conjunto de origem tem atalhos conhecidos: qualidade do JPEG e cor variam por classe (Ignatov e Malivenko, 2024). Um modelo pode acertar por essas pistas, e não pelo tecido.
- Nos modelos com aumentação, os defeitos sorteados cobrem os da validação estressada. A medida estressada sai otimista para M3, M4 e M5, e a robustez oficial fica como a checagem mais independente.
- Na família B, a receita (arquitetura, taxa de aprendizado e número de épocas) foi escolhida no B-M1, que treina só com imagens limpas, e vale para todas as variantes. Isso pode favorecer o B-M1: o M3 e o M4 têm uma tarefa mais difícil e talvez precisassem de mais épocas. O F1 do B-M1 na validação limpa também sai um pouco otimista, porque a receita foi escolhida olhando para ele.
- O treino na GPU não é exatamente determinístico. Retreinar dá números um pouco diferentes. Os CSVs entregues são reproduzíveis porque saem dos pesos salvos, em CPU.
- Na família A, cada modelo usa uma única seed, e o intervalo do bootstrap mede a variação entre imagens, e não entre treinos.
- Os pesos do ImageNet trazem conhecimento de fora do conjunto. O enunciado permite modelos pré-treinados executados localmente e declarados.
- O trabalho não tem finalidade clínica. Desempenho experimental em dados públicos não é validação clínica (seção 10 do enunciado).

## 9. Em aberto

Em ordem de importância. Os primeiros bloqueiam etapas próximas.

EA1. Classificador da família A. Decidido.

- Decidido: regressão logística multinomial sobre as cerca de 64 features da arquitetura, seção 6. Só o C é escolhido na validação limpa, entre 0,1, 1 e 10.
- SVM e boosting ficaram de fora para manter o baseline simples e fácil de explicar.

EA2. Intensidades da validação estressada. Decidido.

- Decidido: três níveis na direção da robustez, cercando os valores do professor sem repeti-los (arquitetura, seção 5), o que dá 12 condições.
- A direção oposta no brilho e contraste ficou de fora, porque a robustez só aplica a direção mais clara. Usar os parâmetros exatos do robustness.csv foi descartado, porque escolher neles equivale a escolher na robustez.

EA3. Técnicas A e B. Decididas na etapa 1.6, depois do diagnóstico.

| Candidata | Defeito alvo | Slides | Efeito esperado | Risco |
|---|---|---|---|---|
| Alongamento linear de contraste por imagem e por canal, entre os percentis 1 e 99 | Brilho e contraste | Fundamentos p. 40 a 42 | Desfaz boa parte de uma mudança linear de brilho e contraste | Não recupera o que foi cortado em 0 ou 1, e ADI e BACK são claras. Perde o brilho absoluto, que ajuda a separar BACK |
| Equalização de histograma no canal V do HSV | Brilho e contraste | Fundamentos p. 7, 38 e 39 | Iguala a distribuição de intensidade entre imagens | Muda as cores relativas e amplifica ruído |
| Filtro de mediana 3×3 | Ruído | Filtros no Espaço p. 11; Restauração p. 11 a 15 | Remove parte do ruído e preserva bordas | Os slides indicam a mediana para ruído impulsivo, e o nosso é gaussiano. Apaga detalhe fino. Piora o desfoque |
| Filtro gaussiano leve em todas as imagens, σ por volta de 0,8 | Ruído e JPEG | Filtros no Espaço p. 26 a 33; Filtros na Frequência p. 36 e 37 | Suaviza ruído e blocos do JPEG e aproxima as imagens limpas das desfocadas | Perde textura e pode piorar as imagens limpas |
| Realce pelo laplaciano | Desfoque | Filtros no Espaço p. 35, 56 e 57 | Recupera bordas | Amplifica ruído e artefatos do JPEG |

- Recomendação inicial, sujeita ao diagnóstico: A = alongamento linear por percentis e B = mediana 3×3. Se o ruído for o pior defeito, o filtro gaussiano tem justificativa mais direta nos slides do que a mediana. No M2ab, o filtro de ruído vem antes do ajuste de contraste, para não amplificar o ruído.

EA4. Receita de treino da família B. Decidido.

- Decidido: a receita da arquitetura, seção 7. A arquitetura, a taxa de aprendizado (1e-4 ou 3e-4) e a confirmação das 20 épocas saem do B-M1 com a seed 42, na validação limpa, em seis treinos. Se a melhor combinação ficar a menos de 0,5 ponto da melhor com a EfficientNet-B0, fica a EfficientNet-B0. Depois a receita fica congelada para todas as variantes e seeds. A validação estressada não entra nessa escolha. Lote 64 confirmado na etapa 0.5 para as três redes. Resultado da etapa 1.3: EfficientNet-B0 com 20 épocas, pela regra de desempate (decisoes.md, D7). Taxa 1e-4 (D8).

EA5. Detalhes da regra de escolha: exigir que o final supere o A-M1 e desempatar pela simplicidade. Antes da etapa 1.8.

- Recomendação: adotar os itens 2 e 3 da seção 4 como estão.

EA6. Quais modelos e seeds vão para a robustez. Antes da etapa 1.8.

- Opção a: só o A-M1, o B-M1 e o final.
- Opção b: todos os modelos e seeds prontos no congelamento, só para reportar.
- Recomendação: opção b, com a lista escrita no log antes de rodar.

EA7. Aumentação. Antes da etapa 2.1.

- Recomendação: 50% de chance de defeito por imagem, tipo sorteado entre os quatro com a mesma chance e as faixas da arquitetura, seção 5. Na família A o sorteio é feito uma vez; na B, a cada época. No M4 e no M5 entra a variante do M2 com maior F1-macro médio na validação estressada, dentro da família.

EA8. Prazo de corte das prioridades 2 e 3.

- Recomendação: pelo menos um dia antes do congelamento, em data combinada pelo grupo.

EA9. Mandar ou não a pergunta ao professor.

- Recomendação: mandar. Não bloqueia nada, e com as referências dos slides a justificativa se sustenta mesmo sem resposta.

EA10. Pontos das perturbações sem referência nos slides: centro do contraste em 0,5, ruído independente por canal, encoder do JPEG e seed com default_rng.

- Recomendação: manter como estão e declarar no relatório.

EA11. Pesos do modelo final no zip.

- Recomendação: incluir. Os pesos da EfficientNet-B0 ou da ResNet-50 ficam muito abaixo do limite de 500 MiB e permitem rodar a inferência sem treinar de novo.

EA12. Hardware dos resultados finais.

- Definido: notebook do Raul, com Intel Core 5 210H (12 threads), 16 GB de RAM, GPU RTX 3050 de 6 GB e Windows 11 25H2. Como o processador tem mais de 4 núcleos, a medição de tempo em CPU limita o PyTorch a 4 threads com torch.set_num_threads(4).

EA13. Divisão de tarefas.

- Preencher a seção 6.

EA14. Texto da declaração de uso de IA no relatório.

- Recomendação: nomear as ferramentas como foram usadas e dizer como verificamos os resultados: avaliador oficial, reprodução do zero e conferência dos números do texto.

EA15. Reaproveitamento da primeira etapa.

- Confirmar se existe algo da etapa anterior para citar (organização, inspeção dos dados ou código).
- Recomendação: se não houver classificador anterior, escrever que os baselines foram feitos do zero e citar só o que de fato foi reaproveitado.

EA16. Divisão entre scripts e notebooks.

- Recomendação: os scripts em src/ fazem todo o processamento e o treino, e o notebook 02 só lê os resultados e monta tabelas e figuras. Isso também evita o problema dos workers do PyTorch no Windows dentro de notebooks.

## 10. Além do enunciado

- Prioridades 2 e 3 (M3, M4 e M5 nas duas famílias). O enunciado pede ao menos uma proposta de processamento de imagens, que é o M2. A comparação com aumentação é extra e, no relatório, fica numa seção própria se couber nas 6 páginas.
- A comparação entre famílias (hipótese H4). O enunciado só pede que a CNN seja comparada com o baseline simples.
- Validação estressada, bootstrap e as três seeds da família B. O enunciado não pede nenhum deles. Usamos para escolher sem tocar na robustez e para saber se uma diferença entre modelos é maior que o acaso.

## Referências citadas

- Ignatov, A.; Malivenko, G. NCT-CRC-HE: Not All Histopathological Datasets Are Equally Useful. arXiv:2409.11546, 2024.
- Tellez, D. et al. Quantifying the effects of data augmentation and stain color normalization in convolutional neural networks for computational pathology. Medical Image Analysis, 2019. arXiv:1902.06543.
- Bouthillier, X. et al. Accounting for Variance in Machine Learning Benchmarks. MLSys, 2021.
- Kather, J. N. et al. Multi-class texture analysis in colorectal cancer histology. Scientific Reports 6, 27988, 2016.
- Grinsztajn, L.; Oyallon, E.; Varoquaux, G. Why do tree-based models still outperform deep learning on typical tabular data? NeurIPS, 2022.

## Histórico de versões

| Versão | Data | O que mudou |
|---|---|---|
| 1 | 28/11/2026 | Primeira versão, montada a partir das decisões do grupo, do enunciado do kit e dos slides |
| 2 | 30/11/2026 | Duas famílias de classificadores (clássica e CNN), GPU do notebook do Raul, PyTorch, receita de treino da CNN, três seeds na família B, regra de escolha unificada, hipóteses H1 a H4. Cronograma retirado, porque o grupo cuida dele por fora |
| 3 | 30/11/2026 | Regressão logística escolhida para a família A. Hardware do notebook registrado |
| 4 | 30/11/2026 | Intensidades da validação estressada e receita da CNN decididas. Arquitetura, taxa de aprendizado e épocas escolhidas no B-M1 |
| 5 | 01/12/2026 | Resultados do teste de ambiente: lote 64 cabe nas três redes. Desempate a favor da EfficientNet-B0 abaixo de 0,5 ponto |
