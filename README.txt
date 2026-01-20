================================================================================
MUNDER DIFFLIN PAPER COMPANY - MULTI-AGENT SYSTEM ARCHITECTURE
================================================================================

SYSTEM OVERVIEW
================================================================================
A sophisticated multi-agent order processing and financial reporting system that
handles customer orders, inventory management, quotations, transactions, and
financial reporting for a paper supply company.

The system uses the smolagents framework with a mix of CodeAgent (for complex
logic with loops and calculations) and ToolCallingAgent (for simpler tool
dispatch) architectures.


AGENT ARCHITECTURE
================================================================================

1. ORCHESTRATOR AGENT
   ├─ Type: ToolCallingAgent
   ├─ Primary Role: Central coordinator for all workflows
   ├─ Responsibilities:
   │  ├─ Classify incoming requests (customer order vs employee report)
   │  ├─ Route requests to appropriate workflow
   │  ├─ Orchestrate multi-phase order processing
   │  ├─ Manage agent communication and data flow
   │  └─ Generate final customer responses
   ├─ Sub-agents Managed:
   │  ├─ InventoryManagerAgent
   │  ├─ TransactionAgent
   │  ├─ QuotationAgent
   │  └─ ReportAgent
   └─ Tools: None (directly coordinates other agents)

2. INVENTORY MANAGER AGENT
   ├─ Type: CodeAgent (handles complex conditional logic and calculations)
   ├─ Primary Role: Stock availability and reorder management
   ├─ Responsibilities:
   │  ├─ Identify items from customer requests (fuzzy matching)
   │  ├─ Check current stock levels
   │  ├─ Calculate stock shortages
   │  ├─ Validate delivery timeline feasibility
   │  ├─ Determine reorder requirements
   │  └─ Monitor minimum stock level thresholds
   ├─ Tools Used:
   │  ├─ find_matching_items
   │  ├─ check_stock
   │  ├─ get_item_information
   │  └─ check_reorder_delivery_date
   └─ Configuration:
      ├─ planning_interval: 3
      ├─ max_steps: 20
      └─ verbosity_level: 2

3. QUOTATION AGENT
   ├─ Type: CodeAgent (handles complex pricing calculations)
   ├─ Primary Role: Price calculation and discount application
   ├─ Responsibilities:
   │  ├─ Validate item data completeness
   │  ├─ Calculate total order size
   │  ├─ Classify order size (small/medium/large)
   │  ├─ Search historical quotes for discount patterns
   │  ├─ Apply appropriate bulk discounts
   │  └─ Generate itemized quotes with final pricing
   ├─ Tools Used:
   │  ├─ get_relevant_quote_history
   │  └─ generate_quote
   └─ Configuration:
      ├─ planning_interval: 5
      └─ verbosity_level: 2

4. TRANSACTION AGENT
   ├─ Type: CodeAgent (handles transaction validation and processing)
   ├─ Primary Role: Financial transaction execution
   ├─ Responsibilities:
   │  ├─ Validate transaction data (required fields)
   │  ├─ Check cash balance for stock orders
   │  ├─ Execute approved transactions
   │  ├─ Record sales and stock orders in database
   │  └─ Handle transaction failures gracefully
   ├─ Tools Used:
   │  └─ process_order_transaction
   ├─ Transaction Types:
   │  ├─ "sales" - Customer purchases (adds cash, reduces inventory)
   │  └─ "stock_orders" - Supplier purchases (reduces cash, adds inventory)
   └─ Configuration:
      ├─ planning_interval: 2
      └─ verbosity_level: 2

5. REPORT AGENT
   ├─ Type: ToolCallingAgent (simple tool dispatch)
   ├─ Primary Role: Financial reporting and analysis
   ├─ Responsibilities:
   │  ├─ Generate comprehensive financial reports
   │  ├─ Calculate cash balances
   │  ├─ Assess inventory values
   │  └─ Analyze sales performance
   ├─ Tools Used:
   │  └─ create_financial_report
   └─ Use Case: Employee requests for business analytics


TOOL CATALOG
================================================================================

INVENTORY MANAGEMENT TOOLS
--------------------------------------------------------------------------------

