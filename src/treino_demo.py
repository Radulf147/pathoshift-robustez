# Treino de demonstracao (notas/decisoes.md, D17): treina de novo o B-M1 seed 42 com a mesma
# receita, gravando os pesos antes do treino (epoca 0, so o ImageNet) e no fim de cada epoca
# em modelos/demo/, fora do git. Nao entra nos resultados: so serve para a animacao do
# notebook 03. No fim, compara com o treino original.
# Uso, na GPU: .venv\Scripts\python.exe src\treino_demo.py

import sys

import numpy as np
import pandas as pd
import torch

from cnn import carregar_modelo, criar_loader, escolher_device, prever, salvar_pesos, treinar
from config import ARQUITETURA, CLASSES, LOTE, PASTA_MODELOS, PASTA_RESULTADOS, TAXA
from treinar import montar_dados_b

MODELO = "B-M1"
SEED_DEMO = 42
PASTA_DEMO = PASTA_MODELOS / "demo"


def arquivo_epoca(epoca):
    return PASTA_DEMO / f"{MODELO}_seed{SEED_DEMO}_epoca{epoca:02d}.pt"


def comparar_com_original(rede, curva, validacao, device):
    pasta = PASTA_RESULTADOS / MODELO / f"seed{SEED_DEMO}"
    original = pd.read_csv(pasta / "curva.csv")
    diferenca = (curva["f1_macro"] - original["f1_macro"]).abs()
    print(f"F1-macro da epoca 20: {curva['f1_macro'].iloc[-1]:.4f} na demonstracao e "
          f"{original['f1_macro'].iloc[-1]:.4f} no original. Maior diferenca entre as "
          f"curvas: {diferenca.max():.6f}")

    # classes previstas pelos pesos da epoca 20 contra as do treino original
    previstos = prever(rede, criar_loader(validacao, LOTE, device, SEED_DEMO), device).argmax(axis=1)
    antigos = pd.read_csv(pasta / "predictions_validation.csv")["predicted_label"]
    mudam = int((np.array(CLASSES)[previstos] != antigos.to_numpy()).sum())
    print(f"imagens da validacao que mudam de classe contra o original: {mudam}")

    # pesos da epoca 20 contra os pesos originais
    pesos = torch.load(PASTA_MODELOS / f"{MODELO}_seed{SEED_DEMO}.pt", map_location="cpu")
    maior = max(float((rede.state_dict()[nome].float().cpu() - valor.float()).abs().max())
                for nome, valor in pesos.items())
    print(f"maior diferenca entre os pesos da epoca 20 e os originais: {maior:.2e}")
    pd.DataFrame([{"f1_epoca20": curva["f1_macro"].iloc[-1],
                   "f1_epoca20_original": original["f1_macro"].iloc[-1],
                   "maior_diferenca_curva": diferenca.max(), "mudam_de_classe": mudam,
                   "maior_diferenca_pesos": maior}]).to_csv(PASTA_DEMO / "comparacao.csv", index=False)


def main():
    device = escolher_device()
    if device.type != "cuda":
        sys.exit("o treino de demonstracao usa a GPU, e nenhuma foi encontrada")
    if (PASTA_DEMO / "curva.csv").exists():
        sys.exit("o treino de demonstracao ja foi feito. Para refazer, guarde modelos/demo/ com outro nome")
    PASTA_DEMO.mkdir(parents=True, exist_ok=True)

    def guardar(epoca, rede):
        salvar_pesos(rede, arquivo_epoca(epoca))

    treino, validacao = montar_dados_b(MODELO)
    print(f"== demonstracao: {MODELO}, seed {SEED_DEMO}, pesos de cada epoca em modelos/demo/", flush=True)
    rede, curva = treinar(ARQUITETURA, TAXA, SEED_DEMO, treino, validacao, device,
                          depois_da_epoca=guardar)
    curva.to_csv(PASTA_DEMO / "curva.csv", index=False)
    comparar_com_original(rede, curva, validacao, device)
    # confere que o arquivo da epoca 20 le de volta igual ao modelo da memoria
    lido = carregar_modelo(ARQUITETURA, arquivo_epoca(20), device)
    assert all(torch.equal(lido.state_dict()[k], v) for k, v in rede.state_dict().items())
    print(f"treino em {curva['segundos'].sum() / 60:.1f} min")


if __name__ == "__main__":
    main()
