.PHONY: test lint status install

install:
	pip install -e .

test:
	pytest tests/ -v --tb=short

lint:
	python3 -m compileall -q src tests

status:
	python3 -m pipeline status
