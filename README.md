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
├── CLAUDE.md
├── README.md
├── requirements.txt
└── .gitignore
```

## Configuração

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Coloque o pacote de dados da disciplina em `data/`.
