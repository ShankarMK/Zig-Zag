import sqlite3

def reset_database():
    try:
        conn = sqlite3.connect('all_in_one_cars.db')
        cursor = conn.cursor()
        
        # எல்லா டேபிள்களையும் Clear பண்ண
        cursor.execute("DELETE FROM cars")
        cursor.execute("DELETE FROM motorcycles")
        # cursor.execute("DELETE FROM general_items") # தேவைப்பட்டால் Un-comment பண்ணுங்க
        # cursor.execute("DELETE FROM name_cards")    # தேவைப்பட்டால் Un-comment பண்ணுங்க
        
        conn.commit()
        conn.close()
        print("✅ Success: பழைய டம்மி டேட்டா அனைத்தும் அழிக்கப்பட்டது! Database Clean Slate ஆகிவிட்டது.")
    except Exception as e:
        print("❌ Error:", e)

if __name__ == "__main__":
    reset_database()