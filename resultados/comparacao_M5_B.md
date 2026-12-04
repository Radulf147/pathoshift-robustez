# Família B: M1, M4 e M5

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). O M5 é o M4 com as 9.000 imagens de treino limpas mais uma cópia de cada com defeito sorteado, 18.000 no total (notas/decisoes.md, D14).

Média das seeds 42, 43 e 44, com o desvio padrão amostral entre elas entre parênteses.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| B-M1 | 0,9898 (0,0009) | 0,8686 (0,0050) | 12,12 (0,47) | 8,64 (0,41) | 3,09 (0,96) | 6,45 (0,76) | 30,29 (1,99) |
| B-M4 | 0,9879 (0,0005) | 0,9834 (0,0004) | 0,44 (0,06) | 0,71 (0,07) | 0,49 (0,10) | 0,31 (0,04) | 0,26 (0,10) |
| B-M5 | 0,9888 (0,0019) | 0,9860 (0,0016) | 0,28 (0,06) | 0,47 (0,11) | 0,34 (0,16) | 0,16 (0,13) | 0,15 (0,06) |
