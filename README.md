# PathoShift

Trabalho da disciplina de Processamento de Imagem.

## Estrutura

```
pathoshift/
├── data/          # pacote da disciplina (fora do git)
├── docs/          # enunciado
├── notebooks/     # análise exploratória e resultados
├── src/           # scripts de treino e predição
├── modelos/       # modelos treinados (fora do git)
├── resultados/    # CSVs de predição, métricas, figuras, log
├── relatorio/
├── README.md
├── requirements.txt
└── .gitignore
```

## Configuração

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

## Entrega

Os CSVs entregues são `resultados/final/predictions_validation.csv` e `resultados/final/predictions_robustness.csv`, do modelo final B-M3 com a seed 42. Na mesma pasta ficam as métricas do avaliador oficial e o tempo de cada manifesto em CPU.

Cada decisão do trabalho (D1 a D17) está em `notas/decisoes.md`, com a data, registrada antes do resultado que ela usa. O log dos experimentos está em `resultados/log_experimentos.md`.

Para gerar os dois CSVs de novo, em CPU, com os pesos em `modelos/B-M3_seed42.pt` e o pacote de dados em `data/`:

```powershell
$env:CUDA_VISIBLE_DEVICES = "-1"
.\.venv\Scripts\python.exe src\gerar_entrega.py B-M3 42
```

No Linux e no Mac: `CUDA_VISIBLE_DEVICES=-1 python src/gerar_entrega.py B-M3 42`.

O script grava em `resultados/final/` e confere os dois CSVs no avaliador oficial, que precisa do Node.js. Se a pasta já tiver os entregáveis, ele para sem sobrescrever: mova a pasta antes de gerar de novo.
