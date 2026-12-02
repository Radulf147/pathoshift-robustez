# B-M1: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9898.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,09 | 3,50 | 22,33 | 8,64 |
| JPEG | 1,66 | 2,23 | 5,38 | 3,09 |
| Desfoque | 0,69 | 3,28 | 15,40 | 6,45 |
| Ruído | 1,49 | 4,47 | 84,92 | 30,29 |
| Média dos 4 | 0,98 | 3,37 | 32,01 | 12,12 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9889 | 0,0012 | 0,09 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9547 | 0,0046 | 3,50 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,7665 | 0,0116 | 22,33 |
| JPEG | fraca | quality=70 | 0,9732 | 0,0062 | 1,66 |
| JPEG | media | quality=50 | 0,9675 | 0,0080 | 2,23 |
| JPEG | forte | quality=20 | 0,9360 | 0,0144 | 5,38 |
| Desfoque | fraca | sigma=0.6 | 0,9829 | 0,0018 | 0,69 |
| Desfoque | media | sigma=1.0 | 0,9570 | 0,0043 | 3,28 |
| Desfoque | forte | sigma=1.8 | 0,8358 | 0,0237 | 15,40 |
| Ruído | fraca | stddev=5 | 0,9749 | 0,0054 | 1,49 |
| Ruído | media | stddev=10 | 0,9451 | 0,0085 | 4,47 |
| Ruído | forte | stddev=18 | 0,1406 | 0,0627 | 84,92 |
| Média das 12 |  |  | 0,8686 | 0,0050 | 12,12 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9898 | 0,8634 | 12,64 |
| 43 | 0,9889 | 0,8690 | 11,99 |
| 44 | 0,9907 | 0,8734 | 11,73 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9967 | 0,9973 | 0,9887 | 0,9993 | 0,9886 | 0,9900 | 0,9907 | 0,9736 | 0,9833 |
| Brilho e contraste, fraca | 0,9946 | 0,9987 | 0,9894 | 0,9993 | 0,9865 | 0,9848 | 0,9906 | 0,9708 | 0,9854 |
| Brilho e contraste, media | 0,9757 | 0,9973 | 0,9686 | 1,0000 | 0,9135 | 0,8848 | 0,9806 | 0,8976 | 0,9745 |
| Brilho e contraste, forte | 0,9048 | 0,9151 | 0,8792 | 0,9954 | 0,3333 | 0,5632 | 0,8724 | 0,5391 | 0,8961 |
| JPEG, fraca | 0,9913 | 0,9967 | 0,9730 | 0,9913 | 0,9595 | 0,9824 | 0,9671 | 0,9424 | 0,9550 |
| JPEG, media | 0,9947 | 0,9960 | 0,9701 | 0,9899 | 0,9565 | 0,9719 | 0,9553 | 0,9283 | 0,9448 |
| JPEG, forte | 0,9828 | 0,9960 | 0,9356 | 0,9534 | 0,9045 | 0,9317 | 0,9142 | 0,8893 | 0,9163 |
| Desfoque, fraca | 0,9960 | 1,0000 | 0,9819 | 0,9993 | 0,9759 | 0,9792 | 0,9847 | 0,9540 | 0,9750 |
| Desfoque, media | 0,9861 | 0,9947 | 0,9464 | 0,9908 | 0,9409 | 0,9473 | 0,9737 | 0,8842 | 0,9492 |
| Desfoque, forte | 0,9645 | 0,8257 | 0,7773 | 0,9706 | 0,7667 | 0,8659 | 0,9181 | 0,7934 | 0,6404 |
| Ruído, fraca | 0,9725 | 0,9920 | 0,9619 | 0,9973 | 0,9723 | 0,9632 | 0,9859 | 0,9521 | 0,9765 |
| Ruído, media | 0,9455 | 0,9843 | 0,9296 | 0,9879 | 0,9216 | 0,9070 | 0,9646 | 0,8985 | 0,9670 |
| Ruído, forte | 0,4253 | 0,2940 | 0,2425 | 0,1847 | 0,0000 | 0,0782 | 0,0000 | 0,0308 | 0,0102 |
