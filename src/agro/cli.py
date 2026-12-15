"""CLI do ARA 500: demo, serve, relatorio e grafico."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from .core import DATA_REFERENCIA_DEMO, Fazenda, fazenda_exemplo
from .grafico import grafico_svg
from .report import relatorio
from .server import servir

USO = """ARA 500 · Agro & Campo — gestão da fazenda, safras, clima e insumos

Uso:
  ara500 demo                 relatório da fazenda de exemplo (offline)
  ara500 serve [porta]        caderno de campo em http://127.0.0.1:5000/
  ara500 relatorio [arq.json] relatório da sua fazenda (JSON) ou do exemplo
  ara500 grafico [saida.svg]  gráfico SVG (padrão: assets/grafico.svg)
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    comando = argv[0] if argv else "demo"
    if comando == "demo":
        print(relatorio(fazenda_exemplo(), DATA_REFERENCIA_DEMO), end="")
    elif comando == "serve":
        servir(int(argv[1]) if len(argv) > 1 else 5000)
    elif comando == "relatorio":
        if len(argv) > 1:
            print(relatorio(Fazenda.carregar(argv[1]), date.today()), end="")
        else:
            print(relatorio(fazenda_exemplo(), DATA_REFERENCIA_DEMO), end="")
    elif comando == "grafico":
        destino = Path(argv[1]) if len(argv) > 1 else Path("assets/grafico.svg")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(grafico_svg(), encoding="utf-8")
        print(f"gráfico escrito em {destino}")
    elif comando in ("-h", "--help", "ajuda"):
        print(USO)
    else:
        print(USO, file=sys.stderr)
        return 2
    return 0
