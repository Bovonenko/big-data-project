"""Load all CSV files into DuckDB and create KPI views."""
import duckdb
import os

DB_PATH = "data/velojidlo.duckdb"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

con = duckdb.connect(DB_PATH)

# ── Load tables ───────────────────────────────────────────────────────────────

con.execute("""
CREATE TABLE zones AS SELECT * FROM read_csv_auto('data/zones.csv');
""")

con.execute("""
CREATE TABLE restaurants AS SELECT * FROM read_csv_auto('data/restaurants.csv');
""")

con.execute("""
CREATE TABLE couriers AS SELECT * FROM read_csv_auto('data/couriers.csv');
""")

con.execute("""
CREATE TABLE customers AS SELECT * FROM read_csv_auto('data/customers.csv');
""")

con.execute("""
CREATE TABLE weather_daily AS
SELECT
    CAST(date AS DATE) AS date,
    CAST(temp_max_c AS DOUBLE) AS temp_max_c,
    CAST(temp_min_c AS DOUBLE) AS temp_min_c,
    CAST(precipitation_mm AS DOUBLE) AS precipitation_mm,
    CAST(windspeed_max_kmh AS DOUBLE) AS windspeed_max_kmh,
    CAST(weathercode AS INTEGER) AS weathercode
FROM read_csv_auto('data/weather_daily.csv');
""")

con.execute("""
CREATE TABLE orders AS
SELECT
    order_id,
    customer_id,
    restaurant_id,
    courier_id,
    zone_id,
    CAST(placed_at AS TIMESTAMP) AS placed_at,
    TRY_CAST(delivered_at AS TIMESTAMP) AS delivered_at,
    CAST(order_total AS DOUBLE) AS order_total,
    CAST(delivery_fee AS DOUBLE) AS delivery_fee,
    status,
    CASE WHEN is_late = 'True' THEN TRUE
         WHEN is_late = 'False' THEN FALSE
         ELSE NULL END AS is_late
FROM read_csv_auto('data/orders.csv', null_padding=true);
""")

# ── Schema descriptions (comment table) ──────────────────────────────────────

con.execute("""
CREATE TABLE schema_descriptions (
    table_name   VARCHAR,
    column_name  VARCHAR,
    data_type    VARCHAR,
    description  VARCHAR
);
""")

