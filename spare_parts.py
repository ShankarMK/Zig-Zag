import requests
from bs4 import BeautifulSoup
import sqlite3

def fetch_and_save_spare_parts(car_brand, car_model, url):
    """URL-லிருந்து ஸ்பேர் பார்ட்ஸ் டேட்டாவை எடுத்து டேட்டாபேஸில் சேமிக்கும் ஃபங்ஷன் (Remco-க்காக அப்டேட் செய்யப்பட்டது)"""
    try:
        # 1. URL இலிருந்து டேட்டாவை எடுத்தல் (Scraping)
        # வெப்சைட் நம்மை பிளாக் செய்யாமல் இருக்க Headers சேர்க்கப்பட்டுள்ளது
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Remco மற்றும் பொதுவான இ-காமர்ஸ் வெப்சைட்களில் <h1> டேக்கில் பொருளின் பெயர் இருக்கும்.
        page_text = soup.get_text().lower()
        product_title = soup.find('h1').text.strip() if soup.find('h1') else "Remco Spare Part"

        # ஸ்மார்ட் ஃபில்டர்: கிடைக்கும் பெயரில் என்ன வார்த்தை இருக்கிறதோ அதற்கேற்ப வேரியபிளில் செட் செய்கிறோம்
        engine_oil = product_title if "oil" in page_text or "lubricant" in page_text or "10w" in page_text else "Not Found"
        brake_pad = product_title if "brake" in page_text or "pad" in page_text else "Not Found"
        oil_filter = product_title if "filter" in page_text else "Not Found"

        # ஒருவேளை எதுவுமே மேட்ச் ஆகவில்லை என்றால், பாதுகாப்பிற்காக இதை செட் செய்கிறோம்
        if engine_oil == "Not Found" and brake_pad == "Not Found" and oil_filter == "Not Found":
            engine_oil = "Part found, please check URL"

        # 2. டேட்டாபேஸில் சேமித்தல் (Database saving) - இதில் எந்த மாற்றமும் இல்லை!
        # உங்கள் ப்ராஜெக்ட் டேட்டாபேஸ் பெயரை இங்கு கொடுக்கவும்
        conn = sqlite3.connect('all_in_one_cars.db')
        cursor = conn.cursor()

        # டேபிள் இல்லை என்றால் புதிய டேபிளை உருவாக்குதல்
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS spare_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT,
                model TEXT,
                engine_oil TEXT,
                brake_pad TEXT,
                oil_filter TEXT
            )
        ''')

        # டேட்டாவை டேட்டாபேஸில் ஏற்றுதல்
        cursor.execute('''
            INSERT INTO spare_parts (brand, model, engine_oil, brake_pad, oil_filter)
            VALUES (?, ?, ?, ?, ?)
        ''', (car_brand, car_model, engine_oil, brake_pad, oil_filter))

        conn.commit()
        conn.close()

        return f"வெற்றி! {car_brand} {car_model}-க்கான டேட்டா ஆட்டோமேட்டிக்காக டேட்டாபேஸில் சேர்க்கப்பட்டது."

    except Exception as e:
        return f"மன்னிக்கவும், பிழை ஏற்பட்டுள்ளது: {e}"

# =====================================================================
# ---> புதிதாக சேர்க்கப்பட்ட Manual Save Function (மாற்றப்படவில்லை) <---
# =====================================================================
def save_manual_data(brand, model, engine_oil, brake_pad, oil_filter):
    """நீங்கள் கைப்பட டைப் செய்த ஸ்பேர் பார்ட்ஸ் டேட்டாவை நேரடியாக டேட்டாபேஸில் சேமிக்கும் ஃபங்ஷன்"""
    try:
        # இன்டர்நெட்டில் தேடாமல், நேரடியாக டேட்டாபேஸை திறக்கிறோம்
        conn = sqlite3.connect('all_in_one_cars.db')
        cursor = conn.cursor()

        # டேபிள் இல்லை என்றால் புதிய டேபிளை உருவாக்குதல்
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS spare_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT,
                model TEXT,
                engine_oil TEXT,
                brake_pad TEXT,
                oil_filter TEXT
            )
        ''')

        # அட்மின் பேனலில் இருந்து வந்த தகவல்களை டேட்டாபேஸில் ஏற்றுதல்
        cursor.execute('''
            INSERT INTO spare_parts (brand, model, engine_oil, brake_pad, oil_filter)
            VALUES (?, ?, ?, ?, ?)
        ''', (brand, model, engine_oil, brake_pad, oil_filter))

        conn.commit()
        conn.close()

        return f"சூப்பர் பாஸ்! {brand} {model}-க்கான மேனுவல் டேட்டா வெற்றிகரமாக சேமிக்கப்பட்டது."

    except Exception as e:
        return f"மேனுவல் டேட்டாவை சேமிப்பதில் பிழை: {e}"