# B-M2a: validação estressada

Arquivo gerado por src/avaliar.py. As 2.250 imagens da validação em 12 condições (notas/decisoes.md, D2), listadas em data/derivados/val_estressada.csv. Os números são a média das seeds 42, 43 e 44. A queda é o F1-macro limpo da mesma seed menos o F1-macro na condição, em pontos (1 ponto vale 0,01).

F1-macro na validação limpa, média das 3 seeds: 0,9871.

## Queda média por tipo e intensidade (pontos)

| Defeito | Fraca | Média | Forte | Média das 3 |
|---|---|---|---|---|
| Brilho e contraste | -0,03 | 4,11 | 22,68 | 8,92 |
| JPEG | 1,01 | 1,76 | 8,00 | 3,59 |
| Desfoque | 0,02 | 1,28 | 11,56 | 4,28 |
| Ruído | 0,17 | 1,04 | 4,72 | 1,98 |
| Média dos 4 | 0,29 | 2,05 | 11,74 | 4,69 |

## F1-macro por condição

O desvio é o desvio padrão amostral entre as 3 seeds.

| Defeito | Intensidade | Parâmetros | F1-macro | Desvio | Queda (pontos) |
|---|---|---|---|---|---|
| Brilho e contraste | fraca | brightness=0.05; contrast=1.05 | 0,9874 | 0,0010 | -0,03 |
| Brilho e contraste | media | brightness=0.10; contrast=1.15 | 0,9461 | 0,0111 | 4,11 |
| Brilho e contraste | forte | brightness=0.20; contrast=1.30 | 0,7604 | 0,0119 | 22,68 |
| JPEG | fraca | quality=70 | 0,9770 | 0,0039 | 1,01 |
| JPEG | media | quality=50 | 0,9695 | 0,0038 | 1,76 |
| JPEG | forte | quality=20 | 0,9071 | 0,0066 | 8,00 |
| Desfoque | fraca | sigma=0.6 | 0,9870 | 0,0026 | 0,02 |
| Desfoque | media | sigma=1.0 | 0,9743 | 0,0022 | 1,28 |
| Desfoque | forte | sigma=1.8 | 0,8715 | 0,0319 | 11,56 |
| Ruído | fraca | stddev=5 | 0,9854 | 0,0015 | 0,17 |
| Ruído | media | stddev=10 | 0,9767 | 0,0015 | 1,04 |
| Ruído | forte | stddev=18 | 0,9399 | 0,0134 | 4,72 |
| Média das 12 |  |  | 0,9402 | 0,0057 | 4,69 |

Na última linha, o desvio é o desvio entre as seeds da média das 12 condições de cada seed.

## Média das 12 condições em cada seed

| Seed | F1-macro limpo | F1-macro estressado médio | Queda (pontos) |
|---|---|---|---|
| 42 | 0,9867 | 0,9426 | 4,41 |
| 43 | 0,9871 | 0,9337 | 5,34 |
| 44 | 0,9876 | 0,9443 | 4,33 |

## F1 por classe, média das 3 seeds

| Condição | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| Limpa | 0,9980 | 0,9993 | 0,9874 | 0,9993 | 0,9859 | 0,9839 | 0,9867 | 0,9656 | 0,9780 |
| Brilho e contraste, fraca | 0,9940 | 0,9993 | 0,9861 | 0,9993 | 0,9866 | 0,9841 | 0,9893 | 0,9667 | 0,9813 |
| Brilho e contraste, media | 0,9751 | 0,9934 | 0,9729 | 0,9960 | 0,8892 | 0,8655 | 0,9814 | 0,8772 | 0,9639 |
| Brilho e contraste, forte | 0,8984 | 0,9004 | 0,8926 | 0,9947 | 0,2744 | 0,5715 | 0,9078 | 0,4989 | 0,9045 |
| JPEG, fraca | 0,9940 | 0,9987 | 0,9820 | 0,9953 | 0,9660 | 0,9754 | 0,9708 | 0,9451 | 0,9658 |
| JPEG, media | 0,9933 | 0,9980 | 0,9846 | 0,9865 | 0,9531 | 0,9705 | 0,9548 | 0,9347 | 0,9499 |
| JPEG, forte | 0,9872 | 0,9960 | 0,9349 | 0,8121 | 0,8752 | 0,9258 | 0,8428 | 0,8838 | 0,9063 |
| Desfoque, fraca | 0,9980 | 1,0000 | 0,9827 | 0,9980 | 0,9853 | 0,9840 | 0,9880 | 0,9678 | 0,9790 |
| Desfoque, media | 0,9933 | 0,9987 | 0,9690 | 0,9927 | 0,9667 | 0,9708 | 0,9758 | 0,9385 | 0,9635 |
| Desfoque, forte | 0,9681 | 0,9104 | 0,8141 | 0,9659 | 0,8413 | 0,8520 | 0,9359 | 0,8055 | 0,7505 |
| Ruído, fraca | 0,9947 | 0,9973 | 0,9828 | 0,9980 | 0,9852 | 0,9804 | 0,9893 | 0,9601 | 0,9807 |
| Ruído, media | 0,9817 | 0,9927 | 0,9764 | 0,9980 | 0,9771 | 0,9615 | 0,9880 | 0,9354 | 0,9800 |
| Ruído, forte | 0,9168 | 0,9874 | 0,9264 | 0,9934 | 0,9102 | 0,9058 | 0,9737 | 0,8836 | 0,9621 |
