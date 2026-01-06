"""
LLM-based Natural Language to SQL conversion using OpenAI-compatible API.
The LLM handles everything: typos, complex queries, SQL generation, and explanations.
No hardcoded rules or fallbacks - pure LLM-driven approach.
"""
import re
import os
from app.db import get_connection

# Import configuration
try:
    from config import OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL_NAME, validate_config
except ImportError:
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")
    validate_config = lambda: []

# Import OpenAI client
try:
    from openai import OpenAI
    OPENAI_API_AVAILABLE = True
except ImportError:
    OPENAI_API_AVAILABLE = False
    raise ImportError("OpenAI library required! Install with: pip install openai")

MODEL_NAME = OPENAI_MODEL_NAME
_openai_client = None


def get_schema_info():
    """Get database schema information for the LLM prompt."""
    conn = get_connection()
    cursor = conn.cursor()
    
    schema = {
        "tables": {
            "customers": {
                "columns": [
                    "id (INTEGER PRIMARY KEY)",
                    "name (TEXT) - customer full name",
                    "email (TEXT UNIQUE) - customer email address",
                    "phone (TEXT) - customer phone number",
                    "city (TEXT) - city where customer lives",
                    "job (TEXT) - customer's occupation/profession",
                    "age (INTEGER) - customer's age in years",
                    "gender (TEXT) - 'Male' or 'Female'"
                ],
                "note": "NEVER include password_hash in any query - it is internal only",
                "description": "Customer accounts - 200 customers in database"
            },
            "products": {
                "columns": [
                    "id (INTEGER PRIMARY KEY)",
                    "name (TEXT) - product name",
                    "category (TEXT) - product category like 'Electronics', 'Clothing', etc.",
                    "price_cents (INTEGER) - price in cents (e.g., 249900 = $2,499.00)",
                    "stock_qty (INTEGER) - quantity in stock",
                    "description (TEXT) - product description"
                ],
                "description": "Product catalog - PUBLIC data, everyone can see all products"
            }
        }
    }
    
    # Get sample categories
    cursor.execute("SELECT DISTINCT category FROM products LIMIT 6")
    categories = [row["category"] for row in cursor.fetchall()]
    schema["sample_categories"] = categories
    
    # Get counts
    cursor.execute("SELECT COUNT(*) as count FROM customers")
    schema["customer_count"] = cursor.fetchone()["count"]
    cursor.execute("SELECT COUNT(*) as count FROM products")
    schema["product_count"] = cursor.fetchone()["count"]
    
    conn.close()
    return schema


def format_schema_prompt(schema):
    """Format schema information for the LLM prompt."""
    prompt = "Database Schema:\n"
    for table_name, table_info in schema["tables"].items():
        prompt += f"\n{table_name} ({table_info['description']}):\n"
        for col in table_info["columns"]:
            prompt += f"  - {col}\n"
    
    if "sample_categories" in schema:
        prompt += f"\nSample categories: {', '.join(schema['sample_categories'])}\n"
    
    prompt += f"\nDatabase contains {schema.get('customer_count', 0)} customers and {schema.get('product_count', 0)} products.\n"
    
    return prompt


def load_model():
    """Initialize OpenAI-compatible API client."""
    global _openai_client
    
    if _openai_client is None:
        if not OPENAI_API_AVAILABLE:
            raise RuntimeError("OpenAI library not available. Install with: pip install openai")
        
        # Validate configuration
        config_errors = validate_config() if callable(validate_config) else []
        if config_errors:
            print("\n" + "=" * 60)
            print("❌ Configuration Error")
            print("=" * 60)
            for error in config_errors:
                print(f"   - {error}")
            print()
            print("📝 Setup Instructions:")
            print("   1. Copy .env.example to .env")
            print("   2. Set your OPENAI_API_KEY and OPENAI_BASE_URL")
            print()
            print("=" * 60)
            raise RuntimeError("Missing required configuration. Check .env file.")
        
        print("🌐 Connecting to AI model...")
        
        _openai_client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
        print(f"✓ Connected to: {OPENAI_BASE_URL}")
        print(f"✓ Using model: {MODEL_NAME}")
    
    return True


