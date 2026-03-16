import pandas as pd
import numpy as np
import sqlite3
import duckdb
import time
import matplotlib.pyplot as plt
from pathlib import Path

DATA_PATH = Path("data")
DATA_PATH.mkdir(exist_ok=True)

# -------------------------
# Generate synthetic data
# -------------------------

def generate_data():
    minutes = 5 * 365 * 24 * 60  # ~5 years minute data

    dates = pd.date_range("2019-01-01", periods=minutes, freq="min")

    df = pd.DataFrame({
        "timestamp": dates,
        "open": np.random.rand(minutes) * 100,
        "high": np.random.rand(minutes) * 100,
        "low": np.random.rand(minutes) * 100,
        "close": np.random.rand(minutes) * 100,
        "volume": np.random.randint(100, 10000, minutes)
    })

    return df


# -------------------------
# SQLite benchmark
# -------------------------

def benchmark_sqlite(df):

    conn = sqlite3.connect("data/sqlite.db")

    start = time.time()
    df.to_sql("ohlcv", conn, if_exists="replace", index=False)
    write_time = time.time() - start

    start = time.time()
    pd.read_sql("""
        SELECT DATE(timestamp), AVG(close)
        FROM ohlcv
        GROUP BY DATE(timestamp)
    """, conn)
    query_time = time.time() - start

    conn.close()

    size = Path("data/sqlite.db").stat().st_size / (1024*1024)

    return write_time, query_time, size


# -------------------------
# DuckDB benchmark
# -------------------------

def benchmark_duckdb(df):

    conn = duckdb.connect("data/duck.db")

    start = time.time()
    conn.execute("CREATE TABLE ohlcv AS SELECT * FROM df")
    write_time = time.time() - start

    start = time.time()
    conn.execute("""
        SELECT DATE(timestamp), AVG(close)
        FROM ohlcv
        GROUP BY DATE(timestamp)
    """).fetchdf()
    query_time = time.time() - start

    conn.close()

    size = Path("data/duck.db").stat().st_size / (1024*1024)

    return write_time, query_time, size


# -------------------------
# Run benchmark
# -------------------------

df = generate_data()

sqlite_results = benchmark_sqlite(df)
duck_results = benchmark_duckdb(df)

results = pd.DataFrame({
    "engine": ["SQLite", "DuckDB"],
    "write_time_sec": [sqlite_results[0], duck_results[0]],
    "query_time_sec": [sqlite_results[1], duck_results[1]],
    "disk_usage_mb": [sqlite_results[2], duck_results[2]]
})

print(results)

# -------------------------
# Plot results
# -------------------------

results.set_index("engine")[[
    "write_time_sec",
    "query_time_sec",
    "disk_usage_mb"
]].plot(kind="bar")

plt.title("SQLite vs DuckDB Benchmark")
plt.tight_layout()
plt.savefig("results.png")

print("Chart saved as results.png")