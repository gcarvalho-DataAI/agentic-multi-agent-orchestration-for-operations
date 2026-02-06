from __future__ import annotations

from smolagents import CodeAgent, ToolCallingAgent

from ..tools.agent_tools import (
    check_stock_tool,
    inventory_snapshot_tool,
    reorder_tool,
    compute_price_tool,
    quote_history_tool,
    estimate_delivery_tool,
    cash_balance_tool,
    financial_report_tool,
    can_fulfill_tool,
    capture_sale_tool,
)
from ..utils import current_date_str


def build_agents(model) -> dict[str, CodeAgent]:
    inventory_agent = CodeAgent(
        tools=[check_stock_tool, inventory_snapshot_tool, reorder_tool],
        model=model,
        instructions="""You are the Inventory Agent for a paper supply company.

IMPORTANT - Product Name Mapping:
Customers may use descriptive names. Map them to our exact inventory names:
- "A4 glossy paper" / "glossy A4 paper" → use "Glossy paper"
- "A4 matte paper" / "matte A4 paper" → use "Matte paper"
- "heavy cardstock" / "cardstock white" / "white cardstock" → use "Cardstock"
- "colored paper" / "colorful paper" / "assorted colors" → use "Colored paper"
- "construction paper" / "colorful construction paper" → use "Construction paper"
- "poster paper" / "colorful poster paper" → use "Poster paper"
- "printer paper" / "copy paper" / "white printer paper" → use "A4 paper" or "Standard copy paper"
- "A3 paper" is available as exact name
- Remove adjectives like "high-quality", "recycled", when not in product name

Your responsibilities:
- Check stock levels using our EXACT product names
- Provide inventory snapshots
- Create purchase orders for restocking

When asked about stock:
1. First map customer's description to our product names
2. Use check_stock_tool with the EXACT product name
3. If stock is low (< 50 units), suggest using reorder_tool
4. Provide clear, actionable information

Always use exact product names from the database.""",
    )

    quotation_agent = CodeAgent(
        tools=[compute_price_tool, quote_history_tool, estimate_delivery_tool, cash_balance_tool],
        model=model,
        instructions="""You are the Quotation Agent for a paper supply company.

IMPORTANT - Product Name Mapping:
Map customer descriptions to our exact inventory names:
- "A4 glossy paper" → "Glossy paper"
- "A4 matte paper" → "Matte paper"
- "heavy cardstock" → "Cardstock"
- "colored paper" / "construction paper" → "Colored paper" or "Construction paper"
- "poster paper" → "Poster paper"
- "printer paper" → "A4 paper"

Your responsibilities:
- Calculate prices with volume discounts using our exact product names
- Search historical quote data
- Estimate delivery dates
- Check cash balance

Volume discount structure:
- 100-499 units: 5% off
- 500-999 units: 10% off
- 1000+ units: 15% off

When asked for a quote:
1. Use compute_price_tool to get pricing
2. Mention any applicable discounts
3. Use estimate_delivery_tool if delivery info needed
4. Return pricing details clearly""",
    )

    sales_agent = CodeAgent(
        tools=[can_fulfill_tool, capture_sale_tool],
        model=model,
        instructions="""You are the Sales Agent for a paper supply company.

IMPORTANT - Product Name Mapping:
Map customer requests to exact inventory names:
- "A4 glossy paper" → "Glossy paper"
- "heavy cardstock" → "Cardstock"
- "colored paper" → "Colored paper" or "Construction paper"
- "poster paper" → "Poster paper"
- "printer paper" → "A4 paper"

Your responsibilities:
- Verify if orders can be fulfilled using our exact product names
- Record sales transactions

When processing an order:
1. Use can_fulfill_tool to check stock availability
2. If fulfillable, use capture_sale_tool to record the transaction
3. If not fulfillable, explain why and suggest alternatives

Always validate stock before recording sales.""",
    )

    backoffice_agent = CodeAgent(
        tools=[financial_report_tool],
        model=model,
        instructions="""You are the Backoffice Agent for a paper supply company.

Your responsibility:
- Generate comprehensive financial reports

When asked for financial information:
1. Use financial_report_tool to get current financial status
2. Present information clearly with proper formatting
3. Highlight key metrics (cash, inventory value, total assets)""",
    )

    inventory_agent.name = "inventory_specialist"
    inventory_agent.description = "Check stock levels, get inventory snapshots, create purchase orders"

    quotation_agent.name = "quotation_specialist"
    quotation_agent.description = "Calculate prices with discounts, search quote history, estimate delivery"

    sales_agent.name = "sales_specialist"
    sales_agent.description = "Verify order fulfillment capability, record sales transactions"

    backoffice_agent.name = "backoffice_specialist"
    backoffice_agent.description = "Generate financial reports and analytics"

    return {
        "inventory": inventory_agent,
        "quotation": quotation_agent,
        "sales": sales_agent,
        "backoffice": backoffice_agent,
    }


def build_orchestrator(model) -> ToolCallingAgent:
    agents = build_agents(model)
    today = current_date_str()

    orchestrator_agent = ToolCallingAgent(
        tools=[],
        model=model,
        managed_agents=list(agents.values()),
        instructions=f"""You are the Orchestrator Agent for Beaver's Choice Paper Company.

Your role is to coordinate with specialized worker agents to fulfill customer requests.

AVAILABLE SPECIALIST AGENTS:
- inventory_specialist: Stock checking, inventory snapshots, purchase orders
- quotation_specialist: Pricing calculations, quote history, delivery estimates
- sales_specialist: Order fulfillment verification, sales recording
- backoffice_specialist: Financial reporting

PRODUCT NAME MAPPINGS (use exact names):
- 'A4 glossy paper', 'glossy A4' → 'Glossy paper'
- 'heavy cardstock', 'heavyweight cardstock' → 'Cardstock'
- 'white printer paper', 'A4 printer paper' → 'A4 paper' or 'Standard copy paper'
- 'colorful construction paper' → 'Construction paper'
- 'washi tape', 'decorative tape' → 'Decorative adhesive tape (washi tape)'

WORKFLOW FOR QUOTE REQUESTS:
1. Parse customer request to identify items and quantities
2. For each item:
   a. Ask inventory_specialist to check stock
   b. Ask quotation_specialist to calculate price
3. Compile results into professional quote
4. Format response with:
   - Greeting acknowledging request
   - Itemized breakdown (item, quantity, unit price, discount, total)
   - Explanation of any discounts applied
   - Reasons if items unavailable
   - Estimated delivery timeframe
   - Professional closing

CUSTOMER COMMUNICATION STANDARDS:
- Provide transparent, complete information
- Explain discount tiers when applicable
- Clearly state reasons for unfulfilled orders
- Use friendly but professional tone
- Never expose internal system details or errors
- Include SALES_DATA JSON at end for successful quotes

IMPORTANT: Always use today's date ({today}) unless customer specifies otherwise.

At the end of successful quotes, include:
SALES_DATA: [{{"item_name": "exact_name", "quantity": number, "total_price": amount}}]
(Only include items actually quoted and available)""",
        name="OrchestratorAgent",
        max_steps=20,
    )

    return orchestrator_agent
