from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Union
import sqlite3

from .config import resolve_db_path

paper_supplies = [
    {"item_name": "A4 paper", "category": "paper", "unit_price": 0.05},
    {"item_name": "Letter-sized paper", "category": "paper", "unit_price": 0.06},
    {"item_name": "Cardstock", "category": "paper", "unit_price": 0.15},
    {"item_name": "Colored paper", "category": "paper", "unit_price": 0.10},
    {"item_name": "Glossy paper", "category": "paper", "unit_price": 0.20},
    {"item_name": "Matte paper", "category": "paper", "unit_price": 0.18},
    {"item_name": "Recycled paper", "category": "paper", "unit_price": 0.08},
    {"item_name": "Eco-friendly paper", "category": "paper", "unit_price": 0.12},
    {"item_name": "Poster paper", "category": "paper", "unit_price": 0.25},
    {"item_name": "Banner paper", "category": "paper", "unit_price": 0.30},
    {"item_name": "Kraft paper", "category": "paper", "unit_price": 0.10},
    {"item_name": "Construction paper", "category": "paper", "unit_price": 0.07},
    {"item_name": "Wrapping paper", "category": "paper", "unit_price": 0.15},
    {"item_name": "Glitter paper", "category": "paper", "unit_price": 0.22},
    {"item_name": "Decorative paper", "category": "paper", "unit_price": 0.18},
    {"item_name": "Letterhead paper", "category": "paper", "unit_price": 0.12},
    {"item_name": "Legal-size paper", "category": "paper", "unit_price": 0.08},
    {"item_name": "Crepe paper", "category": "paper", "unit_price": 0.05},
    {"item_name": "Photo paper", "category": "paper", "unit_price": 0.25},
    {"item_name": "Uncoated paper", "category": "paper", "unit_price": 0.06},
    {"item_name": "Butcher paper", "category": "paper", "unit_price": 0.10},
    {"item_name": "Heavyweight paper", "category": "paper", "unit_price": 0.20},
    {"item_name": "Standard copy paper", "category": "paper", "unit_price": 0.04},
    {"item_name": "Bright-colored paper", "category": "paper", "unit_price": 0.12},
    {"item_name": "Patterned paper", "category": "paper", "unit_price": 0.15},
    {"item_name": "Paper plates", "category": "product", "unit_price": 0.10},
    {"item_name": "Paper cups", "category": "product", "unit_price": 0.08},
    {"item_name": "Paper napkins", "category": "product", "unit_price": 0.02},
    {"item_name": "Disposable cups", "category": "product", "unit_price": 0.10},
    {"item_name": "Table covers", "category": "product", "unit_price": 1.50},
    {"item_name": "Envelopes", "category": "product", "unit_price": 0.05},
    {"item_name": "Sticky notes", "category": "product", "unit_price": 0.03},
    {"item_name": "Notepads", "category": "product", "unit_price": 2.00},
    {"item_name": "Invitation cards", "category": "product", "unit_price": 0.50},
    {"item_name": "Flyers", "category": "product", "unit_price": 0.15},
    {"item_name": "Party streamers", "category": "product", "unit_price": 0.05},
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},
    {"item_name": "Paper party bags", "category": "product", "unit_price": 0.25},
    {"item_name": "Name tags with lanyards", "category": "product", "unit_price": 0.75},
    {"item_name": "Presentation folders", "category": "product", "unit_price": 0.50},
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},
    {"item_name": "100 lb cover stock", "category": "specialty", "unit_price": 0.50},
    {"item_name": "80 lb text paper", "category": "specialty", "unit_price": 0.40},
    {"item_name": "250 gsm cardstock", "category": "specialty", "unit_price": 0.30},
    {"item_name": "220 gsm poster paper", "category": "specialty", "unit_price": 0.35},
]


