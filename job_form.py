import flet as ft
import sqlite3
import os
import shutil
import random
import threading
import time
from datetime import datetime
from fpdf import FPDF 

class JobRequestForm(ft.Container):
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
            cursor.execute('''CREATE TABLE IF NOT EXISTS jobs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        token TEXT, company_name TEXT, contact_person TEXT,
                        phone TEXT, email TEXT, business_type TEXT,
                        address TEXT, position TEXT, vacancies TEXT, salary TEXT,
                        working_hours TEXT, experience TEXT, description TEXT,
                        gender_age TEXT, joining_date TEXT, logo_path TEXT,
                        upload_date TEXT, status TEXT DEFAULT 'active'
                    )''')
            try: cursor.execute("ALTER TABLE jobs ADD COLUMN upload_date TEXT")
            except: pass
            conn.commit()
            conn.close()
        except Exception as e:
            print("Job Database setup error:", e)

    def force_upper(self, e):
        if e.control.value:
            e.control.value = str(e.control.value).upper()
            e.control.update()

    def handle_phone_change(self, e):
        self.force_upper(e)
        self.whatsapp_num.value = self.phone_num.value
        e.page.update()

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
            "width": box_width,
            "height": 40,
            "content_padding": 10,
            "text_size": 13,
            "border_color": "#CCCCCC",
            "cursor_color": "black",
            "color": "black", 
            "text_style": ft.TextStyle(weight="bold"), 
            "on_change": self.force_upper 
        }

        # 🌟 T&C UI Block
        terms_text = """Terms and Conditions for Job Posting on ZIG-ZAG\n
1. Accuracy of Information: You confirm that all details regarding the company, job position, salary, and working conditions are accurate and true. Misleading postings are prohibited.
2. Compliance with Laws: All job postings must comply with local labor laws and employment regulations in Malaysia.
3. Platform's Role: Zig-Zag acts solely as a connecting bridge between employers and job seekers. We are not responsible for the hiring process or background checks.
4. Data Privacy: Your contact details will be visible to potential candidates.
5. Right to Modification: Zig-Zag reserves the right to delete any job posting if it is found to be spam or fraudulent.

By clicking 'I Agree', your consent is recorded for the session."""

        self.tc_container = ft.Container(
            content=ft.Column([
                ft.Text("⚖️ Job Posting Terms & Conditions", size=20, weight="bold", color=self.brand_blue),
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
            ft.Text("Job Request Form – Zig-Zag Online Second Hand Market", size=20, weight="bold", color=self.brand_blue, text_align=ft.TextAlign.CENTER),
            ft.Text("Post your staff requirement easily.", size=14, color="#666666", italic=True, text_align=ft.TextAlign.CENTER)
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER)

        # Section 1: Company Details
        self.company_name = ft.TextField(**box_style)
        self.contact_person = ft.TextField(**box_style)
        self.phone_num = ft.TextField(width=box_width, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), value="+601", on_change=self.handle_phone_change)
        self.whatsapp_num = ft.TextField(width=box_width, height=40, content_padding=10, text_size=13, border_color="#4CAF50", bgcolor="#E8F5E9", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), value="+601", on_change=self.force_upper)
        self.email_address = ft.TextField(**box_style)
        
        biz_types = ["Retail Shop", "Restaurant / Cafe", "Workshop / Factory", "Office / Corporate", "Delivery / Logistics", "Home Services", "Others"]
        self.business_type = ft.Dropdown(
            options=[ft.dropdown.Option(c) for c in biz_types], 
            width=box_width, height=40, content_padding=10, text_size=13, 
            border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold")
        )
        self.address = ft.TextField(**box_style)

        sec1_controls = ft.Column([
            self.create_form_row("Company / Shop Name", self.company_name),
            self.create_form_row("Contact Person Name", self.contact_person),
            self.create_form_row("Phone Number", self.phone_num),
            self.create_form_row("WhatsApp Number", self.whatsapp_num),
            self.create_form_row("Email Address", self.email_address),
            self.create_form_row("Business Type", self.business_type),
            self.create_form_row("Address", self.address),
        ], spacing=15)

        # Section 2: Job Details
        self.position = ft.TextField(**box_style)
        self.vacancies = ft.TextField(**box_style)
        self.salary = ft.TextField(**box_style)
        
        radio_style = ft.TextStyle(color="black", weight="bold")
        self.working_hours = ft.RadioGroup(content=ft.Row([
            ft.Radio(value="Full-Time", label="Full-Time", active_color=self.brand_yellow, label_style=radio_style),
            ft.Radio(value="Part-Time", label="Part-Time", active_color=self.brand_yellow, label_style=radio_style)
        ]))
        
        self.experience = ft.TextField(**box_style)
        self.job_desc = ft.TextField(
            width=box_width, height=80, content_padding=10, text_size=13, 
            border_color="#CCCCCC", cursor_color="black", color="black", 
            text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper, multiline=True
        )

        sec2_controls = ft.Column([
            self.create_form_row("Position Needed", self.position),
            self.create_form_row("Number of Vacancies", self.vacancies),
            self.create_form_row("Salary Range", self.salary),
            self.create_form_row("Working Hours", self.working_hours),
            self.create_form_row("Experience Required", self.experience),
            self.create_form_row("Job Description", self.job_desc),
        ], spacing=15)

        # Section 3: Additional Info
        gender_options = ["MALE", "FEMALE", "TRANSGENDER", "ANY (NO PREFERENCE)"]
        self.gender_age = ft.Dropdown(
            options=[ft.dropdown.Option(g) for g in gender_options], 
            width=box_width, height=40, content_padding=10, text_size=13, 
            border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold")
        )
        
        self.joining_date = ft.TextField(width=480, height=40, content_padding=10, text_size=13, border_color="#CCCCCC", color="black", text_style=ft.TextStyle(weight="bold"), read_only=True)
        btn_calendar = ft.ElevatedButton("📅", width=55, height=40, bgcolor="#EEEEEE", color="black", on_click=self.open_date_picker)
        date_row = ft.Row([self.joining_date, btn_calendar], spacing=5)

        sec3_controls = ft.Column([
            self.create_form_row("Preferred Gender", self.gender_age),
            self.create_form_row("Joining Date", date_row),
        ], spacing=15)

        # 🌟 Action Buttons & PDF (NOW WITH EDIT BUTTON!)
        self.btn_submit = ft.ElevatedButton("Post Job on Zig-Zag", bgcolor=self.brand_blue, color="white", width=220, height=45, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=4), side=ft.BorderSide(2, self.brand_yellow)), on_click=self.save_job)
        btn_edit = ft.ElevatedButton("✏️ Edit", bgcolor="#ffc107", color="black", height=45, on_click=self.edit_data)
        btn_delete = ft.ElevatedButton("🗑️ Delete", bgcolor="#dc3545", color="white", height=45, on_click=self.delete_data)
        self.btn_pdf = ft.ElevatedButton("📄 Print as PDF", bgcolor="#E74C3C", color="white", height=45, on_click=self.print_pdf_action)

        footer_section = ft.Column([
            ft.Container(height=20),
            ft.Row([self.btn_submit, btn_edit, btn_delete, self.btn_pdf], alignment=ft.MainAxisAlignment.CENTER)
        ])

        # Admin Bar
        self.search_entry = ft.TextField(hint_text="Search Job Token...", width=200, height=35, content_padding=10, text_size=12, border_color="#CCCCCC", cursor_color="black", color="black", text_style=ft.TextStyle(weight="bold"), on_change=self.force_upper)
        btn_search = ft.ElevatedButton("🔍 Search & Load", height=35, bgcolor=self.brand_blue, color="white", on_click=self.search_job)
        self.token_entry = ft.TextField(value=f"JB-{random.randint(10000, 99999)}", read_only=True, width=120, height=35, content_padding=10, text_size=12, text_align=ft.TextAlign.CENTER, bgcolor="#FFF3CD", border_color=self.brand_yellow, color="black", text_style=ft.TextStyle(weight="bold"))
        btn_generate = ft.ElevatedButton("⚙️ Generate Token", bgcolor="black", color="white", height=35, on_click=self.generate_new_token)
        
        admin_bar = ft.Row([self.search_entry, btn_search, ft.Container(expand=True), self.token_entry, btn_generate], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        self.form_body = ft.Container(
            width=800,
            content=ft.Column([
                logo_section,
                self.create_section_header("Company / Shop Details"), sec1_controls,
                self.create_section_header("Job Requirement Details"), sec2_controls,
                self.create_section_header("Additional Information"), sec3_controls,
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
        self.search_job(None) 
        self.update()

    # 🌟 NEW: T&C LOGIC
    def accept_terms(self, e):
        self.tc_accepted = True
        self.tc_container.visible = False
        self.form_body.visible = True
        self.update() 
        self.show_message("✅ Terms Accepted. You can now post jobs.", "green", e.page)

    def reject_terms(self, e):
        self.show_message("⚠️ You must accept the Terms to list a job.", "red", e.page)

    # 🌟 NEW: PDF EXPORT LOGIC
    def print_pdf_action(self, e):
        if not self.current_edit_id:
            self.show_message("⚠️ Please load a Job record first to print!", "red", e.page)
            return

        def clean_str(val):
            return str(val).encode('latin-1', 'replace').decode('latin-1') if val else "N/A"

        token = clean_str(self.token_entry.value)
        comp_name = clean_str(self.company_name.value)
        contact = clean_str(self.contact_person.value)
        phone = clean_str(self.phone_num.value)
        whatsapp = clean_str(self.whatsapp_num.value)
        email = clean_str(self.email_address.value)
        biz_type = clean_str(self.business_type.value)
        address = clean_str(self.address.value)

        pos = clean_str(self.position.value)
        vac = clean_str(self.vacancies.value)
        salary = clean_str(self.salary.value)
        hours = clean_str(self.working_hours.value)
        exp = clean_str(self.experience.value)
        
        gender = clean_str(self.gender_age.value)
        join_date = clean_str(self.joining_date.value)
        
        notes = clean_str(self.job_desc.value)
        if notes.strip() == "N/A" or not notes.strip():
            notes = "No additional job description provided."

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
                pdf.cell(120, 11, txt="OFFICIAL JOB POSTING REPORT", border=0, ln=1, align='L') 
                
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

                add_section_header("1. COMPANY DETAILS")
                add_row("Company:", comp_name, "Contact:", contact)
                add_row("Phone:", phone, "WhatsApp:", whatsapp)
                add_row("Email:", email, "Biz Type:", biz_type)
                add_row("Address:", address, "", "")
                pdf.ln(5)

                add_section_header("2. JOB REQUIREMENTS")
                add_row("Position:", pos, "Vacancies:", vac)
                add_row("Salary:", salary, "Hours:", hours)
                add_row("Experience:", exp, "", "")
                pdf.ln(5)

                add_section_header("3. ADDITIONAL INFO")
                add_row("Gender Pref:", gender, "Join Date:", join_date)
                pdf.ln(5)

                add_section_header("4. JOB DESCRIPTION")
                pdf.set_font("Arial", '', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.multi_cell(190, 6, txt=notes)
                pdf.ln(15)

                pdf.set_font("Arial", 'B', 10)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(95, 10, txt="_______________________", ln=0, align='C')
                pdf.cell(95, 10, txt="_______________________", ln=1, align='C')
                pdf.set_font("Arial", '', 9)
                pdf.cell(95, 5, txt="Employer Signature", ln=0, align='C')
                pdf.cell(95, 5, txt="Authorized by Zig-Zag Admin", ln=1, align='C')

                filename = f"{token}_Job_Report.pdf"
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
                ft.Text(" JOB REPORT", color="white", weight="bold", size=18)
            ]),
            content=ft.Container(
                width=500, height=280, padding=20,
                bgcolor="#FAFAFA", border=ft.border.all(1, "#E0E0E0"), border_radius=8,
                content=ft.Column([
                    ft.Text(f"DOCUMENT ID: {token}", size=18, weight="bold", color="black"),
                    ft.Text(f"POSITION: {pos}", size=16, weight="bold", color=self.brand_blue),
                    ft.Divider(),
                    ft.Text(f"COMPANY: {comp_name}", size=14, color="black"),
                    ft.Text(f"VACANCIES: {vac}", size=14, color="grey"),
                    ft.Text(f"SALARY: {salary}", size=16, weight="bold", color="red"),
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
    def open_date_picker(self, e):
        self.date_picker = ft.DatePicker(
            on_change=lambda ex: self.date_changed(ex, e.page),
            first_date=datetime.now()
        )
        e.page.overlay.append(self.date_picker)
        self.date_picker.open = True
        e.page.update()

    def date_changed(self, ex, page):
        if self.date_picker.value:
            self.joining_date.value = self.date_picker.value.strftime("%d-%m-%Y")
            page.update()

    def generate_new_token(self, e=None):
        self.current_edit_id = None
        self.token_entry.read_only = False
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            cursor.execute("SELECT token FROM jobs WHERE token LIKE 'JB-%'")
            tokens = cursor.fetchall()
            conn.close()
            max_num = 0
            for t in tokens:
                try:
                    num = int(t[0].split('-')[1])
                    if num > max_num: max_num = num
                except: pass
            next_num = max_num + 1
            new_token = f"JB-{str(next_num).zfill(5)}" 
            self.token_entry.value = new_token
        except Exception as ex:
            self.token_entry.value = f"JB-{random.randint(10000, 99999)}"
            
        self.token_entry.read_only = True
        self.btn_submit.text = "Post Job on Zig-Zag"
        self.clear_fields()
        try: self.page.update()
        except: pass

    def clear_fields(self):
        self.company_name.value = ""
        self.contact_person.value = ""
        self.phone_num.value = "+601"
        self.whatsapp_num.value = "+601"
        self.email_address.value = ""
        self.business_type.value = None
        self.address.value = ""
        self.position.value = ""
        self.vacancies.value = ""
        self.salary.value = ""
        self.working_hours.value = None
        self.experience.value = ""
        self.job_desc.value = ""
        self.gender_age.value = None
        self.joining_date.value = ""

    def show_message(self, msg, color="green", page=None):
        p = page if page else self.page
        try:
            snack = ft.SnackBar(ft.Text(msg), bgcolor=color)
            p.overlay.append(snack)
            snack.open = True
            p.update()
        except:
            pass

    def save_job(self, e):
        if not self.company_name.value:
            self.show_message("⚠️ Please enter Company / Shop Name!", "red", e.page)
            return
        if not self.phone_num.value or self.phone_num.value == "+601":
            self.show_message("⚠️ Please enter a valid Phone Number!", "red", e.page)
            return
        if not self.position.value:
            self.show_message("⚠️ Please enter the Position Needed!", "red", e.page)
            return
        if not self.working_hours.value:
            self.show_message("⚠️ Please select Working Hours (Full-Time or Part-Time)!", "red", e.page)
            return

        data = (
            self.token_entry.value, self.company_name.value, self.contact_person.value,
            self.phone_num.value, self.email_address.value, self.business_type.value or "", 
            self.address.value, self.position.value, self.vacancies.value, self.salary.value, 
            self.working_hours.value or "", self.experience.value, self.job_desc.value, 
            self.gender_age.value or "", self.joining_date.value, "", 
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 'active'
        )

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            cursor = conn.cursor()
            if self.current_edit_id:
                cursor.execute('''UPDATE jobs SET company_name=?, contact_person=?, phone=?, email=?, business_type=?, address=?, position=?, vacancies=?, salary=?, working_hours=?, experience=?, description=?, gender_age=?, joining_date=? WHERE id=?''', (data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9], data[10], data[11], data[12], data[13], data[14], self.current_edit_id))
                self.show_message("✅ Job Updated Successfully!", "green", e.page)
            else:
                cursor.execute('''INSERT INTO jobs (token, company_name, contact_person, phone, email, business_type, address, position, vacancies, salary, working_hours, experience, description, gender_age, joining_date, logo_path, upload_date, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', data)
                self.show_message("✅ Job Posted on Zig-Zag Successfully!", "green", e.page)
            conn.commit(); conn.close()
            self.generate_new_token()
        except Exception as ex:
            self.show_message(f"Save Error: {ex}", "red", e.page)

    # 🌟 NEW REFACTORED LOGIC TO LOAD UI
    def load_row_into_ui(self, r, page=None):
        self.current_edit_id = r['id']
        self.token_entry.read_only = False
        self.token_entry.value = r.get("token", "")
        self.token_entry.read_only = True
        self.company_name.value = r.get("company_name", "")
        self.contact_person.value = r.get("contact_person", "")
        self.phone_num.value = r.get("phone", "")
        self.whatsapp_num.value = r.get("phone", "") 
        self.email_address.value = r.get("email", "")
        self.business_type.value = r.get("business_type", "")
        self.address.value = r.get("address", "")
        self.position.value = r.get("position", "")
        self.vacancies.value = r.get("vacancies", "")
        self.salary.value = r.get("salary", "")
        self.working_hours.value = r.get("working_hours", "")
        self.experience.value = r.get("experience", "")
        self.job_desc.value = r.get("description", "")
        self.gender_age.value = r.get("gender_age", "")
        self.joining_date.value = r.get("joining_date", "")
        self.btn_submit.text = "Update Job Details"
        if page:
            page.update()

    def search_job(self, e):
        keyword = self.search_entry.value.strip()
        if not keyword: return
        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE token=?", (keyword,))
            row = cursor.fetchone()
            conn.close()
            if row:
                self.load_row_into_ui(dict(row), e.page if e else None)
                if e: self.show_message("Job Data Loaded!", "green", e.page)
            else:
                if e: self.show_message("Job not found!", "red", e.page)
        except Exception as ex:
            if e: self.show_message(f"Search Error: {ex}", "red", e.page)

    # 🌟 THE NEW EDIT LOGIC
    def edit_data(self, e):
        def load_sel(ev):
            if not cb_items.value: return
            cid = cb_items.value 
            
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE id=?", (cid,))
            r = cursor.fetchone()
            conn.close()
            
            if r: 
                self.load_row_into_ui(dict(r), ev.page)
                self.show_message(f"Job Loaded!", "green", ev.page)
            
            dlg.open = False
            ev.page.update()

        try:
            conn = sqlite3.connect('all_in_one_cars.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, position, company_name, token FROM jobs ORDER BY id DESC")
            items = cursor.fetchall()
            conn.close()

            if len(items) == 0:
                self.show_message("No jobs available to edit!", "red", e.page)
                return

            opts = []
            for item in items:
                pos = item['position'] or "Unknown"
                comp = item['company_name'] or "Unknown"
                opts.append(ft.dropdown.Option(key=str(item['id']), text=f"{item['token']} - {pos} at {comp}"))

            cb_items = ft.Dropdown(options=opts, width=400, label="Select Job to Edit", color="black")
            
            dlg = ft.AlertDialog(
                title=ft.Text("Select Job to Edit", weight="bold", color=self.brand_blue),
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

    def delete_data(self, e):
        if not self.current_edit_id: 
            self.show_message("Load a record first by Searching or Editing!", "red", e.page)
            return
        
        def confirm_delete(ev):
            try:
                conn = sqlite3.connect('all_in_one_cars.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM jobs WHERE id=?", (self.current_edit_id,))
                conn.commit()
                conn.close()
                self.show_message("Job deleted permanently!", "red", ev.page)
                self.clear_fields()
                self.generate_new_token()
            except Exception as ex: 
                self.show_message(str(ex), "red", ev.page)
            dlg.open = False
            ev.page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Delete Job", color="red", weight="bold"),
            content=ft.Text(f"Are you sure you want to delete this job posting? This cannot be undone.", color="black"),
            actions=[
                ft.TextButton("Yes, Delete", on_click=confirm_delete, style=ft.ButtonStyle(color="red")), 
                ft.TextButton("Cancel", on_click=lambda ev: (setattr(dlg, 'open', False), ev.page.update()))
            ]
        )
        e.page.overlay.append(dlg)
        dlg.open = True
        e.page.update()