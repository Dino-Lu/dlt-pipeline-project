# NYC Taxi Data Pipeline with dlt

## Overview

This project implements a REST API ingestion pipeline using **dlt** and **DuckDB**.

The objective was to build a custom data ingestion pipeline (without a scaffolded source), load NYC Yellow Taxi trip data into a local analytical warehouse, and answer analytical questions using multiple exploration methods.

This project was completed as part of the DataTalksClub Data Engineering Zoomcamp workshop:
**From APIs to Warehouses: AI-Assisted Data Ingestion with dlt**

---

## Architecture

REST API  
→ dlt extraction  
→ Automatic normalization  
→ DuckDB  
→ Analytical queries (SQL / Ibis)

### Stack

- Python 3.13
- dlt
- DuckDB
- uv (environment management)
- marimo + Ibis (analysis layer)

---

## Data Source

Custom workshop API:

- Base URL:  
  `https://us-central1-dlthub-analytics.cloudfunctions.net/data_engineering_zoomcamp_api`
- Format: Paginated JSON
- Page size: 1,000 records
- Pagination rule: Continue incrementing `page` until an empty response is returned

---

## Pipeline Implementation

File: `taxi_pipeline.py`

Key characteristics:

- Pipeline name: `taxi_pipeline`
- Destination: DuckDB
- Write disposition: `replace`
- Manual pagination logic
- Automatic normalization into relational tables

Run pipeline:

```bash
uv run python taxi_pipeline.py
```

Inspect metadata and data:

```bash
uv run dlt pipeline taxi_pipeline show
```

---

## Analytical Results

### Question 1 - Start date and end date of the dataset

Computed using:

```sql
SELECT
  MIN(trip_pickup_date_time),
  MAX(trip_pickup_date_time)
FROM nyc_taxi_data;
```

**Answer:** 2009-06-01 to 2009-07-01

## Question 2 - Proportion of trips paid with credit card

Computed using:

```sql
SELECT
  SUM(CASE WHEN payment_type LIKE '%credit%' THEN 1 ELSE 0 END) * 1.0
  / COUNT(*)
FROM nyc_taxi_data;
```

Or programmatically via Ibis:

```python
credit_share = (
    (t["payment_type"].lower().like("%credit%")).cast("int").sum()
    / t.count()
).execute()
```

**Answer:** 26.66%

## Question 3 - Total amount of money generated in tips

Computed using:

```sql
SELECT SUM(tip_amt)
FROM nyc_taxi_data;
```

Or programmatically via Ibis:

```python
total_tips = t["tip_amt"].sum().execute()
```

**Answer:** $6,063.41

---

## Comparison of Analysis Methods

The homework required testing multiple exploration approaches. All three were used.

### 1. dlt Dashboard (SQL-first)

**Strengths**
- Immediate schema inspection
- Quick ad-hoc querying
- Fast validation of results

**Limitations**
- Manual SQL writing
- Less reproducible unless queries are saved

**Best for:** Quick exploration and validation.

---

### 2. MCP-Assisted Querying

Used the dlt MCP integration to generate and refine SQL queries.

**Strengths**
- Faster iteration on query writing
- Helpful when schema naming differs from expectations
- Reduces syntax friction

**Limitations**
- Requires manual validation
- May generate slightly incorrect column names

**Best for:** Rapid development and debugging.

---

### 3. marimo + Ibis (Programmatic Analytics)

Built a notebook (`analysis.py`) using Ibis expressions.

**Strengths**
- Fully reproducible
- Python-native workflow
- Composable query expressions
- Easy to extend into visualizations

**Limitations**
- Requires understanding of Ibis API
- Slight learning curve compared to raw SQL

**Best for:** Structured analysis and production-style workflows.

---

## Observations

- dlt’s automatic normalization significantly simplifies ingestion from nested JSON APIs.
- Dataset scoping in dlt requires attention to schema naming when querying via DuckDB or Ibis.
- String case handling matters when computing categorical proportions.
- Programmatic query layers (Ibis) provide cleaner reproducibility than ad-hoc SQL.

---

## Conclusion

This project demonstrates:

- Building a custom REST ingestion pipeline from scratch
- Implementing manual pagination logic
- Loading normalized data into DuckDB
- Performing analytical validation using multiple methods
- Comparing interactive, SQL-based, and programmatic workflows

The exercise highlights practical data engineering skills in ingestion design, warehouse inspection, and reproducible analytics.