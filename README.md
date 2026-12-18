<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F766E,100:14B8A6&height=220&section=header&text=SupplyChain%20Intelligence&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=36&desc=AI-powered%20analytics%20%7C%20forecasting%20%7C%20decision%20intelligence&descSize=17&descAlignY=58" alt="SupplyChain Intelligence banner" />

<p>
  <img src="https://img.shields.io/badge/Status-Active%20Development-orange?style=for-the-badge" alt="Status" />
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Frontend-React%20%2B%20TS-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" />
  <img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" />
  <img src="https://img.shields.io/badge/Tailwind-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" />
  <img src="https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" />
</p>

### 🚚 Turning supply chain data into operational intelligence

*Supplier insights · demand forecasts · inventory recommendations · dispatch-risk predictions · prioritized decisions*

</div>

---

> [!NOTE]
> 🚧 **Project status: actively under development.** Core backend capabilities and the Supplier Intelligence directory are implemented. Historical supplier KPI persistence, selected integrations, and dashboard refinements are still in progress.

## 📌 Table of Contents

| | | |
|---|---|---|
| [🌐 Overview](#-overview) | [🤖 ML & Analytics](#-machine-learning--analytics) | [🔌 API Overview](#-api-overview) |
| [🎯 Vision](#-vision--objectives) | [📊 Data](#-data) | [🧪 Testing](#-testing--quality-checks) |
| [🧩 Modules](#-platform-modules) | [📁 Structure](#-project-structure) | [🗺️ Roadmap](#️-development-roadmap) |
| [⚙️ Progress](#️-current-development-progress) | [🚀 Run Locally](#-running-the-project-locally) | [📐 Metric Definitions](#-metric-definitions--limitations) |
| [🛠️ Tech Stack](#️-technology-stack) | [🏗️ Architecture](#️-architecture) | [🔐 Security](#-security) |

---

## 🌐 Overview

**SupplyChain Intelligence** is a data-driven analytics and decision-support application for supplier operations, demand forecasting, inventory optimization, and supply chain risk.

It uses the Brazilian **Olist e-commerce dataset** to develop and evaluate analytical workflows:

- ⚡ A **FastAPI** backend exposes business and machine-learning capabilities through REST endpoints
- 🐘 **PostgreSQL** stores application data
- ⚛️ A **React + TypeScript** frontend presents results in an operational dashboard

The project is built **backend-first and modular**: data access, business logic, validation schemas, API endpoints, and frontend services live in separate layers so each capability can be tested and extended independently.

The goal is to go **beyond descriptive dashboards** by combining historical analysis, machine learning, operational rules, and decision recommendations.

---

## 🎯 Vision & Objectives

| | Objective |
|---|---|
| 🏭 | Monitor supplier information and delivery performance |
| ⚠️ | Identify suppliers with elevated dispatch or fulfilment risk |
| 📈 | Forecast future product demand |
| 📦 | Recommend inventory replenishment actions |
| 🧮 | Analyze stockout exposure and service-level trade-offs |
| ✅ | Generate prioritized operational recommendations |
| 🔑 | Expose analytical capabilities through authenticated APIs |
| 🖥️ | Present operational information in a unified web dashboard |
| 🧱 | Build a maintainable foundation for future decision automation |

---

## 🧩 Platform Modules

| Module | Purpose | Status |
|---|---|---|
| 📊 **Executive Overview** | High-level KPIs and operational summary | 🟡 Dashboard present; validating live metric integrations |
| 🏭 **Supplier Intelligence** | Directory, search, status, performance, risk | 🟢 Directory, search/filter, pagination, count KPIs · 🟡 historical KPI persistence in progress |
| 📈 **Demand Forecasting** | Forecast demand for a selected horizon | 🟢 Model and API implemented |
| 📦 **Inventory Optimization** | Replenishment, stockouts, sensitivity analysis | 🟢 Core service and API implemented |
| 🧠 **Decision Intelligence** | Combine signals into prioritized recommendations | 🟡 Service and tests done; verify route and frontend integration |
| 👤 **User Management** | Authentication and role-based access | 🟢 Auth foundation and RBAC implemented |

<details>
<summary><b>🏭 1. Supplier Intelligence — details</b></summary>

<br>

- Supplier master records imported from Olist
- Database-wide total and active supplier counts
- Read-only directory with **50 suppliers per page** and Previous/Next pagination
- Server-side search across supplier name, code, and country
- Server-side active/inactive status filtering
- Filter-aware result counts and pagination
- Supplier-level delivery performance and risk detail requests

The directory contains **3,095** supplier records, and the active supplier count endpoint was verified to return **3,095** in the development database.

> The supplier-delivery table was empty during development, so individual delivery and risk details can report *insufficient data* until delivery records are imported.

</details>

<details>
<summary><b>📈 2. Demand Forecasting — details</b></summary>

<br>

A **Linear Regression** pipeline with calendar, lag, and rolling-statistic features. The API supports horizons from **1 to 30 days**. See [ML & Analytics](#-machine-learning--analytics) for recorded evaluation results.

</details>

<details>
<summary><b>📦 3. Inventory Optimization — details</b></summary>

<br>

Analyzes historical demand and inventory behavior to produce replenishment recommendations, including ABC classification, simulated stockout analysis, service-level calculations, and sensitivity analysis.

> Simulation outputs reflect the assumptions of the simulation, not live warehouse measurements.

</details>

<details>
<summary><b>🚨 4. Dispatch-Delay Prediction — details</b></summary>

<br>

A **Random Forest** classifier estimates the risk of a late supplier dispatch using historical seller, order, purchase-time, and deadline-related features.

</details>

<details>
<summary><b>🧠 5. Decision Intelligence — details</b></summary>

<br>

The decision-engine service combines demand, inventory, supplier-risk, and replenishment signals into prioritized recommendations. Service-level tests cover demand recommendation behavior, empty/zero-demand cases, historical replenishment handling, and recommendation ordering.

> Check the full HTTP endpoint and frontend workflow against the current branch before treating this module as fully integrated end to end.

</details>

<details>
<summary><b>🔐 6. User Management & API Security — details</b></summary>

<br>

User registration and login, signed access tokens, password hashing, and role-based access for **administrator** and **analyst** users. Sensitive write operations are restricted to administrators where configured.

</details>

---

## ⚙️ Current Development Progress

### 🧱 Backend foundation

- ✅ FastAPI application with versioned API structure
- ✅ PostgreSQL integration through SQLAlchemy
- ✅ Repository, service, schema, and endpoint layers
- ✅ Pydantic request/response validation
- ✅ Alembic database migrations
- ✅ Authentication and role-based authorization
- ✅ Rate limiting on authentication routes
- ✅ Health and monitoring endpoints
- ✅ Supplier, inventory, warehouse, and delivery-related API modules

### 🔎 Supplier directory (verified against the development database)

| Check | Result |
|---|---|
| Supplier total-count endpoint | **3,095** |
| Active-supplier count endpoint | **3,095** |
| Directory pagination | **50** records per request |
| Previous/Next navigation | Changes displayed records ✅ |
| Search for "Rio De Janeiro" | **99** matching suppliers |
| Active / inactive filter | **3,095** active · **0** inactive |
| Filtered-count endpoint | Returns total matches independent of page size ✅ |

### 🖥️ Frontend foundation

React + TypeScript workspace navigation with sections for executive overview, supplier intelligence, demand forecasting, inventory optimization, decision intelligence, and user management. The Supplier Intelligence component includes KPIs, a searchable/filterable directory, pagination, and supplier detail panels for risk and delivery performance.

### 🕰️ Historical supplier metrics — analysis complete, database import pending

A read-only analysis of the Olist source files matched historical seller information to the supplier master records.

| Measure | Result |
|---|---:|
| Unique Olist sellers | **3,095** |
| Unique seller-order combinations | **100,010** |
| Valid completed seller-order dispatch records | **96,414** |
| Suppliers with eligible dispatch history | **2,961** |
| Suppliers without eligible dispatch history | **134** |
| Mean supplier-level dispatch reliability | **88.01%** |
| Mean supplier-level dispatch lead time | **3.28 days** |

> [!IMPORTANT]
> These figures were calculated from the Olist CSV files. They have **not yet been imported** into the supplier table or connected to the two dashboard KPI cards. The supplier reliability and lead-time fields were verified to be empty at the time of analysis. A model/schema change for decimal lead-time values exists in the working tree, but its Alembic migration has not yet been generated or applied.

---

## 🛠️ Technology Stack

<div align="center">

<img src="https://skillicons.dev/icons?i=python,fastapi,postgres,react,ts,vite,tailwind,github,githubactions&perline=9" alt="Tech stack icons" />

</div>

<br>

| Layer | Technology | Purpose |
|---|---|---|
| 🐍 Backend | **Python 3.14** · **FastAPI** | Backend and REST API |
| 🗄️ Data | **SQLAlchemy** · **PostgreSQL** · **Alembic** | ORM, storage, migrations |
| ✔️ Validation | **Pydantic** | Request/response validation |
| 🔐 Security | **PyJWT** · **pwdlib / Argon2** · **SlowAPI** | Tokens, password hashing, rate limiting |
| 🤖 ML | **Pandas** · **NumPy** · **Scikit-learn** · **joblib** | Features, pipelines, persisted models |
| ⚛️ Frontend | **React** · **TypeScript** · **Vite** · **Tailwind CSS** | UI and build tooling |
| 🔗 Client | **Axios** · **Lucide React** | API requests and icons |
| 🧪 Quality | **Pytest** · **Ruff** · **GitHub Actions** | Tests, linting, CI quality gate |

---

## 🏗️ Architecture

A layered backend with a service-based frontend. API handlers handle HTTP, services hold business logic, and repositories handle database operations.

### Request flow

```mermaid
flowchart TD
    A["⚛️ React + TypeScript"] --> B["🔗 Axios API Client"]
    B --> C["⚡ FastAPI Endpoints"]
    C --> D["🧠 Service Layer<br/>business rules · validation"]
    D --> E["📚 Repository Layer<br/>SQLAlchemy queries"]
    E --> F[("🐘 PostgreSQL")]
```

### Machine-learning flow

```mermaid
flowchart LR
    A["📥 Raw Olist data"] --> B["🧹 Preparation / EDA"]
    B --> C["🧬 Feature engineering"]
    C --> D["🎓 Training & evaluation"]
    D --> E["💾 Persisted artifacts"]
    E --> F["⚙️ Prediction services"]
    F --> G["🔌 REST API / Dashboard"]
```

---

## 🤖 Machine Learning & Analytics

> Reported values are recorded development/evaluation results, not guarantees of future or live operational performance.

### 📈 1. Demand Forecasting

**Algorithm:** Linear Regression · **API:** `POST /api/v1/forecasts/demand` (horizon 1–30 days)

**Features:** day of week / month / day of year, weekend flag, demand lags (1, 7, 14, 28 days), rolling means (7, 14, 28 days).

| Split | MAE | RMSE | R² |
|---|---:|---:|---:|
| Validation | 32.46 | 41.22 | 0.4108 |
| Test | 38.87 | 48.16 | 0.6079 |

### 🚨 2. Supplier Dispatch-Delay Prediction

**Algorithm:** Random Forest Classifier · **API:** `POST /api/v1/predictions/dispatch-delay`

Uses order totals, freight and item values, seller location, purchase-time features, deadline gap, and historical seller statistics.

| Metric | Result |
|---|---:|
| Accuracy | 0.8173 |
| Balanced accuracy | 0.6071 |
| Precision | 0.1873 |
| Recall | 0.3547 |
| F1-score | 0.2451 |
| ROC-AUC | 0.6548 |
| PR-AUC | 0.1608 |

> [!WARNING]
> Results indicate class imbalance and limited precision. Treat predictions as **risk signals for review**, not standalone decisions.

### ⚖️ 3. Supplier Risk Assessment

A weighted, rule-based score:

| Risk factor | Weight | |
|---|---:|---|
| Late delivery | **0.40** | `████████░░` |
| Fulfilment shortfall | **0.30** | `██████░░░░` |
| Delay severity | **0.20** | `████░░░░░░` |
| Outstanding orders | **0.10** | `██░░░░░░░░` |

Suppliers without sufficient completed delivery history are reported as **insufficient data** rather than receiving an unsupported score.

### 📦 4. Inventory Optimization

Includes ABC classification, demand simulation, replenishment logic, stockout analysis, and recommendation endpoints.

<details>
<summary><b>One recorded simulation (500 products)</b></summary>

<br>

| Measure | Recorded result |
|---|---:|
| Products simulated | 500 |
| Demand quantity | 22,020 |
| Fulfilled quantity | 16,244 |
| Lost demand | 5,776 |
| Service / fulfilment result | **73.77%** |
| Products with stockouts | 446 |
| Stockout days | 3,448 |
| Replenishment orders | 10,058 |

These are simulation outputs under the notebook's assumptions, **not live inventory KPIs**.

</details>

**API examples**

```http
GET /api/v1/optimization/inventory/summary
GET /api/v1/optimization/inventory/recommendations
GET /api/v1/optimization/inventory/sensitivity
```

### 🧠 5. Decision Intelligence

Combines forecasts, inventory conditions, supplier-risk information, and historical replenishment signals into categorized recommendations with priority levels. Historical replenishment records are not fully linked to internal PostgreSQL product IDs, which limits some recommendation coverage.

---

## 📊 Data

The project uses the Brazilian **Olist e-commerce dataset**. Raw files live under `data/raw/olist/`; processed datasets and model inputs under `data/processed/`.

| Dataset | Purpose |
|---|---|
| `olist_orders_dataset.csv` | Order status, approval, carrier handoff, delivery, and estimated delivery timestamps |
| `olist_order_items_dataset.csv` | Order items, seller IDs, shipping deadlines, prices, freight |
| `olist_sellers_dataset.csv` | Seller identifiers, postal-code prefixes, cities, states |
| `olist_products_dataset.csv` | Product attributes |
| `olist_customers_dataset.csv` | Customer and location-related analysis |
| `olist_order_payments_dataset.csv` | Payment-related analysis |
| `olist_order_reviews_dataset.csv` | Review-related analysis |
| `olist_geolocation_dataset.csv` | Geolocation reference data |

### 🔬 Historical dispatch analysis method

Order items were grouped by seller and order, then joined to order timestamps. Only **delivered** orders with valid approval, carrier handoff, and shipping-deadline timestamps and a non-negative approval-to-handoff duration were evaluated.

- **Dispatch reliability** — share of eligible seller-order dispatches handed to the carrier on or before the seller's shipping deadline
- **Dispatch lead time** — elapsed time from order approval to carrier handoff
- **Aggregation** — metrics per supplier, then averaged across suppliers with eligible history

---

## 📁 Project Structure

```text
SupplyChain-Intelligence/
├── 🐍 backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # HTTP layer
│   │   ├── core/               # config, security
│   │   ├── models/             # SQLAlchemy models
│   │   ├── repositories/       # DB access
│   │   ├── schemas/            # Pydantic schemas
│   │   └── services/           # business logic
│   ├── migrations/versions/    # Alembic
│   ├── scripts/
│   └── tests/
├── 📊 data/
│   ├── raw/olist/
│   └── processed/
├── ⚛️ frontend/src/
│   ├── components/
│   └── services/
├── 📓 notebooks/
│   └── supplier_risk/ ...
├── ⚙️ .github/workflows/
├── .env.example
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```

*High-level view; additional files and subdirectories omitted for readability.*

---

## 🚀 Running the Project Locally

**Prerequisites:** Windows 10/11 (or another supported environment) · Python 3.14.x · Node.js + npm · PostgreSQL · Git

<details open>
<summary><b>1️⃣ Clone and set up Python</b></summary>

```powershell
git clone https://github.com/sakshiii132/SupplyChain-Intelligence.git
cd SupplyChain-Intelligence

py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version        # should report 3.14.x

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

</details>

<details>
<summary><b>2️⃣ Configure environment and database</b></summary>

```powershell
Copy-Item .env.example .env
```

Update `.env` with your local PostgreSQL connection string (`DATABASE_URL`) and other settings. Use `.env.example` as the source of truth for variable names and formats.

> [!CAUTION]
> Never commit `.env`, database passwords, signing secrets, or access tokens.

Create a PostgreSQL database and user, then point `DATABASE_URL` at it.

</details>

<details>
<summary><b>3️⃣ Apply migrations</b></summary>

The Alembic config is in the repository root, and the migration environment imports the app package from `backend`, so set `PYTHONPATH` first:

```powershell
$env:PYTHONPATH = "$PWD\backend"
python -m alembic -c alembic.ini heads
python -m alembic -c alembic.ini current
```

After reviewing migration files and confirming the target database:

```powershell
python -m alembic -c alembic.ini upgrade head
```

> [!WARNING]
> Review migrations and take a backup before applying them to a database with important data.

</details>

<details>
<summary><b>4️⃣ Start the backend</b></summary>

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

| | URL |
|---|---|
| Backend base | http://127.0.0.1:8000 |
| Interactive API docs | http://127.0.0.1:8000/docs |

</details>

<details>
<summary><b>5️⃣ Start the frontend</b></summary>

In a second PowerShell window:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (commonly http://localhost:5173/). If the port is occupied, Vite picks another one.

</details>

---

## 🔌 API Overview

Versioned under `/api/v1`. The live OpenAPI docs at `/docs` are the authoritative source for the current branch.

| Area | Method | Endpoint | Purpose |
|---|:---:|---|---|
| 🔐 Auth | `POST` | `/api/v1/auth/register` | Register a user |
| 🔐 Auth | `POST` | `/api/v1/auth/login` | Obtain an access token |
| 🔐 Auth | `GET` | `/api/v1/auth/me` | Retrieve the authenticated user |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/` | List with pagination, search, status filters |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/count` | Total supplier count |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/active-count` | Active supplier count |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/filtered-count` | Count matching search/status filters |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/{supplier_id}/performance` | Delivery performance |
| 🏭 Suppliers | `GET` | `/api/v1/suppliers/{supplier_id}/risk` | Risk assessment |
| 📈 Forecasting | `POST` | `/api/v1/forecasts/demand` | Generate a demand forecast |
| 🚨 Prediction | `POST` | `/api/v1/predictions/dispatch-delay` | Predict dispatch-delay risk |
| 📦 Inventory | `GET` | `/api/v1/optimization/inventory/summary` | Optimization summary |
| 📦 Inventory | `GET` | `/api/v1/optimization/inventory/recommendations` | Replenishment recommendations |
| 📦 Inventory | `GET` | `/api/v1/optimization/inventory/sensitivity` | Sensitivity analysis |

<details>
<summary><b>🔍 Supplier search & pagination examples</b></summary>

<br>

Filters are applied in the database **before** offset/limit pagination.

```http
GET /api/v1/suppliers/?skip=0&limit=50
GET /api/v1/suppliers/?skip=0&limit=50&search=Rio%20De%20Janeiro
GET /api/v1/suppliers/?skip=0&limit=50&is_active=true
GET /api/v1/suppliers/?skip=0&limit=50&search=campinas&is_active=true
GET /api/v1/suppliers/filtered-count?search=Rio%20De%20Janeiro
```

- `skip` — matching records to omit before returning a page
- `limit` — max records to return (up to 100)
- `search` — matches supplier name, code, or country
- `is_active` — `true` or `false`
- `/filtered-count` — number of matches independent of page size

Most supplier routes require an authenticated administrator or analyst token. Check `/docs` for each operation's security requirements.

</details>

---

## 🧪 Testing & Quality Checks

```powershell
# Backend tests
python -m pytest backend/tests -q

# Compile backend modules
python -m compileall -q backend\app

# Lint (when Ruff is installed)
python -m ruff check backend

# Frontend type-check and production build
cd frontend
npx tsc -b
npm run build
```

> [!TIP]
> A successful `npx tsc -b` confirms TypeScript compilation only, not that the Vite/Rollup production bundle completed. On locked-down Windows devices, an Application Control policy may block Rollup's native `.node` module. Use an approved build environment or ask the device administrator to review the policy rather than bypassing it.

---

## 🗺️ Development Roadmap

<details open>
<summary><b>✅ Implemented foundations</b></summary>

- [x] FastAPI backend structure and versioned API
- [x] PostgreSQL integration with SQLAlchemy
- [x] Alembic migration framework
- [x] Authentication, password hashing, and role-based authorization
- [x] Supplier master-data import (3,095 records)
- [x] Supplier total and active count endpoints
- [x] Supplier directory pagination
- [x] Database-side supplier search and status filtering
- [x] Filtered result counts
- [x] Demand forecasting model and API
- [x] Dispatch-delay prediction model and API
- [x] Inventory optimization service and API
- [x] Decision-engine service and service-level tests
- [x] Frontend Supplier Intelligence directory and total/active KPI integration

</details>

<details open>
<summary><b>🚧 In progress</b></summary>

- [ ] Generate, inspect, and apply the decimal lead-time Alembic migration
- [ ] Persist Olist-derived supplier dispatch metrics to PostgreSQL
- [ ] Add global supplier reliability and lead-time analytics endpoints
- [ ] Connect historical reliability and lead-time metrics to the dashboard KPI cards
- [ ] Add or import supplier delivery history where the source data supports it
- [ ] Confirm end-to-end Decision Intelligence API and dashboard integration
- [ ] Expand integration and regression test coverage

</details>

<details>
<summary><b>🔭 Planned enhancements</b></summary>

- [ ] Server-side search refinements and additional supplier filters
- [ ] Supplier performance trends and historical comparisons
- [ ] More robust replenishment evaluation and backtesting
- [ ] Explainability and confidence information for predictive outputs
- [ ] Expanded executive-level operational analytics
- [ ] Deployment automation and production observability

</details>

---

## 📐 Metric Definitions & Limitations

Similarly named supply-chain measurements can represent different stages of the process, so definitions matter.

| Metric | Definition | Not the same as |
|---|---|---|
| **Dispatch reliability** | % of eligible seller-order dispatches where carrier handoff is on or before the seller's shipping deadline | Customer end-to-end on-time delivery rate |
| **Dispatch lead time** | Elapsed time from order approval to carrier handoff | Transit time from carrier pickup to customer receipt |
| **Aggregation** | Arithmetic mean of supplier-level metrics; each eligible supplier counts equally | Pooled, order-weighted metrics |

**Grouping rule:** multiple items from the same seller in the same order were grouped into one seller-order observation, using the earliest shipping deadline in the group for the on-time comparison.

**Missing history:** the 134 suppliers without eligible completed dispatch history should keep `NULL` / `N/A` metrics until suitable evidence exists. No fabricated scores or imputed history.

**Current database limitation:** the supplier-delivery table had zero rows in development, and the dispatch analysis was computed directly from the source CSVs. The dashboard's *Average Reliability* and *Average Lead Time* cards may show `N/A` until persistence, global aggregation, and frontend integration are complete.

**Model limitations**

- The dispatch-delay classifier has low precision and should be treated as a review signal
- Inventory fulfilment figures are simulation results under stated assumptions
- Forecast quality depends on historical coverage, feature construction, and evaluation period
- Decision recommendations depend on the completeness and linkage of operational data

---

## 🔐 Security

| Foundation | Detail |
|---|---|
| 🔑 Passwords | Hashed with **Argon2** |
| 🎫 Auth | Signed **JWT** access tokens |
| 👥 Authorization | Role-based access for administrator and analyst roles |
| ✍️ Write operations | Restricted to administrators where configured |
| 🚦 Rate limiting | Applied to authentication endpoints |
| 🌍 CORS | Configurable through environment settings |

**For local and deployed environments:**

- Keep `.env` out of version control
- Never share passwords, JWTs, database credentials, or signing secrets
- Use strong production secrets and restrictive CORS configuration
- Use HTTPS and a managed secret store when deployed
- Review authorization rules before exposing write endpoints publicly

---

## 💡 Project Philosophy

<table>
<tr>
<td width="33%" valign="top">

### 🔍 Evidence-based metrics
Operational metrics should trace back to source records and clear definitions. Missing data stays visible instead of being hidden behind invented values.

</td>
<td width="33%" valign="top">

### 🔮 Predictive, not just descriptive
A useful platform helps users anticipate demand, dispatch delays, and inventory shortages, not only report what already happened.

</td>
<td width="33%" valign="top">

### 🧭 Decisions with context
Recommendations combine operational signals, communicate their limits, and support human review rather than presenting model output as unquestionable.

</td>
</tr>
</table>

---

## 👩‍💻 Author

**Sakshi Parab**

[![GitHub](https://img.shields.io/badge/GitHub-sakshiii132-181717?style=for-the-badge&logo=github)](https://github.com/sakshiii132)
[![Repository](https://img.shields.io/badge/Repo-SupplyChain--Intelligence-0F766E?style=for-the-badge&logo=github)](https://github.com/sakshiii132/SupplyChain-Intelligence)

<div align="center">

<br>

**SupplyChain Intelligence** — *turning supply chain data into operational intelligence.*

⭐ If you find this project interesting, consider giving the repository a star!

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:14B8A6,100:0F766E&height=100&section=footer" alt="footer" />

</div>
