import pandas as pd
import numpy as np
import os
import time
import dotenv
import ast
from sqlalchemy.sql import text
from datetime import datetime, timedelta
from typing import Dict, List, Union, Any
from sqlalchemy import create_engine, Engine

# Create an SQLite database
db_engine = create_engine("sqlite:///munder_difflin.db")

# List containing the different kinds of papers 
paper_supplies = [
    # Paper Types (priced per sheet unless specified)
    {"item_name": "A4 paper",                         "category": "paper",        "unit_price": 0.05},
    {"item_name": "Letter-sized paper",              "category": "paper",        "unit_price": 0.06},
    {"item_name": "Cardstock",                        "category": "paper",        "unit_price": 0.15},
    {"item_name": "Colored paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Glossy paper",                     "category": "paper",        "unit_price": 0.20},
    {"item_name": "Matte paper",                      "category": "paper",        "unit_price": 0.18},
    {"item_name": "Recycled paper",                   "category": "paper",        "unit_price": 0.08},
    {"item_name": "Eco-friendly paper",               "category": "paper",        "unit_price": 0.12},
    {"item_name": "Poster paper",                     "category": "paper",        "unit_price": 0.25},
    {"item_name": "Banner paper",                     "category": "paper",        "unit_price": 0.30},
    {"item_name": "Kraft paper",                      "category": "paper",        "unit_price": 0.10},
    {"item_name": "Construction paper",               "category": "paper",        "unit_price": 0.07},
    {"item_name": "Wrapping paper",                   "category": "paper",        "unit_price": 0.15},
    {"item_name": "Glitter paper",                    "category": "paper",        "unit_price": 0.22},
    {"item_name": "Decorative paper",                 "category": "paper",        "unit_price": 0.18},
    {"item_name": "Letterhead paper",                 "category": "paper",        "unit_price": 0.12},
    {"item_name": "Legal-size paper",                 "category": "paper",        "unit_price": 0.08},
    {"item_name": "Crepe paper",                      "category": "paper",        "unit_price": 0.05},
    {"item_name": "Photo paper",                      "category": "paper",        "unit_price": 0.25},
    {"item_name": "Uncoated paper",                   "category": "paper",        "unit_price": 0.06},
    {"item_name": "Butcher paper",                    "category": "paper",        "unit_price": 0.10},
    {"item_name": "Heavyweight paper",                "category": "paper",        "unit_price": 0.20},
    {"item_name": "Standard copy paper",              "category": "paper",        "unit_price": 0.04},
    {"item_name": "Bright-colored paper",             "category": "paper",        "unit_price": 0.12},
    {"item_name": "Patterned paper",                  "category": "paper",        "unit_price": 0.15},

    # Product Types (priced per unit)
    {"item_name": "Paper plates",                     "category": "product",      "unit_price": 0.10},  # per plate
    {"item_name": "Paper cups",                       "category": "product",      "unit_price": 0.08},  # per cup
    {"item_name": "Paper napkins",                    "category": "product",      "unit_price": 0.02},  # per napkin
    {"item_name": "Disposable cups",                  "category": "product",      "unit_price": 0.10},  # per cup
    {"item_name": "Table covers",                     "category": "product",      "unit_price": 1.50},  # per cover
    {"item_name": "Envelopes",                        "category": "product",      "unit_price": 0.05},  # per envelope
    {"item_name": "Sticky notes",                     "category": "product",      "unit_price": 0.03},  # per sheet
    {"item_name": "Notepads",                         "category": "product",      "unit_price": 2.00},  # per pad
    {"item_name": "Invitation cards",                 "category": "product",      "unit_price": 0.50},  # per card
    {"item_name": "Flyers",                           "category": "product",      "unit_price": 0.15},  # per flyer
    {"item_name": "Party streamers",                  "category": "product",      "unit_price": 0.05},  # per roll
    {"item_name": "Decorative adhesive tape (washi tape)", "category": "product", "unit_price": 0.20},  # per roll
    {"item_name": "Paper party bags",                 "category": "product",      "unit_price": 0.25},  # per bag
    {"item_name": "Name tags with lanyards",          "category": "product",      "unit_price": 0.75},  # per tag
    {"item_name": "Presentation folders",             "category": "product",      "unit_price": 0.50},  # per folder

    # Large-format items (priced per unit)
    {"item_name": "Large poster paper (24x36 inches)", "category": "large_format", "unit_price": 1.00},
    {"item_name": "Rolls of banner paper (36-inch width)", "category": "large_format", "unit_price": 2.50},

    # Specialty papers
    {"item_name": "100 lb cover stock",               "category": "specialty",    "unit_price": 0.50},
    {"item_name": "80 lb text paper",                 "category": "specialty",    "unit_price": 0.40},
    {"item_name": "250 gsm cardstock",                "category": "specialty",    "unit_price": 0.30},
    {"item_name": "220 gsm poster paper",             "category": "specialty",    "unit_price": 0.35},
]

# Given below are some utility functions you can use to implement your multi-agent system

def generate_sample_inventory(paper_supplies: list, coverage: float = 0.4, seed: int = 137) -> pd.DataFrame:
    """
    Generate inventory for exactly a specified percentage of items from the full paper supply list.

    This function randomly selects exactly `coverage` × N items from the `paper_supplies` list,
    and assigns each selected item:
    - a random stock quantity between 200 and 800,
    - a minimum stock level between 50 and 150.

    The random seed ensures reproducibility of selection and stock levels.

    Args:
        paper_supplies (list): A list of dictionaries, each representing a paper item with
                               keys 'item_name', 'category', and 'unit_price'.
        coverage (float, optional): Fraction of items to include in the inventory (default is 0.4, or 40%).
        seed (int, optional): Random seed for reproducibility (default is 137).

    Returns:
        pd.DataFrame: A DataFrame with the selected items and assigned inventory values, including:
                      - item_name
                      - category
                      - unit_price
                      - current_stock
                      - min_stock_level
    """
    # Ensure reproducible random output
    np.random.seed(seed)

    # Calculate number of items to include based on coverage
    num_items = int(len(paper_supplies) * coverage)

    # Randomly select item indices without replacement
    selected_indices = np.random.choice(
        range(len(paper_supplies)),
        size=num_items,
        replace=False
    )

    # Extract selected items from paper_supplies list
    selected_items = [paper_supplies[i] for i in selected_indices]

    # Construct inventory records
    inventory = []
    for item in selected_items:
        inventory.append({
            "item_name": item["item_name"],
            "category": item["category"],
            "unit_price": item["unit_price"],
            "current_stock": np.random.randint(200, 800),  # Realistic stock range
            "min_stock_level": np.random.randint(50, 150)  # Reasonable threshold for reordering
        })

    # Return inventory as a pandas DataFrame
    return pd.DataFrame(inventory)

