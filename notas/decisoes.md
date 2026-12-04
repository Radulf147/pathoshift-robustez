# Registro de decisões

Cada decisão do trabalho fica aqui, com as opções que comparamos, o critério, a evidência e o motivo. O critério de cada decisão foi fixado antes de vermos o resultado que ela usa, e a data mostra isso. Os detalhes de cada etapa estão em planejamento.md e arquitetura.md.

Nenhuma decisão usa o robustness.csv.

## D1. Classificador da família A

- Data: 30/11/2026.
- Decisão: regressão logística multinomial sobre as cerca de 64 features dos slides. Só a força da regularização C é escolhida na validação limpa, entre 0,1, 1 e 10.
- Opções consideradas: regressão logística, SVM com kernel RBF e boosting (HistGradientBoosting ou XGBoost).
- Motivo: o enunciado pede um classificador simples como baseline. A regressão logística é a mais fácil de explicar, é rápida e já devolve probabilidades. O SVM precisa de uma calibração interna para dar probabilidades, e o boosting decide por limiares, o que pode deixar a previsão instável sob defeito.
- Consequência: por ser linear, ela deve ficar bem abaixo da CNN nas imagens limpas. Isso é esperado para um baseline e não permite dizer que a CNN venceu um baseline forte.

## D2. Intensidades da validação estressada

- Data: 30/11/2026.
- Decisão: 4 tipos de defeito em 3 intensidades, 12 condições, todas na direção da robustez e cercando os valores do professor sem repeti-los.

| Defeito | Fraca | Média | Forte | Robustez oficial |
|---|---|---|---|---|
| Brilho e contraste | b 0,05; c 1,05 | b 0,10; c 1,15 | b 0,20; c 1,30 | b 0,15; c 1,20 |
| JPEG | q 70 | q 50 | q 20 | q 35 |
| Desfoque (σ) | 0,6 | 1,0 | 1,8 | 1,2 |
| Ruído (desvio) | 5 | 10 | 18 | 12 |

- Opções consideradas: acrescentar a direção oposta no brilho e contraste (15 condições) e usar os valores exatos da robustez.
- Motivo: os valores exatos fariam a escolha na validação estressada equivaler a escolher na robustez. A direção oposta ficou de fora porque a robustez só aplica a direção mais clara.

## D3. Receita de treino da família B e como escolhê-la

- Data: 30/11/2026, antes de qualquer treino.
- Decisão: pesos do ImageNet, normalização do ImageNet, flips e giros de 90 graus em todos os modelos, AdamW com decaimento 1e-4, taxa em cosseno, 20 épocas, lote 64, precisão mista, modelo da última época e seeds 42, 43 e 44. A arquitetura e a taxa de aprendizado saem de seis treinos do B-M1 (três redes, taxas 1e-4 e 3e-4, seed 42), pelo F1-macro na validação limpa na última época.
- Regras fixadas antes dos treinos:
  1. Ficam só as redes que preveem a validação inteira em até 5 minutos em CPU com 4 threads.
  2. Fica a combinação de maior F1-macro na época 20.
  3. Se o F1 da escolhida subir mais de 0,5 ponto entre as épocas 17 e 20, todos os treinos passam a 30 épocas.
- Motivo: um só número de épocas e uma só taxa para todos os modelos deixa a comparação entre M1 e M5 justa. Escolher a melhor época de cada modelo pela validação daria uma vantagem diferente a cada um. A validação estressada não entra, para a receita não ser escolhida pensando nos defeitos.
- Consequência: a receita foi ajustada no M1, que só vê imagens limpas. Isso pode favorecer o M1 nas comparações, e o F1 do M1 na validação limpa sai um pouco otimista. Está nas limitações.

## D4. Lote 64

- Data: 01/12/2026.
- Decisão: lote 64 em todas as redes.
- Evidência (teste de ambiente, sem resultado de modelo): pico de memória reservada na GPU de 3,1 GiB na EfficientNet-B0, 3,4 GiB na ResNet-50 e 4,3 GiB na ConvNeXt-Tiny. A RTX 3050 dá erro a partir de 5,25 GiB, com o sysmem fallback desligado.
- Regra que não precisou ser usada: se alguma rede não coubesse com 64, todas passariam a 32.

