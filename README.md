
# Quick Start

## Run Locally
```sh
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Run with Docker
```sh
docker compose build
docker compose up
```

# Credit Approval System Backend

A Django REST API for a Credit Approval System with PostgreSQL, Docker, and Excel data ingestion.

## Features
- Customer registration and management
- Loan creation, eligibility check, and management
- Data import from Excel (customers and loans)
- Dockerized for easy deployment
- Unit tests for all endpoints

## API Endpoints

### 1. Register Customer
- **POST** `/register`
- **Request:**
  - `first_name`, `last_name`, `phone_number`, `age`, `monthly_income`
- **Response:**
  - `customer_id`, `name`, `age`, `monthly_income`, `approved_limit`, `phone_number`

### 2. Check Loan Eligibility
- **POST** `/check-eligibility`
- **Request:**
  - `customer_id`, `loan_amount`, `interest_rate`, `tenure`
- **Response:**
  - `approval` (bool), `monthly_installment`, etc.

### 3. Create Loan
- **POST** `/create-loan`
- **Request:**
  - `customer_id`, `loan_amount`, `interest_rate`, `tenure`
- **Response:**
  - `loan_id`, `customer_id`, `loan_approved`, `message`, `monthly_installment`

### 4. View Loan
- **GET** `/view-loan/<loan_id>`
- **Response:**
  - Loan and customer details

### 5. View Loans by Customer
- **GET** `/view-loans/<customer_id>`
- **Response:**
  - List of loans for the customer

## Data Import
- Use the management command to import Excel data:
  ```
  python manage.py import_data
  ```
  - Place your Excel files in the `data/` directory as `customer_data.xlsx` and `loan_data.xlsx`.

## Running Locally
1. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```
2. **Configure database** in `app/settings.py` (use SQLite for local, PostgreSQL for Docker).
3. **Apply migrations:**
   ```
   python manage.py makemigrations
   python manage.py migrate
   ```
4. **Run server:**
   ```
   python manage.py runserver
   ```

## Running with Docker
1. Build and start services:
   ```
   docker-compose up --build
   ```
2. The API will be available at `http://localhost:8000/`

## Running Tests
```
python manage.py test core.tests
```

## Project Structure
- `app/` - Django project settings and entrypoints
- `core/` - Main app: models, views, serializers, management commands, tests
- `core/tests/` - All unit tests
- `data/` - Place Excel files here for import

## Requirements
- Python 3.11+
- Django 4+
- djangorestframework
- pandas, openpyxl (for Excel import)
- python-dateutil
- psycopg2 (for PostgreSQL)
- Docker, docker-compose (for containerized deployment)

## Notes
- All date fields are stored as `DateField` in the database.
- The system is designed for extensibility and robust data import.
- For any issues, check the logs or run tests for diagnostics.

---

© 2025 Credit Approval System Backend
