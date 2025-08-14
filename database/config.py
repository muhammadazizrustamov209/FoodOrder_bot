import sqlite3
def get_connection():
    return sqlite3.connect("food_order.db")

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()
    #user table create
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100),
        chat_id INTEGER,
        phone_number VARCHAR(13),
        is_admin BOOLEAN DEFAULT false
    )
    """)
    #food table create
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS foods(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100),
        image_path VARCHAR(200),
        price FLOAT,
        description TEXT
    )
    """)
    # orders table create
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER REFERENCES users(id),
        food_id INTEGER REFERENCES foods(id),
        status VARCHAR(50) DEFAULT 'NEW',
        longitude FLOAT,
        latitude FLOAT,
        quantity INTEGER
    )
    """)


    cursor.close()
    conn.commit()
    conn.close()
create_tables()