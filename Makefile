SRC:= src

install:
	pip install uv
	uv sync

run:
	uv run python -m $(SRC)

debug:
	uv run python -m pdb $(SRC)

clean:
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "__pycache__" -exec rm -rf {} +
# 	rm -rf .venv
# 	rm -rf .cache

lint:
	uv run flake8 $(SRC)
	uv run mypy $(SRC) \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	uv run flake8 $(SRC)
	uv run mypy --strict $(SRC)

.PHONY: venv install run debug clean lint lint-strict
