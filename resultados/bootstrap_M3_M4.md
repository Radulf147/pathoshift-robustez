# Bootstrap pareado do M3 e do M4

Arquivo gerado por src/bootstrap.py, com o bootstrap pareado de notas/planejamento.md, seção 5. São 1.000 reamostragens com np.random.default_rng(42), cada uma com 2.250 imagens da validação sorteadas com reposição. Os dois modelos são medidos nas mesmas imagens sorteadas. Na validação estressada, as mesmas imagens valem para as 12 condições, e a diferença é entre as médias das 12. A diferença é o primeiro modelo menos o segundo, em pontos de F1-macro (1 ponto vale 0,01). O intervalo de 95% vai do percentil 2,5 ao 97,5 das 1.000 diferenças.

Na família B, a diferença e o intervalo usam a seed 42, e a coluna das seeds mostra a diferença sem reamostrar em cada seed. A diferença é consistente se o intervalo não contém zero e as três seeds apontam na mesma direção do intervalo. Na família A só há a seed 42, e basta o intervalo não conter zero.

## 1. M3 contra o M1

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M3 menos A-M1 | limpa | -2,47 | [-3,54; -1,47] | não se aplica | não se aplica | sim |
| A-M3 menos A-M1 | estressada | +19,79 | [+18,94; +20,57] | não se aplica | não se aplica | sim |
| B-M3 menos B-M1 | limpa | -0,09 | [-0,44; +0,26] | -0,09; +0,001; -0,09 | não | não |
| B-M3 menos B-M1 | estressada | +12,11 | [+11,74; +12,50] | +12,11; +11,54; +11,11 | sim | sim |

## 2. M3 contra a variante do M2 do D13

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M3 menos A-M2ab | limpa | -1,08 | [-2,34; +0,14] | não se aplica | não se aplica | não |
| A-M3 menos A-M2ab | estressada | +4,79 | [+3,95; +5,64] | não se aplica | não se aplica | sim |
| B-M3 menos B-M2a | limpa | +0,22 | [-0,18; +0,62] | +0,22; +0,18; +0,22 | sim | não |
| B-M3 menos B-M2a | estressada | +4,19 | [+3,86; +4,53] | +4,19; +5,07; +4,02 | sim | sim |

## 3. M4 contra o M3

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M4 menos A-M3 | limpa | -1,36 | [-2,67; -0,02] | não se aplica | não se aplica | sim |
| A-M4 menos A-M3 | estressada | +1,85 | [+1,08; +2,65] | não se aplica | não se aplica | sim |
| B-M4 menos B-M3 | limpa | -0,13 | [-0,43; +0,18] | -0,13; -0,13; -0,13 | sim | não |
| B-M4 menos B-M3 | estressada | -0,15 | [-0,33; +0,01] | -0,15; -0,06; -0,10 | sim | não |

## 4. M4 contra a variante do M2 do D13

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M4 menos A-M2ab | limpa | -2,44 | [-3,41; -1,47] | não se aplica | não se aplica | sim |
| A-M4 menos A-M2ab | estressada | +6,64 | [+6,02; +7,24] | não se aplica | não se aplica | sim |
| B-M4 menos B-M2a | limpa | +0,09 | [-0,29; +0,45] | +0,09; +0,05; +0,09 | sim | não |
| B-M4 menos B-M2a | estressada | +4,04 | [+3,73; +4,38] | +4,04; +5,01; +3,92 | sim | sim |
