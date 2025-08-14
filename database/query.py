from .config import get_connection
conn = get_connection()

def is_registered_user(chat_id):
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE chat_id=?', (chat_id,))
        user = cursor.fetchone()
        return user
    except Exception as error:
        print("User tekshirishda xatolik:", error)
    finally:
        cursor.close()
        conn.commit()

def register_user(chat_id, name, phone_number):
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users(chat_id, name, phone_number) VALUES(?,?,?)", (chat_id, name, phone_number))
    except Exception as error:
        print("User saqlashda xatolik:", error)
    finally:
        cursor.close()
        conn.commit()

def get_all_food():
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM foods")
        foods = cursor.fetchall()
        return foods
    except Exception as error:
        print("Foods olishda xatolik: ", error)
    finally:
        cursor.close()
        conn.commit()

def get_food_with_id(food_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM foods WHERE id = ?", (food_id,))
        food = cursor.fetchone()
        return food
    except Exception as error:
        print("Food olishda xatolik: ", error)
    finally:
        cursor.close()
        conn.commit()

def save_order(food_id, user_id, quantity, lat, long):
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders(user_id, food_id, quantity, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
            (user_id, food_id, quantity, lat, long)
        )
    except Exception as error:
        print("Order yaratishda xatolik: ", error)
    finally:
        cursor.close()
        conn.commit()

def is_admin_user(chat_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE chat_id=?", (chat_id,))
        user = cursor.fetchone()
        return user is not None and user[4]
    except Exception as e:
        print("Adminlikka tekshirishda xato bor: ", e)



def add_new_food(name, price, photo_file_id):
    """Yangi taomni ma'lumotlar bazasiga qo'shadi."""
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO foods (name, price, photo_file_id) VALUES (?, ?, ?)",
                         (name, price, photo_file_id))
    except Exception as error:
        print("Taom qo'shishda xatolik:", error)
    finally:
        cursor.close()
        conn.commit()

def delete_food(food_id):
    """Berilgan ID bo'yicha taomni ma'lumotlar bazasidan o'chiradi."""
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM foods WHERE id=?", (food_id,))
    except Exception as error:
        print("Taomni o'chirishda xatolik:", error)
    finally:
        cursor.close()
        conn.commit()

def get_all_foods():
    """Barcha taomlar ro'yxatini qaytaradi."""
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM foods")
        foods = cursor.fetchall()
        return foods
    except Exception as error:
        print("Barcha taomlarni olishda xatolik:", error)
    finally:
        cursor.close()
        conn.commit()