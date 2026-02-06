# Workflow Diagram (Mermaid)

```mermaid
flowchart LR
  C[Customer Request] --> O[Orchestrator Agent]

  O --> I[Inventory Agent]
  O --> Q[Quotation Agent]
  O --> S[Sales Agent]
  O --> B[Backoffice Agent]

  I --> T1[check_stock_tool\nget_stock_level()]
  I --> T2[inventory_snapshot_tool\nget_all_inventory()]
  I --> T3[reorder_tool\ncreate_transaction()\nget_supplier_delivery_date()]

  Q --> T4[compute_price_tool\n(unit_price lookup + discounts)]
  Q --> T5[quote_history_tool\nsearch_quote_history()]
  Q --> T6[estimate_delivery_tool\nget_supplier_delivery_date()]
  Q --> T7[cash_balance_tool\nget_cash_balance()]

  S --> T8[can_fulfill_tool\nget_stock_level()]
  S --> T9[capture_sale_tool\ncreate_transaction()]

  B --> T10[financial_report_tool\ngenerate_financial_report()]

  O --> R[Customer Response\nItemized quote + rationale\nSALES_DATA JSON]
```
