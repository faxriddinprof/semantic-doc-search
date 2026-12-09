.PHONY: install run worker migrate test lint fmt eval up

install:      ## Python kutubxonalarini o'rnatish
	uv sync

migrate:      ## Ma'lumotlar bazasi migratsiyalari
	uv run python src/manage.py migrate

run: migrate  ## Lokal ishga tushirish
	uv run python src/manage.py runserver

worker:       ## Fon indekslash jarayoni (alohida terminalda)
	uv run python src/manage.py db_worker

up:           ## Docker: web + worker
	docker compose up --build -d

test:         ## Testlar
	uv run pytest

lint:         ## Kod sifatini tekshirish
	uv run ruff check src
	uv run ruff format --check src

fmt:          ## Kodni formatlash
	uv run ruff check --fix src
	uv run ruff format src

eval:         ## Qidiruv sifatini baholash (docs/evaluation/RESULTS.md)
	cd src && uv run python -m evaluation.run_eval --report ../docs/evaluation/RESULTS.md
