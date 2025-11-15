# 🔧 Development Workflow & Maintenance

## 🌿 Git Branching Strategy

### Branch Types
- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - New features (e.g., `feature/user-auth`)
- `bugfix/*` - Bug fixes (e.g., `bugfix/login-error`)
- `hotfix/*` - Critical production fixes

### Workflow
```bash
# Start new feature
git checkout develop
git pull origin develop
git checkout -b feature/transaction-crud

# Work on feature...
git add .
git commit -m "feat: add transaction CRUD endpoints"

# Push and create PR
git push origin feature/transaction-crud
# Create PR: feature/transaction-crud → develop
```

---

## 📝 Commit Message Convention

### Format
```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style changes (formatting, etc.)
- `refactor` - Code refactoring
- `test` - Adding or updating tests
- `chore` - Maintenance tasks

### Examples
```bash
git commit -m "feat(auth): implement JWT authentication"
git commit -m "fix(db): resolve connection timeout issue"
git commit -m "docs: update API documentation"
git commit -m "test(transactions): add unit tests for CRUD operations"
```

---

## 🚀 Development Process

### 1. Setup Development Environment
```bash
# Clone and setup
git clone <repo-url>
cd finance-tracker-api
python -m venv venv
source venv/bin/activate

# Install dependencies
make dev
cp .env.example .env
```

### 2. Feature Development Cycle
```bash
# 1. Create feature branch
git checkout develop
git pull origin develop
git checkout -b feature/budget-tracking

# 2. Develop with quality checks
make format  # Format code
make lint    # Check code quality
make test    # Run tests

# 3. Commit changes
git add .
git commit -m "feat(budget): implement budget tracking endpoints"

# 4. Push and create PR
git push origin feature/budget-tracking
```

### 3. Code Review Checklist
- [ ] Code follows style guidelines (black, isort)
- [ ] All tests pass
- [ ] New features have tests
- [ ] API documentation updated
- [ ] No sensitive data in commits
- [ ] Commit messages follow convention

---

## 🧪 Testing Strategy

### Test Types
```bash
# Unit tests
pytest tests/test_models.py

# Integration tests
pytest tests/test_api.py

# All tests with coverage
pytest --cov=app tests/
```

### Test Structure
```
tests/
├── test_auth.py          # Authentication tests
├── test_transactions.py  # Transaction API tests
├── test_models.py        # Database model tests
└── conftest.py          # Test fixtures
```

### Writing Tests
```python
# tests/test_transactions.py
def test_create_transaction(client, auth_headers):
    response = client.post(
        "/api/v1/transactions/",
        json={"amount": -50.0, "description": "Coffee"},
        headers=auth_headers
    )
    assert response.status_code == 201
```

---

## 🔄 Release Process

### Version Bumping
```bash
# Update version in app/core/config.py
VERSION: str = "1.1.0"

# Tag release
git tag -a v1.1.0 -m "Release version 1.1.0"
git push origin v1.1.0
```

### Release Checklist
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version bumped
- [ ] Changelog updated
- [ ] Database migrations tested
- [ ] Environment variables documented

---

## 🛠️ Maintenance Tasks

### Daily Development
```bash
# Start work
git checkout develop
git pull origin develop
make run

# Before committing
make format
make lint
make test
```

### Weekly Maintenance
```bash
# Update dependencies
pip list --outdated
# Update requirements.txt as needed

# Clean up branches
git branch --merged | grep -v main | xargs git branch -d

# Update pre-commit hooks
pre-commit autoupdate
```

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "add budget table"

# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

---

## 🐛 Debugging & Troubleshooting

### Common Issues
```bash
# Database connection issues
make clean
# Check .env file
# Restart PostgreSQL

# Import errors
pip install -r requirements-dev.txt
# Check PYTHONPATH

# Pre-commit failures
pre-commit run --all-files
make format
```

### Logging
```python
# Add to endpoints for debugging
import logging
logger = logging.getLogger(__name__)

@router.post("/transactions/")
async def create_transaction():
    logger.info("Creating new transaction")
    # ... implementation
```

---

## 📊 Code Quality Metrics

### Pre-commit Hooks
- Trailing whitespace removal
- YAML validation
- Black formatting
- isort import sorting
- flake8 linting

### Quality Commands
```bash
make lint     # Run all linters
make format   # Format all code
make test     # Run test suite
make clean    # Clean cache files
```

### Coverage Goals
- Minimum 80% test coverage
- All new features must have tests
- Critical paths (auth, payments) need 95%+ coverage

---

## 🔐 Security Practices

### Environment Variables
```bash
# Never commit .env files
# Use .env.example for templates
# Rotate secrets regularly
```

### Code Security
```bash
# Check for secrets
git log --grep="password\|secret\|key" --oneline

# Dependency security
pip audit
```

### Database Security
- Use environment variables for credentials
- Enable SSL in production
- Regular backups
- Principle of least privilege for DB users
