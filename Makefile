PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip
VENV = .a_maze_ing_env
CONFIG = config.txt
FILE = a_maze_ing.py
FLAKE8 = $(VENV)/bin/flake8 --exclude=$(VENV) .
MYPY = $(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs


install:
	python -m venv $(VENV)
	$(PIP) install -r requirements.txt

run:
	@if [ ! -d "$(VENV)" ]; then echo "Error: Run Make install first"; exit 1; fi
	$(PYTHON) $(FILE) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(FILE) $(CONFIG)
clean:
	rm -rf __pycache__
	rm -rf .mypy_cache
	rm -rf mazegen/__pycache__
fclean:clean
	rm -rf $(VENV)
lint:
	$(FLAKE8)
	$(MYPY)

format:
	$(VENV)/bin//black .