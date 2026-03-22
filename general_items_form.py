import customtkinter as ctk
from tkinter import messagebox, filedialog
import sqlite3
import os
import shutil
import random
from datetime import datetime

ctk.set_appearance_mode("light")

class GeneralItemsForm(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.image_paths = [""] * 5
        self.setup_db()
        self.create_ui()

    def setup_db(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS second_hand_items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        token TEXT,
                        title TEXT,
                        category TEXT,
                        condition TEXT,
                        delivery TEXT,
                        warranty TEXT,
                        price REAL,
                        is_nego INTEGER,
                        description TEXT,
                        location TEXT,
                        phone TEXT,
                        is_priority INTEGER,
                        img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT,
                        status TEXT,
                        post_date TEXT
                    )''')
            conn.commit()
            conn.close()
        except Exception as e:
            print("Database setup error:", e)

    def create_ui(self):
        # Header 
        header = ctk.CTkFrame(self, fg_color="#1B4F72", corner_radius=10, height=70)
        header.pack(fill="x", side="top", pady=(0, 15))
        
        self.header_label = ctk.CTkLabel(header, text="📦 Marketplace Listing (New & Pre-Owned)", text_color="white", font=("Arial", 24, "bold"))
        self.header_label.pack(pady=20)

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True)

        content = ctk.CTkFrame(main_frame, fg_color="white", corner_radius=15)
        content.pack(fill="x", padx=10, pady=10, ipady=25)

        # --- Row 1: Title First, Token Second + Generate Button ---
        row1 = ctk.CTkFrame(content, fg_color="transparent")
        row1.pack(fill="x", padx=30, pady=(20, 15))
        
        ctk.CTkLabel(row1, text="Item Title:", font=("Arial", 15, "bold"), width=90, anchor="w").pack(side="left")
        self.title_entry = ctk.CTkEntry(row1, placeholder_text="e.g., iPhone 13 128GB (Brand New)", height=40, font=("Arial", 15))
        self.title_entry.pack(side="left", expand=True, fill="x", padx=(0, 40)) 

        ctk.CTkLabel(row1, text="Item Token:", font=("Arial", 15, "bold"), width=100, anchor="w").pack(side="left")
        self.token_var = ctk.StringVar(value=f"IT-{random.randint(10000, 99999)}")
        self.token_entry = ctk.CTkEntry(row1, textvariable=self.token_var, state="readonly", width=120, height=40, font=("Arial", 15, "bold"), fg_color="#EAEDED")
        self.token_entry.pack(side="left", padx=(0, 5))

        # ---> UPDATE: Generate Token Button <---
        ctk.CTkButton(row1, text="🔄", width=40, height=40, fg_color="#3498DB", hover_color="#2980B9", font=("Arial", 18), command=self.generate_new_token).pack(side="left")

        # --- Row 2: Category & Condition ---
        row2 = ctk.CTkFrame(content, fg_color="transparent")
        row2.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(row2, text="Category:", font=("Arial", 15, "bold"), width=90, anchor="w").pack(side="left")
        
        categories = ["Furniture", "Electronics & Gadgets", "Fashion & Clothes", "Home Appliances", "Toys & Games", "Books & Hobbies", "Sports Equipments", "Mobile Phones & Gadgets", "Computers & Accessories", "Furniture & Decoration"]
        self.category_combo = ctk.CTkComboBox(row2, values=categories, width=300, height=40, font=("Arial", 15))
        self.category_combo.pack(side="left", padx=(0, 40), expand=True, fill="x")

        ctk.CTkLabel(row2, text="Condition:", font=("Arial", 15, "bold"), width=100, anchor="w").pack(side="left")
        conditions = ["Brand New", "Like New", "Used - Good", "Used - Fair", "N/A"]
        self.condition_combo = ctk.CTkComboBox(row2, values=conditions, height=40, font=("Arial", 15), width=200)
        self.condition_combo.pack(side="left")

        # --- Row 3: Delivery & Warranty ---
        row3 = ctk.CTkFrame(content, fg_color="transparent")
        row3.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(row3, text="Delivery:", font=("Arial", 15, "bold"), width=90, anchor="w").pack(side="left")
        deliveries = ["Meet-up / COD", "Postage", "Both", "N/A"]
        self.delivery_combo = ctk.CTkComboBox(row3, values=deliveries, width=300, height=40, font=("Arial", 15))
        self.delivery_combo.pack(side="left", padx=(0, 40), expand=True, fill="x")

        ctk.CTkLabel(row3, text="Warranty:", font=("Arial", 15, "bold"), width=100, anchor="w").pack(side="left")
        warranties = ["Under Warranty", "Expired", "1-Week Personal Warranty", "N/A"]
        self.warranty_combo = ctk.CTkComboBox(row3, values=warranties, height=40, font=("Arial", 15), width=200)
        self.warranty_combo.pack(side="left")

        # --- Row 4: Price, Nego & Location ---
        row4 = ctk.CTkFrame(content, fg_color="transparent")
        row4.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(row4, text="Price (RM):", font=("Arial", 15, "bold"), width=90, anchor="w").pack(side="left")
        self.price_entry = ctk.CTkEntry(row4, placeholder_text="0.00", width=180, height=40, font=("Arial", 15))
        self.price_entry.pack(side="left", padx=(0, 20))

        self.nego_var = ctk.IntVar(value=1)
        ctk.CTkCheckBox(row4, text="Negotiable", variable=self.nego_var, font=("Arial", 14, "bold")).pack(side="left", padx=(0, 40))

        ctk.CTkLabel(row4, text="Location:", font=("Arial", 15, "bold"), width=100, anchor="w").pack(side="left")
        self.location_entry = ctk.CTkEntry(row4, placeholder_text="e.g., Penang", height=40, font=("Arial", 15))
        self.location_entry.pack(side="left", expand=True, fill="x")

        # --- Row 5: Contact & Priority Tag ---
        row5 = ctk.CTkFrame(content, fg_color="transparent")
        row5.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(row5, text="Phone/WA:", font=("Arial", 15, "bold"), width=90, anchor="w").pack(side="left")
        self.phone_entry = ctk.CTkEntry(row5, placeholder_text="0123456789", width=250, height=40, font=("Arial", 15))
        self.phone_entry.pack(side="left", padx=(0, 40))

        self.priority_var = ctk.IntVar(value=0)
        priority_cb = ctk.CTkCheckBox(row5, text="🌟 Make Priority Ad (RM 5.00 for 7 Days)", variable=self.priority_var, font=("Arial", 15, "bold"), text_color="#E67E22", fg_color="#E67E22")
        priority_cb.pack(side="left")

        # --- Row 6: Description ---
        row6 = ctk.CTkFrame(content, fg_color="transparent")
        row6.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(row6, text="Seller Notes / Full Description:", font=("Arial", 15, "bold")).pack(anchor="w", pady=(0, 10))
        self.desc_text = ctk.CTkTextbox(row6, height=180, font=("Arial", 15), border_width=1, border_color="#BDC3C7")
        self.desc_text.pack(fill="x")

        # --- Row 7: Photo Uploads ---
        row7 = ctk.CTkFrame(content, fg_color="transparent")
        row7.pack(fill="x", padx=30, pady=(20, 10))
        
        ctk.CTkLabel(row7, text="Upload Photos (Max 5):", font=("Arial", 15, "bold")).pack(anchor="w", pady=(0, 10))
        
        photo_frame = ctk.CTkFrame(row7, fg_color="transparent")
        photo_frame.pack(fill="x")
        
        self.photo_btns = []
        for i in range(5):
            btn = ctk.CTkButton(photo_frame, text=f"📷 Photo {i+1}", height=45, fg_color="#3498DB", hover_color="#2980B9", font=("Arial", 14, "bold"), command=lambda idx=i: self.upload_photo(idx))
            btn.pack(side="left", expand=True, padx=5, fill="x")
            self.photo_btns.append(btn)

        # Submit Button
        submit_btn = ctk.CTkButton(main_frame, text="✅ Publish Marketplace Listing", fg_color="#27AE60", hover_color="#229954", font=("Arial", 20, "bold"), height=60, command=self.save_data)
        submit_btn.pack(pady=(10, 30), padx=30, fill="x")

    # ---> NEW: Function to generate a new token <---
    def generate_new_token(self):
        self.token_var.set(f"IT-{random.randint(10000, 99999)}")

    def update_dynamic_title(self, category_name):
        self.header_label.configure(text=f"📦 Marketplace Listing: {category_name} (New & Pre-Owned)")
        try:
            self.category_combo.set(category_name)
        except:
            pass

    def upload_photo(self, idx):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png")])
        if file_path:
            self.image_paths[idx] = file_path
            self.photo_btns[idx].configure(text="✅ Loaded", fg_color="#27AE60")

    def save_data(self):
        title = self.title_entry.get().strip()
        price = self.price_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not title or not price or not phone:
            messagebox.showerror("Error", "Title, Price, and Phone are mandatory fields!")
            return

        try:
            price_val = float(price)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid price!")
            return

        upload_dir = "uploads/items"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

        saved_images = ["", "", "", "", ""]
        for i, path in enumerate(self.image_paths):
            if path:
                ext = os.path.splitext(path)[1]
                filename = f"{self.token_var.get()}_{i+1}{ext}"
                dest = os.path.join(upload_dir, filename)
                shutil.copy(path, dest)
                saved_images[i] = dest

        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute('''INSERT INTO second_hand_items 
                           (token, title, category, condition, delivery, warranty, price, is_nego, description, location, phone, is_priority, img_1, img_2, img_3, img_4, img_5, status, post_date)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                           (self.token_var.get(), title, self.category_combo.get(), self.condition_combo.get(), 
                            self.delivery_combo.get(), self.warranty_combo.get(), price_val, self.nego_var.get(), 
                            self.desc_text.get("1.0", "end-1c"), self.location_entry.get(), phone, 
                            self.priority_var.get(), saved_images[0], saved_images[1], saved_images[2], saved_images[3], saved_images[4], 
                            'active', current_time))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Listing '{title}' successfully published!")
            
            self.title_entry.delete(0, 'end')
            self.price_entry.delete(0, 'end')
            self.desc_text.delete("1.0", "end")
            self.location_entry.delete(0, 'end')
            self.token_var.set(f"IT-{random.randint(10000, 99999)}")
            self.image_paths = [""] * 5
            for btn in self.photo_btns:
                btn.configure(text=f"📷 Photo", fg_color="#3498DB")
            
        except Exception as e:
            messagebox.showerror("Database Error", str(e))