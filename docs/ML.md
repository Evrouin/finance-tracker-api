# Machine Learning Documentation

Comprehensive guide to the ML-powered transaction categorization system in the Finance Tracker API.

## Overview

The Finance Tracker API uses a hybrid machine learning approach combining keyword-based rules with trained ML models to automatically categorize financial transactions with high accuracy and confidence scoring.

## ML System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    TRANSACTION INPUT                         │
│              "Starbucks coffee purchase"                     │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│                CATEGORIZATION ENGINE                         │
│                                                              │
│  ┌─────────────────┐ ┌─────────────────┐ ┌───────────────┐   │
│  │   KEYWORD       │ │   ML MODEL      │ │  CONFIDENCE   │   │
│  │   MATCHING      │ │   PREDICTION    │ │   SCORING     │   │
│  │                 │ │                 │ │               │   │
│  │ • Rule-based    │ │ • TF-IDF        │ │ • Threshold   │   │
│  │ • Fast lookup   │ │ • Logistic Reg  │ │ • Fallback    │   │
│  │ • High precision│ │ • 85%+ accuracy │ │ • User choice │   │
│  └─────────────────┘ └─────────────────┘ └───────────────┘   │
│                              │                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                FEEDBACK SYSTEM                          │ │
│  │  User Corrections → Model Improvement → Retraining      │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────┬────────────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────────────┐
│                 CATEGORY OUTPUT                              │
│     Category: "food" | Confidence: 0.87 | Method: "ml"       │
└──────────────────────────────────────────────────────────────┘
```

## ML Components

### **1. ML Predictor** (`app/ml/predictor.py`)
- **Primary Interface**: `MLCategorizer` class with singleton `ml_categorizer`
- **Hybrid Approach**: Combines keyword matching with ML predictions
- **Confidence Scoring**: Returns confidence levels for predictions
- **Fallback Logic**: Graceful degradation when ML models unavailable

### **2. Model Manager** (`app/ml/model_manager.py`)
- **Version Control**: Manages multiple model versions
- **A/B Testing**: Supports model comparison and gradual rollouts
- **Performance Tracking**: Monitors model accuracy and performance
- **Model Registry**: Centralized model storage and metadata

### **3. Online Learning** (`app/ml/online_learning.py`)
- **Feedback Collection**: Captures user corrections and confirmations
- **Incremental Learning**: Updates models based on user feedback
- **Performance Monitoring**: Tracks model performance over time
- **Batch Processing**: Processes feedback in batches for efficiency

### **4. Training Pipeline** (`app/ml/training/train_model.py`)
- **Data Preparation**: Cleans and preprocesses transaction data
- **Feature Engineering**: TF-IDF vectorization of transaction descriptions
- **Model Training**: Logistic Regression with hyperparameter tuning
- **Model Evaluation**: Cross-validation and performance metrics

## Categorization Strategy

### **Hybrid Approach Flow**
```python
def categorize_transaction(description: str) -> tuple[str, float]:
    # 1. Try keyword matching first (fast, high precision)
    keyword_category = keyword_matcher.match(description)
    if keyword_category:
        return keyword_category, 1.0

    # 2. Use ML model prediction
    if ml_model.is_available():
        category, confidence = ml_model.predict_with_confidence(description)
        if confidence >= CONFIDENCE_THRESHOLD:
            return category, confidence

    # 3. Fallback to "other" category
    return "other", 0.0
```

### **Keyword Matching Rules**
```python
CATEGORY_KEYWORDS = {
    "food": [
        "restaurant", "cafe", "coffee", "starbucks", "mcdonalds",
        "pizza", "burger", "lunch", "dinner", "grocery", "supermarket"
    ],
    "transport": [
        "gas", "fuel", "uber", "lyft", "taxi", "bus", "train",
        "parking", "toll", "metro", "subway"
    ],
    "entertainment": [
        "movie", "cinema", "netflix", "spotify", "game", "concert",
        "theater", "museum", "park", "zoo"
    ],
    # ... more categories
}
```

## ML Model Details

### **Algorithm: TF-IDF + Logistic Regression**
- **Vectorization**: TF-IDF (Term Frequency-Inverse Document Frequency)
- **Classification**: Logistic Regression with L2 regularization
- **Features**: Transaction descriptions, amounts, merchant names
- **Categories**: 8 main categories (food, transport, shopping, etc.)

### **Model Performance**
- **Accuracy**: 85%+ on test data
- **Precision**: 87% average across categories
- **Recall**: 83% average across categories
- **F1-Score**: 85% average across categories
- **Confidence Threshold**: 0.7 for automatic categorization

### **Training Data Requirements**
```python
# Minimum training data per category
MIN_SAMPLES_PER_CATEGORY = 50

