# A-M1: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8833.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 18,95 | 36,17 | 51,08 | 35,40 |
| JPEG | 4,50 | 7,86 | 14,64 | 9,00 |
| Desfoque | 8,83 | 25,12 | 55,96 | 29,97 |
| Ruído | 16,18 | 50,92 | 68,58 | 45,23 |
| Média dos 4 | 12,12 | 30,02 | 47,57 | 29,90 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,6938 | 18,95 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,5216 | 36,17 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,3725 | 51,08 |
| JPEG | fraca | quality=70 | 0,8383 | 4,50 |
| JPEG | media | quality=50 | 0,8047 | 7,86 |
| JPEG | forte | quality=20 | 0,7369 | 14,64 |
| Desfoque | fraca | sigma=0.6 | 0,7950 | 8,83 |
| Desfoque | media | sigma=1.0 | 0,6321 | 25,12 |
| Desfoque | forte | sigma=1.8 | 0,3237 | 55,96 |
| Ruído | fraca | stddev=5 | 0,7215 | 16,18 |
| Ruído | media | stddev=10 | 0,3741 | 50,92 |
| Ruído | forte | stddev=18 | 0,1975 | 68,58 |
| Média das 12 |  |  | 0,5843 | 29,90 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8833 | 0,5843 | 29,90 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9780 | 0,9880 | 0,7919 | 0,9920 | 0,8816 | 0,8402 | 0,8633 | 0,7422 | 0,8725 |
| Brilho e contraste, fraca | 0,9297 | 0,9574 | 0,5421 | 0,9692 | 0,5729 | 0,5299 | 0,6772 | 0,4237 | 0,6417 |
| Brilho e contraste, media | 0,9020 | 0,8688 | 0,4429 | 0,9607 | 0,1091 | 0,3777 | 0,5208 | 0,0463 | 0,4657 |
| Brilho e contraste, forte | 0,7531 | 0,7962 | 0,1115 | 0,9429 | 0,0000 | 0,3071 | 0,2579 | 0,0000 | 0,1837 |
| JPEG, fraca | 0,9677 | 0,9861 | 0,6515 | 0,9839 | 0,8494 | 0,8258 | 0,7963 | 0,7122 | 0,7718 |
| JPEG, media | 0,9718 | 0,9880 | 0,5028 | 0,9819 | 0,8411 | 0,7940 | 0,7744 | 0,6697 | 0,7184 |
| JPEG, forte | 0,9514 | 0,9725 | 0,2600 | 0,9715 | 0,8151 | 0,7564 | 0,7126 | 0,6150 | 0,5777 |
| Desfoque, fraca | 0,9391 | 0,9822 | 0,7089 | 0,9798 | 0,6750 | 0,8463 | 0,6982 | 0,6567 | 0,6684 |
| Desfoque, media | 0,7571 | 0,8989 | 0,5630 | 0,9056 | 0,4550 | 0,6861 | 0,5368 | 0,4270 | 0,4597 |
| Desfoque, forte | 0,1750 | 0,7084 | 0,2689 | 0,1714 | 0,3685 | 0,4011 | 0,2847 | 0,1465 | 0,3886 |
| Ruído, fraca | 0,8680 | 0,2930 | 0,5714 | 0,9840 | 0,8633 | 0,5919 | 0,8253 | 0,6700 | 0,8267 |
| Ruído, media | 0,0000 | 0,1280 | 0,1888 | 0,9469 | 0,5260 | 0,4176 | 0,2046 | 0,3733 | 0,5815 |
| Ruído, forte | 0,0000 | 0,0960 | 0,0152 | 0,8889 | 0,0000 | 0,3093 | 0,0000 | 0,0076 | 0,4605 |
