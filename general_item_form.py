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

class GeneralItemsForm(ft.Container):
    def __init__(self):
        super().__init__()
        self.expand = True
        self.bgcolor = "white" 
        self.padding = 40
        
        self.image_paths = [""] * 5
        self.current_photo_idx = 0
        self.current_edit_id = None
        
        # 🌟 T&C Session Logic
        self.tc_accepted = False
        
        self.brand_yellow = "#FFCC00"
        self.brand_blue = "#002D62"
        self.gold_line = "#D4AF37"
        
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
            # 🌟 FIXED: Changed table name to 'general_items' to match Admin Panel SQL
            cursor.execute('''CREATE TABLE IF NOT EXISTS general_items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        token TEXT, item_name TEXT, category TEXT, condition TEXT,
                        delivery TEXT, warranty TEXT, price REAL, is_nego INTEGER,
                        description TEXT, location TEXT, is_priority INTEGER,
                        img_1 TEXT, img_2 TEXT, img_3 TEXT, img_4 TEXT, img_5 TEXT,
                        status TEXT DEFAULT 'active', upload_date TEXT, salutation TEXT, owner_name TEXT,
                        contact_number TEXT, whatsapp_number TEXT, email TEXT
                    )''')
            conn.commit(); conn.close()
        except Exception as e:
            print("Database setup error:", e)

    def force_upper(self, e):
        if e.control.value:
            e.control.value = str(e.control.value).upper()
            e.control.update()

    def on_contact_phone_change(self, e):
        self.force_upper(e)
        self.phone_entry.value = self.contact_phone_entry.value
        e.page.update()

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
                    width=250, padding=ft.padding.only(top=10) if align_top else 0 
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
            "text_style": ft.TextStyle(weight="bold"), "on_change": self.force_upper 
        }

        # 🌟 T&C UI Block
        terms_text = """Terms and Conditions for General Items Listing on ZIG-ZAG\n
1. Ownership: You confirm you legally own the item being sold.
2. Accuracy: Item condition and defects must be accurately described.
3. Prohibited Items: Illegal goods, weapons, and unauthorized medications are strictly prohibited.
4. Liability: Zig-Zag acts as a platform. We do not handle transaction disputes between buyers and sellers.
5. Delivery: Sellers must honor the selected delivery methods and ensure secure packaging.

By clicking 'I Agree', your consent is recorded for the session."""

        self.tc_container = ft.Container(
            content=ft.Column([
                ft.Text("⚖️ General Items Terms & Conditions", size=20, weight="bold", color=self.brand_blue),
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

        logo_section = ft.Column([
            ft.Row([
                ft.Container(content=ft.Text("ZIG", size=28, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.only(left=10, right=10, top=2, bottom=2)),
                ft.Container(content=ft.Text("ZAG", size=28, weight="bold", color="white"), bgcolor=self.brand_blue, padding=ft.padding.only(left=10, right=10, top=2, bottom=2))
            ], spacing=0, alignment=ft.MainAxisAlignment.CENTER),
            ft.Container(height=5),
            ft.Text("General Product Listing Form", size=22, weight="bold", color=self.brand_blue, text_align=ft.TextAlign.CENTER),
            ft.Text("Post any item easily — electronics, computers, stationery, clothes, and more.", size=14, color="#666666", italic=True, text_align=ft.TextAlign.CENTER),
            ft.Container(height=20)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)

        # CARD 1: QUICK FIND & TOKEN
        self.search_entry = ft.TextField(hint_text="Search Token/Title...", width=250, **box_style)
        btn_search = ft.ElevatedButton("🔍 Search & Load", height=40, bgcolor=self.brand_blue, color="white", on_click=self.search_item)
        
        self.token_entry = ft.TextField(value=f"IT-{random.randint(10000, 99999)}", read_only=True, width=120, height=40, content_padding=10, text_size=13, text_align=ft.TextAlign.CENTER, bgcolor="#FFF3CD", border_color=self.brand_yellow, color="black", text_style=ft.TextStyle(weight="bold"))
        btn_refresh = ft.ElevatedButton("⚙️ Generate Token", bgcolor="black", color="white", height=40, on_click=self.generate_new_token)
        
        admin_bar = ft.Row([self.search_entry, btn_search, ft.Container(expand=True), self.token_entry, btn_refresh], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        card1 = self.create_card("🔍", "Quick Find & Token", [admin_bar])

        # CARD 2: OWNER DETAILS
        self.salutation_combo = ft.Dropdown(options=[ft.dropdown.Option("MR."), ft.dropdown.Option("MRS."), ft.dropdown.Option("MS.")], width=100, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), value="MR.")
        self.owner_entry = ft.TextField(width=380, **box_style)
        owner_row = ft.Row([self.salutation_combo, self.owner_entry], spacing=10)
        
        self.contact_phone_entry = ft.TextField(width=box_width, value="+601", on_change=self.on_contact_phone_change, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"))
        self.phone_entry = ft.TextField(width=box_width, value="+601", height=40, content_padding=10, text_size=13, border_color="#4CAF50", bgcolor="#E8F5E9", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper) 
        self.email_entry = ft.TextField(width=box_width, **box_style)
        
        card2 = self.create_card("👤", "Owner Details", [
            self.create_form_row("Owner Name", owner_row),
            self.create_form_row("Contact Number", self.contact_phone_entry),
            self.create_form_row("WhatsApp Number", self.phone_entry),
            self.create_form_row("Email Address", self.email_entry),
        ])

        # CARD 3: ITEM DETAILS
        self.title_entry = ft.TextField(width=box_width, **box_style)
        categories = ["📱 Mobile Phones & Gadgets", "💻 Laptops & Computers", "📺 Home Appliances & Cameras", "🪑 Home, Furniture & Decor", "👕 Fashion, Footwear & Beauty", "📚 Books, Kids & Stationery", "🎮 Sports, Gaming & Hobbies", "🐶 Pet Accessories & Care", "💼 Jobs & Services", "⚙️ Machinery & Power Tools", "🪴 Garden, Plants & Seeds", "🛠️ Hand Tools & Hardware", "📦 Others"]
        self.category_combo = ft.Dropdown(options=[ft.dropdown.Option(c) for c in categories], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        self.condition_combo = ft.Dropdown(options=[ft.dropdown.Option(c) for c in ["Brand New", "Like New", "Used - Good", "Used - Fair", "N/A"]], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        self.delivery_combo = ft.Dropdown(options=[ft.dropdown.Option(c) for c in ["Meet-up / COD", "Postage", "Both", "N/A"]], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        self.warranty_combo = ft.Dropdown(options=[ft.dropdown.Option(c) for c in ["Under Warranty", "Expired", "1-Week Personal Warranty", "N/A"]], width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"))
        
        card3 = self.create_card("📦", "Item Details", [
            self.create_form_row("Item Title (e.g. iPhone 13)", self.title_entry),
            self.create_form_row("Category", self.category_combo),
            self.create_form_row("Condition", self.condition_combo),
            self.create_form_row("Delivery Method", self.delivery_combo),
            self.create_form_row("Warranty", self.warranty_combo),
        ])

        # CARD 4: PRICING & LOCATION
        self.price_entry = ft.TextField(width=150, **box_style)
        self.nego_checkbox = ft.Checkbox(label="Negotiable", value=True, label_style=ft.TextStyle(color="black", weight="bold"))
        price_row = ft.Row([self.price_entry, self.nego_checkbox], spacing=20)
        
        self.location_entry = ft.TextField(width=box_width, **box_style)
        self.priority_checkbox = ft.Checkbox(label="🌟 Make Priority Ad (RM 5.00 for 7 Days)", label_style=ft.TextStyle(color="black", weight="bold"))
        
        card4 = self.create_card("💰", "Pricing & Location", [
            self.create_form_row("Price (RM)", price_row),
            self.create_form_row("Location", self.location_entry),
            self.create_form_row("Ad Type", self.priority_checkbox),
        ])

        # CARD 5: PHOTOS
        self.photo_btns = []
        photo_row = ft.Row(wrap=True, spacing=15)
        
        for i in range(5):
            img_container = ft.Container(
                content=ft.Text("🖼️", size=30, color="black"),
                width=130, height=130, bgcolor="#F5F7F8", border_radius=8,
                alignment=ft.Alignment(0, 0), border=ft.border.all(1, "#CCCCCC")
            )
            self.photo_btns.append(img_container)
            
            btn_upload = ft.ElevatedButton(
                "📂 Upload", bgcolor="white", color=self.brand_blue, 
                style=ft.ButtonStyle(side=ft.BorderSide(2, self.brand_yellow)),
                on_click=self.get_upload_handler(i)
            )
            photo_block = ft.Column([img_container, btn_upload], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            photo_row.controls.append(photo_block)
            
        card5 = self.create_card("📸", "Photos", [
            ft.Text("Upload up to 5 photos. Use individual buttons below each slot.", color="#666666", size=12, italic=True),
            photo_row
        ])

        # CARD 6: SELLER NOTES 
        self.desc_text = ft.TextField(width=box_width, height=120, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper, multiline=True)
        card6 = self.create_card("📝", "Seller Notes & Description", [
            self.create_form_row("Description", self.desc_text, align_top=True)
        ])

        # CARD 7: ACTION CONTROLS & PDF
        self.btn_save = ft.ElevatedButton("Post Item on Zig-Zag", bgcolor=self.brand_blue, color="white", width=220, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=4), side=ft.BorderSide(2, self.brand_yellow)), on_click=self.save_data)
        btn_edit = ft.ElevatedButton("✏️ Edit", bgcolor="#ffc107", color="black", height=45, on_click=self.edit_data)
        btn_delete = ft.ElevatedButton("🗑️ Delete", bgcolor="#dc3545", color="white", height=45, on_click=self.delete_data)
        self.btn_pdf = ft.ElevatedButton("📄 Print as PDF", bgcolor="#E74C3C", color="white", height=45, on_click=self.print_pdf_action)
        
        card7 = self.create_card("⚙️", "Action Controls", [
            ft.Row([self.btn_save, btn_edit, btn_delete, self.btn_pdf], alignment=ft.MainAxisAlignment.CENTER)
        ])

        # Layout Assembly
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

    # 🌟 NEW: DASHBOARD AUTO LOAD LOGIC
    def auto_load_token(self, token_number):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.search_entry.value = token_number
        self.search_item(None) 
        self.update()

    # 🌟 NEW: T&C LOGIC
    def accept_terms(self, e):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.update() 
        self.show_message("✅ Terms Accepted. You can now post items.", "green", e.page)

    def reject_terms(self, e):
        self.show_message("⚠️ You must accept the Terms to list an item.", "red", e.page)

    # 🌟 NEW: PDF EXPORT LOGIC
    def print_pdf_action(self, e):
        if not self.current_edit_id:
            self.show_message("⚠️ Please load an Item record first to print!", "red", e.page)
            return

        def clean_str(val):
            return str(val).encode('latin-1', 'replace').decode('latin-1') if val else "N/A"

        token = clean_str(self.token_entry.value)
        salut = clean_str(self.salutation_combo.value)
        name = clean_str(self.owner_entry.value)
        phone = clean_str(self.contact_phone_entry.value)
        whatsapp = clean_str(self.phone_entry.value)
        email = clean_str(self.email_entry.value)

        title = clean_str(self.title_entry.value)
        category = clean_str(self.category_combo.value)
        condition = clean_str(self.condition_combo.value)
        delivery = clean_str(self.delivery_combo.value)
        warranty = clean_str(self.warranty_combo.value)
        
        price = clean_str(self.price_entry.value)
        nego = "YES" if self.nego_checkbox.value else "NO"
        location = clean_str(self.location_entry.value)
        priority = "YES" if self.priority_checkbox.value else "NO"
        
        notes = clean_str(self.desc_text.value)
        if notes.strip() == "N/A" or not notes.strip():
            notes = "No additional item description provided."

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
                pdf.cell(120, 11, txt="OFFICIAL ITEM LISTING REPORT", border=0, ln=1, align='L') 
                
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

                add_section_header("1. OWNER DETAILS")
                add_row("Name:", f"{salut} {name}", "Email:", email)
                add_row("Phone:", phone, "WhatsApp:", whatsapp)
                pdf.ln(5)

                add_section_header("2. ITEM SPECIFICATIONS")
                add_row("Title:", title, "Category:", category)
                add_row("Condition:", condition, "Delivery:", delivery)
                add_row("Warranty:", warranty, "Location:", location)
                pdf.ln(5)

                add_section_header("3. PRICING & AD TYPE")
                add_row("Selling Price:", f"RM {price}", "Negotiable:", nego)
                add_row("Priority Ad:", priority, "", "")
                pdf.ln(5)

                add_section_header("4. SELLER NOTES & DESCRIPTION")
                pdf.set_font("Arial", '', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(190, 6, txt=notes)
                pdf.ln(8)

                valid_images = [path for path in self.image_paths if path and os.path.exists(path)]
                if valid_images:
                    add_section_header("5. ITEM PHOTOS")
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
                        try: pdf.image(img, x=x, y=y_start, w=42, h=31) 
                        except: pass 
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

                filename = f"{token}_GeneralItem_Report.pdf"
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
                ft.Text(" ITEM REPORT", color="white", weight="bold", size=18)
            ]),
            content=ft.Container(
                width=500, height=280, padding=20,
                bgcolor="#FAFAFA", border=ft.border.all(1, "#E0E0E0"), border_radius=8,
                content=ft.Column([
                    ft.Text(f"DOCUMENT ID: {token}", size=18, weight="bold", color="black"),
                    ft.Text(f"CATEGORY: {category}", size=14, color="grey"),
                    ft.Divider(),
                    ft.Text(f"ITEM TITLE: {title}", size=16, weight="bold", color=self.brand_blue),
                    ft.Text(f"SELLER NAME: {name}", size=14, weight="bold", color="#333333"),
                    ft.Text(f"PRICE: RM {price}", size=16, weight="bold", color="red"),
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
    def open_dlg(self, dlg):
        try:
            self.page.overlay.append(dlg)
            dlg.open = True
            self.page.update()
        except: pass

    def close_dlg(self, dlg):
        try:
            dlg.open = False
            self.page.update()
            if dlg in self.page.overlay:
                self.page.overlay.remove(dlg)
                self.page.update()
        except: pass

    def get_upload_handler(self, idx):
        def handler(e):
            self.current_photo_idx = idx
            root = tk.Tk()
            root.withdraw()
            root.wm_attributes('-topmost', 1) 
            file_path = filedialog.askopenfilename(title="Select a Photo", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
            root.destroy() 
            if file_path:
                self.image_paths[self.current_photo_idx] = file_path
                self.photo_btns[self.current_photo_idx].content = ft.Image(src=file_path, width=130, height=130, fit="cover", border_radius=8)
                e.page.update()
        return handler

    def generate_new_token(self, e=None):
        self.token_entry.read_only = False
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute("SELECT token FROM general_items WHERE token LIKE 'IT-%'")
            tokens = cursor.fetchall()
            conn.close()
            max_num = 0
            for t in tokens:
                try:
                    num = int(t[0].split('-')[1])
                    if num > max_num: max_num = num
                except: pass
            next_num = max_num + 1
            new_token = f"IT-{str(next_num).zfill(5)}" 
            self.token_entry.value = new_token
        except Exception as ex:
            self.token_entry.value = f"IT-{random.randint(10000, 99999)}"
            
        self.token_entry.read_only = True
        try: self.page.update()
        except: pass

    def show_message(self, msg, color="green", page=None):
        p = page if page else self.page
        try:
            snack = ft.SnackBar(ft.Text(msg), bgcolor=color)
            p.overlay.append(snack)
            snack.open = True
            p.update()
        except: pass

    def clear_fields(self):
        self.current_edit_id = None
        self.btn_save.text = "Post Item on Zig-Zag"
        
        self.title_entry.value = ""
        self.price_entry.value = ""
        self.desc_text.value = ""
        self.location_entry.value = ""
        self.owner_entry.value = ""
        self.email_entry.value = ""
        self.search_entry.value = ""
        default_phone = "+601"
        self.contact_phone_entry.value = default_phone
        self.phone_entry.value = default_phone
        self.category_combo.value = None
        self.condition_combo.value = None
        self.delivery_combo.value = None
        self.warranty_combo.value = None
        self.nego_checkbox.value = True
        self.priority_checkbox.value = False
        self.salutation_combo.value = "MR."
        
        self.image_paths = [""] * 5
        for btn in self.photo_btns:
            btn.content = ft.Text("🖼️", size=30, color="black")
            
    def get_form_data(self, page):
        if not self.token_entry.value:
            self.show_message("⚠️ Please Generate a Token first!", "red", page)
            return None
        if not self.title_entry.value:
            self.show_message("⚠️ Please enter Item Title!", "red", page)
            return None
        if not self.price_entry.value:
            self.show_message("⚠️ Please enter Price!", "red", page)
            return None
        if not self.contact_phone_entry.value or self.contact_phone_entry.value == "+601":
            self.show_message("⚠️ Please enter a valid Contact Number!", "red", page)
            return None
            
        try: price_val = float(self.price_entry.value)
        except:
            self.show_message("⚠️ Please enter a valid price amount!", "red", page)
            return None

        upload_dir = "uploads/items"
        if not os.path.exists(upload_dir): os.makedirs(upload_dir)

        saved_images = ["", "", "", "", ""]
        for i, path in enumerate(self.image_paths):
            if path and os.path.exists(path):
                ext = os.path.splitext(path)[1]
                filename = f"{self.token_entry.value}_{i+1}{ext}"
                dest = os.path.join(upload_dir, filename)
                try: shutil.copy(path, dest); saved_images[i] = dest
                except shutil.SameFileError: saved_images[i] = path 

        return (
            self.token_entry.value, self.title_entry.value or "", self.category_combo.value or "", 
            self.condition_combo.value or "", self.delivery_combo.value or "", self.warranty_combo.value or "", 
            price_val, 1 if self.nego_checkbox.value else 0, self.desc_text.value or "", 
            self.location_entry.value or "", 1 if self.priority_checkbox.value else 0, 
            saved_images[0], saved_images[1], saved_images[2], saved_images[3], saved_images[4], 
            'active', datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            self.salutation_combo.value or "", self.owner_entry.value or "", self.contact_phone_entry.value or "", self.phone_entry.value or "", self.email_entry.value or ""
        )

    def save_data(self, e):
        data = self.get_form_data(e.page)
        if not data: return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            
            if self.current_edit_id:
                cursor.execute('''UPDATE general_items SET 
                               item_name=?, category=?, condition=?, delivery=?, warranty=?, price=?, is_nego=?, description=?, location=?, is_priority=?, img_1=?, img_2=?, img_3=?, img_4=?, img_5=?, status=?, upload_date=?, salutation=?, owner_name=?, contact_number=?, whatsapp_number=?, email=?
                               WHERE id=?''', 
                               (data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9], data[10], data[11], data[12], data[13], data[14], data[15], data[16], data[17], data[18], data[19], data[20], data[21], data[22], self.current_edit_id))
                self.show_message(f"✅ Listing '{self.title_entry.value}' UPDATED!", "green", e.page)
            else:
                cursor.execute('''INSERT INTO general_items 
                               (token, item_name, category, condition, delivery, warranty, price, is_nego, description, location, is_priority, img_1, img_2, img_3, img_4, img_5, status, upload_date, salutation, owner_name, contact_number, whatsapp_number, email)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
                self.show_message(f"✅ Listing '{self.title_entry.value}' PUBLISHED!", "green", e.page)
                
            conn.commit(); conn.close()
            self.generate_new_token()
        except Exception as ex:
            self.show_message(f"Save Error: {ex}", "red", e.page)

    def load_row_into_ui(self, r):
        self.token_entry.read_only = False
        self.token_entry.value = r.get("token", "")
        self.token_entry.read_only = True
        
        self.title_entry.value = r.get("item_name", "") # Sync with new column name
        self.category_combo.value = r.get("category", "")
        self.condition_combo.value = r.get("condition", "")
        self.delivery_combo.value = r.get("delivery", "")
        self.warranty_combo.value = r.get("warranty", "")
        self.price_entry.value = str(r.get("price", ""))
        self.nego_checkbox.value = bool(r.get("is_nego", 0))
        self.desc_text.value = r.get("description", "")
        self.location_entry.value = r.get("location", "")
        self.priority_checkbox.value = bool(r.get("is_priority", 0))
        self.salutation_combo.value = r.get("salutation", "MR.")
        self.owner_entry.value = r.get("owner_name", "")
        self.contact_phone_entry.value = r.get("contact_number", "+601")
        self.phone_entry.value = r.get("whatsapp_number", "+601")
        self.email_entry.value = r.get("email", "")
        
        self.image_paths = [r.get(f"img_{i}") for i in range(1, 6)]
        for i, path in enumerate(self.image_paths):
            if path and os.path.exists(path):
                self.photo_btns[i].content = ft.Image(src=path, width=130, height=130, fit="cover", border_radius=8)
            else:
                self.photo_btns[i].content = ft.Text("🖼️", size=30, color="black")
                
        self.btn_save.text = "UPDATE LISTING"
        self.page.update()

    def search_item(self, e):
        keyword = self.search_entry.value.strip()
        if not keyword: return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM general_items WHERE token LIKE ? OR item_name LIKE ?", (f"%{keyword}%", f"%{keyword}%"))
            row = cursor.fetchone()
            conn.close()

            if row:
                r = dict(row)
                self.current_edit_id = r['id']
                self.load_row_into_ui(r)
                if e: self.show_message("Item loaded successfully!", "green", e.page)
            else:
                if e: self.show_message("Item not found!", "red", e.page)
        except Exception as ex:
            if e: self.show_message(f"Search Error: {ex}", "red", e.page)

    def edit_data(self, e):
        def load_sel(ev):
            if not cb_items.value: return
            cid = cb_items.value 
            
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM general_items WHERE id=?", (cid,))
            r = cursor.fetchone()
            conn.close()
            
            if r: 
                r_dict = dict(r) 
                self.current_edit_id = r_dict['id']
                self.load_row_into_ui(r_dict)
                self.show_message(f"Item ID: {r_dict['id']} Loaded!", "green", ev.page)
            self.close_dlg(dialog)

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, item_name, token FROM general_items ORDER BY id DESC")
            items = cursor.fetchall()
            conn.close()

            if len(items) == 0:
                self.show_message("No items available to edit!", "red", e.page)
                return

            opts = []
            for item in items:
                title = item['item_name'] or "Unnamed Item"
                opts.append(ft.dropdown.Option(key=str(item['id']), text=f"{item['token']} - {title[:30]}"))

            cb_items = ft.Dropdown(options=opts, width=350, label="Select Item to Edit", color="black")
            
            dialog = ft.AlertDialog(
                title=ft.Text("Select Item to Edit", weight="bold", color=self.brand_blue),
                content=cb_items,
                actions=[
                    ft.ElevatedButton("LOAD DATA", bgcolor=self.brand_blue, color="white", on_click=load_sel),
                    ft.TextButton("Cancel", on_click=lambda ev: self.close_dlg(dialog))
                ]
            )
            self.open_dlg(dialog)
        except Exception as ex: 
            self.show_message(f"Edit Error: {str(ex)}", "red", e.page)

    def delete_data(self, e):
        if not self.current_edit_id: 
            self.show_message("Load a record first by Searching or Editing!", "red", e.page)
            return
        
        def confirm_delete(ev):
            try:
                conn = sqlite3.connect('all_in_one_cars.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM general_items WHERE id=?", (self.current_edit_id,))
                conn.commit()
                conn.close()
                self.show_message("Item deleted permanently!", "red", ev.page)
                self.clear_fields()
                self.generate_new_token()
            except Exception as ex: 
                self.show_message(str(ex), "red", ev.page)
            self.close_dlg(dialog)

        dialog = ft.AlertDialog(
            title=ft.Text("Delete Item", color="red", weight="bold"),
            content=ft.Text(f"Are you sure you want to delete this item? This cannot be undone.", color="black"),
            actions=[
                ft.TextButton("Yes, Delete", on_click=confirm_delete, style=ft.ButtonStyle(color="red")), 
                ft.TextButton("Cancel", on_click=lambda ev: self.close_dlg(dialog))
            ]
        )
        self.open_dlg(dialog)