# A-M1: resumo dos três valores de C

Arquivo gerado por src/escolher_c.py. Ele só junta os números e não aplica a regra de escolha.

Regressão logística multinomial (solver lbfgs, random_state 42, max_iter 5000) sobre as 64 features padronizadas com a média e o desvio do treino. Treino com as 9.000 imagens do train.csv e F1 na validação limpa. O treino e a predição usam 1 thread do BLAS (src/features.py, treinar_classificador).

| C | F1-macro | Acurácia | Iterações | Treino (s) |
|---|---|---|---|---|
| 0,1 | 0,8426 | 0,8418 | 148 | 0,5 |
| 1,0 | 0,8686 | 0,8680 | 217 | 0,7 |
| 10,0 | 0,8833 | 0,8831 | 419 | 2,0 |

## F1 por classe

| C | ADI | BACK | DEB | LYM | MUC | MUS | NORM | STR | TUM |
|---|---|---|---|---|---|---|---|---|---|
| 0,1 | 0,9373 | 0,9569 | 0,7128 | 0,9839 | 0,8223 | 0,8171 | 0,8145 | 0,6820 | 0,8566 |
| 1,0 | 0,9581 | 0,9757 | 0,7645 | 0,9859 | 0,8519 | 0,8394 | 0,8521 | 0,7203 | 0,8692 |
| 10,0 | 0,9780 | 0,9880 | 0,7919 | 0,9920 | 0,8816 | 0,8402 | 0,8633 | 0,7422 | 0,8725 |
