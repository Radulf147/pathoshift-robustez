# B-M2b: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9883.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,76 | 7,21 | 27,12 | 11,69 |
| JPEG | 1,79 | 2,78 | 7,83 | 4,13 |
| Desfoque | 0,76 | 3,09 | 12,32 | 5,39 |
| Ruído | 0,86 | 2,72 | 17,82 | 7,13 |
| Média dos 4 | 1,04 | 3,95 | 16,27 | 7,09 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9807 | 0,0027 | 0,76 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9162 | 0,0133 | 7,21 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,7171 | 0,0107 | 27,12 |
| JPEG | fraca | quality=70 | 0,9704 | 0,0036 | 1,79 |
| JPEG | media | quality=50 | 0,9606 | 0,0042 | 2,78 |
| JPEG | forte | quality=20 | 0,9101 | 0,0091 | 7,83 |
| Desfoque | fraca | sigma=0.6 | 0,9807 | 0,0011 | 0,76 |
| Desfoque | media | sigma=1.0 | 0,9574 | 0,0038 | 3,09 |
| Desfoque | forte | sigma=1.8 | 0,8651 | 0,0234 | 12,32 |
| Ruído | fraca | stddev=5 | 0,9798 | 0,0020 | 0,86 |
| Ruído | media | stddev=10 | 0,9611 | 0,0068 | 2,72 |
| Ruído | forte | stddev=18 | 0,8102 | 0,0279 | 17,82 |
| Média das 12 |  |  | 0,9175 | 0,0041 | 7,09 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9880 | 0,9166 | 7,15 |
| 43 | 0,9889 | 0,9219 | 6,70 |
| 44 | 0,9880 | 0,9139 | 7,41 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9967 | 0,9993 | 0,9854 | 1,0000 | 0,9866 | 0,9872 | 0,9907 | 0,9684 | 0,9806 |
| Brilho e contraste, fraca | 0,9697 | 0,9824 | 0,9847 | 1,0000 | 0,9824 | 0,9709 | 0,9913 | 0,9625 | 0,9827 |
| Brilho e contraste, media | 0,7422 | 0,8521 | 0,9754 | 1,0000 | 0,9025 | 0,9019 | 0,9747 | 0,9251 | 0,9723 |
| Brilho e contraste, forte | 0,2339 | 0,6602 | 0,8981 | 0,9987 | 0,5059 | 0,6109 | 0,8693 | 0,7594 | 0,9180 |
| JPEG, fraca | 0,9927 | 0,9987 | 0,9644 | 0,9947 | 0,9609 | 0,9740 | 0,9775 | 0,9241 | 0,9470 |
| JPEG, media | 0,9886 | 0,9940 | 0,9479 | 0,9940 | 0,9446 | 0,9570 | 0,9714 | 0,9122 | 0,9354 |
| JPEG, forte | 0,9756 | 0,9690 | 0,8718 | 0,9900 | 0,8316 | 0,8899 | 0,9447 | 0,8539 | 0,8640 |
| Desfoque, fraca | 0,9940 | 0,9987 | 0,9786 | 0,9987 | 0,9729 | 0,9800 | 0,9840 | 0,9454 | 0,9744 |
| Desfoque, media | 0,9933 | 0,9927 | 0,9433 | 0,9894 | 0,9339 | 0,9562 | 0,9804 | 0,8725 | 0,9546 |
| Desfoque, forte | 0,9699 | 0,9210 | 0,8414 | 0,9619 | 0,8217 | 0,8552 | 0,9283 | 0,7766 | 0,7101 |
| Ruído, fraca | 0,9803 | 0,9927 | 0,9713 | 0,9980 | 0,9776 | 0,9768 | 0,9867 | 0,9561 | 0,9784 |
| Ruído, media | 0,9582 | 0,9836 | 0,9420 | 0,9872 | 0,9501 | 0,9515 | 0,9735 | 0,9288 | 0,9749 |
| Ruído, forte | 0,7439 | 0,7559 | 0,7954 | 0,9469 | 0,7181 | 0,7333 | 0,9059 | 0,7629 | 0,9292 |
