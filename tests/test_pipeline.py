import sqlite3

import pytest

from pipeline import clean_row, load, top_products

ROW = {"order_id": "1", "order_date": "2026-01-05",
       "product": " mouse ", "quantity": "2", "price": "300"}


def test_clean_row_normalises_product():
    assert clean_row(ROW)[2] == "Mouse"


@pytest.mark.parametrize("field,value", [
    ("quantity", "-1"), ("price", "abc"), ("price", "nan"),
    ("order_date", "2026-13-01"), ("product", "")])
def test_clean_row_rejects_bad_values(field, value):
    with pytest.raises(ValueError):
        clean_row({**ROW, field: value})


def test_reload_does_not_duplicate():
    conn = sqlite3.connect(":memory:")
    assert load("sample_sales.csv", conn)[0] == 3
    assert load("sample_sales.csv", conn)[0] == 0
    assert top_products(conn)[0][0] == "Monitor"
