# 💰 Finance Tracker API

A FastAPI-based backend service for personal financial management.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL
- Git

### Setup

1. **Clone and setup environment:**
```bash
git clone <repository-url>
cd finance-tracker-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
make dev  # Installs dev dependencies and pre-commit hooks
# OR manually:
pip install -r requirements-dev.txt
pre-commit install
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. **Run the application:**
```bash
make run
# OR manually:
uvicorn app.main:app --reload
```

Visit http://localhost:8000/docs for API documentation.

## 🛠️ Development

### Available Commands
```bash
make install    # Install production dependencies
make dev        # Install dev dependencies + pre-commit
make test       # Run tests
make lint       # Run linting (flake8, mypy)
make format     # Format code (black, isort)
make clean      # Clean cache files
make run        # Run development server
```

### Code Quality
- **Black** for code formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking
- **pre-commit** hooks for automated checks

### Project Structure
```
app/
├── api/v1/           # API routes
├── core/             # Core functionality (config, database)
├── models/           # SQLAlchemy models
├── schemas/          # Pydantic schemas
└── main.py           # FastAPI application

tests/                # Test files
```

## 🐳 Docker

```bash
make docker-build    # Build Docker image
make docker-run      # Run container
```

## 📝 API Documentation

Once running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🧪 Testing

```bash
pytest                    # Run all tests
pytest tests/test_auth.py # Run specific test file
pytest -v                 # Verbose output
```
