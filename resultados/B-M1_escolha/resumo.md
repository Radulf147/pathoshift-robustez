# B-M1: resumo das 6 combinações

Arquivo gerado por src/escolher_arquitetura.py. Ele só junta os números e não aplica a regra de escolha.

Receita: seed 42, 20 épocas, lote 64, AdamW com decaimento 0,0001, taxa em cosseno, precisão mista, 2 workers no treino e sem parada antecipada. O modelo é o da última época.

## Resultado na validação limpa

| Rede | Taxa | F1-macro na época 20 | Ganho nas últimas 3 épocas (pontos) | Tempo médio de época na GPU (s) | Mediana em CPU (s) |
|---|---|---|---|---|---|
| efficientnet_b0 | 1e-4 | 0,9898 | 0,09 | 42,3 | 54,4 |
| efficientnet_b0 | 3e-4 | 0,9898 | 0,09 | 41,9 | 54,4 |
| resnet50 | 1e-4 | 0,9902 | -0,00 | 70,1 | 174,9 |
| resnet50 | 3e-4 | 0,9916 | 0,09 | 70,1 | 174,9 |
| convnext_tiny | 1e-4 | 0,9893 | 0,00 | 77,8 | 164,8 |
| convnext_tiny | 3e-4 | 0,9911 | -0,13 | 77,5 | 164,8 |

O ganho é o F1-macro da época 20 menos o da época 17, e 1 ponto vale 0,01. O tempo de época soma o treino e a predição da validação.

## F1 por classe na época 20

| Rede | Taxa | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|---|
| efficientnet_b0 | 1e-4 | 0,9960 | 0,9960 | 0,9900 | 0,9980 | 0,9859 | 0,9940 | 0,9900 | 0,9764 | 0,9820 |
| efficientnet_b0 | 3e-4 | 0,9980 | 1,0000 | 0,9880 | 1,0000 | 0,9819 | 0,9940 | 0,9920 | 0,9686 | 0,9860 |
| resnet50 | 1e-4 | 0,9980 | 0,9980 | 0,9861 | 1,0000 | 0,9879 | 0,9920 | 0,9899 | 0,9764 | 0,9839 |
| resnet50 | 3e-4 | 1,0000 | 1,0000 | 0,9860 | 1,0000 | 0,9960 | 0,9860 | 0,9960 | 0,9722 | 0,9880 |
| convnext_tiny | 1e-4 | 0,9960 | 0,9980 | 0,9821 | 1,0000 | 0,9900 | 0,9860 | 0,9940 | 0,9701 | 0,9880 |
| convnext_tiny | 3e-4 | 0,9960 | 0,9980 | 0,9900 | 1,0000 | 0,9940 | 0,9899 | 0,9940 | 0,9702 | 0,9880 |

## Tempo em CPU

Tempo para prever o validation.csv inteiro com 4 threads e a GPU escondida, contando a leitura das imagens, mas não a abertura do modelo. Usei os pesos da taxa 1e-4, porque o tempo depende da rede e não da taxa.

| Rede | Medida 1 (s) | Medida 2 (s) | Medida 3 (s) | Mediana (s) |
|---|---|---|---|---|
| efficientnet_b0 | 53,4 | 57,9 | 54,4 | 54,4 |
| resnet50 | 174,9 | 175,7 | 174,4 | 174,9 |
| convnext_tiny | 164,8 | 164,2 | 166,2 | 164,8 |

## Escolha

Ficou a EfficientNet-B0 com taxa 1e-4 e 20 épocas. A aplicação da regra e os motivos estão em notas/decisoes.md, D7 (arquitetura e épocas) e D8 (taxa).
