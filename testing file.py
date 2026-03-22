import customtkinter as ctk
from tkinter import filedialog, messagebox
import sqlite3
import spare_parts  # உங்களுடைய ஸ்பேர் பார்ட்ஸ் ஃபைல்

# --- மாடர்ன் தீம் செட்டிங்ஸ் ---
ctk.set_appearance_mode("light") 
ctk.set_default_color_theme("blue")

def setup_db():
    """டைனமிக் முறையில் டேட்டாபேஸை உருவாக்குகிறோம்"""
    conn = sqlite3.connect('all_in_one_cars.db')
    cursor = conn.cursor()

    # --- 1. மெயின் Cars டேபிள் ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_name TEXT, phone TEXT, whatsapp TEXT, email TEXT,
            brand TEXT, model TEXT, year TEXT, gearbox TEXT,
            brakes_cond TEXT, tires_cond TEXT, engine_cc INTEGER,
            selling_price REAL, taking_price REAL, down_payment REAL, loan_amount REAL,
            comm_percent REAL, commission REAL, road_tax REAL, insurance REAL,
            img_front TEXT, img_back TEXT, img_side1 TEXT, img_side2 TEXT
        )
    ''')

    # ---> பழைய டேட்டாபேஸில் புதிய காலம்களை (Nego, Views, Rating) பிழையில்லாமல் சேர்க்கும் லாஜிக் <---
    cursor.execute("PRAGMA table_info(cars)")
    columns = [col[1] for col in cursor.fetchall()]
    if "is_nego" not in columns:
        cursor.execute("ALTER TABLE cars ADD COLUMN is_nego TEXT DEFAULT 'No'")
        cursor.execute("ALTER TABLE cars ADD COLUMN view_count INTEGER DEFAULT 0")
        cursor.execute("ALTER TABLE cars ADD COLUMN star_rating REAL DEFAULT 0.0")

    # ---> புதிய மாற்றம்: நம்பர் பிளேட் மற்றும் லொகேஷனுக்கான காலம்கள் சேர்ப்பு <---
    if "plate_number" not in columns:
        cursor.execute("ALTER TABLE cars ADD COLUMN plate_number TEXT DEFAULT ''")
        cursor.execute("ALTER TABLE cars ADD COLUMN reg_location TEXT DEFAULT ''")
        cursor.execute("ALTER TABLE cars ADD COLUMN upload_location TEXT DEFAULT 'Jelutong, Penang, Malaysia'") # தற்போதைய லொகேஷன்

    # --- 2. ஸ்பேர் பார்ட்ஸ் டேபிள் ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS spare_parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            car_id INTEGER,          
            brand TEXT,
            model TEXT,
            part_name TEXT,         
            part_details TEXT,      
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (car_id) REFERENCES cars (id)
        )
    ''')

    # --- 3. புதிய Brands மற்றும் Models டேபிள் ---
    cursor.execute('''CREATE TABLE IF NOT EXISTS car_brands (id INTEGER PRIMARY KEY AUTOINCREMENT, brand_name TEXT UNIQUE)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS car_models (id INTEGER PRIMARY KEY AUTOINCREMENT, brand_id INTEGER, model_name TEXT, FOREIGN KEY(brand_id) REFERENCES car_brands(id))''')

    # --- 4. பிராண்டுகள் மற்றும் மாடல்களை Database-ல் ஏற்றுதல் (முதல் முறை மட்டும்) ---
    initial_data = {
        "Toyota": ["Vios", "Yaris", "Corolla", "Camry", "Hilux", "Alphard", "Vellfire"],
        "Honda": ["City", "Civic", "Accord", "HR-V", "CR-V", "Jazz"],
        "Nissan": ["Almera", "Serena", "X-Trail", "Navara", "Sylphy"],
        "Proton": ["Saga", "Persona", "Iriz", "X50", "X70", "X90", "Exora", "Wira"],
        "Perodua": ["Axia", "Myvi", "Bezza", "Ativa", "Alza", "Aruz", "Kelisa"],
        "Mazda": ["Mazda2", "Mazda3", "CX-3", "CX-5", "CX-30"]
        # மற்ற பிராண்டுகள் அப்படியே உள்ளன...
    }

    cursor.execute("SELECT COUNT(*) FROM car_brands")
    if cursor.fetchone()[0] == 0:
        for brand, models in initial_data.items():
            cursor.execute("INSERT OR IGNORE INTO car_brands (brand_name) VALUES (?)", (brand,))
            cursor.execute("SELECT id FROM car_brands WHERE brand_name = ?", (brand,))
            brand_id = cursor.fetchone()[0]
            for model in models:
                cursor.execute("INSERT INTO car_models (brand_id, model_name) VALUES (?, ?)", (brand_id, model))
    
    conn.commit()
    conn.close()