1. find_matching_items
   ├─ Purpose: Match customer product descriptions to catalog items
   ├─ Input: search_query (string) - Customer's item description
   ├─ Output: List of matching item names, ranked by relevance
   ├─ Algorithm:
   │  ├─ Normalize search query (remove parentheticals, filler words)
   │  ├─ Score items: 100 (exact match), 50+ (all keywords), 10+ (partial)
   │  └─ Return sorted results
   └─ Helper Functions: SQL query to inventory table

2. check_stock
   ├─ Purpose: Retrieve current stock levels
   ├─ Input:
   │  ├─ item_name (string) - Specific item or empty for all
   │  └─ as_of_date (YYYY-MM-DD) - Date for stock calculation
   ├─ Output:
   │  ├─ Single item: {"item_name": str, "current_stock": int}
   │  └─ All items: {item1: stock1, item2: stock2, ...}
   └─ Helper Functions:
      ├─ get_stock_level()
      └─ get_all_inventory()

3. get_item_information
   ├─ Purpose: Retrieve comprehensive item details
   ├─ Input: item_name (string)
   ├─ Output: {item_name, category, unit_price, current_stock, min_stock_level}
   └─ Helper Functions:
      ├─ SQL query to inventory table
      └─ get_stock_level()

4. check_reorder_delivery_date
   ├─ Purpose: Calculate supplier delivery ETA
   ├─ Input:
   │  ├─ quantity (int) - Units to order
   │  └─ order_date (YYYY-MM-DD)
   ├─ Output: Estimated delivery date (YYYY-MM-DD)
   ├─ Lead Time Logic:
   │  ├─ ≤ 10 units: same day
   │  ├─ 11-100 units: +1 day
   │  ├─ 101-1000 units: +4 days
   │  └─ > 1000 units: +7 days
   └─ Helper Functions: get_supplier_delivery_date()


QUOTATION TOOLS
--------------------------------------------------------------------------------

5. get_relevant_quote_history
   ├─ Purpose: Search historical quotes for discount patterns
   ├─ Input: search_terms (list) - Keywords like ["wedding", "large"]
   ├─ Output: List of matching quote records with:
   │  ├─ original_request, total_amount, quote_explanation
   │  ├─ job_type, order_size, event_type
   │  └─ order_date
   └─ Helper Functions: search_quote_history()

6. generate_quote
   ├─ Purpose: Calculate final price with discount
   ├─ Input:
   │  ├─ item_name (string)
   │  ├─ quantity (int)
   │  ├─ unit_price (float)
   │  └─ discount (0-100) - Percentage
   ├─ Output:
   │  ├─ item_name, quantity
   │  ├─ total_price (original), new_total_price (discounted)
   │  ├─ unit_price (original), new_unit_price (discounted)
   │  ├─ discount, rounded (boolean)
   └─ Helper Functions: Mathematical calculations


TRANSACTION TOOLS
--------------------------------------------------------------------------------

7. process_order_transaction
   ├─ Purpose: Execute validated financial transactions
   ├─ Input:
   │  ├─ transaction_type ("sales" | "stock_orders")
   │  ├─ item_name (string)
   │  ├─ quantity (int)
   │  ├─ price (float) - Total transaction amount
   │  └─ date (YYYY-MM-DD, optional - defaults to today)
   ├─ Validation:
   │  ├─ Transaction type must be valid
   │  ├─ Quantity > 0
   │  ├─ Price > 0
   │  └─ For stock_orders: Cash balance ≥ price
   ├─ Output:
   │  ├─ Success: {"transaction_id": int}
   │  └─ Error: {"error": str}
   └─ Helper Functions:
      ├─ create_transaction()
      └─ get_cash_balance()


REPORTING TOOLS
--------------------------------------------------------------------------------

8. create_financial_report
   ├─ Purpose: Generate comprehensive financial analysis
   ├─ Input: as_of_date (YYYY-MM-DD, optional - defaults to today)
   ├─ Output:
   │  ├─ as_of_date, cash_balance, inventory_value, total_assets
   │  ├─ inventory_summary (list of items with stock levels)
   │  └─ top_selling_products (sales performance analysis)
   └─ Helper Functions: generate_financial_report()
      ├─ get_cash_balance()
      ├─ calculate_inventory_value()
      └─ get_top_selling_products()


HELPER FUNCTIONS
================================================================================
These are internal Python functions (not agent tools) that support tool
implementations:

