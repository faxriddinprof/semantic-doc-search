.DEFAULT_GOAL := help
.PHONY: help up down logs db install migrate run worker test lint fmt eval eval-db stats

MANAGE := uv run python src/manage.py
DEV_ENV := DJANGO_DEBUG=1  # lokal rejim: statik fayllar collectstatic'siz beriladi

help:         ## Buyruqlar ro'yxati
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-9s %s\n", $$1, $$2}'

# --- Docker (asosiy usul) ---------------------------------------------------
up:           ## Docker: build va ishga tushirish (web + worker) -> http://localhost:8000
	docker compose up --build -d

down:         ## Docker: to'xtatish (ma'lumotlar saqlanadi)
	docker compose down

logs:         ## Docker: loglarni kuzatish
	docker compose logs -f

# --- Lokal ishlab chiqish (uv kerak) ----------------------------------------
db:           ## PostgreSQL + pgvector (Docker, 127.0.0.1:5433) — lokal ish va testlar uchun
	docker compose -f docker-compose.yml -f compose.dev.yml up -d db

install:      ## Python kutubxonalarini o'rnatish
	uv sync

migrate: db   ## Ma'lumotlar bazasi migratsiyalari
	$(MANAGE) migrate

run: migrate  ## Veb-server -> http://127.0.0.1:8000
	$(DEV_ENV) $(MANAGE) runserver

worker:       ## Fon indekslash (alohida terminalda)
	$(DEV_ENV) $(MANAGE) db_worker

# --- Sifat ------------------------------------------------------------------
test: db      ## Testlar (og'ir modellarsiz; PostgreSQL kerak)
	uv run pytest

lint:         ## Linter va format tekshiruvi
	uv run ruff check src
	uv run ruff format --check src

fmt:          ## Kodni avtomatik formatlash
	uv run ruff check --fix src
	uv run ruff format src

eval:         ## Qidiruv sifatini baholash -> docs/evaluation/RESULTS.md
	cd src && uv run python -m evaluation.run_eval --report ../docs/evaluation/RESULTS.md

eval-db:      ## Ilovaning o'zini (PostgreSQL yo'li) baholash; hujjatlar yuklangan bo'lishi kerak
	cd src && uv run python -m evaluation.run_eval_db

stats:        ## Baholashning statistik tahlili (ishonch oraliqlari, juftlangan testlar)
	cd src && uv run python -m evaluation.stats
