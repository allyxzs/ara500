.PHONY: test demo serve grafico check assets

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

demo:
	./bin/ara500 demo

serve:
	./bin/ara500 serve

grafico:
	./bin/ara500 grafico

assets:
	python3 tools/make_assets.py

check: test demo
	./bin/ara500 grafico /tmp/ara500-grafico.svg
	diff assets/grafico.svg /tmp/ara500-grafico.svg
