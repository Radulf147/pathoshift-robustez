# Família B: M1 e variantes do M2

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). Pré-processamento do M2 em notas/decisoes.md, D10.

Média das seeds 42, 43 e 44, com o desvio padrão amostral entre elas entre parênteses.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| B-M1 | 0,9898 (0,0009) | 0,8686 (0,0050) | 12,12 (0,47) | 8,64 (0,41) | 3,09 (0,96) | 6,45 (0,76) | 30,29 (1,99) |
| B-M2a | 0,9871 (0,0005) | 0,9402 (0,0057) | 4,69 (0,56) | 8,92 (0,74) | 3,59 (0,33) | 4,28 (1,01) | 1,98 (0,38) |
| B-M2b | 0,9883 (0,0005) | 0,9175 (0,0041) | 7,09 (0,36) | 11,69 (0,80) | 4,13 (0,57) | 5,39 (0,67) | 7,13 (1,14) |
| B-M2ab | 0,9880 (0,0009) | 0,9416 (0,0018) | 4,65 (0,11) | 9,72 (0,18) | 3,76 (0,50) | 3,45 (0,21) | 1,66 (0,10) |
