# B-M4: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9879.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,13 | 0,26 | 1,75 | 0,71 |
| JPEG | 0,28 | 0,38 | 0,80 | 0,49 |
| Desfoque | 0,02 | 0,18 | 0,74 | 0,31 |
| Ruído | 0,12 | 0,18 | 0,50 | 0,26 |
| Média dos 4 | 0,14 | 0,25 | 0,95 | 0,44 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9865 | 0,0011 | 0,13 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9852 | 0,0014 | 0,26 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,9704 | 0,0018 | 1,75 |
| JPEG | fraca | quality=70 | 0,9851 | 0,0011 | 0,28 |
| JPEG | media | quality=50 | 0,9840 | 0,0008 | 0,38 |
| JPEG | forte | quality=20 | 0,9799 | 0,0028 | 0,80 |
| Desfoque | fraca | sigma=0.6 | 0,9877 | 0,0017 | 0,02 |
| Desfoque | media | sigma=1.0 | 0,9861 | 0,0007 | 0,18 |
| Desfoque | forte | sigma=1.8 | 0,9805 | 0,0008 | 0,74 |
| Ruído | fraca | stddev=5 | 0,9867 | 0,0004 | 0,12 |
| Ruído | media | stddev=10 | 0,9861 | 0,0007 | 0,18 |
| Ruído | forte | stddev=18 | 0,9829 | 0,0018 | 0,50 |
| Média das 12 |  |  | 0,9834 | 0,0004 | 0,44 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9876 | 0,9830 | 0,46 |
| 43 | 0,9876 | 0,9838 | 0,38 |
| 44 | 0,9885 | 0,9835 | 0,49 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9953 | 0,9980 | 0,9854 | 0,9987 | 0,9913 | 0,9846 | 0,9887 | 0,9683 | 0,9806 |
| Brilho e contraste, fraca | 0,9900 | 0,9967 | 0,9854 | 0,9980 | 0,9886 | 0,9832 | 0,9893 | 0,9658 | 0,9819 |
| Brilho e contraste, media | 0,9880 | 0,9967 | 0,9841 | 0,9973 | 0,9872 | 0,9800 | 0,9893 | 0,9599 | 0,9846 |
| Brilho e contraste, forte | 0,9879 | 0,9882 | 0,9734 | 0,9960 | 0,9620 | 0,9443 | 0,9773 | 0,9332 | 0,9710 |
| JPEG, fraca | 0,9953 | 0,9980 | 0,9828 | 0,9973 | 0,9839 | 0,9811 | 0,9880 | 0,9606 | 0,9786 |
| JPEG, media | 0,9940 | 0,9967 | 0,9834 | 0,9987 | 0,9846 | 0,9771 | 0,9847 | 0,9587 | 0,9786 |
| JPEG, forte | 0,9920 | 0,9973 | 0,9807 | 0,9987 | 0,9778 | 0,9685 | 0,9873 | 0,9410 | 0,9760 |
| Desfoque, fraca | 0,9973 | 0,9993 | 0,9841 | 0,9987 | 0,9893 | 0,9846 | 0,9900 | 0,9669 | 0,9792 |
| Desfoque, media | 0,9960 | 0,9987 | 0,9808 | 0,9987 | 0,9852 | 0,9840 | 0,9893 | 0,9637 | 0,9786 |
| Desfoque, forte | 0,9913 | 0,9973 | 0,9729 | 0,9960 | 0,9779 | 0,9757 | 0,9811 | 0,9580 | 0,9739 |
| Ruído, fraca | 0,9953 | 0,9980 | 0,9841 | 0,9967 | 0,9880 | 0,9852 | 0,9873 | 0,9671 | 0,9785 |
| Ruído, media | 0,9920 | 0,9967 | 0,9848 | 0,9980 | 0,9886 | 0,9825 | 0,9873 | 0,9638 | 0,9812 |
| Ruído, forte | 0,9892 | 0,9967 | 0,9815 | 0,9987 | 0,9821 | 0,9750 | 0,9880 | 0,9535 | 0,9813 |
