<p align="center"><img src="assets/demo.gif" alt="ARA 138 em ação: montando a molécula da água e balanceando uma reação" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 138" width="96"></p>

# ARA 138 · Química Essencial

**Átomos, moléculas e reações sem decoreba — monte, pese e balanceie.**

Um agente local e privado da família ARA (Fundamentos & Aprendizado)
para entender química mexendo: clique nos elementos e monte a molécula,
veja a massa molar e a composição se atualizarem, e balanceie reações
sem chute — o núcleo resolve o sistema com frações exatas e devolve os
menores coeficientes inteiros.

## O que ele faz

- **Leitura de fórmulas** — inclusive com parênteses que multiplicam,
  como `Ca(OH)2`, e símbolos de duas letras, como `NaCl`.
- **Massa molar e composição** — quanto pesa um mol e qual percentual
  da massa vem de cada elemento.
- **Quantidade de matéria** — de gramas para mol e para número de
  moléculas (Avogadro).
- **Balanceamento de reações** — `H2 + O2 -> H2O` vira
  `2 H2 + O2 -> 2 H2O`; funciona para metano, ferrugem, respiração…
- **Tabela enxuta** — 27 elementos do cotidiano com nome, número
  atômico, massa e família.

> **Desenho honesto:** a molécula na tela é um esquema para enxergar os
> átomos, não a geometria real de cada ligação. As massas são as médias
> atômicas usuais.

## Demonstração

Saída real de `./bin/ara138 demo` (determinística, offline, dados fixos):

```text
ARA 138 · Química Essencial — demonstração (offline, dados fixos)
Data de referência: 2026-12-16

• Água (H2O): 3 átomos, massa molar de 18,02 g/mol — o oxigênio responde por 88,8% da massa.
• Glicose (C6H12O6): 24 átomos e 180,2 g/mol. É o açúcar que a fotossíntese monta e a respiração desmonta.
• Cal hidratada Ca(OH)2: o parêntese multiplica — são 5 átomos e 74,1 g/mol.
• Queima do metano balanceada: CH4 + 2 O2 -> CO2 + 2 H2O (coeficientes [1, 2, 1, 2]).
• Um copo com 180 g de água tem 10,0 mol, ou seja, cerca de 6,02×10²⁴ moléculas.

Massas atômicas médias; balanceamento exato por frações.
```

<p align="center"><img src="assets/print.png" alt="Bancada verde-escura do ARA 138 com a molécula da água desenhada" width="860"></p>

<p align="center"><img src="assets/grafico.svg" alt="Gráfico de composição da glicose gerado pelo próprio código" width="760"></p>

## Como rodar

Requer Python 3.10 ou mais novo. Zero dependências.

```bash
./bin/ara138 demo                              # demonstração offline
./bin/ara138 analisar exemplo/molecula.json    # analisa a fórmula do arquivo
./bin/ara138 balancear "CH4 + O2 -> CO2 + H2O"
./bin/ara138 grafico assets/grafico.svg        # regenera o gráfico
./bin/ara138 serve                             # painel em http://127.0.0.1:1380
./bin/ara138 --version
```

O arquivo de exemplo é um JSON simples: `{"formula": "C6H12O6"}`.

## API local

Com o servidor no ar (só em `127.0.0.1:1380`):

| Rota | O que devolve |
|---|---|
| `GET /` | a bancada com molécula desenhada e balanceador |
| `GET /api/health` | `{"ok":true,"agente":"ara138","porta":1380}` |
| `GET /api/demo` | os cenários da demonstração em JSON |
| `POST /api/analisar` | análise completa a partir de `{"formula": "H2O"}` |
| `POST /api/balancear` | reação balanceada a partir de `{"equacao": "H2 + O2 -> H2O"}` |

## Testes

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # testes + gráfico byte a byte + demo + exemplo + balancear
```

Os testes cobrem fórmulas (parênteses, duas letras, inválidas), mol,
balanceamento (água, metano, ferrugem, respiração, impossível),
demo/gráfico determinísticos e o servidor (health, página, POST e erros).

## Privacidade

Roda 100% na sua máquina: servidor só em `127.0.0.1`, sem rede externa,
sem CDN, sem telemetria e sem dependências.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
