# API Documentation

Complete REST API reference for the Finance Tracker API with ML-powered categorization.

## Base Information

- **Base URL**: `http://localhost:8000/api/v1`
- **Authentication**: JWT Bearer tokens
- **Content Type**: `application/json`
- **API Version**: v1.0.0

## Authentication Endpoints

### Register User
```http
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login User
```http
POST /auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

## Transaction Endpoints

### List Transactions
```http
GET /transactions/?skip=0&limit=100&category=food&type=expense
```

**Query Parameters:**
- `skip` (int): Number of records to skip (pagination)
- `limit` (int): Maximum records to return (max 100)
- `category` (string): Filter by category
- `type` (string): Filter by type (income/expense)
- `start_date` (date): Filter from date (YYYY-MM-DD)
- `end_date` (date): Filter to date (YYYY-MM-DD)

**Response (200):**
```json
[
  {
    "id": 1,
    "amount": 25.50,
    "description": "Coffee shop",
    "type": "expense",
    "category": "food",
    "date": "2024-01-01T10:30:00Z",
    "created_at": "2024-01-01T10:30:00Z"
  }
]
```

### Create Transaction
```http
POST /transactions/
```

**Request Body:**
```json
{
  "amount": 25.50,
  "description": "Coffee shop",
  "type": "expense",
  "category": "food"
}
```

### Get Transaction
```http
GET /transactions/{id}
```

### Update Transaction
```http
PUT /transactions/{id}
```

### Delete Transaction
```http
DELETE /transactions/{id}
```

## Budget Endpoints

### List Budgets
```http
GET /budgets/?category=food&period=monthly
```

### Create Budget
```http
POST /budgets/
```

**Request Body:**
```json
{
  "category": "food",
  "amount": 500.00,
  "period": "monthly"
}
```

**Response (201):**
```json
{
  "id": 1,
  "category": "food",
  "amount": 500.00,
  "period": "monthly",
  "spent": 125.50,
  "remaining": 374.50,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Get/Update/Delete Budget
```http
GET /budgets/{id}
PUT /budgets/{id}
DELETE /budgets/{id}
```

## ML Categorization Endpoints

### Categorize Transaction
```http
POST /categorization/categorize
```

**Request Body:**
```json
{
  "description": "Starbucks coffee purchase",
  "amount": 5.99,
  "merchant": "Starbucks"
}
```

**Response (200):**
```json
{
  "category": "food",
  "confidence": 0.87,
  "method": "ml_model",
  "alternatives": [
    {"category": "entertainment", "confidence": 0.12}
  ]
}
```

### Batch Categorization
```http
POST /categorization/batch
```

**Request Body:**
```json
{
  "transactions": [
    {"description": "McDonald's", "amount": 8.99},
    {"description": "Shell Gas", "amount": 45.00}
  ]
}
```

## Insights & Analytics Endpoints

### Dashboard Summary
```http
GET /insights/dashboard/{year}/{month}
```

**Response (200):**
```json
{
  "monthly_summary": {
    "total_income": 3000.00,
    "total_expenses": 2250.00,
    "net_income": 750.00,
    "transaction_count": 45
  },
  "category_breakdown": [
    {"category": "food", "amount": 450.00, "percentage": 20.0},
    {"category": "transport", "amount": 300.00, "percentage": 13.3}
  ],
  "budget_comparison": [
    {
      "category": "food",
      "budgeted": 500.00,
      "spent": 450.00,
      "remaining": 50.00,
      "percentage_used": 90.0
    }
  ]
}
```

### Spending Trends
```http
GET /insights/spending-trends?period=6months
```

### Category Analysis
```http
GET /insights/category-breakdown/{year}/{month}
```

### Budget Performance
```http
GET /insights/budget-vs-actual/{year}/{month}
```

## File Upload Endpoints

### Upload File for Validation
```http
POST /files/upload
```

**Request:** Multipart form data with file

**Response (200):**
```json
{
  "filename": "transactions.csv",
  "rows_detected": 150,
  "columns": ["date", "amount", "description", "category"],
  "validation_errors": [],
  "preview": [
    {"date": "2024-01-01", "amount": "25.50", "description": "Coffee"}
  ]
}
```

### Import Transactions
```http
POST /files/import
```

### Download Templates
```http
GET /files/template/csv
GET /files/template/excel
```

## ML Monitoring Endpoints

### Model Versions
```http
GET /ml/models/versions
```

### Active Model Info
```http
GET /ml/models/active
```

### Submit Feedback
```http
POST /ml/feedback
```

**Request Body:**
```json
{
  "description": "Coffee shop",
  "predicted_category": "shopping",
  "actual_category": "food",
  "feedback_type": "correction"
}
```

## Advanced Reports Endpoints

### Spending Trends Report
```http
GET /reports/spending-trends?start_date=2024-01-01&end_date=2024-12-31
```

### Category Analysis Report
```http
GET /reports/category-analysis?period=yearly
```

### Budget Performance Report
```http
GET /reports/budget-performance?year=2024
```

## Authentication

All endpoints except `/auth/register` and `/auth/login` require authentication.

**Header:**
```
Authorization: Bearer <jwt_token>
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "amount"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 429 Rate Limited
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds",
  "retry_after": 60
}
```

## Rate Limits

- **Authentication**: 5 attempts per minute
- **API Requests**: 60 requests per minute
- **File Uploads**: 10 uploads per hour
- **Bulk Operations**: 5 operations per minute

## Response Formats

All successful responses include:
- **Status Code**: HTTP status code
- **Data**: Response payload
- **Timestamp**: Server timestamp (in headers)
- **Request ID**: Unique request identifier (in headers)

## 🔗 Interactive Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/api/v1/openapi.json`
