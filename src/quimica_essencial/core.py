"""core.py — núcleo do ARA 138 · Química Essencial.

Átomos, moléculas e reações sem decoreba: tabela de elementos do
cotidiano, leitura de fórmulas (inclusive com parênteses, como
Ca(OH)2), massa molar, composição percentual, quantidade de matéria
e balanceamento de reações simples por álgebra exata (frações).
"""

from fractions import Fraction
from math import gcd
import re

# símbolo: (nome, número atômico, massa atômica média g/mol, família)
ELEMENTOS = {
    "H": ("hidrogênio", 1, 1.008, "não metal"),
    "He": ("hélio", 2, 4.003, "gás nobre"),
    "Li": ("lítio", 3, 6.94, "metal alcalino"),
    "Be": ("berílio", 4, 9.012, "metal alcalino-terroso"),
    "B": ("boro", 5, 10.81, "metaloide"),
    "C": ("carbono", 6, 12.011, "não metal"),
    "N": ("nitrogênio", 7, 14.007, "não metal"),
    "O": ("oxigênio", 8, 15.999, "não metal"),
    "F": ("flúor", 9, 18.998, "halogênio"),
    "Ne": ("neônio", 10, 20.180, "gás nobre"),
    "Na": ("sódio", 11, 22.990, "metal alcalino"),
    "Mg": ("magnésio", 12, 24.305, "metal alcalino-terroso"),
    "Al": ("alumínio", 13, 26.982, "metal representativo"),
    "Si": ("silício", 14, 28.085, "metaloide"),
    "P": ("fósforo", 15, 30.974, "não metal"),
    "S": ("enxofre", 16, 32.06, "não metal"),
    "Cl": ("cloro", 17, 35.45, "halogênio"),
    "K": ("potássio", 19, 39.098, "metal alcalino"),
    "Ca": ("cálcio", 20, 40.078, "metal alcalino-terroso"),
    "Fe": ("ferro", 26, 55.845, "metal de transição"),
    "Cu": ("cobre", 29, 63.546, "metal de transição"),
    "Zn": ("zinco", 30, 65.38, "metal de transição"),
    "Ag": ("prata", 47, 107.87, "metal de transição"),
    "I": ("iodo", 53, 126.90, "halogênio"),
    "Au": ("ouro", 79, 196.97, "metal de transição"),
    "Hg": ("mercúrio", 80, 200.59, "metal de transição"),
    "Pb": ("chumbo", 82, 207.2, "metal representativo"),
}

AVOGADRO = 6.02214076e23


class ErroQuimica(Exception):
    pass


def _ler_formula(texto, pos=0):
    """Lê uma fórmula a partir de pos; devolve (contagem, nova_pos)."""
    contagem = {}
    n = len(texto)
    while pos < n:
        c = texto[pos]
        if c == "(":
            dentro, pos = _ler_formula(texto, pos + 1)
            if pos >= n or texto[pos] != ")":
                raise ErroQuimica("parêntese sem fechamento na fórmula")
            pos += 1
            mult, pos = _ler_numero(texto, pos)
            for simbolo, qtd in dentro.items():
                contagem[simbolo] = contagem.get(simbolo, 0) + qtd * mult
        elif c == ")":
            return contagem, pos
        elif c.isupper():
            simbolo = c
            pos += 1
            if pos < n and texto[pos].islower():
                simbolo += texto[pos]
                pos += 1
            if simbolo not in ELEMENTOS:
                raise ErroQuimica(f"elemento desconhecido nesta tabela: {simbolo}")
            qtd, pos = _ler_numero(texto, pos)
            contagem[simbolo] = contagem.get(simbolo, 0) + qtd
        else:
            raise ErroQuimica(f"caractere inesperado na fórmula: {c!r}")
    return contagem, pos


def _ler_numero(texto, pos):
    inicio = pos
    while pos < len(texto) and texto[pos].isdigit():
        pos += 1
    if pos == inicio:
        return 1, pos
    valor = int(texto[inicio:pos])
    if valor == 0:
        raise ErroQuimica("quantidade zero não faz sentido numa fórmula")
    return valor, pos


def analisar_formula(formula):
    """Analisa uma fórmula química: átomos, massa molar e composição."""
    if not isinstance(formula, str) or not formula.strip():
        raise ErroQuimica("fórmula vazia")
    texto = formula.strip()
    contagem, pos = _ler_formula(texto)
    if pos != len(texto) or not contagem:
        raise ErroQuimica(f"não consegui ler a fórmula: {formula!r}")
    massa_molar = sum(ELEMENTOS[s][2] * q for s, q in contagem.items())
    elementos = []
    for simbolo in sorted(contagem, key=lambda s: ELEMENTOS[s][1]):
        nome, numero, massa, familia = ELEMENTOS[simbolo]
        qtd = contagem[simbolo]
        elementos.append({
            "simbolo": simbolo,
            "nome": nome,
            "numeroAtomico": numero,
            "familia": familia,
            "atomos": qtd,
            "massaAtomica": massa,
            "contribuicao": round(massa * qtd, 4),
            "percentualMassa": round(100 * massa * qtd / massa_molar, 2),
        })
    return {
        "formula": texto,
        "totalAtomos": sum(contagem.values()),
        "massaMolar": round(massa_molar, 4),
        "elementos": elementos,
    }


