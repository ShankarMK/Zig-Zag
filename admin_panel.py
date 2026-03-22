import customtkinter as ctk
from tkinter import messagebox
from commercial_form import CommercialForm
import sqlite3
import db_manager 

from car_form import CarForm 
from motorcycle_form import MotorcycleForm 
from general_items_form import GeneralItemsForm 

ctk.set_appearance_mode("light") 
ctk.set_default_color_theme("blue")

class AdminPanel(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("All in One - Admin Panel")
        self.geometry("1200x950") 
        self.configure(fg_color="#F0F2F5") 

        db_manager.setup_database()
        self.fix_database_structure()

        self.active_sub = "Cars" 

        # --- Header Section ---
        self.header_frame = ctk.CTkFrame(self, fg_color="#1B4F72", corner_radius=0, height=70) 
        self.header_frame.pack(fill="x", side="top")
        
        # Logo (Left)
        self.logo_frame = ctk.CTkFrame(self.header_frame, fg_color="#C0392B", width=180, height=45, corner_radius=10)
        self.logo_frame.pack(side="left", padx=(20, 10), pady=12)
        self.logo_frame.pack_propagate(False) 
        ctk.CTkLabel(self.logo_frame, text="🚘 All in one", text_color="#FAF2F2", font=("Arial", 20, "bold")).place(relx=0.5, rely=0.5, anchor="center")
        
        # ---> UPDATE: Dashboard Title moved to Left (Next to Logo) <---
        ctk.CTkLabel(self.header_frame, text="MASTER ADMIN DASHBOARD", text_color="white", font=("Arial", 20, "bold")).pack(side="left", padx=(10, 20), pady=15)

        # ---> UPDATE: Search Bar & Button moved to Right <---
        self.search_btn = ctk.CTkButton(self.header_frame, text="Search", fg_color="#27AE60", hover_color="#229954", font=("Arial", 14, "bold"), width=100, height=40, command=self.quick_search_token)
        self.search_btn.pack(side="right", padx=(10, 30), pady=15)

        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(self.header_frame, textvariable=self.search_var, placeholder_text="🔍 Quick Search Token (e.g., IT-12345)", width=350, height=40, font=("Arial", 14), fg_color="#FFFFFF", text_color="black")
        self.search_entry.pack(side="right", pady=15)
        self.search_entry.bind("<Return>", self.quick_search_token)

        # --- Admin Sidebar ---
        self.body_container = ctk.CTkFrame(self, fg_color="transparent")
        self.body_container.pack(fill="both", expand=True)

        self.admin_sidebar = ctk.CTkFrame(self.body_container, width=280, fg_color="#2C3E50", corner_radius=0)
        self.admin_sidebar.pack(side="left", fill="y")
        self.admin_sidebar.pack_propagate(False)

        ctk.CTkLabel(self.admin_sidebar, text="📂 DATA ENTRY", font=("Arial", 16, "bold"), text_color="#F1C40F").pack(pady=(25, 10))
        ctk.CTkFrame(self.admin_sidebar, height=1, fg_color="#7F8C8D").pack(fill="x", padx=20, pady=5)

        self.expanded_category = "Vehicles" 
        self.all_categories = {
            "Vehicles": ["Cars", "Motorcycles","Accessories & Parts", "Lorry & Bus"], 
            "Properties": [ "Properties for Sale", "Properties for Rent",],
            "Electronics": ["Mobile Phones & Gadgets", "TV/Audio/Video", "Computers & Accessories", "Cameras & Photography", "Games & Consoles", ],
            "Home & Personal Items": ["Home Appliances & Kitchen","Furniture & Decoration","Bed & Bath", "Garden Items", "Moms & Kids", ],
            "Leisure/Sports/Hobbies": ["Textbooks", "Sports & Outdoors", "Hobby & Collectibles", "Music/Movies/Books/Magazines","Music Instruments",],
            "Jobs & Services": ["Jobs", "Services", ],
        }

        self.sidebar_scroll = ctk.CTkScrollableFrame(self.admin_sidebar, fg_color="transparent")
        self.sidebar_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        self.build_accordion()

        # --- Content Area ---
        self.content_area = ctk.CTkFrame(self.body_container, fg_color="transparent")
        self.content_area.pack(side="left", fill="both", expand=True)

        # ==========================================
        # SETUP ALL SUB-CATEGORIES
        # ==========================================
        self.subcategory_frames = {}
        
        self.car_scroll = ctk.CTkScrollableFrame(self.content_area, width=900, height=800, fg_color="transparent")
        self.car_form_instance = CarForm(self.car_scroll)
        self.car_form_instance.pack(fill="x", expand=True)
        self.subcategory_frames["Cars"] = self.car_scroll 
        
        self.moto_scroll = ctk.CTkScrollableFrame(self.content_area, width=900, height=800, fg_color="transparent")
        self.moto_form_instance = MotorcycleForm(self.moto_scroll)
        self.moto_form_instance.pack(fill="x", expand=True)
        self.subcategory_frames["Motorcycles"] = self.moto_scroll

        self.comm_scroll = ctk.CTkScrollableFrame(self.content_area, width=900, height=800, fg_color="transparent")
        self.comm_form_instance = CommercialForm(self.comm_scroll)
        self.comm_form_instance.pack(fill="x", expand=True)
        self.subcategory_frames["Lorry & Bus"] = self.comm_scroll 
        
        self.general_scroll = ctk.CTkScrollableFrame(self.content_area, width=900, height=800, fg_color="transparent")
        self.general_form_instance = GeneralItemsForm(self.general_scroll)
        self.general_form_instance.pack(fill="x", expand=True)
        
        goods_categories = ["Electronics", "Home & Personal Items", "Leisure/Sports/Hobbies"]
        
        for cat, subcats in self.all_categories.items():
            for sub in subcats:
                if sub in ["Cars", "Motorcycles", "Lorry & Bus"]:
                    continue 
                
                if cat in goods_categories or sub == "Accessories & Parts":
                    self.subcategory_frames[sub] = self.general_scroll
                else:
                    frm = ctk.CTkScrollableFrame(self.content_area, fg_color="white", corner_radius=10)
                    ctk.CTkLabel(frm, text=f"🏗️ {sub} Form", font=("Arial", 28, "bold"), text_color="#1B4F72").pack(pady=(150, 10))
                    ctk.CTkLabel(frm, text="This professional form is under construction.", font=("Arial", 16), text_color="gray").pack(pady=10)
                    self.subcategory_frames[sub] = frm
        
        self.switch_subcategory("Cars")

    def quick_search_token(self, event=None):
        token = self.search_var.get().strip()
        if not token:
            messagebox.showwarning("Empty Search", "Please enter a Token Number to search!")
            return
            
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 1. Search in Second-Hand Items
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='second_hand_items'")
            if cursor.fetchone():
                cursor.execute("SELECT * FROM second_hand_items WHERE token=?", (token,))
                item = cursor.fetchone()
                if item:
                    cat = item['category']
                    self.switch_subcategory(cat)
                    messagebox.showinfo("Item Found!", f"Found in Second-Hand Market: {cat}\n\n(Note: Auto-fill data loading feature will be added next!)")
                    conn.close()
                    return

            # 2. Search in Cars
            cursor.execute("SELECT * FROM cars WHERE token=?", (token,))
            car = cursor.fetchone()
            if car:
                self.switch_subcategory("Cars")
                messagebox.showinfo("Car Found!", "Found in Cars database!\n\n(Note: Auto-fill data loading feature will be added next!)")
                conn.close()
                return

            # 3. Search in Motorcycles
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='motorcycles'")
            if cursor.fetchone():
                cursor.execute("SELECT * FROM motorcycles WHERE token=?", (token,))
                moto = cursor.fetchone()
                if moto:
                    self.switch_subcategory("Motorcycles")
                    messagebox.showinfo("Motorcycle Found!", "Found in Motorcycles database!\n\n(Note: Auto-fill data loading feature will be added next!)")
                    conn.close()
                    return
                    
            # 4. Search in Commercial
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='commercial'")
            if cursor.fetchone():
                cursor.execute("SELECT * FROM commercial WHERE token=?", (token,))
                comm = cursor.fetchone()
                if comm:
                    self.switch_subcategory("Lorry & Bus")
                    messagebox.showinfo("Commercial Found!", "Found in Lorry & Bus database!\n\n(Note: Auto-fill data loading feature will be added next!)")
                    conn.close()
                    return

            messagebox.showerror("Not Found", f"No record found for Token: {token}")
            conn.close()
            
        except Exception as e:
            messagebox.showerror("Search Error", f"An error occurred: {e}")

    def build_accordion(self):
        for widget in self.sidebar_scroll.winfo_children(): widget.destroy()
        for cat, subcats in self.all_categories.items():
            is_expanded = (self.expanded_category == cat)
            icon = "▼" if is_expanded else "▶"
            bg_color = "#1B4F72" if is_expanded else "transparent"
            btn = ctk.CTkButton(self.sidebar_scroll, text=f"{icon} {cat}", fg_color=bg_color, text_color="white", hover_color="#34495E", anchor="w", font=("Arial", 14, "bold"), command=lambda c=cat: self.toggle_category(c))
            btn.pack(fill="x", padx=5, pady=2, ipady=5)
            
            if is_expanded:
                sub_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color="#34495E", corner_radius=5)
                sub_frame.pack(fill="x", padx=15, pady=2)
                for sub in subcats:
                    is_active = (self.active_sub == sub)
                    sub_btn = ctk.CTkButton(sub_frame, text=f"  ↳ {sub}", 
                                           fg_color="#1ABC9C" if is_active else "transparent", 
                                           text_color="white" if is_active else "#BDC3C7", 
                                           hover_color="#2C3E50", font=("Arial", 12, "bold"), 
                                           anchor="w", command=lambda s=sub: self.switch_subcategory(s))
                    sub_btn.pack(fill="x", padx=5, pady=2)

    def toggle_category(self, cat):
        if self.expanded_category == cat: self.expanded_category = None
        else: self.expanded_category = cat
        self.build_accordion()

    def switch_subcategory(self, selected_subcategory):
        self.active_sub = selected_subcategory 
        
        unique_frames = set(self.subcategory_frames.values())
        for frm in unique_frames: 
            frm.pack_forget()
            if hasattr(frm, "configure"):
                frm.configure(border_width=0)
        
        target_frame = self.subcategory_frames[selected_subcategory]
        target_frame.pack(fill="both", expand=True, padx=20, pady=20)

        if target_frame == self.general_scroll:
            if hasattr(self.general_form_instance, "update_dynamic_title"):
                self.general_form_instance.update_dynamic_title(selected_subcategory)

        self.build_accordion()
        self.title(f"All in One - Admin Panel ({selected_subcategory})")

    def fix_database_structure(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(cars)")
            columns = [column[1] for column in cursor.fetchall()]
            expected_cols = {
                "mfg_year": "TEXT", "reg_year": "TEXT", "mileage": "TEXT",
                "salutation": "TEXT", "engine_cc": "TEXT", "color": "TEXT", "location": "TEXT", 
                "token": "TEXT", "comm_percent": "TEXT", "loan_amount": "REAL", 
                "commission_amt": "REAL", "spare_url": "TEXT",
                "is_bidding": "INTEGER", "bidding_start_time": "TEXT", "status": "TEXT",
                "seller_notes": "TEXT" 
            }
            for col, dtype in expected_cols.items():
                if col not in columns: cursor.execute(f"ALTER TABLE cars ADD COLUMN {col} {dtype}")
            conn.commit(); conn.close()
        except Exception as e: print(f"Migration Log: {e}")

if __name__ == "__main__":
    app = AdminPanel()
    app.mainloop()