import flet as ft
import db_manager # 🌟 The New Enterprise-Grade Database Engine
import logging
import warnings 
import asyncio
from datetime import datetime 

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Silence noisy logs
logging.getLogger("asyncio").setLevel(logging.CRITICAL) 
logging.getLogger("flet_core").setLevel(logging.CRITICAL)
warnings.filterwarnings("ignore", category=DeprecationWarning) 

from general_item_form import GeneralItemsForm  
from car_form import CarForm 
from motorcycle_form import MotorcycleForm 
from namecard_form import NameCardForm 
from job_form import JobRequestForm 

class AdminPanel:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "Zig-Zag Admin Panel"
        self.page.window_width = 1200
        self.page.window_height = 950
        self.page.window_min_width = 900
        self.page.window_max_width = 1400
        self.page.padding = 0
        
        # Theme colors
        self.brand_yellow = "#FFD700" 
        self.brand_blue = "#1768E0"   
        self.gold_line = "#D4AF37" 
        self.inactive_text = "#A9C6ED"  
        self.hover_bg = "#2273E8"       
        self.active_bg = "#0C4DA8"      
        
        self.dark_mode = False
        
        # 🌟 Initialize the new Database Engine
        db_manager.setup_database()

        self.loaded_forms = {}
        self.tab_controls = {} 
        self.forms_expanded = False 
        self.current_active_form = None

        self.global_tc_accepted = False 

        # Table pagination
        self.current_page = 0
        self.page_size = 10
        self.all_listings = []
        self.filtered_listings = []
        self.search_query = ""
        self.is_viewing_trash = False 

        # Sidebar state
        self.sidebar_collapsed = False
        self.sidebar_width = 250
        self.sidebar_content_visible = True

        # UI elements (Black & Bold retained)
        self.clock_text = ft.Text("", size=14, weight="bold", color="black") 
        self.search_field = None
        self.table_container = None
        self.pagination_row = None

        self.setup_ui()
        self.page.run_task(self.update_clock_async)

    # ========== ASYNC CLOCK ==========
    async def update_clock_async(self):
        while True:
            await asyncio.sleep(1)
            now = datetime.now().strftime("%d %b %Y | %I:%M:%S %p")
            self.clock_text.value = now
            if self.clock_text.page: 
                try: await self.clock_text.update_async()
                except Exception: pass

    # ========== 🌟 DATA REFRESH LOGIC (POWERED BY NEW DB_MANAGER) ==========
    def refresh_table_data(self):
        # 🌟 db_manager handles the search and fetching dynamically now!
        # Fetching 1000 items to allow smooth local pagination for UI
        self.all_listings = db_manager.get_all_admin_listings(
            limit=1000, 
            search_text=self.search_query, 
            is_trash=self.is_viewing_trash
        )  
        self.filtered_listings = self.all_listings # DB already filtered it
        self.current_page = 0
        self.update_table_display()

    def update_table_display(self):
        start = self.current_page * self.page_size
        end = start + self.page_size
        page_data = self.filtered_listings[start:end]
        
        title = "🗑️ Trashed Items" if self.is_viewing_trash else "🔥 Latest Activity"
        self.create_dynamic_table(title, page_data, is_trash=self.is_viewing_trash)
        self.update_pagination_controls()

    def update_pagination_controls(self):
        if not self.pagination_row: return
        total_pages = max(1, (len(self.filtered_listings) + self.page_size - 1) // self.page_size)
        self.pagination_row.controls.clear()
        
        prev_btn = ft.Container(content=ft.Text("◀", size=18, weight="bold", color="gray" if self.current_page == 0 else "black"), padding=10, ink=True, border_radius=20, on_click=self.prev_page if self.current_page > 0 else None)
        page_text = ft.Text(f"Page {self.current_page + 1} of {total_pages}", size=14, weight="bold", color="black")
        next_btn = ft.Container(content=ft.Text("▶", size=18, weight="bold", color="gray" if self.current_page >= total_pages - 1 else "black"), padding=10, ink=True, border_radius=20, on_click=self.next_page if self.current_page < total_pages - 1 else None)
        
        self.pagination_row.controls.extend([prev_btn, page_text, next_btn])
        try:
            if self.pagination_row.page: self.pagination_row.update()
        except Exception: pass

    def prev_page(self, e):
        if self.current_page > 0: self.current_page -= 1; self.update_table_display()

    def next_page(self, e):
        total_pages = (len(self.filtered_listings) + self.page_size - 1) // self.page_size
        if self.current_page + 1 < total_pages: self.current_page += 1; self.update_table_display()

    def on_search_changed(self, e):
        self.search_query = self.search_field.value
        # 🌟 Real-time Database Search!
        self.refresh_table_data()

    # ========== 🌟 SOFT DELETE ==========
    def soft_delete_record(self, token, category, row_index):
        def confirm_delete(e):
            try:
                db_manager.soft_delete_item(token, category)
                self.refresh_table_data()
                self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Moved to Trash: {token}", color="white"), bgcolor="#E63946")
                self.page.snack_bar.open = True
                self.page.update()
            except Exception as ex:
                logging.error(f"Soft delete failed: {ex}")
            dlg.open = False
            self.page.overlay.remove(dlg)
            self.page.update()

        dlg = ft.AlertDialog(title=ft.Text("Move to Trash", weight="bold"), content=ft.Text(f"Move {category} ({token}) to Trash?\nYou can restore it later from the Trash menu."), actions=[ft.TextButton("Cancel", on_click=lambda e: (setattr(dlg, 'open', False), self.page.update())), ft.TextButton("Move to Trash", on_click=confirm_delete, style=ft.ButtonStyle(color="red"))], actions_alignment=ft.MainAxisAlignment.END)
        self.page.overlay.append(dlg); dlg.open = True; self.page.update()

    # ========== 🌟 RESTORE FROM TRASH ==========
    def restore_record(self, token, category):
        try:
            db_manager.restore_item(token, category)
            self.refresh_table_data()
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Restored: {token}", color="white"), bgcolor="green")
            self.page.snack_bar.open = True
            self.page.update()
        except Exception as ex:
            logging.error(f"Restore failed: {ex}")

    # ========== 🌟 PERMANENT DELETE ==========
    def hard_delete_record(self, token, category):
        def confirm_hard_delete(e):
            try:
                db_manager.hard_delete_item(token, category)
                self.refresh_table_data()
                self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Permanently Deleted: {token}", color="white"), bgcolor="red")
                self.page.snack_bar.open = True
                self.page.update()
            except Exception as ex:
                logging.error(f"Hard delete failed: {ex}")
            dlg.open = False
            self.page.overlay.remove(dlg)
            self.page.update()

        dlg = ft.AlertDialog(title=ft.Text("Permanent Delete", weight="bold", color="red"), content=ft.Text(f"Are you sure you want to PERMANENTLY delete {category} ({token})?\nThis action CANNOT be undone!"), actions=[ft.TextButton("Cancel", on_click=lambda e: (setattr(dlg, 'open', False), self.page.update())), ft.TextButton("Delete Permanently", on_click=confirm_hard_delete, style=ft.ButtonStyle(color="red"))], actions_alignment=ft.MainAxisAlignment.END)
        self.page.overlay.append(dlg); dlg.open = True; self.page.update()

    # ========== EDIT ACTION ==========
    def handle_edit_action(self, token, category):
        for control in list(self.page.overlay):
            if isinstance(control, ft.AlertDialog): control.open = False
        
        if category == "Car":
            self.switch_form("Cars"); 
            if hasattr(self.loaded_forms["Cars"], 'auto_load_token'): self.loaded_forms["Cars"].auto_load_token(token)
        elif category == "Motorcycle":
            self.switch_form("Motorcycles"); 
            if hasattr(self.loaded_forms["Motorcycles"], 'auto_load_token'): self.loaded_forms["Motorcycles"].auto_load_token(token)
        elif category == "Job": 
            self.switch_form("Jobs"); 
            if hasattr(self.loaded_forms["Jobs"], 'auto_load_token'): self.loaded_forms["Jobs"].auto_load_token(token)
        elif category == "Name Card":
            self.switch_form("NameCards"); 
            if hasattr(self.loaded_forms["NameCards"], 'auto_load_token'): self.loaded_forms["NameCards"].auto_load_token(token)
        else:
            self.switch_form("SecondHand"); 
            if hasattr(self.loaded_forms["SecondHand"], 'auto_load_token'): self.loaded_forms["SecondHand"].auto_load_token(token)
        
        self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Token {token} Loaded for editing!", color="white"), bgcolor="green")
        self.page.snack_bar.open = True
        self.page.update()

    # ========== DYNAMIC TABLE ==========
    def format_date(self, date_str):
        if not date_str: return "N/A"
        try:
            dt = datetime.strptime(date_str[:19], "%Y-%m-%d %H:%M:%S")
            return dt.strftime("%d %b %Y, %I:%M %p")
        except: return date_str

    def create_dynamic_table(self, title, data, is_trash=False):
        data_rows = []
        for i, row in enumerate(data):
            # 🌟 Updated to access Dictionary keys safely because new db_manager returns dictionaries!
            token_val = str(row.get('token', ''))
            category_val = str(row.get('category', 'Unknown'))
            title_val = str(row.get('title', 'Unknown'))
            formatted_date = self.format_date(row.get('upload_date', 'N/A'))
            status_val = str(row.get('status', 'Active'))
            
            cat_color_map = {"Car": "#007BFF", "Motorcycle": "#E67E22", "Name Card": "#16A085", "Job": "#D35400", "General Item": "#8E44AD"}
            cat_color = cat_color_map.get(category_val, "#6C757D")
            stat_color = "red" if status_val.lower() == "deleted" else ("green" if status_val.lower() == "active" else "orange")

            token_cell = ft.Text(token_val, weight="bold", color="black")
            if not is_trash:
                token_cell = ft.Container(content=token_cell, tooltip="Click to Edit", ink=True, padding=ft.padding.symmetric(horizontal=8, vertical=4), border_radius=4, on_click=lambda e, t=token_val, c=category_val: self.handle_edit_action(t, c))
            
            if is_trash:
                restore_btn = ft.Container(content=ft.Text("♻️", size=18), padding=5, tooltip="Restore", ink=True, border_radius=20, on_click=lambda e, t=token_val, c=category_val: self.restore_record(t, c))
                hard_del_btn = ft.Container(content=ft.Text("❌", size=16), padding=5, tooltip="Permanent Delete", ink=True, border_radius=20, on_click=lambda e, t=token_val, c=category_val: self.hard_delete_record(t, c))
                actions_widget = ft.Row([restore_btn, ft.Container(width=10), hard_del_btn])
            else:
                delete_btn = ft.Container(content=ft.Text("🗑️", size=16), padding=8, tooltip="Move to Trash", ink=True, border_radius=20, on_click=lambda e, t=token_val, c=category_val, idx=i: self.soft_delete_record(t, c, idx))
                actions_widget = delete_btn

            data_rows.append(ft.DataRow(cells=[
                ft.DataCell(token_cell), ft.DataCell(ft.Text(category_val, color=cat_color, weight="bold")),
                ft.DataCell(ft.Text(title_val, weight="bold", color="black")), ft.DataCell(ft.Text(formatted_date, color="black", size=13)), 
                ft.DataCell(ft.Text(status_val.upper(), color=stat_color, weight="bold")), ft.DataCell(actions_widget),
            ]))

        columns = [
            ft.DataColumn(label=ft.Text("Token", weight="bold", color="black")), ft.DataColumn(label=ft.Text("Category", weight="bold", color="black")),
            ft.DataColumn(label=ft.Text("Title", weight="bold", color="black")), ft.DataColumn(label=ft.Text("Uploaded On", weight="bold", color="black")),
            ft.DataColumn(label=ft.Text("Status", weight="bold", color="black")), ft.DataColumn(label=ft.Text("Actions", weight="bold", color="black")),
        ]
        
        table = ft.DataTable(columns=columns, rows=data_rows, width=float("inf"), heading_row_color="#E2E8F0", border=ft.border.all(1, "#E0E0E0"), border_radius=8)
        self.table_container = ft.Container(bgcolor="white", padding=24, border_radius=12, border=ft.border.all(1, "#E0E0E0"), shadow=ft.BoxShadow(blur_radius=15, color="#E8E8E8", spread_radius=2), content=ft.Column([ft.Row([ft.Text(title, size=18, weight="bold", color="#002D62"), ft.Container(expand=True)]), ft.Divider(color="#E0E0E0"), table]))
        
        if hasattr(self, 'dashboard_table_area') and self.dashboard_table_area:
            self.dashboard_table_area.controls.clear()
            self.dashboard_table_area.controls.append(self.table_container)
            try:
                if self.dashboard_table_area.page: self.dashboard_table_area.update()
            except Exception: pass

    # ========== SIDEBAR COLLAPSE ==========
    def toggle_sidebar(self, e):
        self.sidebar_collapsed = not self.sidebar_collapsed
        new_width = 70 if self.sidebar_collapsed else 250
        self.sidebar.width = new_width
        for form_name, elements in self.tab_controls.items():
            if self.sidebar_collapsed:
                elements["label"].visible = False
                elements["container"].content = ft.Row([elements["container"].content.controls[0]], alignment=ft.MainAxisAlignment.CENTER)
            else:
                elements["label"].visible = True
                elements["container"].content = ft.Row([elements["container"].content.controls[0], elements["label"]])
        self.forms_sub_menu.visible = self.forms_expanded and not self.sidebar_collapsed
        self.sidebar.update()
        self.page.update()

    def toggle_dark_mode(self, e):
        self.dark_mode = not self.dark_mode
        self.page.theme_mode = ft.ThemeMode.DARK if self.dark_mode else ft.ThemeMode.LIGHT
        self.page.update()

    # ========== SETUP UI ==========
    def setup_ui(self):
        notification_bell = ft.PopupMenuButton(content=ft.Stack([ft.Text("🔔", size=22), ft.Container(content=ft.Text("3", size=10, weight="bold", color="white", text_align=ft.TextAlign.CENTER), bgcolor="red", width=16, height=16, border_radius=8, padding=ft.padding.only(left=4, top=1), top=-5, right=-5)]), items=[ft.PopupMenuItem(content=ft.Text("🚗 Toyota Camry updated")), ft.PopupMenuItem(content=ft.Text("⚙️ System Maintenance Schedule"))], tooltip="Notifications")
        profile_menu = ft.PopupMenuButton(content=ft.Row([ft.Text("Welcome, Boss", size=14, weight="bold", color="black"), ft.CircleAvatar(content=ft.Text("B", size=14, weight="bold", color="white"), bgcolor="#002D62", radius=16), ft.Text("▼", size=10, color="black")], spacing=5), items=[ft.PopupMenuItem(content=ft.Text("⚙️ Settings")), ft.PopupMenuItem(content=ft.Text("🚪 Logout", color="red"))])
        dark_mode_toggle = ft.Container(content=ft.Text("🌙", size=18), padding=8, ink=True, border_radius=20, on_click=self.toggle_dark_mode, tooltip="Dark Mode")
        
        header_actions = ft.Row([self.clock_text, ft.Container(width=20), notification_bell, ft.Container(width=10), dark_mode_toggle, ft.Container(width=10), profile_menu], spacing=0)
        logo_and_title = ft.Row([ft.Container(content=ft.Text("ZIG", size=22, weight="bold", color="black"), bgcolor=self.brand_yellow, padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=ft.border_radius.only(top_left=4, bottom_left=4)), ft.Container(content=ft.Text("ZAG", size=22, weight="bold", color="white"), bgcolor="#001B3B", padding=ft.padding.symmetric(horizontal=8, vertical=2), border_radius=ft.border_radius.only(top_right=4, bottom_right=4)), ft.Container(width=15), ft.Text("DASHBOARD", size=18, weight=ft.FontWeight.BOLD, color="#002D62")], spacing=0)
        
        self.header = ft.Container(content=ft.Row([logo_and_title, ft.Container(expand=True), header_actions]), bgcolor="#FFFFFF", height=75, padding=ft.padding.symmetric(horizontal=24, vertical=10), shadow=ft.BoxShadow(blur_radius=10, color="#E0E0E0", spread_radius=1), border=ft.border.only(bottom=ft.BorderSide(2, self.gold_line)))
        toggle_sidebar_btn = ft.Container(content=ft.Text("☰", size=22, color="white"), padding=8, ink=True, border_radius=20, on_click=self.toggle_sidebar, tooltip="Collapse Sidebar")
        
        self.sidebar = ft.Container(width=self.sidebar_width, bgcolor=self.brand_blue, padding=20, content=ft.Column([toggle_sidebar_btn, ft.Text("MAIN MENU", size=11, color="#8BAFE0", weight="bold"), ft.Container(height=10), self.create_tab("📊", "Dashboard", "Dashboard"), self.create_forms_menu(), ft.Container(height=15), ft.Divider(color="white24"), ft.Container(height=15), self.create_tab("🗑️", "Trash", "Trash"), self.create_tab("💰", "Accounting", "Accounting"), self.create_tab("⚙️", "Server Maint.", "Server"), ft.Container(expand=True), ft.Divider(color=self.gold_line, height=1, thickness=1), ft.Container(height=5), ft.Text("© 2029 Zig-Zag Admin", size=11, color=self.inactive_text, text_align=ft.TextAlign.CENTER, width=210)], spacing=2))
        self.content_area = ft.Container(expand=True, bgcolor="#F5F7F8", padding=32, content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO))
        self.body = ft.Row(expand=True, controls=[self.sidebar, self.content_area], spacing=0)
        self.page.add(self.header, self.body)
        self.switch_form("Dashboard")

    def create_forms_menu(self):
        self.forms_arrow = ft.Text("▼", color=self.inactive_text, size=12, weight="bold")
        def toggle_forms(e):
            if self.sidebar_collapsed: return
            self.forms_expanded = not self.forms_expanded
            self.forms_sub_menu.visible = self.forms_expanded
            self.forms_arrow.value = "▲" if self.forms_expanded else "▼"
            self.sidebar.update()
        forms_header = ft.Container(content=ft.Row([ft.Row([ft.Text("📁", size=16), ft.Text("Forms", size=14, weight=ft.FontWeight.BOLD, color=self.inactive_text)]), self.forms_arrow], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), padding=ft.padding.symmetric(horizontal=16, vertical=12), border_radius=8, width=210, ink=True, on_click=toggle_forms)
        self.forms_sub_menu = ft.Container(content=ft.Column([self.create_tab("🚗", "Cars", "Cars", is_sub=True), self.create_tab("🏍️", "Motorcycles", "Motorcycles", is_sub=True), self.create_tab("📦", "General Items", "SecondHand", is_sub=True), self.create_tab("💼", "Jobs", "Jobs", is_sub=True), self.create_tab("🪪", "Name Cards", "NameCards", is_sub=True)], spacing=2), visible=self.forms_expanded, animate_size=200)
        return ft.Column([forms_header, self.forms_sub_menu], spacing=0)

    def create_tab(self, emoji_icon, text, form_name, is_sub=False):
        label_text = ft.Text(text, size=14, weight=ft.FontWeight.BOLD, color=self.inactive_text)
        def on_hover(e):
            if form_name != getattr(self, 'current_active_form', None):
                e.control.bgcolor = self.hover_bg if e.data == "true" else "transparent"
                e.control.update()
        tab_container = ft.Container(content=ft.Row([ft.Text(emoji_icon, size=16), label_text]), padding=ft.padding.only(left=35 if is_sub else 16, top=12, bottom=12, right=16), border_radius=8, width=210, ink=True, on_click=lambda e: self.switch_form(form_name), on_hover=on_hover)
        self.tab_controls[form_name] = {"container": tab_container, "label": label_text}
        return tab_container

    def highlight_tab(self, active_form):
        self.current_active_form = active_form
        for form_name, elements in self.tab_controls.items():
            if form_name == active_form:
                elements["container"].bgcolor = self.active_bg
                elements["label"].color = self.brand_yellow
            else:
                elements["container"].bgcolor = "transparent"
                elements["label"].color = self.inactive_text
        self.sidebar.update()

    def switch_form(self, form_name):
        self.page.title = f"Zig-Zag Admin Panel ({form_name})"
        self.highlight_tab(form_name)
        self.content_area.content.controls.clear()
        
        if form_name not in ["Dashboard", "Trash"]:
            back_btn = ft.Container(content=ft.ElevatedButton(content=ft.Text("⬅️ Back to Dashboard", color="white", weight="bold"), bgcolor="black", height=40, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6)), on_click=lambda e: self.switch_form("Dashboard")), margin=ft.margin.only(bottom=20))
            self.content_area.content.controls.append(back_btn)
            
        try:
            if form_name == "Dashboard":
                self.is_viewing_trash = False
                self.content_area.content.controls.append(self.build_dashboard_view())
                self.page.update(); self.refresh_table_data() 
            elif form_name == "Trash":
                self.is_viewing_trash = True
                self.content_area.content.controls.append(self.build_trash_view())
                self.page.update(); self.refresh_table_data() 
            elif form_name == "SecondHand":
                if "SecondHand" not in self.loaded_forms: self.loaded_forms["SecondHand"] = GeneralItemsForm()
                self.loaded_forms["SecondHand"].tc_accepted = self.global_tc_accepted
                self.content_area.content.controls.append(self.loaded_forms["SecondHand"])
            elif form_name == "Cars":
                if "Cars" not in self.loaded_forms: self.loaded_forms["Cars"] = CarForm()
                self.loaded_forms["Cars"].tc_accepted = self.global_tc_accepted
                self.content_area.content.controls.append(self.loaded_forms["Cars"])
            elif form_name == "Motorcycles":
                if "Motorcycles" not in self.loaded_forms: self.loaded_forms["Motorcycles"] = MotorcycleForm()
                self.loaded_forms["Motorcycles"].tc_accepted = self.global_tc_accepted
                self.content_area.content.controls.append(self.loaded_forms["Motorcycles"])
            elif form_name == "Jobs":
                if "Jobs" not in self.loaded_forms: self.loaded_forms["Jobs"] = JobRequestForm()
                self.loaded_forms["Jobs"].tc_accepted = self.global_tc_accepted
                self.content_area.content.controls.append(self.loaded_forms["Jobs"])
            elif form_name == "NameCards":
                if "NameCards" not in self.loaded_forms: self.loaded_forms["NameCards"] = NameCardForm()
                self.loaded_forms["NameCards"].tc_accepted = self.global_tc_accepted
                self.content_area.content.controls.append(self.loaded_forms["NameCards"])
            elif form_name in ["Accounting", "Server"]:
                coming_soon_card = ft.Container(content=ft.Column([ft.Text("🚧", size=60), ft.Text(f"Work in Progress", size=24, weight="bold", color="#002D62"), ft.Text(f"{form_name} module will be connected soon.", size=14, color="#666666")], horizontal_alignment=ft.CrossAxisAlignment.CENTER), alignment=ft.Alignment(0, 0), expand=True, padding=50, bgcolor="white", border_radius=10, border=ft.border.all(1, "#E0E0E0"), shadow=ft.BoxShadow(blur_radius=15, color="#E8E8E8", spread_radius=2))
                self.content_area.content.controls.append(coming_soon_card)
        except Exception as e:
            logging.error(f"Form switch error: {e}")
            self.content_area.content.controls.append(ft.Text(f"⚠️ {form_name} Form Error: {e}", size=18, color="red"))
            
        if self.page: self.page.update()

    # ========== DASHBOARD VIEW ==========
    def build_dashboard_view(self):
        # 🌟 Powered by the new Engine logic
        stats = db_manager.get_admin_dashboard_stats()
        def stat_card(title, value, icon, trend_text, trend_color):
            return ft.Container(expand=True, bgcolor="#002D62", padding=24, border_radius=12, shadow=ft.BoxShadow(blur_radius=15, color="#E8E8E8", spread_radius=2), content=ft.Row([ft.Text(icon, size=35), ft.Column([ft.Text(title, size=13, color="white70", weight="bold"), ft.Row([ft.Text(str(value), size=28, color=self.brand_yellow, weight="bold"), ft.Text(trend_text, size=11, color=trend_color, weight="bold")], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.END)], spacing=0)]))
        stats_row = ft.Row([stat_card("Total Cars", stats.get("cars", 0), "🚗", "▲", "#4CAF50"), stat_card("Total Bikes", stats.get("bikes", 0), "🏍️", "▲", "#4CAF50"), stat_card("Total Items", stats.get("items", 0), "📦", "▼", "red"), stat_card("Business Cards", stats.get("cards", 0), "🪪", "▲", "#4CAF50")], spacing=24)
        def action_btn(title, icon, target_form):
            return ft.ElevatedButton(content=ft.Row([ft.Text(icon, size=16), ft.Text(title, color="#002D62", weight="bold", size=14)], alignment=ft.MainAxisAlignment.CENTER), bgcolor=self.brand_yellow, height=50, expand=True, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)), on_click=lambda e: self.switch_form(target_form))
        actions_row = ft.Row([action_btn("Add New Car", "➕🚗", "Cars"), action_btn("Add New Bike", "➕🏍️", "Motorcycles"), action_btn("Add New Item", "➕📦", "SecondHand"), action_btn("Post Job", "➕💼", "Jobs"), action_btn("Add Name Card", "➕🪪", "NameCards")], spacing=15)
        
        search_prefix = ft.Container(content=ft.Text("🔍", size=16), padding=ft.padding.only(left=10, right=5))
        self.search_field = ft.TextField(hint_text="Search by Token, Title, or Category...", prefix=search_prefix, color="black", text_style=ft.TextStyle(color="black", weight="bold"), on_change=self.on_search_changed, width=300, border_radius=30)
        self.pagination_row = ft.Row([], alignment=ft.MainAxisAlignment.CENTER)
        self.dashboard_table_area = ft.Column()
        
        dashboard_controls = [ft.Text("Dashboard Overview", size=24, weight="bold", color="#002D62"), ft.Container(height=10), stats_row, ft.Container(height=35), ft.Text("⚡ Quick Actions", size=16, weight="bold", color="#666666"), ft.Container(height=5), actions_row, ft.Container(height=35), ft.Row([self.search_field, ft.Container(expand=True)]), ft.Container(height=10), self.dashboard_table_area, ft.Container(height=10), self.pagination_row]
        return ft.Column(dashboard_controls)

    # ========== TRASH VIEW ==========
    def build_trash_view(self):
        search_prefix = ft.Container(content=ft.Text("🔍", size=16), padding=ft.padding.only(left=10, right=5))
        self.search_field = ft.TextField(hint_text="Search Trash...", prefix=search_prefix, color="black", text_style=ft.TextStyle(color="black", weight="bold"), on_change=self.on_search_changed, width=300, border_radius=30)
        self.pagination_row = ft.Row([], alignment=ft.MainAxisAlignment.CENTER)
        self.dashboard_table_area = ft.Column()
        
        trash_controls = [ft.Text("🗑️ Trash Bin", size=24, weight="bold", color="#E63946"), ft.Text("Items here are soft-deleted. You can restore them or delete them permanently.", color="gray", size=14), ft.Container(height=20), ft.Row([self.search_field, ft.Container(expand=True)]), ft.Container(height=10), self.dashboard_table_area, ft.Container(height=10), self.pagination_row]
        return ft.Column(trash_controls)

def main(page: ft.Page):
    AdminPanel(page)

if __name__ == "__main__":
    ft.app(target=main)