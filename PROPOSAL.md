# 💰 Finance Tracker API

### **Project Proposal for Portfolio**

---

## 🧩 **Overview**

The **Finance Tracker API** is a backend service designed to help users automatically track, analyze, and manage their personal or small business finances in one unified platform.

It allows users to:

* Upload transaction files or manually log expenses/income
* Automatically categorize and summarize financial activity
* Set monthly budgets and savings goals
* View analytics on spending trends
* Receive insights or alerts when nearing budget thresholds

Unlike existing apps (Mint, Wallet, GCash tracker), this API focuses on **privacy-first, region-agnostic**, and **automation-friendly** financial management — ideal for markets without standardized banking APIs.

---

## 🎯 **Real-World Problem**

In many regions, users rely on **multiple disconnected financial platforms** (GCash, BDO, Maya, etc.) and **manual record-keeping** to track money.

* **No unified API:** There’s no standard way to sync data across e-wallets, banks, or CSV exports.
* **Manual categorization:** Users spend time labeling every transaction.
* **No personal insights:** Few tools offer localized analysis (e.g., “You spend ₱1,200/month on transport”).

This API solves that gap by providing an **open, pluggable backend** that handles these functions programmatically and securely.

---

## ⚙️ **Key Features**

| Feature                    | Description                                                                       |
| -------------------------- | --------------------------------------------------------------------------------- |
| **User Authentication**    | JWT-based signup/login using FastAPI and SQLAlchemy                               |
| **Transaction Management** | CRUD for income, expenses, and transfer transactions                              |
| **Smart Categorization**   | Auto-label transactions (e.g., “Starbucks → Food & Beverage”) using keyword rules |
| **Goal & Budget Tracking** | Define monthly budgets, get warnings when exceeding limits                        |
| **Reports & Insights**     | Summaries by category, daily/monthly charts, net worth trends                     |
| **File Upload (Optional)** | Upload CSVs or Excel statements to auto-ingest transactions                       |
| **Async Background Tasks** | Validate and categorize uploaded files asynchronously                             |
| **Audit & Logging**        | User action logging and summary history                                           |
| **Extensible API**         | Future support for open banking APIs and webhooks                                 |

---

## 🧱 **System Architecture**

```
                    ┌────────────────────────────┐
                    │        Frontend UI          │
                    │  (React / Flutter app)      │
                    └────────────┬────────────────┘
                                 │
                     REST/JSON   │
                                 ▼
                    ┌────────────────────────────┐
                    │       FastAPI Backend       │
                    │ - Auth (JWT)                │
                    │ - Transactions API          │
                    │ - Budget & Goals API        │
                    │ - Insights API              │
                    └────────────┬────────────────┘
                                 │
                     Async Tasks │  File Uploads
                     (Celery)    │  (S3/local)
                                 ▼
                    ┌────────────────────────────┐
                    │   PostgreSQL (RDS/Local)    │
                    │   Tables: users, txns, ...   │
                    └────────────────────────────┘
```

---

## 🧩 **Tech Stack**

| Layer               | Technology                           |
| ------------------- | ------------------------------------ |
| **Framework**       | FastAPI (async REST API)             |
| **Database**        | PostgreSQL + SQLAlchemy + Alembic    |
| **Auth**            | JWT (via PyJWT or fastapi-jwt-auth)  |
| **Caching**         | Redis (optional, for reports)        |
| **Background Jobs** | Celery or FastAPI BackgroundTasks    |
| **Validation**      | Pydantic models for request/response |
| **Testing**         | pytest + HTTPX for integration tests |
| **Deployment**      | Docker + AWS EC2 / Render / Railway  |

---

## 🧩 **Sample Database Schema**

| Table            | Key Columns                                                          | Description                            |
| ---------------- | -------------------------------------------------------------------- | -------------------------------------- |
| **users**        | `id`, `email`, `hashed_password`, `created_at`                       | User accounts                          |
| **transactions** | `id`, `user_id`, `type`, `amount`, `category`, `description`, `date` | Expense/income records                 |
| **categories**   | `id`, `name`, `type`                                                 | Predefined and user-defined categories |
| **budgets**      | `id`, `user_id`, `category_id`, `limit_amount`, `month`, `year`      | Budget goals                           |
| **insights**     | `id`, `user_id`, `month`, `spending_summary`, `trend`                | Cached reports                         |

---

## 🚀 **Example Endpoints**

| Method | Endpoint                           | Description                           |
| ------ | ---------------------------------- | ------------------------------------- |
| `POST` | `/auth/register`                   | Register new user                     |
| `POST` | `/auth/login`                      | Login and get JWT token               |
| `POST` | `/transactions`                    | Add new transaction                   |
| `GET`  | `/transactions?month=11&year=2025` | Retrieve transactions for given month |
| `POST` | `/budgets`                         | Create or update budget               |
| `GET`  | `/insights/summary`                | Get summarized spending insights      |
| `POST` | `/files/upload`                    | Upload CSV statement for auto import  |

---

## 🔒 **Security & Privacy**

- Password hashing with bcrypt
- JWT token expiration and refresh
- Input validation and SQL injection prevention
- Rate limiting on sensitive endpoints
- Data encryption at rest for financial data

---

## 🧪 **Testing Strategy**

- Unit tests for business logic (budgets, categorization)
- Integration tests for API endpoints
- Database migration testing
- Load testing for file upload endpoints

---

## 🚀 **Deployment & Monitoring**

- Containerized with Docker
- Environment-based configuration
- Database migrations via Alembic
- Health check endpoints
- Basic logging and error tracking

---

## 📊 **Sample API Response**

```json
{
  "transactions": [
    {
      "id": 123,
      "amount": -450.00,
      "category": "Food & Beverage",
      "description": "Starbucks Coffee",
      "date": "2025-11-15",
      "type": "expense"
    }
  ],
  "total_count": 1,
  "page": 1
}
```

---

## 📊 **Possible Extensions**

* AI-powered transaction categorization (via OpenAI embeddings or custom ML)
* Integration with Philippine e-wallet CSV exports (GCash, Maya, PayMaya, BDO)
* REST API + Web UI combo (FastAPI backend + React dashboard)
* SMS or email alerts for spending thresholds
* Public REST API for developers

---

## 🧠 **Why This Project Matters**

This project shows **end-to-end backend mastery**:

* Designing relational schemas
* Writing async APIs with clean architecture
* Implementing real-world financial logic (budgets, reports)
* Handling files and background tasks
* Building scalable, production-ready systems

And it solves a **real unsolved problem** — empowering users in markets without unified banking APIs to still automate and understand their financial data.
