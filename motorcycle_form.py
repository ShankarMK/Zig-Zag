import customtkinter as ctk
from tkinter import filedialog, messagebox
import sqlite3
import random
from PIL import Image
from datetime import datetime
import os

class MotorcycleForm(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.img_paths = {f"img_{i}": "" for i in range(1, 11)}
        self.photo_buttons = {}
        self.current_edit_id = None
        
        self.init_db()
        self.setup_ui()

    def init_db(self):
        """Pazhaya table aanenkil puthiya columns (whatsapp, seller_notes, etc) automatic aayi add cheyyum"""
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            cursor.execute('''CREATE TABLE IF NOT EXISTS motorcycles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                salutation TEXT, owner_name TEXT, phone TEXT, whatsapp TEXT, token TEXT, make TEXT, model TEXT,
                power TEXT, torque TEXT, engine_cc TEXT, color TEXT, gearbox TEXT, mileage TEXT,
                selling_price REAL, taking_price REAL, road_tax REAL, insurance REAL,
                nego INTEGER, hot_deal INTEGER, status TEXT DEFAULT 'active', is_bidding INTEGER DEFAULT 0,
                img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT,
                img_6 TEXT, img_7 TEXT, img_8 TEXT, img_9 TEXT, img_10 TEXT,
                seller_notes TEXT
            )''')

            new_columns = [
                "salutation TEXT", "gearbox TEXT", "mileage TEXT", "whatsapp TEXT", "seller_notes TEXT",
                "token TEXT", "engine_cc TEXT", "color TEXT", "taking_price REAL", 
                "road_tax REAL", "insurance REAL", "nego INTEGER", "hot_deal INTEGER", 
                "status TEXT DEFAULT 'active'", "is_bidding INTEGER DEFAULT 0"
            ]
            
            for col in new_columns:
                try: cursor.execute(f"ALTER TABLE motorcycles ADD COLUMN {col}")
                except sqlite3.OperationalError: pass 
            
            conn.commit()
            conn.close()
        except Exception as e:
            print("DB Init Error:", e)

    def setup_ui(self):
        # 1. QUICK FIND BY TOKEN
        search_token_frame = ctk.CTkFrame(self, fg_color="#e9ecef", border_width=0, corner_radius=8)
        search_token_frame.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(search_token_frame, text="🔍 Quick Find by Token:", font=("Arial", 14, "bold"), text_color="#1768E0").pack(side="left", padx=15, pady=10)
        
        # Capitalize logic for Search Box
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.search_var.set(self.search_var.get().upper()) if self.search_var.get() != self.search_var.get().upper() else None)
        self.ent_search_token = ctk.CTkEntry(search_token_frame, placeholder_text="MT-12345", width=200, font=("Arial", 14, "bold"), textvariable=self.search_var)
        self.ent_search_token.pack(side="left", padx=10)
        ctk.CTkButton(search_token_frame, text="Search & Load", fg_color="#1768E0", text_color="white", command=self.search_by_token).pack(side="left", padx=10)

        # 2. TOP HEADING
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", pady=(20, 20))
        ctk.CTkLabel(title_frame, text="🏍️ Motorcycle Selling Form", font=("Arial", 28, "bold"), text_color="#1768E0").pack()

        # 3. OWNER & BIKE INFO
        info_main_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_main_frame.pack(fill="x")

        # Row 0: Owner Info
        ctk.CTkLabel(info_main_frame, text="Owner Name:", font=("Arial", 12, "bold"), text_color="black").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        sal_frame = ctk.CTkFrame(info_main_frame, fg_color="transparent")
        sal_frame.grid(row=0, column=1, sticky="w")
        self.cb_salutation = ctk.CTkComboBox(sal_frame, values=["MR.", "MISS.", "MRS.", "DR."], width=80, font=("Arial", 14, "bold"))
        self.cb_salutation.pack(side="left", padx=(0, 5))
        
        self.var_name = ctk.StringVar()
        self.var_name.trace_add("write", lambda *args: self.var_name.set(self.var_name.get().upper()) if self.var_name.get() != self.var_name.get().upper() else None)
        self.ent_name = ctk.CTkEntry(sal_frame, width=150, font=("Arial", 14, "bold"), textvariable=self.var_name)
        self.ent_name.pack(side="left")

        self.ent_phone = self.make_entry(info_main_frame, "Phone:", 0, 2)
        self.ent_phone.bind("<KeyRelease>", self.auto_fill_whatsapp) # Auto-fill bind
        
        # Row 1: WhatsApp & Token
        self.ent_whatsapp = self.make_entry(info_main_frame, "WhatsApp:", 1, 0)
        
        self.ent_token = self.make_entry(info_main_frame, "Token Number:", 1, 2)
        self.ent_token.configure(state="readonly")
        ctk.CTkButton(info_main_frame, text="🔄 Gen Token", width=100, command=self.generate_token).grid(row=1, column=4, padx=10, pady=5, sticky="w")

        # Row 2: Bike Info
        self.ent_make = self.make_entry(info_main_frame, "Make (Brand):", 2, 0)
        self.ent_model = self.make_entry(info_main_frame, "Model:", 2, 2)
        
        # Row 3: Power & Torque
        self.ent_power = self.make_entry(info_main_frame, "Power (hp):", 3, 0)
        self.ent_torque = self.make_entry(info_main_frame, "Torque (Nm):", 3, 2)
        
        # Row 4: CC & Color
        self.ent_cc = self.make_entry(info_main_frame, "Engine CC:", 4, 0)
        self.ent_cc.bind("<KeyRelease>", self.auto_calc_roadtax)
        self.cb_color = self.make_combo(info_main_frame, "Color:", ["BLACK", "RED", "BLUE", "WHITE", "SILVER", "OTHER"], 4, 2)

        # Row 5: Gearbox & Mileage
        self.cb_gearbox = self.make_combo(info_main_frame, "Gearbox:", ["4-SPEED", "5-SPEED", "6-SPEED", "AUTO", "CVT"], 5, 0)
        self.ent_mileage = self.make_entry(info_main_frame, "Mileage (km):", 5, 2)

        # Financials
        fin_frame = ctk.CTkFrame(self, fg_color="#F8F9FA", corner_radius=10)
        fin_frame.pack(fill="x", pady=15, ipady=10)
        
        self.ent_sell = self.make_entry(fin_frame, "Selling Price:", 0, 0)
        self.ent_sell.bind("<KeyRelease>", self.auto_calc_insurance)
        self.ent_take = self.make_entry(fin_frame, "Taking Price:", 0, 2)

        self.ent_road_tax = self.make_entry(fin_frame, "Road Tax (RM):", 1, 0)
        self.ent_insurance = self.make_entry(fin_frame, "Insurance (RM):", 1, 2)

        # Checkboxes
        chk_frame = ctk.CTkFrame(fin_frame, fg_color="transparent")
        chk_frame.grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=10)
        self.chk_nego = ctk.CTkCheckBox(chk_frame, text="Nego (Negotiable)", text_color="black")
        self.chk_nego.pack(side="left", padx=5)
        self.chk_hot_deal = ctk.CTkCheckBox(chk_frame, text="🔥 Hot Deal", text_color="#CC0000")
        self.chk_hot_deal.pack(side="left", padx=20)

        # 4. PHOTOS GRID
        photo_grid = ctk.CTkFrame(self, fg_color="transparent")
        photo_grid.pack(fill="x", pady=10)
        for i in range(1, 11):
            row = (i - 1) // 5; col = (i - 1) % 5
            btn = ctk.CTkButton(photo_grid, text=f"Photo {i}", width=100, command=lambda v=i: self.upload_img(f"img_{v}"))
            btn.grid(row=row, column=col, padx=5, pady=5)
            self.photo_buttons[f"img_{i}"] = btn

        # ---> NEW: SELLER NOTES TEXTBOX <---
        self.txt_seller_notes = ctk.CTkTextbox(self, height=120, border_width=1, border_color="#ccc", corner_radius=8)
        self.txt_seller_notes.pack(fill="x", padx=15, pady=5)
        self.txt_seller_notes.insert("0.0", "Motorcycle pathi details inga type pannunga...")

        # 5. BOTTOM CONTROLS
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(pady=30)
        
        self.btn_save = ctk.CTkButton(action_frame, text="💾 SAVE", command=self.save_data, fg_color="#28a745", width=150, height=40, font=("Arial", 14, "bold"))
        self.btn_save.pack(side="left", padx=15)
        
        ctk.CTkButton(action_frame, text="✏️ EDIT", command=self.edit_data, fg_color="#ffc107", text_color="black", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)
        
        ctk.CTkButton(action_frame, text="🗑️ DELETE", command=self.delete_data, fg_color="#dc3545", text_color="white", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)

        # Live Bidding Area
        self.bid_frame = ctk.CTkFrame(self, fg_color="#FDF2E9", border_width=1, border_color="#E67E22", corner_radius=8)
        self.bid_frame.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(self.bid_frame, text="⚖️ Live Bidding Controls", font=("Arial", 14, "bold"), text_color="#E67E22").pack(pady=5)
        
        self.btn_container = ctk.CTkFrame(self.bid_frame, fg_color="transparent")
        self.btn_container.pack()
        ctk.CTkButton(self.btn_container, text="🚀 Start Bidding", fg_color="#E67E22", width=300, font=("Arial", 14, "bold"), command=self.start_live_bidding).pack(side="left", padx=10)
        ctk.CTkButton(self.btn_container, text="🔒 Mark Sold", fg_color="#C0392B", width=300, font=("Arial", 14, "bold"), command=self.mark_sold_out).pack(side="left", padx=10)

        # Status Label for SOLD OUT
        self.lbl_status_display = ctk.CTkLabel(self.bid_frame, text="", font=("Arial", 32, "bold"), text_color="#C0392B")
        self.lbl_status_display.pack_forget()

    # --- UI HELPERS ---
    def make_entry(self, frame, label, r, c):
        ctk.CTkLabel(frame, text=label, font=("Arial", 12, "bold"), text_color="black").grid(row=r, column=c, sticky="w", padx=10, pady=5)
        var = ctk.StringVar()
        var.trace_add("write", lambda *args: var.set(var.get().upper()) if var.get() != var.get().upper() else None)
        ent = ctk.CTkEntry(frame, width=180, font=("Arial", 14, "bold"), textvariable=var)
        ent.grid(row=r, column=c+1, pady=5, sticky="w")
        return ent
        
    def make_combo(self, frame, label, vals, r, c):
        ctk.CTkLabel(frame, text=label, font=("Arial", 12, "bold"), text_color="black").grid(row=r, column=c, sticky="w", padx=10, pady=5)
        cb = ctk.CTkComboBox(frame, values=vals, width=180, font=("Arial", 14, "bold"))
        cb.grid(row=r, column=c+1, pady=5, sticky="w")
        return cb

    # --- WhatsApp Auto-Fill Logic ---
    def auto_fill_whatsapp(self, event=None):
        val = self.ent_phone.get()
        self.ent_whatsapp.delete(0, 'end')
        self.ent_whatsapp.insert(0, val)

    # --- CALCULATORS ---
    def auto_calc_insurance(self, event=None):
        try:
            price = float(self.ent_sell.get() or 0)
            ins_amt = price * 0.031
            self.ent_insurance.delete(0, 'end')
            self.ent_insurance.insert(0, f"{ins_amt:.2f}")
        except: pass

    def auto_calc_roadtax(self, event=None):
        try:
            cc = int(self.ent_cc.get() or 0)
            tax = 2 if cc <= 150 else 30 if cc <= 200 else 50 if cc <= 250 else 180 if cc <= 500 else 250
            self.ent_road_tax.delete(0, 'end')
            self.ent_road_tax.insert(0, str(tax))
        except: pass

    def generate_token(self):
        token = "MT-" + str(random.randint(10000, 99999))
        self.ent_token.configure(state="normal")
        self.ent_token.delete(0, 'end')
        self.ent_token.insert(0, token)
        self.ent_token.configure(state="readonly")

    def upload_img(self, view):
        path = filedialog.askopenfilename()
        if path: self.img_paths[view] = path; self.photo_buttons[view].configure(fg_color="#28a745", text="✅ SELECTED")

    # =========================================================
    # --- FUNCTIONAL DATABASE LOGICS (Save, Search, Edit, Delete) ---
    # =========================================================
    def save_data(self):
        token = self.ent_token.get()
        if not token:
            messagebox.showwarning("Warning", "Please Generate a Token first!")
            return
            
        try:
            data_tuple = (
                self.cb_salutation.get(), self.ent_name.get(), self.ent_phone.get(), self.ent_whatsapp.get(), token, 
                self.ent_make.get(), self.ent_model.get(), self.ent_power.get(), self.ent_torque.get(), 
                self.ent_cc.get(), self.cb_color.get(), self.cb_gearbox.get(), self.ent_mileage.get(),
                float(self.ent_sell.get() or 0), float(self.ent_take.get() or 0), 
                float(self.ent_road_tax.get() or 0), float(self.ent_insurance.get() or 0),
                self.chk_nego.get(), self.chk_hot_deal.get(), "active", 0,
                self.img_paths['img_1'], self.img_paths['img_2'], self.img_paths['img_3'], self.img_paths['img_4'], self.img_paths['img_5'],
                self.img_paths['img_6'], self.img_paths['img_7'], self.img_paths['img_8'], self.img_paths['img_9'], self.img_paths['img_10'],
                self.txt_seller_notes.get("1.0", "end-1c")
            )

            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            if self.current_edit_id:
                cursor.execute('''UPDATE motorcycles SET salutation=?, owner_name=?, phone=?, whatsapp=?, token=?, make=?, model=?, power=?, torque=?, engine_cc=?, color=?, gearbox=?, mileage=?, selling_price=?, taking_price=?, road_tax=?, insurance=?, nego=?, hot_deal=?, status=?, is_bidding=?, img_1=?, img_2=?, img_3=?, img_4=?, img_5=?, img_6=?, img_7=?, img_8=?, img_9=?, img_10=?, seller_notes=? WHERE id=?''', (*data_tuple, self.current_edit_id))
            else:
                cursor.execute('''INSERT INTO motorcycles (salutation, owner_name, phone, whatsapp, token, make, model, power, torque, engine_cc, color, gearbox, mileage, selling_price, taking_price, road_tax, insurance, nego, hot_deal, status, is_bidding, img_1, img_2, img_3, img_4, img_5, img_6, img_7, img_8, img_9, img_10, seller_notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data_tuple)
            
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"Motorcycle Data Saved!\nToken: {token}")
            self.reset_form()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

    def search_by_token(self):
        token = self.ent_search_token.get().strip()
        if not token: return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM motorcycles WHERE token=? COLLATE NOCASE", (token,))
            row = cursor.fetchone()
            conn.close()
            
            if row: 
                self.current_edit_id = row['id']
                self.load_row_into_ui(row)
                messagebox.showinfo("Loaded", "Motorcycle Data Loaded Successfully!")
            else:
                messagebox.showerror("Not Found", "Token Not Found in DB!")
        except Exception as e: messagebox.showerror("Error", str(e))

    def load_row_into_ui(self, row):
        r = dict(row)
        def set_val(ent, val): ent.delete(0, 'end'); ent.insert(0, str(val) if val else "")
        
        self.cb_salutation.set(r.get('salutation', 'MR.'))
        set_val(self.ent_name, r.get('owner_name', ''))
        set_val(self.ent_phone, r.get('phone', ''))
        set_val(self.ent_whatsapp, r.get('whatsapp', ''))
        
        self.ent_token.configure(state="normal"); set_val(self.ent_token, r.get('token', '')); self.ent_token.configure(state="readonly")
        
        set_val(self.ent_make, r.get('make', ''))
        set_val(self.ent_model, r.get('model', ''))
        set_val(self.ent_power, r.get('power', ''))
        set_val(self.ent_torque, r.get('torque', ''))
        set_val(self.ent_cc, r.get('engine_cc', ''))
        self.cb_color.set(r.get('color', 'BLACK'))
        self.cb_gearbox.set(r.get('gearbox', 'AUTO'))
        set_val(self.ent_mileage, r.get('mileage', ''))
        
        set_val(self.ent_sell, r.get('selling_price', ''))
        set_val(self.ent_take, r.get('taking_price', ''))
        set_val(self.ent_road_tax, r.get('road_tax', ''))
        set_val(self.ent_insurance, r.get('insurance', ''))
        
        self.txt_seller_notes.delete("1.0", "end")
        self.txt_seller_notes.insert("0.0", r.get('seller_notes', ''))
        
        if r.get('nego'): self.chk_nego.select()
        else: self.chk_nego.deselect()
            
        if r.get('hot_deal'): self.chk_hot_deal.select()
        else: self.chk_hot_deal.deselect()

        for i in range(1, 11): 
            k = f"img_{i}"; self.img_paths[k] = r.get(k, '')
            if r.get(k): self.photo_buttons[k].configure(fg_color="#28a745", text="✅ LOADED")

        self.btn_save.configure(text="💾 UPDATE", fg_color="#e67e22")
        
        if r.get('status') == 'sold':
            self.btn_container.pack_forget()
            self.lbl_status_display.configure(text="🚫 SOLD OUT")
            self.lbl_status_display.pack(pady=20)
        else:
            self.lbl_status_display.pack_forget()
            self.btn_container.pack(pady=10)

    def reset_form(self):
        self.current_edit_id = None
        self.btn_save.configure(text="💾 SAVE", fg_color="#28a745")
        for i in range(1, 11): self.photo_buttons[f"img_{i}"].configure(fg_color="#3a7ebf", text=f"PHOTO {i}")
        self.lbl_status_display.pack_forget()
        self.btn_container.pack(pady=10)
        
        self.ent_name.delete(0, 'end')
        self.ent_phone.delete(0, 'end')
        self.ent_whatsapp.delete(0, 'end')
        self.ent_make.delete(0, 'end')
        self.ent_model.delete(0, 'end')
        self.ent_power.delete(0, 'end')
        self.ent_torque.delete(0, 'end')
        self.ent_cc.delete(0, 'end')
        self.ent_mileage.delete(0, 'end')
        self.ent_sell.delete(0, 'end')
        self.ent_take.delete(0, 'end')
        
        self.txt_seller_notes.delete("1.0", "end")
        self.txt_seller_notes.insert("0.0", "Motorcycle pathi details inga type pannunga...")

    def edit_data(self):
        edit_win = ctk.CTkToplevel(self); edit_win.title("Edit Mode"); edit_win.geometry("400x300"); edit_win.attributes("-topmost", True)
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); conn.row_factory = sqlite3.Row; cursor = conn.cursor()
            cursor.execute("SELECT id, make, model FROM motorcycles ORDER BY id DESC")
            bikes = cursor.fetchall(); conn.close()
            cb = ctk.CTkComboBox(edit_win, values=[f"ID: {b['id']} - {b['make']} {b['model']}" for b in bikes], width=300); cb.pack(pady=20)
            def load_sel():
                cid = cb.get().split(" ")[1]
                conn = sqlite3.connect('all_in_one_cars.db'); conn.row_factory = sqlite3.Row; cursor = conn.cursor()
                cursor.execute("SELECT * FROM motorcycles WHERE id=?", (cid,)); r = cursor.fetchone(); conn.close()
                if r: 
                    self.current_edit_id = r['id']
                    self.load_row_into_ui(r)
                    edit_win.destroy()
            ctk.CTkButton(edit_win, text="LOAD DATA", command=load_sel).pack()
        except Exception as e: messagebox.showerror("Error", str(e))

    def delete_data(self):
        if not self.current_edit_id:
            messagebox.showwarning("Warning", "Load a record first via Search or Edit!")
            return
        if messagebox.askyesno("Delete", "Are you sure you want to delete this Motorcycle?"):
            try:
                conn = sqlite3.connect('all_in_one_cars.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM motorcycles WHERE id=?", (self.current_edit_id,))
                conn.commit(); conn.close()
                messagebox.showinfo("Deleted", "Record deleted successfully!")
                self.reset_form()
            except Exception as e: messagebox.showerror("Error", str(e))

    def start_live_bidding(self):
        if not self.current_edit_id: return messagebox.showwarning("Warning", "Load a Token first!")
        conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
        cursor.execute("UPDATE motorcycles SET is_bidding=1, status='active' WHERE id=?", (self.current_edit_id,))
        conn.commit(); conn.close()
        messagebox.showinfo("Live", "🔥 LIVE Bidding Started!")

    def mark_sold_out(self):
        if not self.current_edit_id: return messagebox.showwarning("Warning", "Load a Token first!")
        conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
        cursor.execute("UPDATE motorcycles SET status='sold', is_bidding=0 WHERE id=?", (self.current_edit_id,))
        conn.commit(); conn.close()
        self.btn_container.pack_forget()
        self.lbl_status_display.configure(text="🚫 SOLD OUT")
        self.lbl_status_display.pack(pady=20)
        messagebox.showinfo("Sold", "✅ Marked as SOLD OUT!")