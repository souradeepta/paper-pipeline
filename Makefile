.PHONY: test lint status install

install:
	pip install -e .

test:
	pytest tests/ -v --tb=short

lint:
	python -m py_compile src/pipeline/**/*.py

status:
	pipeline status