## D5. Desempate a favor da EfficientNet-B0

- Data: 01/12/2026, antes dos seis treinos.
- Decisão: se a melhor combinação ficar a menos de 0,5 ponto da melhor combinação com a EfficientNet-B0, fica a EfficientNet-B0.
- Motivo: depois da escolha restam cerca de 23 treinos. Com a EfficientNet-B0 eles levam cerca de 8 horas. Com a ResNet-50 ou a ConvNeXt-Tiny, de 15 a 25 horas, o que aperta a entrega de 07/12. Uma diferença menor que 0,5 ponto não justifica o triplo do tempo. É a mesma ideia do desempate pela simplicidade da regra de escolha final.

## D6. Leitura das imagens no treino

- Data: 01/12/2026, antes dos seis treinos.
- Decisão: 2 workers abertos durante todo o treino e nenhum na validação.
- Evidência: com 4 workers reabertos a cada época, a GPU ficou em 53% na EfficientNet-B0, porque no Windows abrir os workers leva cerca de 15 s antes do treino e de novo antes da validação, em toda época. Com o ajuste, a época caiu de 77 s para 41 s e a GPU subiu para 91 a 95%, sobrando pelo menos 4,9 GiB de RAM. A leitura dos .tif não era o gargalo.
- Motivo: o número de workers muda os aumentos sorteados, então foi fixado antes do primeiro treino e vale para todos.

## D7. Arquitetura da família B: EfficientNet-B0

- Data: 01/12/2026.
- Decisão: EfficientNet-B0.
- Opções consideradas: EfficientNet-B0, ResNet-50 e ConvNeXt-Tiny.
- Evidência (B-M1, seed 42, 20 épocas, validação limpa):

| Rede | Taxa | F1-macro na época 20 | Ganho entre as épocas 17 e 20 (pontos) | Época na GPU | Previsão da validação em CPU, mediana de 3 |
|---|---|---|---|---|---|
| EfficientNet-B0 | 1e-4 | 0,9898 | +0,09 | 42 s | 54 s |
| EfficientNet-B0 | 3e-4 | 0,9898 | +0,09 | 42 s | 54 s |
| ResNet-50 | 1e-4 | 0,9902 | 0,00 | 70 s | 175 s |
| ResNet-50 | 3e-4 | 0,9916 | +0,09 | 70 s | 175 s |
| ConvNeXt-Tiny | 1e-4 | 0,9893 | 0 | 77 s | 165 s |
| ConvNeXt-Tiny | 3e-4 | 0,9911 | −0,13 | 77 s | 165 s |

- Como a regra foi aplicada:
  1. Tempo em CPU: as três ficaram abaixo de 5 minutos, nenhuma foi eliminada.
  2. Maior F1-macro: ResNet-50 com taxa 3e-4, 0,9916.
  3. Desempate (D5): a melhor EfficientNet-B0 tem 0,9898, 0,18 ponto abaixo, dentro da margem de 0,5. Fica a EfficientNet-B0.
  4. Convergência: a EfficientNet-B0 ganhou 0,09 ponto entre as épocas 17 e 20, abaixo de 0,5. As 20 épocas continuam.
- Por que não a ResNet-50: a vantagem de 0,18 ponto equivale a cerca de 4 imagens das 2.250 e é menor que a oscilação de uma época para outra na mesma curva. Em troca, ela treina 1,7 vez mais devagar na GPU e prevê 3 vezes mais devagar em CPU.
- Por que não a ConvNeXt-Tiny: ficou abaixo da ResNet-50 e da EfficientNet-B0 na taxa 1e-4 e acima da EfficientNet-B0 por só 0,13 ponto na taxa 3e-4. Com 3e-4 ela ficou instável no começo, caindo para 0,958 na época 5. É a mais lenta das três na GPU e a que tem menos folga de memória.
- Observações:
  - As seis combinações ficaram entre 0,9893 e 0,9916. Na validação limpa, a escolha da rede quase não muda o resultado. As diferenças que importam devem aparecer sob defeito.
  - A previsão em CPU ficou mais lenta que no teste de ambiente (ResNet-50 175 s contra 106 s, ConvNeXt-Tiny 165 s contra 87 s), provavelmente pelo notebook quente depois de 2 horas de treino. Mesmo assim as três passaram.

