# SQLite vs DuckDB Benchmark for Time-Series Analysis

## Overview

This project benchmarks SQLite and DuckDB for ad-hoc analysis of medium-sized time-series data.

Dataset:
- 5 years of 1-minute OHLCV stock price data (~2.6M rows)

## Benchmark Criteria

- Setup simplicity
- Query performance
- Python integration
- Disk usage

## Results

| Engine | Write Time | Query Time | Disk Usage |
|------|------|------|------|
| SQLite | 3.04s | 0.63s | 168MB |
| DuckDB | 0.16s | 0.0039s | 77MB |

## Chart

DuckDB shows significantly faster analytical query performance compared to SQLite while maintaining similar ease of use in Python.

![benchmark chart](results.png)

## Run

pip install pandas numpy duckdb matplotlib

python benchmark.py
