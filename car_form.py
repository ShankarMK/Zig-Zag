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

class CarForm(ft.Container):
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
        self.populate_brands()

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
            new_columns = [
                "nego INTEGER", "hot_deal INTEGER", "status TEXT DEFAULT 'active'", 
                "is_bidding INTEGER DEFAULT 0", "spare_url TEXT", "loan_amount REAL",
                "post_date TEXT", "terms_accepted INTEGER DEFAULT 0", "terms_date TEXT"
            ]
            for col in new_columns:
                try: cursor.execute(f"ALTER TABLE cars ADD COLUMN {col}")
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
        box_width = 490 
        box_style = {
            "height": 40, "content_padding": 10, "text_size": 13,
            "border_color": "#CCCCCC", "cursor_color": "black", "color": "black", 
            "text_style": ft.TextStyle(weight="bold"), 
            "on_change": self.force_upper
        }

        logo_section = ft.Column([
            ft.Row([
                ft.Container(content=ft.Text("ZIG", size=28, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.only(left=10, right=10, top=2, bottom=2)),
                ft.Container(content=ft.Text("ZAG", size=28, weight="bold", color="white"), bgcolor=self.brand_blue, padding=ft.padding.only(left=10, right=10, top=2, bottom=2))
            ], spacing=0, alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=5),
            ft.Text("Sell Your Car – Zig-Zag Auto Market", size=22, weight="bold", color=self.brand_blue, text_align=ft.TextAlign.CENTER),
            ft.Text("List your car easily and reach verified buyers and more.", size=14, color=self.gold_line, italic=True, text_align=ft.TextAlign.CENTER),
            ft.Container(height=20)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)

        terms_text = """Terms and Conditions for Car Listing on ZIG-ZAG\n
1. Ownership & Legality: You confirm that you are the legal owner of the vehicle or an authorized agent. The car must not be involved in any illegal activities or have pending police cases.
2. Accuracy: Details regarding Year, Mileage, CC, and Condition must be 100% true.
3. Pricing: The selling price must be clear. Any hidden fees must be stated in the description.
4. Liability: Zig-Zag acts as a platform. We are not responsible for transactions or negotiations between you and the buyer.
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

        self.ent_search_token = ft.TextField(hint_text="Search Token/Brand...", width=250, **box_style)
        btn_search = ft.ElevatedButton("🔍 Search & Load", height=40, bgcolor=self.brand_blue, color=self.brand_yellow, on_click=self.search_by_token)
        self.ent_token = ft.TextField(value=f"TK-{random.randint(10000, 99999)}", read_only=True, width=120, height=40, content_padding=10, text_size=13, text_align=ft.TextAlign.CENTER, bgcolor="#FFF3CD", border_color=self.brand_yellow, color="black", text_style=ft.TextStyle(weight="bold"))
        btn_refresh = ft.ElevatedButton("⚙️ Generate Token", bgcolor="black", color="white", height=40, on_click=self.generate_token)
        admin_bar = ft.Row([self.ent_search_token, btn_search, ft.Container(expand=True), self.ent_token, btn_refresh], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        card1 = self.create_card("🔍", "Quick Find & Token Generation", [admin_bar])

        self.cb_salutation = ft.Dropdown(options=[ft.dropdown.Option("MR."), ft.dropdown.Option("MISS."), ft.dropdown.Option("MRS."), ft.dropdown.Option("DR.")], width=100, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), value="MR.")
        self.ent_name = ft.TextField(width=380, **box_style)
        owner_row = ft.Row([self.cb_salutation, self.ent_name], spacing=10)
        
        self.ent_phone = ft.TextField(width=box_width, value="+601", **box_style)
        self.ent_phone.on_blur = self.auto_fill_whatsapp
        self.ent_whatsapp = ft.TextField(width=box_width, value="+601", height=40, content_padding=10, text_size=13, border_color="#4CAF50", bgcolor="#E8F5E9", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        self.ent_email = ft.TextField(width=box_width, **box_style)
        
        card2 = self.create_card("👤", "Owner Details", [
            self.create_form_row("Owner Name", owner_row),
            self.create_form_row("Contact Number", self.ent_phone),
            self.create_form_row("WhatsApp Number", self.ent_whatsapp),
            self.create_form_row("Email Address", self.ent_email),
        ])

        self.cb_brand = ft.Dropdown(width=235, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        self.cb_brand.on_change = self.on_brand_change
        self.ent_new_brand = ft.TextField(hint_text="New Brand", width=150, visible=False, **box_style)
        self.ent_model = ft.TextField(hint_text="e.g. Civic 1.8", width=245, **box_style)
        brand_model_row = ft.Row([self.cb_brand, self.ent_new_brand, self.ent_model], spacing=10)

        years_list = [str(y) for y in range(2026, 1989, -1)]
        self.cb_mfg_year = ft.Dropdown(width=150, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in years_list])
        self.cb_reg_year = ft.Dropdown(width=150, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in years_list])
        year_row = ft.Row([self.cb_mfg_year, self.cb_reg_year], spacing=10)

        self.cb_gearbox = ft.Dropdown(width=150, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in ["MANUAL", "CVT", "ATF", "IMT", "DCT/DSG"]])
        self.ent_cc = ft.Dropdown(width=150, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in ["1.0", "1.2", "1.3", "1.5", "1.6", "1.8", "2.0", "2.4", "2.5", "3.0"]])
        self.ent_cc.on_change = self.auto_calc_roadtax
        gear_cc_row = ft.Row([self.cb_gearbox, self.ent_cc], spacing=10)

        self.cb_color = ft.Dropdown(width=235, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in ["WHITE", "BLACK", "SILVER", "RED", "BLUE", "OTHER"]])
        self.ent_mileage = ft.TextField(hint_text="Mileage (km)", width=245, **box_style)
        color_mileage_row = ft.Row([self.cb_color, self.ent_mileage], spacing=10)

        locations = ["PENANG", "KUALA LUMPUR", "SELANGOR", "JOHOR", "KEDAH", "PERAK", "MELAKA", "NEGERI SEMBILAN", "PAHANG", "KELANTAN", "TERENGGANU", "PERLIS", "SABAH", "SARAWAK", "PUTRAJAYA", "LABUAN", "OTHER"]
        self.ent_location = ft.Dropdown(width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), options=[ft.dropdown.Option(x) for x in locations])

        card3 = self.create_card("🚗", "Car Specifications", [
            self.create_form_row("Brand & Model", brand_model_row),
            self.create_form_row("Mfg & Reg Year", year_row),
            self.create_form_row("Gearbox & Engine CC", gear_cc_row),
            self.create_form_row("Color & Mileage", color_mileage_row),
            self.create_form_row("Location", self.ent_location)
        ])

        self.ent_sell = ft.TextField(width=180, hint_text="e.g. 55000", **box_style)
        self.ent_sell.on_blur = self.auto_calc_insurance
        self.chk_nego = ft.Checkbox(label="Negotiable", value=True, label_style=ft.TextStyle(color="black", weight="bold"))
        self.chk_hot_deal = ft.Checkbox(label="🔥 Hot Deal", label_style=ft.TextStyle(color="#CC0000", weight="bold"))
        price_row = ft.Row([self.ent_sell, self.chk_nego, self.chk_hot_deal], spacing=15)

        self.ent_take = ft.TextField(width=150, hint_text="Taking Price", **box_style)
        self.ent_down_payment = ft.TextField(width=150, hint_text="Down Payment", **box_style)
        self.ent_comm_percent = ft.TextField(value="3.0", width=170, hint_text="Commission %", **box_style)
        dealer_row = ft.Row([self.ent_take, self.ent_down_payment, self.ent_comm_percent], spacing=10)

        self.ent_road_tax = ft.TextField(width=235, hint_text="Road Tax (RM)", **box_style)
        self.ent_insurance = ft.TextField(width=245, hint_text="Insurance (RM)", **box_style)
        tax_ins_row = ft.Row([self.ent_road_tax, self.ent_insurance], spacing=10)

        card4 = self.create_card("💰", "Pricing & Finance", [
            self.create_form_row("Selling Price (RM)", price_row),
            self.create_form_row("Dealer Specs", dealer_row),
            self.create_form_row("Road Tax & Insurance", tax_ins_row)
        ])

        photo_row = ft.Row(wrap=True, spacing=15, alignment=ft.MainAxisAlignment.START)
        slots = [("img_1", "Front View"), ("img_2", "Back View"), ("img_3", "Right Side View"), ("img_4", "Left Side View"), ("img_5", "Interior"), ("img_6", "Engine")]
        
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
            
        card5 = self.create_card("📸", "Vehicle Photos", [
            ft.Text("Upload specific views of the car to build customer trust. (Max 6 Photos)", color="#666666", size=12, italic=True),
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
            self.show_message("⚠️ Please load a Car record first to print!", "red")
            return

        def clean_str(val):
            return str(val).encode('latin-1', 'replace').decode('latin-1') if val else "N/A"

        token = clean_str(self.ent_token.value)
        salut = clean_str(self.cb_salutation.value)
        name = clean_str(self.ent_name.value)
        phone = clean_str(self.ent_phone.value)
        whatsapp = clean_str(self.ent_whatsapp.value)
        email = clean_str(self.ent_email.value)

        brand = self.cb_brand.value or "N/A"
        if brand == "OTHER": brand = self.ent_new_brand.value or "N/A"
        brand = clean_str(brand)
        model = clean_str(self.ent_model.value)
        
        mfg_year = clean_str(self.cb_mfg_year.value)
        reg_year = clean_str(self.cb_reg_year.value)
        gearbox = clean_str(self.cb_gearbox.value)
        cc = clean_str(self.ent_cc.value)
        color = clean_str(self.cb_color.value)
        mileage = clean_str(self.ent_mileage.value)
        location = clean_str(self.ent_location.value)

        sell_price = clean_str(self.ent_sell.value)
        take_price = clean_str(self.ent_take.value)
        dp = clean_str(self.ent_down_payment.value)
        comm = clean_str(self.ent_comm_percent.value)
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
                pdf.cell(120, 11, txt="OFFICIAL VEHICLE INSPECTION & LISTING REPORT", border=0, ln=1, align='L') 
                
                pdf.ln(8)

                pdf.set_font("Arial", 'B', 12)
                pdf.set_text_color(0, 0, 0)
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

                add_section_header("2. CAR SPECIFICATIONS")
                add_row("Brand & Model:", f"{brand} {model}", "Location:", location)
                add_row("Mfg / Reg Year:", f"{mfg_year} / {reg_year}", "Color:", color)
                add_row("Gearbox & CC:", f"{gearbox} ({cc} CC)", "Mileage:", f"{mileage} km")
                pdf.ln(5)

                add_section_header("3. PRICING & FINANCE")
                add_row("Selling Price:", f"RM {sell_price}", "Taking Price:", f"RM {take_price}")
                add_row("Down Payment:", f"RM {dp}", "Commission:", f"{comm} %")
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
                    add_section_header("5. VEHICLE PHOTOS")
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

                filename = f"{token}_Report.pdf"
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
                ft.Text(" OFFICIAL REPORT", color="white", weight="bold", size=18)
            ]),
            content=ft.Container(
                width=500, height=280, padding=20,
                bgcolor="#FAFAFA", border=ft.border.all(1, "#E0E0E0"), border_radius=8,
                content=ft.Column([
                    ft.Text(f"DOCUMENT ID: {token}", size=18, weight="bold", color="black"),
                    ft.Text(f"CATEGORY: CAR", size=14, color="grey"),
                    ft.Divider(),
                    ft.Text(f"VEHICLE: {brand} {model}", size=16, weight="bold", color=self.brand_blue),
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
        self.show_message("✅ Terms Accepted. You can now post your car.", "green")

    def reject_terms(self, e):
        self.show_message("⚠️ You must accept the Terms to list a car.", "red")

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
        selected_cc = self.ent_cc.value
        cc_map = {"1.0": 20, "1.2": 55, "1.3": 70, "1.5": 90, "1.6": 90, "1.8": 280, "2.0": 380, "2.4": 750, "2.5": 880, "3.0": 2120}
        tax = cc_map.get(selected_cc, 90)
        self.ent_road_tax.value = str(tax)
        self.ent_road_tax.update() 

    def generate_token(self, e=None):
        self.ent_token.read_only = False
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute("SELECT token FROM cars WHERE token LIKE 'TK-%'")
            tokens = cursor.fetchall()
            conn.close()
            max_num = 0
            for t in tokens:
                try:
                    num = int(t[0].split('-')[1])
                    if num > max_num: max_num = num
                except: pass
            next_num = max_num + 1
            new_token = f"TK-{str(next_num).zfill(6)}" 
            self.ent_token.value = new_token
        except Exception as ex:
            print("Token Gen Error:", ex)
            self.ent_token.value = f"TK-000001"
            
        self.ent_token.read_only = True
        self.ent_token.update()

    def populate_brands(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("SELECT brand_name FROM car_brands ORDER BY brand_name ASC")
            brands = [row[0] for row in cursor.fetchall()]; conn.close(); brands.append("OTHER")
            self.cb_brand.options = [ft.dropdown.Option(b) for b in brands]
        except: pass

    def on_brand_change(self, e):
        selected = self.cb_brand.value
        if selected == "OTHER":
            self.ent_new_brand.visible = True
        else:
            self.ent_new_brand.visible = False
        self.update()

    def reset_form(self):
        self.current_edit_id = None
        self.btn_save.text = "Post Item on Zig-Zag"
        
        self.ent_search_token.value = ""
        self.ent_name.value = ""
        self.ent_phone.value = "+601"
        self.ent_whatsapp.value = "+601"
        self.ent_email.value = ""
        self.ent_new_brand.value = ""
        self.ent_model.value = "" 
        self.ent_mileage.value = ""
        self.ent_sell.value = ""
        self.ent_take.value = ""
        self.ent_down_payment.value = ""
        self.ent_comm_percent.value = "3.0"
        self.ent_road_tax.value = ""
        self.ent_insurance.value = ""
        self.txt_seller_notes.value = ""
        
        self.chk_nego.value = True
        self.chk_hot_deal.value = False
        
        self.cb_salutation.value = "MR."
        self.cb_brand.value = None
        self.cb_gearbox.value = None
        self.ent_cc.value = None
        self.cb_mfg_year.value = None
        self.cb_reg_year.value = None
        self.cb_color.value = None
        self.ent_location.value = None
        
        self.ent_new_brand.visible = False
        
        self.ent_token.read_only = False
        self.ent_token.value = ""
        self.ent_token.read_only = True
        
        for i in range(1, 11): self.img_paths[f"img_{i}"] = ""
        slots = [("img_1", "Front View"), ("img_2", "Back View"), ("img_3", "Right Side View"), ("img_4", "Left Side View"), ("img_5", "Interior"), ("img_6", "Engine")]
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
            brand = str(self.ent_new_brand.value).upper() if self.cb_brand.value == "OTHER" else str(self.cb_brand.value).upper()
            model = str(self.ent_model.value).upper() 
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            terms_val = 1 if self.tc_accepted else 0
            
            data_tuple = (
                self.cb_salutation.value, str(self.ent_name.value).upper(), self.ent_phone.value, self.ent_whatsapp.value, self.ent_email.value, self.ent_token.value, 
                brand, model, self.cb_gearbox.value, self.ent_cc.value, self.cb_color.value, self.ent_location.value, self.cb_mfg_year.value, self.cb_reg_year.value, 
                float(self.ent_sell.value or 0), float(self.ent_take.value or 0), float(self.ent_down_payment.value or 0), float(self.ent_comm_percent.value or 3.0), 
                1 if self.chk_nego.value else 0, 1 if self.chk_hot_deal.value else 0, float(self.ent_road_tax.value or 0), float(self.ent_insurance.value or 0), str(self.ent_mileage.value).upper(), 
                self.img_paths['img_1'], self.img_paths['img_2'], self.img_paths['img_3'], self.img_paths['img_4'], self.img_paths['img_5'], 
                self.img_paths['img_6'], self.img_paths['img_7'], self.img_paths['img_8'], self.img_paths['img_9'], self.img_paths['img_10'], 
                "", 0.0, self.txt_seller_notes.value, current_time, terms_val, current_time
            )
            
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            if self.current_edit_id:
                cursor.execute('''UPDATE cars SET salutation=?, owner_name=?, phone=?, whatsapp=?, email=?, token=?, brand=?, model=?, gearbox=?, engine_cc=?, color=?, location=?, mfg_year=?, reg_year=?, selling_price=?, taking_price=?, down_payment=?, comm_percent=?, nego=?, hot_deal=?, road_tax=?, insurance=?, mileage=?, img_1=?, img_2=?, img_3=?, img_4=?, img_5=?, img_6=?, img_7=?, img_8=?, img_9=?, img_10=?, spare_url=?, loan_amount=?, seller_notes=?, post_date=?, terms_accepted=?, terms_date=? WHERE id=?''', (*data_tuple, self.current_edit_id))
            else:
                cursor.execute('''INSERT INTO cars (salutation, owner_name, phone, whatsapp, email, token, brand, model, gearbox, engine_cc, color, location, mfg_year, reg_year, selling_price, taking_price, down_payment, comm_percent, nego, hot_deal, road_tax, insurance, mileage, img_1, img_2, img_3, img_4, img_5, img_6, img_7, img_8, img_9, img_10, spare_url, loan_amount, seller_notes, post_date, terms_accepted, terms_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data_tuple)
                
            conn.commit()
            conn.close()
            self.show_message("✅ Car Data Saved Successfully!")
            self.reset_form()
        except Exception as ex: 
            self.show_message(f"DB Error: {str(ex)}", "red")

    def load_row_into_ui(self, row):
        def get_text(key): 
            return str(row[key]) if row.get(key) else ""
        def get_drop(key): 
            val = row.get(key)
            return str(val) if val else None
        
        self.cb_salutation.value = get_drop('salutation')
        self.ent_name.value = get_text('owner_name')
        self.ent_phone.value = get_text('phone')
        self.ent_whatsapp.value = get_text('whatsapp')
        self.ent_email.value = get_text('email') 
        self.ent_token.read_only = False
        self.ent_token.value = get_text('token')
        self.ent_token.read_only = True
        self.ent_sell.value = get_text('selling_price')
        
        self.chk_nego.value = bool(row.get('nego'))
        self.chk_hot_deal.value = bool(row.get('hot_deal'))

        db_brand = get_drop('brand')
        if db_brand:
            db_brand_upper = db_brand.upper()
            matched = False
            for opt in self.cb_brand.options:
                if opt.key and opt.key.upper() == db_brand_upper:
                    self.cb_brand.value = opt.key
                    matched = True
                    break
            if not matched:
                self.cb_brand.value = "OTHER"
                self.ent_new_brand.value = db_brand
                self.ent_new_brand.visible = True
        else:
            self.cb_brand.value = None
            
        self.on_brand_change(None) 
        self.ent_model.value = get_text('model')
        self.cb_gearbox.value = get_drop('gearbox')
        self.ent_cc.value = get_drop('engine_cc')
        self.cb_mfg_year.value = get_drop('mfg_year')
        self.cb_reg_year.value = get_drop('reg_year')
        self.cb_color.value = get_drop('color')
        self.ent_location.value = get_drop('location')
        self.ent_mileage.value = get_text('mileage')
        self.ent_take.value = get_text('taking_price')
        self.ent_down_payment.value = get_text('down_payment')
        self.ent_comm_percent.value = get_text('comm_percent')
        self.ent_road_tax.value = get_text('road_tax')
        self.ent_insurance.value = get_text('insurance')
        self.txt_seller_notes.value = get_text('seller_notes')

        slots_map = {1: "Front View", 2: "Back View", 3: "Right Side View", 4: "Left Side View", 5: "Interior", 6: "Engine"}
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
            cursor.execute("SELECT * FROM cars WHERE token=?", (token,))
            row = cursor.fetchone()
            conn.close()
            if row: 
                row_dict = dict(row) 
                self.current_edit_id = row_dict['id']
                self.load_row_into_ui(row_dict)
                self.show_message("Car Data Loaded!")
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
            if not cb_cars.value: return
            cid = cb_cars.value 
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cars WHERE id=?", (cid,))
            r = cursor.fetchone()
            conn.close()
            if r: 
                r_dict = dict(r) 
                self.current_edit_id = r_dict['id']
                self.load_row_into_ui(r_dict)
                self.show_message(f"Car ID: {r_dict['id']} Loaded Successfully!")
            close_this()

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, brand, model FROM cars ORDER BY id DESC")
            cars = cursor.fetchall()
            conn.close()
            if len(cars) == 0:
                self.show_message("No cars available to edit!", "red")
                return
            opts = []
            for c in cars:
                br = c['brand'] or "Unknown"
                mo = c['model'] or "Unknown"
                opts.append(ft.dropdown.Option(key=str(c['id']), text=f"ID: {c['id']} - {br} {mo}"))

            cb_cars = ft.Dropdown(options=opts, width=300, label="Select Car", color="black")
            dialog = ft.AlertDialog(
                title=ft.Text("Select Car to Edit", color=self.brand_blue, weight="bold"),
                content=cb_cars,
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
                cursor.execute("DELETE FROM cars WHERE id=?", (self.current_edit_id,))
                conn.commit()
                conn.close()
                self.show_message("Record deleted successfully!")
                self.reset_form()
            except Exception as ex: 
                self.show_message(str(ex), "red")
            close_this()

        dialog = ft.AlertDialog(
            title=ft.Text("Delete Car", color="red", weight="bold"),
            content=ft.Text("Are you sure you want to delete this Car?", color="black"),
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
        cursor.execute("UPDATE cars SET is_bidding=1, status='active' WHERE id=?", (self.current_edit_id,))
        conn.commit(); conn.close()
        self.show_message("🔥 LIVE Bidding Started!")

    def mark_sold_out(self, e):
        if not self.current_edit_id: 
            self.show_message("⚠️ Token moolam thedi Load seyyavum!", "red")
            return
        try:
            conn = sqlite3.connect('all_in_one_cars.db'); cursor = conn.cursor()
            cursor.execute("UPDATE cars SET status='sold', is_bidding=0 WHERE id=?", (self.current_edit_id,))
            conn.commit(); conn.close()
            self.lbl_status_display.value = "🚫 SOLD OUT"
            self.lbl_status_display.visible = True
            self.update()
            self.show_message("✅ Marked as SOLD OUT.")
        except Exception as ex:
            self.show_message(str(ex), "red")