## D8. Taxa de aprendizado da família B: 1e-4

- Data: 01/12/2026.
- Decisão: 1e-4, confirmada antes do treino das seeds 43 e 44.
- Por que a regra não decidiu: as duas taxas da EfficientNet-B0 terminaram com o mesmo F1-macro, 0,9898.
- Opções consideradas: 1e-4, a taxa mais conservadora, e 3e-4, que tem média 0,13 ponto maior nas últimas 5 épocas.
- Motivo: 0,13 ponto é ruído, do tamanho da oscilação entre épocas. A taxa menor mexe menos nos filtros aprendidos no ImageNet, e um ajuste fino mais agressivo tende a piorar o desempenho em imagens diferentes das do treino, que é o tema do trabalho. A decisão não usa nenhum dado com defeito.

## D9. Força da regularização da família A: C = 10

- Data: 03/12/2026.
- Decisão: C = 10 na regressão logística de todos os modelos da família A.
- Opções consideradas: 0,1, 1 e 10, a grade fixada em D1.
- Evidência (A-M1, 64 features padronizadas com o treino, validação limpa, resultados/A-M1_escolha/):

| C | F1-macro | Iterações até convergir |
|---|---|---|
| 0,1 | 0,8426 | 148 |
| 1 | 0,8686 | 217 |
| 10 | 0,8833 | 419 |

- Como a regra foi aplicada: fica o maior F1-macro na validação limpa, o de C = 10, 1,47 ponto acima de C = 1. A validação estressada não entrou na escolha.
- Consequência: o melhor valor ficou na ponta da grade, então um C maior talvez desse um pouco mais. Não testamos, porque a grade foi fixada antes (D1) e o A-M1 é o baseline simples, não o modelo que estamos otimizando.
- Observação: o treino e a predição usam 1 thread do BLAS. Com as 12 threads padrão, o treino ficou até 60 vezes mais lento neste notebook, e o número de threads mudava um pouco o modelo (com C = 10, 0,8842 com 12 threads e 0,8833 com 1). A escolha seria a mesma nos dois casos.

## D10. Técnicas de pré-processamento A e B (etapas 1.5 e 1.6)

- Data: 03/12/2026, antes de rodar qualquer variante do M2.
- Diagnóstico: queda média dos dois baselines na validação estressada (A-M1 seed 42, B-M1 média de 3 seeds): ruído 37,76; brilho e contraste 22,02; desfoque 18,21; JPEG 6,05 pontos.
- Técnica A, contra o ruído (maior queda): filtro gaussiano com sigma 0,8 em todas as imagens, cv2.GaussianBlur(imagem, (0, 0), 0.8). Base: Restauração, p. 5 e 6, e Filtros no Espaço, p. 26 a 33. A mediana ficou de fora porque os slides a indicam para ruído impulsivo, e o nosso é gaussiano.
- Técnica B, contra brilho e contraste (segunda maior queda): alongamento linear por imagem entre os percentis 1 e 99, calculados com os três canais juntos e aplicados igual nos três, cortando em [0, 255]. Base: Fundamentos, p. 40 a 42. Os mesmos limites nos três canais porque o defeito aplica o mesmo brilho e contraste em todos, e o alongamento por canal mudaria a proporção entre as cores.
- No M2ab, o filtro vem antes do alongamento, para o alongamento não ampliar o ruído.
- Parâmetros fixos (sigma 0,8, percentis 1 e 99), sem ajuste depois de ver resultado.
- Hipóteses, registradas antes de rodar:
  1. A reduz a queda no ruído nas duas famílias, principalmente no ruído forte, com perda pequena na validação limpa: no máximo 1 ponto na família B, mais na família A, que depende de bordas e textura.
  2. B reduz a queda no brilho e contraste, mais na família A, cujas features de cor mudam direto com o brilho.
  3. B pode piorar BACK e ADI, que são quase uniformes e perdem o brilho absoluto.
  4. O efeito de A no desfoque é incerto: pode ajudar, por aproximar as imagens do treino das desfocadas, ou atrapalhar, por somar perda de detalhe.
  5. O pré-processamento ajuda mais a família A do que a B (H4 do planejamento).
