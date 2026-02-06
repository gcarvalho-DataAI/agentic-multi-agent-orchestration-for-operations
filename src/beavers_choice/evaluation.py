from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Dict, List

from .agents.definitions import build_orchestrator
from .db import init_database
from .services.business import tool_capture_sale
from .services.llm import build_model
from .utils import current_date_str


SALES_DATA_PATTERN = re.compile(r"SALES_DATA:\s*(\[.*?\])", re.DOTALL)


def extract_sales_data(response_text: str) -> List[Dict]:
    match = SALES_DATA_PATTERN.search(response_text)
    if not match:
        return []
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return []


def process_quote_requests(
    csv_path: str | Path,
    output_path: str | Path,
    db_path: str | Path | None = None,
) -> None:
    init_database(db_path)
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        requests = list(reader)

    model = build_model()
    orchestrator_agent = build_orchestrator(model)

    results = []
    for idx, row in enumerate(requests, start=1):
        request_text = row["request"]
        try:
            result = orchestrator_agent.run(request_text)
            response = str(result)

            sales_data = extract_sales_data(response)
            for sale in sales_data:
                try:
                    tool_capture_sale(
                        item_name=sale["item_name"],
                        quantity=sale["quantity"],
                        total_price=sale["total_price"],
                        date=current_date_str(),
                        db_path=db_path,
                    )
                except Exception:
                    pass

            results.append(
                {
                    "request_id": idx,
                    "request": request_text,
                    "response": response,
                    "sales_recorded": len(sales_data),
                }
            )
        except Exception as exc:
            results.append(
                {
                    "request_id": idx,
                    "request": request_text,
                    "response": f"ERROR: {exc}",
                    "sales_recorded": 0,
                }
            )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["request_id", "request", "response", "sales_recorded"]
        )
        writer.writeheader()
        writer.writerows(results)
