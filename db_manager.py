import sqlite3

DB_NAME = 'all_in_one_cars.db'

def setup_database():
    """டேட்டாபேஸ் மற்றும் டேபிளை உருவாக்கும் பங்க்ஷன்"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # மெயின் Cars டேபிள்
    # ---> UPDATED: Added seller_notes to the database structure <---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            salutation TEXT, owner_name TEXT, phone TEXT, whatsapp TEXT, email TEXT, token TEXT,
            brand TEXT, model TEXT, gearbox TEXT, engine_cc TEXT, color TEXT, location TEXT,
            mfg_year TEXT, reg_year TEXT,
            selling_price REAL, taking_price REAL, down_payment REAL, loan_amount REAL,
            comm_percent REAL, commission_amt REAL, nego INTEGER, hot_deal INTEGER, 
            road_tax REAL, insurance REAL,
            mileage TEXT, 
            img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT,
            img_6 TEXT, img_7 TEXT, img_8 TEXT, img_9 TEXT, img_10 TEXT,
            spare_url TEXT,
            is_bidding INTEGER DEFAULT 0, bidding_start_time TEXT, status TEXT DEFAULT 'active',
            seller_notes TEXT -- ---> NEW: Column for real owner description <---
        )
    ''')
    
    # Old spare parts, car_brands, models and other category tables (Preserved untouched)
    # ---------------------------------------------------------------------------------
    cursor.execute('''CREATE TABLE IF NOT EXISTS spare_parts (id INTEGER PRIMARY KEY AUTOINCREMENT, car_id INTEGER, part_name TEXT, part_details TEXT, last_updated DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (car_id) REFERENCES cars (id))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS car_brands (id INTEGER PRIMARY KEY AUTOINCREMENT, brand_name TEXT UNIQUE)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS car_models (id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id INTEGER, model_name TEXT, FOREIGN KEY(brand_id) REFERENCES car_brands(id))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS motorcycles (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_name TEXT, phone TEXT, brand TEXT, model TEXT, engine_cc TEXT, color TEXT, location TEXT, selling_price REAL, img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS properties (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_name TEXT, phone TEXT, property_type TEXT, title TEXT, price REAL, size_sqft TEXT, bedrooms TEXT, bathrooms TEXT, location TEXT, img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS electronics (id INTEGER PRIMARY KEY AUTOINCREMENT, seller_name TEXT, phone TEXT, category TEXT, product_name TEXT, price REAL, condition TEXT, location TEXT, img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS jobs_services (id INTEGER PRIMARY KEY AUTOINCREMENT, employer_name TEXT, phone TEXT, type TEXT, title TEXT, salary_range TEXT, location TEXT, description TEXT, img_1 TEXT, img_2 TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS electronics (id INTEGER PRIMARY KEY AUTOINCREMENT, seller_name TEXT, phone TEXT, category TEXT, product_name TEXT, price REAL, condition TEXT, location TEXT, img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS pets (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_name TEXT, phone TEXT, type TEXT, breed TEXT, price REAL, location TEXT, img_1 TEXT, img_2 TEXT)''')
    # ---------------------------------------------------------------------------------

    # கார் கம்பெனிகளை ஏற்றுதல் (Preserved)
    initial_data = {"Toyota": ["Vios", "Yaris", "Corolla"], "Honda": ["City", "Civic", "HR-V"], "Nissan": ["Almera", "Serena"], "Proton": ["Saga", "Persona", "X50"], "Perodua": ["Axia", "Myvi", "Bezza"]}
    cursor.execute("SELECT COUNT(*) FROM car_brands")
    if cursor.fetchone()[0] == 0:
        for brand, models in initial_data.items():
            cursor.execute("INSERT OR IGNORE INTO car_brands (brand_name) VALUES (?)", (brand,))
            cursor.execute("SELECT id FROM car_brands WHERE brand_name = ?", (brand,))
            brand_id = cursor.fetchone()[0]
            for model in models: cursor.execute("INSERT INTO car_models (brand_id, model_name) VALUES (?, ?)", (brand_id, model))
    
    conn.commit()
    conn.close()

def insert_car(data_tuple):
    # ---> UPDATED: Now supports 36 values including seller_notes <---
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO cars (
            salutation, owner_name, phone, whatsapp, email, token, 
            brand, model, gearbox, engine_cc, color, location,
            mfg_year, reg_year, 
            selling_price, taking_price, down_payment, comm_percent, nego, hot_deal, road_tax, insurance,
            mileage, 
            img_1, img_2, img_3, img_4, img_5, img_6, img_7, img_8, img_9, img_10, spare_url, loan_amount,
            seller_notes -- ---> NEW: Place for user text <---
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', data_tuple)
    car_id = cursor.lastrowid
    
    conn.commit()
    conn.close()