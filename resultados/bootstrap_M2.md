# Bootstrap pareado das variantes do M2

Arquivo gerado por src/bootstrap.py, com o bootstrap pareado de notas/planejamento.md, seção 5. São 1.000 reamostragens com np.random.default_rng(42), cada uma com 2.250 imagens da validação sorteadas com reposição. Os dois modelos são medidos nas mesmas imagens sorteadas. Na validação estressada, as mesmas imagens valem para as 12 condições, e a diferença é entre as médias das 12. A diferença é o primeiro modelo menos o segundo, em pontos de F1-macro (1 ponto vale 0,01). O intervalo de 95% vai do percentil 2,5 ao 97,5 das 1.000 diferenças.

Na família B, a diferença e o intervalo usam a seed 42, e a coluna das seeds mostra a diferença sem reamostrar em cada seed. A diferença é consistente se o intervalo não contém zero e as três seeds apontam na mesma direção do intervalo. Na família A só há a seed 42, e basta o intervalo não conter zero. No B-M1 contra o A-M1, cada seed do B-M1 é comparada com o A-M1 da seed 42.

## 1. Variantes do M2 contra o M1 da família

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M2a menos A-M1 | limpa | +0,27 | [-0,47; +1,07] | não se aplica | não se aplica | não |
| A-M2a menos A-M1 | estressada | +11,51 | [+10,98; +11,98] | não se aplica | não se aplica | sim |
| A-M2b menos A-M1 | limpa | -1,83 | [-2,95; -0,70] | não se aplica | não se aplica | sim |
| A-M2b menos A-M1 | estressada | +2,62 | [+1,90; +3,37] | não se aplica | não se aplica | sim |
| A-M2ab menos A-M1 | limpa | -1,39 | [-2,58; -0,12] | não se aplica | não se aplica | sim |
| A-M2ab menos A-M1 | estressada | +14,99 | [+14,17; +15,89] | não se aplica | não se aplica | sim |
| B-M2a menos B-M1 | limpa | -0,31 | [-0,64; -0,005] | -0,31; -0,18; -0,31 | sim | sim |
| B-M2a menos B-M1 | estressada | +7,93 | [+7,65; +8,18] | +7,93; +6,47; +7,09 | sim | sim |
| B-M2b menos B-M1 | limpa | -0,18 | [-0,57; +0,18] | -0,18; +0,001; -0,27 | não | não |
| B-M2b menos B-M1 | estressada | +5,32 | [+5,01; +5,66] | +5,32; +5,29; +4,05 | sim | sim |
| B-M2ab menos B-M1 | limpa | -0,27 | [-0,67; +0,13] | -0,27; -0,09; -0,18 | sim | não |
| B-M2ab menos B-M1 | estressada | +7,72 | [+7,40; +8,04] | +7,72; +7,15; +7,02 | sim | sim |

## 2. M2ab contra M2a

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| A-M2ab menos A-M2a | estressada | +3,49 | [+2,70; +4,32] | não se aplica | não se aplica | sim |
| B-M2ab menos B-M2a | estressada | -0,21 | [-0,49; +0,07] | -0,21; +0,69; -0,06 | não | não |

## 3. Família B contra família A

| Comparação | Validação | Diferença (seed 42) | Intervalo de 95% | Diferença nas seeds 42, 43 e 44 | Mesma direção nas 3 seeds | Consistente |
| --- | --- | --- | --- | --- | --- | --- |
| B-M1 menos A-M1 | limpa | +10,65 | [+9,50; +11,88] | +10,65; +10,56; +10,74 | sim | sim |
| B-M1 menos A-M1 | estressada | +27,91 | [+27,06; +28,81] | +27,91; +28,47; +28,91 | sim | sim |
