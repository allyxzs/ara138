.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara138 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara138 demo

grafico:
	./bin/ara138 grafico assets/grafico.svg

serve:
	./bin/ara138 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara138 grafico /tmp/grafico-138.svg
	diff assets/grafico.svg /tmp/grafico-138.svg
	./bin/ara138 demo > /dev/null
	./bin/ara138 analisar exemplo/molecula.json > /dev/null
	./bin/ara138 balancear "H2 + O2 -> H2O" > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
