from __future__ import annotations

from typing import Dict

from ..db import (
    create_transaction,
    get_all_inventory,
    get_stock_level,
)


def tool_check_stock(item_name: str, as_of_date: str, db_path: str | None = None) -> int:
    return int(get_stock_level(item_name, as_of_date, db_path=db_path))


def tool_inventory_snapshot(as_of_date: str, db_path: str | None = None) -> Dict[str, int]:
    return get_all_inventory(as_of_date, db_path=db_path)


def tool_compute_price(item_name: str, quantity: int, db_path: str | None = None) -> Dict:
    import sqlite3
    from ..config import resolve_db_path

    path = resolve_db_path(db_path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT unit_price FROM products WHERE item_name = ?", (item_name,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return {
            "error": f"Product '{item_name}' not found",
            "item_name": item_name,
            "qty": quantity,
        }
    unit_price = row[0]

    if quantity >= 1000:
        discount = 0.15
    elif quantity >= 500:
        discount = 0.10
    elif quantity >= 100:
        discount = 0.05
    else:
        discount = 0.0

    subtotal = unit_price * quantity
    discount_amount = subtotal * discount
    total_amount = subtotal - discount_amount

    return {
        "item_name": item_name,
        "qty": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "discount_amount": discount_amount,
        "total_amount": total_amount,
    }


def tool_capture_sale(
    item_name: str,
    quantity: int,
    total_price: float,
    date: str,
    db_path: str | None = None,
) -> int:
    return create_transaction(item_name, "sale", quantity, total_price, date, db_path=db_path)