def extract_sql_from_response(response):
    """Extract SQL queries from LLM response."""
    queries = []
    
    # Look for SQL code blocks first
    sql_blocks = re.findall(r'```sql\s*(.*?)\s*```', response, re.DOTALL | re.IGNORECASE)
    if sql_blocks:
        for block in sql_blocks:
            block_queries = split_into_queries(block)
            queries.extend(block_queries)
    
    # If no code blocks, look for SELECT statements directly
    if not queries:
        cleaned = re.sub(r'^```\w*\n?', '', response, flags=re.IGNORECASE)
        cleaned = re.sub(r'\n?```$', '', cleaned, flags=re.IGNORECASE)
        queries = split_into_queries(cleaned)
    
    # Clean up queries
    cleaned_queries = []
    for sql in queries:
        sql = sql.strip().rstrip(';').strip()
        if sql and (sql.upper().startswith('SELECT') or sql.upper().startswith('WITH')):
            cleaned_queries.append(sql)
    
    return cleaned_queries if cleaned_queries else None


def split_into_queries(text):
    """Split text into individual SQL queries."""
    queries = []
    
    # Split by semicolons
    parts = re.split(r';\s*\n?', text)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        # Find SELECT statements
        select_pattern = r'(SELECT.*?)(?=\s*(?:SELECT|$))'
        matches = re.findall(select_pattern, part, re.DOTALL | re.IGNORECASE)
        
        if matches:
            queries.extend(matches)
        elif part.upper().startswith('SELECT') or part.upper().startswith('WITH'):
            queries.append(part)
    
    # Try splitting by numbered patterns
    if len(queries) == 0:
        parts = re.split(r'(?:\n\s*\n|\d+\.\s*|Query\s+\d+:\s*)', text, flags=re.IGNORECASE)
        for part in parts:
            part = part.strip()
            if part and (part.upper().startswith('SELECT') or part.upper().startswith('WITH')):
                queries.append(part)
    
    return queries


