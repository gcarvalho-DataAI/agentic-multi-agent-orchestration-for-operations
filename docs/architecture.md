# Architecture

## Agents

- **Orchestrator Agent**: Coordinates the workflow, delegates to specialists, composes final customer response.
- **Inventory Agent**: Checks stock levels, provides inventory snapshots, triggers reorders.
- **Quotation Agent**: Computes prices with volume discounts, searches quote history, estimates delivery.
- **Sales Agent**: Verifies fulfillment and records sales transactions.
- **Backoffice Agent**: Generates financial reports.

## Data Flow

1. Customer request enters the orchestrator.
2. Orchestrator delegates stock checks and pricing.
3. Results are merged into an itemized quote.
4. Successful quotes emit `SALES_DATA` used to record sales.

## Tools

Tools are defined in `src/beavers_choice/tools/agent_tools.py` and wrap the required helper functions from `src/beavers_choice/db.py`.

## Diagram

See `docs/diagram.md` for a Mermaid workflow diagram aligned with the current codebase.
