# A-M3: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8586.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 5,93 | 13,83 | 24,54 | 14,76 |
| JPEG | 1,35 | 2,50 | 6,84 | 3,56 |
| Desfoque | 1,72 | 5,62 | 19,58 | 8,98 |
| Ruído | 0,62 | 1,78 | 7,45 | 3,28 |
| Média dos 4 | 2,40 | 5,93 | 14,61 | 7,65 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,7994 | 5,93 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,7204 | 13,83 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,6132 | 24,54 |
| JPEG | fraca | quality=70 | 0,8452 | 1,35 |
| JPEG | media | quality=50 | 0,8336 | 2,50 |
| JPEG | forte | quality=20 | 0,7902 | 6,84 |
| Desfoque | fraca | sigma=0.6 | 0,8414 | 1,72 |
| Desfoque | media | sigma=1.0 | 0,8024 | 5,62 |
| Desfoque | forte | sigma=1.8 | 0,6628 | 19,58 |
| Ruído | fraca | stddev=5 | 0,8525 | 0,62 |
| Ruído | media | stddev=10 | 0,8408 | 1,78 |
| Ruído | forte | stddev=18 | 0,7841 | 7,45 |
| Média das 12 |  |  | 0,7822 | 7,65 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8586 | 0,7822 | 7,65 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9665 | 0,9838 | 0,7727 | 0,9901 | 0,8155 | 0,8412 | 0,8000 | 0,7283 | 0,8297 |
| Brilho e contraste, fraca | 0,9463 | 0,9714 | 0,6994 | 0,9719 | 0,6713 | 0,7639 | 0,7383 | 0,6557 | 0,7761 |
| Brilho e contraste, media | 0,9188 | 0,9556 | 0,5725 | 0,9658 | 0,6150 | 0,6186 | 0,6667 | 0,5209 | 0,6497 |
| Brilho e contraste, forte | 0,8024 | 0,8955 | 0,4809 | 0,9446 | 0,5517 | 0,4187 | 0,5726 | 0,2164 | 0,6364 |
| JPEG, fraca | 0,9646 | 0,9839 | 0,7686 | 0,9839 | 0,8114 | 0,7889 | 0,7883 | 0,7040 | 0,8130 |
| JPEG, media | 0,9608 | 0,9798 | 0,7521 | 0,9818 | 0,8126 | 0,7796 | 0,7673 | 0,6940 | 0,7748 |
| JPEG, forte | 0,9470 | 0,9780 | 0,6955 | 0,9735 | 0,7823 | 0,7494 | 0,7140 | 0,6459 | 0,6263 |
| Desfoque, fraca | 0,9644 | 0,9859 | 0,7294 | 0,9802 | 0,7885 | 0,8401 | 0,7749 | 0,6876 | 0,8218 |
| Desfoque, media | 0,9433 | 0,9705 | 0,7040 | 0,9801 | 0,7066 | 0,8178 | 0,6885 | 0,6303 | 0,7808 |
| Desfoque, forte | 0,7559 | 0,8591 | 0,5843 | 0,9214 | 0,6033 | 0,7157 | 0,5113 | 0,3515 | 0,6628 |
| Ruído, fraca | 0,9603 | 0,9839 | 0,7782 | 0,9880 | 0,7966 | 0,8333 | 0,7947 | 0,7215 | 0,8157 |
| Ruído, media | 0,9459 | 0,9780 | 0,7537 | 0,9860 | 0,7709 | 0,8288 | 0,7698 | 0,7124 | 0,8220 |
| Ruído, forte | 0,9228 | 0,9569 | 0,6440 | 0,9757 | 0,7317 | 0,7773 | 0,6475 | 0,6615 | 0,7395 |
