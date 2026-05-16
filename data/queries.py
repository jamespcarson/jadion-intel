import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "carson.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

# ── PIPELINE ─────────────────────────────────────────────────────────────────

def get_pipeline_summary():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM pipeline", conn)
    conn.close()
    return df

def get_pipeline_by_product():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT product,
               COUNT(*) as loan_count,
               SUM(notional) as total_notional,
               AVG(pull_through) as avg_pull_through,
               AVG(rate) as avg_rate
        FROM pipeline
        WHERE status = 'Locked'
        GROUP BY product
        ORDER BY total_notional DESC
    """, conn)
    conn.close()
    return df

def get_expiring_locks(days=7):
    conn = get_connection()
    df = pd.read_sql(f"""
        SELECT loan_id, product, channel, notional, rate, lock_expiry, days_to_expiry
        FROM pipeline
        WHERE status = 'Locked'
        AND days_to_expiry BETWEEN 0 AND {days}
        ORDER BY days_to_expiry ASC
    """, conn)
    conn.close()
    return df

def get_pipeline_metrics():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            COUNT(*) as total_loans,
            SUM(notional) as total_notional,
            AVG(pull_through) as avg_pull_through,
            SUM(CASE WHEN status = 'Locked' THEN notional ELSE 0 END) as locked_notional,
            SUM(CASE WHEN days_to_expiry <= 7 THEN notional ELSE 0 END) as expiring_notional,
            SUM(CASE WHEN purpose = 'Purchase' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as purchase_pct
        FROM pipeline
    """, conn)
    conn.close()
    return df.iloc[0]

# ── HEDGE ─────────────────────────────────────────────────────────────────────

def get_hedge_positions():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM hedge_positions", conn)
    conn.close()
    return df

def get_hedge_summary():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT type,
               SUM(notional) as total_notional,
               SUM(dv01) as total_dv01,
               COUNT(*) as position_count
        FROM hedge_positions
        GROUP BY type
    """, conn)
    conn.close()
    return df

def get_dv01_by_bucket():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT bucket, SUM(dv01) as net_dv01
        FROM hedge_positions
        GROUP BY bucket
        ORDER BY net_dv01 ASC
    """, conn)
    conn.close()
    return df

# ── MSR ───────────────────────────────────────────────────────────────────────

def get_msr_summary():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            SUM(upb) as total_upb,
            SUM(fair_value) as total_fair_value,
            AVG(wac) as avg_wac,
            AVG(cpr) as avg_cpr,
            AVG(multiple) as avg_multiple,
            SUM(loan_count) as total_loans
        FROM msr_portfolio
    """, conn)
    conn.close()
    return df.iloc[0]

def get_msr_by_vintage():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT vintage, upb, fair_value, wac, cpr, multiple
        FROM msr_portfolio
        ORDER BY vintage DESC
    """, conn)
    conn.close()
    return df

# ── MODEL PERFORMANCE ─────────────────────────────────────────────────────────

def get_model_performance(model=None, days=30):
    conn = get_connection()
    query = f"""
        SELECT * FROM model_performance
        WHERE date >= date('now', '-{days} days')
        {"AND model = '" + model + "'" if model else ""}
        ORDER BY date DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def get_model_status_summary():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT model,
               AVG(error) as avg_error,
               MAX(error) as max_error,
               SUM(CASE WHEN status = 'red' THEN 1 ELSE 0 END) as red_days,
               SUM(CASE WHEN status = 'yellow' THEN 1 ELSE 0 END) as yellow_days,
               SUM(CASE WHEN status = 'green' THEN 1 ELSE 0 END) as green_days
        FROM model_performance
        WHERE date >= date('now', '-30 days')
        GROUP BY model
    """, conn)
    conn.close()
    return df

# ── DATA JOBS ─────────────────────────────────────────────────────────────────

def get_job_status_today():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT job, success, runtime_minutes, row_count, anomaly_flag, error_message
        FROM data_jobs
        WHERE date = date('now')
        ORDER BY anomaly_flag DESC, success ASC
    """, conn)
    conn.close()
    return df

def get_job_health_summary(days=7):
    conn = get_connection()
    df = pd.read_sql(f"""
        SELECT job,
               AVG(success) * 100 as success_rate,
               AVG(runtime_minutes) as avg_runtime,
               SUM(anomaly_flag) as anomaly_count
        FROM data_jobs
        WHERE date >= date('now', '-{days} days')
        GROUP BY job
        ORDER BY success_rate ASC
    """, conn)
    conn.close()
    return df