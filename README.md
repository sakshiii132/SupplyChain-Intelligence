# SupplyChain Intelligence

**An AI-powered supply chain intelligence platform for supplier risk analysis, demand forecasting, inventory optimization, and operational decision support.**

<p align="center">
  <img src="docs/screenshots/dashboard.png" alt="SupplyChain Intelligence dashboard" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14+-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Tests-204%20passed-brightgreen" alt="Backend tests" />
</p>

---

## Overview

SupplyChain Intelligence brings supply chain data and analytical capabilities into a unified operational dashboard.

The platform combines historical data analysis, machine learning predictions, inventory simulations, supplier performance indicators, and rule-based recommendations to help users understand operational risks and evaluate possible decisions.

It is designed around a practical question:

**How can historical supply chain data be transformed into useful operational decisions?**

## Key capabilities

| Module | What it does |
|---|---|
| Executive Overview | Presents high-level supply chain indicators and operational summaries. |
| Supplier Intelligence | Provides supplier records, search, filtering, delivery metrics, and risk insights. |
| Demand Forecasting | Generates product-demand forecasts using a trained regression model. |
| Inventory Optimization | Evaluates inventory policies, replenishment needs, and stockout exposure. |
| Decision Intelligence | Combines operational signals into prioritized recommendations and scenario comparisons. |
| Dispatch Risk | Predicts dispatch delays and supports model explainability and performance monitoring. |
| User Management | Provides authentication, role-based access, and account approval workflows. |

## Architecture

The application follows a modular full-stack architecture.

```mermaid
flowchart TD
    U[User] --> FE[React and TypeScript Dashboard]
    FE --> API[FastAPI REST API]
    API --> AUTH[Authentication and RBAC]
    API --> SERVICES[Application Services]
    SERVICES --> DB[(PostgreSQL)]
    SERVICES --> ML[Machine Learning Predictors]
    SERVICES --> DI[Decision Intelligence Engine]
    ML --> ART[Model and Data Artifacts]
    DI --> REC[Prioritized Recommendations]
    REC --> API
    API --> FE
```

### Technology stack

**Backend**
- Python 3.14+
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Pydantic and Pydantic Settings
- PyJWT and Argon2 password hashing

**Machine learning and analytics**
- Pandas and NumPy
- Scikit-learn
- Joblib
- Matplotlib and Seaborn
- Jupyter Notebook

**Frontend**
- React 19
- TypeScript
- Vite
- Tailwind CSS 4
- TanStack Query
- Axios
- Recharts
- Lucide React

**Quality and testing**
- Pytest
- Ruff
- ESLint
- GitHub Actions

## Machine learning and analytical results

The project includes separate analytical workflows for demand forecasting, supplier risk, dispatch-delay prediction, and inventory optimization.

### Demand forecasting

A Linear Regression model was selected after comparing multiple candidate models.

| Metric | Validation | Test |
|---|---:|---:|
| MAE | 32.46 | 38.87 |
| RMSE | 41.22 | 48.16 |
| R² | 0.4108 | 0.6079 |

The forecasting workflow uses calendar features, lagged demand, and rolling statistics.

The backend predictor supports configurable forecast horizons from 1 to 30 days.

### Dispatch-delay prediction

A Random Forest Classifier was evaluated for dispatch-delay prediction.

| Metric | Result |
|---|---:|
| Accuracy | 0.8173 |
| Balanced accuracy | 0.6071 |
| F1 score | 0.2451 |
| ROC-AUC | 0.6548 |
| PR-AUC | 0.1608 |

The results indicate that class imbalance and limited positive-class predictive performance remain important challenges. Accuracy alone should not be treated as evidence of a strong delay classifier.

### Supplier intelligence

Supplier analysis includes delivery reliability, lead-time indicators, and risk scoring.

The current imported supplier dataset contains 3,095 supplier records. Calculated supplier metrics cover 2,961 records, with an average reliability of approximately 88.01% and average lead time of 3.28 days.

### Inventory and decision simulations

The analytical notebooks evaluate replenishment strategies, inventory shortages, demand surges, and combined disruption scenarios.

One documented 500-product simulation produced:
- Baseline demand: 22,020 units
- Fulfilled demand: 16,244 units
- Lost sales: 5,776 units
- Service level: 73.77%
- Products experiencing stockouts: 446

