# A-M2ab: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8694.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 4,53 | 19,60 | 37,40 | 20,51 |
| JPEG | 4,45 | 6,21 | 19,57 | 10,08 |
| Desfoque | 2,16 | 8,75 | 32,68 | 14,53 |
| Ruído | 1,63 | 8,66 | 16,57 | 8,95 |
| Média dos 4 | 3,19 | 10,80 | 26,56 | 13,52 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,8241 | 4,53 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,6734 | 19,60 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,4954 | 37,40 |
| JPEG | fraca | quality=70 | 0,8249 | 4,45 |
| JPEG | media | quality=50 | 0,8074 | 6,21 |
| JPEG | forte | quality=20 | 0,6737 | 19,57 |
| Desfoque | fraca | sigma=0.6 | 0,8478 | 2,16 |
| Desfoque | media | sigma=1.0 | 0,7819 | 8,75 |
| Desfoque | forte | sigma=1.8 | 0,5426 | 32,68 |
| Ruído | fraca | stddev=5 | 0,8531 | 1,63 |
| Ruído | media | stddev=10 | 0,7828 | 8,66 |
| Ruído | forte | stddev=18 | 0,7037 | 16,57 |
| Média das 12 |  |  | 0,7342 | 13,52 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8694 | 0,7342 | 13,52 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9663 | 0,9798 | 0,7542 | 0,9841 | 0,8479 | 0,8657 | 0,8333 | 0,7192 | 0,8743 |
| Brilho e contraste, fraca | 0,9134 | 0,8486 | 0,7176 | 0,9761 | 0,7931 | 0,7986 | 0,8166 | 0,6885 | 0,8642 |
| Brilho e contraste, media | 0,9009 | 0,7666 | 0,5242 | 0,9741 | 0,6085 | 0,5283 | 0,7212 | 0,4480 | 0,5889 |
| Brilho e contraste, forte | 0,8136 | 0,8539 | 0,2111 | 0,9705 | 0,2405 | 0,3542 | 0,5780 | 0,0305 | 0,4061 |
| JPEG, fraca | 0,9087 | 0,9171 | 0,7321 | 0,9713 | 0,7784 | 0,7770 | 0,7823 | 0,7063 | 0,8512 |
| JPEG, media | 0,8650 | 0,8615 | 0,7251 | 0,9692 | 0,7767 | 0,7564 | 0,7752 | 0,6990 | 0,8383 |
| JPEG, forte | 0,4274 | 0,6790 | 0,6409 | 0,9412 | 0,7106 | 0,5534 | 0,7205 | 0,6393 | 0,7511 |
| Desfoque, fraca | 0,9639 | 0,9759 | 0,7298 | 0,9778 | 0,7986 | 0,8311 | 0,7918 | 0,6948 | 0,8671 |
| Desfoque, media | 0,9533 | 0,9699 | 0,6520 | 0,9631 | 0,6406 | 0,7610 | 0,7273 | 0,5694 | 0,8009 |
| Desfoque, forte | 0,7849 | 0,8816 | 0,4553 | 0,7593 | 0,4210 | 0,5440 | 0,4071 | 0,1958 | 0,4348 |
| Ruído, fraca | 0,9075 | 0,9295 | 0,7651 | 0,9860 | 0,8189 | 0,8468 | 0,8185 | 0,7332 | 0,8723 |
| Ruído, media | 0,5318 | 0,7726 | 0,7485 | 0,9819 | 0,8103 | 0,8319 | 0,7992 | 0,7075 | 0,8615 |
| Ruído, forte | 0,1343 | 0,7042 | 0,7296 | 0,9737 | 0,7264 | 0,7770 | 0,7529 | 0,6974 | 0,8382 |
