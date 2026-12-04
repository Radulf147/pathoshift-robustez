# B-M2ab: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9880.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,31 | 4,00 | 24,84 | 9,72 |
| JPEG | 1,09 | 2,01 | 8,17 | 3,76 |
| Desfoque | 0,25 | 1,61 | 8,49 | 3,45 |
| Ruído | 0,21 | 0,98 | 3,79 | 1,66 |
| Média dos 4 | 0,46 | 2,15 | 11,32 | 4,65 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9849 | 0,0012 | 0,31 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9481 | 0,0022 | 4,00 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,7396 | 0,0025 | 24,84 |
| JPEG | fraca | quality=70 | 0,9771 | 0,0018 | 1,09 |
| JPEG | media | quality=50 | 0,9679 | 0,0036 | 2,01 |
| JPEG | forte | quality=20 | 0,9063 | 0,0110 | 8,17 |
| Desfoque | fraca | sigma=0.6 | 0,9855 | 0,0014 | 0,25 |
| Desfoque | media | sigma=1.0 | 0,9719 | 0,0055 | 1,61 |
| Desfoque | forte | sigma=1.8 | 0,9031 | 0,0014 | 8,49 |
| Ruído | fraca | stddev=5 | 0,9860 | 0,0018 | 0,21 |
| Ruído | media | stddev=10 | 0,9783 | 0,0022 | 0,98 |
| Ruído | forte | stddev=18 | 0,9501 | 0,0007 | 3,79 |
| Média das 12 |  |  | 0,9416 | 0,0018 | 4,65 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9871 | 0,9405 | 4,66 |
| 43 | 0,9880 | 0,9405 | 4,75 |
| 44 | 0,9889 | 0,9436 | 4,53 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9980 | 0,9993 | 0,9834 | 1,0000 | 0,9879 | 0,9866 | 0,9867 | 0,9698 | 0,9806 |
| Brilho e contraste, fraca | 0,9865 | 0,9914 | 0,9847 | 1,0000 | 0,9865 | 0,9793 | 0,9860 | 0,9684 | 0,9812 |
| Brilho e contraste, media | 0,9011 | 0,9317 | 0,9775 | 1,0000 | 0,9051 | 0,9382 | 0,9724 | 0,9346 | 0,9721 |
| Brilho e contraste, forte | 0,3407 | 0,6906 | 0,9177 | 0,9947 | 0,3367 | 0,6746 | 0,9441 | 0,8123 | 0,9452 |
| JPEG, fraca | 0,9927 | 0,9993 | 0,9800 | 0,9967 | 0,9706 | 0,9733 | 0,9801 | 0,9402 | 0,9615 |
| JPEG, media | 0,9899 | 0,9967 | 0,9737 | 0,9960 | 0,9495 | 0,9584 | 0,9741 | 0,9235 | 0,9492 |
| JPEG, forte | 0,9775 | 0,9875 | 0,8813 | 0,9697 | 0,8055 | 0,8732 | 0,9334 | 0,8581 | 0,8706 |
| Desfoque, fraca | 0,9960 | 0,9993 | 0,9827 | 0,9987 | 0,9825 | 0,9821 | 0,9880 | 0,9613 | 0,9790 |
| Desfoque, media | 0,9926 | 0,9954 | 0,9627 | 0,9914 | 0,9646 | 0,9663 | 0,9840 | 0,9231 | 0,9671 |
| Desfoque, forte | 0,9783 | 0,9615 | 0,9027 | 0,9648 | 0,8682 | 0,8818 | 0,9475 | 0,8066 | 0,8167 |
| Ruído, fraca | 0,9940 | 0,9973 | 0,9822 | 1,0000 | 0,9846 | 0,9830 | 0,9887 | 0,9646 | 0,9792 |
| Ruído, media | 0,9893 | 0,9947 | 0,9751 | 0,9987 | 0,9827 | 0,9555 | 0,9887 | 0,9427 | 0,9772 |
| Ruído, forte | 0,9672 | 0,9901 | 0,9448 | 0,9947 | 0,9406 | 0,8761 | 0,9824 | 0,8868 | 0,9682 |