DATABASE OPERATIONS
├─ create_transaction() - Record transactions in database
├─ get_stock_level() - Calculate item stock from transaction history
├─ get_all_inventory() - Get full inventory snapshot
├─ get_cash_balance() - Calculate available cash
├─ search_quote_history() - Query historical quotes
└─ generate_financial_report() - Comprehensive financial analysis

BUSINESS LOGIC
├─ get_supplier_delivery_date() - Calculate delivery ETA based on quantity
├─ calculate_inventory_value() - Sum total inventory worth
└─ get_top_selling_products() - Analyze sales patterns


WORKFLOW DIAGRAMS
================================================================================

═══════════════════════════════════════════════════════════════════════════
WORKFLOW 1: EMPLOYEE REPORT REQUEST
═══════════════════════════════════════════════════════════════════════════

User Request → Orchestrator
                    ↓
            [Classify: Report Request]
                    ↓
              Report Agent
                    ↓
        create_financial_report tool
                    ↓
           Helper Functions:
           • get_cash_balance()
           • calculate_inventory_value()
           • get_top_selling_products()
                    ↓
             Financial Report


═══════════════════════════════════════════════════════════════════════════
WORKFLOW 2: CUSTOMER ORDER REQUEST (6 PHASES)
═══════════════════════════════════════════════════════════════════════════

User Request → Orchestrator
                    ↓
        [Classify: Customer Order]
                    ↓
┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 1: INVENTORY ANALYSIS                                              │
└──────────────────────────────────────────────────────────────────────────┘
                    ↓
         Inventory Manager Agent
                    ↓
        ┌───────────┴───────────┐
        ↓                       ↓
  find_matching_items     check_stock
        ↓                       ↓
  get_item_information   check_reorder_delivery_date
        ↓
    Decision Logic:

    IF stock_level ≥ requested_quantity:
        → Status: "available"

    ELSE IF can_reorder_in_time:
        → Status: "available_with_reorder"
        → Set reorder_details {reorder_amount, reorder_delivery_date}

    ELSE:
        → Status: "not_available"

    THEN:

    IF (stock_level - requested_quantity) < min_stock_level:
        → fulfillment_required = True
        → Calculate reorder_amount = (min_stock_level - new_stock) * 1.2
        → Get reorder_delivery_date
        ↓
 Inventory Summary
        ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 2: CUSTOMER REORDERS                                               │
└──────────────────────────────────────────────────────────────────────────┘
        ↓
    [Filter items: availability_status == "available_with_reorder"]
        ↓
    Transaction Agent
        ↓
    process_order_transaction
        ├─ transaction_type: "stock_orders"
        ├─ quantity: reorder_details.reorder_amount
        └─ Validate cash balance
        ↓
Customer Reorder Results
        ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 3: GENERATE QUOTATION                                              │
└──────────────────────────────────────────────────────────────────────────┘
        ↓
    [Collect items for quote:]
    • Items with availability_status == "available"
    • Items from successful reorder transactions
        ↓
    Quotation Agent
        ↓
    ┌────────────┴────────────┐
    ↓                         ↓
get_relevant_quote_history  generate_quote
    ↓
    Calculate Order Size:
    • Small (≤999): 0% discount
    • Medium (1000-4999): 5% discount
    • Large (>4999): 10% discount

    (Or use historical discount if matching job/event found)
        ↓
 Quotation Summary
        ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 4: PROCESS SALES                                                   │
└──────────────────────────────────────────────────────────────────────────┘
        ↓
    [Filter items: quotation_status == "success"]
        ↓
    Transaction Agent
        ↓
    process_order_transaction
        ├─ transaction_type: "sales"
        ├─ unit_price: new_unit_price (discounted)
        └─ Records revenue
        ↓
   Sales Results
        ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 5: MIN STOCK REPLENISHMENT                                         │
└──────────────────────────────────────────────────────────────────────────┘
        ↓
    [Filter items: fulfillment_required == True]
        ↓
    Transaction Agent
        ↓
    process_order_transaction
        ├─ transaction_type: "stock_orders"
        ├─ quantity: min_stock_check.reorder_amount
        └─ Maintain minimum stock levels
        ↓
 Replenishment Results
        ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ PHASE 6: GENERATE CUSTOMER RESPONSE                                      │
