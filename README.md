# Credit Approval System

Django REST API for managing customer loan applications with automated credit scoring.

## Tech Stack

- Django + DRF
- PostgreSQL 
- Redis + Celery
- Docker

## Quick Start

**Using Docker (recommended):**
```bash
docker compose up --build
```

**Local setup:**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file with database credentials
python manage.py migrate
python manage.py ingest_data

# Start services
celery -A core worker --loglevel=info  # Terminal 1
python manage.py runserver              # Terminal 2
```

API will be available at `http://localhost:8000`

## API Endpoints

**POST /register** - Register new customer
```json
{"first_name": "John", "last_name": "Doe", "age": 30, "monthly_income": 50000, "phone_number": 9876543210}
```

**POST /check-eligibility** - Check loan eligibility
```json
{"customer_id": 1, "loan_amount": 200000, "interest_rate": 10, "tenure": 12}
```

**POST /create-loan** - Create new loan
```json
{"customer_id": 1, "loan_amount": 200000, "interest_rate": 10, "tenure": 12}
```

**GET /view-loan/{loan_id}** - Get loan details

**GET /view-loans/{customer_id}** - Get all customer loans

## How It Works

**Credit Limit:** 36x monthly income (rounded to nearest lakh)

**Credit Score (0-100):**
- 40% - past payment history
- 20% - number of loans (penalty)
- 15% - current year activity
- 15% - loan volume ratio

**Approval Logic:**
- Score > 50: any rate
- Score 31-50: min 12%
- Score 11-30: min 16%  
- Score ≤ 10: rejected
- Plus EMI sum can't exceed 50% of salary

**EMI Formula:** `P × r × (1+r)^n / ((1+r)^n - 1)`

## Testing

```bash
./final_test_endpoints.sh  # Test all endpoints
python verify_system.py     # Verify system integrity
```
