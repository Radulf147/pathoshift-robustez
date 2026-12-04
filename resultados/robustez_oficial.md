# Robustez oficial

Arquivo gerado por src/avaliar.py. Robustez rodada depois do commit de congelamento (tag congelamento), uma vez por modelo e seed, só para relatar (notas/decisoes.md, D15 e D16). Cada uma das 2.250 imagens da validação recebe um defeito, com o tipo, os parâmetros e a seed da sua linha do robustness.csv: brilho e contraste (b = 0,15 e c = 1,20), JPEG (qualidade 35), desfoque (sigma 1,2) e ruído (desvio 12), cerca de 560 imagens de cada.

F1 limpo é o F1-macro na validação limpa, e F1 na robustez, o F1-macro nas 2.250 linhas do robustness.csv, conferido no avaliador oficial. As quedas estão em pontos (1 ponto vale 0,01). A queda na robustez é o F1 limpo menos o F1 na robustez, nas mesmas 2.250 imagens. A queda de cada tipo compara as mesmas imagens: o F1-macro delas na validação limpa menos o F1-macro delas com o defeito. Ao lado, a queda média nas 12 condições da validação estressada, a medida usada na escolha.

Família A: seed 42. Família B: média das seeds 42, 43 e 44, com o desvio padrão amostral entre elas entre parênteses. Modelo final: B-M3 (D15).

| Modelo | F1 limpo | F1 na robustez | Queda na robustez | Queda média na validação estressada | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|---|
| A-M1 | 0,8833 | 0,5444 | 33,89 | 29,90 | 44,96 | 9,83 | 30,38 | 62,09 |
| A-M2a | 0,8860 | 0,6851 | 20,09 | 18,66 | 44,17 | 2,80 | 27,44 | 10,95 |
| A-M2b | 0,8650 | 0,5725 | 29,25 | 25,45 | 38,06 | 12,62 | 22,67 | 49,31 |
| A-M2ab | 0,8694 | 0,7207 | 14,87 | 13,52 | 28,12 | 10,79 | 14,27 | 8,37 |
| A-M3 | 0,8586 | 0,7890 | 6,96 | 7,65 | 17,99 | 2,06 | 6,12 | 2,19 |
| A-M4 | 0,8450 | 0,7969 | 4,81 | 4,43 | 13,99 | 2,77 | 3,13 | -0,48 |
| A-M5 | 0,8549 | 0,8059 | 4,91 | 4,74 | 13,64 | 3,36 | 1,56 | 1,17 |
| B-M1 | 0,9898 (0,0009) | 0,9127 (0,0044) | 7,71 (0,40) | 12,12 (0,47) | 12,52 (1,62) | 3,64 (2,47) | 5,64 (0,66) | 9,35 (1,18) |
| B-M2a | 0,9871 (0,0005) | 0,9320 (0,0074) | 5,51 (0,71) | 4,69 (0,56) | 13,89 (2,41) | 3,88 (0,76) | 3,01 (0,32) | 2,04 (0,12) |
| B-M2b | 0,9883 (0,0005) | 0,9170 (0,0041) | 7,13 (0,37) | 7,09 (0,36) | 17,64 (0,59) | 4,09 (0,31) | 4,39 (0,89) | 3,58 (0,36) |
| B-M2ab | 0,9880 (0,0009) | 0,9294 (0,0024) | 5,87 (0,17) | 4,65 (0,11) | 16,02 (0,70) | 3,44 (0,58) | 2,84 (0,94) | 2,11 (0,45) |
| B-M3 | 0,9892 (0,0005) | 0,9845 (0,0011) | 0,47 (0,14) | 0,47 (0,05) | 0,35 (0,47) | 0,65 (0,45) | 0,47 (0,10) | 0,40 (0,53) |
| B-M4 | 0,9879 (0,0005) | 0,9840 (0,0016) | 0,38 (0,11) | 0,44 (0,06) | 0,65 (0,20) | 0,23 (0,42) | 0,12 (0,54) | 0,53 (0,16) |
| B-M5 | 0,9888 (0,0019) | 0,9867 (0,0019) | 0,21 (0,03) | 0,28 (0,06) | 0,41 (0,27) | -0,06 (0,28) | 0,30 (0,27) | 0,18 (0,31) |
