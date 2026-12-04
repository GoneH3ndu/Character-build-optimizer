PYTHON = python

.PHONY: all install test experiments plots deck clean

all: install test experiments plots deck

install:
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m pip install python-pptx "qrcode[pil]"

test:
	$(PYTHON) -m tests.test_correctness

experiments:
	$(PYTHON) -m experiments.run_experiments

plots:
	$(PYTHON) experiments/plot.py

deck:
	$(PYTHON) presentation/build_deck.py

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ experiments/__pycache__
	rm -f experiments/results/*.tmp presentation/*.pptx presentation/qr.png