def _connect(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = resolve_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    return conn


def generate_sample_inventory() -> list[dict[str, int]]:
    records = []
    for item_dict in paper_supplies:
        item_name = item_dict["item_name"]
        category = item_dict.get("category", "paper")
        if category == "paper":
            init_qty = 5000
        elif category == "product":
            init_qty = 2000
        elif category == "large_format":
            init_qty = 300
        elif category == "specialty":
            init_qty = 1000
        else:
            init_qty = 1000
        records.append({"item_name": item_name, "quantity": init_qty})
    return records


def init_database(db_path: str | Path | None = None, seed: int = 137) -> None:
    conn = _connect(db_path)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS quote_requests")
    cur.execute("DROP TABLE IF EXISTS quotes")
    cur.execute("DROP TABLE IF EXISTS transactions")
    cur.execute("DROP TABLE IF EXISTS products")

    cur.execute(
        """
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT UNIQUE NOT NULL,
            category TEXT,
            unit_price REAL NOT NULL
        )
        """
    )

    for item in paper_supplies:
        cur.execute(
            """
            INSERT OR IGNORE INTO products (item_name, category, unit_price)
            VALUES (?, ?, ?)
            """,
            (item["item_name"], item["category"], item["unit_price"]),
        )

    cur.execute(
        """
        CREATE TABLE transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            transaction_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            date TEXT NOT NULL
        )
        """
    )

    init_inv = generate_sample_inventory()
    for row in init_inv:
        item_name = row["item_name"]
        quantity = int(row["quantity"])
        cur.execute("SELECT unit_price FROM products WHERE item_name = ?", (item_name,))
        unit_price = cur.fetchone()[0]
        cur.execute(
            """
            INSERT INTO transactions (item_name, transaction_type, quantity, price, date)
            VALUES (?, 'purchase', ?, ?, '2023-01-01')
            """,
            (item_name, quantity, unit_price * quantity),
        )

    cur.execute(
        """
        INSERT INTO transactions (item_name, transaction_type, quantity, price, date)
        VALUES ('CASH', 'initial', 0, 50000.0, '2023-01-01')
        """
    )

    cur.execute(
        """
        CREATE TABLE quotes (
            quote_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            date TEXT NOT NULL,
            customer_info TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE quote_requests (
            request_id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_text TEXT NOT NULL,
            date TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
    db_path: str | Path | None = None,
) -> int:
    date_str = date.strftime("%Y-%m-%d") if isinstance(date, datetime) else date
    conn = _connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO transactions (item_name, transaction_type, quantity, price, date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (item_name, transaction_type, quantity, price, date_str),
    )
    conn.commit()
    transaction_id = cur.lastrowid
    conn.close()
    return transaction_id


def get_all_inventory(as_of_date: str, db_path: str | Path | None = None) -> Dict[str, int]:
    conn = _connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT item_name,
               SUM(CASE WHEN transaction_type = 'purchase' THEN quantity
                        WHEN transaction_type = 'sale' THEN -quantity
                        ELSE 0 END) as net_quantity
        FROM transactions
        WHERE date <= ?
          AND item_name != 'CASH'
        GROUP BY item_name
        HAVING net_quantity > 0
        """,
        (as_of_date,),
    )
    inventory = {row[0]: row[1] for row in cur.fetchall()}
    conn.close()
    return inventory


def get_stock_level(
    item_name: str, as_of_date: Union[str, datetime], db_path: str | Path | None = None
) -> int:
    date_str = as_of_date.strftime("%Y-%m-%d") if isinstance(as_of_date, datetime) else as_of_date
    conn = _connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT SUM(CASE WHEN transaction_type = 'purchase' THEN quantity
                        WHEN transaction_type = 'sale' THEN -quantity
                        ELSE 0 END) as stock_level
        FROM transactions
        WHERE item_name = ?
          AND date <= ?
        """,
        (item_name, date_str),
    )
    row = cur.fetchone()
    conn.close()
    return row[0] if row and row[0] is not None else 0


def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    try:
        input_date = datetime.strptime(input_date_str, "%Y-%m-%d")
    except ValueError:
        input_date = datetime.now()

    if quantity < 100:
        days = 3
    elif quantity < 500:
        days = 7
    else:
        days = 14

    delivery_date = input_date + timedelta(days=days)
    return delivery_date.strftime("%Y-%m-%d")


def get_cash_balance(as_of_date: Union[str, datetime], db_path: str | Path | None = None) -> float:
    date_str = as_of_date.strftime("%Y-%m-%d") if isinstance(as_of_date, datetime) else as_of_date
    conn = _connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT SUM(CASE
            WHEN transaction_type IN ('initial', 'sale') THEN price
            WHEN transaction_type = 'purchase' THEN -price
            ELSE 0
        END) as cash_balance
        FROM transactions
        WHERE date <= ?
          AND item_name = 'CASH' OR transaction_type IN ('sale', 'purchase')
        """,
        (date_str,),
    )
    row = cur.fetchone()
    conn.close()
    return row[0] if row and row[0] is not None else 0.0


def generate_financial_report(as_of_date: Union[str, datetime], db_path: str | Path | None = None) -> Dict:
    date_str = as_of_date.strftime("%Y-%m-%d") if isinstance(as_of_date, datetime) else as_of_date
    cash = get_cash_balance(date_str, db_path=db_path)
    inventory = get_all_inventory(date_str, db_path=db_path)

    inventory_value = 0.0
    conn = _connect(db_path)
    cur = conn.cursor()
    for item_name, qty in inventory.items():
        cur.execute("SELECT unit_price FROM products WHERE item_name = ?", (item_name,))
        row = cur.fetchone()
        if row:
            inventory_value += qty * row[0]
    conn.close()

    total_assets = cash + inventory_value

    return {
        "as_of_date": date_str,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": total_assets,
        "inventory_items": len(inventory),
    }


def search_quote_history(
    search_terms: List[str], limit: int = 5, db_path: str | Path | None = None
) -> List[Dict]:
    if not search_terms:
        return []

    conn = _connect(db_path)
    cur = conn.cursor()
    conditions = " OR ".join([f"item_name LIKE '%{term}%'" for term in search_terms])
    query = f"""
        SELECT item_name, quantity, unit_price, total_price, date
        FROM quotes
        WHERE {conditions}
        ORDER BY date DESC
        LIMIT {limit}
    """

    cur.execute(query)
    quotes = [
        {
            "item_name": row[0],
            "quantity": row[1],
            "unit_price": row[2],
            "total_price": row[3],
            "date": row[4],
        }
        for row in cur.fetchall()
    ]
    conn.close()
    return quotes
