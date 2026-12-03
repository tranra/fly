SRC:= main
MAP?= ''

install:
	pip install uv
	uv sync

run:
	uv run python -m $(SRC) "$(MAP)"

debug:
	uv run python -m pdb $(SRC) "$(MAP)"

clean:
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "__pycache__" -exec rm -rf {} +

fclean:
	rm -rf .venv

test:
	python -m unittest test.py

lint:
	uv run flake8 *.py
	uv run mypy *.py \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	uv run flake8 *.py
	uv run mypy --strict *.py

.PHONY: venv install run debug clean lint lint-strict