# Training data format
training_data = [
    {"description": "Starbucks coffee", "category": "food"},
    {"description": "Shell gas station", "category": "transport"},
    {"description": "Netflix subscription", "category": "entertainment"},
    # ... more examples
]
```

## Model Training

### **Training Command**
```bash
# Train new model with current data
python -m app.ml.training.train_model

# Train with specific parameters
python -m app.ml.training.train_model --min-samples 100 --test-size 0.2
```

### **Training Process**
1. **Data Collection**: Extract transactions from database
2. **Data Cleaning**: Remove duplicates, normalize text
3. **Feature Engineering**: TF-IDF vectorization
4. **Model Training**: Fit Logistic Regression classifier
5. **Evaluation**: Cross-validation and metrics calculation
6. **Model Saving**: Serialize model and metadata
7. **Registration**: Register new model version

### **Training Configuration**
```python
# app/ml/training/config.py
TRAINING_CONFIG = {
    "min_samples_per_category": 50,
    "test_size": 0.2,
    "random_state": 42,
    "max_features": 5000,
    "ngram_range": (1, 2),
    "regularization": "l2",
    "solver": "liblinear"
}
```

## Model Versioning & A/B Testing

### **Model Registry Structure**
```json
{
  "models": [
    {
      "version": "v1.0.0",
      "created_at": "2024-01-01T00:00:00Z",
      "accuracy": 0.85,
      "precision": 0.87,
      "recall": 0.83,
      "f1_score": 0.85,
      "training_samples": 1500,
      "is_active": false
    },
    {
      "version": "v1.1.0",
      "created_at": "2024-02-01T00:00:00Z",
      "accuracy": 0.87,
      "precision": 0.89,
      "recall": 0.85,
      "f1_score": 0.87,
      "training_samples": 2000,
      "is_active": true
    }
  ],
  "active_version": "v1.1.0",
  "ab_test_config": null
}
```

### **A/B Testing Setup**
```python
# Setup A/B test between two model versions
ab_test_config = {
    "name": "model_comparison_v1.0_vs_v1.1",
    "model_a_version": "v1.0.0",
    "model_b_version": "v1.1.0",
    "traffic_split": 0.5,  # 50/50 split
    "start_date": "2024-03-01T00:00:00Z",
    "end_date": "2024-03-31T23:59:59Z",
    "metrics_to_track": ["accuracy", "user_satisfaction", "correction_rate"]
}
```

## 🔄 Online Learning & Feedback

### **Feedback Collection**
```python
# Explicit feedback from user corrections
feedback_data = {
    "transaction_id": 123,
    "description": "Coffee shop purchase",
    "predicted_category": "shopping",
    "actual_category": "food",
    "feedback_type": "correction",
    "user_id": 456,
    "timestamp": "2024-01-01T12:00:00Z"
}

# Implicit feedback from user behavior
implicit_feedback = {
    "transaction_id": 124,
    "category_changed": True,
    "time_to_change": 30,  # seconds
    "original_category": "entertainment",
    "final_category": "food"
}
```

### **Model Improvement Process**
1. **Feedback Collection**: Gather user corrections and confirmations
2. **Data Validation**: Validate feedback quality and consistency
3. **Batch Processing**: Process feedback in batches for efficiency
4. **Incremental Training**: Update model with new data
5. **Performance Evaluation**: Test updated model performance
6. **Model Deployment**: Deploy improved model if performance increases

### **Feedback Statistics**
```python
feedback_stats = {
    "total_feedback": 1250,
    "corrections": 890,
    "confirmations": 360,
    "correction_rate": 0.712,  # 71.2% of predictions corrected
    "most_corrected_category": "shopping",
    "accuracy_improvement": 0.03,  # 3% improvement from feedback
    "last_updated": "2024-01-15T00:00:00Z"
}
```

## API Integration

### **Categorization Endpoint**
```http
POST /api/v1/categorization/categorize
Content-Type: application/json

{
  "description": "Starbucks coffee purchase",
  "amount": 5.99,
  "merchant": "Starbucks"
}
```

**Response:**
```json
{
  "category": "food",
  "confidence": 0.87,
  "method": "ml_model",
  "alternatives": [
    {"category": "entertainment", "confidence": 0.12},
    {"category": "shopping", "confidence": 0.01}
  ],
  "model_version": "v1.1.0"
}
```

### **Batch Categorization**
```http
POST /api/v1/categorization/batch
Content-Type: application/json