└──────────────────────────────────────────────────────────────────────────┘
        ↓
    Orchestrator builds response:

    1. Greeting (order size-aware)
       "Thank you for your [large] order."

    2. Item list with final prices
       "We have calculated the costs for {qty} of {item} at ${price}..."

    3. Discount notice (if applicable)
       "We are pleased to offer a {X}% discount."

    4. Rounding notice (if applicable)
       "We have rounded the total to ${amount}."

    5. Error/rejection notices (if any)
       "Sorry, we were unable to process your order for..."

    6. Professional closing
       "We look forward to serving you."
        ↓
   Customer Response


DECISION POINTS & CONDITIONAL LOGIC
================================================================================

INVENTORY AVAILABILITY DECISION TREE
────────────────────────────────────────────────────────────────────────────
                    Check Stock
                        ↓
        ┌───────────────┴───────────────┐
        ↓                               ↓
    Stock ≥ Requested           Stock < Requested
        ↓                               ↓
   Status: "available"      Get Reorder Delivery Date
                                        ↓
                        ┌───────────────┴───────────────┐
                        ↓                               ↓
            Delivery ≤ Customer Deadline    Delivery > Customer Deadline
                        ↓                               ↓
        Status: "available_with_reorder"    Status: "not_available"
            Set reorder_details


MIN STOCK LEVEL DECISION TREE
────────────────────────────────────────────────────────────────────────────
            After allocating to customer order:
            New Stock = Current Stock - Requested Qty
                        ↓
        ┌───────────────┴───────────────┐
        ↓                               ↓
    New Stock < Min Level        New Stock ≥ Min Level
        ↓                               ↓
  fulfillment_required = True   fulfillment_required = False
        ↓
  Calculate reorder_amount:
  (min_stock_level - new_stock) × 1.2 (20% buffer)
        ↓
  Get reorder_delivery_date
  Store in min_stock_check


ORDER SIZE CLASSIFICATION
────────────────────────────────────────────────────────────────────────────
    Total Quantity = Sum(all item quantities)
                        ↓
        ┌───────────────┼───────────────┐
        ↓               ↓               ↓
    ≤ 999         1,000-4,999       > 4,999
        ↓               ↓               ↓
    "small"        "medium"         "large"
     0% disc.        5% disc.        10% disc.
                        ↓
            (Unless historical match found)


TRANSACTION VALIDATION
────────────────────────────────────────────────────────────────────────────
    Validate Required Fields:
    • item_name exists
    • quantity > 0
    • unit_price > 0
    • date_of_request exists
                ↓
        ┌───────┴───────┐
        ↓               ↓
    All Valid       Any Invalid
        ↓               ↓
    IF stock_orders: Reject immediately
    Check balance    transaction_status = "rejected"
        ↓
    ┌───┴───┐
    ↓       ↓
Balance ≥  Balance <
 Price     Price
    ↓       ↓
 Execute   Reject
transaction


DATA FLOW & STRUCTURED OUTPUTS
================================================================================

INVENTORY SUMMARY STRUCTURE
────────────────────────────────────────────────────────────────────────────
{
  "inventory_management_summary": {
    "items": [
      {
        "item_name": "A4 paper",
        "unit_price": 0.05,
        "quantity_requested": 500,
        "stock_level_before": 350,
        "stock_level_after": -150,
        "availability_status": "available_with_reorder",
        "reorder_details": {
          "reorder_amount": 150,
          "reorder_delivery_date": "2025-01-22"
        },
        "fulfillment_required": true,
        "min_stock_check": {
          "reorder_amount": 240,
          "reorder_delivery_date": "2025-01-23",
          "min_stock_level": 100
        }
      }
    ],
    "delivery_date": "2025-01-25",
    "date_of_request": "2025-01-20"
  },
  "detailed_decisions": [...]
}


QUOTATION SUMMARY STRUCTURE
────────────────────────────────────────────────────────────────────────────
{
  "quotation_summary": {
    "items": [
      {
        "item_name": "A4 paper",
        "unit_price": 0.05,
        "new_unit_price": 0.045,
        "total_price": 25.00,
        "new_total_price": 22.50,
        "quantity": 500,
        "quotation_status": "success"
      }
    ],
    "delivery_date": "2025-01-25",
    "date_of_request": "2025-01-20",
    "total_price": 25.00,
    "new_total_price": 22.50,
    "discount_percentage": 0.10,
    "rounded": false,
    "order_size_type": "small"
  },
  "detailed_decisions": [...]
}


