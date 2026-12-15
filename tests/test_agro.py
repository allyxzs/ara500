import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from agro.core import (DATA_REFERENCIA_DEMO, Fazenda, Insumo, RegistroClima,
                       Talhao, fazenda_exemplo)
from agro.grafico import grafico_svg
from agro.report import relatorio
from agro.server import criar_servidor, resumo

RAIZ = Path(__file__).resolve().parent.parent


class TestCore(unittest.TestCase):
    def setUp(self):
        self.f = fazenda_exemplo()
        self.ref = DATA_REFERENCIA_DEMO

    def test_area_e_custos(self):
        self.assertAlmostEqual(self.f.area_total_ha, 71.7)
        self.assertEqual(self.f.custo_talhao("Talhão do Rio"), 85680)
        self.assertAlmostEqual(self.f.custo_por_ha("Talhão do Rio"), 2040.0)
        self.assertEqual(self.f.custo_total, 142980)

    def test_chuva(self):
        self.assertEqual(self.f.chuva_por_mes(),
                         {"2026-10": 30.5, "2026-11": 64.5, "2026-12": 0.0})
        self.assertEqual(self.f.chuva_acumulada(), 95.0)
        self.assertEqual(self.f.dias_sem_chuva(self.ref), 18)

    def test_ciclo_e_colheita(self):
        horta = self.f.talhao("Horta da Sede")
        self.assertEqual(horta.dias_para_colheita(self.ref), 5)
        self.assertTrue(0 < horta.progresso(self.ref) < 1)

    def test_alertas_demo(self):
        avisos = self.f.alertas(self.ref)
        texto = "\n".join(avisos)
        self.assertIn("Seca: 18 dias", texto)
        self.assertIn("Colheita perto: Horta da Sede", texto)
        self.assertIn("Calor: máxima de 35.0 °C", texto)

    def test_alerta_custo_acima_da_meta(self):
        f = Fazenda()
        f.adicionar_talhao(Talhao("A", "Café", 10, "2026-01-01",
                                  "2026-12-01", meta_custo_ha=1000))
        f.registrar_insumo(Insumo("2026-02-01", "A", "Adubo", 1, "t", 15000))
        self.assertTrue(any("Custo acima da meta" in a
                            for a in f.alertas(date(2026, 6, 1))))

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            Talhao("X", "Soja", 0, "2026-01-01", "2026-06-01")
        with self.assertRaises(ValueError):
            Talhao("X", "Soja", 1, "2026-06-01", "2026-01-01")
        with self.assertRaises(ValueError):
            RegistroClima("2026-01-01", -1)
        with self.assertRaises(KeyError):
            self.f.registrar_insumo(
                Insumo("2026-01-01", "Inexistente", "Adubo", 1, "t", 10))
        with self.assertRaises(ValueError):
            self.f.adicionar_talhao(
                Talhao("Talhão do Rio", "Milho", 1, "2026-01-01", "2026-06-01"))

    def test_clima_substitui_mesmo_dia(self):
        self.f.registrar_clima(RegistroClima("2026-12-02", 7.5))
        self.assertEqual(self.f.chuva_acumulada(), 102.5)

    def test_persistencia_roundtrip(self):
        dados = self.f.para_dict()
        outra = Fazenda.de_dict(json.loads(json.dumps(dados)))
        self.assertEqual(outra.para_dict(), dados)

    def test_exemplo_do_repo(self):
        f = Fazenda.carregar(RAIZ / "exemplo" / "fazenda.json")
        self.assertEqual(f.custo_total, self.f.custo_total)
        self.assertEqual(f.chuva_acumulada(), 95.0)

    def test_relatorio_e_grafico(self):
        texto = relatorio(self.f, self.ref)
        self.assertIn("71.7 ha", texto)
        self.assertIn("R$ 142.980,00", texto)
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())  # determinístico
        self.assertEqual(svg, (RAIZ / "assets" / "grafico.svg")
                         .read_text(encoding="utf-8"))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(fazenda_exemplo(),
                                      DATA_REFERENCIA_DEMO, porta=0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _req(self, caminho, dados=None, metodo=None):
        url = f"http://127.0.0.1:{self.porta}{caminho}"
        corpo = json.dumps(dados).encode() if dados is not None else None
        req = urllib.request.Request(url, data=corpo, method=metodo,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_pagina_e_resumo(self):
        codigo, html = self._req("/")
        self.assertEqual(codigo, 200)
        self.assertIn("Agro &amp; Campo", html)
        codigo, corpo = self._req("/api/resumo")
        dados = json.loads(corpo)
        self.assertEqual(codigo, 200)
        self.assertEqual(dados["chuva_total_mm"], 95.0)
        self.assertEqual(len(dados["talhoes"]), 3)

    def test_post_clima_e_erros(self):
        codigo, _ = self._req("/api/clima",
                              {"data": "2026-12-10", "chuva_mm": 4.0},
                              metodo="POST")
        self.assertEqual(codigo, 200)
        codigo, _ = self._req("/api/clima",
                              {"data": "2026-12-11", "chuva_mm": -2},
                              metodo="POST")
        self.assertEqual(codigo, 400)
        codigo, _ = self._req("/nada")
        self.assertEqual(codigo, 404)
        codigo, _ = self._req("/api/resumo", metodo="DELETE")
        self.assertEqual(codigo, 405)

    def test_resumo_direto(self):
        dados = resumo(fazenda_exemplo(), DATA_REFERENCIA_DEMO)
        self.assertEqual(dados["dias_sem_chuva"], 18)


if __name__ == "__main__":
    unittest.main()
