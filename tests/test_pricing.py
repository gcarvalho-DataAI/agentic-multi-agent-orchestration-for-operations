from pathlib import Path

from beavers_choice.db import init_database
from beavers_choice.services.business import tool_compute_price


def test_tool_compute_price_applies_discount(tmp_path: Path):
    db_path = tmp_path / "test.db"
    init_database(db_path)

    result = tool_compute_price("A4 paper", 500, db_path=db_path)
    assert result["discount"] == 0.10
    assert result["total_amount"] < result["unit_price"] * 500
