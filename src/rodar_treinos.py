# Roda em sequencia, para cada seed e cada modelo da familia B: o treino, a predicao da
# validacao limpa e a da validacao estressada. Depois junta os resumos.
# Uso: python src/rodar_treinos.py <modelo> [<modelo> ...], por exemplo
#   python src/rodar_treinos.py B-M3 B-M4
#   python src/rodar_treinos.py B-M5
# Retoma de onde parou: cada passo e pulado se o arquivo que ele grava por ultimo ja existe.
# A ordem e seed por seed (42 de todos os modelos, depois 43, depois 44), para uma rodada
# interrompida deixar a comparacao completa pelo menos numa seed.

import subprocess
import sys
import time
from pathlib import Path

from avaliar import SEEDS_B
from config import MODELOS_B, PASTA_MODELOS, PASTA_RESULTADOS

PASTA_SRC = Path(__file__).resolve().parent


def rodar(argumentos):
    # cada passo roda num processo novo, que libera a memoria da GPU ao terminar
    inicio = time.perf_counter()
    print(f"\n[{time.strftime('%H:%M:%S')}] python {' '.join(argumentos)}", flush=True)
    subprocess.run([sys.executable, str(PASTA_SRC / argumentos[0])] + argumentos[1:], check=True)
    print(f"[{time.strftime('%H:%M:%S')}] terminou em {(time.perf_counter() - inicio) / 60:.1f} min",
          flush=True)


def main():
    modelos = sys.argv[1:]
    if not modelos or any(m not in MODELOS_B for m in modelos):
        sys.exit(f"uso: python src/rodar_treinos.py <modelo> [<modelo> ...], com os modelos "
                 f"entre {list(MODELOS_B)}")
    inicio = time.perf_counter()
    for seed in SEEDS_B:
        for modelo in modelos:
            pasta = PASTA_RESULTADOS / modelo / f"seed{seed}"
            if not (PASTA_MODELOS / f"{modelo}_seed{seed}.pt").exists():
                rodar(["treinar.py", modelo, str(seed)])
            if not (pasta / "metricas_validation.json").exists():
                rodar(["prever.py", modelo, str(seed)])
            if not (pasta / "metricas_val_estressada.csv").exists():
                rodar(["prever.py", modelo, str(seed), "estressada"])
            print(f"== {modelo}, seed {seed}: pronto", flush=True)

    for modelo in modelos:
        rodar(["avaliar.py", "resumo", modelo])
    # a tabela do M5 quando algum modelo tem copias, a do M3 e do M4 quando tem a aumentacao
    # do D12, se nao a do M2
    aumentacoes = [MODELOS_B[m]["aumentacao"] for m in modelos]
    if "copia" in aumentacoes:
        grupo = "M5"
    elif "metade" in aumentacoes:
        grupo = "M3"
    else:
        grupo = "M2"
    rodar(["avaliar.py", "comparar", "B", grupo])
    print(f"\ntudo pronto em {(time.perf_counter() - inicio) / 3600:.1f} h")


if __name__ == "__main__":
    main()
