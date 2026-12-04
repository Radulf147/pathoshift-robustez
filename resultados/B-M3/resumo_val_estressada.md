# B-M3: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9892.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | -0,04 | 0,12 | 1,48 | 0,52 |
| JPEG | 0,28 | 0,57 | 1,00 | 0,62 |
| Desfoque | 0,15 | 0,27 | 0,93 | 0,45 |
| Ruído | 0,15 | 0,16 | 0,62 | 0,31 |
| Média dos 4 | 0,13 | 0,28 | 1,01 | 0,47 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9897 | 0,0014 | -0,04 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9880 | 0,0004 | 0,12 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,9744 | 0,0015 | 1,48 |
| JPEG | fraca | quality=70 | 0,9864 | 0,0011 | 0,28 |
| JPEG | media | quality=50 | 0,9835 | 0,0009 | 0,57 |
| JPEG | forte | quality=20 | 0,9792 | 0,0005 | 1,00 |
| Desfoque | fraca | sigma=0.6 | 0,9877 | 0,0007 | 0,15 |
| Desfoque | media | sigma=1.0 | 0,9866 | 0,0018 | 0,27 |
| Desfoque | forte | sigma=1.8 | 0,9799 | 0,0014 | 0,93 |
| Ruído | fraca | stddev=5 | 0,9877 | 0,0009 | 0,15 |
| Ruído | media | stddev=10 | 0,9876 | 0,0012 | 0,16 |
| Ruído | forte | stddev=18 | 0,9830 | 0,0010 | 0,62 |
| Média das 12 |  |  | 0,9845 | 0,0001 | 0,47 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9889 | 0,9845 | 0,44 |
| 43 | 0,9889 | 0,9844 | 0,45 |
| 44 | 0,9898 | 0,9845 | 0,53 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9973 | 0,9987 | 0,9881 | 0,9993 | 0,9913 | 0,9879 | 0,9873 | 0,9710 | 0,9820 |
| Brilho e contraste, fraca | 0,9947 | 0,9987 | 0,9881 | 0,9993 | 0,9900 | 0,9886 | 0,9913 | 0,9723 | 0,9840 |
| Brilho e contraste, media | 0,9933 | 0,9980 | 0,9854 | 0,9993 | 0,9879 | 0,9859 | 0,9920 | 0,9638 | 0,9866 |
| Brilho e contraste, forte | 0,9852 | 0,9954 | 0,9802 | 0,9987 | 0,9610 | 0,9622 | 0,9813 | 0,9298 | 0,9756 |
| JPEG, fraca | 0,9947 | 0,9967 | 0,9848 | 0,9980 | 0,9853 | 0,9859 | 0,9860 | 0,9646 | 0,9818 |
| JPEG, media | 0,9940 | 0,9960 | 0,9834 | 0,9967 | 0,9832 | 0,9798 | 0,9833 | 0,9577 | 0,9772 |
| JPEG, forte | 0,9920 | 0,9967 | 0,9774 | 0,9947 | 0,9771 | 0,9731 | 0,9860 | 0,9454 | 0,9700 |
| Desfoque, fraca | 0,9973 | 0,9987 | 0,9861 | 0,9980 | 0,9880 | 0,9859 | 0,9880 | 0,9670 | 0,9806 |
| Desfoque, media | 0,9973 | 0,9993 | 0,9827 | 0,9973 | 0,9852 | 0,9846 | 0,9887 | 0,9646 | 0,9793 |
| Desfoque, forte | 0,9933 | 0,9980 | 0,9707 | 0,9927 | 0,9745 | 0,9832 | 0,9826 | 0,9524 | 0,9718 |
| Ruído, fraca | 0,9967 | 0,9980 | 0,9841 | 0,9980 | 0,9873 | 0,9879 | 0,9874 | 0,9690 | 0,9812 |
| Ruído, media | 0,9927 | 0,9960 | 0,9848 | 0,9980 | 0,9900 | 0,9859 | 0,9880 | 0,9678 | 0,9852 |
| Ruído, forte | 0,9906 | 0,9947 | 0,9835 | 0,9980 | 0,9793 | 0,9804 | 0,9866 | 0,9530 | 0,9813 |
