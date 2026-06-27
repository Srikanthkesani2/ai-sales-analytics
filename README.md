# Sales Analytics Dashboard

Enterprise-grade AI-powered sales analytics platform built with Python, Streamlit, PostgreSQL, and Plotly.

## Phase 1 Features

- **Modern SaaS UI** — Professional layout, dark/light mode, rounded KPI cards
- **Upload Dataset** — CSV & Excel support, drag-and-drop, validation, preview, health scoring
- **Data Cleaning** — Auto-detection of quality issues, manual controls, before/after comparison
- **PostgreSQL Integration** — Automatic table creation, dataset persistence, reusable queries
- **Settings** — Database configuration, connection testing, saved dataset management

## Phase 2 Features

- **Executive Dashboard** — 10 KPI cards, monthly trends, regional breakdown, top products/customers
- **Analytics Suite** — 15+ interactive Plotly charts with hover, zoom, and cross-filtering
- **Smart Column Mapping** — Automatically maps your dataset columns to analytics fields
- **Advanced Filters** — Date, year, month, quarter, region, state, city, customer, category, product, and more
- **Performance** — Cached aggregations and reusable chart components

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Database | PostgreSQL, SQLAlchemy |
| File Parsing | Openpyxl |

## Project Structure

```
├── app.py                  # Application entry point
├── pages/                  # Page modules
│   ├── dashboard.py
│   ├── upload.py
│   ├── data_cleaning.py
│   ├── settings.py
│   └── placeholders.py
├── components/             # Reusable UI components
│   ├── sidebar.py
│   ├── theme.py
│   ├── kpi_card.py
│   ├── notifications.py
│   └── loading.py
├── database/               # PostgreSQL layer
│   ├── connection.py
│   ├── models.py
│   ├── init_db.py
│   └── queries.py
├── utils/                  # Business logic
│   ├── config.py
│   ├── validators.py
│   ├── data_loader.py
│   ├── data_profiler.py
│   ├── data_cleaner.py
│   └── session_state.py
├── assets/                 # Static assets
├── prompts/                # AI prompt templates (Phase 3)
├── data/                   # Sample data & uploads
├── requirements.txt
└── .env.example
```

## Quick Start

### 1. Prerequisites

- Python 3.10+
- PostgreSQL 14+ (optional — app works in memory-only mode without DB)

### 2. Setup

```bash
# Clone and enter project
cd "data anl"

# Create virtual environment
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 3. Database Setup (Optional)

```sql
CREATE DATABASE sales_analytics;
```

The app auto-creates tables on first launch when PostgreSQL is reachable.

### 4. Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### 5. Test with Sample Data

Upload `data/sample_sales_full.csv` for the full analytics experience, or `data/sample_sales.csv` for a quick test.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | localhost | PostgreSQL host |
| `DB_PORT` | 5432 | PostgreSQL port |
| `DB_NAME` | sales_analytics | Database name |
| `DB_USER` | postgres | Database user |
| `DB_PASSWORD` | — | Database password |
| `MAX_UPLOAD_SIZE_MB` | 50 | Max upload file size |
| `APP_TITLE` | Sales Analytics Dashboard | Application title |

## Roadmap

| Phase | Features |
|-------|----------|
| **Phase 1** ✅ | Upload, Data Cleaning, PostgreSQL, Settings |
| **Phase 2** ✅ | Dashboard KPIs, Analytics, Interactive Charts, Filters |
| Phase 3 | AI Assistant, Forecasting, Reports |

## License

MIT
