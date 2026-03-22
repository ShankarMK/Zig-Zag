import customtkinter as ctk
from tkinter import filedialog, messagebox
import random

class CommercialForm(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.setup_ui()

    def setup_ui(self):
        # 1. QUICK FIND (By Token)
        search_frame = ctk.CTkFrame(self, fg_color="#e9ecef", corner_radius=8)
        search_frame.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(search_frame, text="🔍 Find Commercial Token:", font=("Arial", 14, "bold"), text_color="#1768E0").pack(side="left", padx=15, pady=10)
        self.ent_search = ctk.CTkEntry(search_frame, placeholder_text="CM-12345", width=200)
        self.ent_search.pack(side="left", padx=10)
        ctk.CTkButton(search_frame, text="Search", fg_color="#1768E0").pack(side="left", padx=10)

        # 2. NEON STYLE TITLE
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", pady=(10, 20))
        ctk.CTkLabel(title_frame, text="🚛 Lorry & Bus Selling Form", font=("Arial", 28, "bold"), text_color="#1768E0").pack()

        # 3. VEHICLE TYPE SELECTOR
        type_frame = ctk.CTkFrame(self, fg_color="#F0F2F5", corner_radius=10)
        type_frame.pack(fill="x", pady=10, padx=15)
        ctk.CTkLabel(type_frame, text="Select Vehicle Category:", font=("Arial", 14, "bold")).pack(side="left", padx=20, pady=10)
        self.vehicle_type = ctk.StringVar(value="Lorry")
        ctk.CTkRadioButton(type_frame, text="Lorry", variable=self.vehicle_type, value="Lorry", command=self.update_specs).pack(side="left", padx=20)
        ctk.CTkRadioButton(type_frame, text="Bus", variable=self.vehicle_type, value="Bus", command=self.update_specs).pack(side="left", padx=20)

        # 4. COMMON DETAILS FRAME (Token Generator Added Here)
        common_frame = ctk.CTkFrame(self, fg_color="transparent")
        common_frame.pack(fill="x", pady=5)
        
        self.ent_name = self.make_entry(common_frame, "Owner Name:", 0, 0)
        self.ent_phone = self.make_entry(common_frame, "Phone Number:", 0, 2)
        self.ent_brand = self.make_entry(common_frame, "Make / Brand:", 1, 0)
        self.ent_model = self.make_entry(common_frame, "Model:", 1, 2)
        
        # --- NEW: TOKEN GENERATOR SECTION ---
        ctk.CTkLabel(common_frame, text="Token Number:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.ent_token = ctk.CTkEntry(common_frame, width=180, font=("Arial", 14, "bold"))
        self.ent_token.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        self.ent_token.configure(state="readonly")
        
        self.btn_gen_token = ctk.CTkButton(common_frame, text="🔄 Gen Token", width=120, fg_color="#8e44ad", font=("Arial", 12, "bold"), command=self.generate_token)
        self.btn_gen_token.grid(row=2, column=2, padx=10, pady=5, sticky="w")

        # 5. DYNAMIC SPECIFICATIONS (Based on your Images)
        self.spec_frame = ctk.CTkFrame(self, fg_color="#EBF5FB", corner_radius=15, border_width=2, border_color="#3498DB")
        self.spec_frame.pack(fill="x", pady=15, padx=15)
        self.update_specs()

        # Action Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=30)
        ctk.CTkButton(btn_frame, text="💾 SAVE", fg_color="#28a745", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)
        ctk.CTkButton(btn_frame, text="✏️ EDIT", fg_color="#ffc107", text_color="black", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)
        ctk.CTkButton(btn_frame, text="🗑️ DELETE", fg_color="#dc3545", width=150, height=40, font=("Arial", 14, "bold")).pack(side="left", padx=15)

    def update_specs(self):
        for widget in self.spec_frame.winfo_children(): widget.destroy()
        v_type = self.vehicle_type.get()
        
        if v_type == "Lorry":
            ctk.CTkLabel(self.spec_frame, text="🚛 Lorry Capacity Standards", font=("Arial", 16, "bold"), text_color="#2980B9").grid(row=0, column=0, columnspan=4, pady=10)
            self.make_combo(self.spec_frame, "Tonnage Type:", ["1-Tonne (Light)", "3-Tonne (Medium)", "5-10 Tonne (Heavy)"], 1, 0)
            self.make_entry(self.spec_frame, "Length (ft):", 1, 2)
        else:
            ctk.CTkLabel(self.spec_frame, text="🚌 Bus Capacity Standards", font=("Arial", 16, "bold"), text_color="#2980B9").grid(row=0, column=0, columnspan=4, pady=10)
            self.make_combo(self.spec_frame, "Capacity Class:", ["Micro (8-15)", "Mini (13-22)", "Midi (23-34)", "Standard (35-75)"], 1, 0)
            self.make_entry(self.spec_frame, "Total Seats:", 1, 2)

    def make_entry(self, frame, lbl, r, c):
        ctk.CTkLabel(frame, text=lbl, font=("Arial", 12, "bold")).grid(row=r, column=c, padx=10, pady=5, sticky="w")
        ent = ctk.CTkEntry(frame, width=180, font=("Arial", 14, "bold"))
        ent.grid(row=r, column=c+1, padx=10, pady=5); return ent

    def make_combo(self, frame, lbl, vals, r, c):
        ctk.CTkLabel(frame, text=lbl, font=("Arial", 12, "bold")).grid(row=r, column=c, padx=10, pady=5, sticky="w")
        cb = ctk.CTkComboBox(frame, values=vals, width=180, font=("Arial", 14, "bold"))
        cb.grid(row=r, column=c+1, padx=10, pady=5); return cb

    def generate_token(self):
        new_token = "CM-" + str(random.randint(10000, 99999))
        self.ent_token.configure(state="normal")
        self.ent_token.delete(0, 'end')
        self.ent_token.insert(0, new_token)
        self.ent_token.configure(state="readonly")