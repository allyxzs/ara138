"""server.py — HTTP local do ARA 138, só em 127.0.0.1:1380."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import PORTA_PADRAO
from .cli import executar_demo
from .core import ErroQuimica, analisar_formula, balancear_reacao
from .web import pagina_html

LIMITE_CORPO = 64 * 1024


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(corpo)))
        self.send_header("cache-control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _ler_json(self):
        tamanho = int(self.headers.get("content-length") or 0)
        if tamanho > LIMITE_CORPO:
            raise ErroQuimica("corpo da requisição grande demais")
        bruto = self.rfile.read(tamanho) if tamanho else b"{}"
        try:
            dados = json.loads(bruto.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise ErroQuimica("corpo não é JSON válido")
        if not isinstance(dados, dict):
            raise ErroQuimica("corpo precisa ser um objeto JSON")
        return dados

    def do_GET(self):
        caminho = self.path.split("?", 1)[0]
        if caminho == "/":
            html = pagina_html().encode("utf-8")
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(html)))
            self.send_header("cache-control", "no-store")
            self.end_headers()
            self.wfile.write(html)
        elif caminho == "/api/health":
            self._json(200, {"ok": True, "agente": "ara138", "porta": PORTA_PADRAO})
        elif caminho == "/api/demo":
            self._json(200, executar_demo())
        else:
            self._json(404, {"ok": False, "erro": "rota não encontrada"})

    def do_POST(self):
        caminho = self.path.split("?", 1)[0]
        try:
            corpo = self._ler_json()
            if caminho == "/api/analisar":
                formula = corpo.get("formula")
                if not isinstance(formula, str):
                    raise ErroQuimica("campo formula precisa ser texto")
                self._json(200, {"ok": True, "resultado": analisar_formula(formula)})
            elif caminho == "/api/balancear":
                equacao = corpo.get("equacao")
                if not isinstance(equacao, str):
                    raise ErroQuimica("campo equacao precisa ser texto")
                self._json(200, {"ok": True, "resultado": balancear_reacao(equacao)})
            else:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
        except ErroQuimica as erro:
            self._json(400, {"ok": False, "erro": str(erro)})


def criar_servidor(porta=PORTA_PADRAO):
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 138 · Química Essencial em http://127.0.0.1:{porta} (só local)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