schema_rows = [
    # orders
    ("orders", "order_id",       "VARCHAR",   "Unique order identifier (ORD0000001 format)"),
    ("orders", "customer_id",    "VARCHAR",   "FK → customers.customer_id"),
    ("orders", "restaurant_id",  "VARCHAR",   "FK → restaurants.restaurant_id"),
    ("orders", "courier_id",     "VARCHAR",   "FK → couriers.courier_id; NULL if cancelled"),
    ("orders", "zone_id",        "VARCHAR",   "FK → zones.zone_id; delivery zone of restaurant"),
    ("orders", "placed_at",      "TIMESTAMP", "Timestamp when order was placed"),
    ("orders", "delivered_at",   "TIMESTAMP", "Timestamp of delivery; NULL if cancelled or data missing"),
    ("orders", "order_total",    "DOUBLE",    "Order value in CZK (excl. delivery fee)"),
    ("orders", "delivery_fee",   "DOUBLE",    "Delivery fee charged in CZK"),
    ("orders", "status",         "VARCHAR",   "'delivered' or 'cancelled'"),
    ("orders", "is_late",        "BOOLEAN",   "True if delivered_at - placed_at > 35 min SLA; NULL if not delivered"),
    # customers
    ("customers", "customer_id",       "VARCHAR", "Unique customer identifier"),
    ("customers", "name",              "VARCHAR", "Synthetic full name (Faker cs_CZ)"),
    ("customers", "email",             "VARCHAR", "Synthetic email address"),
    ("customers", "segment",           "VARCHAR", "'student', 'office', or 'other'"),
    ("customers", "registration_date", "DATE",    "Date customer registered on platform"),
    ("customers", "zone_id",           "VARCHAR", "Customer's home delivery zone"),
    ("customers", "city",              "VARCHAR", "Always 'Brno' in this dataset"),
    # restaurants
    ("restaurants", "restaurant_id",      "VARCHAR", "Unique restaurant identifier"),
    ("restaurants", "name",               "VARCHAR", "Synthetic restaurant name"),
    ("restaurants", "category",           "VARCHAR", "Cuisine category"),
    ("restaurants", "zone_id",            "VARCHAR", "Zone where restaurant is located"),
    ("restaurants", "avg_prep_time_min",  "INTEGER", "Average food preparation time in minutes"),
    ("restaurants", "commission_rate",    "DOUBLE",  "Platform commission rate (0.12–0.28)"),
    ("restaurants", "rating",             "DOUBLE",  "Customer rating 1.0–5.0"),
    ("restaurants", "active",             "BOOLEAN", "Whether restaurant is currently active"),
    # couriers
    ("couriers", "courier_id",             "VARCHAR", "Unique courier identifier"),
    ("couriers", "name",                   "VARCHAR", "Synthetic name"),
    ("couriers", "vehicle_type",           "VARCHAR", "'bicycle', 'scooter', or 'e-bike'"),
    ("couriers", "zone_id",                "VARCHAR", "Primary operating zone"),
    ("couriers", "active_since",           "DATE",    "Date courier joined the platform"),
    ("couriers", "avg_deliveries_per_day", "DOUBLE",  "Historical average daily deliveries"),
    # zones
    ("zones", "zone_id",          "VARCHAR", "Zone identifier (Z01–Z12)"),
    ("zones", "zone_name",        "VARCHAR", "Brno neighbourhood name"),
    ("zones", "avg_distance_km",  "DOUBLE",  "Average delivery distance in km"),
    ("zones", "density_class",    "VARCHAR", "'high', 'medium', or 'low' demand density"),
    # weather
    ("weather_daily", "date",                "DATE",   "Calendar date"),
    ("weather_daily", "temp_max_c",          "DOUBLE", "Maximum temperature °C"),
    ("weather_daily", "temp_min_c",          "DOUBLE", "Minimum temperature °C"),
    ("weather_daily", "precipitation_mm",    "DOUBLE", "Daily precipitation in mm"),
    ("weather_daily", "windspeed_max_kmh",   "DOUBLE", "Maximum wind speed km/h"),
    ("weather_daily", "weathercode",         "INTEGER","WMO weather code (0=clear, 61+=rain, 71+=snow)"),
]

con.executemany("INSERT INTO schema_descriptions VALUES (?, ?, ?, ?)", schema_rows)

# ── KPI Views ─────────────────────────────────────────────────────────────────

con.execute("""
CREATE VIEW v_otdr_weekly AS
SELECT
    DATE_TRUNC('week', placed_at)::DATE AS week_start,
    COUNT(*) FILTER (WHERE status = 'delivered' AND delivered_at IS NOT NULL) AS delivered_count,
    COUNT(*) FILTER (WHERE status = 'delivered' AND is_late = FALSE) AS on_time_count,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'delivered' AND is_late = FALSE)
        / NULLIF(COUNT(*) FILTER (WHERE status = 'delivered' AND delivered_at IS NOT NULL), 0),
    1) AS otdr_pct
FROM orders
GROUP BY 1
ORDER BY 1;
""")

con.execute("""
CREATE VIEW v_otdr_by_zone AS
SELECT
    o.zone_id,
    z.zone_name,
    COUNT(*) FILTER (WHERE o.status = 'delivered' AND o.delivered_at IS NOT NULL) AS delivered_count,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE o.status = 'delivered' AND o.is_late = FALSE)
        / NULLIF(COUNT(*) FILTER (WHERE o.status = 'delivered' AND o.delivered_at IS NOT NULL), 0),
    1) AS otdr_pct
FROM orders o
JOIN zones z USING (zone_id)
GROUP BY 1, 2
ORDER BY 4 DESC;
""")