def init_database(db_engine: Engine, seed: int = 137) -> Engine:    
    """
    Set up the Munder Difflin database with all required tables and initial records.

    This function performs the following tasks:
    - Creates the 'transactions' table for logging stock orders and sales
    - Loads customer inquiries from 'quote_requests.csv' into a 'quote_requests' table
    - Loads previous quotes from 'quotes.csv' into a 'quotes' table, extracting useful metadata
    - Generates a random subset of paper inventory using `generate_sample_inventory`
    - Inserts initial financial records including available cash and starting stock levels

    Args:
        db_engine (Engine): A SQLAlchemy engine connected to the SQLite database.
        seed (int, optional): A random seed used to control reproducibility of inventory stock levels.
                              Default is 137.

    Returns:
        Engine: The same SQLAlchemy engine, after initializing all necessary tables and records.

    Raises:
        Exception: If an error occurs during setup, the exception is printed and raised.
    """
    try:
        # ----------------------------
        # 1. Create an empty 'transactions' table schema
        # ----------------------------
        transactions_schema = pd.DataFrame({
            "id": [],
            "item_name": [],
            "transaction_type": [],  # 'stock_orders' or 'sales'
            "units": [],             # Quantity involved
            "price": [],             # Total price for the transaction
            "transaction_date": [],  # ISO-formatted date
        })
        transactions_schema.to_sql("transactions", db_engine, if_exists="replace", index=False)

        # Set a consistent starting date
        initial_date = datetime(2025, 1, 1).isoformat()

        # ----------------------------
        # 2. Load and initialize 'quote_requests' table
        # ----------------------------
        quote_requests_df = pd.read_csv("quote_requests.csv")
        quote_requests_df["id"] = range(1, len(quote_requests_df) + 1)
        quote_requests_df.to_sql("quote_requests", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 3. Load and transform 'quotes' table
        # ----------------------------
        quotes_df = pd.read_csv("quotes.csv")
        quotes_df["request_id"] = range(1, len(quotes_df) + 1)
        quotes_df["order_date"] = initial_date

        # Unpack metadata fields (job_type, order_size, event_type) if present
        if "request_metadata" in quotes_df.columns:
            quotes_df["request_metadata"] = quotes_df["request_metadata"].apply(
                lambda x: ast.literal_eval(x) if isinstance(x, str) else x
            )
            quotes_df["job_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("job_type", ""))
            quotes_df["order_size"] = quotes_df["request_metadata"].apply(lambda x: x.get("order_size", ""))
            quotes_df["event_type"] = quotes_df["request_metadata"].apply(lambda x: x.get("event_type", ""))

        # Retain only relevant columns
        quotes_df = quotes_df[[
            "request_id",
            "total_amount",
            "quote_explanation",
            "order_date",
            "job_type",
            "order_size",
            "event_type"
        ]]
        quotes_df.to_sql("quotes", db_engine, if_exists="replace", index=False)

        # ----------------------------
        # 4. Generate inventory and seed stock
        # ----------------------------
        inventory_df = generate_sample_inventory(paper_supplies, seed=seed)

        # Seed initial transactions
        initial_transactions = []

        # Add a starting cash balance via a dummy sales transaction
        initial_transactions.append({
            "item_name": None,
            "transaction_type": "sales",
            "units": None,
            "price": 50000.0,
            "transaction_date": initial_date,
        })

        # Add one stock order transaction per inventory item
        for _, item in inventory_df.iterrows():
            initial_transactions.append({
                "item_name": item["item_name"],
                "transaction_type": "stock_orders",
                "units": item["current_stock"],
                "price": item["current_stock"] * item["unit_price"],
                "transaction_date": initial_date,
            })

        # Commit transactions to database
        pd.DataFrame(initial_transactions).to_sql("transactions", db_engine, if_exists="append", index=False)

        # Save the inventory reference table
        inventory_df.to_sql("inventory", db_engine, if_exists="replace", index=False)

        return db_engine

    except Exception as e:
        print(f"Error initializing database: {e}")
        raise

def create_transaction(
    item_name: str,
    transaction_type: str,
    quantity: int,
    price: float,
    date: Union[str, datetime],
) -> int:
    """
    This function records a transaction of type 'stock_orders' or 'sales' with a specified
    item name, quantity, total price, and transaction date into the 'transactions' table of the database.

    Args:
        item_name (str): The name of the item involved in the transaction.
        transaction_type (str): Either 'stock_orders' or 'sales'.
        quantity (int): Number of units involved in the transaction.
        price (float): Total price of the transaction.
        date (str or datetime): Date of the transaction in ISO 8601 format.

    Returns:
        int: The ID of the newly inserted transaction.

    Raises:
        ValueError: If `transaction_type` is not 'stock_orders' or 'sales'.
        Exception: For other database or execution errors.
    """
    try:
        # Convert datetime to ISO string if necessary
        date_str = date.isoformat() if isinstance(date, datetime) else date

        # Validate transaction type
        if transaction_type not in {"stock_orders", "sales"}:
            raise ValueError("Transaction type must be 'stock_orders' or 'sales'")

        # Prepare transaction record as a single-row DataFrame
        transaction = pd.DataFrame([{
            "item_name": item_name,
            "transaction_type": transaction_type,
            "units": quantity,
            "price": price,
            "transaction_date": date_str,
        }])

        # Insert the record into the database
        transaction.to_sql("transactions", db_engine, if_exists="append", index=False)

        # Fetch and return the ID of the inserted row
        result = pd.read_sql("SELECT last_insert_rowid() as id", db_engine)
        return int(result.iloc[0]["id"])

    except Exception as e:
        print(f"Error creating transaction: {e}")
        raise

def get_all_inventory(as_of_date: str) -> Dict[str, int]:
    """
    Retrieve a snapshot of available inventory as of a specific date.

    This function calculates the net quantity of each item by summing 
    all stock orders and subtracting all sales up to and including the given date.

    Only items with positive stock are included in the result.

    Args:
        as_of_date (str): ISO-formatted date string (YYYY-MM-DD) representing the inventory cutoff.

    Returns:
        Dict[str, int]: A dictionary mapping item names to their current stock levels.
    """
    # SQL query to compute stock levels per item as of the given date
    query = """
        SELECT
            item_name,
            SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END) as stock
        FROM transactions
        WHERE item_name IS NOT NULL
        AND transaction_date <= :as_of_date
        GROUP BY item_name
        HAVING stock > 0
    """

    # Execute the query with the date parameter
    result = pd.read_sql(query, db_engine, params={"as_of_date": as_of_date})

    # Convert the result into a dictionary {item_name: stock}
    return dict(zip(result["item_name"], result["stock"]))

def get_stock_level(item_name: str, as_of_date: Union[str, datetime]) -> pd.DataFrame:
    """
    Retrieve the stock level of a specific item as of a given date.

    This function calculates the net stock by summing all 'stock_orders' and 
    subtracting all 'sales' transactions for the specified item up to the given date.

    Args:
        item_name (str): The name of the item to look up.
        as_of_date (str or datetime): The cutoff date (inclusive) for calculating stock.

    Returns:
        pd.DataFrame: A single-row DataFrame with columns 'item_name' and 'current_stock'.
    """
    # Convert date to ISO string format if it's a datetime object
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # SQL query to compute net stock level for the item
    stock_query = """
        SELECT
            item_name,
            COALESCE(SUM(CASE
                WHEN transaction_type = 'stock_orders' THEN units
                WHEN transaction_type = 'sales' THEN -units
                ELSE 0
            END), 0) AS current_stock
        FROM transactions
        WHERE item_name = :item_name
        AND transaction_date <= :as_of_date
    """

    # Execute query and return result as a DataFrame
    return pd.read_sql(
        stock_query,
        db_engine,
        params={"item_name": item_name, "as_of_date": as_of_date},
    )

def get_supplier_delivery_date(input_date_str: str, quantity: int) -> str:
    """
    Estimate the supplier delivery date based on the requested order quantity and a starting date.

    Delivery lead time increases with order size:
        - ≤10 units: same day
        - 11–100 units: 1 day
        - 101–1000 units: 4 days
        - >1000 units: 7 days

    Args:
        input_date_str (str): The starting date in ISO format (YYYY-MM-DD).
        quantity (int): The number of units in the order.

    Returns:
        str: Estimated delivery date in ISO format (YYYY-MM-DD).
    """
    # Debug log (comment out in production if needed)
    print(f"FUNC (get_supplier_delivery_date): Calculating for qty {quantity} from date string '{input_date_str}'")

    # Attempt to parse the input date
    try:
        input_date_dt = datetime.fromisoformat(input_date_str.split("T")[0])
    except (ValueError, TypeError):
        # Fallback to current date on format error
        print(f"WARN (get_supplier_delivery_date): Invalid date format '{input_date_str}', using today as base.")
        input_date_dt = datetime.now()

    # Determine delivery delay based on quantity
    if quantity <= 10:
        days = 0
    elif quantity <= 100:
        days = 1
    elif quantity <= 1000:
        days = 4
    else:
        days = 7

    # Add delivery days to the starting date
    delivery_date_dt = input_date_dt + timedelta(days=days)

    # Return formatted delivery date
    return delivery_date_dt.strftime("%Y-%m-%d")

def get_cash_balance(as_of_date: Union[str, datetime]) -> float:
    """
    Calculate the current cash balance as of a specified date.

    The balance is computed by subtracting total stock purchase costs ('stock_orders')
    from total revenue ('sales') recorded in the transactions table up to the given date.

    Args:
        as_of_date (str or datetime): The cutoff date (inclusive) in ISO format or as a datetime object.

    Returns:
        float: Net cash balance as of the given date. Returns 0.0 if no transactions exist or an error occurs.
    """
    try:
        # Convert date to ISO format if it's a datetime object
        if isinstance(as_of_date, datetime):
            as_of_date = as_of_date.isoformat()

        # Query all transactions on or before the specified date
        transactions = pd.read_sql(
            "SELECT * FROM transactions WHERE transaction_date <= :as_of_date",
            db_engine,
            params={"as_of_date": as_of_date},
        )

        # Compute the difference between sales and stock purchases
        if not transactions.empty:
            total_sales = transactions.loc[transactions["transaction_type"] == "sales", "price"].sum()
            total_purchases = transactions.loc[transactions["transaction_type"] == "stock_orders", "price"].sum()
            return float(total_sales - total_purchases)

        return 0.0

    except Exception as e:
        print(f"Error getting cash balance: {e}")
        return 0.0


def generate_financial_report(as_of_date: Union[str, datetime]) -> Dict:
    """
    Generate a complete financial report for the company as of a specific date.

    This includes:
    - Cash balance
    - Inventory valuation
    - Combined asset total
    - Itemized inventory breakdown
    - Top 5 best-selling products

    Args:
        as_of_date (str or datetime): The date (inclusive) for which to generate the report.

    Returns:
        Dict: A dictionary containing the financial report fields:
            - 'as_of_date': The date of the report
            - 'cash_balance': Total cash available
            - 'inventory_value': Total value of inventory
            - 'total_assets': Combined cash and inventory value
            - 'inventory_summary': List of items with stock and valuation details
            - 'top_selling_products': List of top 5 products by revenue
    """
    # Normalize date input
    if isinstance(as_of_date, datetime):
        as_of_date = as_of_date.isoformat()

    # Get current cash balance
    cash = get_cash_balance(as_of_date)

    # Get current inventory snapshot
    inventory_df = pd.read_sql("SELECT * FROM inventory", db_engine)
    inventory_value = 0.0
    inventory_summary = []

    # Compute total inventory value and summary by item
    for _, item in inventory_df.iterrows():
        stock_info = get_stock_level(item["item_name"], as_of_date)
        stock = stock_info["current_stock"].iloc[0]
        item_value = stock * item["unit_price"]
        inventory_value += item_value

        inventory_summary.append({
            "item_name": item["item_name"],
            "stock": stock,
            "unit_price": item["unit_price"],
            "value": item_value,
        })

    # Identify top-selling products by revenue
    top_sales_query = """
        SELECT item_name, SUM(units) as total_units, SUM(price) as total_revenue
        FROM transactions
        WHERE transaction_type = 'sales' AND transaction_date <= :date
        GROUP BY item_name
        ORDER BY total_revenue DESC
        LIMIT 5
    """
    top_sales = pd.read_sql(top_sales_query, db_engine, params={"date": as_of_date})
    top_selling_products = top_sales.to_dict(orient="records")

    return {
        "as_of_date": as_of_date,
        "cash_balance": cash,
        "inventory_value": inventory_value,
        "total_assets": cash + inventory_value,
        "inventory_summary": inventory_summary,
        "top_selling_products": top_selling_products,
    }


def search_quote_history(search_terms: List[str], limit: int = 5) -> List[Dict]:
    """
    Retrieve a list of historical quotes that match any of the provided search terms.

    The function searches both the original customer request (from `quote_requests`) and
    the explanation for the quote (from `quotes`) for each keyword. Results are sorted by
    most recent order date and limited by the `limit` parameter.

    Args:
        search_terms (List[str]): List of terms to match against customer requests and explanations.
        limit (int, optional): Maximum number of quote records to return. Default is 5.

    Returns:
        List[Dict]: A list of matching quotes, each represented as a dictionary with fields:
            - original_request
            - total_amount
            - quote_explanation
            - job_type
            - order_size
            - event_type
            - order_date
    """
    conditions = []
    params = {}

    # Build SQL WHERE clause using LIKE filters for each search term
    for i, term in enumerate(search_terms):
        param_name = f"term_{i}"
        conditions.append(
            f"(LOWER(qr.response) LIKE :{param_name} OR "
            f"LOWER(q.quote_explanation) LIKE :{param_name})"
        )
        params[param_name] = f"%{term.lower()}%"

    # Combine conditions; fallback to always-true if no terms provided
    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Final SQL query to join quotes with quote_requests
    query = f"""
        SELECT
            qr.response AS original_request,
            q.total_amount,
            q.quote_explanation,
            q.job_type,
            q.order_size,
            q.event_type,
            q.order_date
        FROM quotes q
        JOIN quote_requests qr ON q.request_id = qr.id
        WHERE {where_clause}
        ORDER BY q.order_date DESC
        LIMIT {limit}
    """

    # Execute parameterized query
    with db_engine.connect() as conn:
        result = conn.execute(text(query), params)
        return [dict(row._mapping) for row in result]

########################
########################
########################
# YOUR MULTI AGENT STARTS HERE
########################
########################
########################


# Set up and load your env parameters and instantiate your model.
from smolagents import (
    CodeAgent,
    ToolCallingAgent,
    OpenAIServerModel,
    tool)
import json

dotenv.load_dotenv()  # Loads .env from current directory
openai_api_key = os.getenv('UDACITY_OPENAI_API_KEY')

model = OpenAIServerModel(
    model_id="gpt-4o-mini",
#    api_base="https://openai.vocareum.com/v1",
    api_key=openai_api_key,
)

"""Set up tools for your agents to use, these should be methods that combine the database functions above
 and apply criteria to them to ensure that the flow of the system is correct."""


# Tools for inventory agent
@tool
def find_matching_items(search_query: str) -> list[str]:
    """
    Search for items in inventory that match the search query keywords.

    Args:
        search_query: Customer's description (e.g., "A4 glossy paper", "heavy cardstock")

    Returns:
        List of actual item names from database that match the query, sorted by relevance
        Empty list if no matches found

    Examples:
        - "A4 glossy paper" → ["Glossy paper", "A4 paper"]
        - "heavy cardstock" → ["Cardstock", "Heavyweight paper"]
        - "colored paper" → ["Colored paper", "Bright-colored paper"]
    """
    try:
        # Get all items from inventory
        query = "SELECT DISTINCT item_name FROM inventory"
        inventory_items = pd.read_sql(query, db_engine)

        if inventory_items.empty:
            return []

        # Normalize search query - remove common descriptors
        search_lower = search_query.lower()
        # Remove parenthetical descriptions like "(white)" or "(assorted colors)"
        import re
        search_lower = re.sub(r'\([^)]*\)', '', search_lower).strip()

        # Extract keywords (filter out filler words)
        filler_words = {'the', 'a', 'an', 'of', 'for', 'with', 'in', 'sheets', 'sheet'}
        search_keywords = [w for w in search_lower.split() if w not in filler_words]

        # Score each item by relevance
        scored_matches = []
        for item in inventory_items['item_name']:
            item_lower = item.lower()
            score = 0

            # Exact match (highest score)
            if search_lower == item_lower:
                score = 100
            # All keywords present (high score)
            elif all(keyword in item_lower for keyword in search_keywords):
                score = 50 + len(search_keywords) * 10
            # Some keywords present (medium score)
            else:
                keyword_matches = sum(1 for keyword in search_keywords if keyword in item_lower)
                if keyword_matches > 0:
                    score = keyword_matches * 10

            if score > 0:
                scored_matches.append((item, score))

        # Sort by score (descending) and return item names
        scored_matches.sort(key=lambda x: x[1], reverse=True)
        return [item for item, score in scored_matches]

    except Exception as e:
        return []


@tool
def check_reorder_delivery_date(quantity: int, order_date: str) -> str:
    """
    Get estimated supplier delivery date for an order quantity from a specific order date.

    Args:
        quantity: Number of units to order (must be positive)
        order_date: Date when order is placed (YYYY-MM-DD format)

    Returns:
        Delivery date in YYYY-MM-DD format or error message
    """
    try:
        if quantity <= 0:
            return "Error: Quantity must be positive"

        return get_supplier_delivery_date(order_date, quantity)

    except Exception as e:
        return f"Error: {str(e)}"


@tool
def check_stock(item_name: str, as_of_date: str) -> dict[str, int] | dict[str, str]:
    """
    Check inventory stock level for a specific item or all items.

    Args:
        item_name: Item to check (empty string returns all inventory)
        as_of_date: Date in ISO format (YYYY-MM-DD)

    Returns:
        Single item: {"item_name": str, "current_stock": int}
        All items: {"item1": stock1, "item2": stock2, ...}
        Error: {"error": str}
    """
    try:
        if not item_name:
            return get_all_inventory(as_of_date)

        stock_df = get_stock_level(item_name, as_of_date)
        if stock_df.empty:
            return {"error": f"Item '{item_name}' not found"}

        current_stock = stock_df["current_stock"].iloc[0]
        return {"item_name": item_name, "current_stock": int(current_stock)}

    except Exception as e:
        return {"error": str(e)}


@tool
def get_item_information(item_name: str) -> dict[str, str | float | int]:
    """
    Retrieve item details including pricing and reorder thresholds.

    Args:
        item_name: Name of the item to look up

    Returns:
        Dict with: item_name, category, unit_price, current_stock, min_stock_level
        Or error dict: {"error": str}
    """
    try:
        query = """
                SELECT item_name, category, unit_price, min_stock_level
                FROM inventory
                WHERE item_name = :item_name \
                """
        result = pd.read_sql(query, db_engine, params={"item_name": item_name})

        if result.empty:
            return {"error": f"Item '{item_name}' not found in inventory"}

        item_data = result.iloc[0].to_dict()

        # Get current stock level
        stock_df = get_stock_level(item_name, datetime.now().isoformat())
        item_data["current_stock"] = int(stock_df["current_stock"].iloc[0]) if not stock_df.empty else 0

        return item_data

    except Exception as e:
        return {"error": str(e)}

# Tools for quoting agent
@tool
def get_relevant_quote_history(search_terms: List[str]) -> List[Dict] | Dict[str, str]:
    """
    Find historical quotes matching customer requirements (job type, items, events).

    Args:
        search_terms: Keywords to search (e.g., ["wedding", "roses"])

    Returns:
        List of quote dicts with: original_request, total_amount, quote_explanation,
        job_type, order_size, event_type, order_date
        Or error dict: {"error": str}
    """
    try:
        if not search_terms:
            return {"error": "Search terms cannot be empty"}

        return search_quote_history(search_terms)

    except Exception as e:
        return {"error": str(e)}


@tool
def generate_quote(item_name: str, quantity: int, unit_price: float, discount: float) -> Dict[str, Any]:
    """
    Calculate final quote with discount applied.

    Args:
        item_name: Name of the item
        quantity: Number of units requested
        unit_price: Base price per unit
        discount: Discount percentage (0-100)

    Returns:
        {"item_name": str, "quantity": int, "price_original": float, "price": float, "discount": float}
    """
    try:
        if quantity <= 0:
            return {"error": "Quantity must be positive"}
        if unit_price < 0:
            return {"error": "Unit price cannot be negative"}
        if discount < 0 or discount > 100:
            return {"error": "Discount must be between 0 and 100"}

        # Calculate original price (without discount)
        total_price = round(quantity * unit_price, 2)

        if discount == 0:
            new_unit_price = round(unit_price, 1)
            new_total_price = round(new_unit_price * quantity, 1)
            return {
                "item_name": item_name,
                "quantity": quantity,
                "total_price": total_price,
                "new_total_price": new_total_price,
                "unit_price": unit_price,
                "new_unit_price": new_unit_price,
                "discount": discount,
                "rounded": True
            }

        # Calculate price with discount
        discount_multiplier = 1 - (discount / 100)
        new_total_price = round(total_price * discount_multiplier, 2)
        new_unit_price = round(unit_price * discount_multiplier, 2)

        return {
            "item_name": item_name,
            "quantity": quantity,
            "total_price": total_price,
            "new_total_price": new_total_price,
            "unit_price": unit_price,
            "new_unit_price": new_unit_price,
            "discount": discount,
            "rounded": False
        }

    except Exception as e:
        return {"error": str(e)}

# Tools for transaction agent
@tool
def process_order_transaction(
        transaction_type: str,
        item_name: str,
        quantity: int,
        price: float,
        date: str = None
) -> dict[str, int | str]:
    """
    Create a new sales or stock order transaction with balance validation.

    Args:
        transaction_type: "sales" or "stock_orders"
        item_name: Item being transacted
        quantity: Number of units
        price: Total transaction amount
        date: Transaction date (YYYY-MM-DD), defaults to today

    Returns:
        Success: {"transaction_id": int}
        Error: {"error": str}
    """
    try:
        # Validate transaction type
        if transaction_type not in {"sales", "stock_orders"}:
            return {"error": "Transaction type must be 'sales' or 'stock_orders'"}

        # Validate inputs
        if quantity <= 0:
            return {"error": "Quantity must be positive"}
        if price <= 0:
            return {"error": "Price must be positive"}

        # Use current date if not provided
        transaction_date = date or datetime.now().isoformat()

        # Check cash balance for stock orders
        if transaction_type == "stock_orders":
            current_balance = get_cash_balance(transaction_date)
            if price > current_balance:
                return {"error": f"Insufficient balance. Available: ${current_balance:.2f}, Required: ${price:.2f}"}

        # Create the transaction
        transaction_id = create_transaction(
            item_name=item_name,
            transaction_type=transaction_type,
            quantity=quantity,
            price=price,
            date=transaction_date
        )

        return {"transaction_id": transaction_id}

    except Exception as e:
        return {"error": str(e)}


# Tools for report agent
@tool
def create_financial_report(as_of_date: str = None) -> dict | str:
    """
    Generate complete financial report with cash, inventory, and sales analysis.

    Args:
        as_of_date: Report date (YYYY-MM-DD), defaults to today

    Returns:
        Dict with: as_of_date, cash_balance, inventory_value, total_assets,
        inventory_summary (list), top_selling_products (list)
        Or error string
    """
    try:
        report_date = as_of_date or datetime.now().isoformat()
        report = generate_financial_report(report_date)

        # Format for agent readability
        return {
            "as_of_date": report["as_of_date"],
            "cash_balance": round(report["cash_balance"], 2),
            "inventory_value": round(report["inventory_value"], 2),
            "total_assets": round(report["total_assets"], 2),
            "inventory_summary": report["inventory_summary"],
            "top_selling_products": report["top_selling_products"]
        }

    except Exception as e:
        return f"Error generating report: {str(e)}"

# Set up your agents and create an orchestration agent that will manage them.
class InventoryManagerAgent(CodeAgent):
    def __init__(self, model: OpenAIServerModel):
        tools = [
            find_matching_items,
            check_stock,
            get_item_information,
            check_reorder_delivery_date
        ]
        instructions = """
        INVENTORY ORDER PROCESSING WORKFLOW:
        
        You are an expert inventory manager. Follow this workflow carefully:
        
        PHASE 1: ITEM IDENTIFICATION & DATA GATHERING
        1. Extract all items mentioned in the customer request
        2. For each item, use find_matching_items to get valid names
        3. Extract quantities, delivery_date (YYYY-MM-DD), and request_date (YYYY-MM-DD)
        4. Check stock levels using check_stock for each item
        5. Get pricing and min_stock_level using get_item_information
        
        PHASE 2: AVAILABILITY ANALYSIS (CRITICAL LOGIC)
        For each item, calculate: shortage = stock_level - requested_quantity
        
        IF shortage < 0 (we don't have enough stock):
            6a. Call check_reorder_delivery_date(item_name, abs(shortage))
            6b. Compare reorder_delivery_date with customer's delivery_date
            6c. IF reorder_delivery_date > delivery_date:
                    Mark item as "not_available" - cannot fulfill in time
                ELSE:
                    Mark item as "available_with_reorder" and set for reorder_details the reorder_delivery_date and reorder_amount with shortage
        
        PHASE 3: MIN STOCK LEVEL CHECK
        After handling customer order, check if new_stock_level < min_stock_level
        IF yes:
            7. Set fulfillment_required as True,
            7. Calculate reorder_amount = min_stock_level - new_stock_level + safety_buffer(20%)
            8. Call check_reorder_delivery_date(item_name, abs(reorder_amount))
            9. Set min_stock_check with reorder_amount, reorder_delivery_date and min_stock_level
        ELSE:
            Set fulfillment_required as False
        
        PHASE 4: FINAL SUMMARY
        Return a comprehensive JSON with all decisions and their reasoning.
        
        IMPORTANT RULES:
        - Always calculate new_stock_level after allocating to customer order
        - Log all decision points clearly with print()
        - Handle errors gracefully and continue with other items
        - Never skip the min_stock_level check
        """

        super().__init__(
            tools=tools,
            model=model,
            planning_interval=3, # Plan the 3 steps from instruction
            max_steps=10, # Allow enough steps for complex workflow
            verbosity_level=0, # Minimal output for speed
            instructions=instructions
        )

    def process_request(self, customer_request: str) -> Dict[str, Any]:
        task = f"""
        CUSTOMER ORDER REQUEST:
        {customer_request}
        
        Process this order following the complete workflow in your instructions.
        At the end, return a structured JSON summary with:
        {{
            "inventory_management_summary": {{
                "items": [
                    {{
                        "item_name": "...",
                        "unit_price": 0.99,
                        "quantity_requested": 100,
                        "stock_level_before": 150,
                        "stock_level_after": 50,
                        "availability_status": "available|not_available|available_with_reorder",
                        "reorder_details": {{
                            "reorder_amount": 50,
                            "reorder_delivery_date": "YYYY-MM-DD"
                        }},
                        "fulfillment_required": true,
                        "min_stock_check": {{
                            "reorder_amount": 50,
                            "min_stock_level": 100,
                            "reorder_delivery_date": "YYYY-MM-DD"
                        }}
                    }}
                ],
                "delivery_date": "2025-04-15",
                "date_of_request": "2025-01-20"
            }},
            "detailed_decisions": [
                "Decision 1: ...",
                "Decision 2: ..."
            ]
        }}
        """
        return self.run(task)


class TransactionAgent(ToolCallingAgent):
    def __init__(self, model: OpenAIServerModel):
        tools = [process_order_transaction]
        instructions = """
        TRANSACTION PROCESSING WORKFLOW:
        
        Your creates a new sales or stock order transaction. Follow this workflow carefully:
        
        PHASE 1: DATA EXTRACTION AND VALIDATION
        1. Identify the transaction_type (sales or stock_orders) form the request
        2. Extract all items mentioned in the request 
            - item_name (REQUIRED)
            - quantity (from reorder_amount or quantity_requested) (REQUIRED)
            - unit_price (REQUIRED)
            - delivery_date (use date_of_request if not provided)
            - date_of_request (REQUIRED)
            
        VALIDATION RULES:
        Check each required field in item:
        IF item_name is missing: 
            REJECT item with desition: "Missing item_name" and CONTINUE with next item
            
        IF quantity is missing or <= 0: 
            REJECT item with desition: "Missing or invalid quantity" and CONTINUE with next item
            
        IF unit_price is missing or <= 0: 
            REJECT item with desition: "Missing or invalid unit_price" and CONTINUE with next item
        
        IF delivery_date is missing or invalid: 
            REJECT item with desition: "Missing or invalid delivery_date and CONTINUE with next item
            
        ELSE:
            PROCEED to PHASE 2: TRANSACTION PROCESSING
        
        PHASE 2: TRANSACTION PROCESSING
        For validated items only:
            - Call process_order_transaction with all required fields
            - Log the result
            
        For rejected items:
            - DO NOT call process_order_transaction
            - Log the reason for rejection
        
        PHASE 3: FINAL SUMMARY
        Return JSON with ALL items (both processed and rejected).
        
        IMPORTANT RULES:
        1. NEVER invent values for missing fields
        2. NEVER assume or guess unit_price
        3. ALWAYS reject items with missing required fields
        4. ALWAYS state exact rejection reason
        5. ALWAYS continue with other items after rejection
        
        IF YOU ARE UNSURE ABOUT A VALUE: REJECT THE ITEM. 
        Better to reject than process with wrong information!      
        """

        super().__init__(
            tools=tools,
            model=model,
            instructions=instructions,
            planning_interval=2,
            verbosity_level=0
        )

    def handle_transaction(self, transaction_request: str) -> Dict[str, Any]:
        task = f"""
        TRANSACTION REQUEST:
        {transaction_request}
        
        Process this order following the complete workflow in your instructions.
        
        CRITICAL INSTRUCTIONS:
        1. Extract all available data from the request
        2. For EACH item, check if ALL required fields are present:
           - item_name: REQUIRED
           - quantity: REQUIRED
           - unit_price: REQUIRED
           - date_of_request: REQUIRED
        3. If ANY required field is missing: REJECT the item and continue with other items and set transaction_status to "rejected"
        4. NEVER invent or guess missing values
        
        At the end, return a structured JSON summary with:
        {{
            "transaction_summary": {{
                "items": [
                    {{
                        "item_name": "...",
                        "unit_price": 00.00,
                        "quantity": 50,
                        "transaction_status": "success|failed|rejected"",
                        "transaction_id": "..."
                        "transaction_type": "sales|stock_orders"
                    }}
                ],
                "delivery_date": "2025-04-15",",
                "date_of_request": "2025-01-20"",
                "total_processed": 5,
                "total_rejected": 1
            }},
            "detailed_decisions": [
                "Decision 1: ...",
                "Decision 2: ..."
            ]
        }}
        """
        return self.run(task)


class QuotationAgent(CodeAgent):
    def __init__(self, model: OpenAIServerModel):
        tools = [get_relevant_quote_history, generate_quote]
        instructions = """
        QUOTATION PROCESSING WITH BULT ANALYSIS WORKFLOW:
        
        PHASE 1: VALIDATION
        For EACH item, validate required fields:

        IF item_name is missing: 
            REJECT item with desition: "Missing item_name" 
            CONTINUE with next item
            
        IF requested_quantity is missing or <= 0: 
            REJECT item with desition: "Missing or invalid quantity" 
            CONTINUE with next item
            
        IF unit_price is missing or <= 0: 
            REJECT item with desition: "Missing or invalid unit_price" 
            CONTINUE with next item
            
            
        PHASE 2: ORDER SIZE CALCULATION
        Calculate total quantity across all valid items:
        - order_size = sum(requested_quantity for all valid items)
        
        Determine order_size_type:
        - "small": order_size <= 999
        - "medium": 999 < order_size <= 4999
        - "large": order_size > 4999
        
        
        PHASE 3: HISTORICAL DISCOUNT ANALYSIS
        
        Build search terms from request:
        - Extract: job, event_type (if present)
        - Add: order_size_type
        - Example: ["wedding", "ceremony", "medium"]
        
        Call: get_relevant_quote_history(search_terms)
        
        Parse historical quotes for discount patterns:
        - Look for: "10% discount", "15% off", "bulk discount" in quote_explanation
        - Extract percentage values
        
        Determine discount_percentage:
        IF similar job+event found with discount:                  
             Use that discount percentage                         
        ELSE IF order_size_type == "large":                       
             Use 10%                                             
        ELSE IF order_size_type == "medium":                      
             Use 5%                                               
        ELSE (small orders):                                      
             Use 0%   
        
        PHASE 4: GENERATE QUOTES
        For EACH valid item:

        Call: generate_quote(
            item_name=item_name,
            quantity=requested_quantity,
            unit_price=unit_price,
            discount=discount_percentage
        )

        IMPORTANT: The generate_quote tool returns a dictionary with these fields:
        - item_name: str
        - quantity: int (NOT requested_quantity)
        - unit_price: float (original unit price)
        - new_unit_price: float (discounted unit price)
        - total_price: float (original total)
        - new_total_price: float (discounted total)
        - discount: float (discount percentage applied)
        - rounded: bool (whether rounding was applied)

        You MUST use ALL fields from generate_quote in your final output.
        Add quotation_status: "success" to each item returned by generate_quote.

        PHASE 5 CALCULATE GRAND TOTALS
        Sum across ALL successfully processed items from generate_quote:
        - total_price = sum(item["total_price"])
        - new_total_price = sum(item["new_total_price"])
        - rounded = any(item["rounded"] for item in items)

        PHASE 6: FINAL SUMMARY
        Return JSON with ALL items (including ALL fields from generate_quote) and detailed decision points.

        Each item in the items array MUST include ALL these fields from generate_quote:
        - item_name
        - quantity (from generate_quote, NOT requested_quantity)
        - unit_price
        - new_unit_price
        - total_price
        - new_total_price
        - quotation_status: "success"
        
        IMPORTANT RULES:
        1. NEVER invent values for missing fields
        2. NEVER assume or guess missing values
        3. ALWAYS reject items with missing required fields
        4. ALWAYS state exact rejection reason
        5. ALWAYS continue with other items after rejection
        
        IF YOU ARE UNSURE ABOUT A VALUE: REJECT THE ITEM. 
        Better to reject than process with wrong information!    
        """

        super().__init__(
            tools=tools,
            model=model,
            instructions=instructions,
            planning_interval=5,
            verbosity_level=0,
            description="Generate quotes with bulk discounts based on historical patterns."
        )

    def handle_transaction(self, quotation_request: str) -> Dict[str, Any]:
        task = f"""
        QUOTATION REQUEST:
        {quotation_request}
        
        Process this order following the complete workflow in your instructions.
        
        VALIDATION REMINDER:
        - Reject items missing: item_name, requested_quantity, or unit_price
        - NEVER invent values
        - Continue with other items after rejection
        
        At the end, return a structured JSON summary with:
        {{
            "quotation_summary": {{
                "items": [
                    {{
                        "item_name": "...",
                        "unit_price": 1.00,
                        "new_unit_price": 0.85,
                        "total_price": 50.00,
                        "new_total_price": 42.50,
                        "quantity": 50,
                        "quotation_status": "success|failed|rejected"",
                    }}
                ],
                "delivery_date": "2025-04-15",",
                "date_of_request": "2025-01-20"",
                "total_price": 00.00,
                "new_total_price": 00.00,
                "discount_percentage": 0.15,
                "rounded": True,
                "order_size_type": "small|medium|large"
            }},
            "detailed_decisions": [
                "Decision 1: ...",
                "Decision 2: ..."
            ]
        }}
        """

        return self.run(task)


class ReportAgent(ToolCallingAgent):
    def __init__(self, model: OpenAIServerModel):
        tools = [create_financial_report]

        super().__init__(
            model=model,
            tools=tools,
            description="Generate complete financial report with cash, inventory, and sales analysis for the given date otherwise today "
        )


class OrchestratorAgent(ToolCallingAgent):
    def __init__(self, model: OpenAIServerModel):
        self.inventory_agent = InventoryManagerAgent(model)
        self.transaction_agent = TransactionAgent(model)
        self.quotation_agent = QuotationAgent(model)
        self.report_agent = ReportAgent(model)

        instructions = """
        ORDER PROCESSING ORCHESTRATION WORKFLOW
        
        You coordinate multiple specialized agents to process customer orders
        and employee report requests.
        
        
        PHASE 1: REQUEST CLASSIFICATION
        
        Analyze the request to determine type:
        
        IF request contains report-related keywords:                
         ("report", "financial", "sales analysis", "cash flow")      
              TYPE: Employee Report Request                         
              GOTO: Report Workflow                                 
        
        
        ELSE (contains items, quantities, delivery info):          
             TYPE: Customer Order Request                          
             GOTO: Order Workflow                                  
        
        
        ═══════════════════════════════════════════════════════════════
        REPORT WORKFLOW (Employee Request)
        ═══════════════════════════════════════════════════════════════
        
        1. Call report_agent with request
        2. Return report directly to caller
        3. END
        
        ═══════════════════════════════════════════════════════════════
        ORDER WORKFLOW (Customer Request)
        ═══════════════════════════════════════════════════════════════
        
        STEP 1: Inventory Analysis
        
        Call: inventory_agent.process_request(customer_request)
        
        Extract from response:
        - items (with availability_status, reorder_details, fulfillment_required)
        - delivery_date
        - date_of_request
        
        
        STEP 2: Process Customer Reorders (if needed)
       
        Filter items where: availability_status == "available_with_reorder"
        
        For EACH such item, build transaction request:
        {
            "transaction_type": "stock_orders",
            "items": [{
                "item_name": item.item_name,
                "unit_price": item.unit_price,
                "quantity": item.reorder_details.reorder_amount,
                "delivery_date": item.reorder_details.reorder_delivery_date,
                "date_of_request": inventory_summary.date_of_request
            }]
        }
        
        Call: transaction_agent.handle_transaction(request)
        Store: customer_reorder_results
        
        
        STEP 3: Generate Customer Quotation
        
        Collect items for quotation:
        - Items from inventory with availability_status == "available"
        - Items from customer_reorder_results with transaction_status == "success"
        
        Build quotation request with:
        - item_name, unit_price, requested_quantity
        - delivery_date, date_of_request
        - job, event_type (if present in original request)
        
        Call: quotation_agent.handle_transaction(request)
        Store: quotation_results
        
        
        STEP 4: Process Sales Transaction
        
        Filter quotation items where: quotation_status == "success"
        
        For EACH successful quote, build sales transaction:
        {
            "transaction_type": "sales",
            "items": [{
                "item_name": item.item_name,
                "unit_price": item.new_unit_price,  // ← Use discounted price
                "quantity": item.quantity,
                "delivery_date": quotation_summary.delivery_date,
                "date_of_request": quotation_summary.date_of_request
            }]
        }
        
        Call: transaction_agent.handle_transaction(request)
        Store: sales_results
        
        
        STEP 5: Process Min Stock Replenishment
        
        Filter inventory items where: fulfillment_required == True
        
        For EACH such item, build replenishment transaction:
        {
            "transaction_type": "stock_orders",
            "items": [{
                "item_name": item.item_name,
                "unit_price": item.unit_price,
                "quantity": item.min_stock_check.reorder_amount,
                "delivery_date": item.min_stock_check.reorder_delivery_date,
                "date_of_request": inventory_summary.date_of_request
            }]
        }
        
        Call: transaction_agent.handle_transaction(request)
        Store: replenishment_results
        
        
        STEP 6: Generate Customer Response
        
        Build friendly, professional response message:
        
        1. Greeting:
           IF quotation_summary.order_size_type == "large":
               "Thank you for your large order. We have calculated the costs for "
           ELSE:
               "Thank you for your order. We have calculated the costs for "
        
        2. Item List:
           For EACH successful item in quotation_results:
               "{quantity} of {item_name} at ${new_unit_price} each"
           Join with commas and "and" before last item
        
        3. Discount Notice (if applicable):
           IF quotation_summary.discount_percentage > 0:
               "To reward your order, we are pleased to offer a {discount_percentage}% discount."
        
        4. Rounding Notice (if applicable):
           IF quotation_summary.rounded == True:
               "We have rounded up the total amount to a more budget-friendly ${new_total_price}."
        
        5. Error/Rejection Notice (if any):
           Collect all items with:
           - availability_status == "not_available"
           - quotation_status == "rejected"
           - transaction_status == "rejected" or "failed"
           
           IF any such items exist:
               "Sorry, we were unable to process your order for: "
               For EACH problematic item:
                   "{quantity} of {item_name} "
        
        6. Closing:
           "We look forward to serving you."
        
        Return complete response to customer.
        
        ═══════════════════════════════════════════════════════════════
        CRITICAL RULES
        ═══════════════════════════════════════════════════════════════
        
        1. ALWAYS wait for each agent to complete before proceeding
        2. ALWAYS validate agent responses before using data
        3. ALWAYS handle errors gracefully
        4. ALWAYS log each step clearly with print()
        5. ALWAYS include ALL relevant information in customer response
        6. NEVER skip steps even if errors occur
        7. NEVER proceed if required data is missing
        """

        super().__init__(
            tools=[],
            model=model,
            instructions=instructions,
            planning_interval=0,
        )

    def process_request(self, user_request: str) -> str:
        """
        Main entry point for all requests.
        Routes to appropriate workflow based on request type.
        """

        task = f"""
        USER REQUEST:
        {user_request}
        
        TASK:
        1. Classify request type (order or report)
        2. Execute appropriate workflow
        3. Return response to user
        
        Follow the complete workflow in your instructions.
        Use print() to log progress at each step.
        """

        # Determine request type
        is_report = any(keyword in user_request.lower()
                        for keyword in ["report", "financial", "analysis", "cash"])

        if is_report:
            return self._handle_report_request(user_request)
        else:
            return self._handle_order_request(user_request)

    def _handle_report_request(self, request: str) -> str:
        """Handle employee report requests"""
        print("Processing REPORT request")

        result = self.report_agent.run(request)
        return str(result)

    def _handle_order_request(self, request: str) -> str:
        """Handle customer order requests - orchestrates full workflow"""
        # STEP 1: Inventory Analysis
        inventory_result = self.inventory_agent.process_request(request)
        inventory_summary = self._parse_json(inventory_result)

        # STEP 2: Customer Reorders
        customer_reorder_results = self._process_customer_reorders(inventory_summary)

        # STEP 3: Generate Quotation
        quotation_results = self._generate_quotation(
            inventory_summary,
            customer_reorder_results,
            request
        )

        # STEP 4: Sales Transaction
        sales_results = self._process_sales(quotation_results)

        # STEP 5: Min Stock Replenishment
        replenishment_results = self._process_replenishment(inventory_summary)

        # STEP 6: Generate Response
        response = self._generate_customer_response(
            quotation_results,
            inventory_summary,
            sales_results,
            customer_reorder_results
        )

        return response

    def _process_customer_reorders(self, inventory_summary: Dict) -> Dict:
        """Process reorders for items that need restocking to fulfill customer order"""
        items_summary = inventory_summary.get('inventory_management_summary', {})
        items = items_summary.get('items', [])

        reorder_items = [
            item for item in items
            if item.get('availability_status') == 'available_with_reorder'
        ]

        if not reorder_items:
            return {"items": []}

        transaction_request = {
            "transaction_type": "stock_orders",
            "items": [
                {
                    "item_name": item['item_name'],
                    "unit_price": item['unit_price'],
                    "quantity": item['reorder_details']['reorder_amount'],
                    "delivery_date": item['reorder_details'].get('reorder_delivery_date',
                                                                 items_summary.get('delivery_date')),
                    "date_of_request": items_summary.get('date_of_request')
                }
                for item in reorder_items
            ],
            "delivery_date": items_summary.get('delivery_date'),
            "date_of_request": items_summary.get('date_of_request')
        }

        result = self.transaction_agent.handle_transaction(json.dumps(transaction_request))
        return self._parse_json(result)

    def _generate_quotation(
            self,
            inventory_summary: Dict,
            customer_reorder_results: Dict,
            original_request: str
    ) -> Dict:
        """Generate quotation for available items"""
        items_summary = inventory_summary.get('inventory_management_summary', {})
        inventory_items = items_summary.get('items', [])

        # Collect available items
        available_items = [
            item for item in inventory_items
            if item.get('availability_status') == 'available'
        ]

        # Add successfully reordered items
        reorder_transactions = customer_reorder_results.get('transaction_summary', {}).get('items', [])
        for txn in reorder_transactions:
            if txn.get('transaction_status') == 'success':
                # Find corresponding inventory item
                for inv_item in inventory_items:
                    if inv_item['item_name'] == txn['item_name']:
                        available_items.append(inv_item)
                        break

        if not available_items:
            return {"quotation_summary": {"items": []}}

        # Build quotation request
        quotation_request = {
            "items": [
                {
                    "item_name": item['item_name'],
                    "unit_price": item['unit_price'],
                    "requested_quantity": item['quantity_requested']
                }
                for item in available_items
            ],
            "delivery_date": items_summary.get('delivery_date'),
            "date_of_request": items_summary.get('date_of_request')
        }

        # Extract job/event from original request if present
        import re
        import json
        job_match = re.search(r'job[:\s]+([^\n,]+)', original_request, re.IGNORECASE)
        event_match = re.search(r'event[:\s]+([^\n,]+)', original_request, re.IGNORECASE)

        if job_match:
            quotation_request['job'] = job_match.group(1).strip()
        if event_match:
            quotation_request['event_type'] = event_match.group(1).strip()

        result = self.quotation_agent.handle_transaction(json.dumps(quotation_request))
        return self._parse_json(result)

    def _process_sales(self, quotation_results: Dict) -> Dict:
        """Process sales transactions using quotation prices"""
        quote_summary = quotation_results.get('quotation_summary', {})
        items = quote_summary.get('items', [])

        sales_items = [
            item for item in items
            if item.get('quotation_status') == 'success'
        ]

        if not sales_items:
            return {"transaction_summary": {"items": []}}

        transaction_request = {
            "transaction_type": "sales",
            "items": [
                {
                    "item_name": item['item_name'],
                    "unit_price": item['new_unit_price'],  # Use discounted price
                    "quantity": item['quantity'],
                    "delivery_date": quote_summary.get('delivery_date'),
                    "date_of_request": quote_summary.get('date_of_request')
                }
                for item in sales_items
            ],
            "delivery_date": quote_summary.get('delivery_date'),
            "date_of_request": quote_summary.get('date_of_request')
        }

        result = self.transaction_agent.handle_transaction(json.dumps(transaction_request))
        return self._parse_json(result)

    def _process_replenishment(self, inventory_summary: Dict) -> Dict:
        """Process min stock replenishment orders"""
        items_summary = inventory_summary.get('inventory_management_summary', {})
        items = items_summary.get('items', [])

        # Filter items that require replenishment and have valid min_stock_check data
        replenish_items = [
            item for item in items
            if item.get('fulfillment_required') == True
            and item.get('min_stock_check') is not None
            and item['min_stock_check'].get('reorder_amount') is not None
        ]

        if not replenish_items:
            return {"transaction_summary": {"items": []}}

        transaction_request = {
            "transaction_type": "stock_orders",
            "items": [
                {
                    "item_name": item['item_name'],
                    "unit_price": item['unit_price'],
                    "quantity": item['min_stock_check']['reorder_amount'],
                    "delivery_date": item['min_stock_check'].get('reorder_delivery_date',
                                                                 items_summary.get('delivery_date')),
                    "date_of_request": items_summary.get('date_of_request')
                }
                for item in replenish_items
            ],
            "delivery_date": items_summary.get('delivery_date'),
            "date_of_request": items_summary.get('date_of_request')
        }

        result = self.transaction_agent.handle_transaction(json.dumps(transaction_request))
        return self._parse_json(result)

    def _generate_customer_response(
            self,
            quotation_results: Dict,
            inventory_summary: Dict,
            sales_results: Dict,
            reorder_results: Dict
    ) -> str:
        """
        Generate friendly, professional customer response with detailed rejection reasons.

        Includes:
        - Item list with pricing
        - Discount rationale (if applicable)
        - Rounding notice (if applicable)
        - Detailed rejection reasons for items that couldn't be processed
        - Professional closing
        """

        quote_summary = quotation_results.get('quotation_summary', {})
        items = quote_summary.get('items', [])

        # Build response parts
        response_parts = []

        # Check if there are any successful items
        successful_items = [item for item in items if item.get('quotation_status') == 'success']
        order_size = quote_summary.get('order_size_type', 'small')

        # 1. Greeting and item list
        if successful_items:
            # Greeting with "We have calculated the costs for" when we have items
            if order_size == 'large':
                response_parts.append("Thank you for your large order. We have calculated the costs for ")
            else:
                response_parts.append("Thank you for your order. We have calculated the costs for ")

            # 2. Item list
            item_descriptions = [
                f"{item['quantity']} of {item['item_name']} at ${item['new_unit_price']:.2f}"
                for item in successful_items
            ]

            if len(item_descriptions) == 1:
                response_parts.append(item_descriptions[0] + ". ")
            elif len(item_descriptions) == 2:
                response_parts.append(f"{item_descriptions[0]} and {item_descriptions[1]}. ")
            else:
                response_parts.append(", ".join(item_descriptions[:-1]) + f", and {item_descriptions[-1]}. ")
        else:
            # No successful items - different greeting
            response_parts.append("Thank you for your order. ")

        # 3. Discount notice with rationale
        discount = quote_summary.get('discount_percentage', 0)
        if discount > 0:
            # Provide clear rationale for discount based on order characteristics
            if order_size == 'large':
                response_parts.append(f"Given the size of your order, we are pleased to offer a {discount}% bulk discount. ")
            elif order_size == 'medium':
                response_parts.append(f"To reward your business, we are pleased to offer a {discount}% discount. ")
            else:
                response_parts.append(f"We are pleased to offer a {discount}% discount on your order. ")

        # 4. Rounding notice
        if quote_summary.get('rounded', False):
            new_total = quote_summary.get('new_total_price', 0)
            response_parts.append(f"We have rounded up the total amount to a more budget-friendly ${new_total:.2f}. ")

        # 5. Error/rejection notice with reasons
        problematic_items = []

        # Check inventory for unavailable items
        inv_items = inventory_summary.get('inventory_management_summary', {}).get('items', [])
        for item in inv_items:
            if item.get('availability_status') == 'not_available':
                qty = item.get('quantity_requested', 0)
                name = item['item_name']
                reason = "insufficient stock and cannot restock in time for your delivery date"
                problematic_items.append((name, qty, reason))

        # Check quotation for rejected items
        for item in items:
            if item.get('quotation_status') in ['rejected', 'failed']:
                qty = item.get('quantity', 0)
                name = item['item_name']
                # Determine specific reason based on context
                if 'error' in str(item).lower() or item.get('quotation_status') == 'failed':
                    reason = "item not available in our inventory"
                else:
                    reason = "missing required information"
                problematic_items.append((name, qty, reason))

        # Check sales transaction results for failures
        sales_items = sales_results.get('transaction_summary', {}).get('items', [])
        for item in sales_items:
            if item.get('transaction_status') in ['rejected', 'failed']:
                # Only add if not already in problematic_items
                name = item['item_name']
                if not any(p[0] == name for p in problematic_items):
                    qty = item.get('quantity', 0)
                    reason = "transaction processing error"
                    problematic_items.append((name, qty, reason))

        # Check customer reorder results for failures
        reorder_items = reorder_results.get('transaction_summary', {}).get('items', [])
        for item in reorder_items:
            if item.get('transaction_status') in ['rejected', 'failed']:
                # Only add if not already in problematic_items
                name = item['item_name']
                if not any(p[0] == name for p in problematic_items):
                    qty = item.get('quantity', 0)
                    reason = "unable to restock in time"
                    problematic_items.append((name, qty, reason))

        if problematic_items:
            # If no successful items, provide a clearer message
            if not successful_items:
                response_parts.append("Unfortunately, we cannot fulfill any items from your order at this time. ")

            response_parts.append("Sorry, we were unable to process your order for the following items: ")

            # Build descriptions with reasons
            problem_descriptions = []
            for name, qty, reason in problematic_items:
                problem_descriptions.append(f"{qty} of {name} ({reason})")

            if len(problem_descriptions) == 1:
                response_parts.append(problem_descriptions[0] + ". ")
            elif len(problem_descriptions) == 2:
                response_parts.append(f"{problem_descriptions[0]} and {problem_descriptions[1]}. ")
            else:
                response_parts.append(", ".join(problem_descriptions[:-1]) + f", and {problem_descriptions[-1]}. ")

        # 6. Closing
        response_parts.append("We look forward to serving you.")

        return "".join(response_parts)

    def _parse_json(self, result) -> Dict[str, Any]:
        """Parse agent result with fallback to ast.literal_eval"""
        import re
        import json
        import ast

        try:
            # If already a dict, return it
            if isinstance(result, dict):
                return result

            # Try to find JSON in string
            match = re.search(r'\{[\s\S]*\}', str(result))
            if match:
                content = match.group(0)
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    return ast.literal_eval(content)

            return {}
        except:
            return {}

# Run your test scenarios by writing them here. Make sure to keep track of them.

def run_test_scenarios():
    
    print("Initializing Database...")
    init_database(db_engine)
    try:
        quote_requests_sample = pd.read_csv("quote_requests_sample.csv")
        quote_requests_sample["request_date"] = pd.to_datetime(
            quote_requests_sample["request_date"], format="%m/%d/%y", errors="coerce"
        )
        quote_requests_sample.dropna(subset=["request_date"], inplace=True)
        quote_requests_sample = quote_requests_sample.sort_values("request_date")
    except Exception as e:
        print(f"FATAL: Error loading test data: {e}")
        return

    # Get initial state
    initial_date = quote_requests_sample["request_date"].min().strftime("%Y-%m-%d")
    report = generate_financial_report(initial_date)
    current_cash = report["cash_balance"]
    current_inventory = report["inventory_value"]

    ############
    ############
    ############
    # INITIALIZE YOUR MULTI AGENT SYSTEM HERE
    ############
    ############
    ############
    agent = OrchestratorAgent(model)

    results = []
    for idx, row in quote_requests_sample.iterrows():
        request_date = row["request_date"].strftime("%Y-%m-%d")
        print(f"Processing request {idx+1}/{len(quote_requests_sample)}...")

        # Process request
        request_with_date = f"{row['request']} (Date of request: {request_date})"
        response = agent.process_request(request_with_date)

        # Update state
        report = generate_financial_report(request_date)
        current_cash = report["cash_balance"]
        current_inventory = report["inventory_value"]

        results.append(
            {
                "request_id": idx + 1,
                "request_date": request_date,
                "cash_balance": current_cash,
                "inventory_value": current_inventory,
                "response": response,
            }
        )

    # Final report
    final_date = quote_requests_sample["request_date"].max().strftime("%Y-%m-%d")
    final_report = generate_financial_report(final_date)
    print("\n===== FINAL FINANCIAL REPORT =====")
    print(f"Final Cash: ${final_report['cash_balance']:.2f}")
    print(f"Final Inventory: ${final_report['inventory_value']:.2f}")

    # Save results
    pd.DataFrame(results).to_csv("test_results.csv", index=False)
    return results


if __name__ == "__main__":
    results = run_test_scenarios()
