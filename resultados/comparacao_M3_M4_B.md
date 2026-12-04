# Família B: M1, B-M2a, M3 e M4

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). Aumentação do M3 e do M4 em notas/decisoes.md, D12. O M4 usa o pré-processamento do B-M2a (D13).

Média das seeds 42, 43 e 44, com o desvio padrão amostral entre elas entre parênteses.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| B-M1 | 0,9898 (0,0009) | 0,8686 (0,0050) | 12,12 (0,47) | 8,64 (0,41) | 3,09 (0,96) | 6,45 (0,76) | 30,29 (1,99) |
| B-M2a | 0,9871 (0,0005) | 0,9402 (0,0057) | 4,69 (0,56) | 8,92 (0,74) | 3,59 (0,33) | 4,28 (1,01) | 1,98 (0,38) |
| B-M3 | 0,9892 (0,0005) | 0,9845 (0,0001) | 0,47 (0,05) | 0,52 (0,11) | 0,62 (0,08) | 0,45 (0,09) | 0,31 (0,05) |
| B-M4 | 0,9879 (0,0005) | 0,9834 (0,0004) | 0,44 (0,06) | 0,71 (0,07) | 0,49 (0,10) | 0,31 (0,04) | 0,26 (0,10) |
