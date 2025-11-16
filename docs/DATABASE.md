# Database Documentation

## Overview

The Finance Tracker API uses PostgreSQL with SQLAlchemy ORM and Alembic for migrations. The database supports schema-based environment separation for safe development.

## Database Models

### User Model
```python
class User(Base):
    __tablename__ = "users"

    id: int (Primary Key)
    email: str (Unique, Indexed)
    hashed_password: str
    is_active: bool (Default: True)
    created_at: datetime
    updated_at: datetime

    # Relationships
    transactions: List[Transaction]
    budgets: List[Budget]
```

### Transaction Model
```python
class Transaction(Base):
    __tablename__ = "transactions"

    id: int (Primary Key)
    amount: Decimal(10, 2)
    description: str
    category: str (Nullable)
    type: str (income/expense)
    date: datetime (Default: now)
    created_at: datetime
    updated_at: datetime
    user_id: int (Foreign Key -> users.id)

    # Relationships
    user: User
```

### Budget Model
```python
class Budget(Base):
    __tablename__ = "budgets"

    id: int (Primary Key)
    category: str(50)
    amount: Decimal(10, 2)
    period: str(20) (weekly/monthly/yearly)
    is_active: bool (Default: True)
    created_at: datetime
    updated_at: datetime
    user_id: int (Foreign Key -> users.id)

    # Relationships
    user: User
```

## Schema Structure

### Development vs Production
```sql
-- Development schema
CREATE SCHEMA dev;

-- Production schema
CREATE SCHEMA prd;

-- Tables are created in respective schemas
-- dev.users, dev.transactions, dev.budgets
-- prd.users, prd.transactions, prd.budgets
```

### Benefits of Schema Separation
- Safe development without affecting production
- Easy data isolation
- Simplified backup/restore procedures
- Clear environment boundaries

## Database Relationships

```
User (1) ──────── (N) Transaction
  │
  └─────────────── (N) Budget

# One user can have many transactions
# One user can have many budgets
# Transactions are categorized and can be compared against budgets
```

## Indexes

### Existing Indexes
```sql
-- Primary keys (automatic)
users.id
transactions.id
budgets.id

-- Unique constraints
users.email (unique index)

-- Foreign key indexes (automatic)
transactions.user_id
budgets.user_id
```

### Recommended Additional Indexes (Phase 4)
```sql
-- Query performance optimization
CREATE INDEX idx_transactions_user_date ON transactions(user_id, date);
CREATE INDEX idx_transactions_category ON transactions(category);
CREATE INDEX idx_transactions_type ON transactions(type);
CREATE INDEX idx_budgets_user_category ON budgets(user_id, category);
CREATE INDEX idx_budgets_period ON budgets(period);
```

## Common Queries

### Monthly Spending Summary
```sql
SELECT
    EXTRACT(year FROM date) as year,
    EXTRACT(month FROM date) as month,
    SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income,
    SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as total_expenses,
    COUNT(*) as transaction_count
FROM transactions
WHERE user_id = ?
    AND EXTRACT(year FROM date) = ?
    AND EXTRACT(month FROM date) = ?
GROUP BY EXTRACT(year FROM date), EXTRACT(month FROM date);
```

### Category Breakdown
```sql
SELECT
    category,
    SUM(ABS(amount)) as total_amount,
    COUNT(*) as transaction_count,
    ROUND(SUM(ABS(amount)) * 100.0 / SUM(SUM(ABS(amount))) OVER (), 2) as percentage
FROM transactions
WHERE user_id = ?
    AND amount < 0  -- Only expenses
    AND EXTRACT(year FROM date) = ?
    AND EXTRACT(month FROM date) = ?
GROUP BY category
ORDER BY total_amount DESC;
```

### Budget vs Actual
```sql
SELECT
    b.category,
    b.amount as budget_amount,
    COALESCE(SUM(ABS(t.amount)), 0) as actual_amount,
    b.amount - COALESCE(SUM(ABS(t.amount)), 0) as remaining_amount,
    ROUND(COALESCE(SUM(ABS(t.amount)), 0) * 100.0 / b.amount, 2) as percentage_used
FROM budgets b
LEFT JOIN transactions t ON b.category = t.category
    AND t.user_id = b.user_id
    AND t.amount < 0  -- Only expenses
    AND EXTRACT(year FROM t.date) = ?
    AND EXTRACT(month FROM t.date) = ?
WHERE b.user_id = ?
    AND b.is_active = true
    AND b.period = 'monthly'
GROUP BY b.id, b.category, b.amount;
```

## Migration Management

### Alembic Configuration
```python
# alembic/env.py
target_metadata = Base.metadata

def run_migrations_online():
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
```

### Common Migration Commands
```bash
# Generate migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

### Migration Best Practices
1. **Always review** auto-generated migrations
2. **Test migrations** on development data first
3. **Backup database** before production migrations
4. **Use descriptive names** for migration files
5. **Handle data migrations** separately if needed

## Data Types

### Decimal Precision
```python
# Financial amounts use Decimal(10, 2)
# Supports values up to 99,999,999.99
# Avoids floating-point precision issues
amount = Column(Numeric(10, 2), nullable=False)
```

### Timestamps
```python
# All models include created_at and updated_at
created_at = Column(DateTime(timezone=True), server_default=func.now())
updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

### String Lengths
```python
# Optimized string lengths
email = Column(String, nullable=False)  # No limit for emails
category = Column(String(50), nullable=False)  # Category names
period = Column(String(20), nullable=False)  # Budget periods
```

## Performance Considerations

### Connection Pooling
```python
# SQLAlchemy engine configuration
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600
)
```

### Query Optimization
- Use `select_related()` for foreign key relationships
- Implement pagination for large result sets
- Add database indexes for frequently queried columns
- Use database-level aggregations instead of Python calculations

### Monitoring Queries
```sql
-- Enable query logging (PostgreSQL)
SET log_statement = 'all';
SET log_min_duration_statement = 1000;  -- Log slow queries (>1s)
```

## Backup and Recovery

### Backup Strategy
```bash
# Full database backup
pg_dump finance_tracker > backup_$(date +%Y%m%d).sql

# Schema-specific backup
pg_dump -n dev finance_tracker > dev_backup_$(date +%Y%m%d).sql
pg_dump -n prd finance_tracker > prd_backup_$(date +%Y%m%d).sql

# Compressed backup
pg_dump finance_tracker | gzip > backup_$(date +%Y%m%d).sql.gz
```

### Recovery
```bash
# Restore full database
psql finance_tracker < backup_20241115.sql

# Restore specific schema
psql -c "DROP SCHEMA IF EXISTS dev CASCADE;" finance_tracker
psql finance_tracker < dev_backup_20241115.sql
```

## Security

### Access Control
- Database users have minimal required permissions
- Application uses dedicated database user
- No direct database access for end users
- All queries go through SQLAlchemy ORM

### Data Protection
- Passwords are hashed using bcrypt
- No sensitive data in plain text
- Environment-based configuration
- Schema separation for data isolation

## Future Enhancements (Phase 4)

### Performance Improvements
- Read replicas for analytics queries
- Connection pooling optimization
- Query result caching
- Database partitioning for large datasets

### Additional Features
- Audit logging for data changes
- Soft deletes for data recovery
- Data archiving for old transactions
- Full-text search capabilities
