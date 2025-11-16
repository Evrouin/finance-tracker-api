# Contributing Guidelines

## Welcome Contributors!

Thank you for your interest in contributing to the Finance Tracker API! This document provides guidelines and information for contributors.

## Getting Started

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Git
- Basic understanding of FastAPI, SQLAlchemy, and pytest

### Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/Evrouin/finance-tracker-api.git
cd finance-tracker-api

# Set up development environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install development dependencies
make dev

# Set up pre-commit hooks
pre-commit install

# Configure environment
cp .env.example .env
# Edit .env with your local database settings

# Set up database
createdb finance_tracker_dev
alembic upgrade head

# Run tests to verify setup
make test
```

## Development Workflow

### 1. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
# OR
git checkout -b fix/issue-description
```

### 2. Make Changes
- Follow the existing code structure and patterns
- Write tests for new functionality
- Update documentation as needed
- Follow code style guidelines

### 3. Test Your Changes
```bash
# Run all tests
make test

# Run specific test types
make test-unit
make test-service
make test-api

# Check code quality
make lint
make format
```

### 4. Commit Changes
```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add budget spending analysis endpoint"
```

### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
# Create pull request on GitHub
```

## Code Style Guidelines

### Python Code Style
- **PEP 8**: Follow Python style guidelines
- **Black**: Use Black for code formatting (`make format`)
- **isort**: Sort imports properly
- **Type Hints**: Include type annotations for all functions
- **Docstrings**: Document all public functions and classes

### Example Code Style
```python
from typing import List, Optional
from decimal import Decimal

def calculate_budget_spending(
    db: Session,
    user_id: int,
    category: str,
    year: int,
    month: int
) -> Optional[Decimal]:
    """
    Calculate total spending for a budget category in a specific month.

    Args:
        db: Database session
        user_id: User identifier
        category: Budget category name
        year: Target year
        month: Target month (1-12)

    Returns:
        Total spending amount or None if no transactions found
    """
    # Implementation here
    pass
```

### API Design Guidelines
- **RESTful URLs**: Use resource-based URLs
- **HTTP Methods**: Use appropriate HTTP methods (GET, POST, PUT, DELETE)
- **Status Codes**: Return proper HTTP status codes
- **Response Format**: Consistent JSON response structure
- **Error Handling**: Proper error messages and status codes

## Testing Guidelines

### Test Structure
```python
class TestBudgetService:
    """Unit tests for budget service functionality"""

    def test_create_budget_success(self):
        """Test successful budget creation"""
        # Arrange
        budget_data = BudgetCreate(
            category="food",
            amount=Decimal("500.00"),
            period="monthly"
        )

        # Act
        result = create_budget(db, budget_data, user_id=1)

        # Assert
        assert result.category == "food"
        assert result.amount == Decimal("500.00")
```

### Testing Best Practices
- **Arrange-Act-Assert**: Structure tests clearly
- **Descriptive Names**: Test names should explain what they test
- **One Assertion**: Focus on one thing per test
- **Use Fixtures**: Leverage pytest fixtures for common setup
- **Mock External Dependencies**: Isolate units under test
- **Test Edge Cases**: Include boundary conditions and error cases

### Required Tests for New Features
- **Unit Tests**: Test individual functions/methods
- **API Tests**: Test endpoint behavior
- **Schema Tests**: Test Pydantic model validation
- **Integration Tests**: Test component interactions (if applicable)

## Documentation Guidelines

### Code Documentation
- **Docstrings**: All public functions and classes
- **Type Hints**: Complete type annotation
- **Comments**: Explain complex business logic
- **README Updates**: Update README for new features

### API Documentation
- **Endpoint Documentation**: Clear descriptions and examples
- **Schema Documentation**: Document request/response models
- **Error Documentation**: Document possible error responses

## Database Changes

### Migration Guidelines
```bash
# Create new migration
alembic revision --autogenerate -m "Add new column to transactions"

# Review generated migration
# Edit migration file if needed

# Test migration
alembic upgrade head
alembic downgrade -1  # Test rollback

# Commit migration files
git add alembic/versions/
git commit -m "db: add new column to transactions table"
```

### Database Best Practices
- **Review Migrations**: Always review auto-generated migrations
- **Test Rollbacks**: Ensure migrations can be rolled back
- **Data Migrations**: Handle data transformations carefully
- **Backup First**: Backup database before major changes

## Pull Request Guidelines

### PR Checklist
- [ ] Tests pass (`make test`)
- [ ] Code is formatted (`make format`)
- [ ] Linting passes (`make lint`)
- [ ] Documentation updated
- [ ] Migration files included (if applicable)
- [ ] PR description explains changes
- [ ] Related issues referenced

### PR Description Template
```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

## Related Issues
Fixes #123
Related to #456

## Screenshots (if applicable)
Add screenshots for UI changes.
```

## Issue Reporting

### Bug Reports
```markdown
**Bug Description**
Clear description of the bug.

**Steps to Reproduce**
1. Step one
2. Step two
3. Step three

**Expected Behavior**
What should happen.

**Actual Behavior**
What actually happens.

**Environment**
- OS: [e.g., macOS, Ubuntu]
- Python version: [e.g., 3.11.5]
- Database: [e.g., PostgreSQL 15]
```

### Feature Requests
```markdown
**Feature Description**
Clear description of the proposed feature.

**Use Case**
Why is this feature needed?

**Proposed Solution**
How should this feature work?

**Alternatives Considered**
Other approaches considered.
```

## Code Review Process

### For Contributors
- **Respond to Feedback**: Address review comments promptly
- **Ask Questions**: Clarify unclear feedback
- **Update Tests**: Modify tests based on code changes
- **Rebase if Needed**: Keep PR up to date with main branch

### Review Criteria
- **Functionality**: Does the code work as intended?
- **Tests**: Are there adequate tests?
- **Code Quality**: Is the code readable and maintainable?
- **Performance**: Are there any performance concerns?
- **Security**: Are there any security implications?
- **Documentation**: Is the code properly documented?

## Release Process

### Version Numbering
- **Semantic Versioning**: MAJOR.MINOR.PATCH
- **Major**: Breaking changes
- **Minor**: New features (backward compatible)
- **Patch**: Bug fixes (backward compatible)

### Release Checklist
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Migration files tested
- [ ] Performance impact assessed
- [ ] Security review completed
- [ ] Changelog updated

## Getting Help

### Communication Channels
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and discussions
- **Pull Request Comments**: Code-specific discussions

### Resources
- **Documentation**: `/docs` folder
- **Development Guides**: `/guides` folder
- **API Documentation**: http://localhost:8000/docs
- **Testing Guide**: `/docs/TESTING.md`

## Recognition

Contributors will be recognized in:
- **CONTRIBUTORS.md**: List of all contributors
- **Release Notes**: Major contributions highlighted
- **GitHub**: Contributor statistics and badges

## Code of Conduct

### Our Standards
- **Be Respectful**: Treat all contributors with respect
- **Be Inclusive**: Welcome contributors from all backgrounds
- **Be Constructive**: Provide helpful feedback
- **Be Patient**: Help newcomers learn and contribute

### Unacceptable Behavior
- Harassment or discrimination
- Trolling or insulting comments
- Personal attacks
- Publishing private information

## License

By contributing to this project, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for contributing to the Finance Tracker API! Your contributions help make this project better for everyone.
