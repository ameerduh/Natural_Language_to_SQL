# NL → SQL Web Application

A web application that converts natural language questions into SQL queries using an LLM (Large Language Model). Users can ask questions in plain English and get database results instantly.

## 🎯 Project Features

| Feature | Description |
|---------|-------------|
| **SQL Schema Design** | Well-structured database with `customers` and `products` tables |
| **SQL Database** | SQLite database with 200 customers and 200 products |
| **NL to SQL Conversion** | LLM converts natural language to SQL and prints the resulting query |
| **Role-Based Access** | Distinguishes between **Admin** (full access) and **Customer** (limited to own data) |
| **Read-Only Policy** | Enforces read-only SQL policy (only SELECT queries - the **R** in CRUD) |
| **Result Display** | Returns and displays query results in a clean web interface |
| **LLM Explanations** | Generates creative, user-friendly explanations of the results |

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Internet connection (for LLM API access)

### Run the Application

```bash
python web.py
```

Then open your browser to: **http://localhost:5000**

That's it! The application will:
1. Install dependencies if needed
2. Create and seed the database automatically
3. Connect to the LLM API
4. Start the web server

## 📁 Project Structure

```
SQL-Project-UI-openAI/
├── config.py             # Configuration (API keys, database path)
├── requirements.txt      # Python dependencies (flask, openai)
├── web.py                # Main Flask application - run this!
├── app/                  # Application modules
│   ├── __init__.py       # Package initializer
│   ├── auth.py           # Authentication & role management
│   ├── db.py             # Database schema & seeding (200 customers, 200 products)
│   ├── explain.py        # LLM-powered creative result explanations
│   ├── llm_nl2sql.py     # LLM-based NL to SQL conversion
│   ├── policy.py         # Read-only & role-based security
│   └── render.py         # Value formatting (prices, etc.)
├── static/               # Frontend assets
│   ├── css/style.css     # Application styles
│   └── js/
│       ├── chat.js       # Chat interface logic
│       └── login.js      # Login page logic
└── templates/            # HTML templates
    ├── index.html        # Login/home page
    └── chat.html         # Chat interface
```

## 🔧 Configuration

Edit `config.py` to set your API credentials:

```python
OPENAI_BASE_URL = "your_api_base_url"
OPENAI_API_KEY = "your_api_key"
OPENAI_MODEL_NAME = "gpt-3.5-turbo"  # or your preferred model
```

## 🏗️ Database Schema

### Customers Table (200 records)
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Full name |
| email | TEXT | Unique email |
| phone | TEXT | Phone number |
| city | TEXT | City (42 cities) |
| job | TEXT | Occupation (40 jobs) |
| age | INTEGER | Age (18-75) |
| gender | TEXT | Male/Female |

### Products Table (200 records)
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Product name |
| category | TEXT | Category (Electronics, Clothing, Books, Home & Kitchen, Sports & Outdoors, Beauty) |
| price_cents | INTEGER | Price in cents |
| stock_qty | INTEGER | Stock quantity |
| description | TEXT | Product description |

## 👥 User Roles

### Admin
- Full access to all customers and products
- Can run any SELECT query
- Can view all customer information

### Customer
- Can view all products (public catalog)
- Can only view their **own** customer information
- Cannot access other customers' data

## 🔒 Security Features

1. **Read-Only Enforcement**: Only SELECT queries are allowed
2. **Role-Based Access Control**: Customers cannot see other customers' data
3. **Password Protection**: Password hashes are never exposed in queries
4. **SQL Injection Prevention**: LLM generates safe, parameterized queries

## 💡 Example Questions

**Admin:**
- "How many customers are there?"
- "Show all products under $100"
- "List customers from New York"
- "What's the most expensive product?"
- "Show customers who are Software Engineers"
- "Average age of customers by city"

**Customer:**
- "Show my info"
- "What products are available?"
- "Show Electronics products"
- "What's the cheapest item?"

## 🛠️ Technology Stack

- **Backend**: Python 3.8+ with Flask
- **Database**: SQLite (auto-created)
- **LLM**: OpenAI-compatible API
- **Frontend**: HTML, CSS, JavaScript

## 📝 License

This project is for educational purposes.
