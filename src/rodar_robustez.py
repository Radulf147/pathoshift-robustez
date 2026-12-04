# Roda a robustez oficial (notas/decisoes.md, D16) em todos os modelos e seeds, uma vez cada,
# e monta a tabela resultados/robustez_oficial.md. So depois do commit de congelamento.
# Uso: python src/rodar_robustez.py
# Familia A: calcula as features do robustness.csv uma vez por pre-processamento (o M3, o M4
# e o M5 usam o cache do modelo sem aumentacao) e preve em CPU, com a seed 42.
# Familia B: preve na GPU, com as seeds 42, 43 e 44.
# Retoma de onde parou: pula o modelo e seed que ja tem metricas_robustness.csv. O prever.py
# tambem se recusa a rodar de novo, entao nenhum modelo e seed roda duas vezes.

import time

from avaliar import SEEDS_B
from config import MODELOS_A, MODELOS_B, PASTA_RESULTADOS, SEED
from features import arquivo_cache
from rodar_treinos import rodar


def pronto(modelo, seed):
    return (PASTA_RESULTADOS / modelo / f"seed{seed}" / "metricas_robustness.csv").exists()


def main():
    inicio = time.perf_counter()
    for modelo in MODELOS_A:
        if not arquivo_cache("robustez", MODELOS_A[modelo]["preproc"]).exists():
            rodar(["features.py", modelo, "robustez"])
        if not pronto(modelo, SEED):
            rodar(["prever.py", modelo, str(SEED), "robustez"])
    for modelo in MODELOS_B:
        for seed in SEEDS_B:
            if not pronto(modelo, seed):
                rodar(["prever.py", modelo, str(seed), "robustez"])
    rodar(["avaliar.py", "robustez"])
    print(f"\ntudo pronto em {(time.perf_counter() - inicio) / 60:.1f} min")


if __name__ == "__main__":
    main()
