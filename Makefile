.PHONY: setup run check test reset docker-up docker-run

setup:
	python -m pip install -r requirements.txt

run:
	python -m src.pipeline run

check:
	python -m src.pipeline check

test:
	pytest -q

reset:
	python -m src.pipeline reset

docker-up:
	docker compose up --build

docker-run:
	docker compose run --rm pipeline
