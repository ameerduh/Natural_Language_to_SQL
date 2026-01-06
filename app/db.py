"""
Database module: schema creation and seeding.
Two tables: customers and products with large realistic datasets.
"""
import sqlite3
import os
import random
import hashlib

# Import config if available, otherwise use default
try:
    from config import DB_PATH
except ImportError:
    DB_PATH = os.getenv("DB_PATH", "store.db")


def get_connection():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create database schema if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Drop old tables for clean schema
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS categories")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS customers")
    
    # CUSTOMERS table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            city TEXT NOT NULL,
            job TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    
    # PRODUCTS table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price_cents INTEGER NOT NULL,
            stock_qty INTEGER NOT NULL DEFAULT 0,
            description TEXT NOT NULL
        )
    """)
    
    # Create indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_price ON products(price_cents)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_city ON customers(city)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_job ON customers(job)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_age ON customers(age)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_gender ON customers(gender)")
    
    conn.commit()
    conn.close()


def hash_password(password):
    """Hash a password with salt."""
    salt = "fixed_salt_for_demo"
    return hashlib.sha256((password + salt).encode()).hexdigest() + ":" + salt


def seed_db():
    """Seed database with large realistic datasets - 200 customers and 200 products."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if already seeded
    cursor.execute("SELECT COUNT(*) as count FROM customers")
    if cursor.fetchone()["count"] > 0:
        conn.close()
        return
    
    # ===========================================
    # SEED 200 CUSTOMERS
    # ===========================================
    first_names_male = [
        "James", "Michael", "Robert", "David", "William", "Richard", "Joseph", "Thomas",
        "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Steven", "Andrew", "Joshua",
        "Kevin", "Brian", "Edward", "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan", "Jacob",
        "Gary", "Nicholas", "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon",
        "Benjamin", "Samuel", "Raymond", "Gregory", "Frank", "Alexander", "Patrick", "Jack",
        "Dennis", "Jerry", "Tyler", "Aaron", "Jose", "Adam", "Nathan", "Henry"
    ]
    
    first_names_female = [
        "Mary", "Patricia", "Jennifer", "Linda", "Barbara", "Elizabeth", "Susan", "Jessica",
        "Sarah", "Karen", "Lisa", "Nancy", "Betty", "Margaret", "Sandra", "Ashley", "Kimberly",
        "Emily", "Donna", "Michelle", "Dorothy", "Carol", "Amanda", "Melissa", "Deborah",
        "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia", "Kathleen", "Amy", "Angela",
        "Shirley", "Anna", "Brenda", "Pamela", "Emma", "Nicole", "Helen", "Samantha", "Katherine",
        "Christine", "Debra", "Rachel", "Carolyn", "Janet", "Catherine", "Maria", "Heather"
    ]
    
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White",
        "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young",
        "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
        "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts",
        "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker", "Cruz", "Edwards", "Collins",
        "Reyes", "Stewart", "Morris", "Morales", "Murphy", "Cook", "Rogers", "Gutierrez", "Ortiz",
        "Morgan", "Cooper", "Peterson", "Bailey", "Reed", "Kelly", "Howard", "Ramos", "Kim"
    ]
    
    cities = [
        "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
        "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville",
        "Fort Worth", "Columbus", "Charlotte", "Seattle", "Denver", "Boston",
        "Detroit", "Nashville", "Portland", "Las Vegas", "Memphis", "Louisville",
        "Baltimore", "Milwaukee", "Albuquerque", "Tucson", "Fresno", "Sacramento",
        "Atlanta", "Miami", "Oakland", "Minneapolis", "Cleveland", "Raleigh",
        "Tampa", "St. Louis", "Pittsburgh", "Cincinnati", "Orlando", "Kansas City"
    ]
    
    jobs = [
        "Software Engineer", "Teacher", "Nurse", "Accountant", "Marketing Manager",
        "Sales Representative", "Doctor", "Lawyer", "Graphic Designer", "Data Analyst",
        "Project Manager", "Financial Advisor", "HR Manager", "Electrician", "Plumber",
        "Chef", "Pharmacist", "Architect", "Civil Engineer", "Dentist",
        "Real Estate Agent", "Consultant", "Writer", "Photographer", "Mechanic",
        "Police Officer", "Firefighter", "Pilot", "Veterinarian", "Professor",
        "Web Developer", "Product Manager", "UX Designer", "Data Scientist", "DevOps Engineer",
        "Business Analyst", "Operations Manager", "Customer Service Rep", "Social Worker", "Psychologist"
    ]
    
    customers_data = []
    used_emails = set()
    
    for i in range(200):
        if i % 2 == 0:
            gender = "Male"
            first = random.choice(first_names_male)
        else:
            gender = "Female"
            first = random.choice(first_names_female)
        
        last = random.choice(last_names)
        name = f"{first} {last}"
        
        # Ensure unique email
        email_base = f"{first.lower()}.{last.lower()}"
        email = f"{email_base}{i}@email.com"
        while email in used_emails:
            email = f"{email_base}{random.randint(100, 999)}@email.com"
        used_emails.add(email)
        
        phone = f"+1-{random.randint(200, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        city = random.choice(cities)
        job = random.choice(jobs)
        age = random.randint(18, 75)
        pwd_hash = hash_password("pass123")
        customers_data.append((name, email, phone, city, job, age, gender, pwd_hash))
    
    cursor.executemany(
        "INSERT INTO customers (name, email, phone, city, job, age, gender, password_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        customers_data
    )
    
    # ===========================================
    # SEED 200 PRODUCTS
    # ===========================================
    products_data = [
        # Electronics (40 products)
        ("MacBook Pro 16\"", "Electronics", 249900, 15, "Apple M3 Pro chip, 18GB RAM, 512GB SSD"),
        ("MacBook Pro 14\"", "Electronics", 199900, 20, "Apple M3 chip, 16GB RAM, 512GB SSD"),
        ("MacBook Air 15\"", "Electronics", 129900, 25, "Apple M2 chip, 8GB RAM, 256GB SSD"),
        ("MacBook Air 13\"", "Electronics", 99900, 30, "Apple M2 chip, 8GB RAM, 256GB SSD"),
        ("Dell XPS 15", "Electronics", 159900, 12, "Intel Core i7, 32GB RAM, 1TB SSD, 4K OLED"),
        ("Dell XPS 13", "Electronics", 119900, 18, "Intel Core i7, 16GB RAM, 512GB SSD"),
        ("HP Spectre x360", "Electronics", 139900, 14, "2-in-1 convertible, Intel i7, 16GB RAM"),
        ("Lenovo ThinkPad X1", "Electronics", 169900, 10, "Carbon Gen 11, Intel i7, 32GB RAM"),
        ("ASUS ROG Gaming Laptop", "Electronics", 189900, 8, "RTX 4070, AMD Ryzen 9, 32GB RAM"),
        ("Gaming PC RTX 4090", "Electronics", 349900, 5, "Custom built, RTX 4090, 64GB RAM, 2TB SSD"),
        ("Gaming PC RTX 4080", "Electronics", 249900, 8, "Custom built, RTX 4080, 32GB RAM"),
        ("iPhone 15 Pro Max", "Electronics", 119900, 40, "256GB, Titanium, A17 Pro chip"),
        ("iPhone 15 Pro", "Electronics", 99900, 50, "256GB, Titanium, A17 Pro chip"),
        ("iPhone 15", "Electronics", 79900, 60, "128GB, Dynamic Island, A16 Bionic"),
        ("Samsung Galaxy S24 Ultra", "Electronics", 129900, 35, "512GB, S Pen, 200MP camera"),
        ("Samsung Galaxy S24+", "Electronics", 99900, 40, "256GB, AI features, 50MP camera"),
        ("Google Pixel 8 Pro", "Electronics", 99900, 30, "256GB, AI camera, 7 years updates"),
        ("Google Pixel 8", "Electronics", 69900, 45, "128GB, AI features, great camera"),
        ("iPad Pro 12.9\"", "Electronics", 109900, 25, "M2 chip, 256GB, Liquid Retina XDR"),
        ("iPad Pro 11\"", "Electronics", 79900, 30, "M2 chip, 128GB, ProMotion display"),
        ("iPad Air", "Electronics", 59900, 40, "M1 chip, 64GB, 10.9\" Liquid Retina"),
        ("Samsung Galaxy Tab S9", "Electronics", 84900, 20, "Snapdragon 8 Gen 2, 256GB"),
        ("Apple Watch Ultra 2", "Electronics", 79900, 25, "49mm titanium, GPS + Cellular"),
        ("Apple Watch Series 9", "Electronics", 39900, 50, "45mm, GPS, always-on display"),
        ("Samsung Galaxy Watch 6", "Electronics", 34900, 40, "44mm, health monitoring"),
        ("Sony WH-1000XM5", "Electronics", 34900, 60, "Premium noise-cancelling headphones"),
        ("AirPods Pro 2", "Electronics", 24900, 80, "Active noise cancellation, USB-C"),
        ("AirPods Max", "Electronics", 54900, 20, "Over-ear, spatial audio, premium"),
        ("Bose QuietComfort Ultra", "Electronics", 42900, 30, "Noise cancelling, immersive audio"),
        ("Samsung 75\" OLED TV", "Electronics", 249900, 6, "4K OLED, Smart TV, Dolby Atmos"),
        ("Samsung 65\" OLED TV", "Electronics", 179900, 10, "4K OLED, Smart TV, gaming mode"),
        ("LG 65\" OLED TV", "Electronics", 159900, 12, "4K OLED, webOS, perfect blacks"),
        ("LG 55\" OLED TV", "Electronics", 119900, 15, "4K OLED, AI Picture Pro"),
        ("Sony 65\" Bravia XR", "Electronics", 149900, 8, "Cognitive Processor XR, 4K"),
        ("USB-C Hub", "Electronics", 4999, 100, "7-in-1, 4K HDMI, USB 3.0 ports"),
        ("USB-C Cable 6ft", "Electronics", 1499, 200, "Braided, fast charging, durable"),
        ("Wireless Charger", "Electronics", 2999, 80, "15W fast charging, Qi compatible"),
        ("Power Bank 20000mAh", "Electronics", 4999, 70, "Fast charging, USB-C, compact"),
        ("Mechanical Keyboard", "Electronics", 12999, 40, "RGB, Cherry MX switches, wireless"),
        ("Gaming Mouse", "Electronics", 7999, 50, "25600 DPI, RGB, programmable"),
        
        # Clothing (40 products)
        ("Canada Goose Expedition", "Clothing", 149900, 8, "Expedition Parka, -30°C rating"),
        ("Canada Goose Chilliwack", "Clothing", 99500, 12, "Bomber jacket, coyote fur hood"),
        ("North Face Nuptse", "Clothing", 32900, 30, "700-fill down, iconic puffer"),
        ("North Face Thermoball", "Clothing", 22900, 35, "Synthetic insulation, packable"),
        ("Patagonia Down Sweater", "Clothing", 22900, 40, "800-fill down, recycled materials"),
        ("Arc'teryx Atom LT", "Clothing", 25900, 25, "Lightweight insulated jacket"),
        ("Moncler Maya Jacket", "Clothing", 159500, 6, "Down jacket, iconic style"),
        ("Burberry Trench Coat", "Clothing", 219900, 5, "Heritage, gabardine cotton"),
        ("Hugo Boss Suit", "Clothing", 79900, 15, "Slim fit wool, Italian craftsmanship"),
        ("Ralph Lauren Blazer", "Clothing", 49900, 20, "Navy, gold buttons, classic"),
        ("Levi's 501 Jeans", "Clothing", 7900, 100, "Original fit, 100% cotton denim"),
        ("Levi's 511 Slim Jeans", "Clothing", 6900, 90, "Slim fit, stretch denim"),
        ("Nike Air Jordan 1", "Clothing", 17900, 40, "High OG, leather, iconic"),
        ("Nike Air Force 1", "Clothing", 10900, 60, "White, leather, classic"),
        ("Nike Dunk Low", "Clothing", 10900, 55, "Retro, various colorways"),
        ("Adidas Ultraboost", "Clothing", 18900, 45, "Running, Boost midsole"),
        ("Adidas Stan Smith", "Clothing", 8500, 70, "Classic tennis shoe, white/green"),
        ("New Balance 990v6", "Clothing", 18500, 30, "Made in USA, premium"),
        ("Gucci GG Belt", "Clothing", 49900, 15, "Leather, iconic buckle"),
        ("Louis Vuitton Belt", "Clothing", 59900, 10, "Monogram, genuine leather"),
        ("Ray-Ban Aviator", "Clothing", 15900, 50, "Classic, polarized lenses"),
        ("Ray-Ban Wayfarer", "Clothing", 15900, 45, "Iconic style, UV protection"),
        ("Oakley Holbrook", "Clothing", 15900, 35, "Sports, Prizm lenses"),
        ("Polo Ralph Lauren Shirt", "Clothing", 9900, 80, "Cotton mesh, signature pony"),
        ("Tommy Hilfiger Hoodie", "Clothing", 8900, 60, "Classic pullover, logo"),
        ("Calvin Klein T-Shirt", "Clothing", 3900, 120, "Cotton, logo, comfortable"),
        ("Lacoste Polo", "Clothing", 9500, 55, "Piqué cotton, crocodile logo"),
        ("Timberland 6-inch Boots", "Clothing", 18900, 35, "Waterproof, premium leather"),
        ("Dr. Martens 1460", "Clothing", 16900, 40, "8-eye boot, iconic"),
        ("Converse Chuck Taylor", "Clothing", 5500, 100, "High top, canvas, classic"),
        ("Vans Old Skool", "Clothing", 6500, 90, "Skate shoe, side stripe"),
        ("Basic Cotton T-Shirt", "Clothing", 1499, 200, "100% cotton, various colors"),
        ("Premium Hoodie", "Clothing", 4999, 80, "Fleece lined, comfortable"),
        ("Chino Pants", "Clothing", 4999, 70, "Slim fit, stretch cotton"),
        ("Cotton Socks 6-Pack", "Clothing", 1299, 150, "Breathable, cushioned"),
        ("Wool Beanie", "Clothing", 2499, 100, "Merino wool, warm"),
        ("Leather Wallet", "Clothing", 4999, 60, "Bifold, genuine leather"),
        ("Canvas Backpack", "Clothing", 5999, 50, "Laptop compartment, durable"),
        ("Silk Tie", "Clothing", 6999, 40, "Handmade, various patterns"),
        ("Cashmere Scarf", "Clothing", 12999, 25, "100% cashmere, soft"),
        
        # Books (30 products)
        ("Clean Code", "Books", 4499, 80, "Robert Martin, software craftsmanship"),
        ("The Pragmatic Programmer", "Books", 4999, 70, "20th anniversary edition"),
        ("Design Patterns", "Books", 5499, 50, "Gang of Four, classic"),
        ("System Design Interview", "Books", 3999, 90, "Alex Xu, insider's guide"),
        ("Cracking the Coding Interview", "Books", 3499, 100, "189 programming questions"),
        ("Introduction to Algorithms", "Books", 9999, 40, "MIT Press, CLRS textbook"),
        ("Structure and Interpretation", "Books", 6999, 35, "Computer Programs, SICP"),
        ("The Art of Computer Programming", "Books", 19999, 15, "Knuth, complete set"),
        ("Atomic Habits", "Books", 2499, 120, "James Clear, tiny changes"),
        ("The Psychology of Money", "Books", 2299, 100, "Morgan Housel, timeless lessons"),
        ("Thinking Fast and Slow", "Books", 1999, 90, "Daniel Kahneman, decisions"),
        ("Sapiens", "Books", 2199, 85, "Yuval Harari, human history"),
        ("Homo Deus", "Books", 2199, 75, "Yuval Harari, future of humanity"),
        ("21 Lessons for 21st Century", "Books", 2199, 70, "Yuval Harari, modern world"),
        ("Steve Jobs Biography", "Books", 2999, 60, "Walter Isaacson, authorized"),
        ("Elon Musk Biography", "Books", 3299, 80, "Walter Isaacson, latest"),
        ("The Lean Startup", "Books", 2699, 75, "Eric Ries, innovation"),
        ("Zero to One", "Books", 2499, 85, "Peter Thiel, startups"),
        ("Good to Great", "Books", 2799, 65, "Jim Collins, business classic"),
        ("The Innovator's Dilemma", "Books", 2999, 55, "Clayton Christensen"),
        ("Dune", "Books", 1899, 100, "Frank Herbert, sci-fi epic"),
        ("1984", "Books", 1499, 120, "George Orwell, dystopian classic"),
        ("Brave New World", "Books", 1499, 90, "Aldous Huxley, dystopian"),
        ("The Great Gatsby", "Books", 1299, 110, "F. Scott Fitzgerald"),
        ("To Kill a Mockingbird", "Books", 1499, 95, "Harper Lee, classic"),
        ("Pride and Prejudice", "Books", 999, 80, "Jane Austen, romance classic"),
        ("The Catcher in the Rye", "Books", 1399, 85, "J.D. Salinger"),
        ("Harry Potter Complete Set", "Books", 9999, 40, "J.K. Rowling, 7 books"),
        ("Lord of the Rings Set", "Books", 4999, 50, "J.R.R. Tolkien, trilogy"),
        ("The Hobbit", "Books", 1699, 70, "J.R.R. Tolkien, adventure"),
        
        # Home & Kitchen (40 products)
        ("Dyson V15 Detect", "Home & Kitchen", 74900, 20, "Cordless vacuum, laser detection"),
        ("Dyson V12 Detect", "Home & Kitchen", 64900, 25, "Lightweight, powerful suction"),
        ("Dyson Airwrap", "Home & Kitchen", 59900, 15, "Multi-styler, all attachments"),
        ("Dyson Supersonic", "Home & Kitchen", 42900, 25, "Hair dryer, intelligent heat"),
        ("Dyson Pure Cool", "Home & Kitchen", 54900, 18, "Air purifier + fan, HEPA"),
        ("Roomba j9+", "Home & Kitchen", 99900, 10, "Self-emptying, obstacle avoid"),
        ("Roomba i7+", "Home & Kitchen", 79900, 15, "Smart mapping, auto-empty"),
        ("KitchenAid Artisan", "Home & Kitchen", 44900, 25, "Stand mixer, 5-quart"),
        ("KitchenAid Pro", "Home & Kitchen", 54900, 15, "Professional, 6-quart"),
        ("Vitamix A3500", "Home & Kitchen", 64900, 12, "Blender, touchscreen"),
        ("Vitamix E310", "Home & Kitchen", 34900, 20, "Blender, 10 speeds"),
        ("Breville Barista Express", "Home & Kitchen", 69900, 15, "Espresso, built-in grinder"),
        ("Breville Barista Touch", "Home & Kitchen", 99900, 8, "Espresso, touchscreen"),
        ("Nespresso Vertuo Plus", "Home & Kitchen", 17900, 40, "Coffee maker, crema"),
        ("Nespresso Lattissima", "Home & Kitchen", 39900, 25, "Espresso + milk frother"),
        ("Le Creuset Dutch Oven", "Home & Kitchen", 37900, 30, "5.5qt, enameled cast iron"),
        ("Le Creuset Skillet", "Home & Kitchen", 19900, 35, "10.25\", enameled cast iron"),
        ("All-Clad D5 Set", "Home & Kitchen", 89900, 10, "10-piece, stainless steel"),
        ("All-Clad Frying Pan", "Home & Kitchen", 14900, 40, "12\", stainless, non-stick"),
        ("Instant Pot Duo Plus", "Home & Kitchen", 12999, 50, "9-in-1, 6-quart"),
        ("Instant Pot Pro", "Home & Kitchen", 16999, 35, "10-in-1, 6-quart"),
        ("Ninja Foodi", "Home & Kitchen", 19999, 30, "Pressure cooker + air fryer"),
        ("Air Fryer XL", "Home & Kitchen", 12999, 45, "5.8-quart, digital"),
        ("Philips Hue Starter Kit", "Home & Kitchen", 19999, 35, "4 bulbs + bridge, smart"),
        ("Philips Hue Light Strip", "Home & Kitchen", 7999, 50, "6.6ft, 16M colors"),
        ("Nest Thermostat", "Home & Kitchen", 24999, 25, "Smart, energy saving"),
        ("Ring Video Doorbell", "Home & Kitchen", 19999, 40, "1080p HD, two-way talk"),
        ("August Smart Lock", "Home & Kitchen", 22999, 30, "Keyless entry, app control"),
        ("Sonos One", "Home & Kitchen", 21999, 35, "Smart speaker, voice control"),
        ("Sonos Beam", "Home & Kitchen", 44999, 20, "Soundbar, Dolby Atmos"),
        ("Coffee Mug Set", "Home & Kitchen", 2499, 100, "4-pack, ceramic, 12oz"),
        ("Wine Glass Set", "Home & Kitchen", 3999, 60, "4-pack, crystal"),
        ("Knife Set", "Home & Kitchen", 14999, 30, "15-piece, stainless steel"),
        ("Cutting Board Set", "Home & Kitchen", 3999, 50, "3-piece, bamboo"),
        ("Kitchen Towels 6-Pack", "Home & Kitchen", 1999, 80, "100% cotton, absorbent"),
        ("Food Storage Set", "Home & Kitchen", 2999, 70, "20-piece, airtight"),
        ("Blender Bottle", "Home & Kitchen", 1499, 100, "28oz, shaker ball"),
        ("Water Filter Pitcher", "Home & Kitchen", 3499, 45, "10-cup, Brita compatible"),
        ("Trash Can 13-Gallon", "Home & Kitchen", 4999, 40, "Stainless, step open"),
        ("Dish Rack", "Home & Kitchen", 2999, 55, "2-tier, rust resistant"),
        
        # Sports & Outdoors (30 products)
        ("Peloton Bike+", "Sports & Outdoors", 249900, 5, "Indoor cycling, rotating screen"),
        ("Peloton Tread", "Sports & Outdoors", 299900, 3, "Treadmill, 32\" screen"),
        ("NordicTrack Treadmill", "Sports & Outdoors", 179900, 8, "Commercial 2450, incline"),
        ("Bowflex SelectTech", "Sports & Outdoors", 54900, 20, "Dumbbells, 5-52.5 lbs"),
        ("Rogue Barbell", "Sports & Outdoors", 34900, 15, "Olympic bar, 20kg"),
        ("Theragun Pro", "Sports & Outdoors", 59900, 25, "Percussion massager"),
        ("Theragun Elite", "Sports & Outdoors", 39900, 30, "Quieter, 5 speeds"),
        ("Yeti Tundra 45", "Sports & Outdoors", 32500, 25, "Cooler, rotomolded"),
        ("Yeti Rambler 30oz", "Sports & Outdoors", 3800, 80, "Tumbler, insulated"),
        ("Hydro Flask 32oz", "Sports & Outdoors", 4495, 70, "Water bottle, insulated"),
        ("Trek Marlin 7", "Sports & Outdoors", 119900, 8, "Mountain bike, 29\""),
        ("Specialized Allez", "Sports & Outdoors", 139900, 6, "Road bike, aluminum"),
        ("Garmin Fenix 7", "Sports & Outdoors", 69900, 20, "GPS watch, solar"),
        ("Garmin Forerunner 955", "Sports & Outdoors", 49900, 25, "Running watch, GPS"),
        ("Fitbit Charge 6", "Sports & Outdoors", 15995, 50, "Fitness tracker"),
        ("Oakley Prizm Goggles", "Sports & Outdoors", 22900, 30, "Ski/snow goggles"),
        ("Smith I/O Mag", "Sports & Outdoors", 28000, 25, "Ski goggles, chromapop"),
        ("Burton Custom", "Sports & Outdoors", 59999, 12, "Snowboard, all-mountain"),
        ("Rossignol Skis", "Sports & Outdoors", 69900, 10, "All-mountain, 170cm"),
        ("Callaway Strata Set", "Sports & Outdoors", 49999, 15, "Golf clubs, 12-piece"),
        ("TaylorMade Stealth", "Sports & Outdoors", 59999, 12, "Driver, carbon face"),
        ("Wilson Blade 98", "Sports & Outdoors", 24900, 25, "Tennis racket"),
        ("Babolat Pure Aero", "Sports & Outdoors", 22900, 30, "Tennis racket"),
        ("REI Half Dome", "Sports & Outdoors", 32900, 20, "2-person tent, 3-season"),
        ("Osprey Atmos 65", "Sports & Outdoors", 27000, 25, "Backpack, hiking"),
        ("Yoga Mat Premium", "Sports & Outdoors", 7999, 60, "6mm, non-slip, eco"),
        ("Resistance Bands Set", "Sports & Outdoors", 2999, 100, "5 levels, handles"),
        ("Foam Roller", "Sports & Outdoors", 2999, 80, "High density, 18\""),
        ("Jump Rope Speed", "Sports & Outdoors", 1999, 90, "Adjustable, ball bearing"),
        ("Pull-Up Bar", "Sports & Outdoors", 3999, 50, "Doorway mount, no screws"),
        
        # Beauty & Personal Care (20 products)
        ("Dyson Corrale", "Beauty", 49900, 15, "Cordless straightener"),
        ("La Mer Cream", "Beauty", 19000, 20, "Moisturizing, 1oz"),
        ("La Mer Eye Cream", "Beauty", 22500, 18, "Eye concentrate, 0.5oz"),
        ("SK-II Essence", "Beauty", 18500, 25, "Facial treatment, 7.7oz"),
        ("Estee Lauder Advanced", "Beauty", 11500, 35, "Night repair serum"),
        ("Chanel No. 5", "Beauty", 14500, 30, "Eau de Parfum, 3.4oz"),
        ("Dior Sauvage", "Beauty", 12500, 35, "Eau de Toilette, 3.4oz"),
        ("Tom Ford Oud Wood", "Beauty", 28500, 15, "Eau de Parfum, 1.7oz"),
        ("Creed Aventus", "Beauty", 44500, 10, "Eau de Parfum, 3.3oz"),
        ("Jo Malone London", "Beauty", 14500, 25, "Cologne, 3.4oz"),
        ("Olaplex Set", "Beauty", 9900, 40, "Hair repair, No. 3-6"),
        ("Drunk Elephant Set", "Beauty", 9800, 30, "Skincare, best sellers"),
        ("Sunday Riley Good Genes", "Beauty", 8500, 35, "Lactic acid, 1.7oz"),
        ("Tatcha Water Cream", "Beauty", 6800, 40, "Oil-free, 1.7oz"),
        ("Charlotte Tilbury Lipstick", "Beauty", 3400, 60, "Pillow Talk, matte"),
        ("MAC Ruby Woo", "Beauty", 2100, 80, "Lipstick, retro matte"),
        ("NARS Orgasm Blush", "Beauty", 3000, 50, "Peachy pink, shimmer"),
        ("Urban Decay Palette", "Beauty", 5400, 40, "Naked, 12 shades"),
        ("Fenty Beauty Foundation", "Beauty", 3800, 55, "Pro Filt'r, 50 shades"),
        ("Glossier Boy Brow", "Beauty", 1700, 70, "Brow gel, grooming"),
    ]
    
    cursor.executemany(
        "INSERT INTO products (name, category, price_cents, stock_qty, description) VALUES (?, ?, ?, ?, ?)",
        products_data
    )
    
    conn.commit()
    conn.close()
    print(f"✓ Seeded {len(customers_data)} customers and {len(products_data)} products")


def init_and_seed():
    """Initialize database and seed if needed."""
    init_db()
    seed_db()
