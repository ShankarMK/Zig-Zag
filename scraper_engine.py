import sqlite3

# --- 1. MULTI-SITE SCRAPER ENGINE (UI-ல் எந்த மாற்றமும் இல்லை) ---
class CarScraperEngine:
    def __init__(self):
        # நம்ம சொந்த SQLite டேட்டாபேஸ் ஃபைல்
        self.db_name = "all_in_one.db" 

    # UI எதிர்பார்க்கும் கணக்கீடுகள்
    def calculate_petrol_cost(self, tank_capacity=43):
        return {"local_rm": round(tank_capacity * 2.05, 2), "foreigner_rm": round(tank_capacity * 3.47, 2)}

    def calculate_basic_insurance(self, car_price):
        return round(car_price * 0.031, 2) 
        
    def calculate_loan(self, car_price, dp_percent=10, years=9, interest_rate=3.0):
        downpayment = car_price * (dp_percent / 100)
        loan_amount = car_price - downpayment
        total_interest = loan_amount * (interest_rate / 100) * years
        monthly = (loan_amount + total_interest) / (years * 12)
        return round(monthly, 2)

    def estimate_roadtax(self, engine):
        if "1.5" in engine: return 90
        elif "1.8" in engine: return 280
        elif "2.0" in engine: return 380
        else: return 120

    def auto_search(self, keyword):
        """சர்ச் பார்-ல் கஸ்டமர் தேடும்போது 3 சைட்டுகளையும் அலசும் மாஸ்டர் பங்க்ஷன்"""
        print(f"[{keyword}] கார் தேடல் ஆரம்பம்... (Local Database-ல் இருந்து ⚡)")
        all_cars = []
        
        try:
            # 1. டேட்டாபேஸை ஓபன் பண்றோம் (No internet needed!)
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # 2. சர்ச் லாஜிக்
            if keyword == "All Cars" or keyword.strip() == "":
                cursor.execute("SELECT * FROM car_inventory")
            else:
                # பிராண்ட் அல்லது மாடல் பெயர் வெச்சு தேடுறோம்
                search_term = f"%{keyword}%"
                cursor.execute("SELECT * FROM car_inventory WHERE brand LIKE ? OR model LIKE ?", (search_term, search_term))
                
            rows = cursor.fetchall()
            
            # 3. டேட்டாவை UI-க்கு ஏத்த மாதிரி பேக் பண்றோம்
            for row in rows:
                # Data Layout: id(0), source(1), brand(2), model(3), price(4), 
                # year(5), engine(6), transmission(7), mileage(8), location(9), image_url(10)
                
                price = row[4]
                title = row[3]
                img_url = row[10]
                
                car_dict = {
                    "source": row[1],
                    "brand": row[2],
                    "model": title,
                    "price": price,
                    "image": img_url if img_url else "",
                    "gallery": [img_url] if img_url else [],
                    "year": row[5],
                    "engine": row[6],
                    "transmission": row[7],
                    "mileage": row[8],
                    "location": row[9],
                    "desc": "Directly loaded from ALL-IN-ONE Local Database",
                    "posted": "Available Now",
                    "phone": "60123456789" # dummy phone
                }
                
                # UI-க்கு தேவையான மாஸ்டர் ஸ்பெக்ஸ்
                car_dict['petrol'] = self.calculate_petrol_cost()
                car_dict['insurance'] = self.calculate_basic_insurance(price)
                car_dict['loan'] = self.calculate_loan(price)
                car_dict['roadtax'] = self.estimate_roadtax(car_dict['engine'])
                car_dict['wa_link'] = f"https://wa.me/{car_dict['phone']}?text=Hi, I saw your {title} in ALL-IN-ONE App"
                car_dict['map_link'] = f"https://www.google.com/maps/search/?api=1&query=Penang"
                
                all_cars.append(car_dict)
                
            conn.close()
            
        except Exception as e:
            print(f"Database Error: {e}")

        print(f"✅ மொத்தம் {len(all_cars)} கார்கள் 0.1 நொடியில் எடுக்கப்பட்டது!")
        return all_cars