"""Generate synthetic VeloJídlo data tables."""
import numpy as np
import pandas as pd
from faker import Faker
from faker.providers import address, profile
import random
from datetime import datetime, timedelta, date

rng = np.random.default_rng(42)
fake = Faker("cs_CZ")
Faker.seed(42)
random.seed(42)

OUT = "data"

# ── helpers ──────────────────────────────────────────────────────────────────

def rand_date_range(start: date, end: date, n: int) -> list[date]:
    delta = (end - start).days
    return [start + timedelta(days=int(rng.integers(0, delta))) for _ in range(n)]

# ── zones ─────────────────────────────────────────────────────────────────────

ZONE_DATA = [
    ("Z01", "Střed",       2.1, "high"),
    ("Z02", "Žabovřesky",  3.4, "high"),
    ("Z03", "Líšeň",       5.8, "medium"),
    ("Z04", "Kohoutovice", 4.9, "medium"),
    ("Z05", "Bystrc",      7.2, "low"),
    ("Z06", "Řečkovice",   5.1, "medium"),
    ("Z07", "Vinohrady",   4.3, "medium"),
    ("Z08", "Černovice",   6.1, "low"),
    ("Z09", "Slatina",     6.7, "low"),
    ("Z10", "Bohunice",    4.0, "medium"),
    ("Z11", "Staré Brno",  2.8, "high"),
    ("Z12", "Husovice",    3.6, "medium"),
]

zones = pd.DataFrame(ZONE_DATA, columns=["zone_id", "zone_name", "avg_distance_km", "density_class"])
zones.to_csv(f"{OUT}/zones.csv", index=False)
print(f"zones.csv: {len(zones)} rows")

# ── restaurants ───────────────────────────────────────────────────────────────

CATEGORIES = ["Czech/Slovak", "Pizza", "Asian", "Burger", "Healthy", "Other"]
CAT_WEIGHTS = [0.25, 0.20, 0.18, 0.15, 0.12, 0.10]
COMMISSION = {"Czech/Slovak": 0.18, "Pizza": 0.22, "Asian": 0.20, "Burger": 0.24, "Healthy": 0.25, "Other": 0.16}
PREP_TIME = {"Czech/Slovak": (20, 8), "Pizza": (18, 6), "Asian": (22, 7), "Burger": (15, 5), "Healthy": (18, 6), "Other": (20, 8)}

N_REST = 120
rest_categories = rng.choice(CATEGORIES, N_REST, p=CAT_WEIGHTS)
zone_ids = [z[0] for z in ZONE_DATA]

restaurants = pd.DataFrame({
    "restaurant_id": [f"R{i+1:04d}" for i in range(N_REST)],
    "name": [fake.company() for _ in range(N_REST)],
    "category": rest_categories,
    "zone_id": rng.choice(zone_ids, N_REST),
    "avg_prep_time_min": [max(8, int(rng.normal(PREP_TIME[c][0], PREP_TIME[c][1]))) for c in rest_categories],
    "commission_rate": [COMMISSION[c] + rng.normal(0, 0.02) for c in rest_categories],
    "rating": np.clip(rng.normal(4.1, 0.4, N_REST), 1.0, 5.0).round(1),
    "active": True,
})
restaurants["commission_rate"] = restaurants["commission_rate"].clip(0.12, 0.28).round(4)
restaurants.to_csv(f"{OUT}/restaurants.csv", index=False)
print(f"restaurants.csv: {len(restaurants)} rows")

# ── couriers ──────────────────────────────────────────────────────────────────

N_COURIERS = 80
VEHICLES = ["bicycle", "scooter", "e-bike"]
VEH_WEIGHTS = [0.50, 0.35, 0.15]
couriers = pd.DataFrame({
    "courier_id": [f"C{i+1:04d}" for i in range(N_COURIERS)],
    "name": [fake.name() for _ in range(N_COURIERS)],
    "vehicle_type": rng.choice(VEHICLES, N_COURIERS, p=VEH_WEIGHTS),
    "zone_id": rng.choice(zone_ids, N_COURIERS),
    "active_since": rand_date_range(date(2021, 3, 1), date(2022, 6, 1), N_COURIERS),
    "avg_deliveries_per_day": np.clip(rng.normal(12, 3, N_COURIERS), 4, 25).round(1),
})
couriers.to_csv(f"{OUT}/couriers.csv", index=False)
print(f"couriers.csv: {len(couriers)} rows")

# ── customers ─────────────────────────────────────────────────────────────────

N_CUST = 8000
SEGMENTS = ["student", "office", "other"]
SEG_WEIGHTS = [0.45, 0.35, 0.20]
customers = pd.DataFrame({
    "customer_id": [f"U{i+1:06d}" for i in range(N_CUST)],
    "name": [fake.name() for _ in range(N_CUST)],
    "email": [fake.email() for _ in range(N_CUST)],
    "segment": rng.choice(SEGMENTS, N_CUST, p=SEG_WEIGHTS),
    "registration_date": rand_date_range(date(2021, 6, 1), date(2022, 11, 30), N_CUST),
    "zone_id": rng.choice(zone_ids, N_CUST),
    "city": "Brno",
})
customers.to_csv(f"{OUT}/customers.csv", index=False)
print(f"customers.csv: {len(customers)} rows")

# ── orders ────────────────────────────────────────────────────────────────────

