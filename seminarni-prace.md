# Seminar Paper Requirements and Structure

## Requirements for Completion

### Context and Project Goals

- You are building a data product for a fictitious (or partially/real) company: clearly describe the problem, users, and expected value.
- Choose 3 measurable KPIs that you will track and interpret throughout the project.
- The goal is to demonstrate the entire mini-lifecycle: from data sources (partly real, partly synthetic) through preparation and EDA to the presentation of insights and recommendations.

### Scope and Form of Deliverables

- **Accompanying document(ation):** a simple HTML page, structure outlined below.
    - Write concisely, factually, ideally using bullet points, tables, charts, and images.
- **Jupyter notebook:** EDA linked to KPIs.
- **Raw data:** source files.
- **DuckDB database:** a single `.duckdb` file with prepared tables, schema descriptions in the document.

### Presentation (Last Two Lab Sessions)

- According to group order
- \+ short demo
- Submitted on Moodle

---

## Structure of the Accompanying Document

### 1) Company Introduction and Goals (KPIs)

- **Context:** company name, domain, customers/users.
- **Business questions:** 3–5 key questions that the data should answer.
- **KPIs:** 3 measurable indicators – definition, formula, unit, baseline, target value, evaluation frequency.
- **Stakeholders and decisions:** who acts based on the outputs; what decisions the KPIs enable.
- **Assumptions and constraints:** data availability, granularity, latency, seasonality, quality.

### 2) Technical Solution (Data Platform Model/Architecture)

- **Source data:** where and how it is generated.
- **Integration:** batch/stream, frequency, protocols (API, files), basic transformations.
- **Storage:** local/cloud, tools and software solutions used.
- **Processing:** tools and pipeline steps (e.g., cleaning → enrichment → aggregation).
- **Scaling:** brief proposal (storage, compute); what changes with ×10 data and when transitioning to near-real-time.
- **Diagrams:**
    - i) high-level architecture
    - ii) data flow from source to visualization

### 3) Data Strategy & Governance

- **Lifecycle:** chosen model and retention policy; handling of individual phases.
- **Roles and responsibilities (RACI).**
- **Data quality:** dimensions, metrics, and threshold values (recommended to add validation tests).
- **Ethics and risks:** bias, representativeness, synthetic data vs. reality, interpretation limitations.

### 4) Data and Presentation

- **Dataset overview:** table (dataset, source/synthetic, scope, granularity, keys, license).
- **Synthetic data – methodology:** distribution, correlations, seasonality, noise; constraints to avoid creating "too clean" data.
- **Preprocessing:** cleaning (missing values, type conversions, deduplication), feature engineering (temporal, categorical).
- **EDA linked to KPIs** – Jupyter notebook, only key tables and charts included here.
- **Data story and visualization:** at least 6 charts (trends, segment comparisons, distributions/outliers, relationships/correlations); optionally a map.

### 5) Discussion, Conclusions, and Recommendations

- **Summary of findings:** 3–5 key insights linked to KPIs and business questions.
- **Limitations of the solution:** data quality and coverage, bias, transferability, technical constraints.
- **Future and AI:** e.g., where automation makes sense; risks and control mechanisms.

### 6) Methodology and Process

- **Workflow:** how you proceeded; how the result could be replicated.
- **Role distribution** among team members.
- **Tools and environment:** versions, conventions.
- **AI usage:** key prompts, fact-checking, source citations; what was adopted and how it was verified.
- **References:** important sources (beyond AI) – publications, documentation, portals, etc.
