import customtkinter as ctk
from tkinter import filedialog, messagebox
import sqlite3
import random
import db_manager
from PIL import Image
from datetime import datetime
import os
from bidding_logic import BiddingEngine 

class CarForm(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        self.img_paths = {f"img_{i}": "" for i in range(1, 11)}
        self.photo_buttons = {}
        self.current_edit_id = None
        
        self.init_db()
        self.setup_ui()
        self.populate_brands()

    def init_db(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            new_columns = [
                "nego INTEGER", "hot_deal INTEGER", "status TEXT DEFAULT 'active'", 
                "is_bidding INTEGER DEFAULT 0", "spare_url TEXT", "loan_amount REAL"
            ]
            for col in new_columns:
                try: cursor.execute(f"ALTER TABLE cars ADD COLUMN {col}")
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
        self.ent_search_token = ctk.CTkEntry(search_token_frame, placeholder_text="TK-12345", width=200, font=("Arial", 14, "bold"), textvariable=self.search_var)
        self.ent_search_token.pack(side="left", padx=10)
        ctk.CTkButton(search_token_frame, text="Search & Load", fg_color="#1768E0", text_color="white", command=self.search_by_token).pack(side="left", padx=10)

        # 2. TOP HEADING
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", pady=(10, 20))
        ctk.CTkLabel(title_frame, text="🚘 Car Selling Form", font=("Arial", 28, "bold"), text_color="#1768E0").pack()

        # --- Details Section ---
        u_title = ctk.CTkFrame(self, fg_color="transparent")
        u_title.pack(fill="x", pady=5)
        ctk.CTkLabel(u_title, text="👤 User Details", font=("Arial", 16, "bold"), text_color="#0066CC").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)
        user_content = ctk.CTkFrame(self, fg_color="transparent")
        user_content.pack(fill="x", pady=5)
        
        ctk.CTkLabel(user_content, text="Owner Name:", text_color="black", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        sal_frame = ctk.CTkFrame(user_content, fg_color="transparent")
        sal_frame.grid(row=0, column=1, sticky="w")
        self.cb_salutation = ctk.CTkComboBox(sal_frame, values=["MR.", "MISS.", "MRS.", "DR."], width=80, font=("Arial", 14, "bold"))
        self.cb_salutation.pack(side="left", padx=(0, 5)); self.cb_salutation.set("MR.")
        
        self.var_name = ctk.StringVar()
        self.var_name.trace_add("write", lambda *args: self.var_name.set(self.var_name.get().upper()) if self.var_name.get() != self.var_name.get().upper() else None)
        self.ent_name = ctk.CTkEntry(sal_frame, width=150, font=("Arial", 14, "bold"), textvariable=self.var_name)
        self.ent_name.pack(side="left")

        # Phone and WhatsApp Auto-Fill
        self.ent_phone = self.make_entry(user_content, "Phone:", 0, 2)
        self.ent_phone.insert(0, "+601")
        self.ent_phone.bind("<KeyRelease>", self.auto_fill_whatsapp)
        
        self.ent_whatsapp = self.make_entry(user_content, "WhatsApp:", 1, 0)
        self.ent_email = self.make_entry(user_content, "Email:", 1, 2)
        
        self.ent_token = self.make_entry(user_content, "Token Number:", 2, 0); self.ent_token.configure(state="readonly")
        self.btn_gen_token = ctk.CTkButton(user_content, text="🔄 Generate Token", width=120, fg_color="#8e44ad", hover_color="#732d91", font=("Arial", 12, "bold"), command=self.generate_token)
        self.btn_gen_token.grid(row=2, column=2, padx=10, pady=5, sticky="w")

        # 🚗 Car Details Area
        car_title = ctk.CTkFrame(self, fg_color="transparent")
        car_title.pack(fill="x", pady=5)
        ctk.CTkLabel(car_title, text="🚗 Car Details", font=("Arial", 16, "bold"), text_color="#0066CC").grid(row=0, column=0, columnspan=4, sticky="w", padx=15, pady=10)
        self.car_frame = ctk.CTkFrame(self, fg_color="transparent"); self.car_frame.pack(fill="x", pady=5)

        self.cb_brand = self.make_combo(self.car_frame, "Brand:", [], 0, 0); self.cb_brand.configure(command=self.on_brand_change)
        
        self.var_new_brand = ctk.StringVar()
        self.var_new_brand.trace_add("write", lambda *args: self.var_new_brand.set(self.var_new_brand.get().upper()) if self.var_new_brand.get() != self.var_new_brand.get().upper() else None)
        self.ent_new_brand = ctk.CTkEntry(self.car_frame, placeholder_text="NEW BRAND", width=120, font=("Arial", 14, "bold"), textvariable=self.var_new_brand)
        
        self.cb_model = self.make_combo(self.car_frame, "Model:", ["SELECT BRAND FIRST"], 0, 2)
        
        self.var_new_model = ctk.StringVar()
        self.var_new_model.trace_add("write", lambda *args: self.var_new_model.set(self.var_new_model.get().upper()) if self.var_new_model.get() != self.var_new_model.get().upper() else None)
        self.ent_new_model = ctk.CTkEntry(self.car_frame, placeholder_text="NEW MODEL", width=120, font=("Arial", 14, "bold"), textvariable=self.var_new_model)

        self.cb_gearbox = self.make_combo(self.car_frame, "Gearbox:", ["MANUAL", "CVT", "ATF", "IMT", "DCT/DSG"], 1, 0)
        self.ent_cc = self.make_combo(self.car_frame, "Engine CC:", ["1.0", "1.2", "1.3", "1.5", "1.6", "1.8", "2.0", "2.4", "2.5", "3.0"], 1, 2)
        self.ent_cc.configure(command=self.auto_calc_roadtax)

        years_list = [str(y) for y in range(2026, 1989, -1)]
        self.cb_mfg_year = self.make_combo(self.car_frame, "Mfg Year:", years_list, 2, 0)
        self.cb_reg_year = self.make_combo(self.car_frame, "Reg Year:", years_list, 2, 2)

        ctk.CTkLabel(self.car_frame, text="Mileage (km):", font=("Arial", 12, "bold")).grid(row=3, column=0, sticky="w", padx=10, pady=5)
        
        self.var_mileage = ctk.StringVar()
        self.var_mileage.trace_add("write", lambda *args: self.var_mileage.set(self.var_mileage.get().upper()) if self.var_mileage.get() != self.var_mileage.get().upper() else None)
        self.ent_mileage = ctk.CTkEntry(self.car_frame, placeholder_text="EX: 50,000", width=180, font=("Arial", 14, "bold"), textvariable=self.var_mileage)
        self.ent_mileage.grid(row=3, column=1, pady=5, sticky="w")
        
        self.cb_color = self.make_combo(self.car_frame, "Car Color:", ["WHITE", "BLACK", "SILVER", "RED", "BLUE", "OTHER"], 3, 2)
        self.ent_location = self.make_combo(self.car_frame, "Location:", ["PENANG", "KUALA LUMPUR", "SELANGOR", "JOHOR", "KEDAH", "PERAK", "MELAKA", "NEGERI SEMBILAN", "PAHANG", "KELANTAN", "TERENGGANU", "PERLIS", "SABAH", "SARAWAK", "PUTRAJAYA", "LABUAN", "OTHER"], 4, 0)

        # Financials
        fin_frame = ctk.CTkFrame(self, fg_color="transparent"); fin_frame.pack(fill="x", pady=5)
        self.ent_sell = self.make_entry(fin_frame, "Selling Price:", 0, 0); self.ent_sell.bind("<KeyRelease>", self.auto_calc_insurance)
        self.ent_take = self.make_entry(fin_frame, "Taking Price:", 0, 2)
        self.ent_down_payment = self.make_entry(fin_frame, "Down Payment:", 1, 0)
        self.ent_comm_percent = self.make_entry(fin_frame, "Commission %:", 1, 2); self.ent_comm_percent.insert(0, "3.0")
        self.ent_road_tax = self.make_entry(fin_frame, "Road Tax (RM):", 2, 0)
        self.ent_insurance = self.make_entry(fin_frame, "Insurance (RM):", 2, 2)

        # Checkboxes
        chk_frame = ctk.CTkFrame(fin_frame, fg_color="transparent")
        chk_frame.grid(row=3, column=0, columnspan=2, sticky="w", padx=10, pady=10)
        self.chk_nego = ctk.CTkCheckBox(chk_frame, text="Nego (Negotiable)", text_color="black")
        self.chk_nego.pack(side="left", padx=5)
        self.chk_hot_deal = ctk.CTkCheckBox(chk_frame, text="🔥 Hot Deal", text_color="#CC0000")
        self.chk_hot_deal.pack(side="left", padx=20)
        
        self.ent_url = ctk.CTkEntry(self)

        # Photos
        photo_grid = ctk.CTkFrame(self, fg_color="transparent"); photo_grid.pack(fill="x", pady=5)
        for i in range(1, 11):
            row = (i - 1) // 5; col = (i - 1) % 5
            btn = ctk.CTkButton(photo_grid, text=f"Photo {i}", width=100, command=lambda v=i: self.upload_img(f"img_{v}"))
            btn.grid(row=row, column=col, padx=5, pady=5); self.photo_buttons[f"img_{i}"] = btn

        # Notes
        self.txt_seller_notes = ctk.CTkTextbox(self, height=120, border_width=1, border_color="#ccc", corner_radius=8)
        self.txt_seller_notes.pack(fill="x", padx=15, pady=5); self.txt_seller_notes.insert("0.0", "இந்த கார் பற்றி உங்கள் குறிப்புகளை இங்கே டைப் செய்யவும்...")

        # Action Buttons
        action_frame = ctk.CTkFrame(self, fg_color="transparent"); action_frame.pack(pady=30)
        self.btn_save = ctk.CTkButton(action_frame, text="💾 SAVE", command=self.save_data, fg_color="#28a745", width=150, height=40, font=("Arial", 14, "bold"))
        self.btn_save.pack(side="left", padx=15)
        ctk.CTkButton(action_frame, text="✏️ EDIT", command=self.edit_data, fg_color="#ffc107", text_color="black", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)
        ctk.CTkButton(action_frame, text="🗑️ DELETE", command=self.delete_data, fg_color="#dc3545", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)

        # Live Bidding Area
        self.bid_frame = ctk.CTkFrame(self, fg_color="#FDF2E9", border_width=1, border_color="#E67E22", corner_radius=8)
        self.bid_frame.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(self.bid_frame, text="⚖️ Live Bidding & Status Controls", font=("Arial", 14, "bold"), text_color="#E67E22").pack(pady=5)
        
        self.btn_container = ctk.CTkFrame(self.bid_frame, fg_color="transparent"); self.btn_container.pack()
        ctk.CTkButton(self.btn_container, text="🚀 Start Live Bidding", fg_color="#E67E22", width=300, height=40, font=("Arial", 14, "bold"), command=self.start_live_bidding).pack(side="left", padx=15)
        ctk.CTkButton(self.btn_container, text="🔒 Mark as SOLD OUT", fg_color="#C0392B", width=300, height=40, font=("Arial", 14, "bold"), command=self.mark_sold_out).pack(side="left", padx=15)

        self.lbl_status_display = ctk.CTkLabel(self.bid_frame, text="", font=("Arial", 32, "bold"), text_color="#C0392B")
        self.lbl_status_display.pack_forget()

    # --- UI HELPERS ---
    def make_entry(self, frame, label, r, c):
        ctk.CTkLabel(frame, text=label, font=("Arial", 12, "bold")).grid(row=r, column=c, sticky="w", padx=10, pady=5)
        
        # ---> AUTO-CAPS MAGIC <---
        var = ctk.StringVar()
        var.trace_add("write", lambda *args: var.set(var.get().upper()) if var.get() != var.get().upper() else None)
        
        ent = ctk.CTkEntry(frame, width=180, font=("Arial", 14, "bold"), textvariable=var)
        ent.grid(row=r, column=c+1, pady=5, sticky="w")
        return ent

    def make_combo(self, frame, label, vals, r, c):
        ctk.CTkLabel(frame, text=label, font=("Arial", 12, "bold")).grid(row=r, column=c, sticky="w", padx=10, pady=5)
        cb = ctk.CTkComboBox(frame, values=vals, width=180, font=("Arial", 14, "bold")); cb.grid(row=r, column=c+1, pady=5, sticky="w"); return cb

    # --- WhatsApp Auto-Fill Logic ---
    def auto_fill_whatsapp(self, event=None):
        val = self.ent_phone.get()
        self.ent_whatsapp.delete(0, 'end')
        self.ent_whatsapp.insert(0, val)

    def auto_calc_insurance(self, event=None):
        try:
            price = float(self.ent_sell.get() or 0); ins_amt = price * 0.031 
            self.ent_insurance.delete(0, 'end'); self.ent_insurance.insert(0, f"{ins_amt:.2f}")
        except: pass

    def auto_calc_roadtax(self, selected_cc=None):
        if not selected_cc: selected_cc = self.ent_cc.get()
        cc_map = {"1.0": 20, "1.2": 55, "1.3": 70, "1.5": 90, "1.6": 90, "1.8": 280, "2.0": 380, "2.4": 750, "2.5": 880, "3.0": 2120}
        tax = cc_map.get(selected_cc, 90)
        self.ent_road_tax.delete(0, 'end'); self.ent_road_tax.insert(0, str(tax))

    def generate_token(self):
        new_token = "TK-" + str(random.randint(10000, 99999))
        self.ent_token.configure(state="normal"); self.ent_token.delete(0, 'end'); self.ent_token.insert(0, new_token); self.ent_token.configure(state="readonly")

    def upload_img(self, view):
        path = filedialog.askopenfilename()
        if path: self.img_paths[view] = path; self.photo_buttons[view].configure(fg_color="#28a745", text="✅ SELECTED")

    def populate_brands(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("SELECT brand_name FROM car_brands ORDER BY brand_name ASC")
            brands = [row[0] for row in cursor.fetchall()]; conn.close(); brands.append("OTHER")
            self.cb_brand.configure(values=brands); self.cb_brand.set("SELECT BRAND")
        except: pass

    def on_brand_change(self, selected):
        if selected == "OTHER": self.ent_new_brand.grid(row=0, column=1, sticky="e"); self.ent_new_model.grid(row=0, column=3, sticky="e")
        else:
            self.ent_new_brand.grid_forget(); self.ent_new_model.grid_forget()
            try:
                conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
                cursor.execute('''SELECT model_name FROM car_models JOIN car_brands ON car_brands.id = car_models.brand_id WHERE brand_name = ?''', (selected,))
                models = [row[0] for row in cursor.fetchall()]; models.append("OTHER"); self.cb_model.configure(values=models); self.cb_model.set("SELECT MODEL"); conn.close()
            except: pass

    def save_data(self):
        if not self.ent_token.get():
            messagebox.showwarning("Warning", "Please Generate a Token first!")
            return
            
        try:
            brand = self.ent_new_brand.get() if self.cb_brand.get() == "OTHER" else self.cb_brand.get()
            model = self.ent_new_model.get() if self.cb_model.get() == "OTHER" else self.cb_model.get()
            
            data_tuple = (
                self.cb_salutation.get(), self.ent_name.get(), self.ent_phone.get(), self.ent_whatsapp.get(), self.ent_email.get(), self.ent_token.get(), 
                brand, model, self.cb_gearbox.get(), self.ent_cc.get(), self.cb_color.get(), self.ent_location.get(), self.cb_mfg_year.get(), self.cb_reg_year.get(), 
                float(self.ent_sell.get() or 0), float(self.ent_take.get() or 0), float(self.ent_down_payment.get() or 0), float(self.ent_comm_percent.get() or 3.0), 
                self.chk_nego.get(), self.chk_hot_deal.get(), float(self.ent_road_tax.get() or 0), float(self.ent_insurance.get() or 0), self.ent_mileage.get(), 
                self.img_paths['img_1'], self.img_paths['img_2'], self.img_paths['img_3'], self.img_paths['img_4'], self.img_paths['img_5'], 
                self.img_paths['img_6'], self.img_paths['img_7'], self.img_paths['img_8'], self.img_paths['img_9'], self.img_paths['img_10'], 
                self.ent_url.get(), 0.0, self.txt_seller_notes.get("1.0", "end-1c")
            )
            
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            if self.current_edit_id:
                cursor.execute('''UPDATE cars SET salutation=?, owner_name=?, phone=?, whatsapp=?, email=?, token=?, brand=?, model=?, gearbox=?, engine_cc=?, color=?, location=?, mfg_year=?, reg_year=?, selling_price=?, taking_price=?, down_payment=?, comm_percent=?, nego=?, hot_deal=?, road_tax=?, insurance=?, mileage=?, img_1=?, img_2=?, img_3=?, img_4=?, img_5=?, img_6=?, img_7=?, img_8=?, img_9=?, img_10=?, spare_url=?, loan_amount=?, seller_notes=? WHERE id=?''', (*data_tuple, self.current_edit_id))
            else:
                cursor.execute('''INSERT INTO cars (salutation, owner_name, phone, whatsapp, email, token, brand, model, gearbox, engine_cc, color, location, mfg_year, reg_year, selling_price, taking_price, down_payment, comm_percent, nego, hot_deal, road_tax, insurance, mileage, img_1, img_2, img_3, img_4, img_5, img_6, img_7, img_8, img_9, img_10, spare_url, loan_amount, seller_notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data_tuple)
                
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Car Data Saved Successfully!")
            self.reset_form()
        except Exception as e: 
            messagebox.showerror("DB Error", str(e))

    def reset_form(self):
        self.current_edit_id = None; self.btn_save.configure(text="💾 SAVE", fg_color="#28a745")
        self.txt_seller_notes.delete("1.0", "end")
        for i in range(1, 11): self.photo_buttons[f"img_{i}"].configure(fg_color="#3a7ebf", text=f"PHOTO {i}")
        self.lbl_status_display.pack_forget()
        self.btn_container.pack(pady=10)

    def load_row_into_ui(self, row):
        def set_val(ent, val): ent.delete(0, 'end'); ent.insert(0, str(val) if val else "")
        self.cb_salutation.set(row['salutation']); set_val(self.ent_name, row['owner_name']); set_val(self.ent_phone, row['phone'])
        set_val(self.ent_whatsapp, row['whatsapp'])
        self.ent_token.configure(state="normal"); set_val(self.ent_token, row['token']); self.ent_token.configure(state="readonly")
        self.cb_brand.set(row['brand']); self.cb_model.set(row['model']); set_val(self.ent_sell, row['selling_price'])
        
        if row.get('nego'): self.chk_nego.select()
        else: self.chk_nego.deselect()
            
        if row.get('hot_deal'): self.chk_hot_deal.select()
        else: self.chk_hot_deal.deselect()

        for i in range(1, 11): 
            k = f"img_{i}"; self.img_paths[k] = row[k]
            if row[k]: self.photo_buttons[k].configure(fg_color="#28a745", text="✅ LOADED")
        
        self.btn_save.configure(text="💾 UPDATE", fg_color="#e67e22")

        if row.get('status') == 'sold':
            self.btn_container.pack_forget()
            self.lbl_status_display.configure(text="🚫 SOLD OUT")
            self.lbl_status_display.pack(pady=20)
        else:
            self.lbl_status_display.pack_forget()
            self.btn_container.pack(pady=10)

    def search_by_token(self):
        token = self.ent_search_token.get().strip()
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); conn.row_factory = sqlite3.Row; cursor = conn.cursor()
            cursor.execute("SELECT * FROM cars WHERE token=?", (token,)); row = cursor.fetchone(); conn.close()
            if row: self.current_edit_id = row['id']; self.load_row_into_ui(row); messagebox.showinfo("Loaded", "Car Data Loaded!")
            else: messagebox.showerror("Not Found", "Token Not Found in DB!")
        except Exception as e: messagebox.showerror("Error", str(e))

    def edit_data(self):
        edit_win = ctk.CTkToplevel(self); edit_win.title("Edit Mode"); edit_win.geometry("400x300"); edit_win.attributes("-topmost", True)
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); conn.row_factory = sqlite3.Row; cursor = conn.cursor()
            cursor.execute("SELECT id, brand, model FROM cars ORDER BY id DESC")
            cars = cursor.fetchall(); conn.close()
            cb = ctk.CTkComboBox(edit_win, values=[f"ID: {c['id']} - {c['brand']} {c['model']}" for c in cars], width=300); cb.pack(pady=20)
            def load_sel():
                cid = cb.get().split(" ")[1]
                conn = sqlite3.connect('all_in_one_cars.db'); conn.row_factory = sqlite3.Row; cursor = conn.cursor()
                cursor.execute("SELECT * FROM cars WHERE id=?", (cid,)); r = cursor.fetchone(); conn.close()
                if r: 
                    self.current_edit_id = r['id']
                    self.load_row_into_ui(r)
                    edit_win.destroy()
            ctk.CTkButton(edit_win, text="LOAD DATA", command=load_sel).pack()
        except Exception as e: messagebox.showerror("Error", str(e))

    def delete_data(self):
        if not self.current_edit_id: return messagebox.showwarning("Warning", "Load a record first!")
        if messagebox.askyesno("Delete", "Are you sure you want to delete this Car?"):
            try:
                conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
                cursor.execute("DELETE FROM cars WHERE id=?", (self.current_edit_id,))
                conn.commit(); conn.close()
                messagebox.showinfo("Deleted", "Record deleted successfully!")
                self.reset_form()
            except Exception as e: messagebox.showerror("Error", str(e))

    def start_live_bidding(self):
        if not self.current_edit_id: return messagebox.showwarning("Warning", "Load a Token first!")
        conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
        cursor.execute("UPDATE cars SET is_bidding=1, status='active' WHERE id=?", (self.current_edit_id,))
        conn.commit(); conn.close()
        messagebox.showinfo("Live", "🔥 LIVE Bidding Started!")

    def mark_sold_out(self):
        if not self.current_edit_id: 
            messagebox.showwarning("Warning", "⚠️ முதலில் Token மூலம் தேடி Load செய்யவும்!")
            return
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("UPDATE cars SET status='sold', is_bidding=0 WHERE id=?", (self.current_edit_id,))
            conn.commit(); conn.close()

            self.btn_container.pack_forget()
            self.lbl_status_display.configure(text="🚫 SOLD OUT")
            self.lbl_status_display.pack(pady=20)
            messagebox.showinfo("Success", "✅ Marked as SOLD OUT.")
        except Exception as e:
            messagebox.showerror("Error", str(e))