class AdminPanel(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("All in One - Admin Panel")
        self.geometry("900x900") 
        self.configure(fg_color="#F0F2F5") 
        
        self.img_paths = {"front": "", "back": "", "side1": "", "side2": ""}
        self.val_road_tax = 0.0
        self.val_insurance = 0.0
        self.val_loan_amount = 0.0
        self.val_commission_amt = 0.0

        # =====================================================================
        # ---> பிராண்ட் ஹெடர் <---
        # =====================================================================
        self.header_frame = ctk.CTkFrame(self, fg_color="#1768E0", corner_radius=0, height=55)
        self.header_frame.pack(fill="x", side="top")
        
        self.logo_frame = ctk.CTkFrame(self.header_frame, fg_color="#C0392B", width=150, height=45, corner_radius=10)
        self.logo_frame.pack(side="left", padx=(30, 10), pady=10)
        self.logo_frame.pack_propagate(False) 
        
        self.logo_letter = ctk.CTkLabel(self.logo_frame, text="All in one", text_color="#FAF2F2", font=("Arial", 22, "bold"))
        self.logo_letter.place(relx=0.5, rely=0.5, anchor="center")

        # ஸ்க்ரோல் வசதி
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=850, height=800, fg_color="transparent")
        self.scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

        # --- 1. User Details Section ---
        user_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        user_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(user_frame, text="👤 User Details (Owner Info)", font=("Arial", 16, "bold"), text_color="#0066CC").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)

        ctk.CTkLabel(user_frame, text="Owner Name:", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", pady=5, padx=10)
        self.ent_name = ctk.CTkEntry(user_frame, width=200, fg_color="white", text_color="black")
        self.ent_name.grid(row=1, column=1, padx=10, pady=5)

        ctk.CTkLabel(user_frame, text="Phone Number:", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=2, sticky="w", pady=5, padx=10)
        self.ent_phone = ctk.CTkEntry(user_frame, width=200, fg_color="white", text_color="black")
        self.ent_phone.grid(row=1, column=3, padx=10, pady=5)

        ctk.CTkLabel(user_frame, text="WhatsApp:", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5, padx=10)
        self.ent_whatsapp = ctk.CTkEntry(user_frame, width=200, fg_color="white", text_color="black")
        self.ent_whatsapp.grid(row=2, column=1, padx=10, pady=5)

        ctk.CTkLabel(user_frame, text="Email:", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=2, sticky="w", pady=5, padx=10)
        self.ent_email = ctk.CTkEntry(user_frame, width=200, fg_color="white", text_color="black")
        self.ent_email.grid(row=2, column=3, padx=10, pady=5)

        # --- 2. Car Details & Inspection Section ---
        car_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        car_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(car_frame, text="🚗 Car Details & Inspection", font=("Arial", 16, "bold"), text_color="#0066CC").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)

        # Brand Frame
        ctk.CTkLabel(car_frame, text="Brand:", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", pady=5, padx=10)
        brand_inner_frame = ctk.CTkFrame(car_frame, fg_color="transparent")
        brand_inner_frame.grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        self.cb_brand = ctk.CTkComboBox(brand_inner_frame, values=[], width=140, fg_color="white", text_color="black", command=self.on_brand_change)
        self.cb_brand.pack(side="left")
        
        self.ent_new_brand = ctk.CTkEntry(brand_inner_frame, width=120, placeholder_text="Enter new brand", fg_color="white", text_color="black")

        # Model Frame
        ctk.CTkLabel(car_frame, text="Model:", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=2, sticky="w", pady=5, padx=10)
        model_inner_frame = ctk.CTkFrame(car_frame, fg_color="transparent")
        model_inner_frame.grid(row=1, column=3, sticky="w", padx=10, pady=5)

        self.cb_model = ctk.CTkComboBox(model_inner_frame, values=["முதலில் பிராண்டை தேர்ந்தெடுக்கவும்"], width=140, fg_color="white", text_color="black", command=self.on_model_change)
        self.cb_model.pack(side="left")

        self.ent_new_model = ctk.CTkEntry(model_inner_frame, width=120, placeholder_text="Enter new model", fg_color="white", text_color="black")

        ctk.CTkLabel(car_frame, text="Gearbox:", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5, padx=10)
        self.cb_gearbox = ctk.CTkComboBox(car_frame, values=["Manual", "CVT", "ATF", "IMT", "DCT/DSG"], width=200, fg_color="white", text_color="black")
        self.cb_gearbox.grid(row=2, column=1, padx=10, pady=5)
        
        ctk.CTkLabel(car_frame, text="Engine CC (eg. 1500):", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=2, sticky="w", pady=5, padx=10)
        self.ent_cc = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_cc.grid(row=2, column=3, padx=10, pady=5)

        ctk.CTkLabel(car_frame, text="Brakes Condition:", text_color="black", font=("Arial", 12, "bold")).grid(row=3, column=0, sticky="w", pady=5, padx=10)
        self.cb_brakes = ctk.CTkComboBox(car_frame, values=["10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%", "100%"], width=200, fg_color="white", text_color="black")
        self.cb_brakes.grid(row=3, column=1, padx=10, pady=5)

        ctk.CTkLabel(car_frame, text="Tires Condition:", text_color="black", font=("Arial", 12, "bold")).grid(row=3, column=2, sticky="w", pady=5, padx=10)
        self.cb_tires = ctk.CTkComboBox(car_frame, values=["10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%", "100%"], width=200, fg_color="white", text_color="black")
        self.cb_tires.grid(row=3, column=3, padx=10, pady=5)

        # ---> புதிய மாற்றம்: நம்பர் பிளேட், லொகேஷன் மற்றும் விஷுவல் டிசைன் ஆரம்பம் <---
        
        ctk.CTkLabel(car_frame, text="Plate Number (e.g. WCU 1234):", text_color="black", font=("Arial", 12, "bold")).grid(row=4, column=0, sticky="w", pady=5, padx=10)
        self.ent_plate_number = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_plate_number.grid(row=4, column=1, padx=10, pady=5)
        self.ent_plate_number.bind("<KeyRelease>", self.update_plate_visual) # டைப் செய்யும்போதே விஷுவல் மாறும்

        ctk.CTkLabel(car_frame, text="Reg Location (e.g. KL):", text_color="black", font=("Arial", 12, "bold")).grid(row=4, column=2, sticky="w", pady=5, padx=10)
        self.ent_reg_location = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_reg_location.grid(row=4, column=3, padx=10, pady=5)

        # பிளேட் விஷுவல் பாக்ஸ் (கருப்பு பேக்ரவுண்ட், வெள்ளை எழுத்து)
        visual_frame = ctk.CTkFrame(car_frame, fg_color="#f9f9f9", corner_radius=5)
        visual_frame.grid(row=5, column=0, columnspan=4, pady=10, padx=10, sticky="w")
        
        ctk.CTkLabel(visual_frame, text="Status: Posted 2 days ago", text_color="gray", font=("Arial", 12, "bold")).pack(side="left", padx=(10, 15), pady=5)
        
        # இதுதான் நீங்கள் கேட்ட அந்த நம்பர் பிளேட் பிக்சர் எஃபெக்ட்
        self.lbl_plate_visual = ctk.CTkLabel(visual_frame, text=" WCU ", fg_color="black", text_color="white", font=("Arial", 18, "bold"), corner_radius=6, padx=10, pady=2)
        self.lbl_plate_visual.pack(side="left", pady=5, padx=5)
        
        # ---> புதிய மாற்றம் முடிவு <---

        ctk.CTkLabel(car_frame, text="Spare Parts URL:", text_color="black", font=("Arial", 12, "bold")).grid(row=6, column=0, sticky="w", pady=10, padx=10)
        self.ent_url = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_url.grid(row=6, column=1, padx=10, pady=10)

        self.btn_fetch_parts = ctk.CTkButton(car_frame, text="🔍 Auto-Fetch Spare Parts", command=self.fetch_spare_parts, fg_color="#0066CC")
        self.btn_fetch_parts.grid(row=6, column=2, columnspan=2, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(car_frame, text="--- OR Manual Entry (For Old Cars) ---", text_color="gray").grid(row=7, column=0, columnspan=4, pady=5)

        ctk.CTkLabel(car_frame, text="Engine Oil:", text_color="black", font=("Arial", 12, "bold")).grid(row=8, column=0, sticky="w", pady=5, padx=10)
        self.ent_manual_eng_oil = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_manual_eng_oil.grid(row=8, column=1, padx=10, pady=5)

        ctk.CTkLabel(car_frame, text="Brake Pad:", text_color="black", font=("Arial", 12, "bold")).grid(row=8, column=2, sticky="w", pady=5, padx=10)
        self.ent_manual_brk_pad = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_manual_brk_pad.grid(row=8, column=3, padx=10, pady=5)

        ctk.CTkLabel(car_frame, text="Oil Filter:", text_color="black", font=("Arial", 12, "bold")).grid(row=9, column=0, sticky="w", pady=5, padx=10)
        self.ent_manual_oil_fil = ctk.CTkEntry(car_frame, width=200, fg_color="white", text_color="black")
        self.ent_manual_oil_fil.grid(row=9, column=1, padx=10, pady=5)

        self.btn_save_manual = ctk.CTkButton(car_frame, text="✍️ Save Parts Manually", command=self.save_manual_parts, fg_color="#0066CC")
        self.btn_save_manual.grid(row=9, column=2, columnspan=2, padx=10, pady=5, sticky="w")

        # --- 3. Commission & Financials Section ---
        fin_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        fin_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(fin_frame, text="💰 Financials (Admin Only)", font=("Arial", 16, "bold"), text_color="#CC0000").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)

        # ---> INGU THAAN NEGO CHECKBOX ADD PANNIRUKEN <---
        ctk.CTkLabel(fin_frame, text="Selling Price (RM):", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", pady=5, padx=10)
        
        sell_inner_frame = ctk.CTkFrame(fin_frame, fg_color="transparent")
        sell_inner_frame.grid(row=1, column=1, sticky="w", padx=10, pady=5)
        
        self.ent_sell = ctk.CTkEntry(sell_inner_frame, width=130, fg_color="white", text_color="black")
        self.ent_sell.pack(side="left")
        
        self.chk_nego_var = ctk.StringVar(value="No") # Default ஆக No
        self.chk_nego = ctk.CTkCheckBox(sell_inner_frame, text="Nego", variable=self.chk_nego_var, onvalue="Yes", offvalue="No", text_color="black", font=("Arial", 11, "bold"), width=60)
        self.chk_nego.pack(side="left", padx=(10, 0))
        # ------------------------------------------------

        ctk.CTkLabel(fin_frame, text="Taking Price (RM):", text_color="black", font=("Arial", 12, "bold")).grid(row=1, column=2, sticky="w", pady=5, padx=10)
        self.ent_take = ctk.CTkEntry(fin_frame, width=200, fg_color="white", text_color="black")
        self.ent_take.grid(row=1, column=3, padx=10, pady=5)

        ctk.CTkLabel(fin_frame, text="Down Payment (RM):", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w", pady=5, padx=10)
        self.ent_down_payment = ctk.CTkEntry(fin_frame, width=200, fg_color="white", text_color="black")
        self.ent_down_payment.grid(row=2, column=1, padx=10, pady=5)

        ctk.CTkLabel(fin_frame, text="Commission (%):", text_color="black", font=("Arial", 12, "bold")).grid(row=2, column=2, sticky="w", pady=5, padx=10)
        self.ent_comm_percent = ctk.CTkEntry(fin_frame, width=200, fg_color="white", text_color="black")
        self.ent_comm_percent.grid(row=2, column=3, padx=10, pady=5)
        self.ent_comm_percent.insert(0, "3.0") 

        self.btn_calc_fin = ctk.CTkButton(fin_frame, text="Calculate Finance", command=self.calc_finance, fg_color="#CC0000")
        self.btn_calc_fin.grid(row=3, column=0, padx=15, pady=15)

        self.lbl_loan_amt = ctk.CTkLabel(fin_frame, text="Loan Amount: RM 0.00", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_loan_amt.grid(row=3, column=1, padx=10, pady=15, sticky="w")

        self.lbl_comm_amt = ctk.CTkLabel(fin_frame, text="Commission Amt: RM 0.00", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_comm_amt.grid(row=3, column=2, columnspan=2, padx=10, pady=15, sticky="w")

        # --- 4. Road Tax & Insurance Section ---
        tax_frame = ctk.CTkFrame(self.scroll_frame, fg_color="#e6f2ff") 
        tax_frame.pack(fill="x", pady=15, padx=10)
        ctk.CTkLabel(tax_frame, text="🛡️ Road Tax & Insurance (Approx)", font=("Arial", 16, "bold"), text_color="#004d99").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)

        self.btn_calc_tax = ctk.CTkButton(tax_frame, text="Calculate Tax & Insurance", command=self.calc_tax_and_ins, fg_color="#1f538d")
        self.btn_calc_tax.grid(row=1, column=0, padx=15, pady=10)

        self.lbl_road_tax = ctk.CTkLabel(tax_frame, text="Road Tax: RM 0.00", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_road_tax.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        self.lbl_insurance = ctk.CTkLabel(tax_frame, text="Insurance: RM 0.00", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_insurance.grid(row=1, column=2, padx=20, pady=10, sticky="w")

        # --- 5. Photos Upload Section ---
        photo_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        photo_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(photo_frame, text="📸 Car Photos (Min 4)", font=("Arial", 16, "bold"), text_color="#0066CC").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)

        self.btn_front = ctk.CTkButton(photo_frame, text="Upload Front View", command=lambda: self.upload_img("front"), fg_color="#1f538d")
        self.btn_front.grid(row=1, column=0, padx=10, pady=5)
        
        self.btn_back = ctk.CTkButton(photo_frame, text="Upload Back View", command=lambda: self.upload_img("back"), fg_color="#1f538d")
        self.btn_back.grid(row=1, column=1, padx=10, pady=5)
        
        self.btn_side1 = ctk.CTkButton(photo_frame, text="Upload Side 1", command=lambda: self.upload_img("side1"), fg_color="#1f538d")
        self.btn_side1.grid(row=1, column=2, padx=10, pady=5)
        
        self.btn_side2 = ctk.CTkButton(photo_frame, text="Upload Side 2", command=lambda: self.upload_img("side2"), fg_color="#1f538d")
        self.btn_side2.grid(row=1, column=3, padx=10, pady=5)

        # --- 6. Action Buttons ---
        btn_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        btn_frame.pack(pady=30)

        ctk.CTkButton(btn_frame, text="💾 Save / Insert Data", command=self.save_data, width=250, height=45, fg_color="#28a745", hover_color="#218838", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btn_frame, text="✏️ Edit / Update Data", command=self.edit_data, width=250, height=45, fg_color="#ffc107", text_color="black", hover_color="#e0a800", font=("Arial", 14, "bold")).grid(row=0, column=1, padx=10)

        self.populate_brands()

    # ---> புதிய மாற்றம்: டைப் செய்யும் போது பிளேட் டிசைன் மாற ஃபங்ஷன் <---
    def update_plate_visual(self, event):
        plate = self.ent_plate_number.get().upper().strip()
        if not plate:
            plate = " WCU "
        # ஸ்பேஸ் விட்டு அழகாகக் காட்ட
        self.lbl_plate_visual.configure(text=f" {plate} ")

    # ================= DYNAMIC DROP-DOWN & MANUAL ENTRY LOGIC =================
    
    def populate_brands(self):
        conn = sqlite3.connect('all_in_one_cars.db')
        cursor = conn.cursor()
        cursor.execute("SELECT brand_name FROM car_brands ORDER BY brand_name ASC")
        brands = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        brands.append("Other") 
        self.cb_brand.configure(values=brands)
        self.cb_brand.set("Select Brand")

    def on_brand_change(self, selected_brand):
        if selected_brand == "Other":
            self.ent_new_brand.pack(side="left", padx=5) 
            self.cb_model.configure(values=["Other"])
            self.cb_model.set("Other")
            self.on_model_change("Other") 
        else:
            self.ent_new_brand.pack_forget() 
            self.ent_new_brand.delete(0, 'end')
            
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM car_brands WHERE brand_name = ?", (selected_brand,))
            brand_row = cursor.fetchone()
            
            if brand_row:
                brand_id = brand_row[0]
                cursor.execute("SELECT model_name FROM car_models WHERE brand_id = ? ORDER BY model_name ASC", (brand_id,))
                models = [row[0] for row in cursor.fetchall()]
                models.append("Other") 
                self.cb_model.configure(values=models)
                self.cb_model.set(models[0] if models else "Other")
                self.on_model_change(models[0] if models else "Other")
            conn.close()

    def on_model_change(self, selected_model):
        if selected_model == "Other":
            self.ent_new_model.pack(side="left", padx=5) 
        else:
            self.ent_new_model.pack_forget() 
            self.ent_new_model.delete(0, 'end')

    # ================= மற்ற ஃபங்ஷன்கள் =================

    def calc_tax_and_ins(self):
        try:
            cc = int(self.ent_cc.get())
            if cc <= 1000: tax = 20.00
            elif cc <= 1200: tax = 55.00
            elif cc <= 1400: tax = 70.00
            elif cc <= 1600: tax = 90.00
            elif cc <= 1800: tax = 200.00 + ((cc - 1600) * 0.40)
            elif cc <= 2000: tax = 280.00 + ((cc - 1800) * 0.50)
            else: tax = 380.00
            self.val_road_tax = tax
            self.lbl_road_tax.configure(text=f"Road Tax: RM {tax:,.2f}")

            sell_price = float(self.ent_sell.get() or 0)
            if sell_price > 0:
                ins = sell_price * 0.03
                self.val_insurance = ins
                self.lbl_insurance.configure(text=f"Insurance: RM {ins:,.2f}")
            else:
                self.lbl_insurance.configure(text="Insurance: Enter Sell Price!")
        except ValueError:
            messagebox.showwarning("Input Error", "சரியான Engine CC மற்றும் Selling Price உள்ளிடுங்கள்!")

    def calc_finance(self):
        try:
            sell_price = float(self.ent_sell.get())
            down_pay = float(self.ent_down_payment.get() or 0)
            comm_pct = float(self.ent_comm_percent.get() or 0)
            self.val_loan_amount = sell_price - down_pay
            self.val_commission_amt = sell_price * (comm_pct / 100)

            self.lbl_loan_amt.configure(text=f"Loan Amount: RM {self.val_loan_amount:,.2f}")
            self.lbl_comm_amt.configure(text=f"Commission: RM {self.val_commission_amt:,.2f}")
        except ValueError:
            messagebox.showwarning("Input Error", "Selling Price, Down Payment, மற்றும் Commission % எண்களாக உள்ளிடுங்கள்!")

    def fetch_spare_parts(self):
        brand = self.cb_brand.get()
        model = self.cb_model.get()
        if brand == "Other": brand = self.ent_new_brand.get()
        if model == "Other": model = self.ent_new_model.get()
        
        url = self.ent_url.get()
        if not brand or not model or not url:
            messagebox.showwarning("Warning", "Brand, Model மற்றும் URL-ஐ உள்ளிடவும்!")
            return
        self.btn_fetch_parts.configure(text="Fetching...", state="disabled")
        self.update_idletasks()
        try:
            result = spare_parts.fetch_and_save_spare_parts(brand, model, url)
            if "வெற்றி" in result or "Success" in result: messagebox.showinfo("Success", result)
            else: messagebox.showerror("Error", result)
        except Exception as e: messagebox.showerror("Error", f"பிழை: {e}")
        finally: self.btn_fetch_parts.configure(text="🔍 Auto-Fetch Spare Parts", state="normal")

    def save_manual_parts(self):
        brand = self.cb_brand.get()
        model = self.cb_model.get()
        if brand == "Other": brand = self.ent_new_brand.get()
        if model == "Other": model = self.ent_new_model.get()
        
        eng_oil = self.ent_manual_eng_oil.get()
        brk_pad = self.ent_manual_brk_pad.get()
        oil_fil = self.ent_manual_oil_fil.get()
        if not brand or not model:
            messagebox.showwarning("Warning", "Brand மற்றும் Model-ஐ உள்ளிடவும்!")
            return
        try:
            if hasattr(spare_parts, 'save_manual_data'):
                result = spare_parts.save_manual_data(brand, model, eng_oil, brk_pad, oil_fil)
                messagebox.showinfo("Success", result)
        except Exception as e: messagebox.showerror("Error", f"Error: {e}")

    def upload_img(self, view):
        filepath = filedialog.askopenfilename(title=f"Select {view} image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if filepath:
            self.img_paths[view] = filepath
            if view == "front": self.btn_front.configure(fg_color="#28a745", text="Front View ✅")
            elif view == "back": self.btn_back.configure(fg_color="#28a745", text="Back View ✅")
            elif view == "side1": self.btn_side1.configure(fg_color="#28a745", text="Side 1 ✅")
            elif view == "side2": self.btn_side2.configure(fg_color="#28a745", text="Side 2 ✅")

    def save_data(self):
        final_brand = self.cb_brand.get()
        final_model = self.cb_model.get()

        conn = sqlite3.connect('all_in_one_cars.db')
        cursor = conn.cursor()

        if final_brand == "Other":
            final_brand = self.ent_new_brand.get().strip()
            if not final_brand:
                messagebox.showerror("Error", "Please enter the new Brand Name!")
                return
            
            cursor.execute("SELECT id FROM car_brands WHERE brand_name=? COLLATE NOCASE", (final_brand,))
            res = cursor.fetchone()
            if not res:
                cursor.execute("INSERT INTO car_brands (brand_name) VALUES (?)", (final_brand,))
                brand_id = cursor.lastrowid
            else:
                brand_id = res[0]
        else:
            cursor.execute("SELECT id FROM car_brands WHERE brand_name=?", (final_brand,))
            brand_id = cursor.fetchone()[0]

        if final_model == "Other":
            final_model = self.ent_new_model.get().strip()
            if not final_model:
                messagebox.showerror("Error", "Please enter the new Model Name!")
                return
            
            cursor.execute("SELECT id FROM car_models WHERE brand_id=? AND model_name=? COLLATE NOCASE", (brand_id, final_model))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO car_models (brand_id, model_name) VALUES (?, ?)", (brand_id, final_model))

        try:
            # ---> புதிய மாற்றம்: புதிய காலம்களை (plate, location) டேட்டாபேஸில் பதிவு செய்யும் லாஜிக் <---
            cursor.execute('''
                INSERT INTO cars (
                    owner_name, phone, whatsapp, email, brand, model, gearbox, 
                    brakes_cond, tires_cond, engine_cc, selling_price, taking_price, 
                    down_payment, loan_amount, comm_percent, commission, road_tax, insurance,
                    img_front, img_back, img_side1, img_side2, is_nego,
                    plate_number, reg_location, upload_location
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.ent_name.get(), self.ent_phone.get(), self.ent_whatsapp.get(), self.ent_email.get(),
                final_brand, final_model, self.cb_gearbox.get(), 
                self.cb_brakes.get(), self.cb_tires.get(), 
                self.ent_cc.get(), 
                self.ent_sell.get(), self.ent_take.get(), 
                self.ent_down_payment.get(), self.val_loan_amount, 
                self.ent_comm_percent.get(), self.val_commission_amt, 
                self.val_road_tax, self.val_insurance, 
                self.img_paths["front"], self.img_paths["back"], self.img_paths["side1"], self.img_paths["side2"],
                self.chk_nego_var.get(),
                self.ent_plate_number.get().upper(),      # Plate Number
                self.ent_reg_location.get(),             # Reg Location
                "Jelutong, Penang, Malaysia"             # Upload Location (Automated Background Data)
            ))
            conn.commit()
            messagebox.showinfo("Success", "Car details saved successfully with Plate Design & Location!")
            self.destroy() 
        except Exception as e:
            messagebox.showerror("Error", f"Database Error: {e}")
        finally:
            conn.close()

    def edit_data(self):
        messagebox.showinfo("Edit Mode", "Select a record from the list to update details.")

if __name__ == "__main__":
    setup_db()
    app = AdminPanel()
    app.mainloop()