import pandas as pd
import numpy as np
import sqlite3
import os
from datetime import date, timedelta
import random

random.seed(42)
np.random.seed(42)

today = date.today()
db_path = os.path.join(os.path.dirname(__file__), "carson.db")
conn = sqlite3.connect(db_path)

# ── 1. PIPELINE ──────────────────────────────────────────────────────────────

products = ["30Y Fixed", "15Y Fixed", "5/1 ARM", "7/1 ARM", "Jumbo 30Y", "FHA 30Y", "VA 30Y"]
channels = ["Retail", "Broker", "Correspondent"]
states = ["MI", "OH", "IL", "IN", "FL", "TX", "GA", "NC", "AZ", "CO"]
statuses = ["Locked", "Float", "Expired", "Committed"]

weights_product = [0.45, 0.15, 0.08, 0.07, 0.08, 0.10, 0.07]
weights_channel = [0.55, 0.30, 0.15]
weights_status = [0.70, 0.15, 0.05, 0.10]

def random_rate(product):
    base = {
        "30Y Fixed": 6.875, "15Y Fixed": 6.375, "5/1 ARM": 6.250,
        "7/1 ARM": 6.375, "Jumbo 30Y": 7.125, "FHA 30Y": 6.625, "VA 30Y": 6.500
    }
    return round(base[product] + np.random.normal(0, 0.125), 3)

def random_notional(product):
    if product == "Jumbo 30Y":
        return round(random.randint(800, 2500) * 1000, -3)
    return round(random.randint(180, 650) * 1000, -3)

loans = []
for i in range(500):
    product = random.choices(products, weights=weights_product)[0]
    lock_date = today - timedelta(days=random.randint(1, 45))
    lock_expiry = lock_date + timedelta(days=random.randint(30, 60))
    pull_through = round(np.random.beta(7, 2), 3)
    loans.append({
        "loan_id": f"CHL-{str(i+1).zfill(5)}",
        "product": product,
        "channel": random.choices(channels, weights=weights_channel)[0],
        "state": random.choice(states),
        "notional": random_notional(product),
        "rate": random_rate(product),
        "lock_date": lock_date.isoformat(),
        "lock_expiry": lock_expiry.isoformat(),
        "days_to_expiry": (lock_expiry - today).days,
        "pull_through": pull_through,
        "status": random.choices(statuses, weights=weights_status)[0],
        "purpose": random.choices(["Purchase", "Refi"], weights=[0.78, 0.22])[0]
    })

df_pipeline = pd.DataFrame(loans)
df_pipeline.to_sql("pipeline", conn, if_exists="replace", index=False)
print(f"Pipeline: {len(df_pipeline)} loans, ${df_pipeline['notional'].sum()/1e9:.2f}B notional")

# ── 2. HEDGE POSITION ────────────────────────────────────────────────────────

pipeline_notional = df_pipeline[df_pipeline["status"] == "Locked"]["notional"].sum()
pipeline_dv01 = pipeline_notional * 0.00085 / 1000

coupons = ["5.0", "5.5", "6.0", "6.5", "7.0"]
settlements = ["TBA FWD 1M", "TBA FWD 2M", "TBA FWD 3M"]
treasury_tenors = ["2Y", "5Y", "10Y", "30Y"]

hedge_positions = []

tba_hedge_total = pipeline_dv01 * 0.75
tba_weights = [0.10, 0.20, 0.35, 0.25, 0.10]

for i, coupon in enumerate(coupons):
    coupon_dv01 = tba_hedge_total * tba_weights[i]
    for j, settlement in enumerate(settlements):
        settle_weight = [0.50, 0.30, 0.20][j]
        pos_dv01 = coupon_dv01 * settle_weight
        notional = round(-(pos_dv01 * 1000 / 0.00085), -6)
        price = round(100 + np.random.normal(0, 0.5), 4)
        hedge_positions.append({
            "instrument": f"UMBS {coupon}",
            "type": "TBA",
            "settlement": settlement,
            "notional": notional,
            "price": price,
            "dv01": round(-pos_dv01, 2),
            "bucket": f"{coupon} coupon"
        })

treasury_hedge_total = pipeline_dv01 * 0.25
dv01_map = {"2Y": 0.00018, "5Y": 0.00045, "10Y": 0.00088, "30Y": 0.00178}
tsy_weights = {"2Y": 0.10, "5Y": 0.20, "10Y": 0.45, "30Y": 0.25}

