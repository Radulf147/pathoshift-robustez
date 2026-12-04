# Bootstrap pareado do M5

Arquivo gerado por src/bootstrap.py, com o bootstrap pareado de notas/planejamento.md, seção 5. São 1.000 reamostragens com np.random.default_rng(42), cada uma com 2.250 imagens da validação sorteadas com reposição. Os dois modelos são medidos nas mesmas imagens sorteadas. Na validação estressada, as mesmas imagens valem para as 12 condições, e a diferença é entre as médias das 12. A diferença é o primeiro modelo menos o segundo, em pontos de F1-macro (1 ponto vale 0,01). O intervalo de 95% vai do percentil 2,5 ao 97,5 das 1.000 diferenças.

Na família B, a diferença e o intervalo usam a seed 42, e a coluna das seeds mostra a diferença sem reamostrar em cada seed. A diferença é consistente se o intervalo não contém zero e as três seeds apontam na mesma direção do intervalo. Na família A só há a seed 42, e basta o intervalo não conter zero. No B-M3 contra o A-M1, cada seed do B-M3 é comparada com o A-M1 da seed 42.

## 1. M5 contra o M4

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M5 menos A-M4 | limpa | +0,99 | [+0,34; +1,69] | não se aplica | não se aplica | sim |
| A-M5 menos A-M4 | estressada | +0,68 | [+0,38; +0,98] | não se aplica | não se aplica | sim |
| B-M5 menos B-M4 | limpa | +0,27 | [+0,001; +0,55] | +0,27; +0,18; -0,18 | não | não |
| B-M5 menos B-M4 | estressada | +0,38 | [+0,18; +0,58] | +0,38; +0,32; +0,06 | sim | sim |

## 2. M5 contra o M1

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M5 menos A-M1 | limpa | -2,84 | [-4,13; -1,52] | não se aplica | não se aplica | sim |
| A-M5 menos A-M1 | estressada | +22,32 | [+21,36; +23,35] | não se aplica | não se aplica | sim |
| B-M5 menos B-M1 | limpa | +0,05 | [-0,28; +0,39] | +0,05; +0,05; -0,40 | não | não |
| B-M5 menos B-M1 | estressada | +12,34 | [+11,93; +12,75] | +12,34; +11,80; +11,07 | sim | sim |

## 3. B-M3 contra A-M1

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| B-M3 menos A-M1 | limpa | +10,56 | [+9,35; +11,88] | +10,56; +10,56; +10,65 | sim | sim |
| B-M3 menos A-M1 | estressada | +40,02 | [+39,10; +40,95] | +40,02; +40,01; +40,02 | sim | sim |

## 4. B-M5 contra B-M3, os dois maiores F1 estressados (passo 3 da regra do D11)

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| B-M5 menos B-M3 | limpa | +0,13 | [-0,13; +0,40] | +0,13; +0,04; -0,31 | não | não |
| B-M5 menos B-M3 | estressada | +0,23 | [+0,08; +0,39] | +0,23; +0,26; -0,04 | não | não |
