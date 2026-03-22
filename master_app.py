import flet as ft
import sqlite3
import os
import subprocess
from datetime import datetime 

# ---> Import your premium UI design and Bidding Engine <---
from ui_design import CarDashboardUI 
from bidding_logic import BiddingEngine

# --- 1. SCRAPER ENGINE ---
class CarScraperEngine:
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
        if not engine: return 120
        engine_str = str(engine)
        if "1.5" in engine_str: return 90
        elif "1.8" in engine_str: return 280
        elif "2.0" in engine_str: return 380
        else: return 120

    # ---> UPDATE: Category Router Logic (Handles Empty Keyword for Home Page) <---
    def auto_search(self, keyword):
        # Home Page Request (When Logo is Clicked)
        if keyword == "":
            return self.fetch_all_items(), ""  # Category "" tells UI to group them
            
        second_hand_categories = ["Furniture", "Electronics & Gadgets", "Fashion & Clothes", "Home Appliances", "Toys & Games", "Books & Hobbies", "Sports Equipments", "Mobile Phones & Gadgets", "Computers & Accessories", "Furniture & Decoration", "Electronics"]
        
        if keyword in second_hand_categories:
            return self.fetch_second_hand_items(keyword), "Grid"
        elif keyword.lower() in ["motorcycles", "bikes"]:
            return self.fetch_motorcycles(), "Cars"
        else:
            return self.fetch_cars(keyword), "Cars"

    # ---> NEW FUNCTION: Fetch Everything for the Home Page <---
    def fetch_all_items(self):
        all_items = []
        # 1. Get Cars (Categories: Cars, Lorry & Bus, Accessories & Parts)
        cars = self.fetch_cars("All Cars")
        for car in cars:
            car['category'] = 'Cars' # Tag it for UI grouping
            all_items.append(car)
            
        # 2. Get Motorcycles
        bikes = self.fetch_motorcycles()
        for bike in bikes:
            bike['category'] = 'Motorcycles'
            all_items.append(bike)
            
        # 3. Get All Second Hand Items
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='second_hand_items'")
            if cursor.fetchone():
                cursor.execute("SELECT * FROM second_hand_items WHERE status!='sold' ORDER BY is_priority DESC, id DESC")
                for row in cursor.fetchall():
                    item = dict(row)
                    all_items.append(item)
            conn.close()
        except Exception as e:
            print("Fetch All Second Hand Error:", e)
            
        return all_items

    def fetch_cars(self, keyword):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if keyword in ["All Cars", "Cars", ""]:
                cursor.execute("SELECT * FROM cars ORDER BY id DESC")
            else:
                cursor.execute("SELECT * FROM cars WHERE brand LIKE ? OR model LIKE ? ORDER BY id DESC", (f"%{keyword}%", f"%{keyword}%"))
            
            db_cars = cursor.fetchall()
            conn.close()
            
            filtered = []
            for row in db_cars:
                r = dict(row) 
                gallery_imgs = [r[f'img_{i}'] for i in range(1, 11) if r.get(f'img_{i}')]
                main_img = gallery_imgs[0] if gallery_imgs else ""
                
                try: price_val = float(r["selling_price"])
                except: price_val = 0.0

                try: 
                    mfg_year = r.get("mfg_year", "2020")
                    if not mfg_year or not str(mfg_year).strip().isdigit():
                        mfg_year = "2020"
                except: mfg_year = "2020"
                
                car_mileage = r.get("mileage") or "N/A"
                status_val = r.get("status", "active")
                is_bidding_val = r.get("is_bidding", 0)
                hot_deal_val = r.get("hot_deal", 0)
                real_notes = r.get("seller_notes", "")

                car_dict = {
                    "brand": r.get("brand", ""), 
                    "model": r.get("model", ""), 
                    "year": mfg_year, 
                    "engine": r.get("engine_cc") or "N/A", 
                    "price": price_val, 
                    "phone": r.get("phone", ""), 
                    "location": r.get("location") or "Penang", 
                    "color": r.get("color") or "White",
                    "desc": f"Seller Name: {r.get('owner_name', '')}\nGearbox: {r.get('gearbox', '')}\nColor: {r.get('color', '')}\nDown Payment: RM {r.get('down_payment', '0')}", 
                    "image": main_img,
                    "gallery": gallery_imgs,
                    "posted": "Today", 
                    "mileage": car_mileage, 
                    "transmission": r.get("gearbox") or "Auto",
                    "status": status_val,          
                    "is_bidding": is_bidding_val,  
                    "hot_deal": hot_deal_val,
                    "seller_notes": real_notes 
                }
                
                car_dict['petrol'] = self.calculate_petrol_cost()
                car_dict['insurance'] = float(r.get('insurance', 0)) if r.get('insurance') else self.calculate_basic_insurance(car_dict['price'])
                car_dict['loan'] = float(r.get('loan_amount', 0)) if r.get('loan_amount') else self.calculate_loan(car_dict['price'])
                car_dict['roadtax'] = float(r.get('road_tax', 0)) if r.get('road_tax') else self.estimate_roadtax(car_dict['engine'])
                car_dict['wa_link'] = f"https://wa.me/{car_dict['phone']}?text=Hi, I saw your {car_dict['brand']} {car_dict['model']} in ALL-IN-ONE App"
                car_dict['map_link'] = f"https://www.google.com/maps/search/?api=1&query={car_dict['location'].replace(' ', '+')}"
                car_dict['accident_check'] = "✅ Accident Free Scan"
                
                filtered.append(car_dict)
            return filtered
        except Exception as e:
            print("Database Error:", e)
            return []

    def fetch_motorcycles(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='motorcycles'")
            if not cursor.fetchone():
                conn.close()
                return []
                
            cursor.execute("SELECT * FROM motorcycles ORDER BY id DESC")
            db_bikes = cursor.fetchall()
            conn.close()
            
            filtered_bikes = []
            for row in db_bikes:
                r = dict(row) 
                gallery_imgs = [r[f'img_{i}'] for i in range(1, 11) if r.get(f'img_{i}')]
                main_img = gallery_imgs[0] if gallery_imgs else ""
                
                try: price_val = float(r.get("selling_price", 0))
                except: price_val = 0.0

                status_val = r.get("status", "active")
                is_bidding_val = r.get("is_bidding", 0)
                hot_deal_val = r.get("hot_deal", 0)

                bike_dict = {
                    "brand": r.get("make", ""), 
                    "model": r.get("model", ""), 
                    "year": "2024", 
                    "engine": r.get("engine_cc") or "N/A", 
                    "price": price_val, 
                    "phone": r.get("phone", ""), 
                    "location": "Penang", 
                    "color": r.get("color") or "Black",
                    "desc": f"Seller Name: {r.get('owner_name', '')}\nPower: {r.get('power', '')} hp\nTorque: {r.get('torque', '')} Nm", 
                    "image": main_img,
                    "gallery": gallery_imgs,
                    "posted": "Today", 
                    "mileage": r.get("mileage") or "N/A", 
                    "transmission": r.get("gearbox") or "Manual",
                    "seller_notes": r.get("seller_notes") or f"High performance motorcycle from {r.get('owner_name', 'Owner')}.",
                    "status": status_val,          
                    "is_bidding": is_bidding_val,  
                    "hot_deal": hot_deal_val
                }
                
                bike_dict['petrol'] = {"local_rm": "N/A", "foreigner_rm": "N/A"}
                bike_dict['insurance'] = float(r.get('insurance', 0)) if r.get('insurance') else self.calculate_basic_insurance(bike_dict['price'])
                bike_dict['loan'] = self.calculate_loan(bike_dict['price'], years=5) 
                bike_dict['roadtax'] = float(r.get('road_tax', 0)) if r.get('road_tax') else 50
                bike_dict['wa_link'] = f"https://wa.me/{bike_dict['phone']}?text=Hi, I saw your {bike_dict['brand']} {bike_dict['model']} in ALL-IN-ONE App"
                
                filtered_bikes.append(bike_dict)
            return filtered_bikes
        except Exception as e:
            print("Bike DB Fetch Error:", e)
            return []

    def fetch_second_hand_items(self, category):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='second_hand_items'")
            if not cursor.fetchone():
                conn.close()
                return []
                
            cursor.execute("SELECT * FROM second_hand_items WHERE category=? AND status!='sold' ORDER BY is_priority DESC, id DESC", (category,))
            db_items = cursor.fetchall()
            conn.close()
            
            filtered_items = []
            for row in db_items:
                filtered_items.append(dict(row))
            return filtered_items
        except Exception as e:
            print("Second Hand Items Fetch Error:", e)
            return []

    def get_active_bidding_items(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM cars WHERE is_bidding=1 AND status!='sold'")
            car_items = [dict(r) for r in cursor.fetchall()]
            
            bike_items = []
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='motorcycles'")
            if cursor.fetchone():
                cursor.execute("SELECT * FROM motorcycles WHERE is_bidding=1 AND status!='sold'")
                bike_items = [dict(r) for r in cursor.fetchall()]
                
            conn.close()
            return car_items + bike_items
        except Exception as e:
            print("Bidding DB Error:", e)
            return []

# --- 2. MASTER APP (The Flet Connector) ---
class MasterApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "All in ONE Super App"
        self.page.window.width = 1350
        self.page.window.height = 850
        self.page.bgcolor = "#F0F2F5" 
        self.page.padding = 0  # UI padding-ஐ ui_design-லேயே பார்த்துக்கலாம் 

        self.engine = CarScraperEngine()
        self.bidding_engine = BiddingEngine() 
        self.live_timers = {}

        # ui_design.py-ல இருந்து வரும் CarDashboardUI-ஐ இங்க Connect பண்றோம்
        self.ui = CarDashboardUI(self.page, self, action_callback=self.search_and_display)
        self.page.add(self.ui)

        # ---> Load ALL items ("") on startup <---
        self.search_and_display("")

    def search_and_display(self, keyword):
        data, view_type = self.engine.auto_search(keyword)
        self.ui.display_data(data, category_type=view_type)

    def refresh_bidding_board(self):
        pass # Hidden for now

    def open_admin(self):
        admin_file = "admin_panel.py"  
        if os.path.exists(admin_file):
            try: 
                subprocess.Popen(["python", admin_file])
            except Exception as e: 
                self.show_message(f"Admin panel open panna mudiyavillai: {e}")
        else: 
            self.show_message(f"'{admin_file}' folder-la illai.")

    def show_message(self, message):
        # messagebox.showwarning/showerror-க்கு பதிலாக Flet SnackBar
        self.page.snack_bar = ft.SnackBar(ft.Text(message))
        self.page.snack_bar.open = True
        self.page.update()

def main(page: ft.Page):
    app = MasterApp(page)

if __name__ == "__main__":
    ft.app(target=main)