con.execute("""
CREATE VIEW v_aov_monthly AS
SELECT
    DATE_TRUNC('month', placed_at)::DATE AS month_start,
    ROUND(AVG(order_total), 2) AS avg_order_value,
    ROUND(MEDIAN(order_total), 2) AS median_order_value,
    COUNT(*) AS order_count
FROM orders
WHERE status = 'delivered'
GROUP BY 1
ORDER BY 1;
""")

con.execute("""
CREATE VIEW v_aov_by_category AS
SELECT
    r.category,
    ROUND(AVG(o.order_total), 2) AS avg_order_value,
    ROUND(MEDIAN(o.order_total), 2) AS median_order_value,
    COUNT(*) AS order_count
FROM orders o
JOIN restaurants r USING (restaurant_id)
WHERE o.status = 'delivered'
GROUP BY 1
ORDER BY 2 DESC;
""")

con.execute("""
CREATE VIEW v_crr30_cohorts AS
WITH first_orders AS (
    SELECT customer_id, DATE_TRUNC('month', MIN(placed_at))::DATE AS cohort_month
    FROM orders
    WHERE status = 'delivered'
    GROUP BY 1
),
activity AS (
    SELECT o.customer_id, DATE_TRUNC('month', o.placed_at)::DATE AS activity_month
    FROM orders o
    WHERE o.status = 'delivered'
    GROUP BY 1, 2
)
SELECT
    f.cohort_month,
    a.activity_month,
    DATE_DIFF('month', f.cohort_month, a.activity_month) AS months_since_first,
    COUNT(DISTINCT a.customer_id) AS active_customers,
    COUNT(DISTINCT f.customer_id) AS cohort_size,
    ROUND(100.0 * COUNT(DISTINCT a.customer_id) / COUNT(DISTINCT f.customer_id), 1) AS retention_pct
FROM first_orders f
LEFT JOIN activity a USING (customer_id)
WHERE a.activity_month >= f.cohort_month
GROUP BY 1, 2, 3
ORDER BY 1, 3;
""")

con.execute("""
CREATE VIEW v_orders_weather AS
SELECT
    DATE(o.placed_at) AS order_date,
    COUNT(*) AS order_count,
    ROUND(AVG(o.order_total), 2) AS avg_order_value,
    w.temp_max_c,
    w.temp_min_c,
    w.precipitation_mm,
    w.windspeed_max_kmh,
    w.weathercode
FROM orders o
LEFT JOIN weather_daily w ON DATE(o.placed_at) = w.date
WHERE o.status = 'delivered'
GROUP BY 1, 4, 5, 6, 7, 8
ORDER BY 1;
""")

# ── Validate KPIs ─────────────────────────────────────────────────────────────

print("\n=== KPI Validation ===")
otdr = con.execute("""
    SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE is_late = FALSE)
           / NULLIF(COUNT(*) FILTER (WHERE delivered_at IS NOT NULL), 0), 1) AS otdr
    FROM orders WHERE status = 'delivered'
""").fetchone()[0]
print(f"OTDR baseline:  {otdr}%  (target >= 88%)")

aov = con.execute("""
    SELECT ROUND(AVG(order_total), 1) FROM orders WHERE status = 'delivered'
""").fetchone()[0]
print(f"AOV baseline:   {aov} CZK  (target >= 320 CZK)")

row_counts = con.execute("""
    SELECT
      (SELECT COUNT(*) FROM orders) AS orders,
      (SELECT COUNT(*) FROM customers) AS customers,
      (SELECT COUNT(*) FROM restaurants) AS restaurants,
      (SELECT COUNT(*) FROM couriers) AS couriers,
      (SELECT COUNT(*) FROM zones) AS zones,
      (SELECT COUNT(*) FROM weather_daily) AS weather
""").fetchone()
print(f"\nTable row counts:")
print(f"  orders:      {row_counts[0]:,}")
print(f"  customers:   {row_counts[1]:,}")
print(f"  restaurants: {row_counts[2]:,}")
print(f"  couriers:    {row_counts[3]:,}")
print(f"  zones:       {row_counts[4]:,}")
print(f"  weather:     {row_counts[5]:,}")

con.close()
print(f"\nDuckDB saved to {DB_PATH}")
