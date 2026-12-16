"""cli.py — comandos do ARA 138 e a demonstração determinística."""

import json
import sys

from . import PORTA_PADRAO, __version__
from .core import ErroQuimica, analisar_formula, balancear_reacao, moles_de_gramas

DATA_REFERENCIA = "2026-12-16"


def _br(valor, casas=2):
    return f"{valor:.{casas}f}".replace(".", ",")


def executar_demo():
    agua = analisar_formula("H2O")
    glicose = analisar_formula("C6H12O6")
    cal = analisar_formula("Ca(OH)2")
    reacao = balancear_reacao("CH4 + O2 -> CO2 + H2O")
    copo = moles_de_gramas("H2O", 180)
    leitura = [
        f"Água (H2O): {agua['totalAtomos']} átomos, massa molar de "
        f"{_br(agua['massaMolar'])} g/mol — o oxigênio responde por "
        f"{_br(agua['elementos'][-1]['percentualMassa'], 1)}% da massa.",
        f"Glicose (C6H12O6): {glicose['totalAtomos']} átomos e "
        f"{_br(glicose['massaMolar'], 1)} g/mol. É o açúcar que a fotossíntese monta e a respiração desmonta.",
        f"Cal hidratada Ca(OH)2: o parêntese multiplica — são "
        f"{cal['totalAtomos']} átomos e {_br(cal['massaMolar'], 1)} g/mol.",
        f"Queima do metano balanceada: {reacao['balanceada']} "
        f"(coeficientes {reacao['coeficientes']}).",
        f"Um copo com 180 g de água tem {_br(copo['moles'], 1)} mol, ou seja, "
        f"cerca de {_br(copo['moleculas'] / 1e24)}×10²⁴ moléculas.",
    ]
    return {
        "agente": "ara138",
        "dataReferencia": DATA_REFERENCIA,
        "agua": agua,
        "glicose": glicose,
        "calHidratada": cal,
        "reacaoMetano": reacao,
        "copoDeAgua": copo,
        "leitura": leitura,
    }


def texto_demo():
    demo = executar_demo()
    linhas = [
        "ARA 138 · Química Essencial — demonstração (offline, dados fixos)",
        f"Data de referência: {demo['dataReferencia']}",
        "",
        *[f"• {linha}" for linha in demo["leitura"]],
        "",
        "Massas atômicas médias; balanceamento exato por frações.",
    ]
    return "\n".join(linhas) + "\n"


def gerar_grafico_svg():
    """SVG do próprio código: composição percentual da glicose."""
    glicose = analisar_formula("C6H12O6")
    cores = {"C": "#a3e635", "H": "#e7e5e4", "O": "#f87171"}
    W, H, ML, MR, MT = 880, 420, 70, 40, 84
    largura = W - ML - MR
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif">',
        '<defs><linearGradient id="fundo" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#061206"/><stop offset="1" stop-color="#0c2410"/>'
        "</linearGradient></defs>",
        f'<rect width="{W}" height="{H}" fill="url(#fundo)"/>',
        f'<text x="{ML}" y="44" fill="#f2fbe4" font-size="24" font-weight="700">'
        "Do que é feita a glicose (C6H12O6)</text>",
        f'<text x="{ML}" y="68" fill="#a7c49a" font-size="14">'
        f"massa molar {_br(glicose['massaMolar'], 1)} g/mol · percentual de cada elemento na massa</text>",
    ]
    x = ML
    y_barra, altura_barra = 130, 74
    for elemento in glicose["elementos"]:
        pct = elemento["percentualMassa"]
        w = largura * pct / 100
        cor = cores.get(elemento["simbolo"], "#a3e635")
        partes.append(
            f'<rect x="{x:.2f}" y="{y_barra}" width="{w:.2f}" height="{altura_barra}" '
            f'rx="10" fill="{cor}"/>')
        partes.append(
            f'<text x="{x + w / 2:.2f}" y="{y_barra + 46}" fill="#122b02" font-size="20" '
            f'font-weight="800" text-anchor="middle">{elemento["simbolo"]} {_br(pct, 1)}%</text>')
        x += w
    y = 262
    for elemento in glicose["elementos"]:
        partes.append(
            f'<circle cx="{ML + 10}" cy="{y - 6}" r="9" '
            f'fill="{cores.get(elemento["simbolo"], "#a3e635")}"/>')
        partes.append(
            f'<text x="{ML + 32}" y="{y}" fill="#f2fbe4" font-size="16">'
            f'{elemento["nome"]} — {elemento["atomos"]} átomos × '
            f'{_br(elemento["massaAtomica"], 3)} g/mol</text>')
        y += 38
    partes.append("</svg>")
    partes.append("")
    return "\n".join(partes)


AJUDA = f"""ARA 138 · Química Essencial — átomos, moléculas e reações sem decoreba

Uso:
  ara138 demo                        demonstração determinística offline
  ara138 analisar <arquivo.json>     analisa a fórmula do arquivo ({{"formula": "H2O"}})
  ara138 balancear "H2 + O2 -> H2O"  balanceia uma reação simples
  ara138 grafico <arquivo.svg>       grava o gráfico de composição da glicose
  ara138 serve [porta]               painel local em 127.0.0.1 (padrão {PORTA_PADRAO})
  ara138 --version                   versão
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    comando = argv[0] if argv else None
    resto = argv[1:]
    try:
        if comando in (None, "--help", "-h", "ajuda"):
            sys.stdout.write(AJUDA)
            return 0
        if comando in ("--version", "-v"):
            print(f"ara138 {__version__}")
            return 0
        if comando == "demo":
            sys.stdout.write(texto_demo())
            return 0
        if comando == "analisar":
            if not resto:
                raise ErroQuimica("uso: ara138 analisar <arquivo.json>")
            try:
                with open(resto[0], encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
            except (OSError, ValueError):
                raise ErroQuimica(f"não consegui ler JSON válido de {resto[0]}")
            formula = dados.get("formula") if isinstance(dados, dict) else None
            if not isinstance(formula, str):
                raise ErroQuimica('o arquivo precisa ter {"formula": "H2O"}')
            print(json.dumps(analisar_formula(formula), ensure_ascii=False, indent=2))
            return 0
        if comando == "balancear":
            if not resto:
                raise ErroQuimica('uso: ara138 balancear "H2 + O2 -> H2O"')
            resultado = balancear_reacao(" ".join(resto))
            print(resultado["balanceada"])
            return 0
        if comando == "grafico":
            if not resto:
                raise ErroQuimica("uso: ara138 grafico <arquivo.svg>")
            with open(resto[0], "w", encoding="utf-8", newline="\n") as arquivo:
                arquivo.write(gerar_grafico_svg())
            return 0
        if comando == "serve":
            from .server import servir
            porta = int(resto[0]) if resto else PORTA_PADRAO
            if not 1 <= porta <= 65535:
                raise ErroQuimica("porta inválida")
            servir(porta)
            return 0
        print(f"comando desconhecido: {comando}\n", file=sys.stderr)
        sys.stderr.write(AJUDA)
        return 2
    except ErroQuimica as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
