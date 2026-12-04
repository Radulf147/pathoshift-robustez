# Família A: M1 e variantes do M2

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). Pré-processamento do M2 em notas/decisoes.md, D10.

Seed 42.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| A-M1 | 0,8833 | 0,5843 | 29,90 | 35,40 | 9,00 | 29,97 | 45,23 |
| A-M2a | 0,8860 | 0,6994 | 18,66 | 34,27 | 4,43 | 24,75 | 11,21 |
| A-M2b | 0,8650 | 0,6105 | 25,45 | 27,58 | 12,84 | 21,27 | 40,12 |
| A-M2ab | 0,8694 | 0,7342 | 13,52 | 20,51 | 10,08 | 14,53 | 8,95 |