TRANSACTION SUMMARY STRUCTURE
────────────────────────────────────────────────────────────────────────────
{
  "transaction_summary": {
    "items": [
      {
        "item_name": "A4 paper",
        "unit_price": 0.045,
        "quantity": 500,
        "transaction_status": "success",
        "transaction_id": 42,
        "transaction_type": "sales"
      }
    ],
    "delivery_date": "2025-01-25",
    "date_of_request": "2025-01-20",
    "total_processed": 1,
    "total_rejected": 0
  },
  "detailed_decisions": [...]
}


KEY DESIGN PATTERNS
================================================================================

1. AGENT SELECTION STRATEGY
   ├─ CodeAgent: Used when workflow requires:
   │  ├─ Complex conditional logic (if/else chains)
   │  ├─ Loops and iterations
   │  ├─ Mathematical calculations
   │  └─ Multi-step reasoning with intermediate variables
   └─ ToolCallingAgent: Used for:
      └─ Simple tool dispatch without complex logic

2. ERROR HANDLING PHILOSOPHY
   ├─ Graceful Degradation: Process valid items even if some fail
   ├─ Explicit Rejection: Mark items as "rejected" with clear reasons
   ├─ Never Invent Data: Reject rather than guess missing values
   └─ Comprehensive Logging: Track all decision points with print()

3. DATA VALIDATION LAYERS
   ├─ Layer 1: Agent-level validation (required fields)
   ├─ Layer 2: Tool-level validation (data types, ranges)
   └─ Layer 3: Database constraints (transaction integrity)

4. SEPARATION OF CONCERNS
   ├─ Agents: Business logic and decision-making
   ├─ Tools: Data access and operations
   └─ Helper Functions: Low-level implementation details

5. CONTEXT PRESERVATION
   ├─ All dates passed through workflow (no assumptions)
   ├─ Original request metadata preserved
   └─ Structured JSON for agent-to-agent communication


CRITICAL IMPLEMENTATION NOTES
================================================================================

1. PARSING AGENT RESPONSES
   ├─ CodeAgent returns Python dict format (single quotes)
   ├─ Use ast.literal_eval() as fallback to json.loads()
   └─ Always validate structure before using data

2. TOOL REGISTRATION
   ├─ Tools must be properly registered with @tool decorator
   ├─ Type hints required for reliable agent behavior
   └─ Clear docstrings essential for agent understanding

3. ORCHESTRATOR PATTERN
   ├─ Orchestrator does NOT use self.run() for sub-agents
   ├─ Instead: Direct method calls to preserve context
   └─ Orchestrator manages data flow between agents

4. FINANCIAL INTEGRITY
   ├─ All stock_orders validate cash balance before execution
   ├─ Transactions are atomic (all succeed or all fail per item)
   └─ Database maintains referential integrity

5. CUSTOMER EXPERIENCE
   ├─ Responses are friendly and professional
   ├─ Errors explained clearly without technical jargon
   └─ Successful items processed even if others fail


TESTING SCENARIOS
================================================================================
The system is designed to handle:

├─ Simple orders (single item, small quantity)
├─ Bulk orders (multiple items, large quantities)
├─ Mixed availability (some in stock, some requiring reorder)
├─ Insufficient stock scenarios
├─ Delivery deadline constraints
├─ Historical discount matching
├─ Cash balance limitations
├─ Minimum stock level triggers
└─ Financial report requests


SYSTEM PERFORMANCE CHARACTERISTICS
================================================================================

├─ Planning Intervals:
│  ├─ Inventory Agent: 3 steps (multi-phase analysis)
│  ├─ Quotation Agent: 5 steps (historical search + calculations)
│  └─ Transaction Agent: 2 steps (validation + execution)
│
├─ Max Steps: 20 (Inventory Agent only, for complex orders)
│
├─ Verbosity: Level 2 (detailed reasoning visible for debugging)
│
└─ Typical Processing Flow:
   ├─ Simple order: ~6 agent calls
   └─ Complex order with reorders: ~12+ agent calls


END OF DOCUMENTATION
================================================================================