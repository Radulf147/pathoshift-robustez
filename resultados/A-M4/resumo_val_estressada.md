# A-M4: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8450.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 1,21 | 7,72 | 21,16 | 10,03 |
| JPEG | 0,61 | 1,45 | 6,40 | 2,82 |
| Desfoque | 0,44 | 2,04 | 13,52 | 5,33 |
| Ruído | -0,70 | -0,88 | 0,22 | -0,45 |
| Média dos 4 | 0,39 | 2,58 | 10,33 | 4,43 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,8330 | 1,21 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,7678 | 7,72 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,6334 | 21,16 |
| JPEG | fraca | quality=70 | 0,8389 | 0,61 |
| JPEG | media | quality=50 | 0,8305 | 1,45 |
| JPEG | forte | quality=20 | 0,7810 | 6,40 |
| Desfoque | fraca | sigma=0.6 | 0,8406 | 0,44 |
| Desfoque | media | sigma=1.0 | 0,8247 | 2,04 |
| Desfoque | forte | sigma=1.8 | 0,7098 | 13,52 |
| Ruído | fraca | stddev=5 | 0,8520 | -0,70 |
| Ruído | media | stddev=10 | 0,8538 | -0,88 |
| Ruído | forte | stddev=18 | 0,8428 | 0,22 |
| Média das 12 |  |  | 0,8007 | 4,43 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8450 | 0,8007 | 4,43 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9570 | 0,9671 | 0,7311 | 0,9860 | 0,7949 | 0,8400 | 0,7892 | 0,6845 | 0,8555 |
| Brilho e contraste, fraca | 0,9173 | 0,9270 | 0,7281 | 0,9743 | 0,7748 | 0,8324 | 0,7807 | 0,7086 | 0,8537 |
| Brilho e contraste, media | 0,9133 | 0,9500 | 0,6407 | 0,9762 | 0,6747 | 0,6781 | 0,7602 | 0,5943 | 0,7230 |
| Brilho e contraste, forte | 0,8915 | 0,9435 | 0,5520 | 0,9612 | 0,5126 | 0,3794 | 0,6130 | 0,3463 | 0,5012 |
| JPEG, fraca | 0,9663 | 0,9757 | 0,7189 | 0,9798 | 0,7937 | 0,7937 | 0,7921 | 0,6859 | 0,8440 |
| JPEG, media | 0,9531 | 0,9502 | 0,7137 | 0,9839 | 0,7891 | 0,7780 | 0,7864 | 0,6785 | 0,8419 |
| JPEG, forte | 0,8875 | 0,8836 | 0,6500 | 0,9798 | 0,7464 | 0,6550 | 0,7495 | 0,6564 | 0,8205 |
| Desfoque, fraca | 0,9606 | 0,9734 | 0,7198 | 0,9742 | 0,7952 | 0,8170 | 0,7730 | 0,6900 | 0,8622 |
| Desfoque, media | 0,9602 | 0,9675 | 0,6885 | 0,9780 | 0,7556 | 0,7955 | 0,7414 | 0,6708 | 0,8645 |
| Desfoque, forte | 0,8825 | 0,9060 | 0,6184 | 0,9451 | 0,6079 | 0,7052 | 0,5708 | 0,3653 | 0,7869 |
| Ruído, fraca | 0,9663 | 0,9819 | 0,7364 | 0,9880 | 0,8051 | 0,8300 | 0,8047 | 0,7034 | 0,8522 |
| Ruído, media | 0,9721 | 0,9920 | 0,7360 | 0,9860 | 0,8221 | 0,8279 | 0,7958 | 0,7057 | 0,8469 |
| Ruído, forte | 0,9535 | 0,9745 | 0,7425 | 0,9799 | 0,8000 | 0,8017 | 0,7729 | 0,7189 | 0,8410 |