for tenor in treasury_tenors:
    pos_dv01 = treasury_hedge_total * tsy_weights[tenor]
    notional = round(-(pos_dv01 * 1000 / dv01_map[tenor]), -6)
    hedge_positions.append({
        "instrument": f"UST {tenor}",
        "type": "Treasury",
        "settlement": "Spot",
        "notional": notional,
        "price": round(98 + np.random.normal(0, 2), 4),
        "dv01": round(-pos_dv01, 2),
        "bucket": tenor
    })

df_hedge = pd.DataFrame(hedge_positions)
df_hedge.to_sql("hedge_positions", conn, if_exists="replace", index=False)
print(f"Hedge: {len(df_hedge)} positions, net DV01 ${df_hedge['dv01'].sum():,.0f}")
print(f"Pipeline DV01: ${pipeline_dv01:,.0f}, coverage: {abs(df_hedge['dv01'].sum())/pipeline_dv01*100:.1f}%")

# ── 3. MSR PORTFOLIO ─────────────────────────────────────────────────────────

msr_vintages = []
for months_ago in range(1, 37):
    vintage_date = today - timedelta(days=months_ago * 30)
    wac = round(6.5 + np.random.normal(0, 0.5), 3)
    upb = round(random.randint(50, 400) * 1e6, -6)
    cpr = round(np.random.beta(2, 8) * 30, 2)
    multiple = round(np.random.uniform(3.5, 5.5), 2)
    fair_value = round(upb * multiple / 100, 0)
    msr_vintages.append({
        "vintage": vintage_date.strftime("%Y-%m"),
        "upb": upb,
        "wac": wac,
        "war": round(wac - 0.25, 3),
        "cpr": cpr,
        "multiple": multiple,
        "fair_value": fair_value,
        "loan_count": random.randint(200, 1500)
    })

df_msr = pd.DataFrame(msr_vintages)
df_msr.to_sql("msr_portfolio", conn, if_exists="replace", index=False)
total_upb = df_msr["upb"].sum()
total_fv = df_msr["fair_value"].sum()
print(f"MSR: ${total_upb/1e9:.2f}B UPB, ${total_fv/1e6:.0f}M fair value")

# ── 4. MODEL PERFORMANCE ─────────────────────────────────────────────────────

models = ["Pull-Through Model", "Hedge Error Model", "Prepay Speed Model", "Pricing Model"]
model_logs = []

for model in models:
    for days_ago in range(90):
        log_date = today - timedelta(days=days_ago)
        predicted = round(np.random.uniform(0.60, 0.80), 4)
        noise = np.random.normal(0, 0.03)
        realized = round(min(max(predicted + noise, 0), 1), 4)
        error = round(abs(predicted - realized), 4)
        status = "green" if error < 0.04 else "yellow" if error < 0.07 else "red"
        model_logs.append({
            "model": model,
            "date": log_date.isoformat(),
            "predicted": predicted,
            "realized": realized,
            "error": error,
            "status": status
        })

df_models = pd.DataFrame(model_logs)
df_models.to_sql("model_performance", conn, if_exists="replace", index=False)
print(f"Model performance: {len(df_models)} log entries across {len(models)} models")

# ── 5. DATA JOB LOG ──────────────────────────────────────────────────────────

jobs = [
    "LOS Feed", "Pricing Engine Sync", "TBA Market Data", "Treasury Curve",
    "Servicing Data", "Credit Data", "Appraisal Feed", "Lock Pipeline Export",
    "Hedge Mark", "MSR Valuation Run"
]

job_logs = []
for job in jobs:
    for days_ago in range(90):
        log_date = today - timedelta(days=days_ago)
        success = random.random() > 0.04
        runtime = round(np.random.uniform(0.5, 12.0), 2)
        row_count = random.randint(500, 50000) if success else 0
        anomaly = not success or (random.random() > 0.92)
        job_logs.append({
            "job": job,
            "date": log_date.isoformat(),
            "success": int(success),
            "runtime_minutes": runtime,
            "row_count": row_count,
            "anomaly_flag": int(anomaly),
            "error_message": "" if success else random.choice([
                "Connection timeout", "Row count below threshold",
                "Schema mismatch", "Source data delayed"
            ])
        })

df_jobs = pd.DataFrame(job_logs)
df_jobs.to_sql("data_jobs", conn, if_exists="replace", index=False)
print(f"Data jobs: {len(df_jobs)} log entries across {len(jobs)} jobs")

conn.close()
print(f"\nDatabase written to {db_path}")