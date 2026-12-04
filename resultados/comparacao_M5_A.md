# Família A: M1, M4 e M5

Arquivo gerado por src/avaliar.py. F1-macro na validação limpa, média do F1-macro nas 12 condições da validação estressada e queda média em pontos (1 ponto vale 0,01), no total e por tipo de defeito (média das 3 intensidades). O M5 é o M4 com as 9.000 imagens de treino limpas mais uma cópia de cada com defeito sorteado, 18.000 no total (notas/decisoes.md, D14).

Seed 42.

| Modelo | F1 limpo | F1 estressado médio | Queda média | Queda brilho e contraste | Queda JPEG | Queda desfoque | Queda ruído |
|---|---|---|---|---|---|---|---|
| A-M1 | 0,8833 | 0,5843 | 29,90 | 35,40 | 9,00 | 29,97 | 45,23 |
| A-M4 | 0,8450 | 0,8007 | 4,43 | 10,03 | 2,82 | 5,33 | -0,45 |
| A-M5 | 0,8549 | 0,8075 | 4,74 | 9,52 | 3,52 | 5,39 | 0,53 |