def generate_sql_with_llm(question, role, customer_id=None):
    """Generate SQL using LLM - handles everything including typos and complex queries."""
    try:
        if not load_model():
            raise RuntimeError("LLM model not available.")
    except Exception as e:
        error_msg = str(e).lower()
        if any(x in error_msg for x in ["token", "authentication", "401", "api key", "configuration"]):
            print("\n" + "=" * 60)
            print("❌ API Configuration Required")
            print("=" * 60)
            print()
            print("📝 Setup Instructions:")
            print("   1. Copy .env.example to .env")
            print("   2. Set OPENAI_BASE_URL and OPENAI_API_KEY")
            print()
            print("=" * 60)
        raise
    
    schema = get_schema_info()
    schema_prompt = format_schema_prompt(schema)
    
    # Build role context
    if role == "customer":
        role_context = f"""ROLE: CUSTOMER (ID: {customer_id})
PERMISSIONS:
- ✅ CAN view ALL products (name, category, price, stock, description)
- ✅ CAN view ONLY YOUR OWN customer info (your name, email, phone, city, job, age, gender)
- ❌ CANNOT view OTHER customers' data (this is PRIVATE)
- ❌ CANNOT see password_hash ever
- For customer data: ALWAYS filter by id = {customer_id}"""
    else:
        role_context = """ROLE: ADMIN (Full Access)
PERMISSIONS:
- ✅ CAN view ALL products data
- ✅ CAN view ALL customers data (names, emails, phones, cities, jobs, ages, genders)
- ✅ CAN run any SELECT query
- ❌ CANNOT see password_hash ever"""
    
    # Comprehensive LLM prompt - LLM handles EVERYTHING
    prompt = f"""You are an expert SQL developer. Convert the natural language question into SQLite SQL query/queries.
The LLM handles everything: understanding intent, correcting typos, and generating accurate SQL.

{schema_prompt}

{role_context}

CRITICAL RULES:
1. Generate ONLY SELECT queries (read-only database)
2. NEVER expose password_hash column
3. Prices are stored in CENTS (price_cents). Convert dollar amounts: $5 = 500 cents, $10.50 = 1050 cents
4. Use price_cents directly in SELECT (formatting is done by the app)
5. For customer role queries on customers table: ALWAYS use WHERE id = {customer_id if role == 'customer' else 'the_customer_id'}
6. Handle typos intelligently (e.g., "prodcuts" = products, "custmers" = customers)
7. Understand synonyms: items/goods = products, clients/users = customers
8. For multiple questions, generate multiple SQL queries (separated by newlines or numbered)
9. Use proper SQL functions: COUNT, SUM, AVG, MIN, MAX, GROUP BY, ORDER BY, LIMIT
10. For text matching use single quotes: WHERE category = 'Electronics'

PRICE vs QUANTITY:
- PRICE indicators: $, dollar, dollars, price, cost, worth, expensive, cheap
- QUANTITY indicators: "how many", stock, units, available, left, remaining, count, number
- Default: If no explicit price indicator, treat numbers as quantity

OUTPUT: Return SQL queries. You may use ```sql ... ``` blocks or plain text.
Put actual values in SQL (no placeholders). Example: WHERE price_cents < 5000 (not WHERE price_cents < ?)

Question: {question}

SQL Query:"""
    
    try:
        response = _openai_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
            temperature=0.1,
            top_p=0.9,
        )
        
        # Extract response content
        if hasattr(response, "choices") and len(response.choices) > 0:
            response_text = response.choices[0].message.content
        elif isinstance(response, dict) and "choices" in response:
            response_text = response["choices"][0]["message"]["content"]
        else:
            response_text = str(response)
        
        # Extract SQL
        if "SQL Query:" in response_text:
            response_text = response_text.split("SQL Query:")[-1].strip()
        elif "SQL:" in response_text:
            response_text = response_text.split("SQL:")[-1].strip()
        
        sql_queries = extract_sql_from_response(response_text)
        
        if not sql_queries:
            # Try to extract any SELECT statement as fallback
            select_match = re.search(r'(SELECT.*?)(?:\n\n|\Z)', response_text, re.DOTALL | re.IGNORECASE)
            if select_match:
                sql_queries = [select_match.group(1).strip()]
            else:
                print(f"⚠️ Could not extract SQL from response: {response_text[:200]}...")
                return None, None, None
        
        # Validate queries
        validated_queries = []
        dangerous = ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'CREATE', 'TRUNCATE']
        for sql in sql_queries:
            sql_upper = sql.upper().strip()
            if not (sql_upper.startswith('SELECT') or sql_upper.startswith('WITH')):
                continue
            if any(d in sql_upper for d in dangerous):
                continue
            validated_queries.append(sql)
        
        if not validated_queries:
            return None, None, None
        
        # No parameters needed - LLM generates SQL with actual values
        params_list = [() for _ in validated_queries]
        
        return validated_queries, params_list, "llm_generated"
    
    except Exception as e:
        print(f"❌ Error generating SQL: {e}")
        raise


def convert_nl_to_sql(nl_question, role, customer_id=None):
    """
    Convert natural language question to SQL using LLM.
    LLM handles everything: typos, intent, SQL generation.
    
    Args:
        nl_question: Natural language question
        role: "admin" or "customer"
        customer_id: Customer ID if role is customer
    
    Returns:
        (sql_queries, params_list, intent_name) or (None, None, None) on failure
    """
    if not nl_question or not nl_question.strip():
        return None, None, None
    
    try:
        return generate_sql_with_llm(nl_question, role, customer_id)
    except Exception as e:
        print(f"❌ Failed to generate SQL: {e}")
        return None, None, None


def clear_conversation_history():
    """No-op: conversation history not used."""
    pass


def get_example_questions(role):
    """
    Get example questions for a role.
    Returns dynamic suggestions based on schema.
    """
    # Get schema for dynamic suggestions
    try:
        schema = get_schema_info()
        categories = schema.get("sample_categories", ["Electronics", "Clothing"])[:3]
    except:
        categories = ["Electronics", "Clothing"]
    
    if role == "admin":
        return [
            "How many customers are there?",
            "List all customers",
            "Show customers from New York",
            "What is the average age of customers?",
            "Show me all products",
            f"Show {categories[0]} products" if categories else "Show Electronics products",
            "What's the most expensive product?",
            "Show products under $100",
            "How many products are in stock?",
            "List customers who are Engineers",
        ]
    else:
        return [
            "Show my info",
            "What is my email?",
            "What city am I from?",
            "Show all products",
            "List products under $50",
            f"Show {categories[0]} products" if categories else "Show Electronics products",
            "What's the cheapest product?",
            "Which products are in stock?",
            "How many products are there?",
            "Show me product categories",
        ]
