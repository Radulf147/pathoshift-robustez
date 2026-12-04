# Família A: M1, A-M2ab, M3 e M4

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). Aumentação do M3 e do M4 em notas/decisoes.md, D12. O M4 usa o pré-processamento do A-M2ab (D13).

Seed 42.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| A-M1 | 0,8833 | 0,5843 | 29,90 | 35,40 | 9,00 | 29,97 | 45,23 |
| A-M2ab | 0,8694 | 0,7342 | 13,52 | 20,51 | 10,08 | 14,53 | 8,95 |
| A-M3 | 0,8586 | 0,7822 | 7,65 | 14,76 | 3,56 | 8,98 | 3,28 |
| A-M4 | 0,8450 | 0,8007 | 4,43 | 10,03 | 2,82 | 5,33 | -0,45 |
