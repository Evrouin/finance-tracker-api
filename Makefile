.PHONY: install dev test test-unit test-integration test-api test-service test-schema lint format clean run ml-train ml-test ml-info file-endpoints

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt
	pre-commit install

test:
	pytest

test-unit:
	pytest tests/unit/

test-integration:
	pytest tests/integration/

test-api:
	pytest tests/unit/api/

test-service:
	pytest tests/unit/services/

test-schema:
	pytest tests/unit/schemas/

lint:
	flake8 app tests --ignore=E501,W503
	mypy app

format:
	black app tests
	isort app tests

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf .coverage

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ML Commands (Phase 3)
ml-train:
	python -m app.ml.training.train_model

ml-test:
	python -c "from app.ml.predictor import ml_categorizer; print('✅ ML Model Available' if ml_categorizer.is_available() else '❌ No ML Model')"

ml-info:
	python -c "from app.ml.predictor import ml_categorizer; import json; info = ml_categorizer.get_model_info(); print(f'Categories: {len(info.get(\"categories\", []))}') if info['available'] else print('No model available')"

# File Upload Info (Phase 3)
file-endpoints:
	@echo "📁 File Upload Endpoints:"
	@echo "  POST /api/v1/files/upload      - Validate CSV/Excel file"
	@echo "  POST /api/v1/files/import      - Import transactions from file"
	@echo "  GET  /api/v1/files/template    - Get import template info"
	@echo "  GET  /api/v1/files/template/csv   - Download CSV template"
	@echo "  GET  /api/v1/files/template/excel - Download Excel template"
	@echo ""
	@echo "Supported formats: CSV, XLSX, XLS"
	@echo "Max file size: 5MB"
	@echo "Max rows: 1000 transactions"

docker-build:
	docker build -t finance-tracker-api .

docker-run:
	docker run -p 8000:8000 finance-tracker-api
