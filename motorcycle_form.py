import flet as ft
import sqlite3
import os
import shutil
import random
from datetime import datetime
import tkinter as tk
from tkinter import filedialog
import threading
import time
from fpdf import FPDF 

class MotorcycleForm(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        self.bgcolor = "white"
        self.padding = 40
        
        self.brand_yellow = "#FFCC00"
        self.brand_blue = "#002D62"
        self.gold_line = "#D4AF37"
        
        self.img_paths = {f"img_{i}": "" for i in range(1, 11)}
        self.photo_btns = {}
        self.current_edit_id = None
        self.tc_accepted = False
        
        self.init_db()
        self.create_ui()

    def did_mount(self):
        if not self.tc_accepted:
            def show():
                time.sleep(0.5)
                self.update()
            threading.Thread(target=show).start()

    def init_db(self):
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
                "status TEXT DEFAULT 'active'", "is_bidding INTEGER DEFAULT 0",
                "bike_condition TEXT DEFAULT 'SECOND HAND'", "email TEXT",
                "post_date TEXT", "terms_accepted INTEGER DEFAULT 0", "terms_date TEXT"
            ]
            
            for col in new_columns:
                try: cursor.execute(f"ALTER TABLE motorcycles ADD COLUMN {col}")
                except sqlite3.OperationalError: pass 
            
            conn.commit()
            conn.close()
        except Exception as e:
            print("DB Init Error:", e)

    def force_upper(self, e):
        if e.control.value:
            e.control.value = str(e.control.value).upper()
            e.control.update()

    def create_card(self, icon_text, title_text, content_controls):
        header = ft.Container(
            content=ft.Row([
                ft.Text(icon_text, size=18),
                ft.Text(title_text.upper(), size=15, weight=ft.FontWeight.BOLD, color=self.brand_blue)
            ]),
            bgcolor=self.brand_yellow,
            padding=ft.padding.symmetric(vertical=10, horizontal=20),
            border_radius=ft.border_radius.only(top_left=8, top_right=8)
        )
        body = ft.Container(
            content=ft.Column(content_controls, spacing=15),
            bgcolor="white",
            padding=25,
            border=ft.border.only(left=ft.BorderSide(1, "#CCCCCC"), right=ft.BorderSide(1, "#CCCCCC"), bottom=ft.BorderSide(1, "#CCCCCC")),
            border_radius=ft.border_radius.only(bottom_left=8, bottom_right=8)
        )
        return ft.Container(content=ft.Column([header, body], spacing=0), margin=ft.margin.only(bottom=20))

    def create_form_row(self, label_text, control_widget, align_top=False):
        return ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(label_text, size=13, weight=ft.FontWeight.BOLD, color="#333333"),
                    width=230, padding=ft.padding.only(top=10) if align_top else 0 
                ),
                control_widget
            ],
            vertical_alignment=ft.CrossAxisAlignment.START if align_top else ft.CrossAxisAlignment.CENTER,
            spacing=10
        )

    def create_ui(self):
        box_width = 500 
        box_style = {
            "width": box_width, "height": 40, "content_padding": 10, "text_size": 13,
            "border_color": "#CCCCCC", "cursor_color": "black", "color": "black", 
            "text_style": ft.TextStyle(weight="bold"), 
            "on_change": self.force_upper
        }

        # ==========================================
        # HEADER SECTION (Zig-Zag Theme)
        # ==========================================
        logo_section = ft.Column([
            ft.Row([
                ft.Container(content=ft.Text("ZIG", size=28, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.only(left=10, right=10, top=2, bottom=2)),
                ft.Container(content=ft.Text("ZAG", size=28, weight="bold", color="white"), bgcolor=self.brand_blue, padding=ft.padding.only(left=10, right=10, top=2, bottom=2))
            ], spacing=0, alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=5),
            ft.Text("Sell Your Motorcycle – Zig-Zag Auto Market", size=22, weight="bold", color=self.brand_blue, text_align=ft.TextAlign.CENTER),
            ft.Text("List your bike easily and reach verified buyers and more.", size=14, color=self.gold_line, italic=True, text_align=ft.TextAlign.CENTER),
            ft.Container(height=20)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)

        # ==========================================
        # T&C IN-PAGE CARD
        # ==========================================
        terms_text = """Terms and Conditions for Motorcycle Listing on ZIG-ZAG\n
1. Ownership & Legality: You confirm that you are the legal owner of the vehicle or an authorized agent. The bike must not be involved in any illegal activities.
2. Accuracy: Details regarding Mileage, CC, and Condition must be 100% true.
3. Pricing: The selling price must be clear. Any hidden fees must be stated in the description.
4. Liability: Zig-Zag acts as a platform. We are not responsible for transactions between you and the buyer.
5. Road Tax/Insurance: Status must be accurately declared.

By clicking 'I Agree', you accept these terms and your consent will be recorded."""

        self.tc_container = ft.Container(
            content=ft.Column([
                ft.Text("⚖️ Legal Terms & Conditions", size=20, weight="bold", color=self.brand_blue),
                ft.Divider(color=self.brand_yellow),
                ft.Text(terms_text, size=13, color="black"),
                ft.Container(height=15),
                ft.Row([
                    ft.ElevatedButton("Reject", bgcolor="#dc3545", color="white", on_click=self.reject_terms),
                    ft.ElevatedButton("I Agree", bgcolor=self.brand_blue, color=self.brand_yellow, on_click=self.accept_terms)
                ], alignment=ft.MainAxisAlignment.CENTER)
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor="white", padding=30, border_radius=10, border=ft.border.all(2, self.brand_yellow),
            width=600, shadow=ft.BoxShadow(blur_radius=15, color="#CCCCCC"),
            visible=not self.tc_accepted 
        )

        # ==========================================
        # FORM CARDS 
        # ==========================================
        self.ent_search_token = ft.TextField(hint_text="Search Token...", width=250, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        btn_search = ft.ElevatedButton("🔍 Search & Load", height=40, bgcolor=self.brand_blue, color=self.brand_yellow, on_click=self.search_by_token)
        self.ent_token = ft.TextField(value=f"MT-{random.randint(10000, 99999)}", read_only=True, width=120, height=40, content_padding=10, text_size=13, text_align=ft.TextAlign.CENTER, bgcolor="#FFF3CD", border_color=self.brand_yellow, color="black", text_style=ft.TextStyle(weight="bold"))
        btn_refresh = ft.ElevatedButton("⚙️ Generate Token", bgcolor="black", color="white", height=40, on_click=self.generate_token)
        admin_bar = ft.Row([self.ent_search_token, btn_search, ft.Container(expand=True), self.ent_token, btn_refresh], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        card1 = self.create_card("🔍", "Quick Find & Token Generation", [admin_bar])

        self.cb_salutation = ft.Dropdown(options=[ft.dropdown.Option("MR."), ft.dropdown.Option("MISS."), ft.dropdown.Option("MRS."), ft.dropdown.Option("DR.")], width=100, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), value="MR.")
        self.ent_name = ft.TextField(width=390, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        owner_row = ft.Row([self.cb_salutation, self.ent_name], spacing=10)
        
        self.ent_phone = ft.TextField(value="+601", **box_style)
        self.ent_phone.on_blur = self.auto_fill_whatsapp
        self.ent_whatsapp = ft.TextField(width=box_width, value="+601", height=40, content_padding=10, text_size=13, border_color="#4CAF50", bgcolor="#E8F5E9", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        self.ent_email = ft.TextField(**box_style)
        
        card2 = self.create_card("👤", "Owner Details", [
            self.create_form_row("Owner Name", owner_row),
            self.create_form_row("Contact Number", self.ent_phone),
            self.create_form_row("WhatsApp Number", self.ent_whatsapp),
            self.create_form_row("Email Address", self.ent_email),
        ])

        self.ent_make = ft.TextField(**box_style)
        self.ent_model = ft.TextField(**box_style)
        self.ent_power = ft.TextField(**box_style)
        self.ent_torque = ft.TextField(**box_style)
        
        self.ent_cc = ft.TextField(**box_style)
        self.ent_cc.on_blur = self.auto_calc_roadtax
        
        self.cb_color = ft.Dropdown(options=[ft.dropdown.Option(x) for x in ["BLACK", "RED", "BLUE", "WHITE", "SILVER", "OTHER"]], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        self.cb_gearbox = ft.Dropdown(options=[ft.dropdown.Option(x) for x in ["4-SPEED", "5-SPEED", "6-SPEED", "AUTO", "CVT"]], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        
        self.ent_mileage = ft.TextField(**box_style)
        self.cb_condition = ft.Dropdown(options=[ft.dropdown.Option(x) for x in ["SECOND HAND", "NEW", "RECON"]], value="SECOND HAND", width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))

        card3 = self.create_card("🏍️", "Motorcycle Specs", [
            self.create_form_row("Make (Brand)", self.ent_make),
            self.create_form_row("Model", self.ent_model),
            self.create_form_row("Power (hp)", self.ent_power),
            self.create_form_row("Torque (Nm)", self.ent_torque),
            self.create_form_row("Engine CC", self.ent_cc),
            self.create_form_row("Color", self.cb_color),
            self.create_form_row("Gearbox", self.cb_gearbox),
            self.create_form_row("Mileage (km)", self.ent_mileage),
            self.create_form_row("Condition", self.cb_condition),
        ])

        self.ent_sell = ft.TextField(**box_style)
        self.ent_sell.on_blur = self.auto_calc_insurance
        self.ent_take = ft.TextField(**box_style)
        self.ent_road_tax = ft.TextField(**box_style)
        self.ent_insurance = ft.TextField(**box_style)
        
        self.chk_nego = ft.Checkbox(label="Negotiable", value=True, label_style=ft.TextStyle(color="black", weight="bold"))
        self.chk_hot_deal = ft.Checkbox(label="🔥 Hot Deal", label_style=ft.TextStyle(color="#CC0000", weight="bold"))
        chk_row = ft.Row([self.chk_nego, self.chk_hot_deal], spacing=20)

        card4 = self.create_card("💰", "Pricing & Finance", [
            self.create_form_row("Selling Price (RM)", self.ent_sell),
            self.create_form_row("Taking Price (RM)", self.ent_take),
            self.create_form_row("Road Tax (RM)", self.ent_road_tax),
            self.create_form_row("Insurance (RM)", self.ent_insurance),
            self.create_form_row("Special Options", chk_row),
        ])

        photo_row = ft.Row(wrap=True, spacing=25, alignment=ft.MainAxisAlignment.START)
        slots = [("img_1", "Front View"), ("img_2", "Back View"), ("img_3", "Right Side"), ("img_4", "Left Side"), ("img_5", "Meter"), ("img_6", "Engine")]
        
        for key, label in slots:
            btn = ft.Container(
                content=ft.Column([
                    ft.Text("📸", size=24, color="black"),
                    ft.Text(label, size=10, color="#666666", weight="bold", text_align=ft.TextAlign.CENTER)
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                width=110, height=110, bgcolor="#F5F7F8", border_radius=8,
                alignment=ft.Alignment(0, 0), border=ft.border.all(1, "#CCCCCC")
            )
            self.photo_btns[key] = btn
            btn_upload = ft.ElevatedButton("Upload", bgcolor="white", color=self.brand_blue, height=30, width=110, style=ft.ButtonStyle(side=ft.BorderSide(1, self.brand_yellow), padding=0), on_click=self.get_upload_handler(key))
            photo_block = ft.Column([btn, btn_upload], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5)
            photo_row.controls.append(photo_block)
            
        card5 = self.create_card("📸", "Motorcycle Photos", [
            ft.Text("Upload specific views of the bike to build customer trust. (Max 6 Photos)", color="#666666", size=12, italic=True),
            photo_row
        ])

        self.txt_seller_notes = ft.TextField(
            value="", width=box_width, height=120, content_padding=10, text_size=13, 
            border=ft.InputBorder.NONE, cursor_color="black", color="black", 
            text_style=ft.TextStyle(weight="bold"), multiline=True, on_change=self.force_upper
        )
        card6 = self.create_card("📝", "Seller Notes", [
            self.create_form_row("Description", self.txt_seller_notes, align_top=True)
        ])

        btn_style = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=4), side=ft.BorderSide(2, self.brand_yellow))
        self.btn_save = ft.ElevatedButton("Post Item on Zig-Zag", bgcolor=self.brand_blue, color=self.brand_yellow, width=220, height=45, style=btn_style, on_click=self.save_data)
        btn_edit = ft.ElevatedButton("✏️ Edit", bgcolor="#ffc107", color="black", height=45, on_click=self.edit_data)
        btn_delete = ft.ElevatedButton("🗑️ Delete", bgcolor="#dc3545", color="white", height=45, on_click=self.delete_data)
        
        self.btn_pdf = ft.ElevatedButton("📄 Print as PDF", bgcolor="#E74C3C", color="white", height=45, on_click=self.print_pdf_action)

        btn_live = ft.ElevatedButton("🔨 Start Live Bidding", bgcolor=self.brand_blue, color=self.brand_yellow, height=45, style=btn_style, on_click=self.start_live_bidding)
        btn_sold = ft.ElevatedButton("✅ Mark Sold", bgcolor="#27ae60", color="white", height=45, style=btn_style, on_click=self.mark_sold_out)
        self.lbl_status_display = ft.Text("", size=32, weight=ft.FontWeight.BOLD, color="#C0392B", visible=False)

        card7 = self.create_card("⚙️", "Action Controls & Bidding", [
            ft.Row([self.btn_save, btn_edit, btn_delete, self.btn_pdf], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([btn_live, btn_sold], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([self.lbl_status_display], alignment=ft.MainAxisAlignment.CENTER)
        ])

        self.form_body = ft.Container(
            width=800, 
            content=ft.Column([
                logo_section,
                card1, card2, card3, card4, card5, card6, card7
            ], horizontal_alignment=ft.CrossAxisAlignment.START),
            visible=self.tc_accepted 
        )

        self.content = ft.Column([
            ft.Row([self.tc_container], alignment=ft.MainAxisAlignment.CENTER), 
            ft.Row([self.form_body], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=150) 
        ], scroll=ft.ScrollMode.AUTO)

    def auto_load_token(self, token_number):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.ent_search_token.value = token_number
        self.search_by_token(None) 
        self.update()

    def print_pdf_action(self, e):
        if not self.current_edit_id:
            self.show_message("⚠️ Please load a Motorcycle record first to print!", "red")
            return

        def clean_str(val):
            return str(val).encode('latin-1', 'replace').decode('latin-1') if val else "N/A"

        token = clean_str(self.ent_token.value)
        salut = clean_str(self.cb_salutation.value)
        name = clean_str(self.ent_name.value)
        phone = clean_str(self.ent_phone.value)
        whatsapp = clean_str(self.ent_whatsapp.value)
        email = clean_str(self.ent_email.value)

        make = clean_str(self.ent_make.value)
        model = clean_str(self.ent_model.value)
        power = clean_str(self.ent_power.value)
        torque = clean_str(self.ent_torque.value)
        cc = clean_str(self.ent_cc.value)
        color = clean_str(self.cb_color.value)
        gearbox = clean_str(self.cb_gearbox.value)
        mileage = clean_str(self.ent_mileage.value)
        condition = clean_str(self.cb_condition.value)

        sell_price = clean_str(self.ent_sell.value)
        take_price = clean_str(self.ent_take.value)
        road_tax = clean_str(self.ent_road_tax.value)
        ins = clean_str(self.ent_insurance.value)

        nego = "YES" if self.chk_nego.value else "NO"
        hot = "YES" if self.chk_hot_deal.value else "NO"
        
        notes = clean_str(self.txt_seller_notes.value)
        if notes.strip() == "N/A" or not notes.strip():
            notes = "No additional seller notes provided."

        # --- PERFECT LOCAL CLOSE LOGIC ---
        def close_this(e=None):
            dlg.open = False
            self.page.update()

        def generate_real_pdf(e):
            try:
                pdf = FPDF()
                pdf.add_page()
                pdf.set_auto_page_break(auto=True, margin=15)

                pdf.set_fill_color(0, 45, 98) 
                pdf.rect(10, 10, 190, 15, 'F') 
                
                pdf.set_y(12) 
                pdf.set_x(15) 

                pdf.set_font("Arial", 'B', 20)
                pdf.set_fill_color(255, 204, 0) 
                pdf.set_text_color(0, 0, 0) 
                pdf.cell(18, 11, txt="ZIG", border=0, ln=0, align='C', fill=True)
                
                pdf.set_fill_color(0, 45, 98) 
                pdf.set_text_color(255, 255, 255) 
                pdf.cell(18, 11, txt="ZAG", border=0, ln=0, align='C', fill=True)
                
                pdf.cell(5, 11, txt="", border=0, ln=0)

                pdf.set_font("Arial", 'B', 14)
                pdf.set_text_color(255, 255, 255) 
                pdf.cell(120, 11, txt="OFFICIAL MOTORCYCLE INSPECTION & LISTING REPORT", border=0, ln=1, align='L') 
                
                pdf.ln(8)
                
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(190, 10, txt=f"DOCUMENT TOKEN: {token}", ln=True, align='R')
                pdf.ln(2)

                def add_section_header(title):
                    pdf.set_fill_color(255, 204, 0) 
                    pdf.set_text_color(0, 45, 98) 
                    pdf.set_font("Arial", 'B', 12)
                    pdf.cell(190, 8, txt=f"  {title}", ln=True, fill=True)
                    pdf.ln(2)

                def add_row(k1, v1, k2="", v2=""):
                    pdf.set_font("Arial", 'B', 10)
                    pdf.set_text_color(50, 50, 50)
                    w1 = pdf.get_string_width(k1) + 3
                    pdf.cell(w1, 7, txt=k1, border=0)
                    
                    pdf.set_font("Arial", '', 10)
                    pdf.set_text_color(0, 0, 0)
                    pdf.cell(90 - w1, 7, txt=v1, border=0) 
                    
                    if k2:
                        pdf.set_font("Arial", 'B', 10)
                        pdf.set_text_color(50, 50, 50)
                        w2 = pdf.get_string_width(k2) + 3
                        pdf.cell(w2, 7, txt=k2, border=0)
                        
                        pdf.set_font("Arial", '', 10)
                        pdf.set_text_color(0, 0, 0)
                        pdf.cell(90 - w2, 7, txt=v2, border=0)
                    pdf.ln(7)

                add_section_header("1. OWNER DETAILS")
                add_row("Name:", f"{salut} {name}", "Email:", email)
                add_row("Phone:", phone, "WhatsApp:", whatsapp)
                pdf.ln(5)

                add_section_header("2. MOTORCYCLE SPECIFICATIONS")
                add_row("Make & Model:", f"{make} {model}", "Condition:", condition)
                add_row("Gearbox & CC:", f"{gearbox} ({cc} CC)", "Color:", color)
                add_row("Power / Torque:", f"{power} hp / {torque} Nm", "Mileage:", f"{mileage} km")
                pdf.ln(5)

                add_section_header("3. PRICING & FINANCE")
                add_row("Selling Price:", f"RM {sell_price}", "Taking Price:", f"RM {take_price}")
                add_row("Road Tax:", f"RM {road_tax}", "Insurance:", f"RM {ins}")
                add_row("Negotiable:", nego, "Hot Deal:", hot)
                pdf.ln(5)

                add_section_header("4. SELLER NOTES")
                pdf.set_font("Arial", '', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(190, 6, txt=notes)
                pdf.ln(8)

                valid_images = [path for path in list(self.img_paths.values())[:6] if path and os.path.exists(path)]
                if valid_images:
                    add_section_header("5. MOTORCYCLE PHOTOS")
                    pdf.ln(2)
                    x_start = 12
                    y_start = pdf.get_y()
                    
                    col_width = 46 
                    row_height = 36 
                    
                    for idx, img in enumerate(valid_images):
                        if pdf.get_y() + row_height > 270: 
                            pdf.add_page()
                            y_start = pdf.get_y() + 10
                        
                        col = idx % 4 
                        x = x_start + (col * col_width)
                        try:
                            pdf.image(img, x=x, y=y_start, w=42, h=31) 
                        except Exception as img_err:
                            pass 
                        
                        if col == 3 or idx == len(valid_images) - 1:
                            y_start += row_height
                            pdf.set_y(y_start)
                
                pdf.ln(15)
                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(95, 10, txt="_______________________", ln=0, align='C')
                pdf.cell(95, 10, txt="_______________________", ln=1, align='C')
                pdf.set_font("Arial", '', 9)
                pdf.cell(95, 5, txt="Seller Signature", ln=0, align='C')
                pdf.cell(95, 5, txt="Authorized by Zig-Zag Admin", ln=1, align='C')

                filename = f"{token}_Motorcycle_Report.pdf"
                pdf.output(filename)

                if os.name == 'nt': 
                    os.startfile(filename)
                else: 
                    import subprocess
                    subprocess.call(['open', filename])

                self.show_message(f"✅ Full Format PDF Generated: {filename}")
                close_this()

            except Exception as ex:
                self.show_message(f"PDF Error: {str(ex)}", "red")
                close_this()

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Container(content=ft.Text("ZIG", size=20, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.symmetric(horizontal=6, vertical=2)),
                ft.Container(content=ft.Text("ZAG", size=20, weight="bold", color="white"), bgcolor=self.brand_blue, padding=ft.padding.symmetric(horizontal=6, vertical=2)),
                # ---> FIXED: White Font for Dialog Title <---
                ft.Text(" OFFICIAL REPORT", color="white", weight="bold", size=18)
            ]),
            content=ft.Container(
                width=500, height=280, padding=20,
                bgcolor="#FAFAFA", border=ft.border.all(1, "#E0E0E0"), border_radius=8,
                content=ft.Column([
                    ft.Text(f"DOCUMENT ID: {token}", size=18, weight="bold", color="black"),
                    ft.Text(f"CATEGORY: MOTORCYCLE", size=14, color="grey"),
                    ft.Divider(),
                    ft.Text(f"VEHICLE: {make} {model}", size=16, weight="bold", color=self.brand_blue),
                    ft.Text(f"SELLER NAME: {name}", size=14, weight="bold", color="#333333"),
                    ft.Text(f"PRICE: RM {sell_price}", size=16, weight="bold", color="red"),
                    ft.Container(expand=True),
                    ft.Text("📄 PDF Document ready for printing. All details are loaded.", color="green", italic=True)
                ])
            ),
            actions=[
                ft.ElevatedButton("🖨️ CONFIRM PRINT / EXPORT", bgcolor=self.brand_blue, color="white", on_click=generate_real_pdf),
                ft.TextButton("Close", on_click=close_this)
            ]
        )
        self.page.overlay.append(dlg)
        dlg.open = True
        self.page.update()

    def accept_terms(self, e):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.update() 
        self.show_message("✅ Terms Accepted. You can now post your motorcycle.", "green")

    def reject_terms(self, e):
        self.show_message("⚠️ You must accept the Terms to list a motorcycle.", "red")

    def show_message(self, msg, color="green"):
        try:
            snack = ft.SnackBar(ft.Text(msg), bgcolor=color)
            self.page.overlay.append(snack)
            snack.open = True
            self.page.update()
        except: pass 

    def get_upload_handler(self, key):
        def handler(e):
            root = tk.Tk()
            root.withdraw()
            root.wm_attributes('-topmost', 1) 
            file_path = filedialog.askopenfilename(title="Select a Photo", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
            root.destroy() 
            if file_path:
                self.img_paths[key] = file_path
                self.photo_btns[key].content = ft.Image(src=file_path, width=110, height=110, fit="cover", border_radius=8)
                self.update()
        return handler

    def auto_fill_whatsapp(self, e):
        self.force_upper(e) 
        self.ent_whatsapp.value = self.ent_phone.value
        self.ent_whatsapp.update()

    def auto_calc_insurance(self, e):
        self.force_upper(e) 
        try:
            price = float(self.ent_sell.value or 0)
            ins_amt = price * 0.031 
            self.ent_insurance.value = f"{ins_amt:.2f}"
            self.ent_insurance.update() 
        except: pass

    def auto_calc_roadtax(self, e):
        self.force_upper(e)
        try:
            cc = int(self.ent_cc.value or 0)
            tax = 2 if cc <= 150 else 30 if cc <= 200 else 50 if cc <= 250 else 180 if cc <= 500 else 250
            self.ent_road_tax.value = str(tax)
            self.ent_road_tax.update() 
        except: pass

    def generate_token(self, e=None):
        self.ent_token.read_only = False
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute("SELECT token FROM motorcycles WHERE token LIKE 'MT-%'")
            tokens = cursor.fetchall()
            conn.close()
            max_num = 0
            for t in tokens:
                try:
                    num = int(t[0].split('-')[1])
                    if num > max_num: max_num = num
                except: pass
            next_num = max_num + 1
            new_token = f"MT-{str(next_num).zfill(6)}" 
            self.ent_token.value = new_token
        except Exception as ex:
            print("Token Gen Error:", ex)
            self.ent_token.value = f"MT-000001"
            
        self.ent_token.read_only = True
        self.ent_token.update()

    def reset_form(self):
        self.current_edit_id = None
        self.btn_save.text = "Post Item on Zig-Zag"
        
        self.ent_search_token.value = ""
        self.ent_name.value = ""
        self.ent_phone.value = "+601"
        self.ent_whatsapp.value = "+601"
        self.ent_email.value = ""
        self.ent_make.value = ""
        self.ent_model.value = "" 
        self.ent_power.value = ""
        self.ent_torque.value = ""
        self.ent_cc.value = ""
        self.ent_mileage.value = ""
        self.ent_sell.value = ""
        self.ent_take.value = ""
        self.ent_road_tax.value = ""
        self.ent_insurance.value = ""
        self.txt_seller_notes.value = ""
        
        self.chk_nego.value = True
        self.chk_hot_deal.value = False
        
        self.cb_salutation.value = "MR."
        self.cb_color.value = None
        self.cb_gearbox.value = None
        self.cb_condition.value = "SECOND HAND"
        
        self.ent_token.read_only = False
        self.ent_token.value = ""
        self.ent_token.read_only = True
        
        for i in range(1, 11): self.img_paths[f"img_{i}"] = ""
        slots = [("img_1", "Front View"), ("img_2", "Back View"), ("img_3", "Right Side"), ("img_4", "Left Side"), ("img_5", "Meter"), ("img_6", "Engine")]
        for key, label in slots:
            self.photo_btns[key].content = ft.Column([
                ft.Text("📸", size=24, color="black"),
                ft.Text(label, size=10, color="#666666", weight="bold", text_align=ft.TextAlign.CENTER)
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            
        self.lbl_status_display.visible = False
        self.update()

    def save_data(self, e):
        if not self.ent_token.value:
            self.show_message("Please Generate a Token first!", "red")
            return
            
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            terms_val = 1 if self.tc_accepted else 0
            
            data_tuple = (
                self.cb_salutation.value, str(self.ent_name.value).upper(), self.ent_phone.value, self.ent_whatsapp.value, self.ent_email.value, self.ent_token.value, 
                str(self.ent_make.value).upper(), str(self.ent_model.value).upper(), self.ent_power.value, self.ent_torque.value, 
                self.ent_cc.value, self.cb_color.value, self.cb_gearbox.value, self.ent_mileage.value, self.cb_condition.value,
                float(self.ent_sell.value or 0), float(self.ent_take.value or 0), float(self.ent_road_tax.value or 0), float(self.ent_insurance.value or 0),
                1 if self.chk_nego.value else 0, 1 if self.chk_hot_deal.value else 0, 'active', 0,
                self.img_paths['img_1'], self.img_paths['img_2'], self.img_paths['img_3'], self.img_paths['img_4'], self.img_paths['img_5'], 
                self.img_paths['img_6'], self.img_paths['img_7'], self.img_paths['img_8'], self.img_paths['img_9'], self.img_paths['img_10'], 
                self.txt_seller_notes.value, current_time, terms_val, current_time
            )
            
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            if self.current_edit_id:
                cursor.execute('''UPDATE motorcycles SET salutation=?, owner_name=?, phone=?, whatsapp=?, email=?, token=?, make=?, model=?, power=?, torque=?, engine_cc=?, color=?, gearbox=?, mileage=?, bike_condition=?, selling_price=?, taking_price=?, road_tax=?, insurance=?, nego=?, hot_deal=?, status=?, is_bidding=?, img_1=?, img_2=?, img_3=?, img_4=?, img_5=?, img_6=?, img_7=?, img_8=?, img_9=?, img_10=?, seller_notes=?, post_date=?, terms_accepted=?, terms_date=? WHERE id=?''', (*data_tuple, self.current_edit_id))
            else:
                cursor.execute('''INSERT INTO motorcycles (salutation, owner_name, phone, whatsapp, email, token, make, model, power, torque, engine_cc, color, gearbox, mileage, bike_condition, selling_price, taking_price, road_tax, insurance, nego, hot_deal, status, is_bidding, img_1, img_2, img_3, img_4, img_5, img_6, img_7, img_8, img_9, img_10, seller_notes, post_date, terms_accepted, terms_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data_tuple)
                
            conn.commit()
            conn.close()
            self.show_message("✅ Motorcycle Data Saved Successfully!")
            self.reset_form()
        except Exception as ex: 
            self.show_message(f"DB Error: {str(ex)}", "red")

    def load_row_into_ui(self, row):
        def get_text(key): return str(row[key]) if row.get(key) else ""
        def get_drop(key): return str(row.get(key)) if row.get(key) else None
        
        self.cb_salutation.value = get_drop('salutation')
        self.ent_name.value = get_text('owner_name')
        self.ent_phone.value = get_text('phone')
        self.ent_whatsapp.value = get_text('whatsapp')
        self.ent_email.value = get_text('email')
        self.ent_token.read_only = False
        self.ent_token.value = get_text('token')
        self.ent_token.read_only = True
        
        self.ent_make.value = get_text('make')
        self.ent_model.value = get_text('model')
        self.ent_power.value = get_text('power')
        self.ent_torque.value = get_text('torque')
        self.ent_cc.value = get_text('engine_cc')
        self.cb_color.value = get_drop('color')
        self.cb_gearbox.value = get_drop('gearbox')
        self.ent_mileage.value = get_text('mileage')
        self.cb_condition.value = get_drop('bike_condition')
        
        self.ent_sell.value = get_text('selling_price')
        self.ent_take.value = get_text('taking_price')
        self.ent_road_tax.value = get_text('road_tax')
        self.ent_insurance.value = get_text('insurance')
        self.txt_seller_notes.value = get_text('seller_notes')
        
        self.chk_nego.value = bool(row.get('nego'))
        self.chk_hot_deal.value = bool(row.get('hot_deal'))

        slots_map = {1: "Front View", 2: "Back View", 3: "Right Side", 4: "Left Side", 5: "Meter", 6: "Engine"}
        for i in range(1, 7): 
            k = f"img_{i}"
            self.img_paths[k] = row.get(k, "")
            if row.get(k) and os.path.exists(row[k]): 
                self.photo_btns[k].content = ft.Image(src=row[k], width=110, height=110, fit="cover", border_radius=8)
            else: 
                self.photo_btns[k].content = ft.Column([
                    ft.Text("📸", size=24, color="black"),
                    ft.Text(slots_map[i], size=10, color="#666666", weight="bold", text_align=ft.TextAlign.CENTER)
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
                
        for i in range(7, 11): self.img_paths[f"img_{i}"] = row.get(f"img_{i}", "")
        
        self.btn_save.text = "💾 Update Listing"
        if row.get('status') == 'sold':
            self.lbl_status_display.value = "🚫 SOLD OUT"
            self.lbl_status_display.visible = True
        else:
            self.lbl_status_display.visible = False
            
        self.update()

    def search_by_token(self, e):
        token = self.ent_search_token.value.strip()
        if not token:
            self.show_message("Please enter Token to search!", "red")
            return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM motorcycles WHERE token=?", (token,))
            row = cursor.fetchone()
            conn.close()
            if row: 
                row_dict = dict(row) 
                self.current_edit_id = row_dict['id']
                self.load_row_into_ui(row_dict)
                self.show_message("Motorcycle Data Loaded!")
            else: 
                self.show_message("Token Not Found in DB!", "red")
        except Exception as ex: 
            self.show_message(str(ex), "red")

    def edit_data(self, e):
        # --- PERFECT LOCAL CLOSE LOGIC ---
        def close_this(e=None):
            dialog.open = False
            self.page.update()

        def load_sel(e):
            if not cb_bikes.value: return
            cid = cb_bikes.value 
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM motorcycles WHERE id=?", (cid,))
            r = cursor.fetchone()
            conn.close()
            if r: 
                r_dict = dict(r) 
                self.current_edit_id = r_dict['id']
                self.load_row_into_ui(r_dict)
                self.show_message(f"ID: {r_dict['id']} Loaded Successfully!")
            close_this()

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, make, model FROM motorcycles ORDER BY id DESC")
            bikes = cursor.fetchall()
            conn.close()
            if len(bikes) == 0:
                self.show_message("No motorcycles available to edit!", "red")
                return
            opts = []
            for b in bikes:
                mk = b['make'] or "Unknown"
                mo = b['model'] or "Unknown"
                opts.append(ft.dropdown.Option(key=str(b['id']), text=f"ID: {b['id']} - {mk} {mo}"))

            cb_bikes = ft.Dropdown(options=opts, width=300, label="Select Motorcycle", color="black")
            dialog = ft.AlertDialog(
                title=ft.Text("Select Motorcycle to Edit", color=self.brand_blue, weight="bold"),
                content=cb_bikes,
                actions=[
                    ft.ElevatedButton("LOAD DATA", bgcolor=self.brand_blue, color=self.brand_yellow, on_click=load_sel),
                    ft.TextButton("Cancel", on_click=close_this)
                ]
            )
            self.page.overlay.append(dialog)
            dialog.open = True
            self.page.update()
        except Exception as ex: 
            self.show_message(f"Edit Error: {str(ex)}", "red")

    def delete_data(self, e):
        if not self.current_edit_id: 
            self.show_message("Load a record first!", "red")
            return
            
        # --- PERFECT LOCAL CLOSE LOGIC ---
        def close_this(e=None):
            dialog.open = False
            self.page.update()

        def confirm_delete(e):
            try:
                conn = sqlite3.connect('all_in_one_cars.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM motorcycles WHERE id=?", (self.current_edit_id,))
                conn.commit()
                conn.close()
                self.show_message("Record deleted successfully!")
                self.reset_form()
            except Exception as ex: 
                self.show_message(str(ex), "red")
            close_this()

        dialog = ft.AlertDialog(
            title=ft.Text("Delete Motorcycle", color="red", weight="bold"),
            content=ft.Text("Are you sure you want to delete this Motorcycle?", color="black"),
            actions=[
                ft.TextButton("Yes", on_click=confirm_delete, style=ft.ButtonStyle(color="red")), 
                ft.TextButton("No", on_click=close_this)
            ]
        )
        self.page.overlay.append(dialog)
        dialog.open = True
        self.page.update()

    def start_live_bidding(self, e):
        if not self.current_edit_id: 
            self.show_message("Load a Token first!", "red")
            return
        conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
        cursor.execute("UPDATE motorcycles SET is_bidding=1, status='active' WHERE id=?", (self.current_edit_id,))
        conn.commit(); conn.close()
        self.show_message("🔥 LIVE Bidding Started!")

    def mark_sold_out(self, e):
        if not self.current_edit_id: 
            self.show_message("⚠️ Token moolam thedi Load seyyavum!", "red")
            return
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("UPDATE motorcycles SET status='sold', is_bidding=0 WHERE id=?", (self.current_edit_id,))
            conn.commit(); conn.close()
            self.lbl_status_display.value = "🚫 SOLD OUT"
            self.lbl_status_display.visible = True
            self.update()
            self.show_message("✅ Marked as SOLD OUT.")
        except Exception as ex:
            self.show_message(str(ex), "red")