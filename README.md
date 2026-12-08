# PathoShift

Trabalho da disciplina de Processamento de Imagem. O código e os resultados estão em https://github.com/Radulf147/pathoshift-robustez.

## Estrutura

```
pathoshift/
├── data/          # pacote da disciplina (fora do git)
├── docs/          # enunciado
├── notebooks/     # análise exploratória e resultados
├── src/           # scripts de treino e predição
├── modelos/       # modelos treinados (fora do git, na release Pesos dos modelos)
├── resultados/    # CSVs de predição, métricas, figuras, log
├── relatorio/
├── README.md
├── requirements.txt
└── .gitignore
```

## Configuração

Usamos o Python 3.12.10 e o Node.js 26.8.1. O Node só roda o avaliador oficial (`evaluate_pathoshift_crc.mjs`, do pacote de dados). As versões das bibliotecas estão fixas no requirements.txt e no requirements-extras.txt.

Primeiro, crie e ative o ambiente:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Linux e no Mac, o comando para ativar é `source .venv/bin/activate`.

Depois, escolha uma das duas instalações. Nas duas, primeiro vem o PyTorch, na mesma versão do requirements.txt, e depois o resto.

Só CPU, em qualquer sistema. Basta para a predição e a avaliação:

```powershell
pip install torch==2.15.0 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

Não há versão do PyTorch 2.15.0 para Mac com Intel.

Com GPU NVIDIA, para treinar a CNN:

```powershell
pip install torch==2.15.0 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu132
pip install -r requirements.txt
```

O pip aceita as versões 2.15.0+cpu e 2.15.0+cu132 como 2.15.0 e não troca o torch no segundo comando. Usamos o cu132 porque o driver do nosso notebook vai até o CUDA 13.3. Para ver o limite do seu driver, rode `nvidia-smi`.

O notebook 03, só com as visualizações da apresentação, precisa também de `pip install -r requirements-extras.txt`. O resto do trabalho não usa esses pacotes.

Coloque o pacote de dados da disciplina em `data/`.

## Seed e configuração principal

A seed é 42 em random, numpy, scikit-learn e torch. A família A usa só a seed 42, e a família B, as seeds 42, 43 e 44. O modelo final é o B-M3 com a seed 42 (D15). Os valores abaixo estão em `src/config.py`.

- Família A: 64 features por imagem e regressão logística multinomial com C = 10 (D9).
- Família B: EfficientNet-B0 com pesos do ImageNet e uma camada final nova de 9 saídas, normalização do ImageNet, espelhamentos e giros de 90 graus, 20 épocas, lote 64, AdamW com taxa 1e-4 e decaimento 1e-4, taxa em cosseno, precisão mista na GPU e o modelo da última época.
- Pré-processamento do M2 (D10): técnica A, filtro gaussiano com sigma 0,8; técnica B, alongamento linear de contraste entre os percentis 1 e 99.
- Aumentação do M3 e do M4 (D12): cada imagem de treino recebe, com chance de 50%, um defeito de tipo sorteado, com intensidade uniforme nas faixas b de -0,20 a 0,20 e c de 0,80 a 1,40, q de 15 a 90, sigma de 0,3 a 2,0 e desvio do ruído de 2 a 20. O M5 (D14) usa as 9.000 imagens limpas mais uma cópia de cada, sempre com defeito.

## Comandos

Com o ambiente ativado, da raiz do repositório. O treino da família B usa a GPU se houver.

Checagem dos dados, testes e lista da validação estressada:

```powershell
python src/checar_dados.py
python src/testar_perturbacoes.py
python src/testar_preprocessamento.py
python src/gerar_val_estressada.py
```

Família A, um modelo por vez, na ordem A-M1, A-M2a, A-M2b, A-M2ab, A-M3, A-M4 e A-M5 (o M3 usa o cache do A-M1, e o M4 e o M5, o do A-M2ab). Por exemplo, para o A-M1:

```powershell
python src/features.py A-M1
python src/treinar.py A-M1 42
python src/prever.py A-M1 42
python src/prever.py A-M1 42 estressada
python src/avaliar.py resumo A-M1
```

Família B: treino, predição da validação limpa e da estressada e resumo, nas seeds 42, 43 e 44:

```powershell
python src/rodar_treinos.py B-M1 B-M2a B-M2b B-M2ab B-M3 B-M4 B-M5
```

Comparação de cada família (A ou B) em cada grupo (M2, M3 ou M5) e bootstrap:

```powershell
python src/avaliar.py comparar A M2
python src/avaliar.py comparar B M2
python src/avaliar.py comparar A M3
python src/avaliar.py comparar B M3
python src/avaliar.py comparar A M5
python src/avaliar.py comparar B M5
python src/bootstrap.py M2
python src/bootstrap.py M3
python src/bootstrap.py M5
```

Robustez oficial, só depois do commit de congelamento (D16):

```powershell
python src/rodar_robustez.py
python src/avaliar.py robustez
```

Notebooks, na ordem, de dentro da pasta `notebooks/`. O 03 precisa do requirements-extras.txt e dos pesos de `modelos/demo/`, gerados por `python src/treino_demo.py` na GPU ou baixados da release Pesos dos modelos, no `demo.zip`:

```powershell
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_analise_inicial.ipynb
jupyter nbconvert --to notebook --execute --inplace 02_resultados.ipynb
jupyter nbconvert --to notebook --execute --inplace 03_visualizacoes.ipynb
```

Conferência dos números do relatório: `python src/conferir_relatorio.py --contexto`.

## Entrega

Os CSVs entregues são `resultados/final/predictions_validation.csv` e `resultados/final/predictions_robustness.csv`, do modelo final B-M3 com a seed 42. Na mesma pasta ficam as métricas do avaliador oficial e o tempo de cada manifesto em CPU.

Cada decisão do trabalho (D1 a D17) está em `notas/decisoes.md`, com a data, registrada antes do resultado que ela usa. O log dos experimentos está em `resultados/log_experimentos.md`.

Os pesos não vão para o git. Todos estão na release Pesos dos modelos, em https://github.com/Radulf147/pathoshift-robustez/releases/tag/pesos-dos-modelos. Para gerar os CSVs, basta baixar o `B-M3_seed42.pt` e colocar em `modelos/`. O zip entregue na disciplina já traz esse arquivo.

Para gerar os dois CSVs de novo, em CPU, com os pesos em `modelos/B-M3_seed42.pt` e o pacote de dados em `data/`:

```powershell
$env:CUDA_VISIBLE_DEVICES = "-1"
.\.venv\Scripts\python.exe src\gerar_entrega.py B-M3 42
```

No Linux e no Mac: `CUDA_VISIBLE_DEVICES=-1 python src/gerar_entrega.py B-M3 42`.

No Windows, a GPU se esconde com `CUDA_VISIBLE_DEVICES=-1`. Com a variável vazia, o torch ainda vê a GPU, e o script para.

Gerar os CSVs só precisa do requirements.txt, com o PyTorch só de CPU, e do Node.js. Num ambiente novo, instalado só assim, o ambiente ocupou 1,34 GiB, e os dois CSVs saíram iguais aos entregues, sem baixar nada da internet.

O script grava em `resultados/final/` e confere os dois CSVs no avaliador oficial, que precisa do Node.js. Se a pasta já tiver os entregáveis, ele para sem sobrescrever: mova a pasta antes de gerar de novo.
