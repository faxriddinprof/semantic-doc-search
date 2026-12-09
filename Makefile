.PHONY: install run migrate test lint fmt

install:      ## Python kutubxonalarini o'rnatish
	uv sync

migrate:      ## Ma'lumotlar bazasi migratsiyalari
	uv run python src/manage.py migrate

run: migrate  ## Lokal ishga tushirish
	uv run python src/manage.py runserver

test:         ## Testlar
	uv run pytest

lint:         ## Kod sifatini tekshirish
	uv run ruff check src
	uv run ruff format --check src

fmt:          ## Kodni formatlash
	uv run ruff check --fix src
	uv run ruff format src
