.PHONY: setup db-up db-down generate load analyze dashboard test clean

setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

db-up:
	docker compose up -d

db-down:
	docker compose down

generate:
	python scripts/generate_data.py

generate-full:
	python scripts/generate_data.py --full

load:
	python scripts/load_database.py

analyze:
	python scripts/run_pipeline.py

dashboard:
	streamlit run dashboard/app.py

test:
	pytest tests/ -v

clean:
	rm -rf data/raw/*.csv data/processed/*.csv data/processed/*.parquet data/processed/*.db
	rm -rf outputs/figures/*.png
	rm -rf logs/*.log
	find . -type d -name __pycache__ -exec rm -rf {} +
