from __future__ import annotations

import sqlite3

from smolagents import tool

from ..config import resolve_db_path
from ..db import (
    create_transaction,
    generate_financial_report,
    get_cash_balance,
    get_supplier_delivery_date,
    search_quote_history,
)
from ..services.business import (
    tool_check_stock,
    tool_inventory_snapshot,
    tool_compute_price,
    tool_capture_sale,
)


@tool
def check_stock_tool(item_name: str, as_of_date: str) -> str:
    """
    Check current stock level for a specific item.

    Args:
        item_name: Name of the product to check
        as_of_date: Date in YYYY-MM-DD format
    """
    stock = tool_check_stock(item_name, as_of_date, db_path=None)
    return f"Stock level for '{item_name}': {stock} units"


@tool
def inventory_snapshot_tool(as_of_date: str) -> str:
    """
    Get a summarized inventory snapshot for a date.

    Args:
        as_of_date: Date in YYYY-MM-DD format
    """
    inventory = tool_inventory_snapshot(as_of_date, db_path=None)
    if not inventory:
        return "No inventory available"

    summary = f"Inventory snapshot ({as_of_date}):\n"
    for item, qty in list(inventory.items())[:10]:
        summary += f"- {item}: {qty} units\n"
    return summary


@tool
def reorder_tool(item_name: str, quantity: int, as_of_date: str) -> str:
    """
    Create a purchase order to restock an item.

    Args:
        item_name: Product name
        quantity: Quantity to order
        as_of_date: Date in YYYY-MM-DD format
    """
    path = resolve_db_path(None)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT unit_price FROM products WHERE item_name = ?", (item_name,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return f"Error: Product '{item_name}' not found"

    unit_price = row[0]
    total_cost = unit_price * quantity

    transaction_id = create_transaction(
        item_name, "purchase", quantity, total_cost, as_of_date, db_path=path
    )
    delivery_date = get_supplier_delivery_date(as_of_date, quantity)

    return (
        "Purchase order created (ID: {transaction_id}). {quantity} units of '{item_name}' "
        "ordered. Estimated delivery: {delivery_date}"
    ).format(
        transaction_id=transaction_id,
        quantity=quantity,
        item_name=item_name,
        delivery_date=delivery_date,
    )


@tool
def compute_price_tool(item_name: str, quantity: int) -> str:
    """
    Calculate price with volume discounts.

    Args:
        item_name: Product name
        quantity: Quantity requested
    """
    result = tool_compute_price(item_name, quantity, db_path=None)
    if "error" in result:
        return result["error"]

    discount_pct = result["discount"] * 100
    response = f"Pricing for '{item_name}' (qty: {quantity}):\n"
    response += f"- Unit price: ${result['unit_price']:.2f}\n"
    response += f"- Subtotal: ${result['unit_price'] * quantity:.2f}\n"
    if discount_pct > 0:
        response += f"- Volume discount: {discount_pct:.0f}% off (${result['discount_amount']:.2f})\n"
    response += f"- Total: ${result['total_amount']:.2f}"
    return response


@tool
def quote_history_tool(search_terms: str, limit: int = 5) -> str:
    """
    Search historical quotes.

    Args:
        search_terms: Keywords to search (comma-separated)
        limit: Maximum results to return
    """
    terms = [t.strip() for t in search_terms.split(",")]
    quotes = search_quote_history(terms, limit, db_path=None)
    if not quotes:
        return f"No historical quotes found for: {search_terms}"

    response = f"Historical quotes for '{search_terms}':\n"
    for q in quotes:
        response += (
            f"- {q['item_name']}: {q['quantity']} units @ ${q['unit_price']:.2f} "
            f"(Total: ${q['total_price']:.2f}) on {q['date']}\n"
        )
    return response


@tool
def estimate_delivery_tool(as_of_date: str, quantity: int) -> str:
    """
    Estimate supplier delivery date.

    Args:
        as_of_date: Order date in YYYY-MM-DD format
        quantity: Order quantity
    """
    delivery = get_supplier_delivery_date(as_of_date, quantity)
    return f"Estimated delivery date: {delivery}"


@tool
def cash_balance_tool(as_of_date: str) -> str:
    """
    Get cash balance for a date.

    Args:
        as_of_date: Date in YYYY-MM-DD format
    """
    balance = get_cash_balance(as_of_date, db_path=None)
    return f"Cash balance as of {as_of_date}: ${balance:,.2f}"


@tool
def financial_report_tool(as_of_date: str) -> str:
    """
    Generate a financial report for a date.

    Args:
        as_of_date: Date in YYYY-MM-DD format
    """
    report = generate_financial_report(as_of_date, db_path=None)
    response = f"Financial Report ({report['as_of_date']}):\n"
    response += f"- Cash Balance: ${report['cash_balance']:,.2f}\n"
    response += f"- Inventory Value: ${report['inventory_value']:,.2f}\n"
    response += f"- Total Assets: ${report['total_assets']:,.2f}\n"
    response += f"- Inventory Items: {report['inventory_items']}"
    return response


@tool
def can_fulfill_tool(item_name: str, quantity: int, as_of_date: str) -> str:
    """
    Check if an order can be fulfilled.

    Args:
        item_name: Product name
        quantity: Requested quantity
        as_of_date: Date in YYYY-MM-DD format
    """
    stock = tool_check_stock(item_name, as_of_date, db_path=None)
    if stock >= quantity:
        return (
            f"[OK] Order can be fulfilled. Stock: {stock} units, Requested: {quantity} units"
        )
    return (
        f"[INSUFFICIENT] Insufficient stock. Available: {stock} units, Requested: {quantity} units"
    )


@tool
def capture_sale_tool(item_name: str, quantity: int, total_price: float, date: str) -> str:
    """
    Record a sale transaction.

    Args:
        item_name: Product sold
        quantity: Quantity sold
        total_price: Total sale amount
        date: Sale date in YYYY-MM-DD format
    """
    transaction_id = tool_capture_sale(item_name, quantity, total_price, date, db_path=None)
    return f"Sale recorded successfully. Transaction ID: {transaction_id}"
