"""
Explanation module: generate creative, insightful explanations using LLM.
The LLM creates engaging, intelligent explanations of query results.
"""
import os
from app.render import cents_to_dollars

# Import configuration
try:
    from config import OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL_NAME
except ImportError:
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")

# Import OpenAI client
try:
    from openai import OpenAI
    OPENAI_API_AVAILABLE = True
except ImportError:
    OPENAI_API_AVAILABLE = False

_openai_client = None


def safe_get(row, key, default=None):
    """Safely get value from row (works with both dict and sqlite3.Row)."""
    try:
        if hasattr(row, 'get'):
            return row.get(key, default)
        else:
            return row[key] if key in row.keys() else default
    except (KeyError, IndexError, TypeError):
        return default


def get_openai_client():
    """Get or create OpenAI client for explanations."""
    global _openai_client
    if _openai_client is None and OPENAI_API_AVAILABLE and OPENAI_BASE_URL and OPENAI_API_KEY:
        _openai_client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
    return _openai_client


def analyze_data(rows, column_names):
    """Analyze data to extract insights for the LLM."""
    if not rows:
        return {}
    
    insights = {
        "row_count": len(rows),
        "columns": column_names,
    }
    
    # Analyze numeric columns
    for col in column_names:
        col_lower = col.lower()
        values = [safe_get(r, col, None) for r in rows if safe_get(r, col, None) is not None]
        
        if not values:
            continue
            
        # Check if numeric
        numeric_values = [v for v in values if isinstance(v, (int, float))]
        if numeric_values:
            if "price" in col_lower or "cents" in col_lower:
                # Price column
                insights["price_stats"] = {
                    "min": cents_to_dollars(min(numeric_values)),
                    "max": cents_to_dollars(max(numeric_values)),
                    "avg": cents_to_dollars(int(sum(numeric_values) / len(numeric_values))),
                    "total": cents_to_dollars(sum(numeric_values)),
                }
            elif "stock" in col_lower or "qty" in col_lower:
                # Stock column
                in_stock = sum(1 for v in numeric_values if v > 0)
                out_of_stock = sum(1 for v in numeric_values if v == 0)
                low_stock = sum(1 for v in numeric_values if 0 < v <= 10)
                insights["stock_stats"] = {
                    "total_units": sum(numeric_values),
                    "in_stock": in_stock,
                    "out_of_stock": out_of_stock,
                    "low_stock": low_stock,
                }
            elif "age" in col_lower:
                # Age column
                insights["age_stats"] = {
                    "min": min(numeric_values),
                    "max": max(numeric_values),
                    "avg": round(sum(numeric_values) / len(numeric_values), 1),
                }
            elif "count" in col_lower or "total" in col_lower:
                insights["count_value"] = numeric_values[0] if len(numeric_values) == 1 else sum(numeric_values)
        
        # Check for categorical data
        string_values = [str(v) for v in values if v and not isinstance(v, (int, float))]
        if string_values:
            unique = set(string_values)
            if len(unique) <= 20:  # Only show distribution for reasonable categories
                if "category" in col_lower:
                    insights["category_distribution"] = {cat: string_values.count(cat) for cat in unique}
                elif "city" in col_lower:
                    insights["city_distribution"] = {city: string_values.count(city) for city in list(unique)[:10]}
                elif "job" in col_lower:
                    insights["job_distribution"] = {job: string_values.count(job) for job in list(unique)[:10]}
                elif "gender" in col_lower:
                    insights["gender_distribution"] = {g: string_values.count(g) for g in unique}
    
    return insights


def format_sample_data(rows, column_names, max_rows=5):
    """Format sample data for LLM context."""
    if not rows:
        return "No data"
    
    formatted = []
    for i, row in enumerate(rows[:max_rows]):
        row_data = {}
        for col in column_names:
            value = safe_get(row, col, "N/A")
            # Format price columns
            if ("price" in col.lower() or "cents" in col.lower()) and isinstance(value, (int, float)):
                value = cents_to_dollars(value)
            row_data[col] = value
        formatted.append(str(row_data))
    
    result = "\n".join(formatted)
    if len(rows) > max_rows:
        result += f"\n... and {len(rows) - max_rows} more records"
    
    return result


