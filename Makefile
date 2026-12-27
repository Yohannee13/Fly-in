.PHONY: install run debug clean lint lint-strict

MYPY_FLAGS := --warn-return-any --warn-unused-ignores --ignore-missing-imports \
              --disallow-untyped-defs --check-untyped-defs

install:

run:

debug:

clean:
	find . -path ./.venv -prune -o -type d \( -name __pycache__ -o -name .mypy_cache \
	-o -name .pytest_cache \) -exec rm -rf {} \;

lint:
	flake8 . --extend-exclude=.venv
	mypy . $(MYPY_FLAGS)

lint-strict:
	flake8 . --extend-exclude=.venv
	mypy . --strict
