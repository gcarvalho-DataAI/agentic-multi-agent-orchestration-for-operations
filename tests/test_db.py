from pathlib import Path

from beavers_choice.db import init_database, get_cash_balance


def test_init_database_creates_cash(tmp_path: Path):
    db_path = tmp_path / "test.db"
    init_database(db_path)

    balance = get_cash_balance("2023-01-02", db_path=db_path)
    assert balance > 0