def moles_de_gramas(formula, gramas):
    if not isinstance(gramas, (int, float)) or isinstance(gramas, bool) or gramas < 0:
        raise ErroQuimica("gramas precisa ser um número maior ou igual a zero")
    analise = analisar_formula(formula)
    moles = gramas / analise["massaMolar"]
    return {
        "formula": analise["formula"],
        "gramas": gramas,
        "massaMolar": analise["massaMolar"],
        "moles": round(moles, 6),
        "moleculas": moles * AVOGADRO,
    }


def _analisar_lado(lado):
    especies = [e.strip() for e in lado.split("+")]
    if any(not e for e in especies):
        raise ErroQuimica("lado da reação com espécie vazia")
    resultado = []
    for especie in especies:
        m = re.match(r"^(\d+)\s*(.+)$", especie)
        formula = m.group(2).strip() if m else especie
        resultado.append((formula, analisar_formula(formula)))
    return resultado


def balancear_reacao(equacao):
    """Balanceia 'H2 + O2 -> H2O' resolvendo o sistema linear exato.

    Aceita '->', '→' ou '=' como seta. Devolve coeficientes inteiros
    mínimos e a equação balanceada.
    """
    if not isinstance(equacao, str) or not equacao.strip():
        raise ErroQuimica("equação vazia")
    texto = equacao.replace("→", "->")
    if "->" in texto:
        esquerda, direita = texto.split("->", 1)
    elif "=" in texto:
        esquerda, direita = texto.split("=", 1)
    else:
        raise ErroQuimica("use '->' entre reagentes e produtos, ex.: H2 + O2 -> H2O")
    reagentes = _analisar_lado(esquerda)
    produtos = _analisar_lado(direita)
    especies = reagentes + produtos
    n_reag = len(reagentes)

    elementos = []
    for _, analise in especies:
        for el in analise["elementos"]:
            if el["simbolo"] not in elementos:
                elementos.append(el["simbolo"])

    # Matriz: uma linha por elemento, uma coluna por espécie
    # (reagentes positivos, produtos negativos). Buscamos o vetor
    # nulo com coeficientes positivos.
    matriz = []
    for simbolo in elementos:
        linha = []
        for i, (_, analise) in enumerate(especies):
            qtd = next((e["atomos"] for e in analise["elementos"]
                        if e["simbolo"] == simbolo), 0)
            linha.append(Fraction(qtd if i < n_reag else -qtd))
        matriz.append(linha)

    coeficientes = _vetor_nulo(matriz, len(especies))
    if coeficientes is None or any(c <= 0 for c in coeficientes):
        raise ErroQuimica("não encontrei balanceamento com coeficientes positivos para essa reação")

    # Escala para inteiros mínimos.
    denominadores = [c.denominator for c in coeficientes]
    mmc = 1
    for d in denominadores:
        mmc = mmc * d // gcd(mmc, d)
    inteiros = [int(c * mmc) for c in coeficientes]
    divisor = 0
    for v in inteiros:
        divisor = gcd(divisor, v)
    if divisor > 1:
        inteiros = [v // divisor for v in inteiros]

    def montar(parte, coefs):
        return " + ".join(
            (f"{c} {f}" if c != 1 else f) for (f, _), c in zip(parte, coefs))

    return {
        "original": equacao.strip(),
        "balanceada": montar(reagentes, inteiros[:n_reag]) + " -> "
                      + montar(produtos, inteiros[n_reag:]),
        "coeficientes": inteiros,
        "reagentes": [f for f, _ in reagentes],
        "produtos": [f for f, _ in produtos],
    }


def _vetor_nulo(matriz, n_colunas):
    """Eliminação de Gauss exata; devolve uma solução do sistema
    homogêneo com a última variável livre = 1, ou None."""
    linhas = [linha[:] for linha in matriz]
    pivos = []
    r = 0
    for c in range(n_colunas):
        pivo = next((i for i in range(r, len(linhas)) if linhas[i][c] != 0), None)
        if pivo is None:
            continue
        linhas[r], linhas[pivo] = linhas[pivo], linhas[r]
        valor = linhas[r][c]
        linhas[r] = [v / valor for v in linhas[r]]
        for i in range(len(linhas)):
            if i != r and linhas[i][c] != 0:
                fator = linhas[i][c]
                linhas[i] = [a - fator * b for a, b in zip(linhas[i], linhas[r])]
        pivos.append(c)
        r += 1
        if r == len(linhas):
            break
    livres = [c for c in range(n_colunas) if c not in pivos]
    if not livres:
        return None
    solucao = [Fraction(0)] * n_colunas
    for c in livres:
        solucao[c] = Fraction(1)
    for i, c in enumerate(pivos):
        solucao[c] = -sum(linhas[i][j] * solucao[j]
                           for j in range(n_colunas) if j != c)
    return solucao
