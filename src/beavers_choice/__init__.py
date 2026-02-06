"""Beaver's Choice Paper Company multi-agent system."""

from .db import (
    init_database,
    create_transaction,
    get_all_inventory,
    get_stock_level,
    get_supplier_delivery_date,
    get_cash_balance,
    generate_financial_report,
    search_quote_history,
)
__all__ = [
    "init_database",
    "create_transaction",
    "get_all_inventory",
    "get_stock_level",
    "get_supplier_delivery_date",
    "get_cash_balance",
    "generate_financial_report",
    "search_quote_history",
]
