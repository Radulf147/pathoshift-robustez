# A-M2b: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são da seed 42. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa: 0,8650.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | 10,54 | 30,11 | 42,08 | 27,58 |
| JPEG | 6,65 | 9,98 | 21,90 | 12,84 |
| Desfoque | 2,34 | 15,17 | 46,30 | 21,27 |
| Ruído | 11,64 | 36,59 | 72,13 | 40,12 |
| Média dos 4 | 7,79 | 22,96 | 45,61 | 25,45 |

## F1-macro por condição

| Defeito | Intensidade | Parâmetros | F1-macro | Queda (pontos) |
|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,7596 | 10,54 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,5639 | 30,11 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,4442 | 42,08 |
| JPEG | fraca | quality=70 | 0,7986 | 6,65 |
| JPEG | media | quality=50 | 0,7653 | 9,98 |
| JPEG | forte | quality=20 | 0,6460 | 21,90 |
| Desfoque | fraca | sigma=0.6 | 0,8416 | 2,34 |
| Desfoque | media | sigma=1.0 | 0,7133 | 15,17 |
| Desfoque | forte | sigma=1.8 | 0,4020 | 46,30 |
| Ruído | fraca | stddev=5 | 0,7486 | 11,64 |
| Ruído | media | stddev=10 | 0,4991 | 36,59 |
| Ruído | forte | stddev=18 | 0,1437 | 72,13 |
| Média das 12 |  |  | 0,6105 | 25,45 |

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,8650 | 0,6105 | 25,45 |

## F1 por classe

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9643 | 0,9715 | 0,7679 | 0,9861 | 0,8178 | 0,8537 | 0,8191 | 0,7228 | 0,8819 |
| Brilho e contraste, fraca | 0,8884 | 0,8038 | 0,6792 | 0,9860 | 0,6722 | 0,6410 | 0,7718 | 0,5390 | 0,8553 |
| Brilho e contraste, media | 0,8296 | 0,7157 | 0,5420 | 0,9820 | 0,1798 | 0,4000 | 0,6720 | 0,2083 | 0,5455 |
| Brilho e contraste, forte | 0,8017 | 0,7870 | 0,1418 | 0,9734 | 0,0197 | 0,3236 | 0,5564 | 0,0000 | 0,3940 |
| JPEG, fraca | 0,9255 | 0,9419 | 0,6832 | 0,9628 | 0,7665 | 0,7760 | 0,7439 | 0,6604 | 0,7269 |
| JPEG, media | 0,9204 | 0,9231 | 0,5691 | 0,9498 | 0,7448 | 0,7512 | 0,7205 | 0,6143 | 0,6943 |
| JPEG, forte | 0,6527 | 0,7349 | 0,4329 | 0,9111 | 0,6677 | 0,6846 | 0,6497 | 0,5711 | 0,5093 |
| Desfoque, fraca | 0,9562 | 0,9677 | 0,7189 | 0,9761 | 0,8056 | 0,8226 | 0,7918 | 0,6720 | 0,8638 |
| Desfoque, media | 0,9080 | 0,9467 | 0,6247 | 0,9590 | 0,5364 | 0,6990 | 0,6119 | 0,4709 | 0,6633 |
| Desfoque, forte | 0,3849 | 0,7846 | 0,3625 | 0,5060 | 0,3737 | 0,4808 | 0,2667 | 0,1343 | 0,3245 |
| Ruído, fraca | 0,3822 | 0,7174 | 0,6615 | 0,9839 | 0,8007 | 0,8377 | 0,8018 | 0,7053 | 0,8472 |
| Ruído, media | 0,0233 | 0,5208 | 0,1199 | 0,9476 | 0,5414 | 0,7143 | 0,4088 | 0,5502 | 0,6654 |
| Ruído, forte | 0,0000 | 0,2335 | 0,0080 | 0,4472 | 0,0000 | 0,4936 | 0,0000 | 0,0000 | 0,1107 |
