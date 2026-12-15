"""Servidor local (127.0.0.1:5000) e API JSON do caderno de campo."""
from __future__ import annotations

import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import Insumo, RegistroClima, Talhao, fazenda_exemplo
from .web import pagina


def resumo(fazenda, referencia):
    return {
        "fazenda": fazenda.nome,
        "referencia": referencia.isoformat(),
        "area_total_ha": fazenda.area_total_ha,
        "custo_total": fazenda.custo_total,
        "talhoes": [
            {
                "nome": t.nome, "cultura": t.cultura, "area_ha": t.area_ha,
                "plantio": t.plantio.isoformat(),
                "colheita_prevista": t.colheita_prevista.isoformat(),
                "dias_para_colheita": t.dias_para_colheita(referencia),
                "progresso": round(t.progresso(referencia), 4),
                "custo": fazenda.custo_talhao(t.nome),
                "custo_por_ha": round(fazenda.custo_por_ha(t.nome), 2),
            }
            for t in fazenda.talhoes
        ],
        "chuva_por_mes": fazenda.chuva_por_mes(),
        "chuva_total_mm": fazenda.chuva_acumulada(),
        "dias_sem_chuva": fazenda.dias_sem_chuva(referencia),
        "alertas": fazenda.alertas(referencia),
    }


def criar_servidor(fazenda=None, referencia=None, porta=5000):
    estado = {
        "fazenda": fazenda if fazenda is not None else fazenda_exemplo(),
        "referencia": referencia or date.today(),
    }

    class Manipulador(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio no terminal
            pass

        def _json(self, codigo, objeto):
            corpo = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _ler_json(self):
            tamanho = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(tamanho) or b"{}")

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                corpo = pagina(estado["fazenda"],
                               estado["referencia"]).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            elif self.path == "/api/resumo":
                self._json(200, resumo(estado["fazenda"], estado["referencia"]))
            else:
                self._json(404, {"erro": "caminho não encontrado"})

        def do_POST(self):
            rotas = {
                "/api/talhoes": (Talhao, estado["fazenda"].adicionar_talhao),
                "/api/insumos": (Insumo, estado["fazenda"].registrar_insumo),
                "/api/clima": (RegistroClima, estado["fazenda"].registrar_clima),
            }
            if self.path not in rotas:
                self._json(404, {"erro": "caminho não encontrado"})
                return
            classe, registrar = rotas[self.path]
            try:
                registrar(classe(**self._ler_json()))
            except (ValueError, KeyError, TypeError) as exc:
                self._json(400, {"erro": str(exc)})
                return
            self._json(200, resumo(estado["fazenda"], estado["referencia"]))

        def _metodo_nao_permitido(self):
            self._json(405, {"erro": "método não permitido"})

        do_PUT = _metodo_nao_permitido
        do_DELETE = _metodo_nao_permitido
        do_PATCH = _metodo_nao_permitido

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=5000):
    servidor = criar_servidor(porta=porta)
    print(f"ARA 500 Agro & Campo em http://127.0.0.1:{porta}/ (Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
