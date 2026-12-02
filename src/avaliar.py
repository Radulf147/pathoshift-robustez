# Avaliacao. Por enquanto so chama o avaliador oficial. As metricas da
# validacao estressada entram aqui na etapa 1.4.

import json
import subprocess
import sys

from config import PASTA_KIT, PASTA_MANIFESTOS


def rodar_avaliador(manifesto, predicoes, saida):
    # o avaliador grava as metricas em saida e recusa o CSV com codigo diferente de 0
    r = subprocess.run(["node", PASTA_KIT / "evaluate_pathoshift_crc.mjs",
                        "--manifest", PASTA_MANIFESTOS / manifesto,
                        "--predictions", predicoes, "--output", saida],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"o avaliador recusou {predicoes} (codigo {r.returncode}): {r.stderr}")
    with open(saida, encoding="utf-8") as f:
        return json.load(f)