{
  "transactions": [
    {"description": "McDonald's lunch", "amount": 8.99},
    {"description": "Shell gas station", "amount": 45.00},
    {"description": "Netflix subscription", "amount": 15.99}
  ]
}
```

### **Feedback Submission**
```http
POST /api/v1/ml/feedback
Content-Type: application/json

{
  "transaction_description": "Coffee shop",
  "predicted_category": "shopping",
  "actual_category": "food",
  "feedback_type": "correction"
}
```

## ML Monitoring & Analytics

### **Model Performance Metrics**
```python
performance_metrics = {
    "model_version": "v1.1.0",
    "accuracy": 0.87,
    "precision_by_category": {
        "food": 0.89,
        "transport": 0.85,
        "shopping": 0.88,
        "entertainment": 0.84
    },
    "recall_by_category": {
        "food": 0.91,
        "transport": 0.82,
        "shopping": 0.86,
        "entertainment": 0.79
    },
    "prediction_distribution": {
        "food": 0.35,
        "transport": 0.20,
        "shopping": 0.25,
        "entertainment": 0.15,
        "other": 0.05
    },
    "average_confidence": 0.78,
    "predictions_per_day": 150,
    "correction_rate": 0.15  # 15% of predictions corrected
}
```

### **ML Monitoring Endpoints**
```http
# Get model performance dashboard
GET /api/v1/ml/performance/dashboard

# List all model versions
GET /api/v1/ml/models/versions

# Get active model information
GET /api/v1/ml/models/active

# Activate specific model version
POST /api/v1/ml/models/activate/{version}

# Setup A/B test
POST /api/v1/ml/ab-test/setup
```

## Configuration & Deployment

### **ML Configuration**
```python
# app/core/config.py
class Settings:
    # ML Model Settings
    ML_MODEL_PATH: str = "models/"
    ML_CONFIDENCE_THRESHOLD: float = 0.7
    ML_FALLBACK_CATEGORY: str = "other"
    ML_MAX_FEATURES: int = 5000
    ML_NGRAM_RANGE: tuple = (1, 2)

    # Online Learning Settings
    FEEDBACK_BATCH_SIZE: int = 100
    RETRAINING_THRESHOLD: int = 500  # Retrain after 500 feedback items
    MODEL_PERFORMANCE_THRESHOLD: float = 0.05  # 5% improvement required

    # A/B Testing Settings
    AB_TEST_MIN_SAMPLES: int = 1000
    AB_TEST_SIGNIFICANCE_LEVEL: float = 0.05
```

### **Model Deployment**
```bash
# Check ML model status
make ml-info

# Train new model
make ml-train

# Test ML model availability
make ml-test

# Deploy model to production
python -m app.ml.deployment.deploy_model --version v1.1.0
```

## Performance Optimization

### **Caching Strategy**
- **Model Caching**: Keep trained models in memory
- **Prediction Caching**: Cache frequent predictions
- **Feature Caching**: Cache TF-IDF vectors for common descriptions

### **Batch Processing**
- **Feedback Processing**: Process user feedback in batches
- **Bulk Categorization**: Efficient batch prediction API
- **Model Updates**: Incremental model updates

### **Resource Management**
- **Memory Usage**: Efficient model storage and loading
- **CPU Optimization**: Optimized prediction algorithms
- **Disk I/O**: Compressed model serialization

## Troubleshooting

### **Common Issues**

**Model Not Loading**
```python
# Check model availability
if not ml_categorizer.is_available():
    logger.warning("ML model not available, using keyword fallback")

# Check model path
model_path = settings.ML_MODEL_PATH
if not os.path.exists(model_path):
    logger.error(f"Model path not found: {model_path}")
```

**Low Prediction Confidence**
```python
# Adjust confidence threshold
if confidence < settings.ML_CONFIDENCE_THRESHOLD:
    return "other", 0.0  # Fallback to uncategorized

# Check training data quality
if training_samples < MIN_SAMPLES_PER_CATEGORY:
    logger.warning(f"Insufficient training data for category: {category}")
```

**Performance Issues**
```python
# Enable prediction caching
@lru_cache(maxsize=1000)
def predict_cached(description: str) -> tuple[str, float]:
    return ml_model.predict_with_confidence(description)

# Use batch prediction for multiple transactions
categories = ml_model.predict_batch(descriptions)
```

## Further Reading

- **Scikit-learn Documentation**: https://scikit-learn.org/
- **TF-IDF Explanation**: Understanding text vectorization
- **Logistic Regression**: Classification algorithm details
- **Online Learning**: Incremental model updates
- **A/B Testing**: Statistical significance and model comparison

This ML system provides intelligent, adaptive transaction categorization that improves over time through user feedback and continuous learning.
