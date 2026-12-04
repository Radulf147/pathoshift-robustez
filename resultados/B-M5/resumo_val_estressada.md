# B-M5: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9888.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,01 | 0,15 | 1,24 | 0,47 |
| JPEG | 0,10 | 0,22 | 0,71 | 0,34 |
| Desfoque | -0,03 | 0,00 | 0,52 | 0,16 |
| Ruído | 0,02 | 0,03 | 0,40 | 0,15 |
| Média dos 4 | 0,03 | 0,10 | 0,72 | 0,28 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9886 | 0,0017 | 0,01 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9873 | 0,0018 | 0,15 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,9764 | 0,0034 | 1,24 |
| JPEG | fraca | quality=70 | 0,9877 | 0,0018 | 0,10 |
| JPEG | media | quality=50 | 0,9866 | 0,0019 | 0,22 |
| JPEG | forte | quality=20 | 0,9817 | 0,0018 | 0,71 |
| Desfoque | fraca | sigma=0.6 | 0,9891 | 0,0029 | -0,03 |
| Desfoque | media | sigma=1.0 | 0,9888 | 0,0026 | 0,00 |
| Desfoque | forte | sigma=1.8 | 0,9836 | 0,0031 | 0,52 |
| Ruído | fraca | stddev=5 | 0,9886 | 0,0017 | 0,02 |
| Ruído | media | stddev=10 | 0,9885 | 0,0012 | 0,03 |
| Ruído | forte | stddev=18 | 0,9848 | 0,0018 | 0,40 |
| Média das 12 |  |  | 0,9860 | 0,0016 | 0,28 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9903 | 0,9868 | 0,35 |
| 43 | 0,9894 | 0,9869 | 0,24 |
| 44 | 0,9867 | 0,9841 | 0,25 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9973 | 0,9980 | 0,9861 | 0,9973 | 0,9906 | 0,9872 | 0,9900 | 0,9697 | 0,9825 |
| Brilho e contraste, fraca | 0,9953 | 0,9980 | 0,9867 | 0,9967 | 0,9893 | 0,9866 | 0,9920 | 0,9691 | 0,9839 |
| Brilho e contraste, media | 0,9913 | 0,9960 | 0,9874 | 0,9980 | 0,9893 | 0,9813 | 0,9913 | 0,9657 | 0,9853 |
| Brilho e contraste, forte | 0,9893 | 0,9933 | 0,9821 | 0,9980 | 0,9630 | 0,9603 | 0,9886 | 0,9359 | 0,9765 |
| JPEG, fraca | 0,9967 | 0,9980 | 0,9854 | 0,9953 | 0,9866 | 0,9879 | 0,9900 | 0,9678 | 0,9818 |
| JPEG, media | 0,9953 | 0,9973 | 0,9861 | 0,9967 | 0,9852 | 0,9839 | 0,9900 | 0,9639 | 0,9805 |
| JPEG, forte | 0,9926 | 0,9960 | 0,9827 | 0,9973 | 0,9745 | 0,9764 | 0,9920 | 0,9438 | 0,9800 |
| Desfoque, fraca | 0,9980 | 0,9987 | 0,9841 | 0,9967 | 0,9900 | 0,9893 | 0,9913 | 0,9716 | 0,9819 |
| Desfoque, media | 0,9987 | 0,9987 | 0,9834 | 0,9967 | 0,9886 | 0,9906 | 0,9900 | 0,9723 | 0,9799 |
| Desfoque, forte | 0,9953 | 0,9960 | 0,9794 | 0,9933 | 0,9811 | 0,9866 | 0,9832 | 0,9634 | 0,9740 |
| Ruído, fraca | 0,9973 | 0,9980 | 0,9854 | 0,9967 | 0,9906 | 0,9879 | 0,9894 | 0,9710 | 0,9811 |
| Ruído, media | 0,9947 | 0,9967 | 0,9861 | 0,9967 | 0,9900 | 0,9886 | 0,9894 | 0,9716 | 0,9825 |
| Ruído, forte | 0,9899 | 0,9960 | 0,9834 | 0,9980 | 0,9833 | 0,9833 | 0,9887 | 0,9593 | 0,9812 |
