import sqlite3
from config import DB_PATH, TABLES_CONFIG

# ─── Database Initialization ────────────────────────────────────────────────

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""CREATE TABLE IF NOT EXISTS orders 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, time TEXT, date TEXT, total REAL)""")
        
        cursor.execute("""CREATE TABLE IF NOT EXISTS order_items
            (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, name TEXT, 
            size TEXT, quantity INTEGER, price REAL,
            FOREIGN KEY(order_id) REFERENCES orders(id))""")
        
        cursor.execute("""CREATE TABLE IF NOT EXISTS restaurant_tables 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, capacity INTEGER, location TEXT, label TEXT)""")
        
        cursor.execute("""CREATE TABLE IF NOT EXISTS reservations 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, table_id INTEGER, name TEXT, 
            date TEXT, time TEXT, guests INTEGER, status TEXT, 
            FOREIGN KEY(table_id) REFERENCES restaurant_tables(id))""")
        
        for table in TABLES_CONFIG:
            cursor.execute("""INSERT INTO restaurant_tables (id, capacity, location, label) VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET 
                capacity=excluded.capacity, location=excluded.location, label=excluded.label""",
                (table["id"], table["capacity"], table["location"], table["label"]))
        
        conn.commit()