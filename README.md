# Sales Data Pipeline

A command-line tool that validates a sales CSV, stores clean rows in SQLite and reports the top products by revenue.

## Features
- Rejects missing values, bad dates and non-positive numbers, with line numbers
- Skips duplicate order IDs, so reruns are safe
- Uses parameterised SQL and a single transaction
- Tested with pytest and GitHub Actions

## Run (Python 3.9+)
    python pipeline.py sample_sales.csv

## Test
    pip install pytest
    python -m pytest

## Limitation
Each order ID is treated as one row (one product per order).
