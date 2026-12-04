# A-M5: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8549.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 0,97 | 6,01 | 21,60 | 9,52 |
| JPEG | 1,53 | 2,84 | 6,17 | 3,52 |
| Desfoque | 0,89 | 1,95 | 13,34 | 5,39 |
| Ruído | -0,41 | -0,03 | 2,02 | 0,53 |
| Média dos 4 | 0,74 | 2,69 | 10,78 | 4,74 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,8452 | 0,97 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,7948 | 6,01 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,6389 | 21,60 |
| JPEG | fraca | quality=70 | 0,8396 | 1,53 |
| JPEG | media | quality=50 | 0,8265 | 2,84 |
| JPEG | forte | quality=20 | 0,7932 | 6,17 |
| Desfoque | fraca | sigma=0.6 | 0,8460 | 0,89 |
| Desfoque | media | sigma=1.0 | 0,8354 | 1,95 |
| Desfoque | forte | sigma=1.8 | 0,7215 | 13,34 |
| Ruído | fraca | stddev=5 | 0,8590 | -0,41 |
| Ruído | media | stddev=10 | 0,8552 | -0,03 |
| Ruído | forte | stddev=18 | 0,8347 | 2,02 |
| Média das 12 |  |  | 0,8075 | 4,74 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8549 | 0,8075 | 4,74 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9647 | 0,9734 | 0,7379 | 0,9820 | 0,8238 | 0,8398 | 0,8140 | 0,7010 | 0,8577 |
| Brilho e contraste, fraca | 0,9313 | 0,9389 | 0,7404 | 0,9800 | 0,8018 | 0,8352 | 0,8060 | 0,7050 | 0,8685 |
| Brilho e contraste, media | 0,9254 | 0,9434 | 0,6652 | 0,9781 | 0,6995 | 0,7251 | 0,7760 | 0,6369 | 0,8035 |
| Brilho e contraste, forte | 0,8685 | 0,9292 | 0,5702 | 0,9724 | 0,4912 | 0,4085 | 0,6160 | 0,3019 | 0,5926 |
| JPEG, fraca | 0,9646 | 0,9777 | 0,7276 | 0,9777 | 0,7992 | 0,7891 | 0,7898 | 0,6883 | 0,8423 |
| JPEG, media | 0,9496 | 0,9590 | 0,7117 | 0,9777 | 0,7962 | 0,7575 | 0,7798 | 0,6655 | 0,8415 |
| JPEG, forte | 0,9328 | 0,9416 | 0,6626 | 0,9737 | 0,7536 | 0,6462 | 0,7635 | 0,6525 | 0,8121 |
| Desfoque, fraca | 0,9646 | 0,9776 | 0,7198 | 0,9780 | 0,8000 | 0,8228 | 0,7913 | 0,6961 | 0,8639 |
| Desfoque, media | 0,9562 | 0,9718 | 0,7159 | 0,9799 | 0,7660 | 0,8154 | 0,7598 | 0,6747 | 0,8792 |
| Desfoque, forte | 0,9045 | 0,9225 | 0,6398 | 0,9502 | 0,6013 | 0,7266 | 0,5802 | 0,3855 | 0,7830 |
| Ruído, fraca | 0,9683 | 0,9839 | 0,7448 | 0,9840 | 0,8228 | 0,8374 | 0,8235 | 0,7115 | 0,8550 |
| Ruído, media | 0,9680 | 0,9802 | 0,7670 | 0,9859 | 0,8041 | 0,8375 | 0,7935 | 0,7102 | 0,8502 |
| Ruído, forte | 0,9072 | 0,9482 | 0,7447 | 0,9799 | 0,7931 | 0,8043 | 0,7819 | 0,7002 | 0,8529 |