def generate_llm_explanation(rows, column_names, sql, role):
    """Generate a creative, insightful explanation using LLM."""
    client = get_openai_client()
    if not client:
        return None
    
    num_rows = len(rows)
    insights = analyze_data(rows, column_names)
    sample_data = format_sample_data(rows, column_names)
    
    # Build a rich prompt for creative explanation
    prompt = f"""You are a friendly, insightful data analyst assistant. Generate an engaging, creative explanation of these database query results.

**Query Context:**
- SQL: {sql}
- Records returned: {num_rows}
- Columns: {', '.join(column_names)}
- User role: {role}

**Data Insights:**
{str(insights)}

**Sample Data:**
{sample_data}

**Your Task:**
Write a creative, user-friendly explanation that:
1. 📊 Summarizes what was found in an engaging way
2. 💡 Highlights interesting patterns, trends, or notable findings
3. 🎯 Provides actionable insights or observations
4. ✨ Uses appropriate emojis and formatting for visual appeal
5. 🔮 Suggests what the user might want to explore next

**Style Guidelines:**
- Be conversational and friendly, like a helpful colleague
- Use bullet points or short paragraphs for readability
- Include specific numbers and percentages when relevant
- Make observations that show you understand the data
- End with a thoughtful follow-up suggestion

**Length:** 3-6 sentences, focused and insightful.

Generate the explanation now:"""

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.8,  # Higher temperature for more creative responses
        )
        
        if hasattr(response, "choices") and len(response.choices) > 0:
            return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"⚠️ LLM explanation error: {e}")
    
    return None


def explain_results(rows, column_names, intent_name, sql, role="admin"):
    """
    Generate an intelligent, creative explanation of the query results.
    Uses LLM for smart, engaging explanations.
    
    Args:
        rows: Query result rows
        column_names: List of column names
        intent_name: Query intent (not used, for compatibility)
        sql: The SQL query that was executed
        role: User role (admin/customer)
    
    Returns:
        str: Creative, user-friendly explanation of results
    """
    if not rows:
        return "🔍 **No results found!** Your search didn't match any records in the database. Try adjusting your criteria or ask a different question. 💡 *Tip: Try broader searches like 'show all products' or 'list customers'*"
    
    num_rows = len(rows)
    
    # Always try LLM for creative explanation
    llm_explanation = generate_llm_explanation(rows, column_names, sql, role)
    if llm_explanation:
        return llm_explanation
    
    # Fallback to smart analysis if LLM fails
    insights = analyze_data(rows, column_names)
    sql_lower = sql.lower()
    
    parts = []
    
    # Generate contextual response based on query type
    if "customers" in sql_lower:
        if insights.get("count_value"):
            count = insights["count_value"]
            parts.append(f"📊 **Customer Count:** Your database has **{count:,} customers**!")
            if count > 100:
                parts.append("That's a solid customer base to work with.")
        else:
            parts.append(f"👥 **Customer Data:** Retrieved **{num_rows:,} customer record(s)**.")
            
            if insights.get("gender_distribution"):
                gd = insights["gender_distribution"]
                parts.append(f"📈 Gender split: {', '.join([f'{g}: {c}' for g, c in gd.items()])}")
            
            if insights.get("age_stats"):
                age = insights["age_stats"]
                parts.append(f"🎂 Ages range from {age['min']} to {age['max']} (avg: {age['avg']})")
            
            if insights.get("city_distribution"):
                top_cities = sorted(insights["city_distribution"].items(), key=lambda x: x[1], reverse=True)[:3]
                parts.append(f"🏙️ Top cities: {', '.join([f'{c[0]} ({c[1]})' for c in top_cities])}")
    
    elif "products" in sql_lower:
        if insights.get("count_value"):
            count = insights["count_value"]
            parts.append(f"📦 **Product Catalog:** You have **{count:,} products** in your inventory!")
        else:
            parts.append(f"🛍️ **Products Found:** Retrieved **{num_rows:,} product(s)**.")
            
            if insights.get("price_stats"):
                ps = insights["price_stats"]
                parts.append(f"💰 Price range: {ps['min']} - {ps['max']} (avg: {ps['avg']})")
            
            if insights.get("stock_stats"):
                ss = insights["stock_stats"]
                parts.append(f"📊 Stock: {ss['in_stock']} in stock, {ss['out_of_stock']} out of stock")
                if ss["low_stock"] > 0:
                    parts.append(f"⚠️ Alert: {ss['low_stock']} products have low stock (≤10 units)")
            
            if insights.get("category_distribution"):
                cats = insights["category_distribution"]
                parts.append(f"🏷️ Categories: {', '.join([f'{k} ({v})' for k, v in list(cats.items())[:5]])}")
    
    else:
        parts.append(f"✅ **Query Complete:** Found **{num_rows:,} record(s)**.")
        
        if insights.get("price_stats"):
            ps = insights["price_stats"]
            parts.append(f"💰 Value: {ps['min']} to {ps['max']}")
    
    # Add follow-up suggestion
    if "customer" in sql_lower:
        parts.append("\n💡 *Try: 'Show customers by city' or 'Average age of customers'*")
    elif "product" in sql_lower:
        parts.append("\n💡 *Try: 'Most expensive products' or 'Out of stock items'*")
    else:
        parts.append("\n💡 *Ask another question to explore more insights!*")
    
    return "\n".join(parts)