START = datetime(2021, 7, 1)
END   = datetime(2022, 12, 31, 23, 59)
TOTAL_DAYS = (END.date() - START.date()).days + 1  # 549

BASE_ORDERS_PER_DAY = 92  # ~50 000 / 549 days ≈ 91

# Seasonal multipliers
def season_mult(dt: date) -> float:
    m = dt.month
    if m in (11, 12): return 1.20
    if m in (7, 8):   return 0.85
    return 1.00

# Generate timestamps bimodal
def random_placed_at(day: date) -> datetime:
    """Bimodal: lunch 11:30-13:30 (45%) or dinner 18:00-21:00 (55%)."""
    if rng.random() < 0.45:
        minutes = int(rng.normal(12*60 + 30, 45))  # lunch μ=12:30
        minutes = max(10*60, min(14*60, minutes))
    else:
        minutes = int(rng.normal(19*60 + 30, 60))  # dinner μ=19:30
        minutes = max(17*60, min(22*60 + 30, minutes))
    return datetime(day.year, day.month, day.day, minutes // 60, minutes % 60,
                    int(rng.integers(0, 60)))

order_rows = []
order_id_seq = 1

all_cust_ids = customers["customer_id"].tolist()
all_rest_ids = restaurants["restaurant_id"].tolist()
all_cour_ids = couriers["courier_id"].tolist()
rest_zones = dict(zip(restaurants["restaurant_id"], restaurants["zone_id"]))
rest_cats  = dict(zip(restaurants["restaurant_id"], restaurants["category"]))
rest_preps = dict(zip(restaurants["restaurant_id"], restaurants["avg_prep_time_min"]))
zone_dists = dict(zip(zones["zone_id"], zones["avg_distance_km"]))

# AOV by category multipliers
CAT_AOV_MULT = {"Czech/Slovak": 1.00, "Pizza": 1.05, "Asian": 1.15,
                "Burger": 0.95, "Healthy": 1.10, "Other": 0.90}

current = START.date()
while current <= END.date():
    n_orders = int(BASE_ORDERS_PER_DAY * season_mult(current) * rng.normal(1, 0.12))
    n_orders = max(20, n_orders)

    for _ in range(n_orders):
        oid = f"ORD{order_id_seq:07d}"
        order_id_seq += 1

        cust = rng.choice(all_cust_ids)
        rest = rng.choice(all_rest_ids)
        cour = rng.choice(all_cour_ids)
        zone = rest_zones[rest]
        cat  = rest_cats[rest]
        prep = rest_preps[rest]

        placed = random_placed_at(current)
        is_peak = placed.hour in range(11, 14) or placed.hour in range(18, 22)

        # Order value — log-normal, category-adjusted
        base_aov = np.exp(rng.normal(np.log(280), 0.30)) * CAT_AOV_MULT[cat]
        order_total = round(float(np.clip(base_aov, 60, 1200)), 2)

        # Cancellation
        cancelled = rng.random() < 0.08
        if cancelled:
            order_rows.append({
                "order_id": oid,
                "customer_id": cust,
                "restaurant_id": rest,
                "courier_id": None,
                "zone_id": zone,
                "placed_at": placed.isoformat(sep=" "),
                "delivered_at": None,
                "order_total": order_total,
                "delivery_fee": None,
                "status": "cancelled",
                "is_late": None,
            })
            continue

        # Delivery time components
        dist_km = zone_dists.get(zone, 4.0)
        travel_min = dist_km * rng.normal(6.5, 1.2)  # ~6.5 min/km
        total_min = prep + travel_min + rng.normal(3, 1)  # +3 min handoff

        # Late probability
        p_late = 0.12
        if is_peak:        p_late += 0.04
        # We'll join weather later but add a time-of-year proxy
        if current.month in (12,): p_late += 0.06  # winter

        is_late_bool = rng.random() < p_late
        if is_late_bool:
            total_min = 35 + rng.uniform(2, 35)  # exceed 35-min SLA
        else:
            total_min = min(total_min, 34.5)

        delivered = placed + timedelta(minutes=float(total_min))

        # ~3% missing delivered_at for delivered orders
        missing_dt = rng.random() < 0.03
        delivery_fee = round(float(rng.choice([29, 39, 49], p=[0.4, 0.35, 0.25])), 2)

        order_rows.append({
            "order_id": oid,
            "customer_id": cust,
            "restaurant_id": rest,
            "courier_id": cour,
            "zone_id": zone,
            "placed_at": placed.isoformat(sep=" "),
            "delivered_at": None if missing_dt else delivered.isoformat(sep=" "),
            "order_total": order_total,
            "delivery_fee": delivery_fee,
            "status": "delivered",
            "is_late": None if missing_dt else is_late_bool,
        })

    current += timedelta(days=1)

orders = pd.DataFrame(order_rows)
orders.to_csv(f"{OUT}/orders.csv", index=False)
print(f"orders.csv: {len(orders)} rows")
print(f"  Cancelled: {(orders.status == 'cancelled').sum()}")
print(f"  Delivered: {(orders.status == 'delivered').sum()}")
delivered = orders[orders.status == "delivered"]
print(f"  Missing delivered_at: {delivered.delivered_at.isna().sum()}")
has_late = delivered.dropna(subset=["is_late"])
print(f"  Late rate: {has_late.is_late.mean():.1%}")
print(f"  Mean AOV: {delivered.order_total.mean():.1f} CZK")
