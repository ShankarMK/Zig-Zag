import flet as ft
import sqlite3
import os
import shutil
import random
import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import filedialog
from fpdf import FPDF 

class NameCardForm(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        self.bgcolor = "white" 
        self.padding = 40
        
        self.current_edit_id = None
        
        # 🌟 T&C Session Logic
        self.tc_accepted = False
        
        self.brand_yellow = "#FFCC00"
        self.brand_blue = "#002D62" 
        self.gold_line = "#D4AF37"
        
        self.card_path = ""
        self.logo_path = ""
        
        self.setup_db()
        self.create_ui()

    def did_mount(self):
        # Trigger UI update for T&C after mounting
        if not self.tc_accepted:
            def show():
                time.sleep(0.5)
                try: self.update()
                except: pass
            threading.Thread(target=show).start()

    def setup_db(self):
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS namecards (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        token TEXT, business_name TEXT, owner_name TEXT,
                        phone TEXT, email TEXT, category TEXT,
                        address TEXT, card_path TEXT, logo_path TEXT,
                        description TEXT, display_main INTEGER, display_category INTEGER,
                        duration TEXT, post_date TEXT, status TEXT DEFAULT 'active'
                    )''')
            # 🌟 FIXED: Add columns to sync with Admin Panel queries safely
            try: cursor.execute("ALTER TABLE namecards ADD COLUMN upload_date TEXT")
            except: pass
            try: cursor.execute("ALTER TABLE namecards ADD COLUMN name TEXT")
            except: pass
            try: cursor.execute("ALTER TABLE namecards ADD COLUMN profession TEXT")
            except: pass
            conn.commit()
            conn.close()
        except Exception as e:
            print("NameCard Database setup error:", e)

    def force_upper(self, e):
        if e.control.value:
            e.control.value = str(e.control.value).upper()
            e.control.update()

    def create_section_header(self, title_text):
        return ft.Container(
            content=ft.Text(title_text.upper(), size=16, weight=ft.FontWeight.BOLD, color=self.brand_blue),
            bgcolor=self.brand_yellow,
            width=800,
            padding=ft.padding.symmetric(vertical=8),
            alignment=ft.Alignment(0, 0),
            margin=ft.margin.only(top=20, bottom=15)
        )

    def create_form_row(self, label_text, control_widget):
        return ft.Row(
            controls=[
                ft.Container(
                    content=ft.Text(label_text, size=13, weight=ft.FontWeight.BOLD, color="#333333"),
                    width=250 
                ),
                control_widget
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )

    def create_ui(self):
        box_width = 540
        box_style = {
            "width": box_width, "height": 40, "content_padding": 10, "text_size": 13,
            "border_color": "#CCCCCC", "cursor_color": "black", "color": "black", 
            "text_style": ft.TextStyle(weight="bold"), "on_change": self.force_upper 
        }

        # 🌟 T&C UI Block
        terms_text = """Terms and Conditions for Business Card Upload on ZIG-ZAG\n
1. Accuracy: You confirm that all business details, phone numbers, and addresses provided are legitimate.
2. Authenticity: The uploaded business card and logo must belong to you or you must be an authorized representative.
3. Prohibited Content: Cards containing illegal services, explicit content, or misleading offers will be removed immediately.
4. Visibility: By uploading, you consent to displaying your card publicly on the chosen sections of the Zig-Zag app.
5. Right to Modification: Zig-Zag reserves the right to unlist any card reported as spam.

By clicking 'I Agree', your consent is recorded for the session."""

        self.tc_container = ft.Container(
            content=ft.Column([
                ft.Text("⚖️ Business Card Terms & Conditions", size=20, weight="bold", color=self.brand_blue),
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
        
        # Header section
        logo_section = ft.Column([
            ft.Row([
                ft.Container(content=ft.Text("ZIG", size=28, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.only(left=10, right=10, top=2, bottom=2)),
                ft.Container(content=ft.Text("ZAG", size=28, weight="bold", color="white"), bgcolor=self.brand_blue, padding=ft.padding.only(left=10, right=10, top=2, bottom=2))
            ], spacing=0, alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=5),
            ft.Text("Business Card Upload Form – Zig-Zag Online Second Hand Market", size=20, weight="bold", color=self.brand_blue, text_align=ft.TextAlign.CENTER),
            ft.Text("Show your business to thousands of Zig-Zag users.", size=14, color="#666666", italic=True, text_align=ft.TextAlign.CENTER)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)

        # Section 1: Business Details
        self.biz_name = ft.TextField(**box_style)
        self.owner_name = ft.TextField(**box_style)
        self.phone_num = ft.TextField(width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), value="+601", on_change=self.force_upper)
        self.email_address = ft.TextField(**box_style)
        
        categories = ["Retail", "Service", "Food & Beverage", "Workshop", "Real Estate", "Education", "Others"]
        self.biz_category = ft.Dropdown(
            options=[ft.dropdown.Option(c) for c in categories], 
            width=box_width, height=40, content_padding=10, text_size=13, 
            border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold")
        )
        self.address = ft.TextField(**box_style)

        sec1_controls = ft.Column([
            self.create_form_row("Business Name", self.biz_name),
            self.create_form_row("Owner / Contact Person Name", self.owner_name),
            self.create_form_row("Phone Number", self.phone_num),
            self.create_form_row("Email Address", self.email_address),
            self.create_form_row("Business Category", self.biz_category),
            self.create_form_row("Address (Optional)", self.address),
        ], spacing=15)

        # Section 2: Upload Section
        self.lbl_card_name = ft.Text("No file chosen", size=13, color="#666666", weight="bold")
        btn_upload_card = ft.ElevatedButton(
            "📁 Choose Business Card", bgcolor=self.brand_blue, color="white", 
            style=ft.ButtonStyle(side=ft.BorderSide(2, self.gold_line), shape=ft.RoundedRectangleBorder(radius=4)), 
            on_click=lambda e: self.upload_image(e, "card")
        )
        card_row = ft.Row([btn_upload_card, self.lbl_card_name], spacing=10)

        self.lbl_logo_name = ft.Text("No file chosen", size=13, color="#666666", weight="bold")
        btn_upload_logo = ft.ElevatedButton(
            "🏢 Choose Company Logo", bgcolor=self.brand_blue, color="white", 
            style=ft.ButtonStyle(side=ft.BorderSide(2, self.gold_line), shape=ft.RoundedRectangleBorder(radius=4)), 
            on_click=lambda e: self.upload_image(e, "logo")
        )
        logo_row = ft.Row([btn_upload_logo, self.lbl_logo_name], spacing=10)

        self.short_desc = ft.TextField(
            hint_text="Tell customers what you offer...", width=box_width, height=80, content_padding=10, text_size=13, 
            border_color="#CCCCCC", cursor_color="black", color="black", 
            text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper, multiline=True
        )

        sec2_controls = ft.Column([
            self.create_form_row("Upload Business Card (Image)", card_row),
            self.create_form_row("Upload Company Logo (Optional)", logo_row),
            self.create_form_row("Short Description", self.short_desc),
        ], spacing=15)

        # Section 3: Visibility Settings
        chk_style = ft.TextStyle(color="black", weight="bold")
        self.show_main = ft.Checkbox(label="Show on Zig-Zag Main Page", value=True, label_style=chk_style, active_color=self.brand_blue)
        self.show_category = ft.Checkbox(label="Show in Category Page only", value=True, label_style=chk_style, active_color=self.brand_blue)
        visibility_row = ft.Column([self.show_main, self.show_category], spacing=5)

        self.duration = ft.Dropdown(
            options=[ft.dropdown.Option("1 Month"), ft.dropdown.Option("3 Months"), ft.dropdown.Option("6 Months")], 
            width=box_width, height=40, content_padding=10, text_size=13, 
            border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), value="1 Month"
        )

        sec3_controls = ft.Column([
            self.create_form_row("Choose Display Type", visibility_row),
            self.create_form_row("Preferred Display Duration", self.duration),
        ], spacing=15)

        # Footer 🌟 Action Buttons & PDF (NOW WITH EDIT BUTTON!)
        self.btn_submit = ft.ElevatedButton("Upload Card to Zig-Zag", bgcolor=self.brand_blue, color="white", width=220, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=4), side=ft.BorderSide(2, self.brand_yellow)), on_click=self.save_card)
        btn_edit = ft.ElevatedButton("✏️ Edit", bgcolor="#ffc107", color="black", height=45, on_click=self.edit_data)
        btn_delete = ft.ElevatedButton("🗑️ Delete", bgcolor="#dc3545", color="white", height=45, on_click=self.delete_data)
        self.btn_pdf = ft.ElevatedButton("📄 Print as PDF", bgcolor="#E74C3C", color="white", height=45, on_click=self.print_pdf_action)

        footer_section = ft.Column([
            ft.Container(height=20),
            ft.Row([self.btn_submit, btn_edit, btn_delete, self.btn_pdf], alignment=ft.MainAxisAlignment.CENTER)
        ])

        # Admin Bar
        self.search_entry = ft.TextField(hint_text="Search Card Token...", width=200, height=35, content_padding=10, text_size=12, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        btn_search = ft.ElevatedButton("🔍 Search & Load", height=35, bgcolor=self.brand_blue, color="white", on_click=self.search_card)
        self.token_entry = ft.TextField(value=f"BC-{random.randint(10000, 99999)}", read_only=True, width=120, height=35, content_padding=10, text_size=12, text_align=ft.TextAlign.CENTER, bgcolor="#FFF3CD", border_color=self.brand_yellow, color="black", text_style=ft.TextStyle(weight="bold"))
        btn_generate = ft.ElevatedButton("⚙️ Generate Token", bgcolor="black", color="white", height=35, on_click=self.generate_new_token)
        
        admin_bar = ft.Row([self.search_entry, btn_search, ft.Container(expand=True), self.token_entry, btn_generate], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        # Layout Assembly
        self.form_body = ft.Container(
            width=800,
            content=ft.Column([
                logo_section,
                self.create_section_header("Business Details Section"), sec1_controls,
                self.create_section_header("Upload Section"), sec2_controls,
                self.create_section_header("Visibility Settings"), sec3_controls,
                footer_section
            ], horizontal_alignment=ft.CrossAxisAlignment.START),
            visible=self.tc_accepted
        )

        self.content = ft.Column([
            admin_bar,
            ft.Divider(height=20, color="transparent"),
            ft.Row([self.tc_container], alignment=ft.MainAxisAlignment.CENTER),
            ft.Row([self.form_body], alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=250) 
        ], scroll=ft.ScrollMode.AUTO)

    # 🌟 NEW: DASHBOARD AUTO LOAD LOGIC
    def auto_load_token(self, token_number):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.search_entry.value = token_number
        self.search_card(None) 
        self.update()

    # 🌟 NEW: T&C LOGIC
    def accept_terms(self, e):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.update() 
        self.show_message("✅ Terms Accepted. You can now upload cards.", "green", e.page)

    def reject_terms(self, e):
        self.show_message("⚠️ You must accept the Terms to upload a card.", "red", e.page)

    # 🌟 NEW: PDF EXPORT LOGIC
    def print_pdf_action(self, e):
        if not self.current_edit_id:
            self.show_message("⚠️ Please load a Name Card record first to print!", "red", e.page)
            return

        def clean_str(val):
            return str(val).encode('latin-1', 'replace').decode('latin-1') if val else "N/A"

        token = clean_str(self.token_entry.value)
        biz_name = clean_str(self.biz_name.value)
        owner_name = clean_str(self.owner_name.value)
        phone = clean_str(self.phone_num.value)
        email = clean_str(self.email_address.value)
        category = clean_str(self.biz_category.value)
        address = clean_str(self.address.value)
        
        show_main = "YES" if self.show_main.value else "NO"
        show_cat = "YES" if self.show_category.value else "NO"
        duration = clean_str(self.duration.value)

        notes = clean_str(self.short_desc.value)
        if notes.strip() == "N/A" or not notes.strip():
            notes = "No additional description provided."

        def close_this(ev=None):
            dlg.open = False
            self.page.update()

        def generate_real_pdf(ev):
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
                pdf.cell(120, 11, txt="OFFICIAL BUSINESS CARD REPORT", border=0, ln=1, align='L') 
                
                pdf.ln(8)

                pdf.set_font("Arial", 'B', 12)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(190, 10, txt=f"DOCUMENT TOKEN: {token}", ln=True, align='R')
                pdf.ln(2)

                def add_section_header(title_text):
                    pdf.set_fill_color(255, 204, 0) 
                    pdf.set_text_color(0, 45, 98) 
                    pdf.set_font("Arial", 'B', 12)
                    pdf.cell(190, 8, txt=f"  {title_text}", ln=True, fill=True)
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

                add_section_header("1. BUSINESS DETAILS")
                add_row("Business Name:", biz_name, "Category:", category)
                add_row("Owner Name:", owner_name, "Phone:", phone)
                add_row("Email:", email, "", "")
                add_row("Address:", address, "", "")
                pdf.ln(5)

                add_section_header("2. VISIBILITY SETTINGS")
                add_row("Show on Main Page:", show_main, "Duration:", duration)
                add_row("Show on Category:", show_cat, "", "")
                pdf.ln(5)

                add_section_header("3. SHORT DESCRIPTION")
                pdf.set_font("Arial", '', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(190, 6, txt=notes)
                pdf.ln(8)

                if (self.card_path and os.path.exists(self.card_path)) or (self.logo_path and os.path.exists(self.logo_path)):
                    add_section_header("4. UPLOADED ASSETS")
                    pdf.ln(2)
                    y_start = pdf.get_y()
                    if self.card_path and os.path.exists(self.card_path):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(90, 6, txt="Business Card:", ln=1)
                        try: pdf.image(self.card_path, x=15, y=pdf.get_y(), w=80)
                        except: pass
                    
                    if self.logo_path and os.path.exists(self.logo_path):
                        pdf.set_y(y_start)
                        pdf.set_x(110)
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(90, 6, txt="Company Logo:", ln=1)
                        try: pdf.image(self.logo_path, x=110, y=pdf.get_y(), w=40)
                        except: pass
                
                pdf.ln(60)
                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(95, 10, txt="_______________________", ln=0, align='C')
                pdf.cell(95, 10, txt="_______________________", ln=1, align='C')
                pdf.set_font("Arial", '', 9)
                pdf.cell(95, 5, txt="Business Owner Signature", ln=0, align='C')
                pdf.cell(95, 5, txt="Authorized by Zig-Zag Admin", ln=1, align='C')

                filename = f"{token}_NameCard_Report.pdf"
                pdf.output(filename)

                if os.name == 'nt': os.startfile(filename)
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
                ft.Text(" BUSINESS REPORT", color="white", weight="bold", size=18)
            ]),
            content=ft.Container(
                width=500, height=280, padding=20,
                bgcolor="#FAFAFA", border=ft.border.all(1, "#E0E0E0"), border_radius=8,
                content=ft.Column([
                    ft.Text(f"DOCUMENT ID: {token}", size=18, weight="bold", color="black"),
                    ft.Text(f"CATEGORY: {category}", size=14, color="grey"),
                    ft.Divider(),
                    ft.Text(f"BUSINESS: {biz_name}", size=16, weight="bold", color=self.brand_blue),
                    ft.Text(f"OWNER: {owner_name}", size=14, color="#333333"),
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

    # --- FUNCTIONALITY ---

    def upload_image(self, e, img_type):
        root = tk.Tk()
        root.withdraw()
        root.wm_attributes('-topmost', 1) 
        file_path = filedialog.askopenfilename(title=f"Select {img_type.title()}", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
        root.destroy() 
        if file_path:
            if img_type == "card":
                self.card_path = file_path
                self.lbl_card_name.value = os.path.basename(file_path)
            else:
                self.logo_path = file_path
                self.lbl_logo_name.value = os.path.basename(file_path)
            e.page.update()

    def generate_new_token(self, e=None):
        self.current_edit_id = None
        self.token_entry.read_only = False
        self.token_entry.value = f"BC-{random.randint(10000, 99999)}"
        self.token_entry.read_only = True
        self.btn_submit.text = "Upload Business Card to Zig-Zag"
        self.clear_fields()
        try: self.page.update()
        except: pass

    def clear_fields(self):
        self.biz_name.value = ""
        self.owner_name.value = ""
        self.phone_num.value = "+601"
        self.email_address.value = ""
        self.biz_category.value = None
        self.address.value = ""
        self.short_desc.value = ""
        self.show_main.value = True
        self.show_category.value = True
        self.duration.value = "1 Month"
        self.card_path = ""
        self.logo_path = ""
        self.lbl_card_name.value = "No file chosen"
        self.lbl_logo_name.value = "No file chosen"

    def show_message(self, msg, color="green", page=None):
        p = page if page else self.page
        try:
            snack = ft.SnackBar(ft.Text(msg), bgcolor=color)
            p.overlay.append(snack)
            snack.open = True
            p.update()
        except:
            pass

    def save_card(self, e):
        if not self.biz_name.value:
            self.show_message("⚠️ Please enter Business Name!", "red", e.page)
            return
        if not self.phone_num.value or self.phone_num.value == "+601":
            self.show_message("⚠️ Please enter a valid Phone Number!", "red", e.page)
            return
        if not self.card_path and not self.current_edit_id:
            self.show_message("⚠️ Please upload a Business Card Image!", "red", e.page)
            return

        upload_dir = "uploads/namecards"
        if not os.path.exists(upload_dir): os.makedirs(upload_dir)
        
        saved_card = ""
        if self.card_path and os.path.exists(self.card_path):
            ext = os.path.splitext(self.card_path)[1]
            dest = os.path.join(upload_dir, f"{self.token_entry.value}_card{ext}")
            try: shutil.copy(self.card_path, dest); saved_card = dest
            except shutil.SameFileError: saved_card = self.card_path

        saved_logo = ""
        if self.logo_path and os.path.exists(self.logo_path):
            ext = os.path.splitext(self.logo_path)[1]
            dest = os.path.join(upload_dir, f"{self.token_entry.value}_logo{ext}")
            try: shutil.copy(self.logo_path, dest); saved_logo = dest
            except shutil.SameFileError: saved_logo = self.logo_path

        data = (
            self.token_entry.value, self.biz_name.value, self.owner_name.value,
            self.phone_num.value, self.email_address.value, self.biz_category.value or "", 
            self.address.value, saved_card, saved_logo, self.short_desc.value, 
            int(self.show_main.value), int(self.show_category.value), self.duration.value,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 'active',
            self.biz_name.value, self.biz_category.value or "" # To sync with AdminPanel name & profession
        )

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            if self.current_edit_id:
                if not saved_card:
                    cursor.execute("SELECT card_path FROM namecards WHERE id=?", (self.current_edit_id,))
                    saved_card = cursor.fetchone()[0]
                if not saved_logo:
                    cursor.execute("SELECT logo_path FROM namecards WHERE id=?", (self.current_edit_id,))
                    saved_logo = cursor.fetchone()[0]
                    
                cursor.execute('''UPDATE namecards SET business_name=?, owner_name=?, phone=?, email=?, category=?, address=?, card_path=?, logo_path=?, description=?, display_main=?, display_category=?, duration=?, upload_date=?, name=?, profession=? WHERE id=?''', (data[1], data[2], data[3], data[4], data[5], data[6], saved_card, saved_logo, data[9], data[10], data[11], data[12], data[13], data[15], data[16], self.current_edit_id))
                self.show_message("✅ Business Card Updated Successfully!", "green", e.page)
            else:
                cursor.execute('''INSERT INTO namecards (token, business_name, owner_name, phone, email, category, address, card_path, logo_path, description, display_main, display_category, duration, upload_date, status, name, profession) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
                self.show_message("✅ Business Card Uploaded to Zig-Zag!", "green", e.page)
            conn.commit(); conn.close()
            self.generate_new_token()
        except Exception as ex:
            self.show_message(f"Save Error: {ex}", "red", e.page)

    # 🌟 REFACTORED TO SUPPORT EDIT DROPDOWN
    def load_row_into_ui(self, r, page=None):
        self.current_edit_id = r['id']
        self.token_entry.read_only = False
        self.token_entry.value = r.get("token", "")
        self.token_entry.read_only = True
        self.biz_name.value = r.get("business_name", "")
        self.owner_name.value = r.get("owner_name", "")
        self.phone_num.value = r.get("phone", "")
        self.email_address.value = r.get("email", "")
        self.biz_category.value = r.get("category", "")
        self.address.value = r.get("address", "")
        self.short_desc.value = r.get("description", "")
        self.show_main.value = bool(r.get("display_main", 1))
        self.show_category.value = bool(r.get("display_category", 1))
        self.duration.value = r.get("duration", "1 Month")
        
        self.card_path = r.get("card_path", "")
        self.lbl_card_name.value = os.path.basename(self.card_path) if self.card_path else "No file chosen"
        
        self.logo_path = r.get("logo_path", "")
        self.lbl_logo_name.value = os.path.basename(self.logo_path) if self.logo_path else "No file chosen"
        
        self.btn_submit.text = "Update Business Card"
        if page: page.update()

    def search_card(self, e):
        keyword = self.search_entry.value.strip()
        if not keyword: return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM namecards WHERE token=?", (keyword,))
            row = cursor.fetchone()
            conn.close()
            if row:
                self.load_row_into_ui(dict(row), e.page if e else None)
                if e: self.show_message("Card Data Loaded!", "green", e.page)
            else:
                if e: self.show_message("Token not found!", "red", e.page)
        except Exception as ex:
            if e: self.show_message(f"Search Error: {ex}", "red", e.page)

    # 🌟 NEW EDIT LOGIC
    def edit_data(self, e):
        def load_sel(ev):
            if not cb_items.value: return
            cid = cb_items.value 
            
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM namecards WHERE id=?", (cid,))
            r = cursor.fetchone()
            conn.close()
            
            if r: 
                self.load_row_into_ui(dict(r), ev.page)
                self.show_message(f"Card Loaded!", "green", ev.page)
            
            dlg.open = False
            ev.page.update()

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, business_name, category, token FROM namecards ORDER BY id DESC")
            items = cursor.fetchall()
            conn.close()

            if len(items) == 0:
                self.show_message("No cards available to edit!", "red", e.page)
                return

            opts = []
            for item in items:
                biz = item['business_name'] or "Unknown"
                cat = item['category'] or "Unknown"
                opts.append(ft.dropdown.Option(key=str(item['id']), text=f"{item['token']} - {biz} ({cat})"))

            cb_items = ft.Dropdown(options=opts, width=400, label="Select Card to Edit", color="black")
            
            dlg = ft.AlertDialog(
                title=ft.Text("Select Business Card to Edit", weight="bold", color=self.brand_blue),
                content=cb_items,
                actions=[
                    ft.ElevatedButton("LOAD DATA", bgcolor=self.brand_blue, color="white", on_click=load_sel),
                    ft.TextButton("Cancel", on_click=lambda ev: (setattr(dlg, 'open', False), ev.page.update()))
                ]
            )
            e.page.overlay.append(dlg)
            dlg.open = True
            e.page.update()
        except Exception as ex: 
            self.show_message(f"Edit Error: {str(ex)}", "red", e.page)

    # 🌟 NEW DELETE LOGIC
    def delete_data(self, e):
        if not self.current_edit_id: 
            self.show_message("Load a record first by Searching or Editing!", "red", e.page)
            return
        
        def confirm_delete(ev):
            try:
                conn = sqlite3.connect('all_in_one_cars.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM namecards WHERE id=?", (self.current_edit_id,))
                conn.commit()
                conn.close()
                self.show_message("Card deleted permanently!", "red", ev.page)
                self.clear_fields()
                self.generate_new_token()
            except Exception as ex: 
                self.show_message(str(ex), "red", ev.page)
            dlg.open = False
            ev.page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Delete Card", color="red", weight="bold"),
            content=ft.Text(f"Are you sure you want to delete this Business Card? This cannot be undone.", color="black"),
            actions=[
                ft.TextButton("Yes, Delete", on_click=confirm_delete, style=ft.ButtonStyle(color="red")), 
                ft.TextButton("Cancel", on_click=lambda ev: (setattr(dlg, 'open', False), ev.page.update()))
            ]
        )
        e.page.overlay.append(dlg)
        dlg.open = True
        e.page.update()