- Resultados (etapa 1.7, 04/12/2026; números em resultados/comparacao_M2_A.md e resultados/comparacao_M2_B.md, família B com a média das 3 seeds):
  - H4 do planejamento (hipótese 5 acima): não se confirma nem se refuta, porque depende da medida. Em pontos, o pré-processamento ajuda mais a família A: a queda média diminuiu 16,38 pontos no A-M2ab e 7,47 no B-M2ab, e 11,24 no A-M2a e 7,43 no B-M2a. Em proporção da queda do M1, ajuda mais a B: 55% no A-M2ab e 62% no B-M2ab, e 38% no A-M2a e 61% no B-M2a. A medida não foi fixada antes. As duas vão para o relatório.
  - No M2b, as duas medidas favorecem a família B: a queda diminuiu 4,45 pontos (15%) no A-M2b e 5,03 (42%) no B-M2b.

## D11. Regra de escolha do modelo final (EA5)

- Data: 04/12/2026, antes de rodar o M3 e o M4.
- Decisão: a regra do planejamento, seção 4, como está: elegíveis os modelos com F1 limpo no máximo 1 ponto abaixo do A-M1 (média das seeds na família B); vence o maior F1 estressado médio, desde que supere o A-M1; empate (intervalo de 95% contém zero) fica o mais simples, e entre famílias o clássico; se nenhum supera o A-M1, o final é o A-M1.
- Consequência já conhecida: A-M2b e A-M2ab perdem mais de 1 ponto no limpo de forma consistente e não são elegíveis.

## D12. Configuração da aumentação (EA7)

- Data: 04/12/2026, antes de rodar o M3 e o M4.
- Decisão: cada imagem de treino recebe um defeito com chance de 50%. O tipo é sorteado com a mesma chance entre os quatro, e a intensidade é sorteada de forma uniforme nas faixas: b de -0,20 a 0,20 e c de 0,80 a 1,40; q de 15 a 90, inteiro; sigma de 0,3 a 2,0; desvio do ruído de 2 a 20.
- Família B: novo sorteio a cada época, controlado pela seed. Família A: um sorteio só, com seed 42, porque as features são calculadas uma vez.
- Ordem: defeito sorteado, depois o pré-processamento do modelo, depois a normalização, na mesma função preparar_imagem.
- Limitação: as faixas cobrem as intensidades da validação estressada, que fica otimista para M3 e M4. A robustez oficial é a checagem independente.
- Correção (04/12/2026): a robustez oficial é independente da escolha dos modelos, mas não da aumentação, porque os parâmetros dela (b 0,15, c 1,20, q 35, sigma 1,2 e desvio do ruído 12) também estão dentro destas faixas. A queda pequena do M3 na robustez mostra robustez aos tipos e intensidades de defeito vistos no treino, e não a defeitos novos.

## D13. Variante do M2 usada no M4

- Data: 04/12/2026, antes de rodar o M3 e o M4.
- Família A: A-M2ab, que é melhor que o A-M2a de forma consistente (+3,49 pontos, [+2,70; +4,32]).
- Família B: B-M2a, porque o B-M2ab empata com ele (-0,21, [-0,49; +0,07], seeds em direções diferentes), e no empate fica o mais simples.

## D14. Configuração do M5

- Data: 04/12/2026, antes de rodar o M5.
- Decisão: o M5 é o M4 com o dobro de imagens no treino: as 9.000 imagens limpas mais uma cópia de cada uma com defeito sorteado, 18.000 no total. Todas as cópias recebem defeito, com o tipo e a intensidade sorteados como no D12. Pré-processamento igual ao do M4 da família (D13): A-M2ab na família A e B-M2a na família B. Mesmo C = 10 na família A e mesma receita na família B (20 épocas, que agora têm o dobro de passos).
- Família B: as cópias com defeito são sorteadas de novo a cada época, e as limpas ficam sempre limpas. Família A: um sorteio só, com seed 42.
- Hipóteses, registradas antes de rodar:
  1. O A-M5 recupera parte do F1 limpo perdido pelo A-M4, porque passa a ver todas as imagens limpas, mantendo a robustez.
  2. O B-M5 fica empatado com o B-M4, porque no B-M4 cada imagem já aparece limpa e com defeito ao longo das épocas.
