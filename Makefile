.PHONY: api-install api-dev web-install web-dev

api-install:
	cd apps/api && python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"

api-dev:
	cd apps/api && .venv/bin/uvicorn app.main:app --reload --port 8000

web-install:
	cd apps/web && npm install

web-dev:
	cd apps/web && npm run dev