These are historical simulation results, not live operational measurements.

## Data

The analytical workflows use the Olist Brazilian e-commerce dataset.

The source data includes orders, order items, sellers, and products. Raw datasets are not included in this repository.

Processed outputs and selected model artifacts are included where useful for reproducibility and application functionality.

**Important:** Historical dataset dates and model results should not be interpreted as real-time market forecasts.

## Repository structure

```text
SupplyChain-Intelligence/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- ml/
|   |   |-- models/
|   |   |-- repositories/
|   |   |-- schemas/
|   |   `-- services/
|   |-- migrations/
|   |-- scripts/
|   `-- tests/
|
|-- frontend/
|   |-- public/
|   `-- src/
|       |-- components/
|       `-- services/
|
|-- notebooks/
|   `-- supplier_risk/
|
|-- data/
|   `-- processed/
|
|-- docs/
|   `-- screenshots/
|
|-- scripts/
|-- .github/
|   `-- workflows/
|-- .env.example
|-- alembic.ini
|-- pyproject.toml
|-- requirements.txt
`-- README.md
```

## Run locally

### Prerequisites

- Python 3.14 or newer
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/sakshiii132/SupplyChain-Intelligence.git
cd SupplyChain-Intelligence
```

### 2. Create and activate the Python environment

```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure your PostgreSQL connection and a secure application secret.

Example:

```env
APP_NAME=SupplyChain Intelligence
APP_ENV=development
DEBUG=true
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/supplychain_db
SECRET_KEY=YOUR_SECURE_RANDOM_SECRET
LOCAL_LLM_ENABLED=false
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=
CORS_ORIGINS=["http://localhost:5173"]
```

Create the PostgreSQL database if it does not already exist:

```sql
CREATE DATABASE supplychain_db;
```

Do not commit your actual `.env` file or production credentials.

### 4. Apply database migrations

From the repository root:

```powershell
python -m alembic upgrade head
```

### 5. Start the backend

From the repository root:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend --env-file .env
```

The backend API is available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### 6. Configure and start the frontend

Open a second terminal:

```powershell
cd frontend
npm ci
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Start the development server:

```powershell
npm run dev
```

Open the local URL printed by Vite.

The backend must be running and its CORS configuration must allow the frontend origin.

## Testing and code quality

Run backend tests from the repository root:

```powershell
python -m pytest backend/tests -q
```

Run Ruff:

```powershell
python -m ruff check backend
```

Run frontend linting:

```powershell
npm run lint --prefix frontend
```

Build the frontend:

```powershell
npm run build --prefix frontend
```

The backend test suite has previously completed with **204 passing tests**. Re-run the commands above against the current checkout to verify the latest changes.

## Security

The application includes:
- JWT-based authentication.
- Argon2 password hashing.
- Role-based authorization for protected operations.
- Pending account approval workflows.
- Administrative account-management controls.
- Authentication endpoint rate limiting.
- Configurable CORS.
- Security response headers.

New registrations require approval before login. Super-admin privileges are restricted to authorized accounts.

For any deployment, use strong secrets, HTTPS, restrictive CORS settings, and managed environment-variable storage. Never expose credentials in source control.

## Known limitations

- The analytical dataset is historical and does not represent a live external supply chain feed.
- Forecast quality depends on historical data and feature availability.
- Dispatch-delay classification has class-imbalance and positive-class performance limitations.
- Inventory and disruption simulations depend on their configured assumptions.
- Historical Olist records are not automatically equivalent to the application's internal operational product records.
- A production deployment and live external data integration are not claimed by this repository.

## Future improvements

- Integrate continuously refreshed operational data.
- Improve model performance and monitoring, particularly for minority-class dispatch delays.
- Expand inventory optimization with configurable business constraints.
- Improve scenario evaluation and recommendation explainability.
- Add deployment automation and production observability.

## Author

**Sakshi Parab**

- GitHub: [sakshiii132](https://github.com/sakshiii132)
- Project repository: [SupplyChain-Intelligence](https://github.com/sakshiii132/SupplyChain-Intelligence)

---

*Turning supply chain data into operational intelligence.*
