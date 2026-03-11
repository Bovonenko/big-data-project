# VeloJídlo Data Product — Master Plan & Checklist

## Company Concept (locked)

**VeloJídlo s.r.o.** — food delivery startup, Brno CZ, founded 2021.
Tagline: "Čerstvé jídlo. Rychle. Místně." | Commission model (15–28%) + delivery fee.
Customers: B2C students/office workers, B2B restaurant partners, gig couriers.

**3 KPIs:**
- **OTDR** (On-Time Delivery Rate): baseline 74% → target ≥ 88%
- **AOV** (Average Order Value): baseline 285 CZK → target ≥ 320 CZK
- **CRR-30** (30-Day Retention Rate): baseline 31% → target ≥ 45%

**Data period:** 2021-07-01 to 2022-12-31 (18 months)

---

## Deliverables Checklist

### Phase 1 — Company Context (Section 1 HTML)
- [x] Create `docs/index.html` with full document scaffolding (nav, sections 1–6 placeholders)
- [x] Fill Section 1 with:
  - Company card: name, tagline, founded, HQ, domain, revenue model, customer segments
  - Business questions table (4 questions)
  - KPIs table: definition, formula, unit, baseline, target, frequency (one row per KPI)
  - Stakeholders table: role → KPI owned → decision enabled
  - Assumptions & constraints table
  - Style: clean, minimal CSS; tables for all structured data; no prose paragraphs

### Phase 2 — Real Data Acquisition
- [x] Fetch real Brno weather via Open-Meteo API → save as `data/weather_daily.csv`
  - URL: `https://archive-api.open-meteo.com/v1/archive`
  - Params: lat=49.19, lon=16.61, start=2021-07-01, end=2022-12-31
  - Variables: temperature_2m_max, temperature_2m_min, precipitation_sum, windspeed_10m_max, weathercode

### Phase 3 — Synthetic Data Generation
- [x] Generate `data/customers.csv` (~8 000 rows)
- [x] Generate `data/restaurants.csv` (~120 rows)
- [x] Generate `data/couriers.csv` (~80 rows)
- [x] Generate `data/zones.csv` (~12 rows)
- [x] Generate `data/orders.csv` (~50 000 rows, calibrated against Zomato timing stats)

### Phase 4 — DuckDB Setup
- [x] Create `data/velojidlo.duckdb` with all 6 tables
- [x] Add schema descriptions
- [x] Validate: KPI queries return sensible baselines

### Phase 5 — EDA Notebook
- [x] Create `notebooks/eda.ipynb`

### Phase 6 — Companion HTML Document (Sections 2–6)
- [x] Section 2: Technical architecture + data flow diagrams
- [x] Section 3: Data governance
- [x] Section 4: Dataset overview, synthetic methodology, preprocessing, embedded charts
- [x] Section 5: Findings, limitations, future/AI recommendations
- [x] Section 6: Methodology, tools, AI usage log, references

---

## Key File Paths

| File | Purpose |
|---|---|
| `docs/index.html` | Companion document (all 6 sections) |
| `data/weather_daily.csv` | Real data — Open-Meteo Brno |
| `data/orders.csv` | Synthetic fact table |
| `data/customers.csv` | Synthetic dimension |
| `data/restaurants.csv` | Synthetic dimension |
| `data/couriers.csv` | Synthetic dimension |
| `data/zones.csv` | Synthetic dimension |
| `data/velojidlo.duckdb` | Single DuckDB file |
| `notebooks/eda.ipynb` | KPI-linked EDA |
| `seminarni-prace.md` | Requirements spec |
