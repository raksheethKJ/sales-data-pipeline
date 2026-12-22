"""Clean a sales CSV, store it in SQLite and print a report."""
import argparse
import csv
import sqlite3
from datetime import date

FIELDS = ("order_id", "order_date", "product", "quantity", "price")


def clean_row(row):
    """Return a valid tuple, or raise ValueError explaining the problem."""
    values = {f: (row.get(f) or "").strip() for f in FIELDS}
    if not all(values.values()):
        raise ValueError("missing value")
    date.fromisoformat(values["order_date"])
    quantity, price = int(values["quantity"]), float(values["price"])
    if not (quantity > 0 and 0 < price < float("inf")):
        raise ValueError("quantity and price must be positive")
    return (values["order_id"], values["order_date"],
            values["product"].title(), quantity, price)


def load(csv_path, conn):
    """Load the CSV. Return (inserted, duplicates, rejected rows)."""
    conn.execute("""CREATE TABLE IF NOT EXISTS sales (
        order_id TEXT PRIMARY KEY, order_date TEXT, product TEXT,
        quantity INTEGER, price REAL)""")
    good, bad = [], []
    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            try:
                good.append(clean_row(row))
            except ValueError as error:
                bad.append((line, str(error)))
    before = conn.total_changes
    with conn:  # one transaction
        conn.executemany(
            "INSERT OR IGNORE INTO sales VALUES (?, ?, ?, ?, ?)", good)
    inserted = conn.total_changes - before
    return inserted, len(good) - inserted, bad


def top_products(conn, limit=5):
    return conn.execute("""SELECT product, SUM(quantity),
        ROUND(SUM(quantity * price), 2) AS revenue FROM sales
        GROUP BY product ORDER BY revenue DESC LIMIT ?""", (limit,)).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--db", default="sales.db")
    args = parser.parse_args()
    conn = sqlite3.connect(args.db)
    inserted, duplicates, bad = load(args.csv_file, conn)
    print(f"Inserted: {inserted}  Duplicates: {duplicates}  Rejected: {len(bad)}")
    for line, reason in bad:
        print(f"  line {line}: {reason}")
    print("\nTop products")
    for product, units, revenue in top_products(conn):
        print(f"  {product:<12}{units:>6}{revenue:>12.2f}")
    conn.close()


if __name__ == "__main__":
    main()
