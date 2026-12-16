import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from quimica_essencial import PORTA_PADRAO
from quimica_essencial.cli import executar_demo, gerar_grafico_svg, texto_demo
from quimica_essencial.core import (
    ErroQuimica,
    analisar_formula,
    balancear_reacao,
    moles_de_gramas,
)
from quimica_essencial.server import criar_servidor


class TestFormulas(unittest.TestCase):
    def test_agua(self):
        a = analisar_formula("H2O")
        self.assertEqual(a["totalAtomos"], 3)
        self.assertAlmostEqual(a["massaMolar"], 18.015, places=2)

    def test_glicose_e_composicao(self):
        a = analisar_formula("C6H12O6")
        self.assertEqual(a["totalAtomos"], 24)
        self.assertAlmostEqual(a["massaMolar"], 180.156, places=2)
        soma = sum(e["percentualMassa"] for e in a["elementos"])
        self.assertAlmostEqual(soma, 100.0, places=1)

    def test_parenteses_multiplicam(self):
        a = analisar_formula("Ca(OH)2")
        atomos = {e["simbolo"]: e["atomos"] for e in a["elementos"]}
        self.assertEqual(atomos, {"Ca": 1, "O": 2, "H": 2})
        self.assertAlmostEqual(a["massaMolar"], 74.092, places=2)

    def test_simbolo_de_duas_letras(self):
        a = analisar_formula("NaCl")
        self.assertEqual(a["totalAtomos"], 2)
        self.assertAlmostEqual(a["massaMolar"], 58.44, places=2)

    def test_formulas_invalidas(self):
        for formula in ("", "Xx2", "H2O)", "(H2O", "2H2O", "H0"):
            with self.assertRaises(ErroQuimica, msg=formula):
                analisar_formula(formula)

    def test_moles(self):
        r = moles_de_gramas("H2O", 180.15)
        self.assertAlmostEqual(r["moles"], 10.0, places=1)
        self.assertGreater(r["moleculas"], 6e24)
        with self.assertRaises(ErroQuimica):
            moles_de_gramas("H2O", -1)


class TestBalanceamento(unittest.TestCase):
    def test_agua(self):
        r = balancear_reacao("H2 + O2 -> H2O")
        self.assertEqual(r["balanceada"], "2 H2 + O2 -> 2 H2O")
        self.assertEqual(r["coeficientes"], [2, 1, 2])

    def test_metano(self):
        r = balancear_reacao("CH4 + O2 -> CO2 + H2O")
        self.assertEqual(r["coeficientes"], [1, 2, 1, 2])

    def test_ferrugem_e_respiracao(self):
        self.assertEqual(balancear_reacao("Fe + O2 -> Fe2O3")["coeficientes"], [4, 3, 2])
        self.assertEqual(
            balancear_reacao("C6H12O6 + O2 -> CO2 + H2O")["coeficientes"],
            [1, 6, 6, 6],
        )

    def test_ja_balanceada_e_com_seta_unicode(self):
        r = balancear_reacao("2 H2 + O2 → 2 H2O")
        self.assertEqual(r["coeficientes"], [2, 1, 2])

    def test_impossivel_e_sem_seta(self):
        with self.assertRaises(ErroQuimica):
            balancear_reacao("H2 -> O2")
        with self.assertRaises(ErroQuimica):
            balancear_reacao("H2 + O2")


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(executar_demo(), executar_demo())
        self.assertEqual(texto_demo(), texto_demo())
        self.assertIn("Química Essencial", texto_demo())

    def test_grafico_deterministico(self):
        svg = gerar_grafico_svg()
        self.assertEqual(svg, gerar_grafico_svg())
        self.assertTrue(svg.startswith("<svg "))
        self.assertIn("glicose", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, caminho, dados):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{caminho}",
            data=json.dumps(dados).encode("utf-8"),
            headers={"content-type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    def test_porta_padrao(self):
        self.assertEqual(PORTA_PADRAO, 1380)

    def test_health_e_pagina(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara138", "porta": 1380})
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Química Essencial", html)
        self.assertIn('id="molecula"', html)

    def test_demo_analisar_balancear(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["agente"], "ara138")
        status, dados = self._post("/api/analisar", {"formula": "CO2"})
        self.assertTrue(dados["ok"])
        self.assertAlmostEqual(dados["resultado"]["massaMolar"], 44.009, places=2)
        status, dados = self._post("/api/balancear", {"equacao": "H2 + O2 -> H2O"})
        self.assertEqual(dados["resultado"]["balanceada"], "2 H2 + O2 -> 2 H2O")
        status, dados = self._post("/api/analisar", {"formula": "Xx"})
        self.assertEqual(status, 400)
        self.assertFalse(dados["ok"])


if __name__ == "__main__":
    unittest.main()
