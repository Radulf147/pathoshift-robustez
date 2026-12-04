# A-M2a: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8860.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 16,99 | 34,70 | 51,12 | 34,27 |
| JPEG | 1,49 | 3,21 | 8,57 | 4,43 |
| Desfoque | 7,33 | 19,82 | 47,11 | 24,75 |
| Ruído | 3,42 | 9,41 | 20,79 | 11,21 |
| Média dos 4 | 7,31 | 16,79 | 31,90 | 18,66 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,7162 | 16,99 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,5390 | 34,70 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,3749 | 51,12 |
| JPEG | fraca | quality=70 | 0,8711 | 1,49 |
| JPEG | media | quality=50 | 0,8539 | 3,21 |
| JPEG | forte | quality=20 | 0,8003 | 8,57 |
| Desfoque | fraca | sigma=0.6 | 0,8127 | 7,33 |
| Desfoque | media | sigma=1.0 | 0,6879 | 19,82 |
| Desfoque | forte | sigma=1.8 | 0,4149 | 47,11 |
| Ruído | fraca | stddev=5 | 0,8518 | 3,42 |
| Ruído | media | stddev=10 | 0,7919 | 9,41 |
| Ruído | forte | stddev=18 | 0,6781 | 20,79 |
| Média das 12 |  |  | 0,6994 | 18,66 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8860 | 0,6994 | 18,66 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9699 | 0,9841 | 0,7967 | 0,9860 | 0,8807 | 0,8659 | 0,8516 | 0,7558 | 0,8836 |
| Brilho e contraste, fraca | 0,9252 | 0,9593 | 0,5438 | 0,9671 | 0,6430 | 0,5756 | 0,7002 | 0,4696 | 0,6617 |
| Brilho e contraste, media | 0,8762 | 0,8535 | 0,4220 | 0,9565 | 0,2680 | 0,4299 | 0,5340 | 0,0741 | 0,4366 |
| Brilho e contraste, forte | 0,6958 | 0,7910 | 0,0790 | 0,9059 | 0,0377 | 0,3389 | 0,3676 | 0,0000 | 0,1577 |
| JPEG, fraca | 0,9659 | 0,9841 | 0,7736 | 0,9819 | 0,8663 | 0,8637 | 0,8143 | 0,7461 | 0,8440 |
| JPEG, media | 0,9621 | 0,9841 | 0,7472 | 0,9798 | 0,8611 | 0,8499 | 0,7866 | 0,7267 | 0,7879 |
| JPEG, forte | 0,9499 | 0,9745 | 0,6434 | 0,9698 | 0,8140 | 0,8037 | 0,7382 | 0,6548 | 0,6544 |
| Desfoque, fraca | 0,9583 | 0,9802 | 0,7200 | 0,9798 | 0,7028 | 0,8595 | 0,7257 | 0,6764 | 0,7118 |
| Desfoque, media | 0,8730 | 0,9577 | 0,5836 | 0,9476 | 0,4901 | 0,7900 | 0,5957 | 0,5120 | 0,4411 |
| Desfoque, forte | 0,4866 | 0,7764 | 0,2500 | 0,2983 | 0,3830 | 0,6096 | 0,3201 | 0,2483 | 0,3620 |
| Ruído, fraca | 0,9616 | 0,8101 | 0,7911 | 0,9820 | 0,8830 | 0,8636 | 0,7470 | 0,7505 | 0,8772 |
| Ruído, media | 0,8913 | 0,5217 | 0,7233 | 0,9841 | 0,8690 | 0,8365 | 0,6968 | 0,7368 | 0,8674 |
| Ruído, forte | 0,5673 | 0,2981 | 0,6536 | 0,9722 | 0,8480 | 0,7647 | 0,6533 | 0,5786 | 0,7672 |