- Limitação: o M5 difere do M4 em duas coisas, o número de imagens e a proporção de defeito (exatamente metade, contra cerca de metade). A comparação não separa as duas.
- Resultados (etapa 3.1, 04/12/2026; números em resultados/bootstrap_M5.md):
  - H1 se confirma: o A-M5 recupera 0,99 ponto no limpo contra o A-M4, [+0,34; +1,69], e melhora 0,68 na estressada, [+0,38; +0,98].
  - H2 se refuta na estressada: o B-M5 é melhor que o B-M4 por +0,38, [+0,18; +0,58], com as três seeds positivas, mas a seed 44 dá só +0,06. No limpo, empate.

## D15. Modelo final

- Data: 04/12/2026, antes de qualquer uso do robustness.csv.
- Decisão: B-M3, pela regra do D11.
- Aplicação: elegíveis A-M1, A-M2a e todos os da família B (A-M2b, A-M2ab, A-M3, A-M4 e A-M5 perdem mais de 1 ponto no limpo contra o A-M1, de forma consistente). Maior F1 estressado médio: B-M5 (0,9860), seguido do B-M3 (0,9845). Supera o A-M1: B-M3 contra A-M1, +40,02 [+39,10; +40,95], consistente.
- Empate entre B-M5 e B-M3: a diferença na estressada é +0,23 ponto, intervalo [+0,08; +0,39] com a seed 42, mas as seeds dão +0,23, +0,26 e -0,04. A regra define empate pelo intervalo, e a seção 5 do planejamento só trata como consistente na família B uma diferença em que o intervalo não contém zero e as três seeds concordam. As duas leituras escolhem modelos diferentes. Adotamos a da seção 5, que já tinha sido usada no D13 ("seeds em direções diferentes"), porque o intervalo mede só a variação entre imagens e não entre treinos, e a vantagem média do B-M5 (0,15 ponto) é menor que o desvio entre as seeds dele (0,16). Com empate, fica o mais simples: B-M3, só aumentação e 9.000 imagens.
- Ressalva: a leitura que escolheria o B-M5 deixaria o pré-processamento do grupo no modelo final, o que seria conveniente para o trabalho; por isso registramos as duas leituras.
- Consequência: o modelo final não usa o pré-processamento do D10. As técnicas continuam como resultado da comparação controlada.
- Limitação: a escolha usou a validação estressada, cujas intensidades estão dentro das faixas da aumentação (D12), o que favorece M3, M4 e M5. A robustez oficial é a checagem independente.
- CSVs de entrega: B-M3 seed 42, gerados em CPU.
- Correção (04/12/2026): a robustez oficial é independente da escolha dos modelos, mas não da aumentação, porque os parâmetros dela estão dentro das faixas do D12. A queda pequena do M3 na robustez mostra robustez aos tipos e intensidades de defeito vistos no treino, e não a defeitos novos.

## D16. Modelos rodados na robustez oficial

- Data: 04/12/2026, antes de qualquer uso do robustness.csv.
- Decisão: todos os modelos prontos no congelamento, uma vez cada, só para relatar: A-M1, A-M2a, A-M2b, A-M2ab, A-M3, A-M4, A-M5 (seed 42) e B-M1, B-M2a, B-M2b, B-M2ab, B-M3, B-M4, B-M5 (seeds 42, 43 e 44). Nenhum resultado da robustez muda modelo, parâmetro ou escolha.

## D17. Visualizações para apresentação

- Data: 04/12/2026. Feitas depois do congelamento, só para ilustrar. Não mudam modelos, escolhas nem resultados.
- O treino de demonstração do item 5 usa a receita e a seed do B-M1 seed 42, salva os pesos de cada época numa pasta separada (modelos/demo/, fora do git) e não entra nos resultados.
- Novas dependências (umap-learn, plotly, pytorch-grad-cam ou ganchos manuais) vão num requirements-extras.txt separado, para não pesar a instalação mínima.
