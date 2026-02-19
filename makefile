PYTHON = venv/bin/python

dataset: clean
	$(PYTHON) scripts/clean_files.py
	(cd data/processed && zip -r ../processed.zip *)

clean:
	rm -rf data/processed
	rm -f data/processed.zip